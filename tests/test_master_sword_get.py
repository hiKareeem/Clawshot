"""Synthetic native-shaped item wrappers; verify serialized chest, grant, mesh and allocation."""

from copy import deepcopy
from dataclasses import replace

import pytest

from clawshot.formats import byml, rstb, sarc, zsdic
from clawshot.patch import actor_packs, custom_items, getitem
from clawshot.patch import master_sword_get as display
from clawshot.patch.plan import ChestChange, PatchError, Plan
from clawshot.patch.shops import actor_path
from clawshot.patch.write import write

BASE = "Actor/SyntheticItemBase.engine__actor__ActorParam.bgyml"
MODEL = "Component/ModelInfo/Weapon_Sword_Biggoron.engine__component__ModelInfo.bgyml"
MASTER_MODEL = "Component/ModelInfo/Weapon_Sword_Master.engine__component__ModelInfo.bgyml"
ANIMATION = getitem.animation_member(display.DONOR)
TABLE = "GameParameter/GameParameterTable/Item_Sword_Biggoron.engine__actor__GameParameterTable.bgyml"
EQUIPMENT = "GameParameter/PlayerEquipmentActor/Item_Sword_Biggoron.game__actor__PlayerEquipmentActor.bgyml"
POUCH = "Component/PouchContentParam/WeaponGetTypeMedium.game__component__PouchContentParam.bgyml"
BANC = "Banc/Synthetic/Synthetic_Child_Static.bcett.byml.zs"


def packs():
    donor = {
        BASE: byml.write(
            {"Components": {"EventPerformerRef": "?" + getitem.PERFORMER, "ModelBindRef": "?SyntheticDefaultBind"}}
        ),
        actor_packs.actor_member(display.DONOR): byml.write(
            {
                "$parent": actor_packs.work_path(BASE),
                "Components": {
                    "ASRef": "?AS/Item_Common.root.asb",
                    "ActorNameRef": "?ActorSystem/ActorName/Weapon_Sword_Biggoron.engine__actor__ActorName.bgyml",
                    "ModelInfoRef": "?" + MODEL,
                    "PouchContentRef": "?" + POUCH,
                    "AnimationRef": "?" + ANIMATION,
                    "GameParameterTableRef": "?" + TABLE,
                },
            }
        ),
        MODEL: byml.write({"FmdbName": "SyntheticDonorMesh", "ModelProjectName": "SyntheticDonorMesh"}),
        ANIMATION: byml.write(
            {"AnimationResources": [{"ModelProjectName": "Item_Common_Animation"}, {"ModelProjectName": "WrongSword"}]}
        ),
        TABLE: byml.write(
            {"Category": "GameParameterTableDefault", "Components": {"PlayerEquipmentActor": "?" + EQUIPMENT}}
        ),
        EQUIPMENT: byml.write(dict.fromkeys(("Adult", "Child"), actor_path("Weapon_Sword_Biggoron"))),
        POUCH: byml.write({"GetDemoOffsetPos": {"X": 0.0, "Y": byml.F32(0.4), "Z": 0.0}}),
        getitem.PERFORMER: byml.write({"SyntheticPouchPerformer": True}),
    }
    master = {
        actor_packs.actor_member(display.MASTER): byml.write(
            {"Components": {"ModelInfoRef": "?" + MASTER_MODEL, "ELinkRef": "?SyntheticWeaponGlow"}}
        ),
        MASTER_MODEL: byml.write({"FmdbName": display.MASTER, "ModelProjectName": display.MASTER}),
    }
    return donor, master


def registry_rows(table):
    donor = {"__RowId": display.DONOR}
    master = {"__RowId": display.MASTER}
    if table == custom_items.ACTOR_INFO:
        donor.update(
            ActorName="Weapon_Sword_Biggoron",
            FmdbName="WrongSword",
            ModelVariationFmabName="WrongColor",
            AnimationResources=[{"ModelProjectName": "SyntheticLargeWeaponAnimation"}],
        )
        master.update(
            ActorName=display.MASTER,
            FmdbName=display.MASTER,
            ModelProjectName=display.MASTER,
            ApplyScaleType="ScaleMax",
        )
    elif table == custom_items.GAME_ACTOR_INFO:
        donor["ModelVariationAnims"] = [{"Fmab": "SyntheticWrongColor"}]
        master["HoldAnimationType"] = "SmallSword"
    else:
        donor.update(
            PouchGetType="Large",
            AdultEquipment=actor_path("Weapon_Sword_Biggoron"),
            ChildEquipment=actor_path("Weapon_Sword_Biggoron"),
        )
        master.update(PouchGetType="Small", WeaponType="SmallSword", WeaponSubType="MasterSword")
    return sorted([donor, master], key=lambda row: row["__RowId"])


@pytest.fixture
def synthetic_romfs(tmp_path, zsdic_pack):
    root = tmp_path / "synthetic-romfs"
    dictionaries = zsdic.Dictionaries.from_pack(zsdic_pack)
    (root / zsdic.PACK_PATH).parent.mkdir(parents=True)
    (root / zsdic.PACK_PATH).write_bytes(zsdic_pack)
    sizes = rstb.ResourceSizeTable()
    for actor, members in zip((display.DONOR, display.MASTER), packs(), strict=True):
        path = getitem.pack_path(actor)
        target = root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(dictionaries.compress(path, sarc.write(members)))
        sizes.set(path, 65536)
        for member in members:
            sizes.set(member, 16384)
    for table in custom_items.TABLES:
        data = byml.write(registry_rows(table))
        target = root / table
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(dictionaries.compress(table, data))
        sizes.set(table, rstb.required_size(table, len(data)))
    tree = {
        "Actors": [{"Gyaml": "SyntheticChest", "Hash": byml.U64(7), "Dynamic": {"Drop__DropActor": "SyntheticOld"}}]
    }
    (root / BANC).parent.mkdir(parents=True)
    data = byml.write(tree)
    (root / BANC).write_bytes(dictionaries.compress(BANC, data))
    sizes.set(BANC, rstb.required_size(BANC, len(data)))
    (root / rstb.TABLE_PATH).parent.mkdir(parents=True)
    (root / rstb.TABLE_PATH).write_bytes(dictionaries.compress(rstb.TABLE_PATH, rstb.write(sizes)))
    return root, dictionaries


def plan():
    return Plan(
        [
            ChestChange(
                "Synthetic Master chest",
                7,
                "Synthetic",
                (BANC,),
                "SyntheticChest",
                "Master Sword",
                "SyntheticOld",
                display.MASTER,
                None,
            )
        ],
        [],
        [],
    )


def test_actual_chest_writer_uses_an_item_pose_and_keeps_canonical_grant_for_both_ages(synthetic_romfs, tmp_path):
    root, dictionaries = synthetic_romfs
    original = {path: path.read_bytes() for path in root.rglob("*") if path.is_file()}
    before = plan()
    after, changes, files = display.build(root, before)
    out = tmp_path / "out"
    write(after, root, out, extra_changes=[changes], new_files=files)

    def read(path):
        data = (out / "romfs" / path).read_bytes()
        return dictionaries.decompress(path, data) if path.endswith(".zs") else data

    assert byml.read(read(BANC))["Actors"][0]["Dynamic"]["Drop__DropActor"] == display.ACTOR
    assert before.changes[0].new_actor == display.MASTER
    pack = sarc.read(read(display.PACK))
    closure = actor_packs.closure([pack], display.ACTOR)
    assert (
        closure.components["ActorNameRef"] == f"?ActorSystem/ActorName/{display.MASTER}.engine__actor__ActorName.bgyml"
    )
    assert closure.components["ASRef"] == "?AS/Item_Common.root.asb"
    assert closure.components["EventPerformerRef"] == "?" + getitem.PERFORMER
    assert "ELinkRef" not in closure.components
    native_donor = sarc.read(
        dictionaries.decompress(getitem.pack_path(display.DONOR), original[root / getitem.pack_path(display.DONOR)])
    )
    private_pouch = actor_packs.reference(closure.components["PouchContentRef"])
    expected_pouch = byml.read(native_donor[POUCH])
    expected_pouch["GetDemoOffsetPos"]["Y"] = byml.F32(0.2)
    assert private_pouch != POUCH
    assert byml.read(pack[private_pouch]) == expected_pouch
    native_master = sarc.read(
        dictionaries.decompress(getitem.pack_path(display.MASTER), original[root / getitem.pack_path(display.MASTER)])
    )
    assert pack[MASTER_MODEL] == native_master[MASTER_MODEL]
    assert actor_packs.actor_member(display.MASTER) not in pack
    assert byml.read(pack[actor_packs.reference(closure.components["AnimationRef"])]) == display.COMMON_ANIMATION
    equipment_table = byml.read(pack[actor_packs.reference(closure.components["GameParameterTableRef"])])
    equipment = byml.read(pack[actor_packs.reference(equipment_table["Components"]["PlayerEquipmentActor"])])
    for age in ("Child", "Adult"):
        assert equipment[age] == actor_path(display.MASTER)
    for table in custom_items.TABLES:
        rows = byml.read(read(table))
        row = next(row for row in rows if row["__RowId"] == display.ACTOR)
        assert [row for row in rows if row["__RowId"] != display.ACTOR] == registry_rows(table)
        if table == custom_items.ACTOR_INFO:
            assert row["ActorName"] == row["FmdbName"] == row["ModelProjectName"] == display.MASTER
            assert "ApplyScaleType" not in row and "ModelVariationFmabName" not in row
            assert (
                row["AnimationResources"]
                == byml.read(pack[actor_packs.reference(closure.components["AnimationRef"])])["AnimationResources"]
            )
        elif table == custom_items.GAME_ACTOR_INFO:
            assert "ModelVariationAnims" not in row
        else:
            assert row["PouchGetType"] == "Large"
            assert row["ChildEquipment"] == row["AdultEquipment"] == actor_path(display.MASTER)
    sizes = rstb.read(read(rstb.TABLE_PATH))
    native = rstb.read(dictionaries.decompress(rstb.TABLE_PATH, original[root / rstb.TABLE_PATH]))
    for member, (donor, growth) in files[display.PACK].members.items():
        assert sizes.get(member) == native.get(donor) + growth
    assert {path: path.read_bytes() for path in original} == original
    assert not (out / "romfs" / getitem.pack_path(display.MASTER)).exists()
    assert not (out / "romfs" / "GameData").exists()


def test_no_master_chest_preserves_plan_without_requiring_a_dump(tmp_path):
    before = plan()
    before.changes[0] = replace(before.changes[0], new_actor="SyntheticOtherItem")
    after, changes, files = display.build(tmp_path / "absent", before)
    assert after is before and after.changes[0].new_actor == "SyntheticOtherItem"
    assert changes == {} and files == {}


def test_wrong_native_performer_is_rejected_instead_of_using_weapon_presentation():
    donor, master = packs()
    donor = deepcopy(donor)
    base = byml.read(donor[BASE])
    base["Components"]["EventPerformerRef"] = "?SyntheticWeaponPerformer"
    donor[BASE] = byml.write(base)
    with pytest.raises(PatchError, match="native item performer/AS changed"):
        display.build_pack(donor, master)


def test_existing_generated_identity_is_not_silently_replaced():
    rows = sorted([*registry_rows(custom_items.ACTOR_INFO), {"__RowId": display.ACTOR}], key=lambda row: row["__RowId"])
    with pytest.raises(PatchError, match="already has"):
        display.add_row(byml.write(rows), table=custom_items.ACTOR_INFO)
