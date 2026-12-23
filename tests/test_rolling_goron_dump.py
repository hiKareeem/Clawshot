"""The patched arrival and unmodified native requests must agree on which visit is due."""

import pytest
from test_door_stage import evaluate, indexed
from test_rolling_goron import CAMERA, CARD, FLOW, INIT, QUEST, SCENE, TRAIL, route

from clawshot.formats import byml, evfl, rstb, zsdic
from clawshot.patch import keys, rolling_goron
from clawshot.patch.gamedata import GAME_DATA_LIST
from clawshot.patch.plan import Plan
from clawshot.patch.write import write
from clawshot.save import key

pytestmark = pytest.mark.dump


def test_native_first_visit_preserves_other_entries_and_sizes(romfs, tmp_path):
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    output = tmp_path / "mod"
    written = write(Plan([], [], []), romfs, output, extra_changes=(rolling_goron.changes(),))
    path = keys.flow_path(FLOW)
    assert {file.path for file in written} == {path, keys.ANALYZED, rstb.TABLE_PATH}

    def raw(name, root=romfs):
        return dictionaries.decompress(name, (root / name).read_bytes())

    mod = output / "romfs"
    native = evfl.read(raw(path)).flowchart
    edited = evfl.read(raw(path, mod)).flowchart
    assert native.actors == edited.actors
    assert edited.events[: len(native.events)] == native.events
    assert [entry for entry in edited.entry_points if entry.name != INIT] == [
        entry for entry in native.entry_points if entry.name != INIT
    ]
    child_visit = ["EventTriggerParticipateEvent", CARD, QUEST]
    for seen in (True, False):
        assert route(edited, child=True, seen=seen) == route(native, child=True, seen=seen) == child_visit
        assert route(edited, child=False, seen=seen) == ["EventTriggerParticipateEvent", CAMERA if seen else SCENE]
    ordinary = edited.entry_point(TRAIL).main_event
    assert ordinary in edited.entry_point(INIT).sub_flow_events
    assert edited.events[ordinary].entry_point == CAMERA
    rows = byml.read(raw(keys.ANALYZED))
    intro = next(row for row in rows if row["__RowId"] == INIT)
    assert intro["ChildEventList"] == [CARD]
    intro["ChildEventList"].append(SCENE)
    assert byml.same(rows, byml.read(raw(keys.ANALYZED, mod)))
    table = rstb.read(raw(rstb.TABLE_PATH))
    for name in (path, keys.ANALYZED):
        table.set(name, max(table.get(name), rstb.required_size(name, len(raw(name, mod)))))
    assert table == rstb.read(raw(rstb.TABLE_PATH, mod))


def test_trail_and_both_woods_roads_keep_their_native_requests(romfs):
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)

    def raw(name):
        return dictionaries.decompress(name, (romfs / name).read_bytes())

    def request(area, age, name):
        path = f"Banc/{area}/{area}_{age}_Static.bcett.byml.zs"
        (actor,) = [
            a
            for a in byml.read(raw(path))["Actors"]
            if a.get("Name") == name and "NextEventName" in a.get("Dynamic", {})
        ]
        return actor["Dynamic"]

    path = keys.flow_path(FLOW)
    edited = evfl.read(rolling_goron.changes()[path](raw(path))).flowchart
    for age in ("Adult", "Child"):
        trail = request("DeathMountainTrail", age, "MountainTrail_GoronCitySide")
        assert (trail["InitEventFlag"], trail["InitEventName"]) == (f"HavePlayedEvent.{CARD}", INIT)
        assert (trail["AddEventFlag"], trail["AddEventName"]) == ("GoronCity_Adult_InitDemo", SCENE)
        assert trail["NextEventName"] == TRAIL
        for side, suffix in (("before", "_before"), ("after", "")):
            road = request("LostWood", age, f"LostWood_GoronCitySide_{side}")
            assert not {"InitEventFlag", "InitEventName"} & road.keys()
            assert road["AddEventFlag"] == "GoronCity_Adult_InitDemo_FromLostWood"
            assert road["AddEventName"] == "GoronCity_Arrive_FromLostWood"
            assert road["NextEventName"] == f"Dm_SY_BancChangeArrive_GoronCity_02{suffix}"
            for field in ("AddEventName", "NextEventName"):
                reachable = keys._reachable(edited, edited.entry_point(road[field]).main_event)
                assert not any(edited.events[i].name.startswith("ClawshotGoronCity") for i in reachable)
                if field == "AddEventName":
                    assert "Event32" in {edited.events[i].name for i in reachable}

    # Bolero can bypass the city until after Fire Temple. Native Add has no completion
    # condition: after the card on Trail, or via either Woods road with the wall open.
    rows = indexed(byml.read(raw(GAME_DATA_LIST)))
    gate = key("GoronCity_Adult_InitDemo")
    woods = key("GoronCity_Adult_InitDemo_FromLostWood")
    assert rows["BoolExp"][gate]["Values"] == [
        [0, key("Sequence_IsChildhood")],
        [5],
        [0, key(f"HavePlayedEvent.{SCENE}")],
        [5],
        [3],
    ]
    state = {
        "Sequence_IsChildhood": False,
        "Step_SageOfFire": "Complete",
        f"HavePlayedEvent.{SCENE}": False,
        f"HavePlayedEvent.{CARD}": False,
        "GoronCity_LostWood_WallCrack_Broke": True,
    }
    assert evaluate(rows, key("SageOfFire_IsCompleted_Exp"), state)
    assert route(edited, child=False, seen=False) == ["EventTriggerParticipateEvent", SCENE]
    assert evaluate(rows, woods, state)
    assert not evaluate(rows, woods, {**state, "GoronCity_LostWood_WallCrack_Broke": False})
    state[f"HavePlayedEvent.{CARD}"] = True
    assert evaluate(rows, gate, state)
    state[f"HavePlayedEvent.{SCENE}"] = True
    assert not evaluate(rows, gate, state) and not evaluate(rows, woods, state)

    sage = evfl.read(raw(keys.flow_path("SageOfFire"))).flowchart
    reachable = keys._reachable(sage, sage.entry_point(SCENE).main_event)
    nodes = {sage.events[i].name: sage.events[i] for i in reachable}
    assert nodes["Event329"].params == {"GameDataName": f"HavePlayedEvent.{SCENE}", "Index": -1, "Value": True}
    # Pin the native completed-quest guard, not an emulation of the engine's setter.
    # See plans/rounds/r32-rolling-goron.md for the independent native trace.
    step = nodes["Event4"]
    actor = sage.actors[step.actor]
    assert (actor.name, actor.actions[step.action]) == ("ChallengeSystemActor", "EventExecuteProgressChallengeStep")
    assert step.params["ChallengeName"] == "SageOfFire"
    assert step.params["StepName"] == "StopDaruniaJr"
    assert step.params["IsIgnoreCompletedChallenge"] is True
