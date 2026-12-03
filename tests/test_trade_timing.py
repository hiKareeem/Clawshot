"""Authored transactions expose failed/duplicate/cross-item clock initialization bugs."""

import copy

import pytest

from clawshot.formats import byml, evfl
from clawshot.patch import gifts, trade_hatch, trade_timing
from clawshot.save import TYPES, key


def receipt(count=1):
    actors = [
        evfl.Actor("PouchSystemActor", actions=["EventTriggerAddOrRemovePouchContent"]),
        evfl.Actor("SyntheticContinuation", actions=["Finish"]),
    ]
    events = [
        evfl.ActionEvent(f"Commit{i}", 0, 0, i + 1, {"Actor": evfl.Argument("ActorName"), "Num": 1})
        for i in range(count)
    ]
    events.append(evfl.ActionEvent("Continuation", 1, 0))
    chart = evfl.Flowchart("SyntheticTimedReceipt", actors, events, [evfl.EntryPoint("Give", 0)])
    return evfl.EventFlowFile(chart.name, flowchart=chart), tuple(event.name for event in events[:-1])


def run(document, reward, stock, fields, succeeds=(True,)):
    stock, fields = dict(stock), dict(fields)
    chart = document.flowchart
    outcomes = iter(succeeds)
    writes = []
    starts = finished = 0
    index = chart.entry_point("Give").main_event
    for _ in range(500):
        if index == evfl.NONE:
            return stock, fields, writes, starts, finished
        node = chart.events[index]
        actor = chart.actors[node.actor]
        if isinstance(node, evfl.SwitchEvent):
            command = actor.queries[node.query]
            if command == "EventQueryIsExistInPouch":
                value = stock.get(node.params["Actor"], 0) >= node.params["Num"]
            elif command == "EventQueryIsGameDataBoolExp":
                assert node.params == {"GameDataName": trade_hatch.NATIVE_STARTED}
                value = bool(starts)
            else:
                raise AssertionError(command)
            index = dict(node.cases)[0 if value else 1]
            continue
        command = actor.actions[node.action]
        if command == "EventTriggerAddOrRemovePouchContent":
            if next(outcomes):
                name = reward if isinstance(node.params["Actor"], evfl.Argument) else node.params["Actor"]
                stock[name] = min(1, stock.get(name, 0) + node.params["Num"])
        elif command in ("EventTriggerSetGameDataBool", "EventTriggerSetGameDataFloat"):
            assert node.params["Index"] == -1
            fields[node.params["GameDataName"]] = node.params["Value"]
            writes.append(node.params["GameDataName"])
        elif command == "EventExecuteProgressChallengeStep":
            assert node.params["StepName"] == "StartSubEvent"
            starts += 1
        elif command == "Finish":
            finished += 1
        else:
            raise AssertionError(command)
        index = node.next
    raise AssertionError("receipt cycle or lost native continuation")


def compiled(count=1, *, hatch=False):
    document, commits = receipt(count)
    data = evfl.write(document)
    if hatch:
        data = trade_hatch.receipt_transform(document.name, commits)(data)
    return evfl.read(trade_timing.receipt_transform(document.name, commits)(data))


def running_fields():
    return {
        item.field(state): value
        for item in trade_timing.TIMED_ITEMS
        for state, value in (("Licensed", True), ("Active", True), ("Expired", False), ("Remaining", 7123.125))
    }


@pytest.mark.parametrize("item", trade_timing.TIMED_ITEMS, ids=lambda item: item.name)
def test_new_receipt_initializes_only_its_deadline_after_stock_commit(item):
    fields = running_fields()
    fields.update({item.field("Active"): False, item.field("Expired"): True, item.field("Remaining"): 0.0})
    stock = {other.actor: int(other != item) for other in trade_timing.TIMED_ITEMS}
    actual_stock, actual_fields, writes, starts, finished = run(compiled(hatch=True), item.actor, stock, fields)
    expected = fields | {
        item.field("Remaining"): float(item.frames),
        item.field("Licensed"): True,
        item.field("Expired"): False,
        item.field("Active"): True,
    }
    assert actual_fields == expected
    assert actual_stock == stock | {item.actor: 1}
    assert writes == [item.field(state) for state in ("Remaining", "Licensed", "Expired", "Active")]
    assert (starts, finished) == (0, 1)


@pytest.mark.parametrize("reward,succeeds", [("Item_OddMushroom", (False,)), ("SyntheticUnrelated", (True,))])
def test_failed_or_unrelated_grant_cannot_initialize_an_old_uninitialized_token(reward, succeeds):
    item = trade_timing.TIMED_ITEMS[1]
    fields = {item.field("Licensed"): False, item.field("Active"): False, item.field("Remaining"): 0.0}
    _, actual, writes, _, finished = run(compiled(), reward, {item.actor: 1}, fields, succeeds)
    assert (actual, writes, finished) == (fields, [], 1)


@pytest.mark.parametrize("item", trade_timing.TIMED_ITEMS, ids=lambda item: item.name)
def test_duplicate_stock_does_not_restart_any_fractional_deadline(item):
    fields = running_fields()
    _, actual, writes, _, finished = run(compiled(2), item.actor, {item.actor: 1}, fields, (True, True))
    assert (actual, writes, finished) == (fields, [], 1)


def test_failed_first_commit_still_detects_a_later_success():
    item = trade_timing.TIMED_ITEMS[0]
    _, fields, writes, _, finished = run(compiled(2), item.actor, {}, {}, (False, True))
    assert fields == {
        item.field("Remaining"): float(item.frames),
        item.field("Licensed"): True,
        item.field("Expired"): False,
        item.field("Active"): True,
    }
    assert len(writes) == 4
    assert finished == 1


def test_egg_receipt_keeps_native_hatching_and_does_not_initialize_clocks():
    fields = running_fields()
    stock, actual, writes, starts, finished = run(compiled(hatch=True), trade_hatch.EGG, {}, fields)
    assert stock == {trade_hatch.EGG: 1}
    assert (actual, writes, starts, finished) == (fields, [], 1, 1)


def test_timed_fields_use_native_saved_float_pairs_without_replacing_existing_uint():
    row = {
        "DefaultValue": byml.U32(42),
        "Hash": byml.U32(key("Synthetic.ExistingStamp")),
        "ResetTypeValue": byml.I32(8),
        "SaveFileIndex": byml.I32(0),
    }
    table_end = 0x20 + 8 * (1 + 1 + len(TYPES))
    tree = {
        "Data": {"Bool": [], "Float": [], "UInt": [row]},
        "MetaData": {
            "SaveDataOffsetPos": [byml.I32(table_end)],
            "SaveDataSize": [byml.I32(table_end + 64)],
            "AllDataSaveOffset": byml.I32(table_end),
            "AllDataSaveSize": byml.I32(table_end + 128),
        },
    }
    old = copy.deepcopy(tree)
    actual = byml.read(trade_timing.state_transform(byml.write(tree)))
    assert actual["Data"]["UInt"] == old["Data"]["UInt"]
    assert {int(entry["Hash"]): entry["DefaultValue"] for entry in actual["Data"]["Float"]} == {
        key(item.field("Remaining")): byml.F32(0.0) for item in trade_timing.TIMED_ITEMS
    }
    assert all(type(entry["DefaultValue"]) is byml.F32 for entry in actual["Data"]["Float"])
    for name in ("AllDataSaveOffset", "AllDataSaveSize"):
        assert actual["MetaData"][name] == old["MetaData"][name] + 96
    for name in ("SaveDataOffsetPos", "SaveDataSize"):
        assert actual["MetaData"][name] == [old["MetaData"][name][0] + 96]
    assert all(
        entry["SaveFileIndex"] == 0 and entry["ResetTypeValue"] == gifts.FLAG_RESET_TYPE
        for kind in ("Bool", "Float")
        for entry in actual["Data"][kind]
    )
