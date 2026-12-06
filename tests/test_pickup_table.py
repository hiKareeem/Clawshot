"""The world-pickups compatibility table (plan task 4: spec 1.1, 1.4, 7.1; A4.1, A4.2).

Synthetic: the real data file holds only names and evidence, and the validation cases are tables built in code. The
expected palettes below are frozen from the code at ``6d19b05`` (before the table existed), so the later rewrite that
derives the palettes from the table (plan task 5) is checked against today's values, not against itself.
"""

import copy

import pytest

from clawshot.generate import Settings
from clawshot.patch import drops, getitem, ocarina_pickup, pickup_builder, pickup_table, rupees, songs, tokens
from clawshot.patch import items as item_actors
from clawshot.patch.pickup_table import GRANT_TYPES, Table
from clawshot.patch.plan import PatchError
from clawshot.world.load import build_world

FLOOR_KINDS = ("BossHeart", "Freestanding", "Rupee")
NATIVE_FIVE = {
    "Heart Container": "Obj_Heart_Container",
    "Piece of Heart": "Obj_Heart_Piece",
    "Deku Shield": "Obj_Shield_Deku",
    "Hylian Shield": "Obj_Shield_Hylian",
    "Rupees (20)": "Obj_Rupee_Red",
}
SONGS = {
    "Bolero of Fire": "Obj_Clawshot_Melody_FireBolero",
    "Eponas Song": "Obj_Clawshot_Melody_EponaSong",
    "Minuet of Forest": "Obj_Clawshot_Melody_ForestMinuet",
    "Nocturne of Shadow": "Obj_Clawshot_Melody_ShadowNocturne",
    "Prelude of Light": "Obj_Clawshot_Melody_LightPrelude",
    "Requiem of Spirit": "Obj_Clawshot_Melody_SpiritRequiem",
    "Sarias Song": "Obj_Clawshot_Melody_SariaSong",
    "Serenade of Water": "Obj_Clawshot_Melody_WaterSerenade",
    "Song of Storms": "Obj_Clawshot_Melody_StormSong",
    "Song of Time": "Obj_Clawshot_Melody_TimeSong",
    "Suns Song": "Obj_Clawshot_Melody_SunSong",
    "Zeldas Lullaby": "Obj_Clawshot_Melody_ZeldaLullaby",
}
TIME = {"Ocarina of Time": "Obj_Clawshot_Ocarina_Time"}
FAIRY = {"Fairy Ocarina": "Obj_Clawshot_Ocarina_Fairy"}
COLOURS = {
    "Rupee (1)": "Obj_Rupee_Green",
    "Rupees (20)": "Obj_Rupee_Red",
    "Rupees (5)": "Obj_Rupee_Blue",
    "Rupees (50)": "Obj_Rupee_Purple",
}
BOOMERANG = {"Boomerang": "Obj_Clawshot_Item_Boomerang"}
HAMMER = {"Megaton Hammer": "Obj_Clawshot_Item_Hammer"}  # a generated single item, admitted at the three floor kinds

# Phase 2 (plan tasks 10 and 11): admitted by the rows of WP13 (at Rupee), WP17 and WP18 (heart pieces and boss
# hearts, one played row per build type) and WP14 and WP18 (the custom items).
P2_ITEMS = {
    "Iron Boots": "Obj_Clawshot_Item_HeavyBoot",
    "Hover Boots": "Obj_Clawshot_Item_HoverBoot",
    "Mirror Shield": "Obj_Clawshot_Item_Shield_Mirror",
    "Kokiri Sword": "Obj_Clawshot_Item_Sword_Kokiri",
    "Biggoron Sword": "Obj_Clawshot_Item_Sword_Biggoron",
    "Lens of Truth": "Obj_Clawshot_Item_GlassTruth",
    "Stone of Agony": "Obj_Clawshot_Item_AgonyStone",
    "Dins Fire": "Obj_Clawshot_Item_DinFire",
    "Farores Wind": "Obj_Clawshot_Item_FaroreWind",
    "Nayrus Love": "Obj_Clawshot_Item_NayruLove",
    "Double Defense": "Obj_Clawshot_Item_FairyBless_DefenseDouble",
    "Ice Arrows": "Obj_Clawshot_Item_Arrow_Ice",
    "Light Arrows": "Obj_Clawshot_Item_Arrow_Light",
}
TUNICS = {"Goron Tunic": "Obj_Armor_Goron", "Zora Tunic": "Obj_Armor_Zora"}  # the game's own floor actors
NOTHING = {"Nothing": "Obj_Clawshot_Nothing"}
FOREIGN = {"Archipelago Item": "Obj_Clawshot_AP"}  # one entry for the per-location family

# The ceilings of the table as shipped, songs = anywhere and every item in the world, in the order the code builds them
# (the order reaches the effective settings string: generate/fill.py Settings.overrides, location_type_items).
# Frozen from the code at 6d19b05, then extended by the table's later admissions (the Fairy Ocarina at Freestanding
# and Rupee; the Boomerang and the Megaton Hammer at all three floor kinds; phase 2 at all three). The custom items
# are in the table's palettes (CUSTOM_AT) but in no world of these tests, so floor_items leaves them out.
CUSTOM_AT = dict.fromkeys(("BossHeart", "Freestanding", "Rupee"), {**NOTHING, **FOREIGN})
TODAY_PALETTES = {
    # drops.floor_items(kind="BossHeart")
    "BossHeart": list({**NATIVE_FIVE, **TIME, **FAIRY, **SONGS, **BOOMERANG, **HAMMER, **P2_ITEMS, **TUNICS}.items()),
    # drops.floor_items(kind="Freestanding")
    "Freestanding": list(
        {**NATIVE_FIVE, **TIME, **FAIRY, **SONGS, **BOOMERANG, **HAMMER, **P2_ITEMS, **TUNICS}.items()
    ),
    # rupees.seed_setup: {**rupees.ITEMS, **drops.floor_items(kind="Rupee")}
    "Rupee": list(
        {
            **COLOURS,
            **{k: v for k, v in NATIVE_FIVE.items() if k not in COLOURS},
            **TUNICS,
            **TIME,
            **FAIRY,
            **SONGS,
            **BOOMERANG,
            **HAMMER,
            **P2_ITEMS,
        }.items()
    ),
}
TODAY_RUPEE_ITEMS = {**COLOURS, **NATIVE_FIVE, **TUNICS}  # rupees.ITEMS
# Raw writer acceptance: drops.PICKUPS; freestanding.changes' accepted; rupees.PICKUPS.
_WORLD_ONLY = {*TIME.values(), *FAIRY.values(), *SONGS.values(), *BOOMERANG.values(), *HAMMER.values()}
_PHASE_TWO_FLOOR = {*P2_ITEMS.values(), *TUNICS.values(), *NOTHING.values(), *FOREIGN.values()}
TODAY_ACTORS = {
    "BossHeart": frozenset({*NATIVE_FIVE.values(), *_WORLD_ONLY, *_PHASE_TWO_FLOOR}),
    "Freestanding": frozenset({*NATIVE_FIVE.values(), *_WORLD_ONLY, *_PHASE_TWO_FLOOR}),
    "Rupee": frozenset(
        {
            *COLOURS.values(),
            *NATIVE_FIVE.values(),
            *_WORLD_ONLY,
            *TUNICS.values(),
            *P2_ITEMS.values(),
            *NOTHING.values(),
            *FOREIGN.values(),
        }
    ),
}
# Phase 2 (plan task 10): the generated entries, lifted like every generated actor.
PHASE_TWO = frozenset(
    "Obj_Clawshot_" + actor
    for actor in (
        "Item_HeavyBoot",
        "Item_HoverBoot",
        "Item_Shield_Mirror",
        "Item_Sword_Kokiri",
        "Item_Sword_Biggoron",
        "Item_GlassTruth",
        "Item_AgonyStone",
        "Item_DinFire",
        "Item_FaroreWind",
        "Item_NayruLove",
        "Item_FairyBless_DefenseDouble",
        "Item_Arrow_Ice",
        "Item_Arrow_Light",
    )
)
TODAY_LIFTED = (
    frozenset({*TIME.values(), *FAIRY.values(), *SONGS.values(), *BOOMERANG.values(), *HAMMER.values()})
    | PHASE_TWO
    | {"Obj_Clawshot_Nothing", "Obj_Clawshot_AP"}  # plan task 11: the custom items' entries
)  # drops.LIFTED

TABLE = pickup_table.table()


def every_item_world():
    names = set(item_actors.load().actors) | set(TODAY_RUPEE_ITEMS) | set(BOOMERANG)
    return build_world(
        {
            "start": "Root",
            "goal": "True",
            "items": {item: {} for item in sorted(names)},
            "regions": [
                {
                    "name": "Root",
                    "locations": {"Chest": {"type": "Chest", "vanilla": "Heart Container", "rule": "True"}},
                }
            ],
        }
    )


# 4.1 / spec 1.1


def test_every_item_has_a_grant_type_and_a_representation():
    assert TABLE.items
    for entry in TABLE.items.values():
        assert entry.grant in GRANT_TYPES, entry
        assert entry.representation in ("native", "generated"), entry
        assert entry.world_actor and entry.actor, entry


def test_every_location_type_declares_the_grant_types_its_adapter_provides():
    assert tuple(TABLE.location_types) == (*FLOOR_KINDS, "Gift")  # Gift: the custom items only (plan task 11)
    for kind in TABLE.location_types.values():
        assert kind.provides and kind.provides <= set(GRANT_TYPES), kind


def test_every_admitted_entry_cites_its_evidence():
    for entry in TABLE.items.values():
        for kind, evidence in {**entry.admitted, **entry.trial}.items():
            assert kind in TABLE.location_types
            assert isinstance(evidence, str) and len(evidence.strip()) > 20, (entry.name, kind, evidence)


def test_grant_types_are_the_closed_set():
    assert GRANT_TYPES == ("single", "equipment", "bundle", "bottle", "progressive", "foreign")


# A4.1: the first content reproduces today's admissions


@pytest.mark.parametrize("kind", FLOOR_KINDS)
def test_each_palette_reproduces_todays_ceiling(kind):
    assert TABLE.palette(kind) == {**dict(TODAY_PALETTES[kind]), **CUSTOM_AT[kind]}


@pytest.mark.parametrize("kind", ["BossHeart", "Freestanding"])
def test_the_floor_palettes_keep_todays_order(kind):
    assert list(TABLE.palette(kind).items()) == [*TODAY_PALETTES[kind], *CUSTOM_AT[kind].items()]


def test_the_rupee_ceiling_is_29_items_with_songs_on_songs_and_41_anywhere():
    palette = TABLE.palette("Rupee")
    assert len(palette) == 41  # 24 of phase 1, 13 + 2 tunics of phase 2, the 2 custom items
    assert len({item: a for item, a in palette.items() if TABLE.items[item].actor not in getitem.SONG_MODELS}) == 29


@pytest.mark.parametrize("kind", FLOOR_KINDS)
def test_each_kind_accepts_todays_writer_actors(kind):
    assert TABLE.actors(kind) == TODAY_ACTORS[kind]


def test_no_entry_is_on_trial_any_more():
    assert not [e.name for e in TABLE.items.values() if e.trial]
    for kind in FLOOR_KINDS:
        assert TABLE.palette(kind, trial=True) == TABLE.palette(kind)
        assert TABLE.actors(kind, trial=True) == TABLE.actors(kind)


def test_the_boomerang_is_admitted_at_all_three_floor_kinds():
    for kind in FLOOR_KINDS:
        assert "Boomerang" in TABLE.palette(kind)
        assert BOOMERANG["Boomerang"] in TABLE.actors(kind)
    assert set(TABLE.items["Boomerang"].admitted) == set(FLOOR_KINDS)
    assert TABLE.items["Boomerang"].trial == {}


def test_lifted_actors_are_todays():
    assert TABLE.lifted_actors() == TODAY_LIFTED


def test_ocarinas_per_kind_are_todays():
    for ocarina, item in (("Item_Ocarina_Fairy", "Fairy Ocarina"), ("Item_Ocarina_Time", "Ocarina of Time")):
        floors = tuple(kind for kind in ocarina_pickup.KINDS[ocarina] if kind in FLOOR_KINDS)
        assert tuple(TABLE.items[item].admitted) == floors


def test_megaton_hammer_is_a_generated_single_entry_admitted_at_the_floor_kinds():
    entry = TABLE.items["Megaton Hammer"]
    assert (entry.actor, entry.grant, entry.representation, entry.builder) == (
        "Item_Hammer",
        "single",
        "generated",
        "item",
    )
    assert entry.world_actor == HAMMER["Megaton Hammer"]
    assert set(entry.admitted) == set(FLOOR_KINDS) and entry.trial == {}
    for kind in FLOOR_KINDS:
        assert "Megaton Hammer" in TABLE.palette(kind)
        assert HAMMER["Megaton Hammer"] in TABLE.actors(kind)


def test_the_frozen_expectations_are_the_current_writers():
    """The literals above are today's code; this keeps them honest while both exist."""
    world = every_item_world()
    actors = item_actors.load()
    anywhere = Settings(songs="anywhere")
    assert list(drops.floor_items(world, anywhere, actors, kind="BossHeart").items()) == TODAY_PALETTES["BossHeart"]
    assert (
        list(drops.floor_items(world, anywhere, actors, kind="Freestanding").items())
        == (TODAY_PALETTES["Freestanding"])
    )
    rupee = {**rupees.ITEMS, **drops.floor_items(world, anywhere, actors, kind="Rupee")}
    assert list(rupee.items()) == TODAY_PALETTES["Rupee"]
    assert rupees.ITEMS == TODAY_RUPEE_ITEMS
    assert TODAY_ACTORS["BossHeart"] == drops.PICKUPS
    assert TODAY_ACTORS["Rupee"] == rupees.PICKUPS
    assert drops.LIFTED == TODAY_LIFTED


# 1.4: a pairing the table does not admit is refused, naming item, location type and the missing capability


@pytest.mark.parametrize(
    ("item", "kind", "missing"),
    [
        ("Rupee (1)", "BossHeart", "no evidence"),
        ("Rupee (1)", "Freestanding", "no evidence"),
        ("Piece of Heart", "Token", "unknown location type"),
    ],
)
def test_an_unadmitted_pairing_is_refused_with_item_type_and_capability(item, kind, missing):
    with pytest.raises(PatchError) as refused:
        TABLE.require(item, kind)
    message = str(refused.value)
    assert item in message and kind in message and missing in message, message


def test_a_grant_type_the_adapter_lacks_is_named():
    data = base()
    data["location_types"]["Dummy"] = {"provides": ["single"]}
    with pytest.raises(PatchError) as refused:
        pickup_table.parse(data).require("Rupees (5)", "Dummy")
    message = str(refused.value)
    assert "Rupees (5)" in message and "Dummy" in message and "grant type 'bundle'" in message, message


def test_an_admitted_pairing_returns_its_entry():
    assert TABLE.require("Ocarina of Time", "Rupee").world_actor == TIME["Ocarina of Time"]
    assert TABLE.require("Boomerang", "Freestanding").world_actor == BOOMERANG["Boomerang"]
    assert TABLE.require("Megaton Hammer", "Rupee").world_actor == HAMMER["Megaton Hammer"]
    assert TABLE.require("Fairy Ocarina", "Freestanding").world_actor == FAIRY["Fairy Ocarina"]
    assert TABLE.require_actor("Obj_Clawshot_Ocarina_Fairy", "BossHeart").name == "Fairy Ocarina"
    assert TABLE.require_actor("Obj_Clawshot_Item_Boomerang", "Freestanding").name == "Boomerang"


@pytest.mark.parametrize(
    ("actor", "kind", "missing"),
    [
        ("Obj_Rupee_Green", "Freestanding", "no evidence"),
        ("Obj_Rupee_Green", "BossHeart", "no evidence"),
        ("Obj_Arrow_Fire", "BossHeart", "no table item"),
        ("Item_Ocarina_Fairy", "BossHeart", "no table item"),
        ("Item_Melody_ZeldaLullaby", "Freestanding", "no table item"),
        ("Obj_Heart_Piece", "Token", "unknown location type"),
    ],
)
def test_a_raw_writer_actor_outside_the_table_is_refused(actor, kind, missing):
    with pytest.raises(PatchError) as refused:
        TABLE.require_actor(actor, kind)
    message = str(refused.value)
    assert actor in message and kind in message and missing in message, message


# 7.1: what a future adapter reads per item


def test_generated_names_are_derived_from_the_grant():
    for entry in TABLE.items.values():
        if entry.generated:
            assert entry.world_actor == pickup_table.generated_name(entry.actor)
            assert entry.world_actor.startswith(tokens.GENERATED_PREFIX)
    assert {i: TABLE.items[i].world_actor for i in SONGS} == {i: songs.pickup_name(TABLE.items[i].actor) for i in SONGS}
    assert {TABLE.items[i].actor: TABLE.items[i].world_actor for i in (*TIME, *FAIRY)} == ocarina_pickup.PICKUPS
    assert {TABLE.items["Boomerang"].actor: TABLE.items["Boomerang"].world_actor} == {
        "Item_Boomerang": "Obj_Clawshot_Item_Boomerang"
    }
    assert pickup_table.generated_name("Item_Hammer") == "Obj_Clawshot_Item_Hammer"
    assert pickup_table.generated_name("Item_Hammer") == pickup_table.generated_name("Item_Hammer")


def test_the_glow_user_is_the_one_the_builders_write():
    for item in SONGS:
        assert TABLE.items[item].glow_user == songs.user_name(TABLE.items[item].actor)
    for item in (*TIME, *FAIRY):
        assert TABLE.items[item].glow_user == pickup_builder.glow_user(TABLE.items[item].actor)
    assert TABLE.items["Boomerang"].glow_user == "Clawshot_Item_Boomerang"
    for item in NATIVE_FIVE:
        assert TABLE.items[item].glow_user is None


def test_lift_and_body_follow_the_representation():
    for entry in TABLE.items.values():
        assert entry.lifted == entry.generated
        assert entry.body == (songs.PICKUP_DONOR if entry.generated else entry.world_actor)
    assert TABLE.items["Piece of Heart"].body == "Obj_Heart_Piece" and not TABLE.items["Piece of Heart"].lifted


def test_the_canonical_grant_amount_and_packs():
    assert TABLE.items["Boomerang"].actor == "Item_Boomerang"
    assert {TABLE.items[i].actor for i in SONGS} == set(getitem.SONG_MODELS)
    assert TABLE.items["Ocarina of Time"].actor == ocarina_pickup.TIME
    assert TABLE.items["Fairy Ocarina"].actor == ocarina_pickup.FAIRY
    for entry in TABLE.items.values():
        assert entry.amount == pickup_table.NATIVE_AMOUNT
        assert entry.pack == getitem.pack_path(entry.world_actor)
        assert entry.native_pack == getitem.pack_path(entry.actor)
    assert TABLE.items["Rupees (20)"].grant == "bundle" and TABLE.items["Rupee (1)"].grant == "single"
    assert TABLE.items["Hylian Shield"].grant == "equipment"


def test_the_table_is_loaded_once_and_is_deterministic():
    assert pickup_table.table() is TABLE
    assert pickup_table.load() == TABLE
    with pytest.raises((AttributeError, TypeError)):
        TABLE.items["Boomerang"].grant = "bundle"  # frozen


# A4.2: the loader validates the file


def base():
    """A small valid table, as parsed TOML."""
    return {
        "location_types": {
            "Freestanding": {"provides": ["single", "equipment", "bundle"]},
            "Rupee": {"provides": ["single", "equipment", "bundle"]},
        },
        "items": {
            "Piece of Heart": {
                "actor": "Obj_Heart_Piece",
                "grant": "single",
                "representation": "native",
                "world_actor": "Obj_Heart_Piece",
                "admitted": {"Freestanding": "the vanilla heart piece, synthetic evidence for a test"},
            },
            "Rupees (5)": {
                "actor": "Obj_Rupee_Blue",
                "grant": "bundle",
                "representation": "native",
                "world_actor": "Obj_Rupee_Blue",
                "admitted": {"Rupee": "synthetic evidence for a test, a native blue rupee"},
            },
            "Boomerang": {
                "actor": "Item_Boomerang",
                "grant": "single",
                "representation": "generated",
                "trial": {"Freestanding": "synthetic evidence for a test, a private trial"},
            },
        },
    }


def test_the_synthetic_base_table_loads():
    table = pickup_table.parse(base())
    assert isinstance(table, Table)
    assert table.palette("Freestanding", trial=True) == {
        "Piece of Heart": "Obj_Heart_Piece",
        "Boomerang": "Obj_Clawshot_Item_Boomerang",
    }


def _set(path, value):
    def mutate(data):
        node = data
        for key in path[:-1]:
            node = node[key]
        if value is DELETE:
            del node[path[-1]]
        else:
            node[path[-1]] = value

    return mutate


DELETE = object()
REFUSALS = {
    "unknown grant type": (_set(("items", "Piece of Heart", "grant"), "heart"), "unknown grant type 'heart'"),
    "unknown provided grant type": (
        _set(("location_types", "Rupee", "provides"), ["single", "coins"]),
        "unknown grant type 'coins'",
    ),
    "location type without provides": (_set(("location_types", "Rupee", "provides"), []), "provides no grant type"),
    "unknown location type admitted": (
        _set(("items", "Piece of Heart", "admitted", "Pot"), "synthetic evidence for a test"),
        "unknown location type 'Pot'",
    ),
    "unknown location type in trial": (
        _set(("items", "Boomerang", "trial", "BossHeart"), "synthetic evidence for a test"),
        "unknown location type 'BossHeart'",
    ),
    "admitted without evidence": (_set(("items", "Piece of Heart", "admitted", "Freestanding"), "  "), "evidence"),
    "trial without evidence": (_set(("items", "Boomerang", "trial", "Freestanding"), ""), "evidence"),
    "evidence not text": (_set(("items", "Piece of Heart", "admitted", "Freestanding"), True), "evidence"),
    "world actor for a generated item": (
        _set(("items", "Boomerang", "world_actor"), "Obj_Clawshot_Item_Boomerang"),
        "generated item names no world_actor",
    ),
    "generated name override": (_set(("items", "Boomerang", "name"), "Obj_Boomerang_Custom"), "unknown key 'name'"),
    "native without world actor": (_set(("items", "Piece of Heart", "world_actor"), DELETE), "needs a world_actor"),
    "unknown representation": (_set(("items", "Piece of Heart", "representation"), "drawn"), "representation"),
    "missing grant": (_set(("items", "Piece of Heart", "grant"), DELETE), "grant"),
    "unknown item": (
        _set(("items", "Hearty Radish"), copy.deepcopy(base()["items"]["Piece of Heart"])),
        "unknown item 'Hearty Radish'",
    ),
    "grant type not provided": (
        _set(("location_types", "Rupee", "provides"), ["single", "equipment"]),
        "does not provide grant type 'bundle'",
    ),
    "duplicate world actor": (
        _set(("items", "Rupees (5)", "world_actor"), "Obj_Heart_Piece"),
        "world actor 'Obj_Heart_Piece'",
    ),
    "unknown section": (_set(("pots",), {}), "unknown section"),
}


@pytest.mark.parametrize("case", sorted(REFUSALS))
def test_the_loader_refuses_an_invalid_table(case):
    mutate, message = REFUSALS[case]
    data = base()
    mutate(data)
    with pytest.raises(PatchError, match="world_pickups.toml|<test>|compatibility table") as refused:
        pickup_table.parse(data, source="<test>")
    assert message in str(refused.value), str(refused.value)
