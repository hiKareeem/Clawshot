"""Shorten only the first post-Gohma return. See plans/rounds/r30-story-skips.md.

The blue warp fades to white. The reward's own setup positions Link and Navi and fades back from white.
Keep that entire flow, including any prior reward/prop edits, except for its seven speech actions. The
following death timeline controls foliage and traversal; the caller still handles landing and both quests.
"""

from collections.abc import Callable
from functools import partial

from clawshot.formats import evfl
from clawshot.patch.owl_skips import DEKU_RETURN, reachable
from clawshot.patch.plan import PatchError
from clawshot.patch.write import FileChanges

_REWARD = "Dm_Kokiri_0130"
_STORY = (
    ("Event8", "Dm_Kokiri_0080", "Event315"),
    ("Event315", "Dm_Kokiri_0095", "Event245"),
    ("Event245", "Dm_Kokiri_0090", "Event2"),
)
_KEPT = (("Event2", _REWARD, "Event3"), ("Event3", "Dm_Kokiri_0140", "Event83"))
_TREE = "Land_Kokiri_DekuTree_A_01"
_LINES = {
    "Event39": _TREE,
    "Event45": _TREE,
    "Event132": _TREE,
    "Event53": "Npc_Navi",
    "Event57": _TREE,
    "Event0": _TREE,
    "Event1": _TREE,
}


def _operation(chart: evfl.Flowchart, name: str, action: str) -> tuple[int, int]:
    matches = [
        (i, actor.actions.index(action))
        for i, actor in enumerate(chart.actors)
        if actor.name == name
        and not actor.secondary_name
        and actor.entry_point == evfl.NONE
        and action in actor.actions
    ]
    if len(matches) != 1:
        raise PatchError(f"{chart.name}: expected one plain {name}.{action}, found {matches}")
    return matches[0]


def _return(chart: evfl.Flowchart) -> None:
    transition = _operation(chart, "EventSystemActor", "EventTransition")
    write = _operation(chart, "GameDataActor", "EventTriggerSetGameDataBool")
    indices = {event.name: i for i, event in enumerate(chart.events)}
    for name, scene, following in (*_STORY, *_KEPT):
        event = chart.events[indices[name]] if name in indices else None
        expected = {"EventName": scene, "IsWaitEnd": True, "SpecialEventActionType": 1, "FadeInTypeEventEnd": 2}
        if (
            not isinstance(event, evfl.ActionEvent)
            or (event.actor, event.action) != transition
            or event.params != expected
            or event.next != indices.get(following)
        ):
            raise PatchError(f"{chart.name}: expected {name} transition to {scene} before {following}, got {event!r}")
    story = {indices[name] for name, _, _ in _STORY}
    callers = {entry.name: story & reachable(chart, entry.main_event) for entry in chart.entry_points}
    if {name: hits for name, hits in callers.items() if hits} != {"Warp_Kokiri": story}:
        raise PatchError(f"{chart.name}: unexpected first return callers {callers}")
    for name, scene, _ in _STORY:
        event = chart.events[indices[name]]
        event.actor, event.action = write
        event.params = {"GameDataName": f"HavePlayedEvent.{scene}", "Index": -1, "Value": True}


def _reward(chart: evfl.Flowchart) -> None:
    # Each talk is a terminal fork arm. A single frame keeps the joins, indices and subflow registrations intact.
    wait = _operation(chart, "EventSystemActor", "EventWait")
    remaining = dict(_LINES)
    for event in chart.events:
        if not isinstance(event, evfl.ActionEvent):
            continue
        actor = chart.actors[event.actor]
        if actor.actions[event.action] != "EventTalk":
            continue
        if (
            actor.name != remaining.pop(event.name, None)
            or actor.secondary_name
            or event.next != evfl.NONE
            or (event.params or {}).get("ChoiceNumber") != 0
        ):
            raise PatchError(f"{chart.name}: unexpected talk by {actor.name}: {event!r}")
        event.actor, event.action = wait
        event.params = {"IsWaitEnd": True, "Frames": 1}
    if remaining:
        raise PatchError(f"{chart.name}: missing talks {sorted(remaining)}")


def _edit(name: str, change: Callable[[evfl.Flowchart], None], data: bytes) -> bytes:
    document = evfl.read(data)
    if document.flowchart is None or document.flowchart.name != name:
        raise PatchError(f"Deku Tree story: expected {name} flowchart")
    change(document.flowchart)
    result = evfl.write(document)
    if evfl.read(result) != document:
        raise PatchError(f"Deku Tree story: {name} failed read-back")
    return result


def changes() -> FileChanges:
    return {
        DEKU_RETURN: partial(_edit, "Dm_SY_BancChange_EscapeDungeon", _return),
        f"Event/EventFlow/{_REWARD}.bfevfl.zs": partial(_edit, _REWARD, _reward),
    }
