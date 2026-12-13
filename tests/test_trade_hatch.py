"""Control-flow receipt snapshots must not mistake old ownership for a new Egg."""

import pytest

from clawshot.formats import evfl
from clawshot.patch import trade_hatch
from clawshot.patch.plan import PatchError


def fixture(count=1):
    actors = [
        evfl.Actor(
            "PouchSystemActor",
            actions=["EventTriggerAddOrRemovePouchContent"],
            params={"EventMemberCreateMethod": 0},
        ),
        evfl.Actor("SyntheticContinuation", actions=["Finish"]),
    ]
    events = [
        evfl.ActionEvent(f"Commit{index}", 0, 0, index + 1, {"Actor": evfl.Argument("ActorName"), "Num": 1})
        for index in range(count)
    ]
    events.append(evfl.ActionEvent("Continuation", 1, 0))
    chart = evfl.Flowchart("SyntheticReceipt", actors, events, [evfl.EntryPoint("Give", 0)])
    return evfl.EventFlowFile(chart.name, flowchart=chart), tuple(event.name for event in events[:-1])


def execute(document, reward, *, owned=False, succeeds=(True,), started=False):
    chart = document.flowchart
    stock = {trade_hatch.EGG: int(owned)}
    grants = iter(succeeds)
    starts = finished = 0
    index = chart.entry_point("Give").main_event
    for _ in range(100):
        if index == evfl.NONE:
            return stock, starts, finished
        node = chart.events[index]
        actor = chart.actors[node.actor]
        if isinstance(node, evfl.SwitchEvent):
            command = actor.queries[node.query]
            if command == "EventQueryIsExistInPouch":
                value = stock.get(node.params["Actor"], 0) >= node.params["Num"]
            elif command == "EventQueryIsGameDataBoolExp":
                assert node.params == {"GameDataName": trade_hatch.NATIVE_STARTED}
                value = started
            else:
                raise AssertionError(command)
            index = dict(node.cases)[0 if value else 1]
            continue
        command = actor.actions[node.action]
        if command == "EventTriggerAddOrRemovePouchContent":
            if next(grants):
                name = reward if node.params["Actor"] == evfl.Argument("ActorName") else node.params["Actor"]
                stock[name] = min(1, stock.get(name, 0) + node.params["Num"])
        elif command == "EventExecuteProgressChallengeStep":
            assert node.params["StepName"] == "StartSubEvent"
            assert node.params["IsIgnoreChallengeProgressUI"] is True
            started = True
            starts += 1
        elif command == "Finish":
            finished += 1
        else:
            raise AssertionError(command)
        index = node.next
    raise AssertionError("receipt did not return to its native continuation")


@pytest.mark.parametrize(
    "reward,owned,succeeds,started,egg,starts",
    [
        (trade_hatch.EGG, False, True, False, 1, 1),
        (trade_hatch.EGG, False, False, False, 0, 0),
        (trade_hatch.EGG, True, True, False, 1, 0),
        (trade_hatch.EGG, False, True, True, 1, 0),
        ("SyntheticRupee", True, True, False, 1, 0),
        ("SyntheticRupee", False, True, False, 0, 0),
    ],
)
def test_only_a_committed_egg_transition_starts_native_hatch(reward, owned, succeeds, started, egg, starts):
    document, commits = fixture()
    transform = trade_hatch.receipt_transform(document.name, commits)
    after = evfl.read(transform(evfl.write(document)))
    stock, actual_starts, finished = execute(after, reward, owned=owned, succeeds=(succeeds,), started=started)
    assert (stock.get(trade_hatch.EGG, 0), actual_starts, finished) == (egg, starts, 1)


def test_later_commit_still_captures_receipt_after_an_earlier_failed_grant():
    document, commits = fixture(2)
    after = evfl.read(trade_hatch.receipt_transform(document.name, commits)(evfl.write(document)))
    stock, starts, finished = execute(after, trade_hatch.EGG, succeeds=(False, True))
    assert (stock[trade_hatch.EGG], starts, finished) == (1, 1, 1)


def test_duplicate_commit_does_not_restart_hatch():
    document, commits = fixture(2)
    after = evfl.read(trade_hatch.receipt_transform(document.name, commits)(evfl.write(document)))
    stock, starts, finished = execute(after, trade_hatch.EGG, succeeds=(True, True))
    assert (stock[trade_hatch.EGG], starts, finished) == (1, 1, 1)


def test_changed_native_commit_shape_is_rejected():
    document, commits = fixture()
    document.flowchart.events[0].params["Num"] = -1
    with pytest.raises(PatchError, match="unsupported native pouch commit"):
        trade_hatch.receipt_transform(document.name, commits)(evfl.write(document))


@pytest.mark.parametrize("compiled_actor,expected_starts", [("SyntheticStickBag", 0), (trade_hatch.EGG, 1)])
def test_compiled_capacity_grants_survive_and_compiled_egg_grants_are_not_missed(compiled_actor, expected_starts):
    document, commits = fixture()
    chart = document.flowchart
    added = len(chart.events)
    chart.events.append(
        evfl.ActionEvent(
            "Clawshot_CompiledGrant",
            0,
            0,
            0,
            {"Actor": compiled_actor, "Num": 1},
        )
    )
    chart.entry_point("Give").main_event = added
    after = evfl.read(trade_hatch.receipt_transform(document.name, commits)(evfl.write(document)))
    stock, starts, finished = execute(after, "SyntheticStick", succeeds=(True, True))
    assert stock[compiled_actor] == 1
    assert stock["SyntheticStick"] == 1
    assert (starts, finished) == (expected_starts, 1)
