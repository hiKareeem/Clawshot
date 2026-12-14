"""Canonical loss closure and option-off effective-byte identity; gated dump cases."""

import pytest

from clawshot.formats import byml, evfl, rstb, zsdic
from clawshot.patch import trade_handins
from clawshot.patch import trade_no_spoil as policy
from clawshot.patch.gamedata import GAME_DATA_LIST
from clawshot.patch.plan import Plan
from clawshot.patch.write import write
from clawshot.save import key

pytestmark = pytest.mark.dump


@pytest.fixture(scope="module")
def sources(romfs):
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    changes = policy.build(romfs, enabled=True)
    raw = {path: dictionaries.decompress(path, (romfs / path).read_bytes()) for path in changes}
    return changes, raw


def flow_path(changes, name):
    return next(path for path in changes if path.rsplit("/", 1)[-1].startswith(name + "."))


def reachable(chart, *, no_spoil=False):
    seen, pending = set(), [entry.main_event for entry in chart.entry_points]
    while pending:
        index = pending.pop()
        if index == evfl.NONE or index in seen:
            continue
        seen.add(index)
        node = chart.events[index]
        if (
            no_spoil
            and isinstance(node, evfl.SwitchEvent)
            and (node.params or {}).get("GameDataName") == policy.COUNTING
        ):
            pending.append(dict(node.cases).get(1, evfl.NONE))
            continue
        pending.extend(getattr(node, field) for field in ("next", "join") if hasattr(node, field))
        pending.extend(getattr(node, "forks", ()))
        pending.extend(target for _, target in getattr(node, "cases", ()))
        if isinstance(node, (evfl.SubFlowEvent, evfl.SubFlowSwitchEvent)) and not node.flowchart:
            pending.append(chart.entry_point(node.entry_point).main_event)
    return seen


def test_native_condition_cutover_keeps_every_saved_row_race_predicate_and_save_offset(sources):
    changes, raw = sources
    before = byml.read(raw[GAME_DATA_LIST])
    after = byml.read(changes[GAME_DATA_LIST](raw[GAME_DATA_LIST]))
    assert after["MetaData"] == before["MetaData"]
    for kind, rows in before["Data"].items():
        assert len(after["Data"][kind]) == len(rows)
        for old, actual in zip(rows, after["Data"][kind], strict=True):
            if kind == "BoolExp" and old["Hash"] == key(policy.COUNTING):
                assert {k: v for k, v in old.items() if k != "Values"} == {
                    k: v for k, v in actual.items() if k != "Values"
                }
                assert actual["Values"] == [
                    [byml.U64(0), byml.U64(key(policy.TIMER_COUNTING))],
                    [byml.U64(0), byml.U64(key(policy.TIMER_COUNTING))],
                    [byml.U64(5)],
                    [byml.U64(3)],
                ]
            else:
                assert byml.same(actual, old)


def test_native_hatch_and_race_paths_remain_but_delivery_starts_and_trade_loss_are_unreachable(sources):
    changes, raw = sources
    path = flow_path(changes, policy.COMMON)
    before = evfl.read(raw[path]).flowchart
    after = evfl.read(changes[path](raw[path])).flowchart
    assert before.events == after.events
    assert before.actors == after.actors
    for name in ("EggHatch_PocketEgg", "WaitEggHatch_Npc_Navi_StepStart", "SubEvent_TimerCheck"):
        assert after.entry_point(name).main_event == before.entry_point(name).main_event
    seen = reachable(after, no_spoil=True)
    for index in seen:
        node = after.events[index]
        if not isinstance(node, evfl.ActionEvent):
            continue
        command = after.actors[node.actor].actions[node.action]
        assert command not in (
            "EventTriggerMiniGameTimerSetting",
            "EventTriggerMiniGameTimerStart",
            "EventTriggerRemoveSwordBigGoronChallengeActor",
        ), (node.name, command)


def test_native_sleep_cannot_remove_stock_or_show_spoilage_even_if_dream_flag_is_true(sources):
    changes, raw = sources
    path = flow_path(changes, policy.SLEEP)
    before = evfl.read(raw[path]).flowchart
    after = evfl.read(changes[path](raw[path])).flowchart
    seen = reachable(after)
    assert all(after.events[index].name not in ("Event57", "Event175") for index in seen)
    for old, actual in zip(before.events, after.events, strict=True):
        assert type(old) is type(actual)
        assert getattr(old, "params", None) == getattr(actual, "params", None)
        if isinstance(old, evfl.ActionEvent):
            assert (old.actor, old.action) == (actual.actor, actual.action)


@pytest.mark.parametrize("giver", policy.GIVERS, ids=lambda giver: giver.flow)
def test_native_givers_keep_first_handin_but_no_entry_can_reach_replacement_or_giveup(sources, giver):
    changes, raw = sources
    checks, stages = trade_handins.load()
    selected = [check for check in checks.values() if check.flow == giver.flow]
    path = flow_path(changes, giver.flow)
    compiled = trade_handins.caller_transform(
        selected, {check.name: "Item_Boomerang" for check in selected}, stages[giver.flow]
    )(raw[path])
    before = evfl.read(compiled).flowchart
    after = evfl.read(changes[path](compiled)).flowchart
    seen = reachable(after)
    forbidden = {name for name, _ in giver.grants} | {giver.give_up_take}
    assert not {after.events[index].name for index in seen} & forbidden
    for check in selected:
        grant = next(index for index, node in enumerate(after.events) if node.name == check.grant)
        assert grant in seen
        assert after.events[grant].params[check.param] == "Item_Boomerang"
    for old, actual in zip(before.events, after.events, strict=True):
        assert type(old) is type(actual)
        assert getattr(old, "params", None) == getattr(actual, "params", None)
        if isinstance(old, evfl.ActionEvent):
            assert (old.actor, old.action) == (actual.actor, actual.action)
        elif isinstance(old, evfl.SubFlowEvent):
            assert (old.flowchart, old.entry_point) == (actual.flowchart, actual.entry_point)


def test_disabled_folder_keeps_all_native_delivery_loss_resources_and_size_table_bytes(romfs, sources, tmp_path):
    changes, _ = sources
    disabled = policy.build(romfs, enabled=False)
    write(Plan([], [], []), romfs, tmp_path, extra_changes=(disabled,))
    for path in (*changes, rstb.TABLE_PATH):
        original = (romfs / path).read_bytes()
        output = tmp_path / "romfs" / path
        assert (output.read_bytes() if output.exists() else original) == original
