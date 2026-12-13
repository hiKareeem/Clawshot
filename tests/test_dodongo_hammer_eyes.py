"""Observed adult Hammer eye sockets reach the back of the cavern without bag explosives."""

from dataclasses import replace

from clawshot.generate import Seed, Settings, spoiler
from clawshot.world import ADULT, CHILD, Search, load_world
from clawshot.world.rules import DAY

BRIDGE = "Dodongos Cavern Far Bridge"
MOUTH = "Dodongos Cavern Mouth"
TOOL = "Dodongos Cavern Bomb Bag Chest"
REWARD = "Dodongos Cavern Boss Room Chest"


def test_hammer_eye_opening_is_adult_only_and_retains_the_existing_explosive_route():
    world = load_world()
    rule = next(exit.rule for exit in world.regions[BRIDGE].exits if exit.target == MOUTH)
    assert not rule({}, ADULT, DAY)
    assert rule({"Megaton Hammer": 1}, ADULT, DAY)
    assert not rule({"Megaton Hammer": 1}, CHILD, DAY)
    assert rule({"Bomb Bag": 1, "Progressive Strength Upgrade": 1}, ADULT, DAY)


def test_hammer_chest_opens_the_back_side_in_the_next_sphere_and_spoiler_without_a_bomb_bag():
    original = load_world()
    world = replace(
        original,
        start=original.locations[TOOL].region,
        start_items=(),
        settings={**original.settings, "starting_age": ADULT, "free_time_travel": True},
    )
    placements = {TOOL: "Megaton Hammer", REWARD: "Boomerang"}
    search = Search(world)
    assert not search.can_reach(MOUTH, ADULT)
    spheres = search.collect_spheres(placements)
    assert spheres == [[TOOL], [REWARD]]
    assert search.can_reach(MOUTH, ADULT)
    assert not search.holds("Bomb Bag") and not search.holds("Bombchus (5)")
    seed = Seed(world, 30, Settings(), placements, list(placements), spheres)
    log = spoiler(seed)
    assert log["placements"] == placements
    assert log["spheres"] == [{TOOL: "Megaton Hammer"}, {REWARD: "Boomerang"}]
