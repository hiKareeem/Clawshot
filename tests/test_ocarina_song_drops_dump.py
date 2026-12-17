"""Ocarinas and songs at Skulltulas and on floors, on the player's dump (ocarina-song-drops-everywhere 3.2, 2.5).

The real steps build both ocarinas' world actors, a Skulltula drop for each admitted new item group, both ocarinas
at boss hearts, and both ocarinas and the songs at Freestanding hearts. The common writer
writes them all, and every written file reads back with the expected contents and size entry.

The ``written`` fixture composes the pickup steps alone (W34: Large on each pickup's own pouch and row), without
``make_seed``'s Large get on the granted items' own rows (W35), so there the native ocarina rows stay as the dump's.
The last three tests check W35 alongside the default seed's Bomb Bag carrier, alone on the table's size entry,
and composed with the generated pickups and their Skulltula drops in one written set of tables.
"""

import pytest

from clawshot.census.scan import FREESTANDING, GOLD_SKULLTULA, HEART_CONTAINER, scan
from clawshot.formats import byml, rstb, sarc, zsdic
from clawshot.generate import Settings
from clawshot.patch import (
    OCARINA_PICKUPS,
    OPTIONAL_STEPS,
    SONG_GET_EFFECTS,
    WORLD_PICKUPS,
    custom_items,
    drops,
    freestanding,
    getitem,
    make_seed,
    ocarina_pickup,
    pickup_builder,
    progressive_carriers,
    songs,
    tokens,
    write_seed,
)
from clawshot.patch.actor_packs import closure, resolve_node
from clawshot.patch.plan import Plan
from clawshot.patch.shops import actor_path
from clawshot.patch.write import write
from clawshot.save import murmur3_32

pytestmark = pytest.mark.dump

SONG = songs.pickup_name("Item_Melody_ZeldaLullaby")
GROUPS = {  # item group -> its Skulltula donor
    "fairy": ocarina_pickup.PICKUP,
    "time": ocarina_pickup.PICKUPS[getitem.TIME],
    "song": SONG,
}
FLOORS = {  # item group -> its floor actor
    "fairy": ocarina_pickup.PICKUP,
    "time": ocarina_pickup.PICKUPS[getitem.TIME],
    "song": SONG,
}
FAMILIES = {ocarina_pickup.PICKUP: "ocarina", ocarina_pickup.PICKUPS[getitem.TIME]: "ocarina", SONG: "song"}


@pytest.fixture(scope="module")
def written(romfs, tmp_path_factory):
    census = scan(romfs)
    skulltulas = sorted(loc.id for loc in census if loc.kind == GOLD_SKULLTULA and loc.has_save_flag and loc.files)
    hearts = sorted(
        (loc for loc in census if loc.kind == HEART_CONTAINER and loc.actor == drops.HEART and loc.has_save_flag),
        key=lambda loc: loc.id,
    )
    pieces = sorted(
        (loc for loc in census if loc.kind == FREESTANDING and freestanding._saved_heart(loc)), key=lambda loc: loc.id
    )
    fairy, song = (
        pickup_builder.build(romfs, ocarina_pickup.PICKUPS, with_static=False),
        songs.build(romfs, pickups=True),
    )
    generated = tokens.generated_donors(romfs, [(song.changes, song.new_files), (fairy.changes, fairy.new_files)])
    sources = dict(zip(skulltulas, GROUPS.values(), strict=False))
    delivery = tokens.build(romfs, sources, census, rewards=FAMILIES, generated=generated)
    boss = {loc.id: actor for loc, actor in zip(hearts, FLOORS.values(), strict=False)}
    floor = {loc.id: actor for loc, actor in zip(pieces, FLOORS.values(), strict=False)}
    floor_changes = (drops.changes(boss, census), freestanding.changes(floor, census))
    changes = (delivery.changes, song.changes, fairy.changes, *floor_changes)
    new_files = {**delivery.new_files, **song.new_files, **fairy.new_files}
    out = tmp_path_factory.mktemp("drops-everywhere")
    files = write(Plan([], [], []), romfs, out, extra_changes=changes, new_files=new_files)
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)

    def read(path):
        return dictionaries.decompress(path, (out / "romfs" / path).read_bytes())

    def dump(path):
        return dictionaries.decompress(path, (romfs / path).read_bytes())

    return {
        "files": {info.path: info for info in files},
        "read": read,
        "dump": dump,
        "delivery": delivery,
        "boss": boss,
        "floor": floor,
        "census": {loc.id: loc for loc in census},
        "new_files": new_files,
    }


@pytest.mark.parametrize("ocarina", list(ocarina_pickup.PICKUPS))
def test_dump_ocarina_pickup_pack_and_rows_read_back(written, ocarina):
    read, pickup = written["read"], ocarina_pickup.PICKUPS[ocarina]
    path = getitem.pack_path(pickup)
    pack = sarc.read(read(path))
    assert pack == sarc.read(written["new_files"][path].data)
    components = closure([pack], pickup).components
    assert components["ActorNameRef"].endswith(f"/{ocarina}.engine__actor__ActorName.bgyml")
    # F1-a/F1-c: the arrow's pickup body, not Obj_Ocarina_Time's moat Box.
    assert not [name for name in pack if "/Box." in name or "Ptm_ObjDynamicLarge" in name]
    arrow = closure([sarc.read(read_dump(written, "Obj_Arrow_Fire"))], "Obj_Arrow_Fire").components
    assert components["PhysicsRef"] == arrow["PhysicsRef"]
    own_pouch = components["PouchContentRef"].removeprefix("?")
    native = sarc.read(read_dump(written, ocarina))
    parent_pouch = closure([native], ocarina).components["PouchContentRef"].removeprefix("?")
    assert pack[parent_pouch] == native[parent_pouch]
    builtin = "Component/PouchContentParam/Default.game__component__PouchContentParam.bgyml"
    inherited = resolve_node([native], parent_pouch, builtin=builtin)
    resolved = resolve_node([pack], own_pouch, builtin=builtin)
    assert byml.same(resolved.get("GetType"), pickup_builder.LARGE_GET_TYPE)  # W34: Large on every pickup
    if ocarina == getitem.FAIRY:  # the native chain: the Fairy's names none, the Time's is Large already
        assert inherited.get("GetType") is None
    else:
        assert byml.same(inherited.get("GetType"), pickup_builder.LARGE_GET_TYPE)
    table = rstb.read(read(rstb.TABLE_PATH))
    assert table.get(path) == rstb.required_size(path, len(read(path)))
    for registry in tokens.REGISTRIES:
        rows = {row["__RowId"]: row for row in byml.read(read(registry))}
        assert list(rows) == sorted(rows, key=str.encode) and pickup in rows
        if registry == pickup_builder.POUCH_ACTOR_INFO:
            originals = {row["__RowId"]: row for row in byml.read(written["dump"](registry))}
            assert rows[pickup]["PouchGetType"] == "Large"  # W34, whatever the native row says
            for native_ocarina in ocarina_pickup.PICKUPS:
                assert byml.write(rows[native_ocarina]) == byml.write(originals[native_ocarina])


def read_dump(written, actor):
    return written["dump"](getitem.pack_path(actor))


@pytest.mark.parametrize("group", GROUPS)
def test_dump_a_skulltula_drop_per_group_reads_back(written, group):
    read, delivery = written["read"], written["delivery"]
    donor = GROUPS[group]
    pickup = delivery.pickups[donor]
    (source,) = [hash_ for hash_, actor in delivery.drops.items() if actor == pickup]
    pack = sarc.read(read(tokens.pack_path(pickup)))
    assert tokens.TOKEN_GRAPH in pack
    if group == "fairy":
        components = closure([pack], pickup).components
        own_pouch = components["PouchContentRef"].removeprefix("?")
        pouch = resolve_node(
            [pack], own_pouch, builtin="Component/PouchContentParam/Default.game__component__PouchContentParam.bgyml"
        )
        native = sarc.read(read_dump(written, getitem.FAIRY))
        parent = closure([native], getitem.FAIRY).components["PouchContentRef"].removeprefix("?")
        inherited = resolve_node(
            [native], parent, builtin="Component/PouchContentParam/Default.game__component__PouchContentParam.bgyml"
        )
        assert byml.same(pouch.get("GetType"), pickup_builder.LARGE_GET_TYPE)  # W34
        assert inherited.get("GetType") is None  # the native Fairy's chain names none
        rows = {row["__RowId"]: row for row in byml.read(read(pickup_builder.POUCH_ACTOR_INFO))}
        originals = {row["__RowId"]: row for row in byml.read(written["dump"](pickup_builder.POUCH_ACTOR_INFO))}
        assert rows[pickup]["PouchGetType"] == "Large"
        assert byml.write(rows[getitem.FAIRY]) == byml.write(originals[getitem.FAIRY])  # the native row unchanged
    for path in written["census"][source].files:
        actors = byml.read(read(path))["Actors"]
        assert [a["Dynamic"][tokens.DROP] for a in actors if a.get("Hash") == source] == [pickup]
    for registry in tokens.REGISTRIES:
        assert pickup in {row["__RowId"] for row in byml.read(read(registry))}


@pytest.mark.parametrize("group", GROUPS)
@pytest.mark.parametrize("kind", ["boss", "floor"])
def test_dump_a_floor_heart_per_group_is_swapped_and_keeps_its_wiring(written, romfs, group, kind):
    read = written["read"]
    (heart,) = [hash_ for hash_, actor in written[kind].items() if actor == FLOORS[group]]
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    for path in written["census"][heart].files:
        before = byml.read(dictionaries.decompress(path, (romfs / path).read_bytes()))
        after = byml.read(read(path))
        (changed,) = [a for a in after["Actors"] if a.get("Hash") == heart]
        assert changed["Gyaml"] == FLOORS[group]
        original = next(a for a in before["Actors"] if a.get("Hash") == heart)
        assert float(changed["Translate"][1]) == pytest.approx(float(original["Translate"][1]) + drops.FLOOR_LIFT)
        changed["Gyaml"], changed["Translate"] = original["Gyaml"], original["Translate"]
        if kind == "floor":
            # Only Gyaml changes on its copies; a Skulltula source in the same file has this test's own token drop.
            for tree in (before, after):
                tree["Actors"] = [a for a in tree["Actors"] if a.get("Hash") not in written["delivery"].drops]
            assert byml.same(after, before), byml.difference(before, after)
        else:
            assert byml.same(after["AiGroups"], before["AiGroups"])
            for key in ("SimultaneousGroups", "FarDeleteGroups"):
                assert byml.same(after.get(key), before.get(key))


def test_dump_a_seed_without_pickup_steps_writes_the_large_get_on_the_granted_items_own_rows(romfs, tmp_path):
    """W35 as ``make_seed`` composes it: a default seed (Chest only, no pickup step) writes ``PouchGetType`` Large on
    the Fairy Ocarina's and the twelve songs' own ``PouchActorInfo`` rows and changes no other field or native row.
    Only the chest Bomb Bag carrier adds a pouch row. No generated pickup or Token row enters any registry."""
    settings = Settings()
    assert settings.shuffle == ("Chest",)
    # No kind an ocarina, song or other generated pickup stands at, and no Token. The ocarina get model is a display
    # step (gift settings), not a floor pickup, so this test does not count it among the pickup steps.
    output = make_seed(romfs, 1, settings)
    assert WORLD_PICKUPS not in output.steps
    assert set(output.steps) <= set(OPTIONAL_STEPS)
    assert not {SONG_GET_EFFECTS, OCARINA_PICKUPS, WORLD_PICKUPS} & set(output.steps)
    assert output.token_sources == ()
    pickups = {pickup_builder.pickup_name(actor) for actor in pickup_builder.generated_actors()}
    assert not {getitem.pack_path(pickup) for pickup in pickups} & output.new_files.keys()
    assert not [path for path in output.new_files if tokens.PICKUP_PREFIX in path]
    path = pickup_builder.POUCH_ACTOR_INFO
    files = {info.path: info for info in write_seed(output, romfs, tmp_path / "seed")}
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    before = dictionaries.decompress(path, (romfs / path).read_bytes())
    originals = table_rows(before)
    written_file = tmp_path / "seed" / "romfs" / path
    after = dictionaries.decompress(path, written_file.read_bytes())
    rows = table_rows(after)
    large = pickup_builder.large_get_actors()
    assert set(large) == {getitem.FAIRY, getitem.TIME, *getitem.SONG_MODELS}
    changed = sorted(name for name, row in originals.items() if not byml.same(rows[name], row))
    print("PouchActorInfo rows:", len(originals), "changed:", changed)
    assert changed == sorted(actor for actor in large if originals[actor]["PouchGetType"] != pickup_builder.LARGE)
    assert len(changed) == 13  # the Ocarina of Time's row is Large natively
    for name in changed:
        assert byml.same(rows[name], {**originals[name], "PouchGetType": pickup_builder.LARGE})
    # Exact W35 bytes plus one independently constructed, sorted chest carrier row.
    carrier = progressive_carriers.CARRIER
    assert rows.keys() - originals.keys() == {carrier}
    expected = byml.load(pickup_builder.patch_large_gets(before))
    expected.root.append({**custom_items.POUCH_ROW, "__RowId": carrier})
    expected.root.sort(key=lambda row: row["__RowId"].encode())
    assert after == byml.dump(expected)
    for registry in tokens.REGISTRIES:  # a registry the seed leaves out is the dump's own
        seed_file = tmp_path / "seed" / "romfs" / registry
        source = seed_file if seed_file.is_file() else romfs / registry
        names = {row["__RowId"] for row in byml.read(dictionaries.decompress(registry, source.read_bytes()))}
        assert carrier in names, registry
        assert not names & pickups and not [name for name in names if name.startswith(tokens.PICKUP_PREFIX)]
    native_table = rstb.read(dictionaries.decompress(rstb.TABLE_PATH, (romfs / rstb.TABLE_PATH).read_bytes()))
    table_file = tmp_path / "seed" / "romfs" / rstb.TABLE_PATH
    table = rstb.read(dictionaries.decompress(rstb.TABLE_PATH, table_file.read_bytes()))
    assert files[path].size == len(before) < len(after) == files[path].new_size
    assert files[path].entry == native_table.get(path) == rstb.required_size(path, len(before))
    assert files[path].new_entry == table.get(path) == rstb.required_size(path, len(after))


def test_dump_the_large_get_rows_alone_leave_the_tables_size_entry_as_it_is(romfs):
    """W35 by itself changes no size entry: the rows keep their length, so the file's required size stays the dump's."""
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    path = pickup_builder.POUCH_ACTOR_INFO
    before = dictionaries.decompress(path, (romfs / path).read_bytes())
    after = pickup_builder.patch_large_gets(before)
    table = rstb.read(dictionaries.decompress(rstb.TABLE_PATH, (romfs / rstb.TABLE_PATH).read_bytes()))
    print("lengths:", len(before), len(after), "entry:", table.get(path))
    assert after != before and len(after) == len(before)
    assert rstb.required_size(path, len(after)) == rstb.required_size(path, len(before)) == table.get(path)


def table_rows(data):
    """A row table's rows by ``__RowId``; the IDs must be unique and sorted by their UTF-8 bytes, as the game's are."""
    rows = byml.read(data)
    ids = [row["__RowId"] for row in rows]
    assert ids == sorted(set(ids), key=str.encode)
    return {row["__RowId"]: row for row in rows}


def test_dump_the_large_gets_generated_pickups_and_token_drops_compose_in_one_written_registry(romfs, tmp_path):
    """W35 (``pickup_builder.large_get_changes``), both ocarinas' and the twelve songs' generated pickups (W34) and a
    Skulltula drop of each item group, in ``make_seed``'s order (W35, the Token delivery, the songs, the ocarinas),
    written as one set of registries. Each registry is what every step writes alone on the dump, put together, with
    no row changed or added by two steps. In ``PouchActorInfo`` the canonical rows (W35), the generated pickups' rows
    and the Token drops' rows each keep their item's grant family and fields with the Large get, and every pickup's
    pack and ``ActorInfo`` row name the item its pouch grants, with the get its ``PouchActorInfo`` row names."""
    census = scan(romfs)
    skulltulas = sorted(loc.id for loc in census if loc.kind == GOLD_SKULLTULA and loc.has_save_flag and loc.files)
    song = songs.build(romfs, pickups=True)
    fairy = pickup_builder.build(romfs, ocarina_pickup.PICKUPS, with_static=False)  # the song step adds the static
    generated = tokens.generated_donors(romfs, [(song.changes, song.new_files), (fairy.changes, fairy.new_files)])
    sources = dict(zip(skulltulas, GROUPS.values(), strict=False))
    assert len(sources) == len(GROUPS)
    delivery = tokens.build(romfs, sources, census, rewards=FAMILIES, generated=generated)
    steps = (pickup_builder.large_get_changes(), delivery.changes, song.changes, fairy.changes)
    new_files = {**delivery.new_files, **song.new_files, **fairy.new_files}
    out = tmp_path / "composed"
    files = {info.path: info for info in write(Plan([], [], []), romfs, out, extra_changes=steps, new_files=new_files)}
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)

    def dump(path):
        return dictionaries.decompress(path, (romfs / path).read_bytes())

    def read(path):
        return dictionaries.decompress(path, (out / "romfs" / path).read_bytes())

    large = pickup_builder.large_get_actors()
    items = {pickup_builder.pickup_name(item): item for item in large}  # generated pickup -> the item it grants
    assert set(items) == set(generated)
    assert {getitem.pack_path(pickup) for pickup in items} == song.new_files.keys() | fairy.new_files.keys()
    token_drops = {donor: tokens.pickup_name(donor) for donor in GROUPS.values()}  # generated pickup -> Token drop
    assert delivery.pickups == token_drops
    added = {*items, *token_drops.values()}

    assert rstb.TABLE_PATH in files
    native_table, table = rstb.read(dump(rstb.TABLE_PATH)), rstb.read(read(rstb.TABLE_PATH))
    for path in tokens.REGISTRIES:
        dump_rows, rows = table_rows(dump(path)), table_rows(read(path))
        union, owners = dict(dump_rows), {}  # each step's own changed or added rows, over the dump's
        for index, step in enumerate(steps):
            alone = table_rows(step[path](dump(path))) if path in step else {}
            for name, row in alone.items():
                if name not in dump_rows or not byml.same(row, dump_rows[name]):
                    assert owners.setdefault(name, index) == index, (path, name)
                    union[name] = row
        assert len(rows) == len(dump_rows) + len(added) and rows.keys() == dump_rows.keys() | added, path
        assert byml.same(rows, union), byml.difference(union, rows)
        need = rstb.required_size(path, len(read(path)))
        assert files[path].new_entry == table.get(path) == max(native_table.get(path), need), path

    pouch = table_rows(read(pickup_builder.POUCH_ACTOR_INFO))
    originals = table_rows(dump(pickup_builder.POUCH_ACTOR_INFO))
    actor_rows = table_rows(read(tokens.ACTOR_INFO))
    game_rows, native_game = table_rows(read(tokens.GAME_ACTOR_INFO)), table_rows(dump(tokens.GAME_ACTOR_INFO))
    changed = sorted(name for name, row in originals.items() if not byml.same(pouch[name], row))
    assert changed == sorted(item for item in large if originals[item]["PouchGetType"] != pickup_builder.LARGE)
    assert len(changed) == 13  # as without pickups: the Ocarina of Time's row is Large natively
    for pickup, item in items.items():
        family = "song" if item in getitem.SONG_MODELS else "ocarina"
        native = originals[item]
        assert tokens.grant_family(native) == family, item
        dropped = pickup_builder.options(item).pouch_row_dropped
        kept = {key: value for key, value in native.items() if key not in dropped}
        expected = {
            item: {**native, "PouchGetType": pickup_builder.LARGE},  # W35: the canonical row
            pickup: {**kept, "PouchGetType": pickup_builder.LARGE, "__RowId": pickup},  # W34: the generated pickup's
        }
        assert byml.same(game_rows[pickup], {**native_game[pickup_builder.BODY], "__RowId": pickup})
        if pickup in token_drops:  # the Token drop's: its generated donor's row, renamed; the token's world row
            drop = token_drops[pickup]
            assert FAMILIES[pickup] == family
            expected[drop] = {**expected[pickup], "__RowId": drop}
            assert byml.same(game_rows[drop], {**native_game[tokens.TOKEN], "__RowId": drop})
        for name, row in expected.items():
            assert byml.same(pouch[name], row), byml.difference(row, pouch[name])
            assert tokens.grant_family(pouch[name]) == family, name
            assert pouch[name]["PouchGetType"] == pickup_builder.LARGE, name
            if name == item:
                continue
            path = getitem.pack_path(name)
            pack = sarc.read(read(path))
            assert pack == sarc.read(new_files[path].data)
            components = closure([pack], name).components
            pouch_node = resolve_node(
                [pack], components["PouchContentRef"].removeprefix("?"), builtin=tokens.POUCH_DEFAULT
            )
            assert tokens.canonical(components) == actor_rows[name]["ActorName"] == item, name
            assert tokens.pouch_grant(pouch_node, components) == actor_path(item), name
            assert byml.same(pouch_node.get("GetType"), pickup_builder.LARGE_GET_TYPE), name
            assert int(pouch_node["GetType"]) == murmur3_32(pouch[name]["PouchGetType"].encode()), name
