"""Actual native wrapper composition and a small production seed, never a game launch."""

import pytest
from test_master_sword_get import plan

from clawshot.formats import byml, rstb, sarc, zsdic
from clawshot.generate import Settings
from clawshot.patch import actor_packs, custom_items, getitem, make_seed, write_seed
from clawshot.patch import master_sword_get as display
from clawshot.patch.items import load as item_actors
from clawshot.patch.plan import Plan
from clawshot.patch.write import write

pytestmark = pytest.mark.dump


def test_native_display_wrapper_writes_without_changing_real_equipment_or_pedestal(romfs, tmp_path):
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    native_master = (romfs / getitem.pack_path(display.MASTER)).read_bytes()
    native_pack = sarc.read(dictionaries.decompress(getitem.pack_path(display.MASTER), native_master))
    master_model = actor_packs.reference(actor_packs.closure([native_pack], display.MASTER).components["ModelInfoRef"])
    _, changes, files = display.build(romfs, plan())
    write(Plan([], [], []), romfs, tmp_path, extra_changes=[changes], new_files=files)
    written = sarc.read(dictionaries.decompress(display.PACK, (tmp_path / "romfs" / display.PACK).read_bytes()))
    assert written[master_model] == native_pack[master_model]
    components = actor_packs.closure([written], display.ACTOR).components
    assert components["ASRef"] == "?AS/Item_Common.root.asb"
    assert components["EventPerformerRef"] == "?" + getitem.PERFORMER
    assert "ELinkRef" not in components
    donor_path = getitem.pack_path(display.DONOR)
    donor = sarc.read(dictionaries.decompress(donor_path, (romfs / donor_path).read_bytes()))
    donor_components = actor_packs.closure([donor], display.DONOR).components
    original_pouch = actor_packs.reference(donor_components["PouchContentRef"])
    private_pouch = actor_packs.reference(components["PouchContentRef"])
    expected_pouch = byml.read(donor[original_pouch])
    expected_pouch["GetDemoOffsetPos"]["Y"] = byml.F32(0.2)
    assert private_pouch != original_pouch
    assert byml.read(written[private_pouch]) == expected_pouch
    for table in custom_items.TABLES:
        before = byml.read(dictionaries.decompress(table, (romfs / table).read_bytes()))
        after = byml.read(dictionaries.decompress(table, (tmp_path / "romfs" / table).read_bytes()))
        assert [row for row in after if row["__RowId"] != display.ACTOR] == before
        if table == custom_items.ACTOR_INFO:
            wrapper = next(row for row in after if row["__RowId"] == display.ACTOR)
            animation = byml.read(written[actor_packs.reference(components["AnimationRef"])])
            assert wrapper["AnimationResources"] == animation["AnimationResources"]
    sizes = rstb.read(dictionaries.decompress(rstb.TABLE_PATH, (tmp_path / "romfs" / rstb.TABLE_PATH).read_bytes()))
    native_sizes = rstb.read(dictionaries.decompress(rstb.TABLE_PATH, (romfs / rstb.TABLE_PATH).read_bytes()))
    for member, (donor, growth) in files[display.PACK].members.items():
        assert sizes.get(member) == native_sizes.get(donor) + growth
    pouch = byml.read(
        dictionaries.decompress(
            custom_items.POUCH_ACTOR_INFO, (tmp_path / "romfs" / custom_items.POUCH_ACTOR_INFO).read_bytes()
        )
    )
    wrapper = next(row for row in pouch if row["__RowId"] == display.ACTOR)
    assert (
        wrapper["ChildEquipment"]
        == wrapper["AdultEquipment"]
        == "Work/Actor/Weapon_Sword_Master.engine__actor__ActorParam.gyml"
    )
    assert (romfs / getitem.pack_path(display.MASTER)).read_bytes() == native_master
    assert not (tmp_path / "romfs" / getitem.pack_path(display.MASTER)).exists()
    assert not (tmp_path / "romfs/UI").exists()
    assert not (tmp_path / "romfs/Event").exists()
    assert not (tmp_path / "romfs/GameData").exists()
    native_pouch = romfs / "UI/Pouch/PouchTable/PouchTable.game__ui__PouchTable.bgyml"
    equipment = byml.read(native_pouch.read_bytes())["EquipmentArray"]
    bindings = [
        actor for row in equipment for actor in row.get("Actor", []) if actor.get("ActorShort") == display.MASTER
    ]
    assert bindings and all(
        actor.get("IsUsableAdult") is True and not actor.get("IsUsableChild", False) for actor in bindings
    )


def test_production_master_shuffle_uses_wrapper_and_canonical_ownership(romfs, tmp_path):
    # The existing admitted pack-mode recipe; area slices cannot certify its pedestal return kit.
    settings = Settings(shuffle_master_sword=True, logic={"free_time_travel": True})
    output = make_seed(romfs, 30, settings)
    chests = [change for change in output.plan.changes if change.item == "Master Sword"]
    assert len(chests) == 1 and chests[0].new_actor == display.ACTOR
    assert item_actors().actor("Master Sword") == display.MASTER
    assert display.PACK in output.new_files
    written = write_seed(output, romfs, tmp_path)
    assert display.PACK in {file.path for file in written}
    assert getitem.pack_path(display.MASTER) not in {file.path for file in written}
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    for path in chests[0].files:
        tree = byml.read(dictionaries.decompress(path, (tmp_path / "romfs" / path).read_bytes()))
        chest = next(actor for actor in tree["Actors"] if actor.get("Hash") == chests[0].id)
        assert chest["Dynamic"]["Drop__DropActor"] == display.ACTOR
