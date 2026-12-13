"""The common brown entrance is distinct from the maze's inner silver/dark rock branches."""

from dataclasses import replace

import pytest

from clawshot.generate import Seed, Settings, prepare, spoiler
from clawshot.world import ADULT, CHILD, Search, load_spec
from clawshot.world.rules import DAY

LEFT = "GC Maze Left Chest"
CENTER = "GC Maze Center Chest"
RIGHT = "GC Maze Right Chest"
SILVER_CHEST = "Goron City Chest (TBox_Rupee_Purple) #1"
MAZE = (LEFT, CENTER, RIGHT, SILVER_CHEST)
TOOL = "Synthetic Maze Tool Chest"
SILVER = ("Progressive Strength",) * 2
HAMMER = ("Megaton Hammer",)
BAG = ("Progressive Bomb Bag",)
CHILD_BOMBS = BAG + ("Goron Bracelet", "Kokiri Sword")


@pytest.fixture(scope="module")
def maze_world():
    spec = load_spec()
    # A synthetic incoming-tool check isolates sphere ordering without a seed build or native fixture.
    city = next(region for region in spec["regions"] if region["name"] == "Goron City")
    city["locations"][TOOL] = "True"
    spec["locations"][TOOL] = {"type": "Chest", "vanilla": "Megaton Hammer", "source": "synthetic"}
    return prepare(spec, Settings(shuffle_master_sword=True, logic={"free_time_travel": True}))


@pytest.mark.parametrize(
    "inventory,age,reachable",
    [
        ((), ADULT, ()),
        (SILVER, ADULT, ()),
        (HAMMER, ADULT, (LEFT, CENTER, RIGHT)),
        (SILVER + BAG, ADULT, MAZE),
        (SILVER + HAMMER, ADULT, MAZE),
        (CHILD_BOMBS, CHILD, (CENTER, RIGHT)),
        (SILVER + HAMMER, CHILD, ()),
    ],
)
def test_maze_chests_require_entry_and_their_own_inner_barrier(inventory, age, reachable, maze_world):
    _, world = maze_world
    counts = Search(world, inventory).counts
    assert {name for name in MAZE if world.locations[name].rule(counts, age, DAY)} == set(reachable)


@pytest.mark.parametrize("inventory,expected", [(SILVER, False), (HAMMER, True)])
def test_maze_stone_and_crate_share_the_brown_entrance(inventory, expected, maze_world):
    _, world = maze_world
    counts = Search(world, inventory).counts
    assert world.hint_stones["GC Maze Gossip Stone"].rule(counts, ADULT, DAY) is expected
    assert world.locations["GC Boulder Maze Crate"].rule(counts, ADULT, DAY) is expected


@pytest.mark.parametrize(
    "inventory,age,expected",
    [
        (SILVER + ("Bottle",), ADULT, False),
        (HAMMER + ("Bottle",), ADULT, True),
        (HAMMER, ADULT, False),
        (CHILD_BOMBS + ("Bottle",), CHILD, True),
        (HAMMER + ("Bottle",), CHILD, False),
    ],
)
def test_maze_bug_source_keeps_its_bottle_and_age_usable_entrance(inventory, age, expected, maze_world):
    _, world = maze_world
    counts = Search(world, inventory).counts
    rule = next(event.rule for event in world.events if event.name == "Bugs" and event.region == "Goron City")
    assert rule(counts, age, DAY) is expected


def test_silver_only_maze_rewards_wait_until_the_blast_tool_sphere_in_the_spoiler(maze_world):
    settings, original = maze_world
    world = replace(
        original,
        start="Goron City",
        start_items=(*original.start_items, *SILVER),
        settings={**original.settings, "starting_age": ADULT, "free_time_travel": True},
    )
    placements = {
        TOOL: "Progressive Bomb Bag",
        LEFT: "Megaton Hammer",
        CENTER: "Boomerang",
        RIGHT: "Progressive Hookshot",
        SILVER_CHEST: "Dins Fire",
    }
    search = Search(world)
    search.update()
    assert search.can_access(world.locations[TOOL])
    assert not any(search.can_access(world.locations[name]) for name in MAZE)
    spheres = search.collect_spheres(placements)
    assert spheres[0] == [TOOL]
    assert len(spheres) == 2 and set(spheres[1]) == set(MAZE)
    seed = Seed(world, 30, settings, placements, list(placements), spheres)
    assert spoiler(seed)["spheres"] == [{TOOL: placements[TOOL]}, {name: placements[name] for name in MAZE}]
