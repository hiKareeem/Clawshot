import pytest

from clawshot.formats import byml, rstb, sarc, zsdic


@pytest.fixture(scope="module")
def table_bytes(romfs):
    dicts = zsdic.Dictionaries.from_romfs(romfs)
    return dicts, dicts.decompress(rstb.TABLE_PATH, (romfs / rstb.TABLE_PATH).read_bytes())


@pytest.mark.dump
def test_dump_size_table_round_trips(table_bytes):
    _, data = table_bytes
    table = rstb.read(data)
    print(f"{len(table.hashes)} hash entries, {len(table.names)} name entries")
    assert rstb.write(table) == data


@pytest.mark.dump
def test_dump_name_entries_are_paths_sharing_a_crc32_that_has_no_hash_entry(table_bytes):
    """The rule ResourceSizeTable.add follows (dump 1.1.1: 10 name entries, 5 pairs): every name shares its CRC32
    with another name, and no hash entry has that CRC32."""
    _, data = table_bytes
    table = rstb.read(data)
    crcs = [rstb.path_hash(name) for name in table.names]
    print(f"{len(table.names)} name entries over {len(set(crcs))} CRC32s")
    assert table.names
    assert all(crcs.count(crc) >= 2 for crc in crcs)
    assert not set(crcs) & set(table.hashes)


@pytest.mark.dump
def test_dump_fairy_ocarina_pickup_animation_collision_moves_the_model_entry_unchanged(romfs, table_bytes):
    """The collision that made Gift + Rupee seeds fail: the model's entry moves into the name entries unchanged."""
    _, data = table_bytes
    table = rstb.read(data)
    model = "Model/Land_Zora_PillarAdult_D.Land_Zora_PillarAdult_D_21.bfres"
    member = "Component/AnimationParam/Obj_Clawshot_Ocarina_Fairy_TouchFetch.engine__component__AnimationParam.bgyml"
    assert (romfs / (model + ".zs")).is_file()
    entry = table.get(model)
    table.add(member, 5184, owner=model)
    assert (table.get(model), table.get(member), rstb.path_hash(model) in table.hashes) == (entry, 5184, False)
    back = rstb.read(rstb.write(table))
    assert (back.hashes, back.names) == (table.hashes, table.names)


@pytest.mark.dump
@pytest.mark.parametrize(
    "pattern",
    [
        "Banc/*/*.bcett.byml.zs",
        "Event/EventFlow/*.bfevfl.zs",
        "Mals/*.sarc.zs",
        "Pack/Actor/*.pack.zs",
        "GameData/GameDataList.Product.110.byml.zs",
        "RSDB/ActorInfo.Product.111.rstbl.byml.zs",
        "RSDB/EventSetting.Product.111.rstbl.byml.zs",
        "RSDB/GameAnalyzedEventInfo.Product.111.rstbl.byml.zs",
        "RSDB/GameActorInfo.Product.111.rstbl.byml.zs",
        "RSDB/PouchActorInfo.Product.111.rstbl.byml.zs",
        "Effect/*.vsetb.byml.zs",
        "ELink2/*.belnk.zs",
    ],
)
def test_dump_size_formula_fits_every_file(romfs, table_bytes, pattern):
    dicts, data = table_bytes
    table = rstb.read(data)
    paths = sorted(p.relative_to(romfs).as_posix() for p in romfs.glob(pattern))
    assert paths
    misfits = []
    for path in paths:
        size = len(dicts.decompress(path, (romfs / path).read_bytes()))
        entry, needed = table.get(path), rstb.required_size(path, size)
        if entry != needed:
            misfits.append((path, size, entry, needed))
    print(f"{pattern}: {len(paths) - len(misfits)} of {len(paths)} fit")
    assert misfits == [], f"first misfit (path, size, entry, formula): {misfits[0]}"


@pytest.mark.dump
def test_dump_pack_member_formulas_fit_every_member_of_their_type(romfs, table_bytes):
    """Round 15's member formulas: every unique actor parameter and pouch component in every actor pack."""
    dicts, data = table_bytes
    table = rstb.read(data)
    members: dict[str, bytes] = {}
    for path in sorted(romfs.glob("Pack/Actor/*.pack.zs")):
        relative = path.relative_to(romfs).as_posix()
        for name, content in sarc.read(dicts.decompress(relative, path.read_bytes())).items():
            if name.endswith((rstb.ACTOR_PARAM, ".game__component__PouchContentParam.bgyml")):
                assert members.setdefault(name, content) == content, f"{name} differs between packs"
    misfits, counts = [], {rstb.ACTOR_PARAM: 0, "PouchContentParam": 0}
    for name, content in sorted(members.items()):
        if name.endswith(rstb.ACTOR_PARAM):
            counts[rstb.ACTOR_PARAM] += 1
            needed = rstb.required_size(name, len(content), len(byml.read(content).get("Components", {})))
        else:
            counts["PouchContentParam"] += 1
            needed = rstb.required_size(name, len(content))
        if table.get(name) != needed:
            misfits.append((name, len(content), table.get(name), needed))
    print(f"{counts}: {len(members) - len(misfits)} of {len(members)} fit")
    assert counts[rstb.ACTOR_PARAM] > 8000 and counts["PouchContentParam"] > 100
    assert misfits == []


@pytest.mark.dump
def test_dump_animation_parameter_formula_fits_every_member(romfs, table_bytes):
    """Every unique AnimationParam in every actor pack: 5096 + 88 per own AnimationResources entry (section 50)."""
    dicts, data = table_bytes
    table = rstb.read(data)
    members: dict[str, bytes] = {}
    for path in sorted(romfs.glob("Pack/Actor/*.pack.zs")):
        relative = path.relative_to(romfs).as_posix()
        for name, content in sarc.read(dicts.decompress(relative, path.read_bytes())).items():
            if name.endswith(rstb.ANIMATION_PARAM):
                assert members.setdefault(name, content) == content, f"{name} differs between packs"
    misfits = []
    for name, content in sorted(members.items()):
        resources = len(byml.read(content).get("AnimationResources", []))
        needed = rstb.required_size(name, len(content), resources=resources)
        if table.get(name) != needed:
            misfits.append((name, len(content), resources, table.get(name), needed))
    print(f"AnimationParam: {len(members) - len(misfits)} of {len(members)} fit")
    assert len(members) > 500
    assert misfits == []


@pytest.mark.dump
def test_dump_game_parameter_table_formula_fits_every_member(romfs, table_bytes):
    """Every unique GameParameterTable in every actor pack: size rounded to 32 + 5128 + 48 per own Components entry
    (the formula the WP25 probe read from five packs; a generated pickup's own table is sized by it)."""
    dicts, data = table_bytes
    table = rstb.read(data)
    members: dict[str, bytes] = {}
    for path in sorted(romfs.glob("Pack/Actor/*.pack.zs")):
        relative = path.relative_to(romfs).as_posix()
        for name, content in sarc.read(dicts.decompress(relative, path.read_bytes())).items():
            if name.endswith(rstb.GAME_PARAMETER_TABLE):
                assert members.setdefault(name, content) == content, f"{name} differs between packs"
    misfits = []
    for name, content in sorted(members.items()):
        components = len(byml.read(content).get("Components", {}))
        needed = rstb.required_size(name, len(content), components)
        if table.get(name) != needed:
            misfits.append((name, len(content), components, table.get(name), needed))
    print(f"GameParameterTable: {len(members) - len(misfits)} of {len(members)} fit")
    assert members
    assert misfits == [], f"first misfit (member, size, components, entry, formula): {misfits[0]}"


def _first_members(romfs, dicts, suffix: str) -> tuple[dict[str, bytes], list[str]]:
    """Every member ending in ``suffix`` of every actor pack, the first copy by pack path, and the names whose copies
    differ between packs (the size table has one entry per name)."""
    members: dict[str, bytes] = {}
    differing: set[str] = set()
    for path in sorted(romfs.glob("Pack/Actor/*.pack.zs")):
        relative = path.relative_to(romfs).as_posix()
        for name, content in sarc.read(dicts.decompress(relative, path.read_bytes())).items():
            if name.endswith(suffix) and members.setdefault(name, content) != content:
                differing.add(name)
    return members, sorted(differing)


@pytest.mark.dump
def test_dump_catch_client_formula_fits_every_member(romfs, table_bytes):
    """Every unique attention ClientParam in every actor pack: size rounded to 32 + 5152 + 3088 per own CheckList
    entry (read by probe WP27's author, 696 of 696; a touch pickup's own Catch client is sized by it)."""
    dicts, data = table_bytes
    table = rstb.read(data)
    members, differing = _first_members(romfs, dicts, rstb.CLIENT_PARAM)
    misfits = []
    for name, content in sorted(members.items()):
        listed = rstb.listed_count(name, byml.read(content))
        needed = rstb.required_size(name, len(content), listed=listed)
        if table.get(name) != needed:
            misfits.append((name, len(content), listed, table.get(name), needed))
    print(f"ClientParam: {len(members) - len(misfits)} of {len(members)} fit; {len(differing)} differ between packs")
    assert members
    assert misfits == [], f"first misfit (member, size, checks, entry, formula): {misfits[0]}"


@pytest.mark.dump
def test_dump_attention_sender_formula_fits_every_member_of_its_shape(romfs, table_bytes):
    """Every unique AttentionSenderParam in every actor pack whose own keys are only ``$parent`` and ``ClientList``:
    size rounded to 32 + 5120 + 8 per own client (probe WP27's author: 347 of 347; a touch pickup's own sender has
    that shape). Senders with other own keys have no checked formula (``listed_count`` refuses them); the one sender
    with no ClientList of its own is not counted either."""
    dicts, data = table_bytes
    table = rstb.read(data)
    members, differing = _first_members(romfs, dicts, rstb.ATTENTION_SENDER_PARAM)
    misfits, other = [], 0
    for name, content in sorted(members.items()):
        tree = byml.read(content)
        if set(tree) - rstb.SENDER_OWN_KEYS or "ClientList" not in tree:
            other += 1
            continue
        listed = rstb.listed_count(name, tree)
        needed = rstb.required_size(name, len(content), listed=listed)
        if table.get(name) != needed:
            misfits.append((name, len(content), listed, table.get(name), needed))
    checked = len(members) - other
    print(f"AttentionSenderParam: {checked - len(misfits)} of {checked} fit ({other} of other shapes not checked)")
    print(f"{len(differing)} differ between packs")
    assert checked
    assert misfits == [], f"first misfit (member, size, clients, entry, formula): {misfits[0]}"


@pytest.mark.dump
def test_dump_elink_parameter_formula_fits_every_member(romfs, table_bytes):
    """Every unique ELinkParam in every actor pack: size rounded to 32 + 5064 (section 51)."""
    dicts, data = table_bytes
    table = rstb.read(data)
    members: dict[str, bytes] = {}
    for path in sorted(romfs.glob("Pack/Actor/*.pack.zs")):
        relative = path.relative_to(romfs).as_posix()
        for name, content in sarc.read(dicts.decompress(relative, path.read_bytes())).items():
            if name.endswith(rstb.ELINK_PARAM):
                assert members.setdefault(name, content) == content, f"{name} differs between packs"
    misfits = [
        (name, len(content), table.get(name), rstb.required_size(name, len(content)))
        for name, content in sorted(members.items())
        if table.get(name) != rstb.required_size(name, len(content))
    ]
    print(f"ELinkParam: {len(members) - len(misfits)} of {len(members)} fit")
    assert len(members) > 1300
    assert misfits == [], f"first misfit (member, size, entry, formula): {misfits[0]}"


@pytest.mark.dump
def test_dump_game_banc_parameter_formula_fits_every_file(romfs, table_bytes):
    _, data = table_bytes
    table = rstb.read(data)
    paths = sorted((romfs / "Banc/GameBancParam").glob(f"*{rstb.BANC_PARAM}"))
    assert paths
    misfits = []
    for path in paths:
        data = path.read_bytes()
        actual = table.get(path.relative_to(romfs).as_posix())
        needed = rstb.game_banc_param_size(len(data), byml.read(data))
        if actual != needed:
            misfits.append((path.name, len(data), actual, needed))
    print(f"GameBancParam: {len(paths) - len(misfits)} of {len(paths)} exact allocations")
    assert not misfits, misfits
