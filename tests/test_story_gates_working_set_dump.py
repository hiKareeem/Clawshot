"""Richard's native inputs come from the generator working set, not a fallback dump."""

import os
from pathlib import Path

import pytest
from test_richard import read_reference

from clawshot.formats import byml, rstb, zsdic
from clawshot.pack import source
from clawshot.patch import richard
from clawshot.save import key


@pytest.mark.dump
@pytest.mark.parametrize("input_kind", ["romfs", "nup"])
def test_richard_builds_from_selected_working_set_inputs(romfs, tmp_path, monkeypatch, input_kind):
    native_path = romfs
    if input_kind == "nup":
        if not (archive := os.environ.get("OOT_NUP")):
            pytest.skip("OOT_NUP is not set")
        native_path = Path(archive)

    transforms = richard.changes()
    modules = {module.path: module for module in richard.MODULES}
    required = {*transforms, *modules, richard.CHALLENGES, zsdic.PACK_PATH, rstb.TABLE_PATH}
    resolve = source.working_files

    def richard_inputs(native, spec):
        # Resolve the real manifest against the native index, then copy only Richard's inputs.
        selected = resolve(native, spec) & required
        assert selected == required, f"{input_kind} working set is missing {sorted(required - selected)}"
        return selected

    cache = tmp_path / "working-set"
    with source.open_source(native_path) as native, monkeypatch.context() as scoped:
        scoped.setattr(source, "working_files", richard_inputs)
        source.materialize_working_set(native, cache)
    for path in sorted(required):
        if (cache / path).read_bytes() != (romfs / path).read_bytes():
            pytest.fail(f"{input_kind} working-set bytes differ from OOT_ROMFS: {path}")

    dictionaries = zsdic.Dictionaries.from_romfs(cache)
    patched = {
        path: byml.read(transform(dictionaries.decompress(path, (cache / path).read_bytes())))
        for path, transform in transforms.items()
    }
    ready_hash = key(richard.READY)
    flags = [row for row in patched[richard.GAME_DATA]["Data"]["Bool"] if int(row["Hash"]) == ready_hash]
    assert len(flags) == 1, flags
    assert flags[0]["DefaultValue"] is True and int(flags[0]["SaveFileIndex"]) == -1, flags[0]

    built = richard.build(cache)
    assert {file.path for file in built} == modules.keys() | {richard.CHALLENGES}
    for file in built:
        assert file.new_size <= file.size <= file.entry, (file.path, file.size, file.new_size, file.entry)
        if file.path == richard.CHALLENGES:
            content = dictionaries.decompress(file.path, file.content)
            assert len(content) == file.new_size
            rows = byml.read(content)
            dependencies = [row["DependFlagName"] for row in rows if row.get("__RowId") == richard.CHALLENGE]
            assert dependencies == [richard.READY]
        else:
            assert len(file.content) == file.new_size == file.size == (cache / file.path).stat().st_size, file.path
            references = modules[file.path].references
            assert [read_reference(file.content, offset) for offset in references] == [richard.READY] * len(references)
