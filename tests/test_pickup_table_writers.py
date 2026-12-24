"""Floor palettes and writers derived from the compatibility table (plan task 5: spec 1.2, 1.3, 3.1, 3.2, 3.6).

Synthetic sources and placement trees built in code (helpers shared with ``test_floor_ocarinas_songs`` and
``test_rupees``); the expected palettes are ``test_pickup_table``'s literals frozen from the code before the table.
"""

import ast
import inspect
import tomllib
from collections.abc import Callable
from typing import NamedTuple

import pytest
from test_floor_ocarinas_songs import boss_heart, boss_setup, boss_tree, floor_heart, floor_tree
from test_pickup_builder import built as built_pickup
from test_pickup_table import BOOMERANG, HAMMER, TODAY_PALETTES, TODAY_RUPEE_ITEMS, every_item_world
from test_rupees import location as rupee_location
from test_rupees import qualify as rupee_source
from test_rupees import rupee_setup, seed_inputs
from test_world_pickup_items import floor_setup

from clawshot.formats import byml
from clawshot.generate import FillError, Settings, from_placements, prepare
from clawshot.patch import drops, freestanding, getitem, ocarina_pickup, pickup_builder, pickup_table, rupees, songs
from clawshot.patch import items as item_actors
from clawshot.patch.actor_packs import actor_member
from clawshot.patch.plan import PatchError

TABLE = pickup_table.table()
ACTORS = item_actors.load()
KINDS = ("BossHeart", "Freestanding", "Rupee")
OUTSIDERS = (
    "Obj_Arrow_Fire",  # the bare known-crashing body
    "Obj_Ocarina_Time",  # the moat pickup's Box body (F1-c)
    "Item_Ocarina_Fairy",
    "Item_Melody_ZeldaLullaby",
    "Item_Boomerang",
    "Item_Hammer",
    "Obj_Clawshot_Item_Hammer",
    "Obj_Rupee_Gold",
)
CANDIDATES = sorted({entry.world_actor for entry in TABLE.items.values()} | set(OUTSIDERS))
RUPEE_ORIGIN = "Obj_Rupee_Blue"


def write(kind, actor):
    """The kind's raw writer for one placement: (changes, source tree or trees)."""
    if kind == "BossHeart":
        return drops.changes({42: actor}, [boss_heart()]), {path: boss_tree() for path in boss_heart().files}
    if kind == "Freestanding":
        changes = freestanding.changes({44: actor}, [floor_heart()])
        return changes, {path: floor_tree() for path in floor_heart().files}
    source, banc = rupee_source(rupee_location(actor=RUPEE_ORIGIN))
    return rupees.changes({42: actor}, [source]), banc


# 5.1 / spec 1.2: writers and palettes are the table's


@pytest.mark.parametrize("actor", CANDIDATES)
@pytest.mark.parametrize("kind", KINDS)
def test_no_writer_accepts_an_actor_the_table_does_not_admit(kind, actor):
    if actor in TABLE.actors(kind):
        write(kind, actor)
        return
    with pytest.raises(PatchError) as refused:
        write(kind, actor)
    message = str(refused.value)
    assert actor in message and kind in message, message


@pytest.mark.parametrize("kind", KINDS)
def test_the_floor_palette_is_the_tables_before_policy(kind):
    found = drops.floor_items(every_item_world(), Settings(songs="anywhere"), ACTORS, kind=kind)
    # The custom items (plan task 11) are admitted, but this world has neither: a generated pickup needs its item.
    custom = ("Nothing", "Archipelago Item")
    assert found == {item: actor for item, actor in TABLE.palette(kind).items() if item not in custom}


def test_the_module_palettes_are_derived_from_the_table():
    assert TABLE.actors("BossHeart") == drops.PICKUPS
    assert TABLE.actors("Rupee") == rupees.PICKUPS
    assert TABLE.lifted_actors() == drops.LIFTED
    assert {i: a for i, a in TABLE.palette("BossHeart").items() if not TABLE.items[i].generated} == drops.NATIVE_ITEMS
    assert freestanding.NATIVE_ITEMS is drops.NATIVE_ITEMS
    assert {
        i: a for i, a in TABLE.palette("BossHeart").items() if TABLE.items[i].actor in ocarina_pickup.PICKUPS
    } == drops.OCARINA_PICKUPS


def test_ocarina_kinds_and_names_come_from_the_table():
    by_actor = {entry.actor: entry for entry in TABLE.items.values()}
    for ocarina in (ocarina_pickup.FAIRY, ocarina_pickup.TIME):
        assert ocarina_pickup.KINDS[ocarina] == ("Token", *by_actor[ocarina].admitted)  # Token joins the table in P6
        assert ocarina_pickup.PICKUPS[ocarina] == by_actor[ocarina].world_actor
    assert {
        ocarina_pickup.FAIRY: ("Token", *by_actor[ocarina_pickup.FAIRY].admitted),
        ocarina_pickup.TIME: ("Token", *by_actor[ocarina_pickup.TIME].admitted),
    } == ocarina_pickup.KINDS


def test_the_song_pickup_kinds_agree_with_the_table():
    """``songs.PICKUP_KINDS`` selects the song build by settings; it cannot read the table (the table reads
    ``songs``), so this pins it to the kinds the table admits every song at, plus Token (P6)."""
    song_entries = [e for e in TABLE.items.values() if e.actor in getitem.SONG_MODELS]
    assert len(song_entries) == 12
    floors = set.intersection(*(set(e.admitted) for e in song_entries))
    assert set(songs.PICKUP_KINDS) == {"Token", *floors}


# Names of the table (items, world actors) a module may still spell, each for a reason other than a palette.
SOURCE_IDENTITY = {
    drops: {"Obj_Heart_Container"},  # HEART: the boss heart source's own actor (census qualification)
    freestanding: {"Obj_Heart_Piece", "Piece of Heart"},  # the heart-piece sources and their unmoved vanilla item
    rupees: set(),
    ocarina_pickup: set(),
}


@pytest.mark.parametrize("module", list(SOURCE_IDENTITY), ids=lambda m: m.__name__)
def test_no_second_hand_kept_palette_remains(module):
    names = set(TABLE.items) | {e.world_actor for e in TABLE.items.values()} | {e.actor for e in TABLE.items.values()}
    tree = ast.parse(inspect.getsource(module))
    docstrings = {
        id(node.value)
        for node in ast.walk(tree)
        if isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant) and isinstance(node.value.value, str)
    }
    spelled = {
        node.value
        for node in ast.walk(tree)
        if isinstance(node, ast.Constant) and id(node) not in docstrings and node.value in names
    }
    assert spelled <= SOURCE_IDENTITY[module], sorted(spelled - SOURCE_IDENTITY[module])


def test_rupees_no_longer_reads_the_token_reward_table():
    tree = ast.parse(inspect.getsource(rupees))
    imported = {node.module for node in ast.walk(tree) if isinstance(node, ast.ImportFrom) and node.module is not None}
    assert "clawshot.generate.tokens" not in imported
    assert not hasattr(rupees, "REWARDS")


# 5.2 / spec 1.3: policy narrows only


@pytest.mark.parametrize("kind", KINDS)
@pytest.mark.parametrize("mode", ["song", "anywhere"])
@pytest.mark.parametrize("items", [(), ("Zeldas Lullaby",), ("Fairy Ocarina", "Boomerang"), None])
def test_policy_only_narrows_the_table(kind, mode, items):
    world = every_item_world() if items is None else boss_world(*items)
    found = drops.floor_items(world, Settings(songs=mode), ACTORS, kind=kind)
    assert found.items() <= TABLE.palette(kind).items()


def boss_world(*items):
    spec, _, _ = boss_setup(*items)
    _, world = prepare(spec, Settings(shuffle=("Chest", "BossHeart")))
    return world


def test_a_song_the_table_admits_stays_out_with_songs_on_song():
    assert "Zeldas Lullaby" in TABLE.palette("BossHeart")
    spec, census, definitions = boss_setup("Zeldas Lullaby")
    settings = Settings(shuffle=("Chest", "BossHeart"), songs="song")
    _, prepared = prepare(spec, settings)
    effective, step = drops.seed_setup(prepared, settings, census, definitions, {})
    assert "Zeldas Lullaby" not in effective.location_type_items["BossHeart"]
    with pytest.raises(PatchError):
        step({"Heart A": "Zeldas Lullaby"})


def test_a_given_palette_cannot_widen_the_table():
    spec, census, definitions = boss_setup("Rupee (1)")
    given = {"BossHeart": ("Rupee (1)", "Piece of Heart")}
    settings = Settings(shuffle=("Chest", "BossHeart"), location_type_items=given)
    _, prepared = prepare(spec, settings)
    effective, step = drops.seed_setup(prepared, settings, census, definitions, {})
    assert effective.location_type_items["BossHeart"] == ("Piece of Heart",)
    with pytest.raises(PatchError):
        step({"Heart A": "Rupee (1)"})


# 5.3 / spec 3.1: each adapter writes every representation the table admits, only Gyaml and lift change


@pytest.mark.parametrize(
    ("kind", "item"),
    [(kind, item) for kind in KINDS for item in TABLE.palette(kind)],
)
def test_each_adapter_writes_every_admitted_representation_with_source_identity_intact(kind, item):
    entry = TABLE.items[item]
    shown = TABLE.world_actor(entry, kind)  # plan 23.6: the item's actor of the kind's contract
    changes, trees = write(kind, shown)
    if kind == "Rupee" and shown == RUPEE_ORIGIN:
        assert changes == {}  # same-actor placement: a no-op
        return
    assert set(changes) == set(trees)
    for path, transform in changes.items():
        before = trees[path]
        after = byml.read(transform(byml.write(before)))
        actor, original = after["Actors"][0], before["Actors"][0]
        assert actor["Gyaml"] == shown
        assert actor["Hash"] == original["Hash"]
        # The lift is the generated body's (a native item's variant too, plan 23.6), never the game's own actor's.
        lifted = shown != entry.world_actor or entry.generated
        assert TABLE.lifted(shown) is lifted
        y = float(original["Translate"][1]) + (drops.FLOOR_LIFT if lifted else 0.0)
        assert float(actor["Translate"][1]) == pytest.approx(y)
        assert actor["Translate"][0] == original["Translate"][0] and actor["Translate"][2] == original["Translate"][2]
        actor["Gyaml"], actor["Translate"] = original["Gyaml"], original["Translate"]
        assert byml.same(after, before)


# 5.4 / spec 3.2: the rupee ceiling and its order


def test_the_rupee_ceiling_keeps_todays_order():
    world = every_item_world()
    anywhere = rupees.ceiling(world, Settings(songs="anywhere"), ACTORS)
    assert list(anywhere.items()) == TODAY_PALETTES["Rupee"]
    on_songs = rupees.ceiling(world, Settings(songs="song"), ACTORS)
    expected = [(i, a) for i, a in TODAY_PALETTES["Rupee"] if TABLE.items[i].actor not in getitem.SONG_MODELS]
    # phase 1: 12; 2: 15; 3: 8; the 2 bottles; the 8 chains
    assert list(on_songs.items()) == expected and len(expected) == 45


def test_rupee_items_are_the_tables_native_rupee_palette_colours_first():
    assert list(rupees.ITEMS.items()) == list(TODAY_RUPEE_ITEMS.items())


def test_the_boomerang_and_the_hammer_are_written_at_every_floor_kind():
    for kind in KINDS:
        for item in (*BOOMERANG, *HAMMER):
            write(kind, TABLE.world_actor(TABLE.items[item], kind))


# Spec 1.4, the trial refusal: an item on trial at one floor kind (a synthetic table) is refused there and stays
# public where the table admits it; the pickup built and selected for those kinds never admits it at the trial kind


MAJORS = {**BOOMERANG, **HAMMER}  # logic item -> its generated world actor (the plain contract's)


def at(kind: str, item: str) -> str:
    """``item``'s generated actor at ``kind``: of the kind's contract (plan 23.6)."""
    return pickup_table.contract_name(MAJORS[item], TABLE.contract(kind))


OTHER_MAJOR = {"Boomerang": "Megaton Hammer", "Megaton Hammer": "Boomerang"}
TRIAL_EVIDENCE = "a trial row (synthetic evidence for a test)"


@pytest.fixture
def on_trial(monkeypatch):
    """``on_trial(item, kind)``: the shipped table with ``item`` moved from admitted to trial at ``kind`` (its other
    admissions kept), parsed and bound wherever it is read: ``pickup_table.table`` and the ``TABLE`` that the floor
    palette and the three raw writers look up when called. monkeypatch restores every binding; the cached shipped
    table is never called with the change nor mutated (the TOML is parsed afresh)."""

    def bind(item, kind):
        data = tomllib.loads(pickup_table.TABLE_TOML.read_text(encoding="utf-8"))
        entry = data["items"][item]
        assert kind in entry["admitted"] and "trial" not in entry  # shipped: admitted there, on trial nowhere
        entry["admitted"] = {other: evidence for other, evidence in entry["admitted"].items() if other != kind}
        entry["trial"] = {kind: TRIAL_EVIDENCE}
        synthetic = pickup_table.parse(data, source="<test>")
        monkeypatch.setattr(pickup_table, "table", lambda: synthetic)
        for module in (drops, freestanding, rupees):
            monkeypatch.setattr(module, "TABLE", synthetic)
        return synthetic

    return bind


class FloorSeed(NamedTuple):
    """One floor kind's seed setup on a synthetic world holding both majors."""

    spec: dict
    settings: Settings  # the effective settings: the kind's palette is the setup's
    step: Callable
    spot: str  # the floor location
    actor_id: int  # the Hash of its source
    rest: dict  # every other shuffled location, with an item it may hold
    trees: dict  # the source's placement trees, romfs path -> tree


def floor_seed(kind):
    """``kind``'s own ``seed_setup`` (reading the table when called) on the shared synthetic worlds and sources."""
    if kind == "BossHeart":
        spec, census, definitions = boss_setup(*MAJORS)
        settings = Settings(shuffle=("Chest", kind))
        _, prepared = prepare(spec, settings)
        effective, step = drops.seed_setup(prepared, settings, census, definitions, {})
        trees = {path: boss_tree() for path in boss_heart().files}
        return FloorSeed(spec, effective, step, "Heart A", boss_heart().id, {"Chest": "Heart Container"}, trees)
    if kind == "Freestanding":
        spec, effective, step = floor_setup()  # both majors (and the Fairy Ocarina) in the world, no given palette
        trees = {path: floor_tree() for path in floor_heart().files}
        return FloorSeed(spec, effective, step, "Heart A", floor_heart().id, {"Chest": "Piece of Heart"}, trees)
    spec, census, definitions, banc, data = seed_inputs()
    spec["items"].update({item: {} for item in MAJORS})
    effective, step = rupee_setup(spec, census, definitions, banc, data, Settings(shuffle=("Chest", kind)))
    spot = "Green A"
    rest = {
        name: info["vanilla"]
        for name, info in spec["locations"].items()
        if name != spot and "keep_vanilla" not in info  # a held world rupee is not shuffled
    }
    actor_id = {d.name: d.id for d in definitions}[spot]
    return FloorSeed(spec, effective, step, spot, actor_id, rest, banc)


def placed(seed, item):
    """Force ``item`` onto the floor spot by external placement (``from_placements``), patch the forced seed and
    return the actors written on the spot's source."""
    forced = from_placements(seed.spec, 1, seed.settings, {seed.spot: item, **seed.rest})
    assert forced.placements[seed.spot] == item
    changes = seed.step(forced.placements)
    assert set(changes) == set(seed.trees)
    return {
        actor["Gyaml"]
        for path, transform in changes.items()
        for actor in byml.read(transform(byml.write(seed.trees[path])))["Actors"]
        if actor["Hash"] == seed.actor_id
    }


@pytest.mark.parametrize("item", list(MAJORS))
@pytest.mark.parametrize("kind", KINDS)
def test_a_pickup_selected_built_and_written_for_other_kinds_is_refused_on_trial_at_its_kind(on_trial, kind, item):
    synthetic = on_trial(item, kind)
    entry, actor = synthetic.items[item], at(kind, item)
    others = [other for other in KINDS if other != kind]
    assert item in TABLE.palette(kind)  # the shipped table, read once, is untouched
    assert set(entry.admitted) == set(others) and dict(entry.trial) == {kind: TRIAL_EVIDENCE}
    assert item not in synthetic.palette(kind) and actor not in synthetic.actors(kind)
    assert synthetic.palette(kind, trial=True)[item] == actor
    assert synthetic.require_actor(actor, kind, trial=True) is entry  # the trial row is read; public admission is not
    # Selected and built for the kinds admitting it: a seed shuffling all three selects its pickup for the build, and
    # the shared builder makes it (synthetic packs, this table's entry and options; the build checks no admission) ...
    assert entry.actor in pickup_builder.items_for(("Chest", *KINDS))
    assert entry.actor not in pickup_builder.items_for(("Chest", kind))
    members, _ = built_pickup(entry.actor, contract=TABLE.contract(kind))
    assert actor_member(actor) in members  # its ActorParam is the actor the kind's writer writes
    world, songs_anywhere = every_item_world(), Settings(songs="anywhere")
    for other in others:
        assert drops.floor_items(world, songs_anywhere, ACTORS, kind=other)[item] == at(other, item)
    assert item not in drops.floor_items(world, songs_anywhere, ACTORS, kind=kind)
    assert drops.floor_items(world, songs_anywhere, ACTORS, kind=kind, trial=True)[item] == actor
    # ... yet the trial kind's raw writer refuses that same actor, naming it, its item, the kind and the trial
    with pytest.raises(PatchError, match="on trial only") as refused:
        write(kind, actor)
    message = str(refused.value)
    assert actor in message and repr(item) in message and f"at {kind}:" in message, message
    for other in others:  # positive control: the writers of the kinds admitting it write it
        changes, trees = write(other, at(other, item))
        assert set(changes) == set(trees)
        for path, transform in changes.items():
            assert byml.read(transform(byml.write(trees[path])))["Actors"][0]["Gyaml"] == at(other, item)


@pytest.mark.parametrize("item", list(MAJORS))
@pytest.mark.parametrize("kind", KINDS)
def test_an_item_on_trial_leaves_its_kinds_effective_palette_and_forced_placement(on_trial, kind, item):
    on_trial(item, kind)
    other = OTHER_MAJOR[item]
    seed = floor_seed(kind)
    palette = seed.settings.location_type_items[kind]
    assert item not in palette and other in palette
    with pytest.raises(FillError, match="may not hold") as refused:
        from_placements(seed.spec, 1, seed.settings, {seed.spot: item, **seed.rest})
    assert f"{seed.spot}: may not hold {item!r}" in str(refused.value)
    with pytest.raises(PatchError, match="has no .*pickup in this seed's") as refused:
        seed.step({seed.spot: item, **seed.rest})
    assert f"{seed.spot}: {item!r}" in str(refused.value)
    assert placed(seed, other) == {at(kind, other)}  # positive control: the admitted major on the same spot


@pytest.mark.parametrize("item", list(MAJORS))
@pytest.mark.parametrize("kind", KINDS)
def test_an_item_on_trial_at_one_kind_stays_placeable_where_the_table_admits_it(on_trial, kind, item):
    on_trial(item, kind)
    for other in KINDS:
        if other == kind:
            continue
        seed = floor_seed(other)
        assert item in seed.settings.location_type_items[other]
        assert placed(seed, item) == {at(other, item)}
