"""Synthetic execution catches lost sources, missing Cuccos and backwards story writes."""

from collections import Counter

import pytest

from clawshot.formats import evfl
from clawshot.patch import trade_child as child


def execute(
    document,
    *,
    entry="Give",
    stock=None,
    fields=None,
    expressions=None,
    capacity=0,
    success=True,
    reward="Item_WeirdEgg",
):
    chart = document.flowchart
    stock, fields = Counter(stock or {}), dict(fields or {})
    expressions = dict(expressions or {})
    effects = []
    index = chart.entry_point(entry).main_event
    returns = []
    for _ in range(500):
        if index == evfl.NONE:
            if returns:
                index = returns.pop()
                continue
            return stock, fields, effects
        event = chart.events[index]
        if isinstance(event, evfl.SubFlowEvent):
            if not event.flowchart or event.flowchart == chart.name:
                returns.append(event.next)
                index = chart.entry_point(event.entry_point).main_event
                continue
            if success:
                stock[event.params["ActorName"]] += 1
                effects.append(("grant", event.params["ActorName"]))
            index = event.next
            continue
        actor = chart.actors[event.actor]
        params = event.params or {}
        if isinstance(event, evfl.SwitchEvent):
            command = actor.queries[event.query]
            if command == "EventQueryIsGameDataBool":
                result = 0 if fields.get(params["GameDataName"], False) else 1
            elif command == "EventQueryIsGameDataBoolExp":
                result = 0 if expressions.get(params["GameDataName"], False) else 1
            elif command == "EventQueryIsExistInPouch":
                result = 0 if stock[params["Actor"]] >= params["Num"] else 1
            elif command == "EventQueryCanAddToPorch":
                result = capacity
            else:
                raise AssertionError(command)
            index = dict(event.cases)[result]
            continue
        command = actor.actions[event.action]
        if command == "EventTriggerSetGameDataBool":
            fields[params["GameDataName"]] = params["Value"]
        elif command == "EventTriggerAddOrRemovePouchContent":
            actor_name = reward if isinstance(params["Actor"], evfl.Argument) else params["Actor"]
            if params["Num"] < 0 or success:
                stock[actor_name] = max(0, min(1, stock[actor_name] + params["Num"]))
        elif command == "EventExecuteProgressChallengeStep":
            effects.append(("step", params["ChallengeName"], params["StepName"]))
        elif command == "EventTransition":
            effects.append(("movie", params["EventName"]))
        elif command == "PayTen":
            stock["Rupees"] -= 10
        elif command == "Finish":
            effects.append(("finish",))
        else:
            raise AssertionError(command)
        index = event.next
    raise AssertionError("child trade graph failed to return to its native continuation")


def source_fixture(check, reward="SyntheticReward"):
    actors = [
        evfl.Actor("GameDataActor", queries=["EventQueryIsGameDataBoolExp"]),
        evfl.Actor("PouchSystemActor"),
        evfl.Actor("Synthetic", actions=["Finish"]),
        evfl.Actor(child.MALON),
    ]
    events = [
        evfl.SubFlowEvent(check.grant, check.wrapper_flow, check.wrapper_entry, 1, {check.param: check.vanilla}),
        evfl.ActionEvent("NativeTail", 2, 0),
    ]
    root = 0
    if check == child.CHECKS[0]:
        actors.append(evfl.Actor("ChallengeSystemActor", actions=["EventExecuteProgressChallengeStep"]))
        events[0].next = len(events)
        events.append(
            evfl.ActionEvent("Event46", 4, 0, 1, {"ChallengeName": "Goto_HyruleCastle", "StepName": "Step03"})
        )
        root = len(events)
        events.append(
            evfl.SwitchEvent(
                "Event41", 0, 0, [(0, evfl.NONE), (1, 0)], {"GameDataName": "Goto_HyruleCastle_IsAfter_Step02_01_Exp"}
            )
        )
    chart = evfl.Flowchart(check.flow, actors, events, [evfl.EntryPoint("Give", root)])
    document = evfl.EventFlowFile(chart.name, flowchart=chart)
    return evfl.read(child.source_transform(check, reward)(evfl.write(document)))


@pytest.mark.parametrize("check", child.CHECKS)
def test_source_once_state_does_not_depend_on_holding_the_vanilla_reward(check):
    document = source_fixture(check)
    stock, fields, effects = execute(
        document, stock={check.vanilla: 1}, expressions={"Goto_HyruleCastle_IsAfter_Step02_01_Exp": True}
    )
    assert stock[check.vanilla] == 1 and stock["SyntheticReward"] == 1
    assert fields[check.flag] is True
    assert effects == [("grant", "SyntheticReward"), ("finish",)]
    _, again, repeated = execute(document, stock=stock, fields=fields)
    assert again == fields and not repeated


@pytest.mark.parametrize("check", child.CHECKS)
def test_failed_admission_never_retires_a_child_source(check):
    stock, fields, effects = execute(source_fixture(check), capacity=2)
    assert not stock and not fields and not effects


@pytest.mark.parametrize(
    "item,completed", [("Item_AlarmCucco", "Talon_AfterWakeUp"), ("Item_ZeldaLetter", "Npc_Hylia_Soldier_003_GateOpen")]
)
@pytest.mark.parametrize("owned,done", [(False, False), (True, False), (True, True)])
def test_handin_uses_only_its_real_item_and_does_not_repeat(item, completed, owned, done):
    chart = evfl.Flowchart(
        "SyntheticHandin",
        [
            evfl.Actor("GameDataActor", actions=["EventTriggerSetGameDataBool"]),
            evfl.Actor("PouchSystemActor", actions=["EventTriggerAddOrRemovePouchContent"]),
            evfl.Actor("Synthetic", actions=["Finish"]),
        ],
        [
            evfl.ActionEvent("NativeTake", 1, 0, 1, {"Actor": item, "Num": -1}),
            evfl.ActionEvent("NativeStory", 0, 0, 2, {"GameDataName": completed, "Value": True}),
            evfl.ActionEvent("Tail", 2, 0),
        ],
        [evfl.EntryPoint("Give", 0)],
    )
    document = evfl.EventFlowFile(chart.name, flowchart=chart)
    document = evfl.read(child.handin_transform(chart.name, "Give", item, completed=completed)(evfl.write(document)))
    original = {item: int(owned), "SyntheticOtherTradeItem": 1}
    stock, fields, effects = execute(document, stock=original, fields={completed: done})
    assert stock["SyntheticOtherTradeItem"] == 1
    if owned and not done:
        assert stock[item] == 0 and fields[completed] is True and effects == [("finish",)]
    else:
        assert stock == Counter(original) and fields[completed] == done and not effects


@pytest.mark.parametrize("before", (True, False))
def test_late_child_actions_never_rewind_story_progress(before):
    chart = evfl.Flowchart(
        "SyntheticProgress",
        [
            evfl.Actor("ChallengeSystemActor", actions=["EventExecuteProgressChallengeStep"]),
            evfl.Actor("GameDataActor"),
            evfl.Actor("Synthetic", actions=["Finish"]),
        ],
        [
            evfl.ActionEvent("Advance", 0, 0, 1, {"ChallengeName": "SyntheticQuest", "StepName": "SyntheticStep"}),
            evfl.ActionEvent("Tail", 2, 0),
        ],
        [evfl.EntryPoint("Give", 0)],
    )
    document = evfl.EventFlowFile(chart.name, flowchart=chart)
    document = evfl.read(
        child.progress_transform(chart.name, {"Advance": ("SyntheticQuest", "SyntheticStep")})(evfl.write(document))
    )
    _, _, effects = execute(document, expressions={child.before_flag("SyntheticQuest", "SyntheticStep"): before})
    assert effects == ([("step", "SyntheticQuest", "SyntheticStep")] if before else []) + [("finish",)]


@pytest.mark.parametrize("cucco", (0, 1))
def test_shuffled_malon_check_never_starts_hatching_or_supplies_an_extra_cucco(cucco):
    stock, fields, effects = execute(
        source_fixture(child.CHECKS[0], "TBox_Rupee_Blue"),
        stock={"Item_AlarmCucco": cucco, "Item_ZeldaLetter": 1},
    )
    assert stock["Item_AlarmCucco"] == cucco and stock["Item_WeirdEgg"] == 0
    assert stock["Item_ZeldaLetter"] == 1 and stock["TBox_Rupee_Blue"] == 1
    assert fields[child.CHECKS[0].flag] is True
    assert effects == [("grant", "TBox_Rupee_Blue"), ("finish",)]


@pytest.mark.parametrize("capacity,done", [(0, False), (2, False), (2, True)])
def test_zelda_capacity_rejection_cannot_retire_her_story_or_replay_a_completed_reward(capacity, done):
    chart = evfl.Flowchart(
        "Goto_HyruleCastle",
        [
            evfl.Actor("EventSystemActor", actions=["EventTransition"]),
            evfl.Actor("PouchSystemActor"),
            evfl.Actor("GameDataActor", actions=["EventTriggerSetGameDataBool"]),
            evfl.Actor("Synthetic", actions=["Finish"]),
        ],
        [
            evfl.ActionEvent("Event31", 0, 0, 1, {"EventName": "Dm_HrlCastle_0050"}),
            evfl.ActionEvent("Story", 2, 0, 2, {"GameDataName": "SyntheticStoryComplete", "Value": True}),
            evfl.ActionEvent("Tail", 3, 0),
        ],
        [evfl.EntryPoint("Give", 0)],
    )
    document = evfl.EventFlowFile(chart.name, flowchart=chart)
    document = evfl.read(child.letter_admission("SyntheticReward")(evfl.write(document)))
    _, fields, effects = execute(document, capacity=capacity, fields={child.CHECKS[1].flag: done})
    if capacity == 2 and not done:
        assert fields == {child.CHECKS[1].flag: False} and not effects
    else:
        assert fields["SyntheticStoryComplete"] is True
        assert effects == ([] if done else [("movie", "Dm_HrlCastle_0050")]) + [("finish",)]


def gate_fixture():
    chart = evfl.Flowchart(
        "Npc_Hylia_Soldier_009_Child",
        [
            evfl.Actor("GameDataActor", queries=["EventQueryIsGameDataBool"], actions=["EventTriggerSetGameDataBool"]),
            evfl.Actor("SyntheticGate", actions=["PayTen", "Finish"]),
        ],
        [
            evfl.SwitchEvent("Event6", 0, 0, [(0, 1), (1, 4)], {"Index": -1, "GameDataName": "IsGet.Item_WeirdEgg"}),
            evfl.SwitchEvent(
                "Event36",
                0,
                0,
                [(0, 2), (1, 4)],
                {"Index": -1, "GameDataName": "HavePlayedEvent.HyruleCastle_FoundBySecurity"},
            ),
            evfl.SwitchEvent(
                "NativePaymentAdmission",
                0,
                0,
                [(0, 3), (1, 4)],
                {"Index": -1, "GameDataName": "SyntheticAcceptedAndCanPay"},
            ),
            evfl.ActionEvent("NativeTenRupeeFee", 1, 0, 5),
            evfl.ActionEvent("RefusedOrDeclined", 1, 1),
            evfl.ActionEvent(
                "NativeOpenGate",
                0,
                0,
                4,
                {"GameDataName": "Npc_Hylia_Soldier_009_Child_OpenTheGate", "Index": -1, "Value": True},
            ),
        ],
        [evfl.EntryPoint("Give", 0)],
    )
    return evfl.EventFlowFile(chart.name, flowchart=chart)


@pytest.mark.parametrize(
    "cucco,egg,caught,accepted",
    [
        (True, False, True, True),
        (False, True, True, True),
        (True, False, False, True),
        (True, False, True, False),
        (False, False, True, True),
    ],
)
def test_gate_requires_cucco_history_and_native_capture_and_keeps_payment(cucco, egg, caught, accepted):
    original = gate_fixture()
    document = evfl.read(child.gate_transform(evfl.write(original)))
    expected = evfl.read(evfl.write(original))
    expected.flowchart.events[0].params["GameDataName"] = "IsGet.Item_AlarmCucco"
    assert document == expected
    fields = {
        "IsGet.Item_AlarmCucco": cucco,
        "IsGet.Item_WeirdEgg": egg,
        "HavePlayedEvent.HyruleCastle_FoundBySecurity": caught,
        "SyntheticAcceptedAndCanPay": accepted,
    }
    stock, actual, _ = execute(document, stock={"Rupees": 18}, fields=fields)
    opens = cucco and caught and accepted
    assert stock["Rupees"] == (8 if opens else 18)
    assert actual.get("Npc_Hylia_Soldier_009_Child_OpenTheGate", False) is opens


def test_gate_refuses_a_changed_native_history_boundary_before_editing():
    document = gate_fixture()
    document.flowchart.events[0].params["GameDataName"] = "SyntheticDifferentGate"
    from clawshot.patch.plan import PatchError

    with pytest.raises(PatchError, match="outer gate history predicate differs"):
        child.gate_transform(evfl.write(document))
