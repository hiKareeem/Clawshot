"""The Domain quest step controls the air walls, not the rocks (plans/03-game-data.md section 48)."""

import pytest
from test_tracker_logic import write_seed

from clawshot.generate import Settings
from clawshot.tracker import load_seed, logic
from clawshot.world import ADULT, CHILD, Search, build_world, load_spec

FRONT, RIVER = "ZR Front", "Zora River"


@pytest.fixture(scope="module")
def worlds():
    spec = load_spec()
    return {
        start: build_world({**spec, "start": start})
        for start in (FRONT, RIVER, "Lost Woods", "ZR Behind Waterfall", "Zoras Domain")
    }


@pytest.mark.parametrize("start,end", [(FRONT, RIVER), (RIVER, FRONT)])
@pytest.mark.parametrize(
    "age,items,open_path",
    [
        (CHILD, (), False),
        (ADULT, (), False),
        (CHILD, ("Bomb Bag",), False),
        (ADULT, ("Bomb Bag",), False),
        (CHILD, ("Megaton Hammer",), False),
        (CHILD, ("Bomb Bag", "Goron Bracelet"), True),
        (ADULT, ("Bomb Bag", "Silver Gauntlets"), True),
        (ADULT, ("Megaton Hammer",), True),
    ],
)
def test_either_direction_needs_a_local_rock_breaker(worlds, start, end, age, items, open_path):
    constructor = Search.child_only if age == CHILD else Search.adult_after_pull
    search = constructor(worlds[start], items)
    assert search.can_reach(end, age) is open_path
    if start == FRONT:
        assert search.can_access(worlds[start].locations["ZR Open Grotto Chest"], age) is open_path


@pytest.mark.parametrize("start", ["ZR Behind Waterfall", "Zoras Domain"])
@pytest.mark.parametrize("age", [CHILD, ADULT])
def test_domain_transition_does_not_open_the_downstream_rocks(worlds, start, age):
    constructor = Search.child_only if age == CHILD else Search.adult_after_pull
    search = constructor(worlds[start])
    assert search.can_reach("Zoras Domain", age)
    assert search.can_reach(RIVER, age)
    assert not search.can_reach(FRONT, age)


def test_lost_woods_dive_still_reaches_the_river(worlds):
    world = worlds["Lost Woods"]
    search = Search.adult_after_pull(world, ["Silver Scale"])
    assert search.can_reach(RIVER, ADULT)
    assert search.can_access(world.locations["ZR Open Grotto Chest"], ADULT)


def test_tracker_rebuild_shares_the_hammer_break_not_an_adult_domain_visit(tmp_path):
    # An existing same-version spoiler stores settings, not the rules that generated its fill.
    settings = Settings(logic={"free_time_travel": True})
    seed = load_seed(
        write_seed(tmp_path, placements={"ZR Open Grotto Chest": "Rupees (5)"}, settings_string=settings.to_string())
    )
    loaded = logic.load_world(seed)
    assert loaded.available, loaded.reason
    world = loaded.world
    search = Search.adult_after_pull(world, ["Defeat Queen Gohma", "Iron Boots", "Ocarina of Time", "Zeldas Lullaby"])
    assert search.can_reach("Lost Woods", ADULT)
    assert search.can_reach("Zoras Domain", ADULT)
    assert search.can_reach(FRONT, CHILD)
    assert not search.can_reach(RIVER, CHILD)
    assert not search.can_reach("Zoras Domain", CHILD)
    seller = world.locations["ZR Magic Bean Salesman"]
    assert not search.can_access(seller, CHILD)

    search.collect("Megaton Hammer")
    assert search.can_reach(FRONT, ADULT)
    assert search.can_access(seller, CHILD)
    assert search.can_reach("Zoras Domain", CHILD)
