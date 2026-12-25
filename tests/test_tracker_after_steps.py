"""What Checks still needs from the player, not a change to what the seed can reach."""

from test_r22_tracker_reports import OPEN, RUPEES, SHIELD_SHOP, heads, report, rows, tracker
from test_tracker_logic_inventory import stock

from clawshot.generate import Settings
from clawshot.patch.logic_world import logic_world
from clawshot.world import build_world

SENDOFF = "HavePlayedEvent.Dm_HrlField_0020"
ARRIVAL = "HyruleField_ArriveEntrance"
LESSON = "Meet Zelda and finish Impa's lesson"
CHILD = {"child": [LESSON], "either": [LESSON]}


def test_night_checks_explain_the_lesson_before_sendoff_and_again_after_rollback():
    settings, world = logic_world(Settings(forest="open"))
    logic = tracker(world, settings)
    night = ("Market Lost Dog", "Market Treasure Chest Game Reward", "Kak GS Near Gate Guard")
    areas = {"Market": night[:2], "Kakariko": night[2:], "Castle": ["Song from Impa"]}
    gear = (
        stock("Weapon_Sword_Kokiri")
        | stock("Item_AlarmCucco")
        | stock("Item_Ocarina_Fairy")
        | stock("Item_Ocarina_Time", 0)
        | stock("Armor_GlassTruth")
        | {"PlayerStatus.MPMax": 240}
    )
    # The same tracker and gear throughout. A save missing the Bool is not proof of an unfinished lesson.
    before = {ARRIVAL: True, SENDOFF: False}
    for flags, needed in (
        (before, True),
        ({ARRIVAL: True}, False),
        ({ARRIVAL: True, SENDOFF: True}, False),
        ({ARRIVAL: False, SENDOFF: True}, False),
        (before, True),
    ):
        state = report(logic, areas, flags, gear)
        checks = rows(state)
        assert heads(state)["Market"]["in_logic"] == {"child": 2, "adult": 0, "either": 2}
        for name in night:
            row = checks[name]
            assert row["in_logic"] == {"child": True, "adult": False, "either": True}, row
            assert row.get("after_steps", {}) == (CHILD if needed else {}), (flags, row)
        assert checks["Song from Impa"]["in_logic"]["child"]
        assert "after_steps" not in checks["Song from Impa"]


def test_either_can_take_an_adult_bypass_and_a_day_route_never_needs_the_lesson():
    world = build_world(
        {
            "start": "Root",
            "goal": "True",
            "items": {"Boomerang": {}},
            "regions": [
                {
                    "name": "Root",
                    "events": {"Met Child Zelda": "age == 'child'", "Time Flows": "'Met Child Zelda'"},
                    "locations": {
                        "Shortcut": {"type": "Chest", "rule": "age == 'adult' or 'Time Flows'"},
                        "Day or night": {"type": "Chest", "rule": "Boomerang or 'Time Flows'"},
                        "Blocked": {"type": "Chest", "rule": "False"},
                    },
                }
            ],
        }
    )
    state = report(tracker(world), {"Field": list(world.locations)}, {SENDOFF: False}, stock("Item_Boomerang"))
    checks = rows(state)
    assert checks["Shortcut"]["in_logic"] == {"child": True, "adult": True, "either": True}
    assert checks["Shortcut"]["after_steps"] == {"child": [LESSON]}
    assert checks["Day or night"]["in_logic"]["child"] and "after_steps" not in checks["Day or night"]
    assert not checks["Blocked"]["in_logic"]["either"] and "after_steps" not in checks["Blocked"]


def test_shield_purchase_bypasses_the_lesson_only_when_the_save_can_afford_it():
    world = build_world(
        {
            "start": "Root",
            "goal": "True",
            "items": {"Deku Shield": {}},
            "regions": [
                {
                    "name": "Root",
                    "events": {"Met Child Zelda": "age == 'child'"},
                    "exits": {"KF Kokiri Shop": "True"},
                    "locations": {"Chest": {"type": "Chest", "rule": "'Met Child Zelda' or 'Deku Shield'"}},
                },
                {
                    "name": "KF Kokiri Shop",
                    "locations": {SHIELD_SHOP: {"type": "Shop", "rule": "True", "vanilla": "Deku Shield"}},
                },
            ],
        }
    )
    logic = tracker(world, Settings(shuffle=("Chest",), cheap_deku_shield=True))
    flags = {SENDOFF: False, "IsGet.Weapon_Shield_Deku": False}
    for rupees in (9, 10):
        saved = stock("Weapon_Shield_Deku", 0) | {RUPEES: rupees}
        chest = rows(report(logic, {"Forest": ["Chest"]}, flags, saved))["Chest"]
        assert chest["in_logic"] == OPEN
        if rupees == 9:
            # Adult has a same-age alternative after restocking rupees. Either can still use the child route.
            assert chest["after_steps"] == CHILD
            assert chest["restock"]["adult"]
        else:
            assert "after_steps" not in chest


def test_a_night_only_silver_puzzle_is_recomputed_with_the_same_stick_restock():
    group = "Silver Rupee (Ice Cavern Spinning Scythe)"
    world = build_world(
        {
            "start": "Root",
            "goal": "True",
            "items": {"Deku Stick Drop": {"type": "Drop"}, group: {"type": "SilverRupee"}},
            "regions": [
                {
                    "name": "Root",
                    "events": {"Met Child Zelda": "True", "Deku Stick Drop": "True"},
                    "locations": {
                        **{
                            f"Rupee {i}": {"type": "SilverRupee", "vanilla": group, "rule": "'Met Child Zelda'"}
                            for i in range(5)
                        },
                        "Ice Chest": {
                            "type": "Chest",
                            "rule": "Deku_Stick_Drop and (Silver_Rupee_Ice_Cavern_Spinning_Scythe, 5)",
                        },
                        "Stick Chest": {"type": "Chest", "rule": "Deku_Stick_Drop"},
                    },
                }
            ],
        }
    )
    logic = tracker(world)
    for solved in (False, True):
        flags = {SENDOFF: False, "IceCavern_Room05_Unlocked": solved}
        checks = rows(report(logic, {"Ice": ["Ice Chest", "Stick Chest"]}, flags, stock("Item_DekuStick", 0)))
        assert checks["Stick Chest"]["restock"]["either"] and "after_steps" not in checks["Stick Chest"]
        ice = checks["Ice Chest"]
        assert ice["restock"]["either"] and ice["in_logic"]["either"]
        if solved:
            assert "after_steps" not in ice and "after_puzzles" not in ice
        else:
            assert ice["after_steps"]["either"] == [LESSON]
            assert ice["after_puzzles"]["either"] == ["the silver rupees in the Ice Cavern's scythe room"]
