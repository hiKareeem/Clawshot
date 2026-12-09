"""'Nothing' and another player's item placed at floor sources (world-pickups phase 2): the palette, the written
actor and the refusal when a foreign location has no pickup named. Synthetic worlds and trees built in code."""

import pytest
from test_custom_pickups import table_data
from test_floor_ocarinas_songs import boss_heart, boss_tree, floor_heart, floor_tree
from test_gifts import FLOW, STEPS, flowchart
from test_rupees import RUPEE_SPOTS, seed_inputs

from clawshot.census.definitions import Definition
from clawshot.formats import byml, evfl
from clawshot.formats.evfl import EventFlowFile
from clawshot.generate import Settings, prepare
from clawshot.patch import custom_items, drops, freestanding, gifts, pickup_builder, pickup_table, rupees
from clawshot.patch import items as item_actors
from clawshot.patch.plan import PatchError

NOTHING = custom_items.NOTHING_ITEM
FOREIGN = custom_items.FOREIGN_ITEM
CASES = {"BossHeart": drops, "Freestanding": freestanding}


def setup(kind):
    """A one-source world for ``kind``: (writer, settings, prepared world, census, definitions, placement tree)."""
    boss = kind == "BossHeart"
    spec = {
        "start": "Root",
        "goal": "True",
        "settings": {"starting_age": "child"},
        "items": {
            "Heart Container": {"class": "normal"},
            "Piece of Heart": {"class": "normal"},
            NOTHING: {},
            FOREIGN: {},
        },
        "regions": [{"name": "Root", "area": "Test", "locations": {"Heart A": "True", "Chest": "True"}}],
        "locations": {
            "Heart A": {
                "type": kind if boss else "Collectable",
                "vanilla": "Heart Container" if boss else "Piece of Heart",
            },
            "Chest": {"type": "Chest", "vanilla": "Heart Container"},
        },
    }
    census = [boss_heart() if boss else floor_heart()]
    tree = boss_tree() if boss else floor_tree()
    definitions = [Definition(census[0].id, census[0].kind, "Test", "Heart A", census[0].actor, "Heart A")]
    writer = CASES[kind]
    if not boss:
        spec = writer.restrict_spec(spec, definitions)
    settings = Settings(shuffle=("Chest", kind))
    _, world = prepare(spec, settings)
    return writer, settings, world, census, definitions, tree


def admit(monkeypatch):
    synthetic = pickup_table.parse(
        table_data(Nothing=("Freestanding", "BossHeart", "Rupee"), Archipelago=("Freestanding", "BossHeart", "Rupee")),
        source="<test>",
    )
    monkeypatch.setattr(pickup_table, "table", lambda: synthetic)
    for module in (drops, freestanding, rupees):
        monkeypatch.setattr(module, "TABLE", synthetic, raising=False)


def test_location_pickups_names_one_pickup_per_foreign_location():
    foreign = {"Zed": custom_items.Foreign(2, "Sword"), "Alpha": custom_items.Foreign(3, "Bow")}
    found = pickup_builder.location_pickups(foreign)
    assert found == {"Alpha": "Obj_Clawshot_AP_000", "Zed": "Obj_Clawshot_AP_001"}


@pytest.mark.parametrize("kind", CASES)
@pytest.mark.parametrize(
    ("item", "actor"), [(NOTHING, "Obj_Clawshot_Nothing"), (FOREIGN, "Obj_Clawshot_AP_000")], ids=["nothing", "foreign"]
)
def test_an_admitted_custom_placement_retires_the_source_once_and_lifts_it(monkeypatch, kind, item, actor):
    admit(monkeypatch)
    writer, settings, world, census, definitions, tree = setup(kind)
    effective, step = writer.seed_setup(
        world, settings, census, definitions, {}, location_pickups={"Heart A": "Obj_Clawshot_AP_000"}
    )
    assert {NOTHING, FOREIGN} <= set(effective.location_type_items[kind])
    (transform,) = step({"Heart A": item}).values()
    after = byml.read(transform(byml.write(tree)))
    assert len(after["Actors"]) == len(tree["Actors"])
    placed = after["Actors"][0]
    assert placed["Gyaml"] == actor and placed["Hash"] == tree["Actors"][0]["Hash"]
    assert float(placed["Translate"][1]) == pytest.approx(float(tree["Actors"][0]["Translate"][1]) + drops.FLOOR_LIFT)
    placed["Gyaml"], placed["Translate"] = tree["Actors"][0]["Gyaml"], tree["Actors"][0]["Translate"]
    assert byml.same(after, tree)  # every other actor and group is untouched


@pytest.mark.parametrize("kind", CASES)
def test_a_foreign_placement_without_a_named_pickup_is_refused(monkeypatch, kind):
    admit(monkeypatch)
    writer, settings, world, census, definitions, _ = setup(kind)
    for given in (None, {"Other": "Obj_Clawshot_AP_000"}):
        _, step = writer.seed_setup(world, settings, census, definitions, {}, location_pickups=given)
        with pytest.raises(PatchError, match="no pickup named for this location"):
            step({"Heart A": FOREIGN})


@pytest.mark.parametrize("kind", CASES)
def test_the_repository_table_admits_both_items_where_they_were_played(kind):
    writer, settings, world, census, definitions, _ = setup(kind)
    effective, _ = writer.seed_setup(world, settings, census, definitions, {})
    # The rows of WP14 and WP18: each item at a heart piece and at a boss heart.
    assert {NOTHING, FOREIGN} <= set(effective.location_type_items[kind])


def rupee_case():
    """The synthetic two-rupee world of test_rupees with both custom items added to its logic items."""
    spec, census, definitions, banc, data = seed_inputs()
    spec["items"] |= {NOTHING: {}, FOREIGN: {}}
    settings = Settings(shuffle=("Chest", rupees.SHUFFLE))
    _, world = prepare(spec, settings)
    return world, settings, census, definitions, banc, data


@pytest.mark.parametrize(
    ("item", "actor"),
    # plan 23.6: a rupee spot shows the item's touch-and-fetch actor (W49, W51)
    [(NOTHING, "Obj_Clawshot_Nothing_TouchFetch"), (FOREIGN, "Obj_Clawshot_AP_000_TouchFetch")],
    ids=["nothing", "foreign"],
)
def test_an_admitted_custom_placement_at_a_rupee_is_written_lifted(monkeypatch, item, actor):
    admit(monkeypatch)
    world, settings, census, definitions, banc, data = rupee_case()
    effective, step = rupees.seed_setup(
        world,
        settings,
        census,
        definitions,
        {},
        banc=banc,
        game_data=data,
        location_pickups={"Green A": "Obj_Clawshot_AP_000"},
    )
    assert {NOTHING, FOREIGN} <= set(effective.location_type_items["Rupee"])
    transforms = step({"Green A": item, "Blue B": RUPEE_SPOTS["Blue B"][2]})
    assert set(transforms) == set(census[0].files)
    for path, transform in transforms.items():
        before = banc[path]["Actors"][0]
        after = byml.read(transform(byml.write(banc[path])))
        assert len(after["Actors"]) == len(banc[path]["Actors"])
        placed = after["Actors"][0]
        assert placed["Gyaml"] == actor and placed["Hash"] == before["Hash"]
        assert float(placed["Translate"][1]) == pytest.approx(float(before["Translate"][1]) + drops.FLOOR_LIFT)
        placed["Gyaml"], placed["Translate"] = before["Gyaml"], before["Translate"]
        assert byml.same(after, banc[path])


def test_a_foreign_placement_at_a_rupee_without_a_named_pickup_is_refused(monkeypatch):
    admit(monkeypatch)
    world, settings, census, definitions, banc, data = rupee_case()
    for given in (None, {"Other": "Obj_Clawshot_AP_000"}):
        _, step = rupees.seed_setup(
            world, settings, census, definitions, {}, banc=banc, game_data=data, location_pickups=given
        )
        with pytest.raises(PatchError, match="no pickup named for this location"):
            step({"Green A": FOREIGN, "Blue B": "Rupees (5)"})


def test_the_repository_table_admits_both_items_at_rupee_spots():
    world, settings, census, definitions, banc, data = rupee_case()
    effective, _ = rupees.seed_setup(world, settings, census, definitions, {}, banc=banc, game_data=data)
    assert {NOTHING, FOREIGN} <= set(effective.location_type_items["Rupee"])  # the rows of WP14


def gift_step(foreign_actors):
    defs = [Definition(s.id, "npc_gift", "", "n", s.vanilla_item, "Test Check") for s in STEPS]
    actors = item_actors.loads('[items]\nOld = { actor = "Item_Old" }\n')
    rules = {"Test Check": gifts.Rule("Test Check", "swap")}
    return gifts.seed_step(
        ["Test Check"],
        STEPS,
        defs,
        rules,
        actors,
        {"Test Check": "Old"},
        {FLOW: "flow.bfevfl"},
        foreign_actors=foreign_actors,
    )


@pytest.mark.parametrize(
    ("item", "actor"),
    [(NOTHING, "Item_Clawshot_Nothing"), (FOREIGN, "Item_Clawshot_AP_002")],
    ids=["nothing", "foreign"],
)
def test_a_shuffled_gift_holding_a_custom_item_gives_the_custom_actor(item, actor):
    step = gift_step({"Test Check": "Item_Clawshot_AP_002"})
    out = step({"Test Check": item})
    fc = evfl.read(out["flow.bfevfl"](evfl.write(EventFlowFile(FLOW, flowchart=flowchart())))).flowchart
    assert fc.events[1].params["ActorName"] == fc.events[4].params["ActorName"] == actor


def test_a_foreign_gift_without_a_named_player_and_item_is_refused():
    for given in (None, {"Other": "Item_Clawshot_AP_000"}):
        with pytest.raises(PatchError, match="no player and item named for this location"):
            gift_step(given)({"Test Check": FOREIGN})
