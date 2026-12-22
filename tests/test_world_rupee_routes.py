"""All native rupee identities and their accepted remake routes, not N64 ordinal bindings."""

from collections import Counter

import pytest

from clawshot.census.definitions import load as load_definitions
from clawshot.generate import Settings
from clawshot.generate.fill import allowed, shuffled_locations
from clawshot.patch import items as item_actors
from clawshot.patch import rupees
from clawshot.patch.drops import floor_items
from clawshot.world import ADULT, CHILD, Search, build_world, load_spec, load_world
from clawshot.world.rules import DAY


@pytest.fixture(scope="module")
def world():
    return load_world()


def test_all_109_sources_keep_the_exact_native_pool_and_global_admission(world):
    definitions = {d.oot_randomizer_name or d.name: d for d in load_definitions() if d.kind == "rupee"}
    locations = {name: loc for name, loc in world.locations.items() if loc.type == "Rupee"}
    assert len(definitions) == len({d.id for d in definitions.values()}) == 109
    assert set(locations) == set(definitions)
    assert set(locations) <= set(shuffled_locations(world, Settings(shuffle=("Chest", "Rupee"))))
    native = {
        "Obj_Rupee_Green": "Rupee (1)",
        "Obj_Rupee_Blue": "Rupees (5)",
        "Obj_Rupee_Red": "Rupees (20)",
        "Obj_Rupee_Purple": "Rupees (50)",
    }
    for name, loc in locations.items():
        assert not loc.keep_vanilla and not loc.n64_only
        assert loc.area == definitions[name].area
        assert loc.vanilla == native[definitions[name].vanilla_item]
    assert Counter(loc.vanilla for loc in locations.values()) == {
        "Rupee (1)": 78,
        "Rupees (5)": 25,
        "Rupees (20)": 4,
        "Rupees (50)": 2,
    }


def family(world, prefix):
    found = [loc for name, loc in world.locations.items() if loc.type == "Rupee" and name.startswith(prefix)]
    assert found, prefix
    return found


@pytest.mark.parametrize(
    "prefix,age,gear,expected",
    [
        ("HF Zora Waterfall Pool", CHILD, [], True),
        ("HF Zora Waterfall Pool", CHILD, ["Silver Scale"], True),
        ("HF Zora Waterfall Pool", CHILD, ["Golden Scale"], True),
        ("HF Zora Waterfall Pool", ADULT, ["Silver Scale"], False),
        ("KF Mido Gate Pool", CHILD, [], True),
        ("KF Village Pool", CHILD, [], True),
        ("KF Kokiri Shop", CHILD, [], True),
        ("KF Fado Perch", CHILD, [], True),
        ("KF Training Enclosure", CHILD, [], True),
        ("KF Training Enclosure", ADULT, [], False),
        ("ZR ", CHILD, [], True),
        ("ZR ", ADULT, [], True),
        ("ZF ", ADULT, ["Golden Scale", "Zora Tunic"], False),
        ("ZF ", ADULT, ["Iron Boots"], False),
        ("ZF ", ADULT, ["Iron Boots", "Zora Tunic"], True),
        ("ZF ", CHILD, ["Iron Boots", "Zora Tunic"], False),
        ("DMC Lava Gully", ADULT, ["Goron Tunic", "Hookshot"], False),
        ("DMC Lava Gully", ADULT, ["Longshot"], False),
        ("DMC Lava Gully", ADULT, ["Goron Tunic", "Longshot"], True),
        ("DMC Lava Gully", CHILD, ["Goron Tunic", "Longshot"], False),
        ("DMC Rupee Ring", ADULT, ["Goron Tunic", "Hookshot", "Ocarina of Time", "Scarecrow Song"], False),
        ("DMC Rupee Ring", ADULT, ["Goron Tunic", "Longshot"], False),
        ("DMC Rupee Ring", ADULT, ["Longshot", "Ocarina of Time", "Scarecrow Song"], False),
        ("DMC Rupee Ring", ADULT, ["Goron Tunic", "Longshot", "Ocarina of Time", "Scarecrow Song"], True),
        ("DMC Rupee Ring", CHILD, ["Goron Tunic", "Longshot", "Ocarina of Time", "Scarecrow Song"], False),
        ("LH Scarecrow Islet", ADULT, ["Longshot", "Ocarina of Time", "Scarecrow Song"], False),
        ("LH Scarecrow Islet", ADULT, ["Water Temple Clear"], True),
        ("LH Scarecrow Islet", CHILD, ["Water Temple Clear"], False),
        ("LH Lab Tank", CHILD, ["Silver Scale"], False),
        ("LH Lab Tank", CHILD, ["Golden Scale"], True),
        ("LH Lab Tank", ADULT, ["Golden Scale"], True),
        ("LH Lab Tank", ADULT, ["Iron Boots"], False),
        ("LH Water Temple Gate", ADULT, ["Iron Boots", "Zora Tunic"], True),
        ("LH Water Temple Gate", ADULT, ["Iron Boots"], False),
        ("LH Water Temple Gate", CHILD, ["Iron Boots", "Zora Tunic"], False),
    ],
)
def test_each_member_keeps_its_accepted_age_equipment_and_story_boundary(world, prefix, age, gear, expected):
    counts = Search(world, gear).counts
    for loc in family(world, prefix):
        assert loc.rule(counts, age, DAY) is expected, loc.name


def approach_world(origin, age, exits=()):
    """Retain the production approaches, but no unrelated story route can clear a sage."""
    spec = load_spec()
    spec["start"] = "Rupee Route Root"
    spec["settings"].update(starting_age=age, age_return_region="Rupee Route Root")
    spec["items"]["Rupee Pull Permit"] = {}
    for data in spec["regions"]:
        data["exits"] = {
            name: rule for name, rule in data.get("exits", {}).items() if data["name"] == origin and name in exits
        }
        data["events"] = {}
    spec["regions"].append(
        {
            "name": "Rupee Route Root",
            "exits": {origin: "is_starting_age or Time_Travel"},
            "events": {"Time Travel": "'Rupee Pull Permit'"},
        }
    )
    return build_world(spec)


def test_child_reaches_all_nine_waterfall_pool_rupees_without_a_scale():
    world = approach_world("Hyrule Field", CHILD)
    search = Search.child_only(world)
    for loc in family(world, "HF Zora Waterfall Pool"):
        assert search.can_access(loc, CHILD), loc.name


def test_kokiri_child_planted_leaf_opens_the_adult_ring_without_forest_clear():
    child_world = approach_world("Kokiri Forest", CHILD)
    search = Search(child_world, ["Buy Magic Bean", "Rupee Pull Permit"])
    for loc in family(child_world, "KF Waterfall Ledge"):
        assert search.can_access(loc, ADULT)
        assert not search.can_access(loc, CHILD)
    assert not search.holds("Defeat Phantom Ganon")
    adult_world = approach_world("Kokiri Forest", ADULT)
    adult = Search(adult_world, ["Buy Magic Bean", "Rupee Pull Permit"])
    for loc in family(adult_world, "KF Waterfall Ledge"):
        assert not adult.can_access(loc, ADULT)


@pytest.mark.parametrize(
    "gear,expected",
    [([], False), (["Song of Time", "Ocarina of Time"], False), (["Hookshot"], True), (["Longshot"], True)],
)
def test_all_eight_race_sources_reuse_the_existing_entry_envelope_without_a_first_race_flag(gear, expected):
    world = approach_world("Graveyard", ADULT, ("Graveyard Dampes Grave",))
    search = Search(world, gear)
    spots = family(world, "Graveyard Dampe Course")
    assert len(spots) == 8
    for loc in spots:
        assert search.can_access(loc, ADULT) is expected, loc.name


@pytest.mark.parametrize(
    "age,gear,expected",
    [
        (CHILD, [], False),
        (ADULT, [], False),
        (CHILD, ["Ocarina of Time", "Song of Storms"], False),
        (ADULT, ["Megaton Hammer"], True),
    ],
)
def test_all_six_domain_sources_use_the_corrected_existing_hole_exit(age, gear, expected):
    world = approach_world("Zoras Domain", age, ("ZD Storms Grotto",))
    search = Search(world, gear)
    for loc in family(world, "ZD Grotto"):
        assert search.can_access(loc, age) is expected, loc.name


@pytest.mark.parametrize(
    "age,gear,expected",
    [
        (CHILD, [], False),
        (CHILD, ["Silver Scale"], True),
        (CHILD, ["Golden Scale"], True),
        (ADULT, ["Golden Scale"], False),
    ],
)
def test_letter_pair_uses_the_data_cleared_silver_depth_not_a_gold_only_or_no_scale_rule(world, age, gear, expected):
    counts = Search(world, gear).counts
    for loc in family(world, "LH Ruto Letter"):
        assert loc.rule(counts, age, DAY) is expected


SONGS = (
    "Zeldas Lullaby",
    "Eponas Song",
    "Sarias Song",
    "Suns Song",
    "Song of Time",
    "Song of Storms",
    "Minuet of Forest",
    "Bolero of Fire",
    "Serenade of Water",
    "Requiem of Spirit",
    "Nocturne of Shadow",
    "Prelude of Light",
)


@pytest.mark.parametrize("songs", ["song", "anywhere"])
def test_every_source_on_every_surface_admits_the_full_authorized_palette(world, songs):
    shuffle = ("Chest", rupees.SHUFFLE)
    floor = floor_items(world, Settings(shuffle=shuffle, songs=songs), item_actors.load(), kind=rupees.SHUFFLE)
    palette = tuple({**rupees.ITEMS, **floor})
    bodies = {
        "Heart Container",
        "Piece of Heart",
        "Deku Shield",
        "Hylian Shield",
        "Ocarina of Time",
        "Fairy Ocarina",
        "Boomerang",
        "Megaton Hammer",
        # world-pickups phase 2: the rows of WP13 and, for the custom items, WP14
        "Iron Boots",
        "Hover Boots",
        "Mirror Shield",
        "Kokiri Sword",
        "Biggoron Sword",
        "Lens of Truth",
        "Stone of Agony",
        "Dins Fire",
        "Farores Wind",
        "Nayrus Love",
        "Double Defense",
        "Ice Arrows",
        "Light Arrows",
        "Goron Tunic",
        "Zora Tunic",
        # plan task 12 (12.6): the ammo and the fixed capacities, the rows of WP31 and WP32 (the fill's container
        # screen, W64, applies later and is not part of the palette)
        "Arrows (5)",
        "Arrows (10)",
        "Bombs (5)",
        "Bombchus (5)",
        "Deku Nuts (5)",
        "Deku Stick (1)",
        "Deku Nut Capacity",
        "Deku Stick Capacity",
        # plan task 13 (13.3): the bottles, the rows of WP35
        "Bottle",
        "Bottle with Milk",
        # plan task 16: the progressive chains, the rows of wp39b and wp44k
        "Progressive Hookshot",
        "Progressive Strength",
        "Progressive Scale",
        "Progressive Wallet",
        "Progressive Bomb Bag",
        "Progressive Quiver",
        "Progressive Slingshot",
        "Progressive Magic",
        "Nothing",
        "Archipelago Item",
    }
    colours = {"Rupee (1)", "Rupees (5)", "Rupees (20)", "Rupees (50)"}
    assert set(palette) == bodies | colours | (set(SONGS) if songs == "anywhere" else set())
    settings = Settings(shuffle=shuffle, songs=songs, location_type_items={rupees.SHUFFLE: palette})
    for loc in family(world, ""):
        assert not loc.excluded_items, loc.name
        for item in palette:
            assert allowed(world, settings, loc.name, item), (loc.name, item)
