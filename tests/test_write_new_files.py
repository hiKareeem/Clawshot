"""The common writer's files new to the game (write(..., new_files=...)), over a synthetic romfs."""

import struct
import zlib

import pytest

from clawshot.formats import byml, rstb, sarc, zsdic
from clawshot.patch.plan import PatchError, Plan
from clawshot.patch.write import NewFile, write

NATIVE = "Pack/Actor/Native.pack.zs"
SHARED = "Component/Shared/Shared.game__component__Thing.bgyml"
NATIVE_PARAM = "Actor/Native.engine__actor__ActorParam.bgyml"
NEW = "Pack/Actor/Created.pack.zs"
NEW_PARAM = "Actor/Created.engine__actor__ActorParam.bgyml"
NEW_POUCH = "Component/PouchContentParam/Created.game__component__PouchContentParam.bgyml"
SECOND = "Pack/Actor/Second.pack.zs"
SHARED_ENTRY = 7000


def native_pack():
    return {
        NATIVE_PARAM: byml.write({"Components": {"ThingRef": "?" + SHARED}}),
        SHARED: byml.write({"Value": 1}),
    }


def created_pack(**extra):
    base = "Work/Actor/Base.engine__actor__ActorParam.gyml"
    return {
        NEW_PARAM: byml.write({"$parent": base, "Components": {"A": "?a", "B": "?b"}}),
        NEW_POUCH: byml.write({"DefaultAutoGet": True}),
        SHARED: native_pack()[SHARED],
        **extra,
    }


@pytest.fixture
def romfs(tmp_path, zsdic_pack):
    root = tmp_path / "romfs"
    (root / "Pack/Actor").mkdir(parents=True)
    (root / "Pack/ZsDic.pack.zs").write_bytes(zsdic_pack)
    dictionaries = zsdic.Dictionaries.from_pack(zsdic_pack)
    (root / NATIVE).write_bytes(dictionaries.compress(NATIVE, sarc.write(native_pack())))
    table = rstb.ResourceSizeTable()
    table.set(NATIVE, 1 << 16)
    table.set(NATIVE_PARAM, 6000)
    table.set(SHARED, SHARED_ENTRY)
    table.set("Unrelated/File.bfevfl", 1234)
    (root / rstb.TABLE_PATH).parent.mkdir(parents=True)
    (root / rstb.TABLE_PATH).write_bytes(dictionaries.compress(rstb.TABLE_PATH, rstb.write(table)))
    return root


def decompressed(root, out, path):
    return zsdic.Dictionaries.from_romfs(root).decompress(path, (out / "romfs" / path).read_bytes())


def created(files=None, copied=None):
    return NewFile(sarc.write(files or created_pack()), copied={SHARED: NATIVE} if copied is None else copied)


def test_a_new_pack_gets_measured_entries_and_copied_members_keep_theirs(romfs, tmp_path):
    out = tmp_path / "out"
    file = created()
    written = write(Plan([], [], []), romfs, out, new_files={NEW: file})
    assert [info.path for info in written] == [NEW, rstb.TABLE_PATH]
    info = written[0]
    assert (info.size, info.new_size, info.entry, info.compressed_size) == (0, len(file.data), None, 0)
    assert decompressed(romfs, out, NEW) == file.data
    table = rstb.read(decompressed(romfs, out, rstb.TABLE_PATH))
    param = created_pack()[NEW_PARAM]
    assert table.get(NEW) == info.new_entry == rstb.required_size(NEW, len(file.data))
    assert table.get(NEW_PARAM) == (len(param) + 31) // 32 * 32 + 5144 + 2 * 48  # two own components
    assert table.get(NEW_POUCH) == (len(created_pack()[NEW_POUCH]) + 31) // 32 * 32 + 5216
    untouched = (table.get(SHARED), table.get(NATIVE_PARAM), table.get("Unrelated/File.bfevfl"))
    assert untouched == (SHARED_ENTRY, 6000, 1234)


def test_shared_new_component_is_readable_from_both_packs_with_one_allocation(romfs, tmp_path):
    other = NewFile(sarc.write({NEW_POUCH: created_pack()[NEW_POUCH]}))
    out = tmp_path / "out"
    write(Plan([], [], []), romfs, out, new_files={NEW: created(), SECOND: other})
    for path in (NEW, SECOND):
        pack = sarc.read(decompressed(romfs, out, path))
        assert byml.read(pack[NEW_POUCH]) == {"DefaultAutoGet": True}
    table = rstb.read(decompressed(romfs, out, rstb.TABLE_PATH))
    assert table.get(NEW_POUCH) == rstb.required_size(NEW_POUCH, len(created_pack()[NEW_POUCH]))
    assert table.get(SHARED) == SHARED_ENTRY


def _crc_taken(table):
    table.hashes[zlib.crc32(rstb.resource_path(NEW).encode())] = 99


def _member_crc_taken(table):
    table.hashes[zlib.crc32(NEW_PARAM.encode())] = 99


def _bad_node_hash():
    data = bytearray(sarc.write(created_pack()))
    struct.pack_into("<I", data, 0x20, 0)  # first SFAT node no longer hashes its member name
    return NewFile(bytes(data), copied={SHARED: NATIVE})


@pytest.mark.parametrize(
    ("files", "table_change"),
    [
        (lambda: {NEW: created(created_pack(**{SHARED: byml.write({"Value": 2})}))}, None),
        (lambda: {NEW: created(copied={SHARED: "Pack/Actor/Missing.pack.zs"})}, None),
        (lambda: {NEW: created(copied={SHARED: "Banc/A/A.bcett.byml.zs"})}, None),
        (lambda: {NEW: created(copied={SHARED: NATIVE, "Other": NATIVE})}, None),
        (lambda: {NEW: created(copied={})}, None),  # a native member offered as new
        (lambda: {NEW: created(created_pack(**{"Logic/X.module.ainb": b"AIB"}))}, None),
        (lambda: {NATIVE: NewFile(sarc.write(native_pack()))}, None),
        (lambda: {"Event/EventFlow/New.bfevfl.zs": NewFile(b"flow", copied={SHARED: NATIVE})}, None),
        (lambda: {NEW: _bad_node_hash()}, None),
        (lambda: {"../escape.pack.zs": NewFile(b"")}, None),
        (lambda: {NEW: created()}, _crc_taken),
        (lambda: {NEW: created()}, _member_crc_taken),
        (
            lambda: {
                NEW: created(),
                SECOND: NewFile(sarc.write({NEW_POUCH: byml.write({"DefaultAutoGet": False})})),
            },
            None,
        ),
    ],
)
def test_unsafe_new_files_are_refused_and_nothing_is_written(romfs, tmp_path, files, table_change):
    if table_change is not None:
        dictionaries = zsdic.Dictionaries.from_romfs(romfs)
        table = rstb.read(dictionaries.decompress(rstb.TABLE_PATH, (romfs / rstb.TABLE_PATH).read_bytes()))
        table_change(table)
        (romfs / rstb.TABLE_PATH).write_bytes(dictionaries.compress(rstb.TABLE_PATH, rstb.write(table)))
    out = tmp_path / "out"
    with pytest.raises(PatchError):
        write(Plan([], [], []), romfs, out, new_files=files())
    assert not out.exists() or not any(out.iterdir())


def test_a_new_file_may_not_take_a_changed_files_path(romfs, tmp_path):
    with pytest.raises(PatchError):
        write(
            Plan([], [], []),
            romfs,
            tmp_path / "out",
            extra_changes=({NATIVE: lambda data: data},),
            new_files={NATIVE: NewFile(b"")},
        )


def test_added_component_in_existing_pack_gets_allocation_and_actor_growth(romfs, tmp_path):
    def transform(data):
        packed = sarc.read(data)
        packed[NEW_POUCH] = created_pack()[NEW_POUCH]
        packed[NATIVE_PARAM] = byml.write({"Components": {f"RewardRef{i}": "?" + NEW_POUCH for i in range(20)}})
        return sarc.write(packed)

    out = tmp_path / "changed-pack"
    write(Plan([], [], []), romfs, out, extra_changes=({NATIVE: transform},))
    packed = sarc.read(decompressed(romfs, out, NATIVE))
    table = rstb.read(decompressed(romfs, out, rstb.TABLE_PATH))
    assert table.get(NEW_POUCH) == rstb.required_size(NEW_POUCH, len(packed[NEW_POUCH]))
    assert table.get(NATIVE_PARAM) >= rstb.required_size(NATIVE_PARAM, len(packed[NATIVE_PARAM]), 20)
    assert table.get(SHARED) == SHARED_ENTRY


def changed_native(value):
    """An extra change to the native pack: its shared member now holds ``value``."""

    def transform(data):
        pack = sarc.read(data)
        pack[SHARED] = byml.write({"Value": value})
        return sarc.write(pack)

    return {NATIVE: transform}


def test_a_new_pack_may_copy_a_member_of_a_pack_this_write_changes(romfs, tmp_path):
    """Song pickups hold the song's ModelInfo as the seed writes it (song get effects): the copy matches the written
    member, whose entry the changed pack's own sizing set."""
    out = tmp_path / "out"
    file = created(created_pack(**{SHARED: byml.write({"Value": 2})}))
    write(Plan([], [], []), romfs, out, extra_changes=(changed_native(2),), new_files={NEW: file})
    assert byml.read(sarc.read(decompressed(romfs, out, NEW))[SHARED]) == {"Value": 2}
    table = rstb.read(decompressed(romfs, out, rstb.TABLE_PATH))
    assert table.get(SHARED) == SHARED_ENTRY


def test_a_copy_of_a_changed_pack_must_match_what_this_write_holds(romfs, tmp_path):
    with pytest.raises(PatchError, match="not byte-identical"):
        write(Plan([], [], []), romfs, tmp_path / "out", extra_changes=(changed_native(2),), new_files={NEW: created()})


# Two real resource paths with the same CRC32 (0x91ac45e7); the model here is a synthetic file under that name.
MODEL = "Model/Land_Zora_PillarAdult_D.Land_Zora_PillarAdult_D_21.bfres"
FAIRY = "Pack/Actor/Obj_Clawshot_Ocarina_Fairy_TouchFetch.pack.zs"
FAIRY_ANIMATION = (
    "Component/AnimationParam/Obj_Clawshot_Ocarina_Fairy_TouchFetch.engine__component__AnimationParam.bgyml"
)


def _with_model(romfs, entry=43400):
    """The romfs gains a file whose path shares FAIRY_ANIMATION's CRC32, and that file's hash entry."""
    (romfs / "Model").mkdir()
    (romfs / (MODEL + ".zs")).write_bytes(b"synthetic model")
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    table = rstb.read(dictionaries.decompress(rstb.TABLE_PATH, (romfs / rstb.TABLE_PATH).read_bytes()))
    table.set(MODEL, entry)
    (romfs / rstb.TABLE_PATH).write_bytes(dictionaries.compress(rstb.TABLE_PATH, rstb.write(table)))


@pytest.mark.parametrize("working_set", [False, True], ids=["full", "working-set"])
def test_a_new_member_whose_crc32_a_romfs_file_holds_gets_a_name_entry_beside_it(
    romfs, tmp_path, working_set, monkeypatch
):
    """Seeds shuffling Gift and Rupee failed with "the size table already has entry 43400 for its CRC32 0x91ac45e7":
    the colliding member and the model go into the name entries, as the game's own collisions are kept."""
    _with_model(romfs)
    if working_set:
        from clawshot.pack import source

        full = source.FolderRomfs(romfs)
        payloads = set(full.files) - {MODEL + ".zs"}
        monkeypatch.setattr(source, "working_files", lambda *_: payloads)
        romfs = tmp_path / "cache"
        source.materialize_working_set(full, romfs)
        assert not (romfs / (MODEL + ".zs")).exists()
    animation = byml.write({"AnimationResources": [{"Name": "A"}, {"Name": "B"}]})
    file = NewFile(sarc.write({FAIRY_ANIMATION: animation}))
    out = tmp_path / "out"
    write(Plan([], [], []), romfs, out, new_files={FAIRY: file})
    table = rstb.read(decompressed(romfs, out, rstb.TABLE_PATH))
    assert table.names == {
        MODEL: 43400,
        FAIRY_ANIMATION: rstb.required_size(FAIRY_ANIMATION, len(animation), resources=2),
    }
    assert zlib.crc32(MODEL.encode()) not in table.hashes
    assert table.get(MODEL + ".zs") == 43400
    assert table.get(FAIRY) == rstb.required_size(FAIRY, len(file.data))
    again = tmp_path / "again"
    write(Plan([], [], []), romfs, again, new_files={FAIRY: file})
    assert (again / "romfs" / rstb.TABLE_PATH).read_bytes() == (out / "romfs" / rstb.TABLE_PATH).read_bytes()


def test_a_new_member_whose_crc32_another_new_member_took_shares_the_name_entries(romfs, tmp_path):
    """Two new paths of one write sharing a CRC32: the second names the first as the owner."""
    animation = byml.write({"AnimationResources": []})
    model = NewFile(b"synthetic model", sized_like=(SHARED, 0))
    files = {FAIRY: NewFile(sarc.write({FAIRY_ANIMATION: animation})), MODEL + ".zs": model}
    out = tmp_path / "out"
    write(Plan([], [], []), romfs, out, new_files=files)
    table = rstb.read(decompressed(romfs, out, rstb.TABLE_PATH))
    assert table.names == {
        MODEL: SHARED_ENTRY,
        FAIRY_ANIMATION: rstb.required_size(FAIRY_ANIMATION, len(animation), resources=0),
    }


def test_a_taken_crc32_that_no_romfs_file_shares_is_still_refused(romfs, tmp_path):
    """No romfs file under the model's name: the entry may be the member's own (an existing pack member)."""
    _with_model(romfs)
    (romfs / (MODEL + ".zs")).unlink()
    file = NewFile(sarc.write({FAIRY_ANIMATION: byml.write({"AnimationResources": []})}))
    with pytest.raises(PatchError, match="paths found sharing it: none"):
        write(Plan([], [], []), romfs, tmp_path / "out", new_files={FAIRY: file})
    assert not (tmp_path / "out").exists()


LOOSE = "Component/AIScheduleParam/Created.game__component__AIScheduleParam.bgyml"


def test_a_new_loose_file_without_a_size_formula_is_sized_from_its_native_donor_plus_growth(romfs, tmp_path):
    data = byml.write({"ConditionalSchedule": [], "DefaultSchedule": {}})
    write(Plan([], [], []), romfs, tmp_path / "out", new_files={LOOSE: NewFile(data, sized_like=(SHARED, 64))})
    table = rstb.read(decompressed(romfs, tmp_path / "out", rstb.TABLE_PATH))
    assert table.get(LOOSE) == SHARED_ENTRY + 64
    assert (tmp_path / "out/romfs" / LOOSE).read_bytes() == data


def test_a_loose_file_sized_from_a_donor_without_an_entry_is_refused(romfs, tmp_path):
    files = {LOOSE: NewFile(b"x", sized_like=("Component/Missing.bgyml", 0))}
    with pytest.raises(PatchError, match="Missing"):
        write(Plan([], [], []), romfs, tmp_path / "out", new_files=files)
    assert not (tmp_path / "out").exists()


TEXTURE = "Tex/Rock_Goron_Coal_A_Nrm.bntx"
AP_PICKUP = "Pack/Actor/Obj_Clawshot_AP_673_TouchFetch.pack.zs"
AP_POUCH = "Component/PouchContentParam/Obj_Clawshot_AP_673_TouchFetch.game__component__PouchContentParam.bgyml"


@pytest.mark.parametrize(
    "owner,member,pack",
    [(MODEL, FAIRY_ANIMATION, FAIRY), (TEXTURE, AP_POUCH, AP_PICKUP)],
    ids=["model-animation", "texture-pouch"],
)
def test_full_and_working_set_writes_share_allocation_owners_without_owner_payloads(
    romfs, tmp_path, monkeypatch, owner, member, pack
):
    from clawshot.pack import source

    assert rstb.path_hash(owner) == rstb.path_hash(member)
    native = romfs / (owner + ".zs")
    native.parent.mkdir(parents=True, exist_ok=True)
    native.write_bytes(b"synthetic unrelated native payload")
    dicts = zsdic.Dictionaries.from_romfs(romfs)
    table = rstb.read(dicts.decompress(rstb.TABLE_PATH, (romfs / rstb.TABLE_PATH).read_bytes()))
    table.set(owner, 12345)
    (romfs / rstb.TABLE_PATH).write_bytes(dicts.compress(rstb.TABLE_PATH, rstb.write(table)))
    content = byml.write({"AnimationResources": []} if member == FAIRY_ANIMATION else {"DefaultAutoGet": True})
    files = {pack: NewFile(sarc.write({member: content}))}
    full_out, cached_out = tmp_path / "full-out", tmp_path / "cached-out"
    write(Plan([], [], []), romfs, full_out, new_files=files)
    original = source.FolderRomfs(romfs)
    monkeypatch.setattr(source, "working_files", lambda *_: set(original.files) - {owner + ".zs"})
    cache = tmp_path / "cache"
    source.materialize_working_set(original, cache)
    assert not (cache / (owner + ".zs")).exists()
    write(Plan([], [], []), cache, cached_out, new_files=files)
    full_files = {p.relative_to(full_out): p.read_bytes() for p in full_out.rglob("*") if p.is_file()}
    cached_files = {p.relative_to(cached_out): p.read_bytes() for p in cached_out.rglob("*") if p.is_file()}
    assert cached_files == full_files
    written = rstb.read(decompressed(cache, cached_out, rstb.TABLE_PATH))
    expected = rstb.required_size(member, len(content), resources=0 if member == FAIRY_ANIMATION else None)
    assert written.names == {owner: 12345, member: expected}
    assert rstb.path_hash(owner) not in written.hashes


@pytest.mark.parametrize("legacy", ["old-prefix", "missing-index"])
def test_legacy_cache_keeps_noncolliding_writes_but_never_guesses_a_collision_owner(
    romfs, tmp_path, monkeypatch, legacy
):
    from clawshot.pack import source

    _with_model(romfs)
    original = source.FolderRomfs(romfs)
    monkeypatch.setattr(source, "working_files", lambda *_: set(original.files))
    cache = tmp_path / (".romfs-legacy" if legacy == "old-prefix" else "cache")
    source.materialize_working_set(original, cache)
    (cache / source.SOURCE_INDEX).unlink()
    if legacy == "old-prefix":
        (cache / source.CACHE_MARKER).unlink()
    out = tmp_path / "noncolliding"
    write(Plan([], [], []), cache, out, new_files={NEW: created()})
    assert sarc.read(decompressed(cache, out, NEW)) == created_pack()
    # Even one physically copied owner is not a complete native name index.
    assert (cache / (MODEL + ".zs")).is_file()
    file = NewFile(sarc.write({FAIRY_ANIMATION: byml.write({"AnimationResources": []})}))
    with pytest.raises(PatchError, match="Choose the original.*do not select the cache folder"):
        write(Plan([], [], []), cache, tmp_path / "collision", new_files={FAIRY: file})
    assert not (tmp_path / "collision").exists()


def test_an_omitted_existing_native_path_is_not_mistaken_for_a_new_resource(romfs, tmp_path, monkeypatch):
    from clawshot.pack import source

    _with_model(romfs)
    dicts = zsdic.Dictionaries.from_romfs(romfs)
    table = rstb.read(dicts.decompress(rstb.TABLE_PATH, (romfs / rstb.TABLE_PATH).read_bytes()))
    del table.hashes[rstb.path_hash(MODEL)]
    (romfs / rstb.TABLE_PATH).write_bytes(dicts.compress(rstb.TABLE_PATH, rstb.write(table)))
    original = source.FolderRomfs(romfs)
    monkeypatch.setattr(source, "working_files", lambda *_: set(original.files) - {MODEL + ".zs"})
    cache = tmp_path / "cache"
    source.materialize_working_set(original, cache)
    with pytest.raises(PatchError, match="original romfs already has"):
        write(
            Plan([], [], []),
            cache,
            tmp_path / "out",
            new_files={MODEL + ".zs": NewFile(b"replacement forbidden", sized_like=(SHARED, 0))},
        )
    assert not (tmp_path / "out").exists()


def test_a_corrupt_name_index_is_not_ignored_even_for_a_free_crc(romfs, tmp_path, monkeypatch):
    from clawshot.pack import source

    original = source.FolderRomfs(romfs)
    monkeypatch.setattr(source, "working_files", lambda *_: set(original.files))
    cache = tmp_path / "cache"
    source.materialize_working_set(original, cache)
    index = cache / source.SOURCE_INDEX
    index.write_bytes(index.read_bytes().rsplit(b"\n", 2)[0] + b"\n")
    with pytest.raises(PatchError, match="Choose the original.*Truncated index"):
        write(Plan([], [], []), cache, tmp_path / "out", new_files={NEW: created()})
    assert not (tmp_path / "out").exists()
