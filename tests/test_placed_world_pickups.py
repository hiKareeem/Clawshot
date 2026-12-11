"""Actual seed pickup composition through write_seed, on code-built packs/rows only.

The settings ceiling is narrowed to phase three, the established single-item builders and one native variant so
the fixture needs no unrelated equipment models. Selection, packs, shared-table transforms and writing stay real.
"""

import copy
from functools import partial

import pytest
from test_custom_pickups import letter_pack
from test_ocarina_pickup import ocarina_members
from test_pickup_builder import (
    HAMMER,
    ITEMS,
    PHASE_THREE,
    bundle_pack,
    bundle_pouch_row,
    by_id,
    hammer_pack,
    hammer_rows,
    renamed,
    renamed_pack,
)
from test_pickup_builder_p2 import item_rows
from test_pickup_contracts import SHIELD, shield_romfs
from test_songs import write_romfs

from clawshot.formats import byml, elink, rstb, sarc
from clawshot.generate import Settings, from_placements
from clawshot.patch import (
    SeedOutput,
    _pickup_deliveries,
    actor_packs,
    custom_items,
    getitem,
    items,
    pickup_builder,
    pickup_table,
    songs,
    write_seed,
)
from clawshot.patch.plan import Links, Plan

TABLE = pickup_table.table()
TOUCH = TABLE.contract("Rupee")


@pytest.fixture
def pickup_romfs(tmp_path, zsdic_pack, monkeypatch):
    files = shield_romfs()
    registries = {
        path: {row["__RowId"]: row for row in byml.read(files[path])}
        for path in (songs.ACTOR_INFO, songs.GAME_ACTOR_INFO, songs.POUCH_ACTOR_INFO)
    }
    actor_row, pouch_row = hammer_rows()
    for actor in PHASE_THREE:
        entry = pickup_builder.entry(actor)
        native = bundle_pack(actor) if entry.grant == "bundle" else renamed_pack(hammer_pack(), HAMMER, actor)
        files[getitem.pack_path(actor)] = sarc.write(native)
        registries[songs.ACTOR_INFO][actor] = renamed(copy.deepcopy(actor_row), HAMMER, actor)
        registries[songs.GAME_ACTOR_INFO][actor] = {"__RowId": actor}
        registries[songs.POUCH_ACTOR_INFO][actor] = (
            bundle_pouch_row(actor, get="Large" if actor == "Item_BombchuBundle_Small" else "Small")
            if entry.grant == "bundle"
            else renamed(copy.deepcopy(pouch_row), HAMMER, actor)
        )
    for actor in (getitem.FAIRY, getitem.TIME):
        files[getitem.pack_path(actor)] = sarc.write(ocarina_members(actor))
        registries[songs.POUCH_ACTOR_INFO][actor] = {"__RowId": actor, "PouchGetType": "Large"}
    files[getitem.pack_path(custom_items.DONOR)] = sarc.write(letter_pack())
    letter_actor, letter_pouch = item_rows(custom_items.DONOR)
    registries[songs.ACTOR_INFO][custom_items.DONOR] = letter_actor
    registries[songs.POUCH_ACTOR_INFO][custom_items.DONOR] = letter_pouch
    registries[songs.GAME_ACTOR_INFO][custom_items.DONOR] = {"__RowId": custom_items.DONOR}
    for path, rows in registries.items():
        files[path] = byml.write(by_id(rows.values()))
    sizes = rstb.ResourceSizeTable()
    for path, data in files.items():
        sizes.set(path, 1 << 20)
        if path.endswith(".pack.zs"):
            for member in sarc.read(data):
                sizes.set(member, 1 << 20)
    files[rstb.TABLE_PATH] = rstb.write(sizes)
    dump = tmp_path / "dump"
    dictionaries = write_romfs(dump, zsdic_pack, files)
    monkeypatch.setattr(pickup_builder, "items_for", lambda shuffle: [*ITEMS, *PHASE_THREE])
    monkeypatch.setattr(pickup_builder, "variants_for", lambda shuffle: [SHIELD])
    return dump, dictionaries, files


def write_pickups(pickup_romfs, destination, placements, *, gift=False, song_mode="song", custom=None):
    dump, dictionaries, _ = pickup_romfs
    item_names = {
        entry.name
        for entry in TABLE.items.values()
        if entry.actor in {*ITEMS, *PHASE_THREE, SHIELD, *getitem.SONG_MODELS}
    }
    item_names.update(
        (
            "Heart Container",
            "Rupees (5)",
            "Fairy Ocarina",
            "Ocarina of Time",
            custom_items.NOTHING_ITEM,
            custom_items.FOREIGN_ITEM,
        )
    )
    places = {
        "Heart": {"type": "BossHeart", "vanilla": "Heart Container", "rule": "True"},
        "Rupee": {"type": "Rupee", "vanilla": "Rupees (5)", "rule": "True"},
    }
    token = "Skulltula" in placements
    if token:
        places["Skulltula"] = {"type": "GS Token", "vanilla": "Rupees (5)", "rule": "True"}
    spec = {
        "start": "Root",
        "goal": "True",
        "items": {name: {} for name in sorted(item_names)},
        # Mirror the native empty Nut Bag fact; omitting it would test the container refusal instead.
        "settings": {"token_starting_containers": ["nut"]},
        "regions": [{"name": "Root", "locations": places}],
    }
    settings = Settings(
        shuffle=("Chest", "BossHeart", "Rupee", *(("Gift",) if gift else ()), *(("Token",) if token else ())),
        songs=song_mode,
        location_type_items={kind: tuple(TABLE.palette(kind)) for kind in ("BossHeart", "Rupee")},
    )
    seed = from_placements(spec, 7, settings, placements)
    links = Links({}, {}, [])
    custom = custom_items.CustomItems({}, {}, {}, []) if custom is None else custom
    deliveries = _pickup_deliveries(dump, seed, settings, items.load(), custom, links, seed.placements)
    active = [delivery for delivery in deliveries if delivery is not None]
    output = SeedOutput(
        seed,
        links,
        Plan([], [], []),
        extra_changes=(pickup_builder.large_get_changes(), custom.changes, *(delivery.changes for delivery in active)),
        new_files={
            **custom.new_files,
            **{path: file for delivery in active for path, file in delivery.new_files.items()},
        },
    )
    written = {file.path for file in write_seed(output, dump, destination)}

    def read(path):
        source = destination / "romfs" / path
        if not source.exists():
            source = dump / path
        return dictionaries.decompress(path, source.read_bytes())

    return output, written, read


@pytest.mark.parametrize(
    "placements,expected",
    [
        ({"Heart": "Heart Container", "Rupee": "Rupees (5)"}, {}),
        ({"Heart": "Heart Container", "Rupee": "Deku Nuts (5)"}, {"TBox_DekuNutBundle": (TOUCH,)}),
        ({"Heart": "Deku Nuts (5)", "Rupee": "Deku Nuts (5)"}, {"TBox_DekuNutBundle": (pickup_table.PLAIN, TOUCH)}),
        ({"Heart": "Heart Container", "Rupee": "Hylian Shield"}, {}),
        ({"Heart": "Hylian Shield", "Rupee": "Rupees (5)"}, {SHIELD: (pickup_table.PLAIN,)}),
    ],
    ids=["none-of-eight", "one-item-one-contract", "one-item-two-contracts", "native-body-no-variant", "used-variant"],
)
def test_seed_writes_only_placed_world_pickup_packs_rows_glow_and_sizes(pickup_romfs, tmp_path, placements, expected):
    output, written, read = write_pickups(pickup_romfs, tmp_path / "out", placements)
    names = {
        pickup_builder.pickup_name(actor, contract) for actor, contracts in expected.items() for contract in contracts
    }
    assert set(output.new_files) == {getitem.pack_path(name) for name in names}
    assert {path for path in written if path.startswith("Pack/Actor/Obj_Clawshot_")} == set(output.new_files)
    for path in (songs.ACTOR_INFO, songs.GAME_ACTOR_INFO, songs.POUCH_ACTOR_INFO):
        generated = {row["__RowId"] for row in byml.read(read(path)) if row["__RowId"].startswith("Obj_Clawshot_")}
        assert generated == names, (path, generated, names)
    users = set(elink.decode(read(songs.ELINK)).user_names())
    assert (
        not {pickup_builder.glow_user(actor) for actor in [*ITEMS, *PHASE_THREE, SHIELD] if actor not in expected}
        & users
    )
    assert {
        pickup_builder.glow_user(actor) for actor in expected if pickup_builder.options(actor).glow == "light"
    } <= users
    sizes = rstb.read(read(rstb.TABLE_PATH))
    for actor in [*ITEMS, *PHASE_THREE, SHIELD]:
        for contract in (pickup_table.PLAIN, TOUCH):
            name = pickup_builder.pickup_name(actor, contract)
            paths = (
                getitem.pack_path(name),
                actor_packs.actor_member(name),
                songs.pouch_member(name),
                pickup_builder.table_member(name),
            )
            for path in paths:
                assert (sizes.get(path) is not None) == (name in names), (path, sizes.get(path), names)


def test_seed_placing_fairy_touch_still_writes_its_pack_and_rows(pickup_romfs, tmp_path):
    output, written, read = write_pickups(
        pickup_romfs, tmp_path / "out", {"Heart": "Heart Container", "Rupee": "Fairy Ocarina"}, gift=True
    )
    fairy = pickup_builder.pickup_name(getitem.FAIRY, TOUCH)
    assert set(output.new_files) == {getitem.pack_path(fairy)}
    assert getitem.pack_path(fairy) in written
    pack = sarc.read(read(getitem.pack_path(fairy)))
    assert pickup_builder.collection(pack, fairy) == TOUCH
    for path in (songs.ACTOR_INFO, songs.GAME_ACTOR_INFO, songs.POUCH_ACTOR_INFO):
        assert {row["__RowId"] for row in byml.read(read(path)) if row["__RowId"].startswith("Obj_Clawshot_")} == {
            fairy
        }
    sizes = rstb.read(read(rstb.TABLE_PATH))
    assert sizes.get(getitem.pack_path(fairy)) is not None
    assert sizes.get(pickup_builder.table_member(fairy)) is not None


@pytest.mark.parametrize("item,kind", [("Fairy Ocarina", "Token"), ("Zeldas Lullaby", "Rupee")])
def test_only_a_used_song_or_ocarina_contract_and_required_token_donor_are_written(pickup_romfs, tmp_path, item, kind):
    placements = {"Heart": "Heart Container", "Rupee": "Rupees (5)"}
    placements["Skulltula" if kind == "Token" else "Rupee"] = item
    output, _, read = write_pickups(pickup_romfs, tmp_path / "out", placements, gift=True, song_mode="anywhere")
    actor = TABLE.items[item].actor
    contract = pickup_builder.TOKEN_DONOR if kind == "Token" else TOUCH
    pickup = pickup_builder.pickup_name(actor, contract)
    assert set(output.new_files) == {getitem.pack_path(pickup)}
    for path in (songs.ACTOR_INFO, songs.GAME_ACTOR_INFO, songs.POUCH_ACTOR_INFO):
        assert {row["__RowId"] for row in byml.read(read(path)) if row["__RowId"].startswith("Obj_Clawshot_")} == {
            pickup
        }


def test_foreign_floor_actor_gets_only_its_actual_locations_contract(pickup_romfs, tmp_path):
    actor = custom_items.FOREIGN.format(index=7)
    raw = custom_items.build_pack(sarc.write(letter_pack()), actor)
    custom = custom_items.CustomItems(
        {"Rupee": actor},
        {
            path: partial(custom_items.add_rows, table=path, actors=(actor,))
            for path in (songs.ACTOR_INFO, songs.GAME_ACTOR_INFO, songs.POUCH_ACTOR_INFO)
        },
        {custom_items.PACK.format(actor=actor): raw},
        [],
    )
    output, _, read = write_pickups(
        pickup_romfs, tmp_path / "out", {"Heart": "Heart Container", "Rupee": custom_items.FOREIGN_ITEM}, custom=custom
    )
    pickup = pickup_builder.pickup_name(actor, TOUCH)
    assert set(output.new_files) == {custom_items.PACK.format(actor=actor), getitem.pack_path(pickup)}
    for path in (songs.ACTOR_INFO, songs.GAME_ACTOR_INFO, songs.POUCH_ACTOR_INFO):
        assert {row["__RowId"] for row in byml.read(read(path)) if row["__RowId"].startswith("Obj_Clawshot_")} == {
            pickup
        }
    sizes = rstb.read(read(rstb.TABLE_PATH))
    assert sizes.get(pickup_builder.table_member(pickup)) is not None
    assert sizes.get(pickup_builder.table_member(pickup_builder.pickup_name(actor))) is None
