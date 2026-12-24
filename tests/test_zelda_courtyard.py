"""Check delivery, escort and source-once behavior at the real caller boundary."""

import copy
from dataclasses import replace
from types import SimpleNamespace

import pytest
from test_scene_handoff import run, state

from clawshot.__main__ import main
from clawshot.app.schema import schema, validate
from clawshot.census.gifts import Gift
from clawshot.formats import byml, evfl
from clawshot.generate import Settings
from clawshot.patch import keys, progressive_gift, scene_handoff
from clawshot.patch import zelda_courtyard as courtyard
from clawshot.patch.plan import PatchError


def execute(charts, rows, flow, entry_name, current):
    """Execute caller/control effects; native pouch semantics use the existing data oracle."""
    chart = charts[flow]
    entry = chart.entry_point(entry_name)
    index = entry.main_event
    trace = []
    while index != evfl.NONE:
        assert len(trace) < 300, trace
        event = chart.events[index]
        trace.append((flow, event.name))
        if isinstance(event, evfl.SubFlowEvent):
            assert index in entry.sub_flow_events, (flow, entry_name, event)
            trace += execute(charts, rows, event.flowchart or flow, event.entry_point, current)
            index = event.next
            continue
        actor = chart.actors[event.actor]
        params = event.params or {}
        if isinstance(event, evfl.SwitchEvent):
            operation = actor.queries[event.query]
            if operation == "EventQueryHavePlayedEvent":
                answer = current.get("HavePlayedEvent." + params["EventName"], False)
            elif operation == "EventQueryIsGameDataBool":
                answer = current.get(params["GameDataName"], False)
            elif operation == "EventQueryIsGameDataBoolExp":
                name = params["GameDataName"]
                if name.startswith("DoorOfTime_IsAfter_"):
                    steps = [
                        "NotReady",
                        "Ready",
                        "Step01",
                        "Step02",
                        "Step2_1",
                        "Srep2_1_1",
                        "Step2_2",
                        "Step03",
                        "Step04",
                        "Step05",
                        "Step06",
                        "Complete",
                    ]
                    target = name.removeprefix("DoorOfTime_IsAfter_").removesuffix("_Exp")
                    answer = steps.index(current.get("Step_DoorOfTime", "NotReady")) > steps.index(target)
                else:
                    answer = current.get(name, False)
            else:
                raise AssertionError((operation, params))
            index = dict(event.cases).get(0 if answer else 1, evfl.NONE)
            continue
        operation = actor.actions[event.action]
        if operation == "EventTransition":
            target = params["EventName"]
            assert target == courtyard.FLOW, (target, trace)
            calls, transitions = run(charts, rows, courtyard.FLOW, "Courtyard", current, data_only=True)
            assert not transitions, transitions
            trace += calls
        elif operation == "EventTriggerSetGameDataBool":
            current[params["GameDataName"]] = params["Value"]
        elif operation == "EventTriggerSetHaveTalked":
            current["HaveTalked." + actor.name] = params["value"]
        elif operation == "EventPlayerWarpToTargetPosAndRot":
            current["position"] = params["Position"]
        elif operation == "EventExecuteProgressChallengeStep":
            current["Step_" + params["ChallengeName"]] = params["StepName"]
        elif operation == "EventTriggerSetGameDataInt":
            current[params["GameDataName"]] = params["Value"]
        elif operation == "EventReserveBancChange":
            current["transfer"] = params
        elif operation == "Event_RebuildConditionEnvTimePalette":
            current["rebuilt_environment"] = True
        elif operation in {
            "EventCloseMessageDialog",
            "EventTriggerParticipateEvent",
            "EventWait",
            "EventTriggerShowChallengeProgressUI",
        }:
            pass
        else:
            raise AssertionError((operation, params, trace))
        index = event.next
    return trace


@pytest.fixture
def compiled(tmp_path, monkeypatch):
    game = evfl.Actor("GameDataActor", actions=["EventTriggerSetGameDataBool"], queries=["EventQueryIsGameDataBool"])
    player = evfl.Actor("Player_Event", actions=["EventTriggerParticipateEvent", "SyntheticMovieWait"])
    challenge = evfl.Actor("ChallengeSystemActor", actions=["EventExecuteProgressChallengeStep"])
    system = evfl.Actor("EventSystemActor", actions=["EventTransition"])
    castle = evfl.Flowchart(
        "Goto_HyruleCastle",
        [copy.deepcopy(a) for a in [game, player, challenge, system]]
        + [evfl.Actor("Npc_Hylia_Zelda_Child", actions=["EventTriggerSetHaveTalked"])],
        [
            evfl.ActionEvent("Event157", 1, 1),
            evfl.ActionEvent("Event138", 1, 0),
            evfl.ActionEvent("Event53", 4, 0, params={"value": True, "IsReflectWhenSleep": True}),
            evfl.ActionEvent("Event30", 2, 0, 4, {"ChallengeName": "Goto_HyruleCastle", "StepName": "Complete"}),
            evfl.ActionEvent("Event32", 2, 0, params={"ChallengeName": "DoorOfTime", "StepName": "Step01"}),
        ],
        [evfl.EntryPoint(courtyard.ENTRY, 0), evfl.EntryPoint("Other", 0)],
    )
    door = evfl.Flowchart(
        "DoorOfTime",
        [copy.deepcopy(a) for a in [game, player, challenge, system]]
        + [evfl.Actor("GameSystemActor", actions=["EventCloseMessageDialog", "EventReserveBancChange"])],
        [
            evfl.ActionEvent("Event65", 1, 0, 1),
            evfl.ActionEvent("Event10", 3, 0, 2, {"EventName": "Dm_HrlField_0020"}),
            evfl.ActionEvent("Event91", 4, 0, 3),
            evfl.ActionEvent("Event7", 2, 0, 4, {"ChallengeName": "DoorOfTime", "StepName": "Step02"}),
            evfl.ActionEvent(
                "Event62", 2, 0, params={"ChallengeName": "Get_StoneOfFire", "StepName": "KakarikoVillageNpc"}
            ),
            evfl.ActionEvent(
                "Event124",
                4,
                1,
                params={
                    "NextBanc": "HyruleField_Child",
                    "BootEventName": "HyruleField_DoorOfTime_SendOff",
                    "NextStartPos": "DoorOfTime_MeetImpa_EndPos",
                    "FadePattern": 0,
                },
            ),
        ],
        [evfl.EntryPoint("DoorOfTime_SendOff", 0)],
    )
    letter = evfl.Flowchart(
        "Dm_HrlCastle_0050",
        [],
        [
            evfl.SubFlowEvent(
                "Event59", "Dm_SY_GetInEvent", "GetInEvent_Zeldaletter", params={"ActorName": "Item_ZeldaLetter"}
            )
        ],
    )
    impa = evfl.Flowchart(
        "Dm_MelodyGet_Zelda",
        [evfl.Actor("GameSystemActor", actions=["EventTriggerZeldaNotesSimpleAddNPCTalkCount"])],
        [
            evfl.SubFlowEvent("Event111", keys.POUCH, "GetPouchContentByActorName", 1, {"ActorName": "Item_Boomerang"}),
            evfl.ActionEvent("Event188", 0, 0, params={"Frame": 2}),
        ],
    )
    field = evfl.Flowchart(
        "Dm_HrlField_0020",
        [evfl.Actor("Player_Event", actions=["EventPlayerWarpToTargetPosAndRot"])],
        [evfl.ActionEvent("Event2", 0, 0, params={"Position": evfl.FloatArray((3.0, 5.0, 7.0)), "YAngle": 0.0})],
    )
    pouch = evfl.Flowchart(
        keys.POUCH,
        [copy.deepcopy(game), evfl.Actor("PouchSystemActor", actions=["EventTriggerAddOrRemovePouchContent"])],
        [evfl.ActionEvent("Add", 1, 0, params={"Actor": evfl.Argument("ActorName"), "Num": 1})],
        [evfl.EntryPoint("GetPouchContentByActorName", 0)],
    )
    healing = evfl.Flowchart(
        "Dm_SY_Get",
        [evfl.Actor("PouchSystemActor", queries=["EventQueryIsHeartPiece"])],
        [evfl.SwitchEvent("Heart", 0, 0, [], {"ActorName": evfl.Argument("ActorName")})],
        [evfl.EntryPoint("CheckHeart", 0)],
    )
    originals = {
        chart.name: evfl.EventFlowFile(chart.name, flowchart=chart)
        for chart in [castle, door, letter, impa, field, pouch, healing]
    }
    for name, document in originals.items():
        path = tmp_path / keys.flow_path(name)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(evfl.write(document))
    registries = {
        keys.SETTINGS: [
            {"__RowId": scene_handoff.DONOR, "EventSettingComponentList": "SyntheticOrdinaryEvent"},
            {
                "__RowId": courtyard.REQUEST,
                "FlowchartFileName": "Work/Event/EventFlow/Goto_HyruleCastle.evfc",
                "EntryPointName": courtyard.ENTRY,
            },
        ],
        keys.ANALYZED: [
            {"__RowId": scene_handoff.DONOR},
            {"__RowId": courtyard.REQUEST, "ChildEventList": ["SyntheticUnrelatedChild"]},
        ],
    }
    for path, rows in registries.items():
        target = tmp_path / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(byml.dump(byml.Document(rows)))
    monkeypatch.setattr(
        courtyard.zsdic.Dictionaries, "from_romfs", lambda _: SimpleNamespace(decompress=lambda p, data: data)
    )

    def build(prior=()):
        result = courtyard.build(tmp_path, prior_changes=prior)
        charts = {}
        for name in originals:
            path = keys.flow_path(name)
            data = (tmp_path / path).read_bytes()
            for step in (*prior, result.changes):
                if path in step:
                    data = step[path](data)
            charts[name] = evfl.read(data).flowchart
        charts[courtyard.FLOW] = evfl.read(result.new_files[courtyard.PATH].data).flowchart
        return result, charts

    return tmp_path, originals, registries, build


@pytest.mark.parametrize("fairy,time", [(0, 0), (1, 0), (0, 1), (1, 1)])
def test_arrival_gives_both_checks_then_native_escort_and_short_boot_once(compiled, fairy, time):
    _, _, _, build = compiled
    _, charts = build()
    current = state(child=True, fairy=fairy, time=time)
    current["world_time"] = 917
    execute(charts, {}, "Goto_HyruleCastle", courtyard.ENTRY, current)
    assert current["stock"] == {
        "Item_Ocarina_Fairy": fairy,
        "Item_Ocarina_Time": time,
        "Item_ZeldaLetter": 1,
        "Item_Boomerang": 1,
    }
    assert not current.get("IsGet.Item_Melody_ZeldaLullaby", False), current
    assert current["Step_Goto_HyruleCastle"] == "Complete"
    assert current["Step_DoorOfTime"] == "Step01"
    assert current["HaveTalked.Npc_Hylia_Zelda_Child"] is True
    assert current["transfer"]["BootEventName"] == "HyruleField_DoorOfTime_SendOff"
    assert not current.get(courtyard.SENDOFF, False), "send-off must not commit before Field arrival"
    execute(charts, {}, "DoorOfTime", "DoorOfTime_SendOff", current)
    assert current["position"] == pytest.approx([3.0, 5.0, 7.0])
    assert current[courtyard.SENDOFF] is True
    assert current["Step_DoorOfTime"] == "Step02"
    assert current["Step_Get_StoneOfFire"] == "KakarikoVillageNpc"
    assert current["world_time"] == 917
    restored = copy.deepcopy(current)
    execute(charts, {}, "Goto_HyruleCastle", courtyard.ENTRY, restored)
    assert restored == current, "a completed source must not regrant or rewind the Door"


@pytest.mark.parametrize("done", ["Dm_HrlCastle_0050", "Dm_MelodyGet_Zelda"])
def test_partial_source_retry_does_not_duplicate_the_completed_check(compiled, done):
    _, _, _, build = compiled
    _, charts = build()
    current = state(child=True)
    current["HavePlayedEvent." + done] = True
    execute(charts, {}, "Goto_HyruleCastle", courtyard.ENTRY, current)
    expected = "Item_Boomerang" if done == "Dm_HrlCastle_0050" else "Item_ZeldaLetter"
    assert [actor for actor, _, _ in current["grants"]] == [expected]
    assert current["HavePlayedEvent.Dm_HrlCastle_0050"] is True
    assert current["HavePlayedEvent.Dm_MelodyGet_Zelda"] is True


def test_builder_uses_effective_reward_and_heals_a_heart_piece_only_once(compiled):
    _, _, _, build = compiled

    def moved(raw):
        doc = evfl.read(raw)
        doc.flowchart.events[0].params["ActorName"] = "Obj_Heart_Piece"
        return evfl.write(doc)

    _, charts = build(({keys.flow_path("Dm_MelodyGet_Zelda"): moved},))
    current = state(child=True)
    current.update(life=1, max_life=4)
    execute(charts, {}, "Goto_HyruleCastle", courtyard.ENTRY, current)
    assert current["stock"]["Obj_Heart_Piece"] == 1
    assert current["life"] == 4
    current["life"] = 1
    execute(charts, {}, "Goto_HyruleCastle", courtyard.ENTRY, current)
    assert current["stock"]["Obj_Heart_Piece"] == 1
    assert current["life"] == 1


@pytest.mark.parametrize("fairy", [0, 1])
def test_skipped_impa_picks_the_next_tier_even_with_an_instrument(compiled, fairy):
    _, _, _, build = compiled
    flow = "Dm_MelodyGet_Zelda"

    def moved(raw):
        doc = evfl.read(raw)
        chart = doc.flowchart
        chart.events[0].params["ActorName"] = "Item_Scale_Silver"
        gift = Gift(
            f"{flow}/Event111",
            "song",
            flow,
            "",
            (),
            "Event111",
            "GetPouchContent:GetPouchContentByActorName",
            "ActorName",
            "Item_Scale_Silver",
            "",
        )
        progressive_gift.patch(chart, flow, {gift: "Progressive Scale"})
        return evfl.write(doc)

    _, charts = build(({keys.flow_path(flow): moved},))
    current = state(child=True, fairy=fairy)
    current["IsGet.Item_Scale_Silver"] = True
    for _ in range(2):
        execute(charts, {}, "Goto_HyruleCastle", courtyard.ENTRY, current)
    assert current["stock"]["Item_Scale_Gold"] == 1
    assert "Item_Scale_Silver" not in current["stock"]
    assert current["stock"]["Item_ZeldaLetter"] == 1


def test_only_arrival_entry_sendoff_transition_and_declared_registry_change(compiled):
    root, originals, registries, build = compiled
    result, charts = build()
    castle = charts["Goto_HyruleCastle"]
    assert castle.events[: len(originals[castle.name].flowchart.events)] == originals[castle.name].flowchart.events
    assert castle.entry_point("Other") == originals[castle.name].flowchart.entry_point("Other")
    door = charts["DoorOfTime"]
    for before, after in zip(originals[door.name].flowchart.events, door.events, strict=False):
        if before.name != "Event10":
            assert before == after
    for path, rows in registries.items():
        changed = byml.read(result.changes[path]((root / path).read_bytes()))
        for row in rows:
            actual = next(r for r in changed if r["__RowId"] == row["__RowId"])
            if path != keys.ANALYZED or row["__RowId"] != courtyard.REQUEST:
                assert actual == row
        if path == keys.ANALYZED:
            assert next(r for r in changed if r["__RowId"] == courtyard.REQUEST)["ChildEventList"] == [
                courtyard.FLOW,
                "SyntheticUnrelatedChild",
            ]


def test_changed_native_boundary_is_refused_with_payload(compiled):
    _, _, _, build = compiled

    def changed(raw):
        doc = evfl.read(raw)
        doc.flowchart.entry_point(courtyard.ENTRY).main_event = 1
        return evfl.write(doc)

    with pytest.raises(PatchError, match="arrival boundary changed"):
        build(({keys.flow_path("Goto_HyruleCastle"): changed},))


@pytest.mark.parametrize("bad", [None, 0, 1, "false", [], {}])
def test_courtyard_option_rejects_non_boolean_inputs(bad):
    with pytest.raises(ValueError, match="skip_zelda_courtyard must be a boolean"):
        Settings(skip_zelda_courtyard=bad)


def test_option_is_default_off_and_explicit_cli_disable_restores_old_recipe(capsys):
    assert "skip_zelda_courtyard" not in Settings().as_dict()
    assert Settings().to_string() == "CS1"
    assert main(["--skip-zelda-courtyard", "--print-settings"]) == 0
    text = capsys.readouterr().out.strip()
    enabled = Settings.from_string(text)
    assert enabled.skip_zelda_courtyard is True
    assert validate({"skip_zelda_courtyard": True}) == enabled
    assert main(["--settings", text, "--no-skip-zelda-courtyard", "--print-settings"]) == 0
    assert capsys.readouterr().out.strip() == "CS1"
    row = next(row for row in schema() if row["key"] == "skip_zelda_courtyard")
    assert row["default"] is False
    assert replace(enabled, skip_zelda_courtyard=False) == Settings()
