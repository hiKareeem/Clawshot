"""An adult can open the mountain passage, not sign off on the child's Letter."""

import pytest

from clawshot.generate import Settings, entrances
from clawshot.patch import gifts
from clawshot.patch.logic_world import logic_world
from clawshot.world import ADULT, CHILD, DAY, NIGHT, Search, build_world, load_spec, load_world

VILLAGE = "Kakariko Village"
BEHIND = "Kak Behind Gate"
CROSSING = "Adult Kakariko Gate Crossing"
LETTER = "Kakariko Village Gate Open"
STORE = "Market Mask Shop Storefront"


@pytest.mark.parametrize("door", ["closed", "song_only", "open"])
@pytest.mark.parametrize("paired", [False, True])
@pytest.mark.parametrize("trade", ["off", "child"])
def test_crossing_only_helps_after_return_and_never_unlocks_masks(door, paired, trade):
    settings = Settings(
        forest="open",
        shuffle=("Chest", *gifts.GIFT_TYPES),
        shuffle_trade_items=trade,
        door_of_time=door,
        dungeon_entrances="paired" if paired else "off",
    )
    number = next(n for n in range(64) if dict(entrances.connections(n))["forest"] == "fire") if paired else 0
    _, world = logic_world(settings, seed=number)
    # Supply the pull prerequisites independently of the Letter, not any route from the Woods.
    search = Search(world, ["Chicken", "Fairy Ocarina"])
    assert search.holds("Met Child Zelda")
    if door != "open":
        assert not search.holds(CROSSING)
        search.collect("Song of Time")
    if door == "closed":
        assert not search.holds(CROSSING)
        for stone in ("Kokiri Emerald", "Goron Ruby", "Zora Sapphire"):
            search.collect(stone)
    assert search.can_reach("Death Mountain", ADULT)
    assert search.holds(CROSSING)
    assert not search.can_reach(BEHIND, CHILD)
    search.collect("Defeat Phantom Ganon")
    assert search.can_reach(BEHIND, CHILD)
    assert search.can_reach("Death Mountain", CHILD)
    assert not search.holds(LETTER)
    assert not search.can_reach(STORE, CHILD)
    search.collect("Zeldas Letter")
    assert search.holds(LETTER)
    assert search.can_reach(STORE, CHILD)


def test_free_return_does_not_skip_the_first_pull():
    _, world = logic_world(Settings(forest="open", door_of_time="open", logic={"free_time_travel": True}))
    search = Search(world, ["Fairy Ocarina"])
    assert search.can_reach(VILLAGE, CHILD)
    assert not search.can_reach(BEHIND, CHILD)
    search.collect("Weird Egg")
    assert search.can_reach(BEHIND, CHILD)
    assert not search.holds("Defeat Phantom Ganon")
    assert not search.holds(LETTER)


def test_same_shutter_both_ways_without_a_detour():
    world = load_world()
    for source, target in ((VILLAGE, BEHIND), (BEHIND, VILLAGE)):
        edge = next(exit for exit in world.regions[source].exits if exit.target == target)
        for time in (DAY, NIGHT):
            assert edge.rule({}, ADULT, time)
            assert not edge.rule({}, CHILD, time)
            assert edge.rule({LETTER: 1}, CHILD, time)
            assert edge.rule({CROSSING: 1}, CHILD, time)


def test_child_arriving_down_the_trail_needs_a_prior_crossing_to_enter_the_village():
    spec = load_spec()
    spec["start"] = "Death Mountain"
    trail = next(region for region in spec["regions"] if region["name"] == spec["start"])
    trail["exits"] = {BEHIND: trail["exits"][BEHIND]}
    search = Search.child_only(build_world(spec), ["Met Child Zelda", "Time Flows"])
    assert search.can_reach(BEHIND, CHILD)
    assert not search.holds(CROSSING)
    assert not search.can_reach(VILLAGE, CHILD)

    search.collect(CROSSING)
    assert search.can_reach(VILLAGE, CHILD)
    assert not search.holds(LETTER)


def test_adult_start_on_the_trail_alone_does_not_trigger_the_village_exit():
    # Adult start is a search harness, not a public option. Prevent walking back and taking the real exit.
    spec = load_spec()
    spec["settings"]["starting_age"] = ADULT
    regions = {r["name"]: r for r in spec["regions"]}
    regions["Adult Spawn"]["exits"] = {"Death Mountain": "True"}
    regions["Death Mountain"]["exits"] = {}
    search = Search(build_world(spec))
    assert search.can_reach("Death Mountain", ADULT)
    assert not search.holds(CROSSING)
    assert not search.holds(LETTER)
