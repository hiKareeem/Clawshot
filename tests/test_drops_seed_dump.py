import pytest

from clawshot.census import definitions
from clawshot.census.scan import scan
from clawshot.formats import byml, zsdic
from clawshot.generate import Settings
from clawshot.patch import WORLD_PICKUPS, drops, getitem, make_seed, pickup_table, write_seed
from clawshot.patch.write import patch_tree

# The generated items the table admits at boss hearts besides the songs and ocarinas, each with its own world body
# (data/world_pickups.toml: played rows WP-B4 and WP-B1).
FORCED = {"Boomerang": "Obj_Clawshot_Item_Boomerang", "Megaton Hammer": "Obj_Clawshot_Item_Hammer"}


def only_actor(tree: dict, actor_id: int) -> dict:
    (actor,) = [a for a in tree["Actors"] if a.get("Hash") == actor_id]
    return actor


def put_back_lift(heart: dict, native: dict) -> None:
    """A lifted pickup stands on the heart's own X and Z, bit for bit, exactly ``drops.FLOOR_LIFT`` higher in the
    same node type (``drops.place``). Only its Y is put back, so the full-tree comparison still covers X and Z."""
    spot, lifted = native["Translate"], heart["Translate"]
    assert isinstance(spot[1], float), spot
    assert byml.same([lifted[0], lifted[2]], [spot[0], spot[2]]), (lifted, spot)
    assert byml.same(lifted[1], type(spot[1])(float(spot[1]) + drops.FLOOR_LIFT)), (lifted, spot)
    lifted[1] = spot[1]


@pytest.mark.dump
def test_boss_heart_seed_writes_admitted_pickups_without_changing_spawn_or_flags(romfs, tmp_path):
    output = make_seed(romfs, 7, Settings(shuffle=("Chest", "BossHeart")))
    seed = output.seed
    census = {loc.id: loc for loc in scan(romfs) if loc.kind == "heart_container"}
    names = {d.id: d.oot_randomizer_name for d in definitions.load() if d.id in census}
    assert len(names) == 8
    assert all(name in seed.shuffled for name in names.values())
    palette = pickup_table.table().palette(drops.SHUFFLE)  # native floor actors and generated pickups
    write_seed(output, romfs, tmp_path / "seed")
    dicts = zsdic.Dictionaries.from_romfs(romfs)
    for actor_id, name in names.items():
        item = seed.placements[name]
        assert item in palette
        loc = census[actor_id]
        for path in loc.files:
            original_raw = dicts.decompress(path, (romfs / path).read_bytes())
            target = tmp_path / "seed" / "romfs" / path
            raw = dicts.decompress(path, target.read_bytes()) if target.exists() else original_raw
            actual = byml.read(raw)
            heart = next(a for a in actual["Actors"] if a["Hash"] == actor_id)
            assert heart["Gyaml"] == palette[item]
            heart["Gyaml"] = drops.HEART
            expected = byml.read(original_raw)
            if palette[item] in drops.LIFTED:  # includes native grants using the spot's generated variant
                native = next(a for a in expected["Actors"] if a["Hash"] == actor_id)
                assert float(heart["Translate"][1]) == pytest.approx(float(native["Translate"][1]) + drops.FLOOR_LIFT)
                put_back_lift(heart, native)
            patch_tree(expected, path, output.plan)
            assert byml.same(actual, expected), (path, actor_id)


@pytest.mark.dump
@pytest.mark.parametrize("item", list(FORCED))
def test_forced_generated_boss_heart_pickup_is_lifted_in_place_without_changing_spawn_or_flags(romfs, tmp_path, item):
    """The seed above keeps whatever its fill chose, which may be no generated pickup at all. Here the item is held
    to BossHeart (``item_location_types``), so the fill itself puts it on one heart and checks the seed as usual, and
    the generated branch always runs. Every saved heart in that heart's files is checked and put back, not only it."""
    table = pickup_table.table()
    entry = table.items[item]
    assert entry.generated and entry.body == pickup_table.BODY and entry.world_actor == FORCED[item]
    assert drops.SHUFFLE in entry.kinds() and FORCED[item] in drops.PICKUPS and FORCED[item] in drops.LIFTED
    settings = Settings(shuffle=("Chest", "BossHeart"), item_location_types={item: (drops.SHUFFLE,)})
    output = make_seed(romfs, 7, settings)
    seed = output.seed
    census = {loc.id: loc for loc in scan(romfs) if loc.kind == "heart_container"}
    names = {d.id: d.oot_randomizer_name for d in definitions.load() if d.id in census}
    assert len(names) == 8
    assert all(name in seed.shuffled for name in names.values())
    (forced,) = [actor_id for actor_id, name in names.items() if seed.placements[name] == item]
    palette = table.palette(drops.SHUFFLE)
    written = {info.path for info in write_seed(output, romfs, tmp_path / "seed")}
    assert WORLD_PICKUPS in output.steps
    assert getitem.pack_path(FORCED[item]) in written  # the world body the heart now names ships with the seed
    dicts = zsdic.Dictionaries.from_romfs(romfs)
    assert census[forced].files
    for path in census[forced].files:
        assert path in written
        actual = byml.read(dicts.decompress(path, (tmp_path / "seed" / "romfs" / path).read_bytes()))
        expected = byml.read(dicts.decompress(path, (romfs / path).read_bytes()))
        assert only_actor(actual, forced)["Gyaml"] == FORCED[item]
        for actor_id, name in names.items():
            if path not in census[actor_id].files:
                continue
            placed = seed.placements[name]
            heart, native = only_actor(actual, actor_id), only_actor(expected, actor_id)
            assert native["Gyaml"] == drops.HEART
            assert heart["Gyaml"] == palette[placed]
            heart["Gyaml"] = drops.HEART
            if palette[placed] in drops.LIFTED:
                put_back_lift(heart, native)
        patch_tree(expected, path, output.plan)
        assert byml.same(actual, expected), (path, byml.difference(expected, actual))
