"""Encounter rewards are reachable before saved story completion; downstream gates are not.

Only code-built saves and the dump-free generator world are used. No seed is generated.
"""

from dataclasses import replace

import pytest
from test_r22_tracker_reports import (
    CHILD_GEAR,
    GATE_FLAG,
    GOHMA,
    GOHMA_FLAG,
    GUARD_STEP,
    heads,
    report,
    rows,
    tracker,
)
from test_tracker_logic_inventory import seed, stock
from test_tracker_state import parse

from clawshot.generate import Settings
from clawshot.patch.logic_world import logic_world
from clawshot.tracker.logic import inventory, load_mapping, search_items
from clawshot.world import Search
from clawshot.world.model import Region
from clawshot.world.rules import ALL_TIMES, CHILD

BOSS = "Queen Gohma Boss Room"
WARP = "Queen Gohma Blue Warp"
REWARDS = ("Deku Tree Queen Gohma Heart", "Queen Gohma")
HEART = "Deku Tree Basement Recovery Heart 1"
MALON = "HC Malon Egg"
HELD = (
    stock("Weapon_Shield_Deku")
    | stock("Item_Boomerang")
    | stock("Item_DekuStick")
    | stock("Item_DekuNut")
    | stock("Weapon_Sword_Kokiri", 0)
    | stock("Weapon_Range_SlingShot", 0)
    | {"PlayerStatus.CurrentRupee": 0}
)


@pytest.fixture(scope="module")
def generator_world():
    return logic_world(Settings())


def flags(done):
    saved = {"Sequence_IsChildhood": True, GATE_FLAG: False}
    if done is not None:
        saved[GOHMA_FLAG] = done
    return saved


@pytest.mark.parametrize("done", [False, None, True], ids=["not-beaten", "unread-completion", "beaten"])
def test_gohma_own_checks_and_warp_use_combat_while_forest_exit_uses_saved_completion(generator_world, done):
    settings, original = generator_world
    # The reported prefix is already reachable. Start there without depending on this seed's earlier route.
    world = replace(original, start="Deku Tree Before Boss")
    logic = tracker(world, settings)
    state = report(logic, {"Deku Tree": [HEART, *REWARDS], "Hyrule Castle": [MALON]}, flags(done), HELD)
    found = rows(state)
    for name in (HEART, *REWARDS):
        assert found[name]["in_logic"][CHILD] is True, (name, found[name])
        assert found[name]["reachable_now"][CHILD] is True, (name, found[name])
        assert found[name]["collected"] is False
    assert not heads(state)["Deku Tree"].get("after_events", {}).get(CHILD)
    inv = inventory(seed(), parse(flags(done), HELD), world)
    search = logic.search(inv)
    assert search.can_reach(WARP, CHILD)
    forest_exit = next(exit for exit in world.regions["Kokiri Forest"].exits if exit.target == "LW Bridge From Forest")
    assert forest_exit.rule(search.inventory(CHILD), CHILD, ALL_TIMES) is (done is True)
    # This swordless prefix cannot pass Mido on the return route. Gohma alone must not be advertised as sufficient.
    assert search.can_reach("Hyrule Field", CHILD) is False
    assert found[MALON]["in_logic"][CHILD] is False
    assert "after_events" not in heads(state)["Hyrule Castle"]
    if done is None:
        assert f"story: {GOHMA}" in state["logic"]["unknown_items"]
    # The generator still derives completion and its downstream route; tracker projection never mutates it.
    direct = Search(world, search_items(inv, world))
    assert direct.can_access(world.locations[REWARDS[0]], CHILD)
    assert forest_exit.rule(direct.inventory(CHILD), CHILD, ALL_TIMES) is True


@pytest.mark.parametrize(
    "boomerang,sticks,done,reachable,expected",
    [
        (True, True, False, True, True),
        (False, True, False, True, False),
        (True, False, False, True, False),
        (False, False, True, True, True),
        (True, True, False, False, False),
    ],
    ids=["combat-ready", "no-stun", "no-damage", "saved-win-spent-supplies", "unreachable-boss"],
)
def test_local_projection_keeps_the_generator_combat_and_region_requirements(
    generator_world, boomerang, sticks, done, reachable, expected
):
    settings, original = generator_world
    boss, warp = original.regions[BOSS], original.regions[WARP]
    # Isolate the actual compiled encounter: no outside drops or shops can supply a missing attack.
    world = replace(
        original,
        start=BOSS if reachable else "Blocked Root",
        regions={
            BOSS: replace(boss, exits=[exit for exit in boss.exits if exit.target == WARP]),
            WARP: replace(warp, exits=[]),
            "Blocked Root": Region("Blocked Root"),
        },
        locations={name: original.locations[name] for name in REWARDS},
        events=[event for event in original.events if event.region == BOSS],
    )
    held = HELD | stock("Item_Boomerang", int(boomerang)) | stock("Item_DekuStick", int(sticks))
    held |= stock("Item_DekuNut", 0)
    logic = tracker(world, settings)
    state = report(logic, {"Deku Tree": list(REWARDS)}, flags(done), held)
    assert all(row["in_logic"][CHILD] is expected for row in rows(state).values()), state["areas"]
    inv = inventory(seed(), parse(flags(done), held), world)
    assert logic.search(inv).can_reach(WARP, CHILD) is expected


@pytest.mark.parametrize("opened", [False, None, True], ids=["not-shown", "unread-gate", "shown"])
def test_kakariko_guard_approach_is_not_self_gated_but_downstream_checks_stay_saved(generator_world, opened):
    settings, world = generator_world
    story = load_mapping().story
    saved = {
        "Sequence_IsChildhood": True,
        GOHMA_FLAG: True,
        **{story[name].flag: True for name in ("Met Child Zelda", "Field Owl Arrival")},
    }
    if opened is not None:
        saved[GATE_FLAG] = opened
    held = CHILD_GEAR | stock("Item_ZeldaLetter")
    approach = "Kak Anju as Child"  # A day-accessible village check; no separate night-time prerequisite.
    mask = "Market Mask Shop Item 6"
    logic = tracker(world, settings)
    state = report(logic, {"Kakariko": [approach], "Market": [mask]}, saved, held)
    found = rows(state)
    assert found[approach]["in_logic"][CHILD] is True
    assert not heads(state)["Kakariko"].get("after_events", {}).get(CHILD)
    assert found[mask]["in_logic"][CHILD] is (opened is True)
    inv = inventory(seed(), parse(saved, held), world)
    search = logic.search(inv)
    assert search.can_reach("Kakariko Village", CHILD)
    assert search.can_reach("Kak Behind Gate", CHILD) is (opened is True)
    if opened is False:
        assert heads(state)["Market"]["after_events"][CHILD] == [GUARD_STEP]
    elif opened is None:
        assert "after_events" not in heads(state)["Market"]
