"""Canonical Claim receipt/timestamp/scene readbacks; synthetic tests cover execution."""

import pytest

from clawshot.formats import byml, evfl, zsdic
from clawshot.patch import bags, gifts, trade_claim, trade_handins, trade_hatch
from clawshot.patch.gamedata import GAME_DATA_LIST
from clawshot.patch.plan import Plan
from clawshot.patch.write import write
from clawshot.save import key

pytestmark = pytest.mark.dump


@pytest.fixture(scope="module")
def sources(romfs):
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    changes = trade_claim.build(romfs, enabled=True)
    raw = {path: dictionaries.decompress(path, (romfs / path).read_bytes()) for path in changes}
    return changes, raw


def flow_path(changes, name):
    return next(path for path in changes if path.rsplit("/", 1)[-1].startswith(name + "."))


def edges(node):
    return (
        [getattr(node, field) for field in ("next", "join") if hasattr(node, field)]
        + [target for _, target in getattr(node, "cases", ())]
        + list(getattr(node, "forks", ()))
    )


def assert_receipt_contract(before, after):
    for original, actual in zip(before.actors, after.actors, strict=False):
        assert (actual.name, actual.secondary_name, actual.argument_name, actual.entry_point, actual.params) == (
            original.name,
            original.secondary_name,
            original.argument_name,
            original.entry_point,
            original.params,
        )
        assert actual.actions[: len(original.actions)] == original.actions
        assert actual.queries[: len(original.queries)] == original.queries
    for original, actual in zip(before.events, after.events, strict=False):
        assert type(actual) is type(original)
        assert getattr(actual, "params", None) == getattr(original, "params", None)
        if isinstance(original, evfl.ActionEvent):
            assert (actual.actor, actual.action, actual.next) == (original.actor, original.action, original.next)
    commits = [
        node.params
        for node in before.events
        if isinstance(node, evfl.ActionEvent)
        and before.actors[node.actor].name == "PouchSystemActor"
        and before.actors[node.actor].actions[node.action] == "EventTriggerAddOrRemovePouchContent"
    ]
    for node in after.events[len(before.events) :]:
        if not isinstance(node, evfl.ActionEvent):
            continue
        actor = after.actors[node.actor]
        if actor.name == "PouchSystemActor":
            assert node.params in commits
        elif actor.actions[node.action] == "EventTriggerSetDayTimeStruct":
            assert node.params == {"GameDataName": trade_claim.TIMESTAMP}
    for entry in before.entry_points:
        assert after.entry_point(entry.name).variables == entry.variables


@pytest.mark.parametrize("flow", tuple(trade_hatch.COMMITS))
def test_claim_receipts_compose_after_native_bag_and_hatch_commits(sources, flow):
    changes, source = sources
    path = flow_path(changes, flow)
    compiler = bags.transform if flow == bags.FLOW else bags.handover_transform
    raw = compiler(source[path])
    raw = trade_hatch.receipt_transform(flow, trade_hatch.COMMITS[flow])(raw)
    before = evfl.read(raw).flowchart
    after = evfl.read(changes[path](raw)).flowchart
    assert_receipt_contract(before, after)


def test_final_wait_preserves_every_native_scene_action_and_elapsed_dialogue_query(sources):
    changes, source = sources
    path = flow_path(changes, trade_claim.BIGGORON)
    checks, stages = trade_handins.load()
    selected = [check for check in checks.values() if check.flow == trade_claim.BIGGORON]
    compiled = trade_handins.caller_transform(
        selected, {check.name: "Item_Boomerang" for check in selected}, stages[trade_claim.BIGGORON]
    )(source[path])
    before = evfl.read(compiled).flowchart
    after = evfl.read(changes[path](compiled)).flowchart
    for original, actual in zip(before.events, after.events, strict=False):
        assert type(actual) is type(original)
        if original.name in ("Event49", "Event238"):
            continue
        assert getattr(actual, "params", None) == getattr(original, "params", None)
        if isinstance(original, evfl.ActionEvent):
            assert (actual.actor, actual.action) == (original.actor, original.action)
        elif isinstance(original, evfl.SubFlowEvent):
            assert (actual.flowchart, actual.entry_point) == (original.flowchart, original.entry_point)
        elif isinstance(original, evfl.SwitchEvent):
            assert (actual.actor, actual.query) == (original.actor, original.query)
    root = before.entry_point("SubEvent_GetSwordBigGoron_Step11").main_event
    assert after.events[root] == before.events[root]
    final = checks["DMT Biggoron"]
    grant = next(node for node in after.events if node.name == final.grant)
    assert grant.params[final.param] == "Item_Boomerang"


def test_eyedrops_scene_has_no_reachable_native_timestamp_reset(sources):
    changes, source = sources
    path = flow_path(changes, trade_claim.PRODUCER)
    before = evfl.read(source[path]).flowchart
    after = evfl.read(changes[path](source[path])).flowchart
    for original, actual in zip(before.events, after.events, strict=True):
        assert type(actual) is type(original)
        if hasattr(original, "params"):
            assert actual.params == original.params
        if isinstance(original, evfl.ActionEvent):
            assert (actual.actor, actual.action) == (original.actor, original.action)
    stamp = next(index for index, event in enumerate(after.events) if event.name == "Event63")
    seen, pending = set(), [entry.main_event for entry in after.entry_points]
    while pending:
        index = pending.pop()
        if index == evfl.NONE or index in seen:
            continue
        seen.add(index)
        pending.extend(edges(after.events[index]))
    assert stamp not in seen


def test_claim_state_adds_only_one_saved_bool_and_preserves_native_timestamp_uint(sources):
    changes, source = sources
    before = byml.read(source[GAME_DATA_LIST])
    after = byml.read(changes[GAME_DATA_LIST](source[GAME_DATA_LIST]))
    native = next(row for row in before["Data"]["UInt"] if int(row["Hash"]) == key(trade_claim.TIMESTAMP))
    assert native["SaveFileIndex"] == 0
    assert native["ResetTypeValue"] == gifts.FLAG_RESET_TYPE
    assert after["Data"]["UInt"] == before["Data"]["UInt"]
    assert {kind: rows for kind, rows in after["Data"].items() if kind != "Bool"} == {
        kind: rows for kind, rows in before["Data"].items() if kind != "Bool"
    }
    assert after["Data"]["Bool"] == before["Data"]["Bool"] + [
        {
            "DefaultValue": False,
            "Hash": byml.U32(key(trade_claim.STARTED)),
            "ResetTypeValue": byml.I32(gifts.FLAG_RESET_TYPE),
            "SaveFileIndex": byml.I32(0),
        }
    ]
    old, meta = before["MetaData"], after["MetaData"]
    for name in ("AllDataSaveOffset", "AllDataSaveSize"):
        assert meta[name] == old[name] + 8
    for name in ("SaveDataOffsetPos", "SaveDataSize"):
        assert meta[name] == [old[name][0] + 8, *old[name][1:]]


def test_disabled_claim_folder_keeps_native_save_layout_timestamp_and_size_table(romfs, tmp_path):
    from clawshot.formats import rstb

    changes = trade_claim.build(romfs, enabled=False)
    write(Plan([], [], []), romfs, tmp_path, extra_changes=(changes,))
    for path in (GAME_DATA_LIST, rstb.TABLE_PATH):
        original = (romfs / path).read_bytes()
        output = tmp_path / "romfs" / path
        assert (output.read_bytes() if output.exists() else original) == original
