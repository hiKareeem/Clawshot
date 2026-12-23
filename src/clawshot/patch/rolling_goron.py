"""Give adult Link the rolling Goron scene instead of spending the child's first visit."""

from dataclasses import replace

from clawshot.formats import byml, evfl
from clawshot.patch import keys
from clawshot.patch.plan import PatchError
from clawshot.patch.write import FileChanges

_FLOW = "Dm_SY_BancChangeArrive"
_INIT = "GoronCity_InitDemo_Arrive"
_TRAIL = "Dm_SY_BancChangeArrive_GoronCity_01"
_CARD = "Dm_Goron_0000"
_SCENE = "SageOfFire_CityIn"


def _arrival(data: bytes) -> bytes:
    document = evfl.read(data)
    chart = document.flowchart
    if chart is None or chart.name != _FLOW:
        raise PatchError(f"Goron City: expected {_FLOW} flowchart")
    index = {event.name: i for i, event in enumerate(chart.events)}
    if len(index) != len(chart.events) or any(name.startswith("ClawshotGoronCity") for name in index):
        raise PatchError("Goron City: duplicate event names or already patched")
    try:
        start, card, quest, age, played, scene, camera = (index[f"Event{n}"] for n in (12, 30, 34, 33, 169, 32, 110))
        other = index["Event42"]
    except KeyError as error:
        raise PatchError(f"Goron City: missing {error}") from None
    entries = [entry for entry in chart.entry_points if entry.name == _INIT]
    ordinary = [entry for entry in chart.entry_points if entry.name == _TRAIL]
    if entries != [evfl.EntryPoint(_INIT, start, [quest])] or ordinary != [evfl.EntryPoint(_TRAIL, camera, [camera])]:
        raise PatchError(f"Goron City: changed Trail entries: {entries}, {ordinary}")

    def operation(at, actor_name, operation_name, kind):
        event = chart.events[at]
        if isinstance(event, kind) and 0 <= event.actor < len(chart.actors):
            actor = chart.actors[event.actor]
            names, slot = (actor.actions, event.action) if kind is evfl.ActionEvent else (actor.queries, event.query)
            if (
                actor.name == actor_name
                and not actor.secondary_name
                and actor.entry_point == evfl.NONE
                and 0 <= slot < len(names)
                and names[slot] == operation_name
            ):
                return event
        raise PatchError(f"Goron City: expected {actor_name}.{operation_name}, got {event!r}")

    participate = operation(start, "Player_Event", "EventTriggerParticipateEvent", evfl.ActionEvent)
    child = operation(age, "Player_Event", "EventQueryPlayerIsChild", evfl.SwitchEvent)
    history = operation(played, "GameDataActor", "EventQueryIsGameDataBool", evfl.SwitchEvent)
    if (
        participate.next != card
        or participate.params is not None
        or child.params is not None
        or child.cases != [(0, other), (1, played)]
        or history.params != {"GameDataName": f"HavePlayedEvent.{_SCENE}", "Index": -1}
        or history.cases != [(0, other), (1, scene)]
    ):
        raise PatchError(f"Goron City: changed arrival guards: {participate}, {child}, {history}")
    for at, name, tail in ((card, _CARD, quest), (scene, _SCENE, evfl.NONE)):
        event = operation(at, "EventSystemActor", "EventTransition", evfl.ActionEvent)
        if event.next != tail or event.params != {
            "EventName": name,
            "IsWaitEnd": True,
            "SpecialEventActionType": 1,
            "FadeInTypeEventEnd": 0,
        }:
            raise PatchError(f"Goron City: changed {name} transition: {event!r}")
    if chart.events[quest] != evfl.SubFlowEvent("Event34", "Get_StoneOfFire", "Get_StoneOfFire_ArriveCity"):
        raise PatchError(f"Goron City: changed child quest: {chart.events[quest]!r}")
    move = chart.events[camera]
    if (
        not isinstance(move, evfl.SubFlowEvent)
        or (move.flowchart, move.entry_point, move.next) != ("", "SubFlow_CustomMoveCamera", evfl.NONE)
        or not move.params
        or set(move.params) != {"AdultAddPosVector", "AdultAddAtVector", "ChildAddPosVector", "ChildAddAtVector"}
        or not all(isinstance(value, evfl.FloatArray) for value in move.params.values())
    ):
        raise PatchError(f"Goron City: changed Trail camera: {move!r}")

    # Copy the native participation and GoronCity_Arrive tests. Case 0 means true. The two
    # false edges together are GoronCity_Adult_InitDemo. Never retarget the shared Woods tail.
    first = len(chart.events)
    chart.events.extend(
        [
            replace(participate, name="ClawshotGoronCityStart", next=first + 1),
            replace(child, name="ClawshotGoronCityAge", cases=[(0, card), (1, first + 2)]),
            replace(history, name="ClawshotGoronCitySeen", cases=[(0, camera), (1, scene)]),
        ]
    )
    entries[0].main_event = first
    entries[0].sub_flow_events.append(camera)
    result = evfl.write(document)
    if evfl.read(result) != document:
        raise PatchError("Goron City: arrival flow failed read-back")
    return result


def _analysis(data: bytes) -> bytes:
    document = byml.load(data)
    rows = [row for row in document.root if row["__RowId"] == _INIT]
    if len(rows) != 1 or rows[0].get("ChildEventList") != [_CARD] or rows[0].get("SubFlowList") != ["Get_StoneOfFire"]:
        raise PatchError(f"Goron City: changed first-visit dependencies: {rows}")
    if any(_INIT in row.get("ChildEventList", ()) for row in document.root):
        raise PatchError(f"Goron City: unexpected parent of {_INIT}")
    # The repeat camera calls a local entry, not another flowchart.
    rows[0]["ChildEventList"].append(_SCENE)
    return byml.dump(document)


def changes() -> FileChanges:
    return {keys.flow_path(_FLOW): _arrival, keys.ANALYZED: _analysis}
