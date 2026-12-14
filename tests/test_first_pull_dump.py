"""Supported-dump execution and native-state boundaries; not a gameplay proof."""

import copy

import pytest
from first_pull_flow import PullRun
from test_child_sword import EQUIPPED, KOKIRI, MASTER
from test_event_registration import World, dump_events
from test_first_pull import materialize

from clawshot.formats import byml, evfl, zsdic
from clawshot.generate.rewards import catalog
from clawshot.patch import door, equipment, first_pull, keys, master_sword, rewards, scene_handoff

pytestmark = pytest.mark.dump


@pytest.fixture(scope="module")
def resources(romfs):
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    paths = [keys.flow_path(name) for name in (*first_pull.SOURCES, "GetPouchContent", "ReplaceEquipmentForEraChange")]
    paths += [keys.SETTINGS, keys.ANALYZED]
    return {path: dictionaries.decompress(path, (romfs / path).read_bytes()) for path in paths}


def prior_changes(sword, reward, *, mode="closed", pedestal="Item_Boomerang"):
    slot = catalog()["slots"]["ToT Reward from Rauru"]
    prior = [door.changes({}, mode=mode), equipment.changes()]
    if sword:
        prior.append(
            {master_sword.DOOR: master_sword.pedestal_transform(pedestal), equipment.FLOW: master_sword.era_transform}
        )
    prior.append({keys.flow_path(slot["flow"]): rewards.transform(slot, reward)})
    return prior


def effective(resources, changes):
    result = dict(resources)
    for step in changes:
        for path in result.keys() & step.keys():
            result[path] = step[path](result[path])
    return result


@pytest.mark.parametrize("sword", [False, True])
@pytest.mark.parametrize("reward", ["Item_Medal_Light", "Item_Stone_Water"])
@pytest.mark.parametrize("mode", ["closed", "song_only", "open"])
def test_native_first_pull_keeps_both_sources_and_all_three_arrivals(romfs, resources, sword, reward, mode):
    prior = prior_changes(sword, reward, mode=mode)
    compiled = first_pull.build(romfs, prior_changes=prior)
    charts, rows = materialize(effective(resources, prior), compiled)
    for visibility in ("immediate", "buffered"):
        played = PullRun(charts, rows, visibility=visibility).first()
        state = played.state
        assert played.maps == [
            ("SageRoom", True, "SageRoom_MeetGanondorf"),
            ("SageRoom", False, "SageRoom_MeetRauru"),
            ("Market_Adult", False, "Market_Adult_AllSage_Start"),
        ]
        assert state["stock"] == {
            KOKIRI: 1,
            MASTER: int(not sword),
            **({"Item_Boomerang": 1} if sword else {}),
            reward: 1,
        }, (played.effects, state)
        assert state[EQUIPPED] == ("" if sword else MASTER)
        assert state["Sequence_IsChildhood"] is False
        assert all(state["HavePlayedEvent." + movie] for movie in first_pull.HISTORIES)
        assert state["HrlField_HasEnteredFirstTime_Adult"]
        assert state["Market_Child_Firsttime_GotoAdult"] and state["HavePlayedEvent.NaviHint_Shield_Hylian"]
        assert {name: state["Step_" + name] for name in ("DoorOfTime", "SageOfLight", "AllSage", "SageOfForest")} == {
            "DoorOfTime": "Complete",
            "SageOfLight": "Complete",
            "AllSage": "Step01",
            "SageOfForest": "Step01",
        }
        assert state["talk_count"] == 2 and state["life"] == state["max_life"] and state["mp_full"]
        assert played.visible and state["bgm"] == "gameplay" and state["world_time"] == 21
        assert "IsGet.Item_Melody_LightPrelude" not in state
        before = dict(state["stock"])
        state["Sequence_IsChildhood"] = True
        played.execute("DoorOfTime", "DoorOfTime_Draw")
        assert played.transitions[-1] == "Market_Child_Field_ChildToAdult"
        assert state["stock"] == before, ("Repeated first-pull reward", state)


@pytest.mark.parametrize(
    "pedestal,bag", [("Item_DekuStickBundle_Small", "Item_StickBag_Small"), ("TBox_DekuNutBundle", "Item_NutBag_Small")]
)
def test_silent_ammo_pedestal_still_gets_its_container_before_adult(romfs, resources, pedestal, bag):
    prior = prior_changes(True, "Item_Medal_Light", pedestal=pedestal)
    charts, rows = materialize(effective(resources, prior), first_pull.build(romfs, prior_changes=prior))
    played = PullRun(charts, rows).first()
    assert played.state["stock"][bag] == 1 and played.state["stock"][pedestal] == 1
    assert played.state["stock"][MASTER] == 0 and played.state[EQUIPPED] == ""


def test_all_nine_effective_rauru_rewards_keep_the_matching_notes_target(romfs, resources):
    for slot in catalog()["slots"].values():
        reward = slot["actor"]
        prior = prior_changes(False, reward)
        charts, rows = materialize(effective(resources, prior), first_pull.build(romfs, prior_changes=prior))
        played = PullRun(charts, rows).first()
        assert played.state["stock"][reward] == 1, (reward, played.state)
        notes = [p["TargetID"] for op, p in played.effects if op == "EventTriggerZeldaNotesRequestSendDailyScreenShot"]
        assert notes == [MASTER, reward], (reward, notes)


def test_native_ordinary_registration_and_later_prelude_are_preserved(romfs, resources):
    # Include the existing Saria/zero-instrument compiler: both writers edit the callers/tables.
    prior = prior_changes(True, "Item_Stone_Water")
    existing = scene_handoff.build(romfs, skip_saria_farewell=True, prior_changes=prior)
    prior.append(existing.changes)
    compiled = first_pull.build(romfs, prior_changes=prior)
    original, _ = dump_events(romfs)
    patched = copy.deepcopy(original)
    full = effective(resources, prior)
    charts, rows = materialize(full, compiled)
    patched.charts.update(charts)
    patched.settings = rows
    patched.analyzed = byml.load(compiled.changes[keys.ANALYZED](full[keys.ANALYZED])).root
    patched.charts[scene_handoff.FLOW] = evfl.read(existing.new_files[scene_handoff.FLOW_PATH].data).flowchart
    # Pre-existing handoff changes include other lesson callers; compare this writer against that effective base.
    baseline = World(
        copy.deepcopy(patched.charts), byml.load(full[keys.SETTINGS]).root, byml.load(full[keys.ANALYZED]).root
    )
    for name in ("DoorOfTime", "AllSage"):
        baseline.charts[name] = evfl.read(full[keys.flow_path(name)]).flowchart
    del baseline.charts[first_pull.FLOW]
    assert patched.gaps() - baseline.gaps() == set()
    before = baseline.charts["AllSage"]
    after = patched.charts["AllSage"]
    assert scene_handoff._entry_reachable(
        before, "Market_Adult_Field_GetLightPrelude"
    ) == scene_handoff._entry_reachable(after, "Market_Adult_Field_GetLightPrelude")
    assert [after.events[i] for i in scene_handoff._entry_reachable(after, "Market_Adult_Field_GetLightPrelude")] == [
        before.events[i] for i in scene_handoff._entry_reachable(before, "Market_Adult_Field_GetLightPrelude")
    ]
    admitted = {r["__RowId"]: r for r in rows if r["__RowId"].startswith(first_pull.FLOW + "_")}
    assert all(
        not r.get("MovieFileName") and not r.get("TimelineFileName") and not any(r["ExtraResources"].values())
        for r in admitted.values()
    )


def test_native_final_temple_position_survives_the_short_handoffs(romfs, resources):
    result = first_pull.build(romfs)
    assert set(result.changes) == {
        keys.flow_path("DoorOfTime"),
        keys.flow_path("AllSage"),
        keys.SETTINGS,
        keys.ANALYZED,
    }
    charts, rows = materialize(resources, result)
    played = PullRun(charts, rows).first()
    assert played.state["position"] == evfl.FloatArray((132.97999572753906, 105.68000030517578, -34.04999923706055))
