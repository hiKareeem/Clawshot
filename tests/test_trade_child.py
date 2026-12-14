"""Synthetic execution catches lost sources, false receipts and backwards story writes."""

from collections import Counter

import pytest
from test_trade_hatch import fixture as receipt_fixture

from clawshot.formats import evfl
from clawshot.patch import trade_child as child
from clawshot.patch import trade_hatch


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


@pytest.mark.parametrize(
    "owned,success,started", [(False, True, False), (True, True, False), (False, False, False), (False, True, True)]
)
def test_only_successful_first_child_egg_receipt_starts_native_hatching(owned, success, started):
    document, commits = receipt_fixture()
    original = document.flowchart.actors[0].params.copy()
    document = evfl.read(trade_hatch.receipt_transform(document.name, commits, child=True)(evfl.write(document)))
    egg = "Item_WeirdEgg"
    stock, _, effects = execute(
        document,
        stock={egg: int(owned)},
        success=success,
        expressions={child.HATCH_BEFORE: not started},
    )
    assert stock[egg] == int(owned or success)
    assert [effect for effect in effects if effect[0] == "step"] == (
        [("step", "Goto_HyruleCastle", "Step03")] if not owned and success and not started else []
    )
    challenge = next(actor for actor in document.flowchart.actors if actor.name == "ChallengeSystemActor")
    assert challenge.params == original and challenge.params is not None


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


def hatch_fixture():
    chart = evfl.Flowchart(
        "Goto_HyruleCastle",
        [
            evfl.Actor("PouchSystemActor", actions=["EventTriggerAddOrRemovePouchContent"]),
            evfl.Actor("ChallengeSystemActor", actions=["EventExecuteProgressChallengeStep"]),
        ],
        [
            evfl.SubFlowEvent("Request", "", "EggHatch", 1),
            evfl.ActionEvent(
                "Advance", 1, 0, evfl.NONE, {"ChallengeName": "Goto_HyruleCastle", "StepName": "Step03_02"}
            ),
            evfl.ActionEvent("TakeEgg", 0, 0, 3, {"Actor": "Item_WeirdEgg", "Num": -1}),
            evfl.ActionEvent("GiveCucco", 0, 0, evfl.NONE, {"Actor": "Item_AlarmCucco", "Num": 1}),
        ],
        [evfl.EntryPoint("Step03_01_Npc_Navi_StepStart", 0), evfl.EntryPoint("EggHatch", 2)],
    )
    document = evfl.EventFlowFile(chart.name, flowchart=chart)
    return evfl.read(child.hatch_transform(evfl.write(document)))


@pytest.mark.parametrize("entry", ("Step03_01_Npc_Navi_StepStart", "EggHatch"))
@pytest.mark.parametrize("cucco", (0, 1))
def test_native_hatch_request_without_egg_neither_grants_cucco_nor_advances_castle(entry, cucco):
    original = {"Item_WeirdEgg": 0, "Item_AlarmCucco": cucco, "Item_ZeldaLetter": 1}
    stock, _, effects = execute(hatch_fixture(), entry=entry, stock=original)
    assert stock == Counter(original)
    assert effects == []


def test_real_remote_egg_receipt_hatches_once_without_malon_source_or_losing_letter():
    document, commits = receipt_fixture()
    document = evfl.read(trade_hatch.receipt_transform(document.name, commits, child=True)(evfl.write(document)))
    stock, fields, effects = execute(document, stock={"Item_ZeldaLetter": 1}, expressions={child.HATCH_BEFORE: True})
    assert stock["Item_WeirdEgg"] == 1
    assert ("step", "Goto_HyruleCastle", "Step03") in effects
    assert not fields.get(child.CHECKS[0].flag, False)
    stock, fields, effects = execute(hatch_fixture(), entry="Step03_01_Npc_Navi_StepStart", stock=stock, fields=fields)
    assert stock == Counter({"Item_WeirdEgg": 0, "Item_AlarmCucco": 1, "Item_ZeldaLetter": 1})
    assert effects == [("step", "Goto_HyruleCastle", "Step03_02")]
    repeated, _, effects = execute(hatch_fixture(), entry="Step03_01_Npc_Navi_StepStart", stock=stock, fields=fields)
    assert repeated == stock and effects == []


@pytest.mark.parametrize("egg", (0, 1))
def test_shuffled_malon_check_never_initializes_hatch_and_empty_trigger_cannot_supply_its_egg(egg):
    stock, fields, effects = execute(
        source_fixture(child.CHECKS[0], "TBox_Rupee_Blue"),
        stock={"Item_WeirdEgg": egg, "Item_ZeldaLetter": 1},
    )
    assert fields[child.CHECKS[0].flag] is True and stock["TBox_Rupee_Blue"] == 1
    assert not any(effect[0] == "step" for effect in effects)
    stock, _, effects = execute(hatch_fixture(), entry="Step03_01_Npc_Navi_StepStart", stock=stock, fields=fields)
    assert stock["Item_ZeldaLetter"] == 1
    assert stock["Item_AlarmCucco"] == egg and stock["Item_WeirdEgg"] == 0
    assert effects == ([("step", "Goto_HyruleCastle", "Step03_02")] if egg else [])
