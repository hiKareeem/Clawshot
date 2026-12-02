"""Canonical native caller bindings and saved once-state; no game execution is implied."""

import pytest

from clawshot.formats import byml, evfl, zsdic
from clawshot.patch import trade_handins as handins
from clawshot.patch.gamedata import GAME_DATA_LIST
from clawshot.patch.plan import Plan
from clawshot.patch.write import write
from clawshot.save import murmur3_32

pytestmark = pytest.mark.dump


@pytest.fixture(scope="module")
def compiled(romfs):
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    checks, stages = handins.load()
    changes = handins.build_transactions(romfs, {name: "Item_Boomerang" for name in checks})
    callers = {}
    for path, transform in changes.items():
        if path == GAME_DATA_LIST:
            continue
        data = dictionaries.decompress(path, (romfs / path).read_bytes())
        before = evfl.read(data).flowchart
        after = evfl.read(transform(data)).flowchart
        callers[before.name] = before, after
    return dictionaries, checks, stages, changes, callers


def edges(event):
    return [
        (None, getattr(event, "next", evfl.NONE)),
        (None, getattr(event, "join", evfl.NONE)),
        *getattr(event, "cases", []),
        *((None, target) for target in getattr(event, "forks", [])),
    ]


@pytest.mark.parametrize("flow", list(handins.load()[1]))
def test_every_native_grant_and_take_is_guarded_without_rewriting_native_presentation(compiled, flow):
    _, checks, stages, _, callers = compiled
    before, after = callers[flow]
    indices = {event.name: i for i, event in enumerate(before.events)}
    group = [check for check in checks.values() if check.flow == flow]
    grants = {check.grant: check for check in group}
    for old, new in zip(before.events, after.events, strict=False):
        assert type(old) is type(new)
        expected = dict(getattr(old, "params", None) or {})
        if old.name in grants:
            expected[grants[old.name].param] = "Item_Boomerang"
        assert (getattr(new, "params", None) or {}) == expected
        if isinstance(old, evfl.SubFlowEvent):
            assert (old.flowchart, old.entry_point) == (new.flowchart, new.entry_point)
    for check in group:
        incoming = [
            (event, value) for event in after.events for value, to in edges(event) if to == indices[check.grant]
        ]
        assert incoming
        for event, value in incoming:
            assert isinstance(event, evfl.SwitchEvent) and value in (0, 1)
            assert after.actors[event.actor].queries[event.query] == "EventQueryCanAddToPorch"
            assert event.params == {"Actor": "Item_Boomerang"}
        if check.take:
            incoming = [
                (event, value) for event in after.events for value, to in edges(event) if to == indices[check.take]
            ]
            assert incoming
            for event, value in incoming:
                assert isinstance(event, evfl.SwitchEvent) and value == 0
                assert after.actors[event.actor].queries[event.query] == "EventQueryIsExistInPouch"
                assert event.params == {"Actor": check.input_actor, "Num": 1}
    seen, todo = set(), [entry.main_event for entry in after.entry_points]
    while todo:
        i = todo.pop()
        if i == evfl.NONE or i in seen:
            continue
        seen.add(i)
        todo.extend(target for _, target in edges(after.events[i]))
    assert not ({indices[name] for name in stages[flow]} & seen)


def test_once_fields_are_saved_without_repurposing_any_native_field(romfs, compiled):
    dictionaries, checks, _, changes, _ = compiled
    data = dictionaries.decompress(GAME_DATA_LIST, (romfs / GAME_DATA_LIST).read_bytes())
    before = byml.read(data)
    after = byml.read(changes[GAME_DATA_LIST](data))
    original = before["Data"]["Bool"]
    assert after["Data"]["Bool"][: len(original)] == original
    for kind in before["Data"]:
        if kind not in ("Bool", "BoolExp"):
            assert after["Data"][kind] == before["Data"][kind]
    native_expressions = before["Data"]["BoolExp"]
    assert after["Data"]["BoolExp"][: len(native_expressions)] == native_expressions
    fields = {int(row["Hash"]): row for row in after["Data"]["Bool"][len(original) :]}
    assert fields.keys() == {murmur3_32(check.flag.encode("utf-8")) for check in checks.values()}
    assert all(
        row["DefaultValue"] is False and int(row["SaveFileIndex"]) == 0 and int(row["ResetTypeValue"]) == 8
        for row in fields.values()
    )
    grow = 8 * len(checks)
    for key in ("SaveDataOffsetPos", "SaveDataSize"):
        assert after["MetaData"][key] == [int(before["MetaData"][key][0]) + grow, *before["MetaData"][key][1:]]
    for key in ("AllDataSaveOffset", "AllDataSaveSize"):
        assert int(after["MetaData"][key]) == int(before["MetaData"][key]) + grow
    journal = next(
        row for row in after["Data"]["BoolExp"] if row["Hash"] == murmur3_32(handins.ALL_CHECKS_DONE.encode("utf-8"))
    )
    assert journal["SaveFileIndex"] == -1

    def complete(values):
        stack = []
        for command in journal["Values"]:
            if command[0] == 0:
                stack.append(values.get(int(command[1]), False))
            elif command[0] == 3:
                right, left = stack.pop(), stack.pop()
                stack.append(left and right)
            else:
                raise AssertionError(command)
        assert len(stack) == 1
        return stack[0]

    all_done = dict.fromkeys(fields, True)
    assert complete(all_done) is True
    for source in fields:
        assert complete({**all_done, source: False}) is False


def test_caller_and_once_state_files_fit_an_isolated_mod_folder(romfs, compiled, tmp_path):
    _, _, _, changes, _ = compiled
    written = write(Plan([], [], []), romfs, tmp_path, extra_changes=(changes,))
    assert set(changes) <= {file.path for file in written}
    for file in written:
        if file.new_entry is not None:
            assert file.new_entry >= file.entry
