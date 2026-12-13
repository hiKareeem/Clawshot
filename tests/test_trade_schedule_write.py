"""Synthetic-only regression for the Anju allocation failure in the trade folder writer."""

import pytest

from clawshot.formats import byml, rstb, zsdic
from clawshot.patch import trade_availability as availability
from clawshot.patch.plan import PatchError, Plan
from clawshot.patch.write import write


def schedule_romfs(tmp_path, zsdic_pack, *, allocation="valid"):
    root = tmp_path / "synthetic-romfs"
    original_flags = (
        "SubEvent_GetSwordBigGoron_IsAfter_Ready_Exp",
        "GetSwordBigGoron_IsAfterReady_AND_AfterGetBrokenSword",
    )
    tree = {
        "ConditionalSchedule": [
            {"ConditionFlag": original_flags[0], "IsReverseCondition": True, "SyntheticBody": "Egg"},
            {"ConditionFlag": "SyntheticSister", "SyntheticBody": "Sister"},
            {"ConditionFlag": original_flags[1], "SyntheticBody": "Cucco"},
        ],
        "DefaultSchedule": {"SyntheticBody": "OrdinaryTalk"},
    }
    if allocation == "growing":
        # Keeping the old strings elsewhere makes the new conditions enlarge the string table.
        tree["SyntheticSharedFlags"] = list(original_flags)
    original = byml.write(tree)
    schedule = root / availability.ANJU_SCHEDULE
    schedule.parent.mkdir(parents=True)
    schedule.write_bytes(original)
    (root / "Pack").mkdir()
    (root / "Pack/ZsDic.pack.zs").write_bytes(zsdic_pack)
    dictionaries = zsdic.Dictionaries.from_pack(zsdic_pack)
    table = rstb.ResourceSizeTable()
    native_entry = len(original) + 4096
    if allocation != "missing":
        table.set(availability.ANJU_SCHEDULE, len(original) - 1 if allocation == "short" else native_entry)
    table.set("Synthetic/Unrelated.bfevfl", 8192)
    table_path = root / rstb.TABLE_PATH
    table_path.parent.mkdir(parents=True)
    table_path.write_bytes(dictionaries.compress(rstb.TABLE_PATH, rstb.write(table)))
    return root, original, native_entry


def test_anju_schedule_overlay_writes_without_inventing_an_ai_schedule_size_formula(tmp_path, zsdic_pack):
    root, original, native_entry = schedule_romfs(tmp_path, zsdic_pack)
    built = availability.build_schedule(root)
    out = tmp_path / "out"
    files = write(Plan([], [], []), root, out, fast_start_files=[built])
    result = byml.read((out / "romfs" / availability.ANJU_SCHEDULE).read_bytes())
    before = byml.read(original)
    assert result["ConditionalSchedule"][0] == {
        **before["ConditionalSchedule"][0],
        "ConditionFlag": availability.EGG_AVAILABLE,
        "IsReverseCondition": False,
    }
    assert result["ConditionalSchedule"][2] == {
        **before["ConditionalSchedule"][2],
        "ConditionFlag": availability.CUCCO_AVAILABLE,
    }
    assert result["ConditionalSchedule"][1] == before["ConditionalSchedule"][1]
    assert result["DefaultSchedule"] == before["DefaultSchedule"]
    assert [(file.path, file.entry, file.new_entry) for file in files] == [
        (availability.ANJU_SCHEDULE, native_entry, native_entry)
    ]
    assert not (out / "romfs" / rstb.TABLE_PATH).exists()
    assert (root / availability.ANJU_SCHEDULE).read_bytes() == original


@pytest.mark.parametrize("allocation", ("missing", "short", "growing"))
def test_anju_schedule_rejects_an_unproven_allocation_before_writing(tmp_path, zsdic_pack, allocation):
    root, original, _ = schedule_romfs(tmp_path, zsdic_pack, allocation=allocation)
    with pytest.raises(PatchError, match="native allocation cannot be retained"):
        availability.build_schedule(root)
    assert (root / availability.ANJU_SCHEDULE).read_bytes() == original
