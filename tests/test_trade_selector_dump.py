"""Read-only canonical strip oracles, preserving the native visible Items grid."""

import pytest

from clawshot.formats import bffh, byml, rstb, sarc, zsdic
from clawshot.patch import trade_selector as selector
from clawshot.patch.plan import Plan
from clawshot.patch.write import write

pytestmark = pytest.mark.dump


@pytest.fixture(scope="module")
def native(romfs):
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    archive = sarc.read(dictionaries.decompress(selector.ARCHIVE, (romfs / selector.ARCHIVE).read_bytes()))
    return dictionaries, archive


def test_every_common_native_layout_supports_a_transform_and_exact_inverse(native):
    _, archive = native
    for name, data in archive.items():
        if not name.endswith(".buil"):
            continue
        layout = bffh.Layout(data)
        pane = next(p for p in layout.panes if p.scale_x == p.scale_y and p.scale_x > 0)
        layout.set_transform(pane.name, x=pane.x + 0.5, y=pane.y - 0.25, scale=pane.scale_x * 0.5)
        changed = bffh.Layout(layout.to_bytes())
        observed = next(p for p in changed.panes if p.name == pane.name)
        assert (observed.x, observed.y, observed.scale_x) == (pane.x + 0.5, pane.y - 0.25, pane.scale_x * 0.5), name
        changed.set_transform(pane.name, x=pane.x, y=pane.y, scale=pane.scale_x)
        assert changed.to_bytes() == data, name


@pytest.mark.parametrize("mode", ("child", "adult", "both"))
def test_strip_extends_only_hidden_bindings_and_preserves_every_native_pane(romfs, native, mode):
    dictionaries, archive = native
    built = selector.build(romfs, enabled=True, mode=mode)
    written = sarc.read(dictionaries.decompress(selector.ARCHIVE, built.files[0].content))
    assert written.keys() == archive.keys()
    assert {name: data for name, data in written.items() if name != selector.MEMBER} == {
        name: data for name, data in archive.items() if name != selector.MEMBER
    }
    old = bffh.Layout(archive[selector.MEMBER])
    new = bffh.Layout(written[selector.MEMBER])
    parts = new.name_map(new.root + 0xC0)
    template = next(p for p in old.panes if p.name == "Pa_ItemIcon_23")
    for name in old.pane_map.names:
        before = next(p for p in old.panes if p.name == name)
        after = next(p for p in new.panes if p.name == name)
        assert before.parent == after.parent and before.parts_index == after.parts_index
        expected = bytearray(archive[selector.MEMBER][before.offset : before.offset + old.PANE_SIZE])
        expected[52:56] = written[selector.MEMBER][after.offset + 52 : after.offset + 56]
        assert written[selector.MEMBER][after.offset : after.offset + new.PANE_SIZE] == expected
    for name in selector.panes(mode):
        pane = next(p for p in new.panes if p.name == name)
        assert parts.names[pane.parts_index] == name
        assert new.u32(parts.values[pane.parts_index] + 64) == new.pane_map.names.index(name)
        assert new.u32(pane.offset + 56) == old.u32(template.offset + 56) & ~1
    assert built.files[0].new_size <= built.files[0].size
    assert built.files[0].new_size <= built.files[0].entry


@pytest.mark.parametrize("mode", ("child", "adult", "both"))
def test_native_pouch_table_scope_and_parsed_allocation_match_the_game(romfs, native, mode):
    dictionaries, _ = native
    data = (romfs / selector.TABLE).read_bytes()
    before = byml.read(data)
    after_data = selector.table_transform(data, mode=mode)
    after = byml.read(after_data)
    for key, value in before.items():
        if key != "ItemArray":
            assert after[key] == value
    assert after["ItemArray"][:22] == before["ItemArray"][:22]
    assert after["ItemArray"][23] == before["ItemArray"][23]
    chosen = [actor for actor in selector.selected_actors(mode) if mode != "both" or actor != "Item_WeirdEgg"]
    assert [r["Actor"][0]["ActorShort"] for r in after["ItemArray"][24:]] == chosen
    for rows in after.values():
        if isinstance(rows, list):
            for row in rows:
                if "Actor" in row:
                    assert row["Actor"], (mode, row["BtnName"])
    if mode == "both":
        assert [r["ActorShort"] for r in after["ItemArray"][22]["Actor"]] == ["Item_WeirdEgg"]
        assert len(after["ItemArray"][24:]) == 13
    table = rstb.read(dictionaries.decompress(rstb.TABLE_PATH, (romfs / rstb.TABLE_PATH).read_bytes()))
    assert rstb.pouch_table_size(len(data), before) == table.get(selector.TABLE)
    assert rstb.pouch_table_size(len(after_data), after) > table.get(selector.TABLE)


@pytest.mark.parametrize("mode", ("child", "adult", "both"))
def test_selector_folder_write_changes_only_its_native_allocation(romfs, native, tmp_path, mode):
    dictionaries, _ = native
    built = selector.build(romfs, enabled=True, mode=mode)
    written = write(Plan([], [], []), romfs, tmp_path, extra_changes=(built.changes,), fast_start_files=built.files)
    assert {file.path for file in written} == {selector.TABLE, selector.ARCHIVE, rstb.TABLE_PATH}
    table_data = (tmp_path / "romfs" / selector.TABLE).read_bytes()
    assert byml.read(table_data) == byml.read(
        selector.table_transform((romfs / selector.TABLE).read_bytes(), mode=mode)
    )
    actual = rstb.read(dictionaries.decompress(rstb.TABLE_PATH, (tmp_path / "romfs" / rstb.TABLE_PATH).read_bytes()))
    expected = rstb.read(dictionaries.decompress(rstb.TABLE_PATH, (romfs / rstb.TABLE_PATH).read_bytes()))
    expected.set(selector.TABLE, rstb.pouch_table_size(len(table_data), byml.read(table_data)))
    assert actual.hashes == expected.hashes and actual.names == expected.names
    assert actual.get(selector.ARCHIVE) == built.files[0].entry


def test_disabled_selector_writes_no_resources(romfs, tmp_path):
    built = selector.build(enabled=False)
    written = write(Plan([], [], []), romfs, tmp_path, extra_changes=(built.changes,), fast_start_files=built.files)
    assert written == []
    assert not list(tmp_path.rglob("*"))
