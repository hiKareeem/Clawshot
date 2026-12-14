"""Shorten only the first pull at ordinary caller boundaries (round 30).

Keep all three native Banc changes and the atomic pedestal receipt in place.
In particular, never open a dialog at DoorOfTime/Event115's white-faded boot.
"""

import copy
from collections.abc import Sequence
from dataclasses import replace
from pathlib import Path

from clawshot.formats import byml, evfl, zsdic
from clawshot.patch import keys, scene_handoff
from clawshot.patch.plan import PatchError
from clawshot.patch.write import FileChanges, NewFile

FLOW = "Clawshot_FirstPull"
PATH = keys.flow_path(FLOW)
DONOR = scene_handoff.DONOR
SOURCES = ("DoorOfTime", "AllSage", "Dm_TimeTemple_0030", "Dm_SageRoom_0005", "Dm_TimeTemple_0055")
HISTORIES = (
    "Dm_TimeTemple_0030",
    "Dm_TimeTemple_0040",
    "Dm_SageRoom_0000",
    "Dm_SageRoom_0005",
    "Dm_TimeTemple_0050",
    "Dm_TimeTemple_0055",
)


def _node(chart: evfl.Flowchart, name: str) -> evfl.Event:
    return chart.events[scene_handoff._index(chart, name)]


def _snapshot(before, after, *, table=False):
    encoded = byml.dump(after) if table else scene_handoff._encode(after)

    def apply(data: bytes) -> bytes:
        actual = byml.load(data) if table else evfl.read(data)
        if actual != before:
            raise PatchError("first pull: source changed after compiling the handoff")
        return encoded

    return apply


def build(romfs: str | Path, *, prior_changes: Sequence[FileChanges] = ()) -> scene_handoff.Handoff:
    root = Path(romfs)
    dictionaries = zsdic.Dictionaries.from_romfs(root)

    def read(path: str) -> bytes:
        data = dictionaries.decompress(path, (root / path).read_bytes())
        for changes in prior_changes:
            if path in changes:
                data = changes[path](data)
        return data

    original = {name: evfl.read(read(keys.flow_path(name))) for name in SOURCES}
    for name, doc in original.items():
        if doc.flowchart is None or doc.flowchart.name != name:
            raise PatchError(f"first pull: expected flowchart {name}")
    documents = copy.deepcopy(original)
    door, sage = (documents[name].flowchart for name in ("DoorOfTime", "AllSage"))
    helper = evfl.Flowchart(FLOW)
    data_actor, _ = keys._operation(door, "GameDataActor", "actions", "EventTriggerSetGameDataBool")

    def history(chart, movie, *, name, next=evfl.NONE):
        ai, operation = scene_handoff._operation(chart, door, data_actor, "EventTriggerSetGameDataBool")
        return evfl.ActionEvent(
            name, ai, operation, next, {"GameDataName": "HavePlayedEvent." + movie, "Index": -1, "Value": True}
        )

    def source(flow, node, actor, operation):
        chart = original[flow].flowchart
        event = _node(chart, node)
        if not isinstance(event, evfl.ActionEvent) or (
            chart.actors[event.actor].name,
            chart.actors[event.actor].actions[event.action],
        ) != (actor, operation):
            raise PatchError(f"first pull: changed retained effect {flow}/{node}: {event!r}")
        ai, action = scene_handoff._operation(helper, chart, event.actor, operation)
        return replace(event, actor=ai, action=action, params=copy.deepcopy(event.params))

    def fade(visible):
        ai, action = keys._operation(
            helper, "UISystemActor", "actions", "EventEventFadeIn" if visible else "EventEventFadeOut"
        )
        return evfl.ActionEvent(
            "Visible" if visible else "White",
            ai,
            action,
            params={"IsWaitEnd": True, "IsNoPlayAnime": False, "Color": 1, "Length": 1},
        )

    # Copy a native non-cinematic UI actor before adding its existing fade verbs.
    source("DoorOfTime", "Event105", "UISystemActor", "EventEventFadeIn")

    def entry(name, events):
        start = len(helper.events)
        for index, event in enumerate(events):
            event.name = name + event.name
            event.next = start + index + 1 if index + 1 < len(events) else evfl.NONE
            helper.events.append(event)
        calls = [i for i in range(start, len(helper.events)) if isinstance(helper.events[i], evfl.SubFlowEvent)]
        helper.entry_points.append(evfl.EntryPoint(name, start, calls))

    entry(
        "Pull",
        [
            source("Dm_TimeTemple_0030", "Event135", "SoundSystemActor", "EventTriggerStopInGameBgm"),
            source(
                "Dm_TimeTemple_0030", "Event209", "GameSystemActor", "EventTriggerZeldaNotesRequestSendDailyScreenShot"
            ),
            history(helper, HISTORIES[0], name="History"),
            fade(False),
        ],
    )
    rauru = original["Dm_SageRoom_0005"].flowchart
    grant = _node(rauru, "Event48")
    if (
        not isinstance(grant, evfl.SubFlowEvent)
        or grant.flowchart != keys.POUCH
        or grant.entry_point
        not in (
            "GetPouchContentByActorName",
            "ClawshotPedestalReceipt_GetPouchContentByActorName",
        )
        or not isinstance((grant.params or {}).get("ActorName"), str)
        or isinstance(grant.params["ActorName"], evfl.Argument)
    ):
        raise PatchError(f"first pull: Rauru needs its effective literal reward: {grant!r}")
    if grant.entry_point != "GetPouchContentByActorName":
        # Optional pedestal-window branch: consume its qualified source-local get,
        # never replace it with a raw canonical call and lose the named receipt.
        pouch = evfl.read(read(keys.flow_path(keys.POUCH))).flowchart
        if (
            pouch is None
            or pouch.name != keys.POUCH
            or not any(entry.name == grant.entry_point for entry in pouch.entry_points)
        ):
            raise PatchError(f"first pull: missing source-local pedestal receipt: {grant!r}")
    notes = source(
        "Dm_SageRoom_0005", "Event432", "GameSystemActor", "EventTriggerZeldaNotesRequestSendDailyScreenShot"
    )
    if (notes.params or {}).get("TargetID") != grant.params["ActorName"]:
        raise PatchError(f"first pull: Rauru grant/Notes mismatch: {grant!r}, {notes!r}")
    entry(
        "Rauru",
        [
            fade(True),
            source("Dm_SageRoom_0005", "Event433", "GameSystemActor", "EventTriggerZeldaNotesSimpleAddNPCTalkCount"),
            notes,
            copy.deepcopy(grant),
            history(helper, HISTORIES[3], name="History"),
            fade(False),
        ],
    )
    entry(
        "Arrival",
        [
            source("Dm_TimeTemple_0055", "Event252", "GameDataActor", "EventTriggerSetGameDataBool"),
            source("Dm_TimeTemple_0055", "Event137", "GameSystemActor", "EventTriggerZeldaNotesSimpleAddNPCTalkCount"),
            history(helper, HISTORIES[5], name="History"),
            source("Dm_TimeTemple_0055", "Event55", "SoundSystemActor", "EventTriggerStartInGameBgm"),
            fade(True),
        ],
    )

    def transition(chart, node, movie, replacement=None):
        event = _node(chart, node)
        if not isinstance(event, evfl.ActionEvent) or (
            chart.actors[event.actor].name,
            chart.actors[event.actor].actions[event.action],
            (event.params or {}).get("EventName"),
        ) != ("EventSystemActor", "EventTransition", movie):
            raise PatchError(f"first pull: changed movie boundary {chart.name}/{node}: {event!r}")
        if replacement:
            event.params = {**event.params, "EventName": FLOW + "_" + replacement}
        else:
            chart.events[scene_handoff._index(chart, node)] = history(chart, movie, name=node, next=event.next)

    transition(door, "Event99", HISTORIES[0], "Pull")
    transition(door, "Event94", HISTORIES[1])
    transition(door, "Event95", HISTORIES[2])
    transition(door, "Event101", HISTORIES[3], "Rauru")
    transition(sage, "Event9", HISTORIES[4])
    transition(sage, "Event0", HISTORIES[5], "Arrival")
    changes = {keys.flow_path(name): _snapshot(original[name], documents[name]) for name in ("DoorOfTime", "AllSage")}

    settings, analyzed = (byml.load(read(path)) for path in (keys.SETTINGS, keys.ANALYZED))
    new_settings, new_analyzed = copy.deepcopy(settings), copy.deepcopy(analyzed)
    donor = next(row for row in settings.root if row["__RowId"] == DONOR)
    analysis_donor = next(row for row in analyzed.root if row["__RowId"] == DONOR)
    registered = {row["__RowId"] for row in settings.root}
    for point in helper.entry_points:
        name = FLOW + "_" + point.name
        if name in registered:
            raise PatchError(f"first pull: event already registered: {name}")
        row = copy.deepcopy(donor)
        row.update(__RowId=name, FlowchartFileName=f"Work/Event/EventFlow/{FLOW}.evfc", EntryPointName=point.name)
        new_settings.root.append(row)
        row = copy.deepcopy(analysis_donor)
        row.pop("ChildEventList", None)
        row["SubFlowList"] = [keys.POUCH] if point.name == "Rauru" else []
        row["__RowId"] = name
        if point.name != "Pull":
            row.update(IsExistFadeIn=True, IsWhiteStartFade=True)
        new_analyzed.root.append(row)
    # Every ordinary row that reaches a replaced boundary declares its new child.
    # Then propagate those children through the existing ancestor declarations.
    additions = {}
    for row in new_settings.root:
        flow = Path(row.get("FlowchartFileName", "")).stem
        if flow not in ("DoorOfTime", "AllSage"):
            continue
        chart = documents[flow].flowchart
        seen = scene_handoff._entry_reachable(chart, row.get("EntryPointName") or "EntryPoint0")
        children = {
            event.params["EventName"]
            for i in seen
            if isinstance(event := chart.events[i], evfl.ActionEvent)
            and chart.actors[event.actor].name == "EventSystemActor"
            and chart.actors[event.actor].actions[event.action] == "EventTransition"
            and (event.params or {}).get("EventName", "").startswith(FLOW + "_")
        }
        if children:
            additions[row["__RowId"]] = children
    while True:
        changed = False
        for row in new_analyzed.root:
            children = set(row.get("ChildEventList", ()))
            extra = set().union(*(additions.get(child, set()) for child in children))
            extra |= additions.get(row["__RowId"], set())
            if extra - children:
                row["ChildEventList"] = sorted(children | extra)
                additions[row["__RowId"]] = additions.get(row["__RowId"], set()) | extra
                changed = True
        if not changed:
            break
    for path, before, after in ((keys.SETTINGS, settings, new_settings), (keys.ANALYZED, analyzed, new_analyzed)):
        after.root.sort(key=lambda row: row["__RowId"])
        changes[path] = _snapshot(before, after, table=True)
    return scene_handoff.Handoff(
        changes, {PATH: NewFile(scene_handoff._encode(evfl.EventFlowFile(FLOW, flowchart=helper)))}
    )
