"""Chest-only Master Sword display; native equipment and pedestal actors stay untouched."""

import bisect
from collections.abc import Mapping
from copy import deepcopy
from dataclasses import replace
from functools import partial
from pathlib import Path

from clawshot.formats import byml, sarc, zsdic
from clawshot.patch import actor_packs, custom_items, getitem
from clawshot.patch.plan import PatchError, Plan
from clawshot.patch.shops import actor_path
from clawshot.patch.write import FileChanges, NewFile

MASTER = "Weapon_Sword_Master"
DONOR = "Item_Sword_Biggoron"
ACTOR = "Item_Clawshot_MasterSword"
PACK = getitem.pack_path(ACTOR)
COMMON_ANIMATION = {"AnimationResources": [{"ModelProjectName": "Item_Common_Animation"}]}


def _member(pack: Mapping[str, bytes], components: Mapping[str, str], name: str) -> str:
    member = actor_packs.reference(components.get(name))
    if member is None or member not in pack:
        raise PatchError(f"Master Sword get: {name} does not name a packed member: {member!r}")
    return member


def build_pack(donor: Mapping[str, bytes], master: Mapping[str, bytes]) -> NewFile:
    """Reuse an item performer, not the weapon's event/physics/effect lifecycle."""
    source = actor_packs.closure([donor], DONOR)
    visual = actor_packs.closure([master], MASTER)
    if (
        source.components.get("ASRef") != "?AS/Item_Common.root.asb"
        or source.components.get("EventPerformerRef") != "?" + getitem.PERFORMER
    ):
        raise PatchError("Master Sword get: native item performer/AS changed")
    model = _member(master, visual.components, "ModelInfoRef")
    model_info = byml.read(master[model])
    if model_info.get("FmdbName") != MASTER or model_info.get("ModelProjectName") != MASTER:
        raise PatchError(f"Master Sword get: unexpected native model {model_info!r}")
    pouch = _member(donor, source.components, "PouchContentRef")
    if byml.read(donor[pouch]).get("GetDemoOffsetPos") != {"X": 0.0, "Y": 0.4000000059604645, "Z": 0.0}:
        raise PatchError("Master Sword get: native item get offset changed")
    old_actor = actor_packs.actor_member(DONOR)
    old_animation = _member(donor, source.components, "AnimationRef")
    old_table = _member(donor, source.components, "GameParameterTableRef")
    table_document = byml.load(donor[old_table])
    table_components = table_document.root.get("Components", {})
    old_equipment = _member(donor, table_components, "PlayerEquipmentActor")
    equipment = byml.read(donor[old_equipment])
    if equipment != {"Adult": actor_path("Weapon_Sword_Biggoron"), "Child": actor_path("Weapon_Sword_Biggoron")}:
        raise PatchError(f"Master Sword get: native equipment routing changed: {equipment!r}")

    actor = actor_packs.actor_member(ACTOR)
    animation = getitem.animation_member(ACTOR)
    table = f"GameParameter/GameParameterTable/{ACTOR}.engine__actor__GameParameterTable.bgyml"
    equipment_member = f"GameParameter/PlayerEquipmentActor/{ACTOR}.game__actor__PlayerEquipmentActor.bgyml"
    pouch_member = f"Component/PouchContentParam/{ACTOR}.game__component__PouchContentParam.bgyml"
    pouch_document = byml.load(donor[pouch])
    pouch_document.root["GetDemoOffsetPos"]["Y"] = byml.F32(0.2)
    document = byml.load(donor[old_actor])
    components = document.root["Components"]
    components["ActorNameRef"] = f"?ActorSystem/ActorName/{MASTER}.engine__actor__ActorName.bgyml"
    components["ModelInfoRef"] = actor_packs.component_ref(model)
    components["AnimationRef"] = actor_packs.component_ref(animation)
    components["PouchContentRef"] = actor_packs.component_ref(pouch_member)
    components["GameParameterTableRef"] = actor_packs.component_ref(table)
    table_components["PlayerEquipmentActor"] = actor_packs.component_ref(equipment_member)
    new = {
        actor: byml.dump(document),
        animation: byml.write(COMMON_ANIMATION),
        table: byml.dump(table_document),
        equipment_member: byml.write({"Adult": actor_path(MASTER), "Child": actor_path(MASTER)}),
        pouch_member: byml.dump(pouch_document),
    }
    packed = actor_packs.closure([new, donor, master], ACTOR)
    # Same native shapes/array cardinalities, or fewer animation resources. Retain measured overheads.
    origins = {
        actor: old_actor,
        animation: old_animation,
        table: old_table,
        equipment_member: old_equipment,
        pouch_member: pouch,
    }
    sized = {
        name: (old, max(0, ((len(new[name]) + 31) // 32 - (len(donor[old]) + 31) // 32) * 32))
        for name, old in origins.items()
    }
    copied = {name: getitem.pack_path(DONOR if name in donor else MASTER) for name in packed.members if name not in new}
    data = sarc.write(packed.members)
    if sarc.read(data) != packed.members:
        raise PatchError("Master Sword get: new pack does not round-trip")
    return NewFile(data, sized, copied=copied)


def add_row(data: bytes, *, table: str) -> bytes:
    """Insert only the display identity; the existing canonical ownership/UI rows remain native."""
    document = byml.load(data)
    rows = document.root
    if not isinstance(rows, list):
        raise PatchError(f"Master Sword get: {table} is not a row list")
    ids = [row["__RowId"] for row in rows]
    if ids != sorted(ids):
        raise PatchError(f"Master Sword get: {table} rows are not sorted")
    at = bisect.bisect_left(ids, ACTOR)
    if at < len(ids) and ids[at] == ACTOR:
        raise PatchError(f"Master Sword get: {table} already has {ACTOR}")
    originals = {row["__RowId"]: row for row in rows if row["__RowId"] in (DONOR, MASTER)}
    if set(originals) != {DONOR, MASTER}:
        raise PatchError(f"Master Sword get: {table} lacks native source rows")
    row = deepcopy(originals[DONOR])
    row["__RowId"] = ACTOR
    if table == custom_items.ACTOR_INFO:
        row["ActorName"] = MASTER
        row["AnimationResources"] = COMMON_ANIMATION["AnimationResources"]
        for name in (*getitem.MODEL_FIELDS, "ModelVariationFmabName"):
            row.pop(name, None)
            if name in originals[MASTER]:
                row[name] = deepcopy(originals[MASTER][name])
    elif table == custom_items.GAME_ACTOR_INFO:
        row.pop("ModelVariationAnims", None)
    elif table == custom_items.POUCH_ACTOR_INFO:
        row["AdultEquipment"] = row["ChildEquipment"] = actor_path(MASTER)
    else:
        raise PatchError(f"Master Sword get: unsupported registry {table}")
    rows.insert(at, row)
    result = byml.dump(document)
    if not byml.same(byml.read(result), rows):
        raise PatchError(f"Master Sword get: {table} does not round-trip")
    return result


def build(romfs: str | Path, plan: Plan) -> tuple[Plan, FileChanges, dict[str, NewFile]]:
    """Change actual Master chests only; an unselected/absent display needs no native input."""
    if not any(change.new_actor == MASTER for change in plan.changes):
        return plan, {}, {}
    root = Path(romfs)
    dictionaries = zsdic.Dictionaries.from_romfs(root)
    packs = {}
    for name in (DONOR, MASTER):
        path = getitem.pack_path(name)
        packs[name] = sarc.read(dictionaries.decompress(path, (root / path).read_bytes()))
    file = build_pack(packs[DONOR], packs[MASTER])
    changes = {table: partial(add_row, table=table) for table in custom_items.TABLES}
    plan = replace(
        plan,
        changes=[replace(change, new_actor=ACTOR) if change.new_actor == MASTER else change for change in plan.changes],
    )
    return plan, changes, {PACK: file}
