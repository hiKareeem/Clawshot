"""Supported native source/grant and composed escort graph oracles, never gameplay."""

import copy
import os
from pathlib import Path

import pytest
from test_event_registration import dump_events, registration_gaps
from test_scene_handoff import state
from test_zelda_courtyard import execute

from clawshot.census import definitions
from clawshot.census.gifts import FLOW_VERSIONS, flow_files, scan_gifts
from clawshot.census.scan import read_romfs_byml
from clawshot.formats import byml, evfl, zsdic
from clawshot.patch import bags, darunia, door, gifts, keys, ocarina, scene_handoff
from clawshot.patch import zelda_courtyard as courtyard

pytestmark = pytest.mark.dump


@pytest.fixture(
    scope="module", params=[(mode, moved) for mode in ("closed", "song_only", "open") for moved in (False, True)]
)
def native(request):
    if not os.environ.get("OOT_ROMFS"):
        pytest.skip("OOT_ROMFS is not set")
    root = Path(os.environ["OOT_ROMFS"])
    dictionaries = zsdic.Dictionaries.from_romfs(root)
    mode, moved = request.param
    prior = []
    if moved:
        files = flow_files(root, read_romfs_byml(root, dictionaries, FLOW_VERSIONS)["Versions"])
        prior.append(
            gifts.file_changes(
                gifts.plan({"Song from Impa": "Item_Boomerang"}, scan_gifts(root), definitions.load(), gifts.load()),
                files,
            )
        )
    prior.append(door.changes({}, mode=mode))
    handoff = scene_handoff.build(root, skip_saria_farewell=True, prior_changes=prior)
    prior.append(handoff.changes)
    result = courtyard.build(root, prior_changes=prior)
    changes = (*prior, result.changes, darunia.changes(), bags.changes(root))
    changes += (ocarina.changes(root, prior_changes=changes),)

    def read(path):
        data = dictionaries.decompress(path, (root / path).read_bytes())
        for step in changes:
            if path in step:
                data = step[path](data)
        return data

    names = ["Goto_HyruleCastle", "DoorOfTime", keys.POUCH, "Dm_SY_Get"]
    charts = {name: evfl.read(read(keys.flow_path(name))).flowchart for name in names}
    charts[courtyard.FLOW] = evfl.read(result.new_files[courtyard.PATH].data).flowchart
    charts[scene_handoff.FLOW] = evfl.read(handoff.new_files[scene_handoff.FLOW_PATH].data).flowchart
    return mode, moved, root, result, charts, read


@pytest.mark.parametrize("fairy,time", [(0, 0), (1, 0), (0, 1), (1, 1)])
def test_native_checks_transfer_and_source_histories_survive_all_door_and_stock_modes(native, fairy, time):
    mode, moved, _, _, charts, _ = native
    current = state(child=True, fairy=fairy, time=time)
    current.update(world_time=913, HyruleField_ArriveEntrance=False, HyruleField_ChangeENV=True)
    execute(charts, {}, "Goto_HyruleCastle", courtyard.ENTRY, current)
    reward = "Item_Boomerang" if moved else "Item_Melody_ZeldaLullaby"
    assert [actor for actor, _, _ in current["grants"]] == ["Item_ZeldaLetter", reward], (mode, current)
    assert current["stock"][reward] == 1
    assert bool(current.get("IsGet.Item_Melody_ZeldaLullaby", False)) is not moved
    assert current["stock"][ocarina.FAIRY] == fairy and current["stock"][ocarina.TIME] == time
    assert current["Step_Goto_HyruleCastle"] == "Complete"
    assert current["Step_DoorOfTime"] == "Step01"
    assert not current.get(courtyard.SENDOFF, False)
    assert current["transfer"]["NextBanc"] == "HyruleField_Child"
    assert current["transfer"]["NextStartPos"] == "DoorOfTime_MeetImpa_EndPos"
    assert current["transfer"]["BootEventName"] == "HyruleField_DoorOfTime_SendOff"
    execute(charts, {}, "DoorOfTime", "DoorOfTime_SendOff", current)
    assert current["Step_DoorOfTime"] == "Step02"
    assert current["Step_Get_StoneOfFire"] == "KakarikoVillageNpc"
    assert current["HyruleField_ArriveEntrance"] is True
    assert current["HyruleField_ChangeENV"] is False
    assert current["rebuilt_environment"] is True
    assert current[courtyard.SENDOFF] is True
    assert current["position"] == pytest.approx([1.01, 150.14, 64.90])
    assert current["world_time"] == 913
    assert current["DoorOfTime_GetStoneCount"] == 2
    for name in (*courtyard.CASTLE_HISTORIES, "Dm_HrlCastle_0050", "Dm_MelodyGet_Zelda"):
        assert current["HavePlayedEvent." + name] is True
    assert ("EventTriggerZeldaNotesSimpleAddNPCTalkCount", {"Frame": 2}) in current["effects"]
    restored = copy.deepcopy(current)
    execute(charts, {}, "Goto_HyruleCastle", courtyard.ENTRY, restored)
    assert restored == current


@pytest.mark.parametrize(
    "fire,water,step,count",
    [(False, False, "Step02", 2), (True, False, "Step2_1", 1), (False, True, "Step2_2", 1), (True, True, "Step03", 0)],
)
def test_native_post_sendoff_recount_and_late_fire_progress_remain_the_existing_tail(native, fire, water, step, count):
    _, _, _, _, charts, _ = native
    current = state(child=True)
    current.update(
        {
            "Step_DoorOfTime": "Step01",
            "Step_Get_StoneOfFire": "Complete" if fire else "KakarikoVillageNpc",
            "Get_StoneOfFire_IsCompleted_Exp": fire,
            "Get_StoneOfWater_IsCompleted_Exp": water,
            "Get_StoneOfFire_IsAfter_KakarikoVillageNpc_Exp": fire,
        }
    )
    execute(charts, {}, "DoorOfTime", "DoorOfTime_SendOff", current)
    assert current["Step_DoorOfTime"] == step, current
    assert current["DoorOfTime_GetStoneCount"] == count, current
    assert current["Step_Get_StoneOfFire"] == ("Complete" if fire else "KakarikoVillageNpc"), current
    assert bool(current.get("IsHyruleFieldBridgeClose", False)) == (fire and water), current


def test_new_helper_and_changed_callers_have_no_new_registration_gaps(native):
    _, _, root, result, charts, read = native
    original, _ = dump_events(root)
    complete = dict(original.charts) | charts
    settings, analyzed = byml.read(read(keys.SETTINGS)), byml.read(read(keys.ANALYZED))
    assert registration_gaps(complete, settings, analyzed) - original.gaps() == set()
    helper = next(row for row in settings if row["__RowId"] == courtyard.FLOW)
    assert not helper.get("ExtraResources", {}).get("EventAS")
    assert set(result.changes) == {
        keys.flow_path("Goto_HyruleCastle"),
        keys.flow_path("DoorOfTime"),
        keys.SETTINGS,
        keys.ANALYZED,
    }
    assert set(result.new_files) == {courtyard.PATH}
    source = evfl.read(read(keys.flow_path("DoorOfTime"))).flowchart
    handoff = source.events[next(i for i, event in enumerate(source.events) if event.name == "Event10")]
    assert source.actors[handoff.actor].name == "Player_Event"
    assert source.actors[handoff.actor].actions[handoff.action] == "EventPlayerWarpToTargetPosAndRot"


@pytest.mark.parametrize(
    "arrived,environment,adult_hold", [(a, e, b) for a in (False, True) for e in (False, True) for b in (False, True)]
)
def test_sendoff_preserves_selected_owl_state_time_and_first_adult_hold(native, arrived, environment, adult_hold):
    _, _, _, _, charts, _ = native
    current = state(child=True)
    current.update(
        Step_DoorOfTime="Step01",
        HyruleField_ArriveEntrance=arrived,
        HyruleField_ChangeENV=environment,
        HrlField_HasEnteredFirstTime_Adult=adult_hold,
        world_time=322,
    )
    execute(charts, {}, "DoorOfTime", "DoorOfTime_SendOff", current)
    assert current["HyruleField_ArriveEntrance"] is True
    assert current["HyruleField_ChangeENV"] is False
    assert bool(current.get("rebuilt_environment", False)) is environment
    assert current["HrlField_HasEnteredFirstTime_Adult"] is adult_hold
    assert current["world_time"] == 322
