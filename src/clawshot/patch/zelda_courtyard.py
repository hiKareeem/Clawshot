"""Shorten the real courtyard arrival, retaining its checks and native escort tail.

The option's setting surface is intentionally outside this builder. Native identifiers
and the caller-boundary audit are recorded in plans/rounds/r30-zelda-courtyard.md.
"""

import copy
from collections.abc import Sequence
from pathlib import Path

from clawshot.formats import byml, evfl, zsdic
from clawshot.patch import keys, scene_handoff
from clawshot.patch.plan import PatchError
from clawshot.patch.write import FileChanges, NewFile

FLOW = "Clawshot_ZeldaCourtyard"
PATH = keys.flow_path(FLOW)
REQUEST = "HyruleCastle_Goto_HyruleCastle_MeetZelda"
ENTRY = "Goto_HyruleCastle_MeetZelda"
SENDOFF = "HavePlayedEvent.Dm_HrlField_0020"
CASTLE_HISTORIES = ("Dm_HrlCastle_0030", "Dm_HrlCastle_0035", "Dm_HrlCastle_0045", "Dm_HrlCastle_0060")


def _event(chart: evfl.Flowchart, name: str) -> evfl.Event:
    return chart.events[scene_handoff._index(chart, name)]


def _action(chart: evfl.Flowchart, name: str, actor: str, operation: str) -> evfl.ActionEvent:
    event = _event(chart, name)
    if not isinstance(event, evfl.ActionEvent):
        raise PatchError(f"courtyard: {chart.name}/{name}: expected {actor}.{operation}, got {event!r}")
    owner = chart.actors[event.actor]
    if (owner.name, owner.actions[event.action]) != (actor, operation):
        raise PatchError(f"courtyard: changed native action {chart.name}/{name}: {event!r}, {owner!r}")
    return event


def build(romfs: str | Path, *, prior_changes: Sequence[FileChanges] = ()) -> scene_handoff.Handoff:
    root = Path(romfs)
    dictionaries = zsdic.Dictionaries.from_romfs(root)

    def read(path: str) -> bytes:
        data = dictionaries.decompress(path, (root / path).read_bytes())
        for step in prior_changes:
            if path in step:
                data = step[path](data)
        return data

    names = (
        "Goto_HyruleCastle",
        "DoorOfTime",
        "Dm_HrlCastle_0050",
        "Dm_MelodyGet_Zelda",
        "Dm_HrlField_0020",
        keys.POUCH,
    )
    originals = {name: evfl.read(read(keys.flow_path(name))) for name in names}
    if any(document.flowchart is None for document in originals.values()):
        raise PatchError("courtyard: expected native flowcharts")
    documents = copy.deepcopy(originals)
    castle = documents["Goto_HyruleCastle"].flowchart
    door = documents["DoorOfTime"].flowchart
    field = documents["Dm_HrlField_0020"].flowchart
    if castle.entry_point(ENTRY).main_event != scene_handoff._index(castle, "Event157"):
        raise PatchError("courtyard: arrival boundary changed")
    if door.entry_point("DoorOfTime_SendOff").main_event != scene_handoff._index(door, "Event65"):
        raise PatchError("courtyard: send-off boundary changed")
    transition = _action(door, "Event10", "EventSystemActor", "EventTransition")
    if (transition.params or {}).get("EventName") != "Dm_HrlField_0020" or transition.next != scene_handoff._index(
        door, "Event91"
    ):
        raise PatchError(f"courtyard: changed send-off transition: {transition!r}")
    transfer = _action(door, "Event124", "GameSystemActor", "EventReserveBancChange")
    if any(
        (transfer.params or {}).get(key) != value
        for key, value in {
            "NextBanc": "HyruleField_Child",
            "BootEventName": "HyruleField_DoorOfTime_SendOff",
            "NextStartPos": "DoorOfTime_MeetImpa_EndPos",
        }.items()
    ):
        raise PatchError(f"courtyard: changed escort transfer: {transfer!r}")

    # Adapt only the effective source's wrapper, not its reward or its original file.
    # The ordinary grant helper must not inherit the Letter's cinematic prop binding.
    sources = copy.deepcopy(originals)
    letter = _event(sources["Dm_HrlCastle_0050"].flowchart, "Event59")
    if not isinstance(letter, evfl.SubFlowEvent) or (letter.flowchart, letter.entry_point) != (
        "Dm_SY_GetInEvent",
        "GetInEvent_Zeldaletter",
    ):
        raise PatchError(f"courtyard: changed Letter source: {letter!r}")
    letter.flowchart, letter.entry_point = keys.POUCH, "GetPouchContentByActorName"
    plain = evfl.Flowchart(FLOW)
    for name, source, histories, after in (
        ("Letter", "Dm_HrlCastle_0050/Event59", ("Dm_HrlCastle_0050",), ()),
        ("Impa", "Dm_MelodyGet_Zelda/Event111", ("Dm_MelodyGet_Zelda",), ("Dm_MelodyGet_Zelda/Event188",)),
    ):
        scene_handoff._plain_entry(
            plain,
            scene_handoff.Scene(
                name, name, "", "", "", "", "", (source,), (), after, histories, "HavePlayedEvent." + histories[0]
            ),
            sources,
        )

    def append_action(target: evfl.Flowchart, source: evfl.Flowchart, event: evfl.ActionEvent, next_index: int) -> int:
        actor = source.actors[event.actor]
        ai, operation = scene_handoff._operation(target, source, event.actor, actor.actions[event.action])
        index = len(target.events)
        target.events.append(
            evfl.ActionEvent("ClawshotCourtyard" + event.name, ai, operation, next_index, copy.deepcopy(event.params))
        )
        return index

    # Each check commits its own source history after its grant; retrying the other
    # check cannot duplicate an already completed Letter or Impa reward.
    onward = evfl.NONE
    for name in reversed(("Event30", "Event32")):
        effect = _action(castle, name, "ChallengeSystemActor", "EventExecuteProgressChallengeStep")
        expected = ("Goto_HyruleCastle", "Complete") if name == "Event30" else ("DoorOfTime", "Step01")
        if ((effect.params or {}).get("ChallengeName"), (effect.params or {}).get("StepName")) != expected:
            raise PatchError(f"courtyard: changed quest completion: {effect!r}")
        onward = append_action(plain, castle, effect, onward)
    game, write = keys._operation(plain, "GameDataActor", "actions", "EventTriggerSetGameDataBool")
    for history in reversed(CASTLE_HISTORIES):
        index = len(plain.events)
        plain.events.append(
            evfl.ActionEvent(
                "ClawshotCourtyardHistory" + history,
                game,
                write,
                onward,
                {"GameDataName": "HavePlayedEvent." + history, "Index": -1, "Value": True},
            )
        )
        onward = index
    calls = []
    for name in reversed(("Letter", "Impa")):
        index = len(plain.events)
        plain.events.append(evfl.SubFlowEvent("ClawshotCourtyard" + name, "", name, onward))
        calls.append(index)
        onward = index
    plain.entry_points.append(evfl.EntryPoint("Courtyard", onward, sorted(calls)))

    transfer_index = append_action(castle, door, transfer, evfl.NONE)
    system, operation = keys._operation(castle, "EventSystemActor", "actions", "EventTransition")
    handoff_index = len(castle.events)
    castle.events.append(
        evfl.ActionEvent(
            "ClawshotCourtyardHandoff",
            system,
            operation,
            transfer_index,
            {"EventName": FLOW, "IsWaitEnd": True, "SpecialEventActionType": 1, "FadeInTypeEventEnd": 0},
        )
    )
    talked = _action(castle, "Event53", "Npc_Hylia_Zelda_Child", "EventTriggerSetHaveTalked")
    if talked.params != {"value": True, "IsReflectWhenSleep": True}:
        raise PatchError(f"courtyard: changed Zelda talked effect: {talked!r}")
    onward = append_action(castle, castle, talked, handoff_index)
    participate = _action(castle, "Event138", "Player_Event", "EventTriggerParticipateEvent")
    onward = append_action(castle, castle, participate, onward)
    game, query = keys._operation(castle, "GameDataActor", "queries", "EventQueryIsGameDataBool")
    start = len(castle.events)
    castle.events.append(
        evfl.SwitchEvent("ClawshotCourtyardOnce", game, query, [(1, onward)], {"GameDataName": SENDOFF, "Index": -1})
    )
    castle.entry_point(ENTRY).main_event = start

    # No get window runs inside the arrival boot. Only reproduce the native Player
    # placement and scene history, then rejoin the already composed clock/recount tail.
    warp = _action(field, "Event2", "Player_Event", "EventPlayerWarpToTargetPosAndRot")
    player, operation = keys._operation(door, "Player_Event", "actions", "EventPlayerWarpToTargetPosAndRot")
    game, write = keys._operation(door, "GameDataActor", "actions", "EventTriggerSetGameDataBool")
    committed = len(door.events)
    door.events.append(
        evfl.ActionEvent(
            "ClawshotCourtyardSendoffHistory",
            game,
            write,
            transition.next,
            {"GameDataName": SENDOFF, "Index": -1, "Value": True},
        )
    )
    door.events[scene_handoff._index(door, "Event10")] = evfl.ActionEvent(
        "Event10", player, operation, committed, copy.deepcopy(warp.params)
    )

    settings, analyzed = byml.load(read(keys.SETTINGS)), byml.load(read(keys.ANALYZED))
    changed_settings, changed_analyzed = copy.deepcopy(settings), copy.deepcopy(analyzed)
    for table in (changed_settings, changed_analyzed):
        if any(row["__RowId"] == FLOW for row in table.root):
            raise PatchError("courtyard: helper already registered")
    row = copy.deepcopy(next(row for row in settings.root if row["__RowId"] == scene_handoff.DONOR))
    row.update(__RowId=FLOW, FlowchartFileName=f"Work/Event/EventFlow/{FLOW}.evfc", EntryPointName="Courtyard")
    changed_settings.root.append(row)
    row = copy.deepcopy(next(row for row in analyzed.root if row["__RowId"] == scene_handoff.DONOR))
    row.pop("ChildEventList", None)
    row.update(__RowId=FLOW, SubFlowList=["Dm_SY_Get", keys.POUCH])
    changed_analyzed.root.append(row)
    caller = next(row for row in changed_analyzed.root if row["__RowId"] == REQUEST)
    caller["ChildEventList"] = sorted(set(caller.get("ChildEventList", ())) | {FLOW})
    for table in (changed_settings, changed_analyzed):
        table.root.sort(key=lambda row: row["__RowId"])
    changes = {
        keys.flow_path(name): scene_handoff._flow_transform(originals[name], documents[name])
        for name in ("Goto_HyruleCastle", "DoorOfTime")
    }
    changes[keys.SETTINGS] = scene_handoff._table_transform(settings, changed_settings)
    changes[keys.ANALYZED] = scene_handoff._table_transform(analyzed, changed_analyzed)
    return scene_handoff.Handoff(
        changes, {PATH: NewFile(scene_handoff._encode(evfl.EventFlowFile(FLOW, flowchart=plain)))}
    )
