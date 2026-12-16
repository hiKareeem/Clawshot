"""Real-input story-gate writes and stock lifecycle; no seed generation or game execution."""

import pytest
from story_gates_support import outcome

from clawshot.formats import byml, evfl, msbt, rstb, sarc, zsdic
from clawshot.patch import richard, story_gates
from clawshot.patch.plan import Plan
from clawshot.patch.write import write
from clawshot.save import key

pytestmark = pytest.mark.dump


@pytest.mark.parametrize(
    "speaker",
    ["Npc_Hylia_018_Shop_Child", "Npc_Hylia_018_Shop_Adult", "Npc_Goron_011_Shop_Child", "Npc_Goron_011_Shop_Adult"],
)
@pytest.mark.parametrize("visited", [False, True])
def test_native_bomb_stock_preserves_selection_and_cleanup(romfs, speaker, visited):
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    data = dictionaries.decompress(story_gates.SHOP_FLOW, (romfs / story_gates.SHOP_FLOW).read_bytes())
    before = evfl.read(data)
    after = evfl.read(story_gates.shop_bombs(data))
    market = "Hylia" in speaker
    selected = "Market_Shop_SelectBomb" if market else "GoronCity_Shop_SelectBomb"
    flags = {"Market_Hylia_018_Shop_Talking": market, "GoronCity_Shop_Talking": not market, selected: visited}
    native_flags, patched_flags = dict(flags), dict(flags)
    native_trace, patched_trace, messages = [], [], []
    handoff = "Buy_ReturnStart_NoDofReset"
    assert (
        outcome(
            before,
            entry="Outofstock_SelectBomb",
            flags=native_flags,
            trace=native_trace,
            speaker=speaker,
            stop_at=handoff,
        )
        == f"handoff:{handoff}"
    )
    assert (
        outcome(
            after,
            entry="Outofstock_SelectBomb",
            flags=patched_flags,
            trace=patched_trace,
            messages=messages,
            speaker=speaker,
            stop_at=handoff,
        )
        == f"handoff:{handoff}"
    )
    assert patched_flags == native_flags and patched_flags[selected] is True
    # Native explicit state writes and cleanup must execute in the same order, not a bare replacement talk.
    state_ops = {"EventTriggerSetGameDataBool", "EventTriggerChangeEmotion", "EventPlayAS"}
    assert [step for step in patched_trace if step[1] in state_ops] == [
        step for step in native_trace if step[1] in state_ops
    ]
    assert {step[0] for step in patched_trace} >= {"Event28", "Event37"}
    assert messages == [f"EventFlowMsg/{speaker}:{story_gates.REFUSAL_LABEL}"]


def test_native_story_gate_changes_write_and_keep_contracts(romfs, tmp_path):
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    story_changes, richard_changes = story_gates.changes(romfs), richard.changes()
    modules = richard.build(romfs)
    destination = tmp_path / "story-gates"
    written = write(
        Plan([], [], []), romfs, destination, extra_changes=(story_changes, richard_changes), fast_start_files=modules
    )
    expected = story_changes.keys() | richard_changes.keys() | {module.path for module in modules}
    assert {info.path for info in written if info.path != rstb.TABLE_PATH} == expected
    assert (rstb.TABLE_PATH in {info.path for info in written}) == any(
        info.entry != info.new_entry for info in written if info.path != rstb.TABLE_PATH
    )
    root = destination / "romfs"

    def read(path, base=root):
        data = (base / path).read_bytes()
        return dictionaries.decompress(path, data) if path.endswith(".zs") else data

    old_sizes = rstb.read(read(rstb.TABLE_PATH, romfs))
    sizes = rstb.read(read(rstb.TABLE_PATH)) if (root / rstb.TABLE_PATH).exists() else old_sizes
    for info in written:
        assert len(read(info.path)) == info.new_size, info
        if info.path != rstb.TABLE_PATH:
            assert sizes.get(info.path) >= old_sizes.get(info.path), info
    for module in modules:
        before, after = read(module.path, romfs), read(module.path)
        content = (
            dictionaries.decompress(module.path, module.content) if module.path.endswith(".zs") else module.content
        )
        assert after == content and len(after) == module.new_size <= len(before)
        assert sizes.get(module.path) == old_sizes.get(module.path)

    before, after = byml.read(read(richard.GAME_DATA, romfs)), byml.read(read(richard.GAME_DATA))
    added = [row for row in after["Data"]["Bool"] if int(row["Hash"]) == key(richard.READY)]
    assert len(added) == 1 and added[0]["DefaultValue"] is True and int(added[0]["SaveFileIndex"]) == -1
    after["Data"]["Bool"].remove(added[0])
    for field in ("AllDataSaveOffset", "AllDataSaveSize"):
        assert int(after["MetaData"][field]) == int(before["MetaData"][field]) + 8
        after["MetaData"][field] = before["MetaData"][field]
    assert byml.same(before, after)

    before, after = byml.read(read(richard.CHALLENGES, romfs)), byml.read(read(richard.CHALLENGES))
    row = next(row for row in after if row.get("__RowId") == richard.CHALLENGE)
    assert row["DependFlagName"] == richard.READY
    row["DependFlagName"] = richard.MOUNTAIN_GATE
    assert byml.same(before, after)

    for path in story_changes:
        if not path.startswith("Mals/"):
            continue
        original, patched = sarc.read(read(path, romfs)), sarc.read(read(path))
        for member in (story_gates.MESSAGE_FILE, *story_gates.STOCK_MESSAGE_FILES):
            old, new = msbt.read(original[member]), msbt.read(patched[member])
            assert msbt.plain(new.messages.pop(story_gates.REFUSAL_LABEL)) == story_gates.REFUSAL_TEXT
            if member == story_gates.MESSAGE_FILE:
                assert msbt.plain(new.messages.pop(story_gates.BOWLING_LABEL)) == story_gates.BOWLING_TEXT
            assert new == old
        assert original.keys() == patched.keys()
    print(
        f"Wrote and validated {len(written)} native story-gate resources, including both Richard modules and Challenge"
    )
