"""Independent Anju sources retain the native Talon/Epona departure prerequisite."""

import pytest

from clawshot.formats import byml
from clawshot.patch import trade_availability as availability
from clawshot.patch.trade_handins import load
from clawshot.save import key


def conditions():
    checks, _ = load()
    names = (
        availability.WOKE_TALON,
        availability.TALON_LEFT,
        checks["Kak Anju as Adult"].flag,
        checks["Kak Anju Trade Pocket Cucco"].flag,
    )
    tree = {
        "Data": {
            "Bool": [
                {"Hash": byml.U32(key(name)), "DefaultValue": False, "SaveFileIndex": byml.I32(0)} for name in names
            ],
            "BoolExp": [
                {
                    "Hash": byml.U32(key(availability.CUCCO_PRELOAD)),
                    "SaveFileIndex": byml.I32(-1),
                    "Values": [
                        [byml.U64(11), byml.U64(key("Step_SubEvent_GetSwordBigGoron"))],
                        [byml.U64(2), byml.U64(key("Ready"))],
                        [byml.U64(5)],
                        [byml.U64(12), byml.U64(key("Step_SubEvent_GetSwordBigGoron"))],
                        [byml.U64(2), byml.U64(key("Step02"))],
                        [byml.U64(5)],
                        [byml.U64(3)],
                    ],
                }
            ],
        },
        "MetaData": {"SyntheticSentinel": 73},
    }
    after = byml.read(availability.definitions_transform(byml.write(tree)))
    assert after["MetaData"] == tree["MetaData"]
    assert after["Data"]["Bool"] == tree["Data"]["Bool"]
    return names, {int(row["Hash"]): row["Values"] for row in after["Data"]["BoolExp"]}


def evaluate(rows, name, values):
    stack = []
    for command in rows[key(name)]:
        op = int(command[0])
        if op == 0:
            stack.append(values.get(int(command[1]), False))
        elif op == 3:
            right, left = stack.pop(), stack.pop()
            stack.append(left and right)
        elif op == 5:
            stack.append(not stack.pop())
        else:
            raise AssertionError(command)
    assert len(stack) == 1
    return stack[0]


@pytest.mark.parametrize(
    "woke,left,done,expected",
    [
        (False, False, False, False),
        (True, False, False, False),
        (False, True, False, False),
        (True, True, False, True),
        (True, True, True, False),
    ],
)
def test_cucco_offer_requires_both_native_story_flags_and_its_own_uncompleted_check(woke, left, done, expected):
    names, rows = conditions()
    values = {key(names[0]): woke, key(names[1]): left, key(names[3]): done}
    assert evaluate(rows, availability.CUCCO_AVAILABLE, values) is expected


def test_remotely_started_hatch_or_owned_cojiro_does_not_complete_egg_offer():
    names, rows = conditions()
    values = {
        key(names[2]): False,
        key("SubEvent_GetSwordBigGoron_IsAfter_Ready_Exp"): True,
        key("IsGet.Item_CojiroCucco"): True,
    }
    assert evaluate(rows, availability.EGG_AVAILABLE, values) is True
    values[key(names[2])] = True
    assert evaluate(rows, availability.EGG_AVAILABLE, values) is False


def test_schedules_select_independent_sources_without_changing_their_native_event_bodies():
    before = {
        "ConditionalSchedule": [
            {
                "ConditionFlag": "SubEvent_GetSwordBigGoron_IsAfter_Ready_Exp",
                "IsReverseCondition": True,
                "SyntheticEventBody": "EggOffer",
            },
            {"ConditionFlag": "SyntheticSisterArrival", "SyntheticEventBody": "Sister"},
            {
                "ConditionFlag": "GetSwordBigGoron_IsAfterReady_AND_AfterGetBrokenSword",
                "SyntheticEventBody": "CuccoExchange",
            },
        ],
        "DefaultSchedule": {"SyntheticEventBody": "OrdinaryTalk"},
    }
    after = byml.read(availability.anju_schedule_transform(byml.write(before)))
    names, rows = conditions()

    def selected(values):
        for row in after["ConditionalSchedule"]:
            name = row["ConditionFlag"]
            value = evaluate(rows, name, values) if key(name) in rows else values.get(key(name), False)
            if value != row.get("IsReverseCondition", False):
                return row["SyntheticEventBody"]
        return after["DefaultSchedule"]["SyntheticEventBody"]

    assert selected({key(names[2]): False}) == "EggOffer"
    assert selected({key(names[2]): True, key(names[0]): True}) == "OrdinaryTalk"
    ready = {key(names[2]): True, key(names[0]): True, key(names[1]): True}
    assert selected(ready) == "CuccoExchange"
    assert selected({**ready, key(names[3]): True}) == "OrdinaryTalk"


def test_cucco_show_event_can_load_outside_the_old_stage_window_but_not_after_its_check():
    names, rows = conditions()
    values = {key(names[3]): False}
    assert evaluate(rows, availability.CUCCO_PRELOAD, values) is True
    values[key(names[3])] = True
    assert evaluate(rows, availability.CUCCO_PRELOAD, values) is False
