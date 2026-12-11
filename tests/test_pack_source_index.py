"""Original filename provenance is metadata, never a reason to copy an unused game payload."""

import hashlib
import json
from types import SimpleNamespace

import pytest

from clawshot.pack import PackError, source


def names_only(names):
    def forbidden_read(path):
        pytest.fail(f"filename provenance opened a payload: {path}")

    return SimpleNamespace(files=dict.fromkeys(names), read=forbidden_read)


def index_bytes(names):
    lines = b"".join((json.dumps(name, ensure_ascii=True) + "\n").encode("ascii") for name in names)
    trailer = {"count": len(names), "sha256": hashlib.sha256(lines).hexdigest()}
    return source.INDEX_HEADER + lines + (json.dumps(trailer) + "\n").encode("ascii")


def test_the_same_index_preserves_original_names_on_a_cache_and_a_trimmed_layered_fixture(tmp_path):
    original = names_only(["Tex/Unselected.bntx.zs", "Model/Ω.bfres.zs", "Pack/A.pack.zs"])
    expected = sorted(original.files)
    cache, fixture = tmp_path / "cache", tmp_path / "fixture"
    (fixture / "base/romfs").mkdir(parents=True)
    source.record_source_names(original, cache)
    source.record_source_names(original, fixture)
    assert list(source.source_names(source.FolderRomfs(cache))) == expected
    assert list(source.source_names(source.LayeredRomfs(fixture))) == expected
    assert source.FolderRomfs(cache).files == {}
    assert source.LayeredRomfs(fixture).files == {}
    assert not (cache / "Tex").exists() and not (fixture / "base/romfs/Tex").exists()


def test_materialization_reads_only_selected_payloads_but_keeps_all_names(tmp_path, monkeypatch):
    payloads = {"Pack/Used.pack.zs": b"synthetic pack", "Tex/Unselected.bntx.zs": b"not copied"}
    reads = []

    def read(name):
        reads.append(name)
        return payloads[name]

    original = SimpleNamespace(files=dict.fromkeys(payloads), read=read)
    monkeypatch.setattr(source, "working_files", lambda *_: {"Pack/Used.pack.zs"})
    cache = tmp_path / "cache"
    result = source.materialize_working_set(original, cache)
    assert reads == ["Pack/Used.pack.zs"]
    assert (cache / "Pack/Used.pack.zs").read_bytes() == payloads["Pack/Used.pack.zs"]
    assert not (cache / "Tex/Unselected.bntx.zs").exists()
    assert list(source.source_names(source.FolderRomfs(cache))) == sorted(payloads)
    assert set(source.FolderRomfs(cache).files) == {"Pack/Used.pack.zs"}
    assert result["selected_files"] == 1 and result["source_names"] == 2


def test_stacked_inputs_merge_names_including_a_trimmed_layers_original_index(tmp_path):
    a, b = tmp_path / "a", tmp_path / "b"
    source.record_source_names(names_only(["a", "shared"]), a)
    source.record_source_names(names_only(["b", "shared"]), b)
    stacked = source.StackedRomfs([source.FolderRomfs(a), source.FolderRomfs(b)])
    assert list(source.source_names(stacked)) == ["a", "b", "shared"]


@pytest.mark.parametrize(
    "contents",
    [
        source.INDEX_HEADER.replace(b"v1", b"v2"),
        source.INDEX_HEADER + b'"a"\n',
        source.INDEX_HEADER + b"not json\n",
        index_bytes(["a", "a"]),
        index_bytes(["z", "a"]),
        index_bytes(["../escape"]),
        index_bytes(["/absolute"]),
        index_bytes(["C:/drive"]),
        index_bytes(["a\\b"]),
        index_bytes(["\ud800"]),
        index_bytes(["a"]).replace(b'"a"', b'"b"'),
        index_bytes(["a"]) + b"trailing",
        source.INDEX_HEADER + b'{"count":' + b"9" * 5000 + b',"sha256":"invalid"}\n',
    ],
    ids=[
        "version",
        "truncated",
        "json",
        "duplicate",
        "order",
        "parent",
        "absolute",
        "drive",
        "backslash",
        "unicode",
        "checksum",
        "trailing",
        "huge-integer",
    ],
)
def test_invalid_index_never_becomes_an_owner_guess(tmp_path, contents):
    (tmp_path / source.SOURCE_INDEX).write_bytes(contents)
    with pytest.raises(PackError, match="Choose the original"):
        list(source.source_names(source.FolderRomfs(tmp_path)))


@pytest.mark.parametrize("limit", ["bytes", "line", "count"])
def test_index_allocation_and_count_limits_are_enforced(tmp_path, monkeypatch, limit):
    data = index_bytes(["Alpha", "Beta"])
    (tmp_path / source.SOURCE_INDEX).write_bytes(data)
    if limit == "bytes":
        monkeypatch.setattr(source, "MAX_INDEX_BYTES", len(data) - 1)
    elif limit == "line":
        monkeypatch.setattr(source, "MAX_INDEX_LINE", 4)
    else:
        monkeypatch.setattr(source, "MAX_INDEX_NAMES", 1)
    with pytest.raises(PackError, match="Choose the original"):
        list(source.source_names(source.FolderRomfs(tmp_path)))


def test_a_failed_index_replacement_preserves_the_prior_index_and_cleans_its_temporary(tmp_path):
    source.record_source_names(names_only(["a"]), tmp_path)
    before = (tmp_path / source.SOURCE_INDEX).read_bytes()
    with pytest.raises(PackError, match="Invalid original"):
        source.record_source_names(names_only(["../unsafe"]), tmp_path)
    assert (tmp_path / source.SOURCE_INDEX).read_bytes() == before
    assert not list(tmp_path.glob(source.SOURCE_INDEX + ".*.tmp"))


@pytest.mark.parametrize("operation", [source.record_source_names, source.materialize_working_set])
def test_metadata_and_payload_materialization_never_write_under_the_source(tmp_path, operation):
    full = tmp_path / "full"
    full.mkdir()
    with pytest.raises(PackError, match="outside the read-only source"):
        operation(source.FolderRomfs(full), full / "forbidden")
    assert not (full / "forbidden").exists()


def test_an_unmarked_complete_folder_keeps_its_existing_contract(tmp_path):
    (tmp_path / "a").write_bytes(b"synthetic native payload")
    assert list(source.source_names(source.FolderRomfs(tmp_path))) == ["a"]


def test_a_legacy_managed_cache_has_an_actionable_rebuild_error(tmp_path):
    cache = tmp_path / ".romfs-legacy"
    cache.mkdir()
    (cache / "a").write_bytes(b"selected only")
    with pytest.raises(PackError, match="do not select the cache folder"):
        list(source.source_names(source.FolderRomfs(cache)))


def test_original_layered_input_always_gets_a_fresh_product_cache_with_its_name_provenance(tmp_path, monkeypatch):
    import clawshot.pack

    fixture, stages = tmp_path / "layered", tmp_path / "stages"
    physical = fixture / "base/romfs/Pack/Used.pack.zs"
    physical.parent.mkdir(parents=True)
    physical.write_bytes(b"synthetic selected pack")
    stages.mkdir()
    original_names = ["Pack/Used.pack.zs", "Tex/Unselected.bntx.zs"]
    source.record_source_names(names_only(original_names), fixture)
    monkeypatch.setattr(clawshot.pack, "check_version", lambda *_: None)
    monkeypatch.setattr(source, "working_files", lambda *_: {"Pack/Used.pack.zs"})
    with source.local_romfs(fixture, stages) as old:
        (old / source.SOURCE_INDEX).unlink()  # a pre-index cache still exists alongside the next generation
        with source.local_romfs(fixture, stages) as fresh:
            assert fresh != old
            assert list(source.source_names(source.FolderRomfs(fresh))) == original_names
            assert (fresh / "Pack/Used.pack.zs").read_bytes() == b"synthetic selected pack"
            assert not (fresh / "Tex/Unselected.bntx.zs").exists()
    assert not old.exists() and not fresh.exists() and not list(stages.iterdir())
