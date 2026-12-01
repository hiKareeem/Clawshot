"""Synthetic caller execution: no decoded/native event graph fixtures."""

from collections import Counter

import pytest

from clawshot.formats import evfl
from clawshot.patch.plan import PatchError
from clawshot.patch.trade_handins import QUEST, Check, caller_transform


def fixture():
    actors = [
        evfl.Actor("GameDataActor", actions=["EventTriggerSetGameDataBool"]),
        evfl.Actor("PouchSystemActor", actions=["EventTriggerAddOrRemovePouchContent"]),
        evfl.Actor("GameSystemActor", queries=["EventQueryTalkChoice2"]),
        evfl.Actor("ChallengeSystemActor", actions=["EventExecuteProgressChallengeStep"]),
    ]
    stages = {"Progress": "SyntheticAccepted", "DeclineProgress": "SyntheticDeclined"}
    events = [
        evfl.SwitchEvent("Choice", 2, 0, [(0, 1), (1, 4)]),
        evfl.SubFlowEvent("Grant", "SyntheticWrapper", "Give", 2, {"ActorName": "VanillaReward"}),
        evfl.ActionEvent("Take", 1, 0, 3, {"Actor": "ActualInput", "Num": -1}),
        evfl.ActionEvent("Progress", 3, 0, evfl.NONE, {"ChallengeName": QUEST, "StepName": stages["Progress"]}),
        evfl.ActionEvent("Cancel", 0, 0, 5, {"GameDataName": "NativeCancel", "Value": True, "Index": -1}),
        evfl.ActionEvent(
            "DeclineProgress", 3, 0, evfl.NONE, {"ChallengeName": QUEST, "StepName": stages["DeclineProgress"]}
        ),
    ]
    chart = evfl.Flowchart(
        "SyntheticTrader", actors, events, [evfl.EntryPoint("Show", 0), evfl.EntryPoint("Direct", 1)]
    )
    check = Check(
        "Synthetic check",
        chart.name,
        "Grant",
        "ActorName",
        "VanillaReward",
        "SyntheticWrapper",
        "Give",
        ("Choice",),
        "ActualInput",
        "Take",
    )
    document = evfl.EventFlowFile(chart.name, flowchart=chart)
    return document, check, stages


def patched():
    document, check, stages = fixture()
    encoded = caller_transform((check,), {check.name: "AssignedReward"}, stages)(evfl.write(document))
    return evfl.read(encoded).flowchart, check


def execute(chart, stocks, flags, *, choice=0, capacity=0, entry="Show"):
    effects = []
    current = chart.entry_point(entry).main_event
    for _ in range(100):
        if current == evfl.NONE:
            return effects
        node = chart.events[current]
        if isinstance(node, evfl.SubFlowEvent):
            assert (node.flowchart, node.entry_point) == ("SyntheticWrapper", "Give")
            actor = node.params["ActorName"]
            stocks[actor] += 1
            effects.append(("grant", actor))
            current = node.next
            continue
        actor = chart.actors[node.actor]
        if isinstance(node, evfl.SwitchEvent):
            command = actor.queries[node.query]
            if command == "EventQueryTalkChoice2":
                result = choice
            elif command == "EventQueryIsGameDataBool":
                result = 0 if flags.get(node.params["GameDataName"], False) else 1
            elif command == "EventQueryIsExistInPouch":
                result = 0 if stocks[node.params["Actor"]] >= node.params["Num"] else 1
            elif command == "EventQueryCanAddToPorch":
                # Only the assigned reward is admitted; querying the vanilla actor is a visible bug.
                result = capacity if node.params["Actor"] == "AssignedReward" else 2
            else:
                raise AssertionError(command)
            current = dict(node.cases).get(result, evfl.NONE)
        else:
            command = actor.actions[node.action]
            if command == "EventTriggerSetGameDataBool":
                flags[node.params["GameDataName"]] = node.params["Value"]
                effects.append(("flag", node.params["GameDataName"]))
            elif command == "EventTriggerAddOrRemovePouchContent":
                token = node.params["Actor"]
                assert stocks[token] >= 1
                stocks[token] += node.params["Num"]
                effects.append(("take", token))
            else:
                raise AssertionError(f"obsolete scalar action reached: {command}")
            current = node.next
    raise AssertionError("caller did not terminate")


@pytest.mark.parametrize("capacity", [0, 1])
def test_acceptance_consumes_only_actual_input_and_commits_after_the_grant(capacity):
    chart, check = patched()
    stocks = Counter(ActualInput=1, OtherToken=1)
    flags = {}
    effects = execute(chart, stocks, flags, capacity=capacity)
    assert effects == [("grant", "AssignedReward"), ("take", "ActualInput"), ("flag", check.flag)]
    assert stocks == Counter(AssignedReward=1, OtherToken=1)
    assert flags[check.flag] is True
    stocks["ActualInput"] = 1  # A later duplicate never repeats this check.
    assert execute(chart, stocks, flags) == [("flag", "NativeCancel")]
    assert stocks["ActualInput"] == stocks["AssignedReward"] == stocks["OtherToken"] == 1


def test_decline_then_accept_does_not_complete_or_consume_on_no():
    chart, check = patched()
    stocks, flags = Counter(ActualInput=1, OtherToken=1), {}
    assert execute(chart, stocks, flags, choice=1) == [("flag", "NativeCancel")]
    assert stocks == Counter(ActualInput=1, OtherToken=1) and check.flag not in flags
    execute(chart, stocks, flags)
    assert stocks == Counter(AssignedReward=1, OtherToken=1) and flags[check.flag]


@pytest.mark.parametrize("entry", ["Show", "Direct"])
def test_wrong_input_and_failed_admission_cannot_take_or_complete(entry):
    chart, check = patched()
    for stocks, capacity in [
        (Counter(OtherToken=1, VanillaReward=1), 0),
        (Counter(ActualInput=1, OtherToken=1), 2),
        (Counter(ActualInput=1, AssignedReward=1, OtherToken=1), 2),
    ]:
        original = stocks.copy()
        flags = {}
        effects = execute(chart, stocks, flags, entry=entry, capacity=capacity)
        assert all(kind == "flag" and name == "NativeCancel" for kind, name in effects)
        assert stocks == original and check.flag not in flags


def test_changed_native_input_is_rejected_instead_of_consuming_another_actor():
    document, check, stages = fixture()
    document.flowchart.events[2].params["Actor"] = "OtherToken"
    with pytest.raises(PatchError, match="input take differs"):
        caller_transform((check,), {}, stages)(evfl.write(document))


def test_native_kept_input_is_not_consumed_by_a_successful_check():
    from dataclasses import replace

    document, check, stages = fixture()
    document.flowchart.events[1].next = 3
    check = replace(check, take=None, keep_input=True)
    encoded = caller_transform((check,), {check.name: "AssignedReward"}, stages)(evfl.write(document))
    chart = evfl.read(encoded).flowchart
    stocks, flags = Counter(ActualInput=1, OtherToken=1), {}
    assert execute(chart, stocks, flags) == [("grant", "AssignedReward"), ("flag", check.flag)]
    assert stocks == Counter(ActualInput=1, AssignedReward=1, OtherToken=1)
