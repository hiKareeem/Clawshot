"""Invented event resources exercise the real handoff compiler and serialized receipts."""

import copy
from dataclasses import replace

import pytest
from first_pull_flow import PullRun
from test_child_sword import EQUIPPED, MASTER
from test_master_sword import synthetic_era

from clawshot.__main__ import main
from clawshot.app import presets, settings_payload, validate
from clawshot.formats import byml, evfl, rstb, zsdic
from clawshot.generate import Settings
from clawshot.patch import equipment, first_pull, keys
from clawshot.patch.plan import PatchError, Plan
from clawshot.patch.write import write


class Chart:
    def __init__(self, name):
        self.chart = evfl.Flowchart(name)

    def action(self, name, actor, operation, params=None):
        ai, oi = self.operation(actor, operation)
        self.chart.events.append(evfl.ActionEvent(name, ai, oi, params=params))

    def operation(self, actor, operation, *, query=False):
        matches = [i for i, row in enumerate(self.chart.actors) if row.name == actor]
        if not matches:
            self.chart.actors.append(evfl.Actor(actor))
            matches = [len(self.chart.actors) - 1]
        return matches[0], keys._operation(self.chart, actor, "queries" if query else "actions", operation)[1]

    def call(self, name, flow, entry, params=None):
        self.chart.events.append(evfl.SubFlowEvent(name, flow, entry, params=params))

    def entry(self, name, *nodes):
        indices = {e.name: i for i, e in enumerate(self.chart.events)}
        for before, after in zip(nodes, nodes[1:], strict=False):
            self.chart.events[indices[before]].next = indices[after]
        self.chart.entry_points.append(
            evfl.EntryPoint(
                name,
                indices[nodes[0]],
                [indices[n] for n in nodes if isinstance(self.chart.events[indices[n]], evfl.SubFlowEvent)],
            )
        )


def synthetic():
    docs = {name: Chart(name) for name in first_pull.SOURCES}
    door, sage = docs["DoorOfTime"], docs["AllSage"]
    for name, movie in [
        ("Event99", first_pull.HISTORIES[0]),
        ("Event94", first_pull.HISTORIES[1]),
        ("Event95", first_pull.HISTORIES[2]),
        ("Event101", first_pull.HISTORIES[3]),
    ]:
        door.action(name, "EventSystemActor", "EventTransition", {"EventName": movie})
    for name, bank, boot in [
        ("LeaveChild", "SageRoom", "SageRoom_MeetGanondorf"),
        ("BecomeAdult", "SageRoom", "SageRoom_MeetRauru"),
        ("LeaveRauru", "Market_Adult", "Market_Adult_AllSage_Start"),
    ]:
        door.action(name, "GameSystemActor", "EventReserveBancChange", {"NextBanc": bank, "BootEventName": boot})
    door.action(
        "Pedestal",
        "PouchSystemActor",
        "EventTriggerAddOrRemovePouchContent",
        {"Actor": MASTER, "Num": 1, "IsGetEvent": False, "IsEquipDIrect": True},
    )
    door.call("Era", "ReplaceEquipmentForEraChange", "ReplaceEquipmentForEraChange")
    door.action(
        "Adult",
        "GameDataActor",
        "EventTriggerSetGameDataBool",
        {"GameDataName": "Sequence_IsChildhood", "Value": False},
    )
    door.action("Event105", "UISystemActor", "EventEventFadeIn")
    door.action("Heal", "Player_Event", "EventTriggerHealLifeMax")
    door.action("Magic", "Player_Event", "EventTriggerPlayerHealMPMax")
    door.action(
        "Complete",
        "ChallengeSystemActor",
        "EventExecuteProgressChallengeStep",
        {"ChallengeName": "DoorOfTime", "StepName": "Complete"},
    )
    door.action("Repeat", "EventSystemActor", "EventTransition", {"EventName": "Market_Child_Field_ChildToAdult"})
    door.entry("First", "Event99", "LeaveChild")
    door.entry("SageRoom_MeetGanondorf", "Event94", "Pedestal", "Era", "Adult", "BecomeAdult")
    door.entry("SageRoom_MeetRauru", "Event95", "Event101", "LeaveRauru", "Heal", "Magic", "Complete")
    ai, qi = door.operation("GameDataActor", "EventQueryHavePlayedEvent", query=True)
    at = {e.name: i for i, e in enumerate(door.chart.events)}
    door.chart.events.append(
        evfl.SwitchEvent("Draw", ai, qi, [(0, at["Repeat"]), (1, at["Event99"])], {"EventName": "Dm_TimeTemple_0040"})
    )
    door.entry("DoorOfTime_Draw", "Draw")
    for name, movie in [("Event9", first_pull.HISTORIES[4]), ("Event0", first_pull.HISTORIES[5])]:
        sage.action(name, "EventSystemActor", "EventTransition", {"EventName": movie})
    for name, flag in [
        ("FirstAdult", "Market_Child_Firsttime_GotoAdult"),
        ("ShieldHint", "HavePlayedEvent.NaviHint_Shield_Hylian"),
    ]:
        sage.action(name, "GameDataActor", "EventTriggerSetGameDataBool", {"GameDataName": flag, "Value": True})
    sage.action("Warp", "Player_Event", "EventPlayerWarpToTargetPosAndRot", {"Position": evfl.FloatArray((9, 8, 7))})
    for name, challenge, step in [
        ("Light", "SageOfLight", "Complete"),
        ("Sages", "AllSage", "Step01"),
        ("Forest", "SageOfForest", "Step01"),
    ]:
        sage.action(
            name,
            "ChallengeSystemActor",
            "EventExecuteProgressChallengeStep",
            {"ChallengeName": challenge, "StepName": step},
        )
    sage.entry(
        "Market_Adult_AllSage_Start", "Event9", "Event0", "Warp", "FirstAdult", "ShieldHint", "Light", "Sages", "Forest"
    )
    pull = docs["Dm_TimeTemple_0030"]
    pull.action("Event135", "SoundSystemActor", "EventTriggerStopInGameBgm")
    pull.action(
        "Event209",
        "GameSystemActor",
        "EventTriggerZeldaNotesRequestSendDailyScreenShot",
        {"TargetID": MASTER, "Frame": 678},
    )
    rauru = docs["Dm_SageRoom_0005"]
    rauru.call("Event48", keys.POUCH, "GetPouchContentByActorName", {"ActorName": "Item_Medal_Light"})
    rauru.action(
        "Event432",
        "GameSystemActor",
        "EventTriggerZeldaNotesRequestSendDailyScreenShot",
        {"TargetID": "Item_Medal_Light", "Frame": 529},
    )
    rauru.action("Event433", "GameSystemActor", "EventTriggerZeldaNotesSimpleAddNPCTalkCount", {"Frame": 0})
    arrival = docs["Dm_TimeTemple_0055"]
    arrival.action(
        "Event252",
        "GameDataActor",
        "EventTriggerSetGameDataBool",
        {"GameDataName": "HrlField_HasEnteredFirstTime_Adult", "Value": True},
    )
    arrival.action("Event137", "GameSystemActor", "EventTriggerZeldaNotesSimpleAddNPCTalkCount", {"Frame": 0})
    arrival.action("Event55", "SoundSystemActor", "EventTriggerStartInGameBgm", {"ResumeDelay": 1})
    pouch = Chart(keys.POUCH)
    pouch.action(
        "Receive",
        "PouchSystemActor",
        "EventTriggerAddOrRemovePouchContent",
        {"Actor": evfl.Argument("ActorName"), "Num": 1},
    )
    pouch.entry("GetPouchContentByActorName", "Receive")
    docs[keys.POUCH] = pouch
    resources = {keys.flow_path(n): evfl.write(evfl.EventFlowFile(n, doc.chart)) for n, doc in docs.items()}
    rows = [
        {
            "__RowId": first_pull.DONOR,
            "EntryPointName": first_pull.DONOR,
            "FlowchartFileName": "Work/Event/EventFlow/Unrelated.evfc",
            "ExtraResources": {"EventAS": []},
        }
    ]
    for n in ("DoorOfTime", "AllSage"):
        rows.extend(
            {"__RowId": e.name, "FlowchartFileName": f"Work/Event/EventFlow/{n}.evfc", "EntryPointName": e.name}
            for e in docs[n].chart.entry_points
        )
    for path in (keys.SETTINGS, keys.ANALYZED):
        resources[path] = byml.dump(byml.Document(copy.deepcopy(rows)))
    resources[equipment.FLOW] = equipment.transform(synthetic_era())
    return resources


@pytest.fixture
def inputs(tmp_path, monkeypatch):
    resources = synthetic()
    for path, content in resources.items():
        target = tmp_path / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)

    class Plain:
        def decompress(self, path, content):
            return content

    monkeypatch.setattr(first_pull.zsdic.Dictionaries, "from_romfs", lambda root: Plain())
    return tmp_path, resources


def materialize(resources, result):
    output = {path: result.changes[path](data) if path in result.changes else data for path, data in resources.items()}
    output.update({path: file.data for path, file in result.new_files.items()})
    charts = {
        evfl.read(data).name: evfl.read(data).flowchart for path, data in output.items() if path.endswith(".bfevfl.zs")
    }
    return charts, byml.load(output[keys.SETTINGS]).root


@pytest.mark.parametrize("moved", [False, True])
@pytest.mark.parametrize("visibility", ["immediate", "buffered"])
def test_serialized_skip_keeps_grants_story_maps_and_no_prelude(inputs, moved, visibility):
    root, resources = inputs
    prior = {}
    if moved:

        def reward(data):
            doc = evfl.read(data)
            for event in doc.flowchart.events:
                if event.name == "Event48":
                    event.params["ActorName"] = "Item_Stone_Water"
                if event.name == "Event432":
                    event.params["TargetID"] = "Item_Stone_Water"
            return evfl.write(doc)

        path = keys.flow_path("Dm_SageRoom_0005")
        prior[path] = reward
    result = first_pull.build(root, prior_changes=[prior])
    effective = {p: prior[p](data) if p in prior else data for p, data in resources.items()}
    charts, rows = materialize(effective, result)
    played = PullRun(charts, rows, visibility=visibility).first()
    assert played.maps == [
        ("SageRoom", True, "SageRoom_MeetGanondorf"),
        ("SageRoom", False, "SageRoom_MeetRauru"),
        ("Market_Adult", False, "Market_Adult_AllSage_Start"),
    ]
    expected = "Item_Stone_Water" if moved else "Item_Medal_Light"
    assert played.state["stock"] == {"Weapon_Sword_Kokiri": 1, MASTER: 1, expected: 1}
    assert played.state[EQUIPPED] == MASTER
    assert all(played.state["HavePlayedEvent." + n] for n in first_pull.HISTORIES)
    assert {
        k: played.state[k] for k in ["Step_DoorOfTime", "Step_SageOfLight", "Step_AllSage", "Step_SageOfForest"]
    } == {
        "Step_DoorOfTime": "Complete",
        "Step_SageOfLight": "Complete",
        "Step_AllSage": "Step01",
        "Step_SageOfForest": "Step01",
    }
    assert played.state["talk_count"] == 2
    assert played.state["world_time"] == 21
    assert played.state["life"] == 12 and played.state["mp_full"]
    assert played.visible and played.state["bgm"] == "gameplay"
    assert "HavePlayedEvent.Dm_MelodyGet_Shine" not in played.state


def test_common_writer_keeps_short_pull_helper_registrations_and_allocations(
    inputs, tmp_path_factory, zsdic_pack, monkeypatch
):
    root, resources = inputs
    built = first_pull.build(root)
    dictionaries = zsdic.Dictionaries.from_pack(zsdic_pack)
    monkeypatch.setattr(zsdic.Dictionaries, "from_romfs", classmethod(lambda cls, path: dictionaries))
    for path, data in resources.items():
        (root / path).write_bytes(dictionaries.compress(path, data))
    table = rstb.ResourceSizeTable()
    for path in built.changes:
        table.set(path, 1)
    table.set("Unrelated/Keep.bfevfl", 1 << 20)
    target = root / rstb.TABLE_PATH
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(dictionaries.compress(rstb.TABLE_PATH, rstb.write(table)))
    out = tmp_path_factory.mktemp("first-pull-written")
    written = write(Plan([], [], []), root, out, extra_changes=[built.changes], new_files=built.new_files)
    expected = {
        **{path: change(resources[path]) for path, change in built.changes.items()},
        **{path: file.data for path, file in built.new_files.items()},
    }
    assert {info.path for info in written} == set(expected) | {rstb.TABLE_PATH}
    final = rstb.read(dictionaries.decompress(rstb.TABLE_PATH, (out / "romfs" / rstb.TABLE_PATH).read_bytes()))
    assert final.get("Unrelated/Keep.bfevfl") == 1 << 20
    for path, data in expected.items():
        assert dictionaries.decompress(path, (out / "romfs" / path).read_bytes()) == data
        assert final.get(path) == rstb.required_size(path, len(data))
    helper = evfl.read(expected[first_pull.PATH]).flowchart
    assert {entry.name for entry in helper.entry_points} == {"Pull", "Rauru", "Arrival"}
    for path in (keys.SETTINGS, keys.ANALYZED):
        rows = byml.load(expected[path]).root
        assert {first_pull.FLOW + "_" + name for name in ("Pull", "Rauru", "Arrival")} <= {
            row["__RowId"] for row in rows
        }


def test_source_local_pedestal_get_without_its_qualified_entry_is_refused(inputs):
    root, _ = inputs

    def changed(data):
        document = evfl.read(data)
        first_pull._node(
            document.flowchart, "Event48"
        ).entry_point = "ClawshotPedestalReceipt_GetPouchContentByActorName"
        return evfl.write(document)

    with pytest.raises(PatchError, match="missing source-local pedestal receipt"):
        first_pull.build(root, prior_changes=[{keys.flow_path("Dm_SageRoom_0005"): changed}])


def test_rerouting_changed_movie_or_disagreeing_reward_is_refused(inputs):
    root, resources = inputs
    for name, node, params, message in [
        ("DoorOfTime", "Event94", {"EventName": "Other"}, "boundary"),
        ("Dm_SageRoom_0005", "Event432", {"TargetID": "Other"}, "mismatch"),
    ]:

        def alter(data, node=node, params=params):
            doc = evfl.read(data)
            first_pull._node(doc.flowchart, node).params.update(params)
            return evfl.write(doc)

        with pytest.raises(PatchError, match=message):
            first_pull.build(root, prior_changes=[{keys.flow_path(name): alter}])
    result = first_pull.build(root)
    changed = evfl.read(resources[keys.flow_path("DoorOfTime")])
    changed.flowchart.events[-1].params["EventName"] = "Other"
    with pytest.raises(PatchError, match="source changed"):
        result.changes[keys.flow_path("DoorOfTime")](evfl.write(changed))


def test_option_replays_through_cli_app_and_explicit_off_preserves_old_string(capsys):
    base = Settings()
    assert main(["--skip-first-master-sword-pull", "--print-settings"]) == 0
    chosen = Settings.from_string(capsys.readouterr().out.strip())
    assert chosen == replace(base, skip_first_master_sword_pull=True)
    assert validate(text=chosen.to_string()) == chosen
    assert settings_payload(chosen)["values"]["skip_first_master_sword_pull"] is True
    assert main(["--settings", chosen.to_string(), "--no-skip-first-master-sword-pull", "--print-settings"]) == 0
    assert capsys.readouterr().out.strip() == base.to_string()
    assert "skip_first_master_sword_pull" not in base.as_dict()
    assert all(not row["values"]["skip_first_master_sword_pull"] for row in presets())


@pytest.mark.parametrize("value", [0, 1, "true", None])
def test_non_boolean_skip_is_refused(value):
    with pytest.raises(ValueError, match="boolean"):
        Settings(skip_first_master_sword_pull=value)
