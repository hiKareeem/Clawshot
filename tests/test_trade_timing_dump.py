"""Canonical commit composition and saved Float shapes; no game-derived fixtures."""

import pytest

from clawshot.formats import byml, evfl, zsdic
from clawshot.patch import bags, trade_hatch, trade_timing
from clawshot.patch.gamedata import GAME_DATA_LIST
from clawshot.save import key

pytestmark = pytest.mark.dump


@pytest.mark.parametrize("flow", tuple(trade_hatch.COMMITS))
def test_timed_receipts_preserve_native_commits_after_bags_and_hatching(romfs, flow):
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    timing = trade_timing.build_receipts(romfs)
    path = next(path for path in timing if path.rsplit("/", 1)[-1].startswith(flow + "."))
    raw = dictionaries.decompress(path, (romfs / path).read_bytes())
    compiler = bags.transform if flow == bags.FLOW else bags.handover_transform
    raw = compiler(raw)
    raw = trade_hatch.receipt_transform(flow, trade_hatch.COMMITS[flow])(raw)
    before = evfl.read(raw).flowchart
    after = evfl.read(timing[path](raw)).flowchart
    for index, actor in enumerate(before.actors):
        actual = after.actors[index]
        assert (actual.name, actual.secondary_name, actual.params) == (actor.name, actor.secondary_name, actor.params)
        assert actual.actions[: len(actor.actions)] == actor.actions
        assert actual.queries[: len(actor.queries)] == actor.queries
    grants = {
        event.name: event
        for event in before.events
        if isinstance(event, evfl.ActionEvent)
        and before.actors[event.actor].actions[event.action] == "EventTriggerAddOrRemovePouchContent"
    }
    for node in after.events:
        if not isinstance(node, evfl.ActionEvent):
            continue
        command = after.actors[node.actor].actions[node.action]
        if command == "EventTriggerAddOrRemovePouchContent":
            assert node.params in [event.params for event in grants.values()]
        if node.name in grants:
            native = grants[node.name]
            assert (node.actor, node.action, node.params, node.next) == (
                native.actor,
                native.action,
                native.params,
                native.next,
            )
    for entry in before.entry_points:
        assert after.entry_point(entry.name).variables == entry.variables


def test_timed_state_uses_canonical_saved_float_shape_and_keeps_native_uint(romfs):
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    raw = dictionaries.decompress(GAME_DATA_LIST, (romfs / GAME_DATA_LIST).read_bytes())
    before = byml.read(raw)
    after = byml.read(trade_timing.state_transform(raw))
    data, original = after["Data"], before["Data"]
    sample = next(row for row in original["Float"] if int(row["Hash"]) == key("MiniGame_TimerValue"))
    assert data["Float"][: len(original["Float"])] == original["Float"]
    assert data["Float"][len(original["Float"]) :] == [
        sample | {"Hash": byml.U32(key(item.field("Remaining")))} for item in trade_timing.TIMED_ITEMS
    ]
    assert data["Bool"][: len(original["Bool"])] == original["Bool"]
    assert data["Bool"][len(original["Bool"]) :] == [
        {
            "DefaultValue": False,
            "Hash": byml.U32(key(item.field(state))),
            "ResetTypeValue": byml.I32(8),
            "SaveFileIndex": byml.I32(0),
        }
        for item in trade_timing.TIMED_ITEMS
        for state in ("Licensed", "Active", "Expired")
    ]
    assert {kind: rows for kind, rows in data.items() if kind not in ("Bool", "Float")} == {
        kind: rows for kind, rows in original.items() if kind not in ("Bool", "Float")
    }
    old_meta, meta = before["MetaData"], after["MetaData"]
    for name in ("AllDataSaveOffset", "AllDataSaveSize"):
        assert meta[name] == old_meta[name] + 96
    for name in ("SaveDataOffsetPos", "SaveDataSize"):
        assert meta[name] == [old_meta[name][0] + 96, *old_meta[name][1:]]
    changed = {"AllDataSaveOffset", "AllDataSaveSize", "SaveDataOffsetPos", "SaveDataSize"}
    assert {name: value for name, value in meta.items() if name not in changed} == {
        name: value for name, value in old_meta.items() if name not in changed
    }
