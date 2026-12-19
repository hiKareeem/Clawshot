"""Real supported RomFS qualification. Written while play is active; run only with the maintainer's GO."""

import hashlib
import struct

import pytest
from test_fire_cells import assert_only_query_changed, evaluate

from clawshot.formats import byml, rstb, zsdic
from clawshot.patch import fire_cells
from clawshot.patch.gamedata import GAME_DATA_LIST
from clawshot.patch.plan import Plan
from clawshot.patch.write import write
from clawshot.save import key

pytestmark = pytest.mark.dump

NPC_MODULES = (
    "Logic/FireTemple_Level_Room_02_Prefab_f1d5.logic.module.ainb",
    "Logic/FireTemple_Level_Room_20_Prefab_4850.logic.module.ainb",
    "Logic/FireTemple_Level_Room_22_Prefab_f820.logic.module.ainb",
    "Logic/FireTemple_Level_Room_23_Prefab_612a.logic.module.ainb",
    "Logic/FireTemple_Level_Room_10_Prefab_1fcc.logic.module.ainb",
    "Logic/FireTemple_Level_Room_04_Prefab_c7fa.logic.module.ainb",
    "Logic/FireTemple_Level_Room_05_Prefab_812f.logic.module.ainb",
    "Logic/FireTemple_Level_Room_11_Prefab_6c9c.logic.module.ainb",
    "Logic/FireTemple_Level_Room_17_Prefab_68e8.logic.module.ainb",
)


@pytest.mark.parametrize("cell", fire_cells.CELLS, ids=lambda c: c.goron)
def test_each_native_chest_query_keeps_its_graph_and_gets_bounded_allocation(romfs, cell):
    native = (romfs / cell.path).read_bytes()
    written = fire_cells.changes()[cell.path](native)
    assert_only_query_changed(native, written, cell)
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    table = rstb.read(dictionaries.decompress(rstb.TABLE_PATH, (romfs / rstb.TABLE_PATH).read_bytes()))
    assert rstb.required_size(cell.path, len(native)) == table.get(cell.path)
    assert rstb.required_size(cell.path, len(written)) == (len(written) + 31) // 32 * 32 + 376
    # Every old record apart from the class/input pointers was compared above. In particular
    # the last cell's Unlock -> AND.True and Player.IsNotHit source cannot be replaced by rescue alone.
    header = 0x74 + 0x3C * cell.node
    assert written[header + 0x14 : header + 0x3C] == native[header + 0x14 : header + 0x3C]


def test_native_game_data_adds_only_unsaved_or_expressions(romfs):
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    native = dictionaries.decompress(GAME_DATA_LIST, (romfs / GAME_DATA_LIST).read_bytes())
    before = byml.read(native)
    after = byml.read(fire_cells.changes()[GAME_DATA_LIST](native))
    for cell in fire_cells.CELLS:
        for step in fire_cells.STEPS:
            for rescued in (False, True):
                assert evaluate(after, cell.goron, rescued, step) == (rescued or step == "Complete")
    added = {key(c.expression) for c in fire_cells.CELLS}
    additions = [row for row in after["Data"]["BoolExp"] if row["Hash"] in added]
    assert len(additions) == 9
    assert all(row["ResetTypeValue"] == 0 and row["SaveFileIndex"] == -1 for row in additions)
    after["Data"]["BoolExp"] = [row for row in after["Data"]["BoolExp"] if row["Hash"] not in added]
    assert byml.same(before, after), byml.difference(before, after)


def test_common_writer_emits_only_chest_queries_expressions_and_size_table_leaving_npcs_native(romfs, tmp_path):
    paths = {c.path for c in fire_cells.CELLS} | {GAME_DATA_LIST}
    native_hashes = {
        path: hashlib.sha256((romfs / path).read_bytes()).hexdigest() for path in sorted(paths | {rstb.TABLE_PATH})
    }
    output = tmp_path / "mod"
    written = write(Plan([], [], []), romfs, output, extra_changes=(fire_cells.changes(),))
    expected = paths | {rstb.TABLE_PATH}
    assert {file.path for file in written} == expected
    assert {
        p.relative_to(output / "romfs").as_posix() for p in (output / "romfs").rglob("*") if p.is_file()
    } == expected
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    native_table_data = dictionaries.decompress(rstb.TABLE_PATH, (romfs / rstb.TABLE_PATH).read_bytes())
    table_data = dictionaries.decompress(rstb.TABLE_PATH, (output / "romfs" / rstb.TABLE_PATH).read_bytes())
    native_table, table = rstb.read(native_table_data), rstb.read(table_data)
    assert len(table_data) == len(native_table_data) < 256 * 1024 * 1024
    for cell in fire_cells.CELLS:
        raw = (romfs / cell.path).read_bytes()
        after = (output / "romfs" / cell.path).read_bytes()
        assert_only_query_changed(raw, after, cell)
        assert table.get(cell.path) == max(native_table.get(cell.path), rstb.required_size(cell.path, len(after)))
    for path in NPC_MODULES:
        assert not (output / "romfs" / path).exists(), "No prisoner module may be overridden"
    assert {path: hashlib.sha256((romfs / path).read_bytes()).hexdigest() for path in native_hashes} == native_hashes
    # The native reader's pointers/counts in the last query's descriptor remain byte-identical too.
    last = next(c for c in fire_cells.CELLS if c.goron == "010")
    native = (romfs / last.path).read_bytes()
    after = (output / "romfs" / last.path).read_bytes()
    params = struct.unpack_from("<I", native, 0x74 + last.node * 0x3C + 0x14)[0]
    assert after[params : params + 0x70] == native[params : params + 0x70]
    for path in paths:
        table.set(path, native_table.get(path))
    assert rstb.write(table) == native_table_data, "No other resource entry may change"
