"""The world-pickups compatibility table (plan task 4: spec 1.1, 1.4, 7.1; A4.1, A4.2).

Synthetic: the real data file holds only names and evidence, and the validation cases are tables built in code. The
expected palettes below are frozen from the code at ``6d19b05`` (before the table existed), so the later rewrite that
derives the palettes from the table (plan task 5) is checked against today's values, not against itself.
"""

import copy
import tomllib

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
# Plan 23.6 (W50, W53, W54): a native item away from the location types where the game's own actor stands is its
# variant on the generated body, "Obj_Clawshot_" + the floor actor without "Obj_" (+ the contract suffix at a rupee
# spot). The Zora Tunic has one since W56 (the builder counts the effective grant of its pouch chain, not the Goron
# Tunic's it inherits); the red rupee since plan task 12 (a bundle keeping its grant, [builders.native_bundle]).
NATIVE_AT_HEARTS = {
    **NATIVE_FIVE,
    "Deku Shield": "Obj_Clawshot_Shield_Deku",
    "Hylian Shield": "Obj_Clawshot_Shield_Hylian",
    "Rupees (20)": "Obj_Clawshot_Rupee_Red",
}
TUNICS_AT_HEARTS = {"Goron Tunic": "Obj_Clawshot_Armor_Goron", "Zora Tunic": "Obj_Clawshot_Armor_Zora"}
NATIVE_AT_RUPEE = {  # at_rupee() below adds the touch-and-fetch suffix to the hearts' variants
    **NATIVE_FIVE,
    "Heart Container": "Obj_Clawshot_Heart_Container",
    "Piece of Heart": "Obj_Clawshot_Heart_Piece",
}
VARIANTS = {"Obj_Clawshot_Shield_Deku", "Obj_Clawshot_Shield_Hylian", "Obj_Clawshot_Armor_Goron"} | {
    "Obj_Clawshot_Armor_Zora",  # W56
    "Obj_Clawshot_Rupee_Red",  # plan task 12
    "Obj_Clawshot_Heart_Container_TouchFetch",
    "Obj_Clawshot_Heart_Piece_TouchFetch",
}
NOTHING = {"Nothing": "Obj_Clawshot_Nothing"}
FOREIGN = {"Archipelago Item": "Obj_Clawshot_AP"}  # one entry for the per-location family
# Plan task 12 (12.6): the ammo bundles and the fixed capacities, generated, admitted at the three floor kinds after
# runs WP31 and WP32 (BBender, 2026-12-09), in the table after the tunics.
P3_ITEMS = {
    "Arrows (5)": "Obj_Clawshot_ArrowBundle_Medium",
    "Arrows (10)": "Obj_Clawshot_ArrowBundle_Large",
    "Bombs (5)": "Obj_Clawshot_Item_BombBundle_Small",
    "Bombchus (5)": "Obj_Clawshot_Item_BombchuBundle_Small",
    "Deku Nuts (5)": "Obj_Clawshot_TBox_DekuNutBundle",
    "Deku Stick (1)": "Obj_Clawshot_Item_DekuStickBundle_Small",
    "Deku Nut Capacity": "Obj_Clawshot_Item_NutBag_Medium",
    "Deku Stick Capacity": "Obj_Clawshot_Item_StickBag_Medium",
}
# Plan task 13 (13.4): the bottles, generated, admitted at the three floor kinds after run WP35 (BBender, 2026-12-10
# and 11), last in the table.
P4_ITEMS = {"Bottle": "Obj_Clawshot_Item_Bottle", "Bottle with Milk": "Obj_Clawshot_Item_Bottle_Milk"}
# Plan task 16: the eight progressive chains, each its first tier's pickup, admitted at the three floor kinds after
# runs wp39b to wp44k (BBender, 2026-12-21 and 22), in the table after the bottles.
P5_ITEMS = {
    "Progressive Hookshot": "Obj_Clawshot_Item_Hookshot",
    "Progressive Strength": "Obj_Clawshot_Item_Gauntlet_Goron",
    "Progressive Scale": "Obj_Clawshot_Item_Scale_Silver",
    "Progressive Wallet": "Obj_Clawshot_Item_Wallet_Medium",
    "Progressive Bomb Bag": "Obj_Clawshot_Item_BombBag_Small",
    "Progressive Quiver": "Obj_Clawshot_Item_Range_Bow",
    "Progressive Slingshot": "Obj_Clawshot_Item_Range_SlingShot",
    "Progressive Magic": "Obj_Clawshot_Item_FairyBless_MP",
}

# The ceilings of the table as shipped, songs = anywhere and every item in the world, in the order the code builds them
# (the order reaches the effective settings string: generate/fill.py Settings.overrides, location_type_items).
# Frozen from the code at 6d19b05, then extended by the table's later admissions (the Fairy Ocarina at Freestanding
# and Rupee; the Boomerang and the Megaton Hammer at all three floor kinds; phase 2 at all three; plan task 12 at all
# three). The custom items are in the table's palettes (CUSTOM_AT) but in no world of these tests, so floor_items leaves
# them out.
# Plan 23.6 (W49, W51): a generated item's actor at a rupee spot is its touch-and-fetch actor; at the heart spots its
# plain-named one (button, not fetchable). A native item is the game's own actor where it is native_at, else its
# variant (W50, W53: NATIVE_AT_HEARTS, TUNICS_AT_HEARTS, NATIVE_AT_RUPEE above).
TOUCH_FETCH = "_TouchFetch"


def at_rupee(palette: dict) -> dict:
    """``palette`` with each generated actor named for the Rupee contract."""
    return {item: a + TOUCH_FETCH if a.startswith("Obj_Clawshot_") else a for item, a in palette.items()}


CUSTOM_AT = {
    "BossHeart": {**NOTHING, **FOREIGN},
    "Freestanding": {**NOTHING, **FOREIGN},
    "Rupee": at_rupee({**NOTHING, **FOREIGN}),
}
TODAY_PALETTES = {
    # drops.floor_items(kind="BossHeart")
    "BossHeart": list(
        {
            **NATIVE_AT_HEARTS,
            **TIME,
            **FAIRY,
            **SONGS,
            **BOOMERANG,
            **HAMMER,
            **P2_ITEMS,
            **TUNICS_AT_HEARTS,
            **P3_ITEMS,
            **P4_ITEMS,
            **P5_ITEMS,
        }.items()
    ),
    # drops.floor_items(kind="Freestanding")
    "Freestanding": list(
        {
            **NATIVE_AT_HEARTS,
            **TIME,
            **FAIRY,
            **SONGS,
            **BOOMERANG,
            **HAMMER,
            **P2_ITEMS,
            **TUNICS_AT_HEARTS,
            **P3_ITEMS,
            **P4_ITEMS,
            **P5_ITEMS,
        }.items()
    ),
    # rupees.seed_setup: {**rupees.ITEMS, **drops.floor_items(kind="Rupee")}
    "Rupee": list(
        at_rupee(
            {
                **COLOURS,
                **{k: v for k, v in NATIVE_AT_RUPEE.items() if k not in COLOURS},
                **TUNICS,
                **TIME,
                **FAIRY,
                **SONGS,
                **BOOMERANG,
                **HAMMER,
                **P2_ITEMS,
                **P3_ITEMS,
                **P4_ITEMS,
                **P5_ITEMS,
            }
        ).items()
    ),
}
TODAY_RUPEE_ITEMS = {**COLOURS, **at_rupee(NATIVE_AT_RUPEE), **TUNICS}  # rupees.ITEMS
# Raw writer acceptance: drops.PICKUPS; freestanding.changes' accepted; rupees.PICKUPS.
_WORLD_ONLY = {*TIME.values(), *FAIRY.values(), *SONGS.values(), *BOOMERANG.values(), *HAMMER.values()}
_HEART_PHASE_TWO = {*P2_ITEMS.values(), *TUNICS_AT_HEARTS.values(), *NOTHING.values(), *FOREIGN.values()}
TODAY_ACTORS = {
    "BossHeart": frozenset(
        {
            *NATIVE_AT_HEARTS.values(),
            *_WORLD_ONLY,
            *_HEART_PHASE_TWO,
            *P3_ITEMS.values(),
            *P4_ITEMS.values(),
            *P5_ITEMS.values(),
        }
    ),
    "Freestanding": frozenset(
        {
            *NATIVE_AT_HEARTS.values(),
            *_WORLD_ONLY,
            *_HEART_PHASE_TWO,
            *P3_ITEMS.values(),
            *P4_ITEMS.values(),
            *P5_ITEMS.values(),
        }
    ),
    "Rupee": frozenset(
        {
            *COLOURS.values(),
            *at_rupee(NATIVE_AT_RUPEE).values(),
            *(actor + TOUCH_FETCH for actor in _WORLD_ONLY),
            *TUNICS.values(),
            *(actor + TOUCH_FETCH for actor in P2_ITEMS.values()),
            *(actor + TOUCH_FETCH for actor in P3_ITEMS.values()),
            *(actor + TOUCH_FETCH for actor in P4_ITEMS.values()),
            *(actor + TOUCH_FETCH for actor in P5_ITEMS.values()),
            *(actor + TOUCH_FETCH for actor in NOTHING.values()),
            *(actor + TOUCH_FETCH for actor in FOREIGN.values()),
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
# Plan task 12: the ammo bundles and the fixed capacities, lifted like every generated actor.
PHASE_THREE = frozenset(
    "Obj_Clawshot_" + name
    for name in (
        "ArrowBundle_Medium",
        "ArrowBundle_Large",
        "Item_BombBundle_Small",
        "Item_BombchuBundle_Small",
        "TBox_DekuNutBundle",
        "Item_DekuStickBundle_Small",
        "Item_NutBag_Medium",
        "Item_StickBag_Medium",
    )
)
# Plan task 13: the bottles' entries. The lift is listed for every generated entry, admitted anywhere or not.
PHASE_FOUR = frozenset({"Obj_Clawshot_Item_Bottle", "Obj_Clawshot_Item_Bottle_Milk"})
# Plan task 15: the progressive chains' entries, their first tiers' pickups (admitted at the floor kinds, task 16).
PHASE_FIVE = frozenset(
    "Obj_Clawshot_" + name
    for name in (
        "Item_Hookshot",
        "Item_Gauntlet_Goron",
        "Item_Scale_Silver",
        "Item_Wallet_Medium",
        "Item_BombBag_Small",
        "Item_Range_Bow",
        "Item_Range_SlingShot",
        "Item_FairyBless_MP",
    )
)
_PLAIN_LIFTED = (
    frozenset({*TIME.values(), *FAIRY.values(), *SONGS.values(), *BOOMERANG.values(), *HAMMER.values()})
    | PHASE_TWO
    | PHASE_THREE
    | PHASE_FOUR
    | PHASE_FIVE
    | {"Obj_Clawshot_Nothing", "Obj_Clawshot_AP"}  # plan task 11: the custom items' entries
)
# drops.LIFTED: both contracts of every generated actor, and the native items' variants (plan 23.6)
TODAY_LIFTED = _PLAIN_LIFTED | {actor + TOUCH_FETCH for actor in _PLAIN_LIFTED} | VARIANTS

TABLE = pickup_table.table()


def every_item_world():
    names = set(item_actors.load().actors) | set(TODAY_RUPEE_ITEMS) | set(BOOMERANG) | set(P5_ITEMS)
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


def test_the_rupee_ceiling_is_47_items_with_songs_on_songs_and_59_anywhere():
    palette = TABLE.palette("Rupee")
    # phase 1: 24; phase 2: 13 + 2 tunics; phase 3: 8; the 2 bottles; the 8 chains; the 2 custom items
    assert len(palette) == 59
    assert len({item: a for item, a in palette.items() if TABLE.items[item].actor not in getitem.SONG_MODELS}) == 47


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
        assert TABLE.world_actor(TABLE.items["Boomerang"], kind) in TABLE.actors(kind)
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
        assert TABLE.world_actor(entry, kind) in TABLE.actors(kind)
    assert TABLE.world_actor(entry, "Rupee") == HAMMER["Megaton Hammer"] + TOUCH_FETCH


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
    data["location_types"]["Dummy"] = {"provides": ["single"], "collection": {**CONTRACT, "evidence": "synthetic"}}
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
    # plan task 12: a floor actor as the grant drops its Obj_, as a native item's variant does
    assert pickup_table.generated_name("Obj_ArrowBundle_Medium") == "Obj_Clawshot_ArrowBundle_Medium"
    assert pickup_table.generated_name("TBox_DekuNutBundle") == "Obj_Clawshot_TBox_DekuNutBundle"


def test_the_glow_user_is_the_one_the_builders_write():
    for item in SONGS:
        assert TABLE.items[item].glow_user == songs.user_name(TABLE.items[item].actor)
    for item in (*TIME, *FAIRY):
        assert TABLE.items[item].glow_user == pickup_builder.glow_user(TABLE.items[item].actor)
    assert TABLE.items["Boomerang"].glow_user == "Clawshot_Item_Boomerang"
    for item, actor in NATIVE_FIVE.items():  # a native item's variants share one glow user (plan 23.6)
        assert TABLE.items[item].glow_user == "Clawshot_" + actor.removeprefix("Obj_")
    assert TABLE.items["Goron Tunic"].glow_user == "Clawshot_Armor_Goron"
    assert TABLE.items["Zora Tunic"].glow_user == "Clawshot_Armor_Zora"  # W56: its variant's own light


def test_lift_and_body_follow_the_representation():
    for entry in TABLE.items.values():
        assert TABLE.lifted(entry.world_actor) == entry.generated  # the game's own actor is never lifted
        assert entry.body == (songs.PICKUP_DONOR if entry.generated else entry.world_actor)
    assert TABLE.items["Piece of Heart"].body == "Obj_Heart_Piece" and not TABLE.lifted("Obj_Heart_Piece")
    for variant in VARIANTS:  # a native item's variant stands on the generated body and is lifted like it
        assert TABLE.lifted(variant)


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
            "Freestanding": {
                "provides": ["single", "equipment", "bundle"],
                "collection": {"collect": "button", "fetch": False, "evidence": "synthetic evidence for a test"},
            },
            "Rupee": {
                "provides": ["single", "equipment", "bundle"],
                "collection": {"collect": "touch", "fetch": True, "evidence": "synthetic evidence for a test"},
            },
        },
        "items": {
            "Piece of Heart": {
                "actor": "Obj_Heart_Piece",
                "grant": "single",
                "representation": "native",
                "world_actor": "Obj_Heart_Piece",
                "native_at": ["Freestanding"],
                "admitted": {"Freestanding": "the vanilla heart piece, synthetic evidence for a test"},
            },
            "Rupees (5)": {
                "actor": "Obj_Rupee_Blue",
                "grant": "bundle",
                "representation": "native",
                "world_actor": "Obj_Rupee_Blue",
                "native_at": ["Rupee"],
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


CONTRACT = {"collect": "button", "fetch": False}


def test_the_synthetic_base_table_loads():
    table = pickup_table.parse(base())
    assert isinstance(table, Table)
    assert table.palette("Freestanding", trial=True) == {
        "Piece of Heart": "Obj_Heart_Piece",
        "Boomerang": "Obj_Clawshot_Item_Boomerang",
    }


def test_a_native_item_resolves_per_location_type_and_a_bundle_has_its_variant_too():
    data = base()
    data["builders"] = {"item": ITEM_BUILDER, "native_bundle": NATIVE_BUNDLE_BUILDER}
    data["items"]["Piece of Heart"]["admitted"]["Rupee"] = "synthetic evidence for a test"
    data["items"]["Piece of Heart"]["builder"] = "item"
    data["items"]["Rupees (20)"] = RED_RUPEE
    table = pickup_table.parse(data)
    heart, red = table.items["Piece of Heart"], table.items["Rupees (20)"]
    assert table.world_actor(heart, "Freestanding") == "Obj_Heart_Piece"  # native_at: the game's own actor
    assert table.world_actor(heart, "Rupee") == "Obj_Clawshot_Heart_Piece_TouchFetch"  # elsewhere its variant
    assert table.world_actor(red, "Rupee") == "Obj_Rupee_Red"  # plan task 12: no limit left, the bundle's variant
    assert table.world_actor(red, "Freestanding") == "Obj_Clawshot_Rupee_Red"
    assert table.native_contract(heart) == pickup_table.Contract("button", False)
    assert table.variant_kinds(heart) == ("Rupee",) and table.variant_kinds(red) == ("Freestanding",)
    assert heart.generated_actor == "Obj_Clawshot_Heart_Piece" and red.generated_actor == "Obj_Clawshot_Rupee_Red"
    assert table.lifted("Obj_Clawshot_Heart_Piece_TouchFetch") and not table.lifted("Obj_Heart_Piece")
    lifted = table.lifted_actors()
    assert "Obj_Clawshot_Heart_Piece_TouchFetch" in lifted and "Obj_Clawshot_Heart_Piece" not in lifted
    assert "Obj_Clawshot_Rupee_Red" in lifted and not table.lifted("Obj_Rupee_Red")
    assert table.options(heart) is table.builders["item"]
    assert table.options(red).bundle == pickup_table.KEEP and table.options(heart).bundle == "refuse"
    assert not hasattr(pickup_table, "NATIVE_LIMITS")


def test_the_red_rupee_is_a_bundle_variant_at_the_heart_kinds():
    red = TABLE.items["Rupees (20)"]
    assert (red.grant, red.builder, red.native_at) == ("bundle", "native_bundle", ("Rupee",))
    assert TABLE.world_actor(red, "Rupee") == "Obj_Rupee_Red"  # the game's own touch rupee at a rupee spot
    for kind in ("BossHeart", "Freestanding"):  # the variant on the generated body, button and not fetchable
        assert TABLE.world_actor(red, kind) == "Obj_Clawshot_Rupee_Red"
        assert TABLE.contract(kind) == pickup_table.PLAIN
    options = TABLE.options(red)
    assert (options.bundle, options.pouch_get_type, options.large_get) == ("keep", "inherited", False)  # W65
    assert (options.animation_set, options.model_variation) == ("body", "native")


# Plan task 12: the ammo (bundles keeping their grant) and the fixed capacities, admitted at the floor types (12.6)
AMMO = {
    "Arrows (5)": ("Obj_ArrowBundle_Medium", "Obj_Clawshot_ArrowBundle_Medium"),
    "Arrows (10)": ("Obj_ArrowBundle_Large", "Obj_Clawshot_ArrowBundle_Large"),
    "Bombs (5)": ("Item_BombBundle_Small", "Obj_Clawshot_Item_BombBundle_Small"),
    "Bombchus (5)": ("Item_BombchuBundle_Small", "Obj_Clawshot_Item_BombchuBundle_Small"),
    "Deku Nuts (5)": ("TBox_DekuNutBundle", "Obj_Clawshot_TBox_DekuNutBundle"),
    "Deku Stick (1)": ("Item_DekuStickBundle_Small", "Obj_Clawshot_Item_DekuStickBundle_Small"),
}
CAPACITIES = {
    "Deku Nut Capacity": ("Item_NutBag_Medium", "Obj_Clawshot_Item_NutBag_Medium"),
    "Deku Stick Capacity": ("Item_StickBag_Medium", "Obj_Clawshot_Item_StickBag_Medium"),
}


def test_the_ammo_are_generated_bundles_keeping_their_grant_with_their_own_get():
    for item, (actor, world) in AMMO.items():
        entry = TABLE.items[item]
        assert (entry.actor, entry.world_actor, entry.grant, entry.builder) == (actor, world, "bundle", "bundle")
        assert entry.generated and entry.native_at == ()
        options = TABLE.options(entry)
        assert (options.bundle, options.pouch_get_type, options.large_get) == ("keep", "inherited", False)  # W65
        assert options.repeat_get is False  # W67: every ammo bundle plays its full get once
    assert {item: TABLE.items[item].actor for item in AMMO} == {  # the Skulltula writer's bundles
        item: actor for item, actor in tokens_rewards().items() if item in AMMO
    }


def test_the_capacities_are_generated_single_items():
    for item, (actor, world) in CAPACITIES.items():
        entry = TABLE.items[item]
        assert (entry.actor, entry.world_actor, entry.grant, entry.builder) == (actor, world, "single", "item")
        assert TABLE.options(entry).bundle == "refuse"


def test_the_ammo_and_capacities_are_admitted_at_exactly_the_three_floor_types_after_their_runs():
    """Plan 12.6: admitted after runs WP31 and WP32 (BBender, 2026-12-09, Longshot 4.1.0), at the floor types only
    (never at Gift: a gift provides only the foreign grant), each with cited evidence; nothing on trial."""
    assert set(TABLE.location_types) - set(FLOOR_KINDS) == {"Gift"}
    for item in (*AMMO, *CAPACITIES):
        entry = TABLE.items[item]
        assert tuple(entry.admitted) == FLOOR_KINDS and entry.trial == {}, item
        for kind in FLOOR_KINDS:
            assert TABLE.require(item, kind) is entry
            assert TABLE.palette(kind)[item] == TABLE.world_actor(entry, kind)
            assert "BBender" in entry.admitted[kind] and "WP3" in entry.admitted[kind], (item, kind)
        with pytest.raises(PatchError, match="does not provide grant type"):
            TABLE.require(item, "Gift")


# The rows played in runs WP31 to WP33 (plans/world-pickups.md); every other floor pairing is "inferred from" one.
PLAYED_AMMO_ROWS = {
    ("Bombs (5)", "Rupee"): "WP31 A3",
    ("Bombs (5)", "BossHeart"): "WP31 C1",
    ("Deku Nuts (5)", "Rupee"): "WP31 A4",
    ("Deku Stick (1)", "Rupee"): "WP31 A5",
    ("Arrows (10)", "Freestanding"): "WP31 F1",
    ("Bombchus (5)", "Rupee"): "WP32 BC1 to BC5",
    ("Bombchus (5)", "Freestanding"): "WP33 K2",
    ("Deku Nut Capacity", "BossHeart"): "WP31 B1",
    ("Deku Stick Capacity", "BossHeart"): "WP31 D1",
}


def test_each_ammo_admission_cites_its_played_row_or_says_inferred():
    for item in (*AMMO, *CAPACITIES):
        for kind, evidence in TABLE.items[item].admitted.items():
            row = PLAYED_AMMO_ROWS.get((item, kind))
            if row is None:
                assert "inferred from" in evidence, (item, kind)
            else:
                assert evidence.startswith(f"BBender, {row}, 2026-12-09, Longshot 4.1.0"), (item, kind)
    assert "inferred from BBender's row WP33 K2" in TABLE.items["Bombchus (5)"].admitted["BossHeart"]
    red = TABLE.items["Rupees (20)"].admitted
    assert (
        "played: BBender, WP31 E1" in red["Freestanding"] and "inferred from BBender's row WP31 E1" in red["BossHeart"]
    )


def test_only_bundles_keep_and_every_bundle_keeps():
    for entry in TABLE.items.values():
        if entry.builder is None and not entry.generated:
            continue
        keep = TABLE.options(entry).bundle == pickup_table.KEEP
        assert keep == (entry.grant == "bundle"), entry.name


def test_repeat_get_is_a_keep_builders_option_and_no_bundle_repeats_its_get():
    """W67 (BBender, 2026-12-10): the item decides how its get looks, on a repeat pickup too, so no keep builder writes
    PlayGetEventManyTimes (W66, run WP31 rows BC1/BC2/A2, was the Bombchus' case of it)."""
    data = tomllib.loads(pickup_table.TABLE_TOML.read_text(encoding="utf-8"))["builders"]
    for name, info in data.items():
        assert ("repeat_get" in info) == (info["bundle"] == pickup_table.KEEP), name
    assert {name for name, options in TABLE.builders.items() if not options.repeat_get} == {"bundle", "native_bundle"}
    assert all(options.repeat_get for name, options in TABLE.builders.items() if options.bundle != pickup_table.KEEP)


# Plan task 13 (A13.1): the bottles a seed's pool holds, generated, on the single-item builder. Their grant actors
# are the chest actors of data/item_actors.toml, the ones the Skulltula writer delivers (data/token_rewards.toml).
BOTTLES = {
    "Bottle": ("Item_Bottle", "Obj_Clawshot_Item_Bottle"),
    "Bottle with Milk": ("Item_Bottle_Milk", "Obj_Clawshot_Item_Bottle_Milk"),
}


def test_the_pooled_bottles_are_generated_entries_with_the_grant_type_bottle():
    actors = item_actors.load().actors
    for item, (actor, world) in BOTTLES.items():
        entry = TABLE.items[item]
        assert (entry.actor, entry.world_actor, entry.grant, entry.builder) == (actor, world, "bottle", "item")
        assert entry.generated and entry.native_at == ()
        assert TABLE.options(entry).bundle == "refuse"
        assert actors[item] == actor
    assert {item: TABLE.items[item].actor for item in BOTTLES} == {
        item: actor for item, actor in tokens_rewards().items() if item in BOTTLES
    }
    assert [e.name for e in TABLE.items.values() if e.grant == "bottle"] == list(BOTTLES)  # no other bottle (A13.1)


def test_the_bottles_are_admitted_at_the_three_floor_types_on_their_played_rows():
    """Plan 13.3 and 13.4 (spec 6.6): both bottles are admitted at Freestanding, Rupee and BossHeart, each admission
    naming run WP35, and those floor types provide the grant type; no other type admits a bottle."""
    for item in BOTTLES:
        entry = TABLE.items[item]
        assert set(entry.admitted) == set(FLOOR_KINDS) and entry.trial == {}, item
        for kind in FLOOR_KINDS:
            assert "WP35" in entry.admitted[kind], (item, kind)
            assert item in TABLE.palette(kind)
            assert "bottle" in TABLE.location_types[kind].provides
            TABLE.require(item, kind)
    assert "bottle" not in TABLE.location_types["Gift"].provides


def tokens_rewards():
    data = tomllib.loads((pickup_table.TABLE_TOML.parent / "token_rewards.toml").read_text(encoding="utf-8"))
    return {item: info["actor"] for item, info in data["rewards"].items()}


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
ITEM_BUILDER = tomllib.loads(pickup_table.TABLE_TOML.read_text(encoding="utf-8"))["builders"]["item"]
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
    # A23.5: every location type states its collection contract, from closed choices, with evidence
    "location type without a contract": (
        _set(("location_types", "Rupee", "collection"), DELETE),
        "location type 'Rupee' states no collection contract",
    ),
    "contract not a table": (_set(("location_types", "Rupee", "collection"), "touch"), "collection must be a table"),
    "unknown collect": (
        _set(("location_types", "Rupee", "collection", "collect"), "kick"),
        "unknown collect 'kick'; known ['button', 'touch', 'event']",
    ),
    "fetch not a boolean": (
        _set(("location_types", "Rupee", "collection", "fetch"), "yes"),
        "fetch must be true or false, not 'yes'",
    ),
    "event with fetch": (
        _set(("location_types", "Rupee", "collection", "collect"), "event"),
        "collect 'event' has no world pickup to fetch",
    ),
    "contract without evidence": (
        _set(("location_types", "Rupee", "collection", "evidence"), " "),
        "its collection contract cites no evidence",
    ),
    "contract evidence missing": (
        _set(("location_types", "Rupee", "collection", "evidence"), DELETE),
        "its collection contract needs ['evidence']",
    ),
    "contract fetch missing": (
        _set(("location_types", "Rupee", "collection", "fetch"), DELETE),
        "its collection contract needs ['fetch']",
    ),
    "unknown contract key": (
        _set(("location_types", "Rupee", "collection", "body"), "HitOnlyPlayer"),
        "unknown collection key 'body'",
    ),
    "unknown location type key": (
        _set(("location_types", "Rupee", "collect"), "touch"),
        "location type 'Rupee': unknown key 'collect'",
    ),
    "item names a collection behaviour": (
        _set(("items", "Boomerang", "collection"), {"collect": "touch", "fetch": True, "evidence": "x"}),
        "unknown key 'collection'",
    ),
    "item names a touch field": (_set(("items", "Boomerang", "collect"), "touch"), "unknown key 'collect'"),
    "builder names a collection behaviour": (
        _set(("builders",), {"item": {**ITEM_BUILDER, "fetch": False}}),
        "builder 'item': unknown option 'fetch'",
    ),
    # Plan 23.6 (W50, W53): where a native item's own actor stands, and the builder of its variant elsewhere
    "native without native_at": (
        _set(("items", "Piece of Heart", "native_at"), DELETE),
        "a native item lists native_at, the location types using the game's own actor",
    ),
    "native_at empty": (_set(("items", "Piece of Heart", "native_at"), []), "a native item lists native_at"),
    "native_at not a list": (_set(("items", "Piece of Heart", "native_at"), "Freestanding"), "lists native_at"),
    "native_at unknown kind": (
        _set(("items", "Piece of Heart", "native_at"), ["Freestanding", "Pot"]),
        "native_at: unknown location type 'Pot'",
    ),
    "native_at twice": (
        _set(("items", "Piece of Heart", "native_at"), ["Freestanding", "Freestanding"]),
        "native_at names a location type twice",
    ),
    "native_at not admitted": (
        _set(("items", "Piece of Heart", "native_at"), ["Freestanding", "Rupee"]),
        "native_at: 'Rupee' does not admit it",
    ),
    "native_at of two contracts": (
        lambda data: (
            data["items"]["Piece of Heart"]["admitted"].update(Rupee="synthetic evidence for a test"),
            data["items"]["Piece of Heart"].update(native_at=["Freestanding", "Rupee"]),
        ),
        "native_at kinds collect differently",
    ),
    "native_at on a generated item": (
        _set(("items", "Boomerang", "native_at"), ["Freestanding"]),
        "a generated item has no game's own floor actor; it names no native_at",
    ),
    "native variant without a builder": (
        _set(("items", "Piece of Heart", "admitted", "Rupee"), "synthetic evidence for a test"),
        "at ['Rupee'], outside native_at, it is a variant on the generated body (W53); it needs a builder",
    ),
    "native variant with an unknown builder": (
        lambda data: (
            data["items"]["Piece of Heart"]["admitted"].update(Rupee="synthetic evidence for a test"),
            data["items"]["Piece of Heart"].update(builder="heartish"),
        ),
        "unknown builder 'heartish'",
    ),
    "native builder with no variant kind": (
        _set(("items", "Piece of Heart", "builder"), "item"),
        "every location type admitting it is native_at, so it names no builder",
    ),
    "native variant name taken": (
        lambda data: (
            data["items"]["Piece of Heart"]["admitted"].update(Rupee="synthetic evidence for a test"),
            data["items"]["Piece of Heart"].update(builder="item"),
            data.setdefault("builders", {}).update(item=ITEM_BUILDER),
            data["items"].update(
                {
                    "Heart Container": {
                        "actor": "Obj_Heart_Container",
                        "grant": "single",
                        "representation": "native",
                        "world_actor": "Obj_Clawshot_Heart_Piece",
                        "native_at": ["Rupee"],
                        "admitted": {"Rupee": "synthetic evidence for a test"},
                    }
                }
            ),
        ),
        "world actor 'Obj_Clawshot_Heart_Piece' is already 'Piece of Heart''s",
    ),
    "native variant name with a contract suffix": (
        lambda data: (
            data["items"]["Piece of Heart"]["admitted"].update(Rupee="synthetic evidence for a test"),
            data["items"]["Piece of Heart"].update(builder="item", world_actor="Obj_Heart_Piece_Touch"),
            data.setdefault("builders", {}).update(item=ITEM_BUILDER),
        ),
        "its variant name 'Obj_Clawshot_Heart_Piece_Touch' ends in a contract suffix",
    ),
    # Plan task 12 (12.2): a bundle is built only by a builder keeping its grant, and such a builder only builds bundles
    "bundle with a refusing builder": (
        lambda data: (
            data.setdefault("builders", {}).update(item=ITEM_BUILDER),
            data["items"].update({"Rupees (20)": {**RED_RUPEE, "builder": "item"}}),
        ),
        "a bundle is built by a builder with bundle = 'keep', not 'item'",
    ),
    "keeping builder for a single item": (
        lambda data: (
            data.setdefault("builders", {}).update(native_bundle=NATIVE_BUNDLE_BUILDER),
            data["items"]["Boomerang"].update(builder="native_bundle"),
        ),
        "builder 'native_bundle' keeps a bundle's grant; grant 'single' is not a bundle",
    ),
    "builder without the bundle option": (
        _set(("builders",), {"item": {k: v for k, v in ITEM_BUILDER.items() if k != "bundle"}}),
        "bundle",
    ),
    "unknown bundle choice": (_set(("builders",), {"item": {**ITEM_BUILDER, "bundle": "split"}}), "split"),
    # W66 proposal: repeat_get is declared by every keep builder and by no other
    "repeat_get on a refusing builder": (
        _set(("builders",), {"item": {**ITEM_BUILDER, "repeat_get": False}}),
        "builder 'item': repeat_get is a bundle = \"keep\" option; bundle is 'refuse'",
    ),
    "keep builder without repeat_get": (
        lambda data: data.setdefault("builders", {}).update(
            native_bundle={k: v for k, v in NATIVE_BUNDLE_BUILDER.items() if k != "repeat_get"}
        ),
        "builder 'native_bundle': every option is declared; missing ['repeat_get']",
    ),
    "repeat_get not a boolean": (
        lambda data: data.setdefault("builders", {}).update(
            native_bundle={**NATIVE_BUNDLE_BUILDER, "repeat_get": "once"}
        ),
        "builder 'native_bundle': repeat_get must be true or false, not 'once'",
    ),
    "bundle variant without a builder": (
        lambda data: data["items"].update({"Rupees (20)": {k: v for k, v in RED_RUPEE.items() if k != "builder"}}),
        "it is a variant on the generated body (W53); it needs a builder",
    ),
}
NATIVE_BUNDLE_BUILDER = tomllib.loads(pickup_table.TABLE_TOML.read_text(encoding="utf-8"))["builders"]["native_bundle"]
RED_RUPEE = {  # plan task 12: the game's own red rupee at Rupee, its bundle-keeping variant at Freestanding
    "actor": "Obj_Rupee_Red",
    "grant": "bundle",
    "representation": "native",
    "world_actor": "Obj_Rupee_Red",
    "native_at": ["Rupee"],
    "builder": "native_bundle",
    "admitted": {"Rupee": "synthetic evidence for a test", "Freestanding": "synthetic evidence for a test"},
}


@pytest.mark.parametrize("case", sorted(REFUSALS))
def test_the_loader_refuses_an_invalid_table(case):
    mutate, message = REFUSALS[case]
    data = base()
    mutate(data)
    with pytest.raises(PatchError, match="world_pickups.toml|<test>|compatibility table") as refused:
        pickup_table.parse(data, source="<test>")
    assert message in str(refused.value), str(refused.value)
