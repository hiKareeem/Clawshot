"""The cavern-roof heart needs the adult bean route, never damage or Hover Boots."""

from dataclasses import replace

import pytest

from clawshot.generate import Seed, Settings, prepare, spoiler
from clawshot.world import ADULT, CHILD, Search, build_world, load_spec
from clawshot.world.rules import DAY


@pytest.mark.parametrize(
    "age,items,planted,damage,expected",
    [
        pytest.param(CHILD, [], False, "normal", False, id="child-cannot-damage-boost"),
        pytest.param(
            CHILD,
            ["Magic Bean"] * 10 + ["Goron Bracelet"],
            False,
            "normal",
            False,
            id="child-with-bean-plot-access-cannot-collect",
        ),
        pytest.param(ADULT, [], False, "normal", False, id="adult-cannot-damage-boost"),
        pytest.param(ADULT, ["Hover Boots"], False, "ohko", False, id="hover-boots-do-not-replace-bean"),
        pytest.param(ADULT, ["Magic Bean"] * 10, False, "ohko", False, id="beans-without-plot-access"),
        pytest.param(
            ADULT,
            ["Magic Bean"] * 9 + ["Goron Bracelet"],
            False,
            "ohko",
            False,
            id="plot-access-without-full-bean-stock",
        ),
        pytest.param(
            ADULT,
            ["Magic Bean"] * 10 + ["Goron Bracelet"],
            False,
            "ohko",
            True,
            id="child-can-plant-and-adult-can-ride",
        ),
        pytest.param(ADULT, [], True, "ohko", True, id="preplanted-bean-keeps-adult-route"),
        pytest.param(CHILD, [], True, "ohko", False, id="preplanted-bean-does-not-admit-child"),
    ],
)
def test_cavern_roof_heart_needs_the_adult_bean_route(age, items, planted, damage, expected):
    spec = load_spec()
    spec["start"] = "Death Mountain"
    spec["settings"].update(plant_beans=planted, damage_multiplier=damage)
    world = build_world(spec)
    search = Search(world, items)
    search.update()
    assert search.can_access(world.locations["DMT Freestanding PoH"], age) is expected


def _local_trail_spec():
    spec = load_spec()
    spec["start"] = "Death Mountain"
    local = {"Death Mountain", "Death Mountain Summit", "Goron City"}
    for region in spec["regions"]:
        if region["name"] in local:
            region["exits"] = {target: rule for target, rule in region.get("exits", {}).items() if target in local}
    return spec


@pytest.mark.parametrize("planted", [False, True])
@pytest.mark.parametrize(
    "age,items,expected",
    [
        (ADULT, [], False),
        (ADULT, ["Magic Bean"] * 10 + ["Goron Bracelet"], False),
        (ADULT, ["Hover Boots"], False),
        (ADULT, ["Megaton Hammer"], True),
        (CHILD, ["Megaton Hammer"], False),
        (ADULT, ["Bomb Bag", "Goron Bracelet"], True),
        (CHILD, ["Bomb Bag", "Goron Bracelet"], True),
    ],
)
def test_bean_does_not_bypass_summit_rocks_and_city_side_stays_connected(planted, age, items, expected):
    spec = _local_trail_spec()
    spec["settings"]["plant_beans"] = planted
    world = build_world(spec)
    search = Search(world, items)
    search.update()
    assert search.can_reach("Death Mountain Summit", age) is expected
    assert search.can_reach("Goron City", age)


@pytest.mark.parametrize("planted", [False, True])
@pytest.mark.parametrize(
    "age,extra,expected",
    [
        (ADULT, {}, False),
        (ADULT, {"Megaton Hammer": 1}, True),
        (ADULT, {"Stop GC Rolling Goron as Adult": 1}, True),
        (CHILD, {"Megaton Hammer": 1}, False),
    ],
)
def test_eyedrops_need_a_real_trade_route_even_with_preplanted_beans(planted, age, extra, expected):
    spec = load_spec()
    spec["settings"].update(plant_beans=planted, adult_trade_shuffle=False)
    spec["flags"]["disable_trade_revert"] = False
    world = build_world(spec)
    assert world.locations["DMT Trade Eyedrops"].rule({"Eyedrops Access": 1, **extra}, age, DAY) is expected


def test_timer_disabled_trade_keeps_its_independent_route_guarantee():
    spec = load_spec()
    spec["settings"].update(plant_beans=False, adult_trade_shuffle=False)
    spec["flags"]["disable_trade_revert"] = True
    world = build_world(spec)
    assert world.locations["DMT Trade Eyedrops"].rule({"Eyedrops Access": 1}, ADULT, DAY)


def test_bean_roof_stays_in_opening_sphere_but_summit_waits_for_a_rock_breaker_in_spoiler():
    tool = "Synthetic Trail Tool Chest"
    summit = "Synthetic Summit Chest"
    roof = "DMT Freestanding PoH"
    spec = load_spec()
    spec["start"] = "Death Mountain"
    for region_name, name in [("Death Mountain", tool), ("Death Mountain Summit", summit)]:
        region = next(region for region in spec["regions"] if region["name"] == region_name)
        region["locations"][name] = "True"
        spec["locations"][name] = {"type": "Chest", "vanilla": "Megaton Hammer", "source": "synthetic"}
    settings, original = prepare(
        spec, Settings(shuffle_master_sword=True, logic={"plant_beans": True, "free_time_travel": True})
    )
    world = replace(original, settings={**original.settings, "starting_age": ADULT})
    placements = {roof: "Piece of Heart", tool: "Megaton Hammer", summit: "Progressive Hookshot"}
    search = Search(world)
    spheres = search.collect_spheres(placements)
    assert len(spheres) == 2 and set(spheres[0]) == {roof, tool}
    assert spheres[1] == [summit]
    seed = Seed(world, 30, settings, placements, [tool, summit], spheres)
    log = spoiler(seed)
    assert log["spheres"][0][tool] == "Megaton Hammer" and summit not in log["spheres"][0]
    assert log["spheres"][1][summit] == "Progressive Hookshot"
