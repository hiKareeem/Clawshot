"""Authored delivery/minigame transactions; no game-derived fixture graphs."""

import copy
import hashlib

import pytest

from clawshot.formats import byml, evfl
from clawshot.patch import trade_no_spoil as policy
from clawshot.save import key


def common():
    actors = [
        evfl.Actor(
            "ChallengeSystemActor",
            actions=[
                "EventTriggerMiniGameTimerSetting",
                "EventTriggerMiniGameTimerStart",
                "EventTriggerMiniGameTimerStop",
                "EventTriggerUnshowTimerUI",
            ],
        ),
        evfl.Actor("GameSystemActor", actions=["EventTriggerRequestAutoSave"]),
    ]
    events, entries = [], []
    for entry, (name, limit) in policy.STARTS.items():
        index = len(events)
        entries.append(evfl.EntryPoint(entry, index))
        events.extend(
            [
                evfl.ActionEvent(name, 0, 0, index + 1, {"IsCountDown": True, "TimerLimit": limit}),
                evfl.ActionEvent("Start" + name, 0, 1),
            ]
        )
    index = len(events)
    entries.append(evfl.EntryPoint("BigGoronTimerStop", index))
    events.extend(
        [
            evfl.ActionEvent("Event50", 0, 2, index + 1),
            evfl.ActionEvent("Event49", 0, 3, index + 2),
            evfl.ActionEvent("Event51", 1, 0),
        ]
    )
    index = len(events)
    entries.append(evfl.EntryPoint("SyntheticMinigame", index))
    events.extend(
        [
            evfl.ActionEvent("RaceSet", 0, 0, index + 1, {"IsCountDown": True, "TimerLimit": 60}),
            evfl.ActionEvent("RaceStart", 0, 1),
        ]
    )
    return evfl.EventFlowFile(policy.COMMON, flowchart=evfl.Flowchart(policy.COMMON, actors, events, entries))


def run(document, entry, *, clock=None, stock=None, flags=None):
    chart = document.flowchart
    clock, stock, flags = dict(clock or {}), dict(stock or {}), dict(flags or {})
    effects = []
    index = chart.entry_point(entry).main_event
    for _ in range(200):
        if index == evfl.NONE:
            return clock, stock, effects
        node = chart.events[index]
        if isinstance(node, evfl.SubFlowEvent):
            stock[node.params["ReveiveItem"] if "ReveiveItem" in node.params else node.params["ActorName"]] = 1
            effects.append("replacement")
            index = node.next
            continue
        actor = chart.actors[node.actor]
        if isinstance(node, evfl.SwitchEvent):
            answer = flags.get(node.params["GameDataName"], False)
            index = dict(node.cases).get(0 if answer else 1, evfl.NONE)
            continue
        command = actor.actions[node.action]
        if command == "EventTriggerMiniGameTimerSetting":
            clock["remaining"] = node.params["TimerLimit"]
        elif command == "EventTriggerMiniGameTimerStart":
            clock["counting"] = True
        elif command == "EventTriggerMiniGameTimerStop":
            clock["counting"] = False
        elif command == "EventTriggerUnshowTimerUI":
            clock["visible"] = False
        elif command == "EventTriggerAddOrRemovePouchContent":
            stock[node.params["Actor"]] -= 1
        else:
            effects.append(command)
        index = node.next
    raise AssertionError("delivery return route loops")


@pytest.mark.parametrize("entry", tuple(policy.STARTS))
@pytest.mark.parametrize("counting", [False, True])
def test_delivery_entry_never_starts_or_replaces_a_minigame_timer(entry, counting):
    document = evfl.read(policy.common_transform(evfl.write(common())))
    clock = {"counting": counting, "remaining": 43.125, "visible": counting}
    held = dict.fromkeys(policy.ITEMS, 1)
    actual_clock, actual_stock, effects = run(document, entry, clock=clock, stock=held)
    assert actual_clock == clock
    assert actual_stock == held
    assert effects == []


def test_delivery_stop_saves_without_stopping_or_hiding_an_unrelated_minigame():
    document = evfl.read(policy.common_transform(evfl.write(common())))
    clock = {"counting": True, "remaining": 43.125, "visible": True}
    actual_clock, _, effects = run(document, "BigGoronTimerStop", clock=clock)
    assert actual_clock == clock
    assert effects == ["EventTriggerRequestAutoSave"]


def test_unrelated_minigame_still_sets_and_starts_its_own_countdown():
    document = evfl.read(policy.common_transform(evfl.write(common())))
    actual_clock, _, _ = run(document, "SyntheticMinigame")
    assert actual_clock == {"remaining": 60, "counting": True}


def evaluate(values, counting):
    stack = []
    for instruction in values:
        op = int(instruction[0])
        if op == 0:
            assert int(instruction[1]) == key(policy.TIMER_COUNTING)
            stack.append(counting)
        elif op == 5:
            stack.append(not stack.pop())
        elif op == 3:
            right, left = stack.pop(), stack.pop()
            stack.append(left and right)
        else:
            raise AssertionError(op)
    assert len(stack) == 1
    return stack[0]


@pytest.mark.parametrize("counting", [False, True])
def test_trade_condition_is_false_even_while_minigame_counts_without_changing_saved_fields(counting):
    values = [[byml.U64(0), byml.U64(key("SyntheticNativePredicate"))]]
    tree = {
        "Data": {
            "BoolExp": [
                {
                    "Hash": byml.U32(key(policy.COUNTING)),
                    "ResetTypeValue": byml.I32(0),
                    "SaveFileIndex": byml.I32(-1),
                    "Values": values,
                },
                {"Hash": byml.U32(key("SyntheticRace")), "Values": values},
            ],
            "Bool": [{"Hash": byml.U32(key(policy.TIMER_COUNTING)), "DefaultValue": counting}],
            "UInt": [{"Hash": byml.U32(key("SyntheticClaimStamp")), "DefaultValue": byml.U32(17)}],
        },
        "MetaData": {"SaveDataSize": [byml.I32(40)]},
    }
    expected = copy.deepcopy(tree)
    digest = hashlib.sha256(byml.write({"Values": values})).hexdigest()
    result = byml.read(policy.state_transform(byml.write(tree), expected_values_sha256=digest))
    actual = result["Data"]["BoolExp"][0]["Values"]
    assert evaluate(actual, counting) is False
    expected["Data"]["BoolExp"][0]["Values"] = actual
    assert byml.same(result, expected)


def giver_graph(giver):
    npc = giver.flow if giver.flow != "Npc_Hylia_045_Adult" else "Npc_EventStarter"
    actors = [
        evfl.Actor("GameDataActor", queries=["EventQueryIsGameDataBool", "EventQueryIsGameDataBoolExp"]),
        evfl.Actor(npc, actions=["EventTalk"]),
        evfl.Actor("PouchSystemActor", actions=["EventTriggerAddOrRemovePouchContent"]),
    ]
    events = [evfl.ActionEvent("RepeatTalk", 1, 0)]
    if giver.flow == "Npc_Hylia_017_Adult":
        events[0].name = giver.fallback
        events[0].params = {"MessageId": f"EventFlowMsg/{giver.flow}:Talk_09"}
    else:
        field = (
            "Npc_Zora_KingZora_SageOfWaterClearedTalk"
            if giver.flow == "Npc_Zora_KingZora_adult"
            else "Npc_Hylia_045_Child_Medicine"
        )
        events.append(evfl.SwitchEvent(giver.fallback, 0, 0, [(0, 0), (1, 0)], {"GameDataName": field, "Index": -1}))
    if giver.flow == "Npc_Zora_KingZora_adult":
        events.append(evfl.ActionEvent("Event176", 1, 0))
        for name, expression in (("Event103", "Step08_01"), ("Event37", "Step08")):
            events.append(
                evfl.SwitchEvent(
                    name,
                    0,
                    1,
                    [(0, 0), (1, 0)],
                    {"GameDataName": f"SubEvent_GetSwordBigGoron_IsAfter_{expression}_Exp"},
                )
            )
    grants = []
    for name, parameter in giver.grants:
        grants.append(len(events))
        events.append(evfl.SubFlowEvent(name, "SyntheticNativeGrant", "Give", params={parameter: giver.item}))
    take = len(events)
    events.append(evfl.ActionEvent(giver.give_up_take, 2, 0, params={"Actor": giver.item, "Num": -1}))
    entries = [evfl.EntryPoint(entry, grants[0]) for entry in giver.retry_entries]
    entries.extend(evfl.EntryPoint(f"DirectGrant{i}", index) for i, index in enumerate(grants))
    entries.append(evfl.EntryPoint("DirectGiveUp", take))
    return evfl.EventFlowFile(giver.flow, flowchart=evfl.Flowchart(giver.flow, actors, events, entries))


@pytest.mark.parametrize("giver", policy.GIVERS, ids=lambda giver: giver.flow)
def test_repeat_and_direct_retry_paths_chat_without_replacement_or_input_loss(giver):
    document = giver_graph(giver)
    document = evfl.read(policy.giver_transform(giver)(evfl.write(document)))
    held = dict.fromkeys((*policy.ITEMS, "SyntheticChildLetter"), 1)
    for entry in document.flowchart.entry_points:
        _, actual, effects = run(document, entry.name, stock=held)
        assert actual == held
        assert effects == ["EventTalk"]


def test_disabled_policy_does_not_read_missing_sources(tmp_path):
    assert policy.build(tmp_path / "absent-dump", enabled=False) == {}
