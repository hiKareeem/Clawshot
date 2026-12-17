"""Shorten the post-Gohma return and path talk. See plans/rounds/r30-mido-path-cut.md.

The blue warp fades to white. The reward's own setup positions Link and Navi and fades back from white.
Keep that entire flow, including any prior reward/prop edits, except for its seven speech actions. The
following death timeline controls foliage and traversal; the caller still handles landing and both quests.

The path cut runs only when its native request fires. Keep the caller's placement and cleanup,
covering the handoff with its native black fade rather than changing Mido's schedule or presets.
"""

from collections.abc import Callable
from functools import partial

from clawshot.formats import evfl
from clawshot.patch import mido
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
_PATH_ENTRY = "KokiriForest_Get_StoneOfForest_Completed_Event"
_PATH_SCENE = "Dm_Kokiri_0145"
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


def _path(chart: evfl.Flowchart) -> None:
    indices = {event.name: i for i, event in enumerate(chart.events)}
    required = (
        "Event105",
        "Event111",
        "Event29",
        "Event69",
        "Event114",
        "Event85",
        "Event109",
        "Event108",
        "Event226",
        "Event115",
    )
    if missing := sorted(set(required) - indices.keys()):
        raise PatchError(f"{chart.name}: missing path events {missing}")
    write = _operation(chart, "GameDataActor", "EventTriggerSetGameDataBool")
    wait = _operation(chart, "EventSystemActor", "EventWait")
    fade = _operation(chart, "UISystemActor", "EventEventFadeIn")
    contracts = (
        ("Event105", _operation(chart, "Player_Event", "EventTriggerPlayerEventStartWithRolling"), None, "Event111"),
        (
            "Event111",
            _operation(chart, "EventSystemActor", "EventTransition"),
            {"EventName": _PATH_SCENE, "IsWaitEnd": True, "SpecialEventActionType": 1, "FadeInTypeEventEnd": 2},
            "Event29",
        ),
        ("Event29", write, {"GameDataName": mido.BLOCKER, "Index": -1, "Value": False}, "Event69"),
        (
            "Event69",
            write,
            {"GameDataName": "Get_StoneOfForest_Complete_Mido_TalkEnd", "Index": -1, "Value": True},
            "Event114",
        ),
        ("Event115", fade, {"IsWaitEnd": True, "IsNoPlayAnime": False, "Color": 0, "Length": 1}, "Event180"),
    )
    for name, operation, params, following in contracts:
        event = chart.events[indices[name]]
        if (
            not isinstance(event, evfl.ActionEvent)
            or (event.actor, event.action) != operation
            or event.params != params
            or event.next != indices.get(following)
        ):
            raise PatchError(f"{chart.name}: changed path action {name}: {event!r}")
    if not isinstance(chart.events[indices["Event114"]], evfl.ForkEvent):
        raise PatchError(f"{chart.name}: changed path relocation fork")
    talk = _operation(chart, "Npc_Navi", "EventTalk")
    for name, message, following in (
        ("Event85", "0027", "Event109"),
        ("Event108", "0028", "Event226"),
    ):
        event = chart.events[indices[name]]
        if (
            not isinstance(event, evfl.ActionEvent)
            or (event.actor, event.action) != talk
            or (event.params or {}).get("ChoiceNumber") != 0
            or event.params.get("MessageId") != f"EventFlowMsg/{_PATH_SCENE}:{_PATH_SCENE}_{message}"
            or event.next != indices[following]
        ):
            raise PatchError(f"{chart.name}: changed path talk {name}: {event!r}")
    changed = {indices[name] for name in ("Event105", "Event111", "Event85", "Event108")}
    callers = {entry.name: changed & reachable(chart, entry.main_event) for entry in chart.entry_points}
    if {name: hits for name, hits in callers.items() if hits} != {_PATH_ENTRY: changed}:
        raise PatchError(f"{chart.name}: unexpected path callers {callers}")
    entry = chart.entry_point(_PATH_ENTRY)
    if entry.main_event != indices["Event105"]:
        raise PatchError(f"{chart.name}: changed path entry {entry!r}")
    ui = chart.actors[fade[0]]
    if "EventEventFadeOut" not in ui.actions:
        ui.actions.append("EventEventFadeOut")
    first = len(chart.events)
    chart.events.append(
        evfl.ActionEvent(
            "ClawshotDekuPathFadeOut",
            fade[0],
            ui.actions.index("EventEventFadeOut"),
            indices["Event111"],
            dict(chart.events[indices["Event115"]].params),
        )
    )
    chart.events[indices["Event105"]].next = first
    transition = chart.events[indices["Event111"]]
    transition.actor, transition.action = write
    transition.params = {"GameDataName": f"HavePlayedEvent.{_PATH_SCENE}", "Index": -1, "Value": True}
    for name in ("Event85", "Event108"):
        event = chart.events[indices[name]]
        event.actor, event.action = wait
        event.params = {"IsWaitEnd": True, "Frames": 1}


def _edit(name: str, change: Callable[[evfl.Flowchart], None], data: bytes) -> bytes:
    document = evfl.read(data)
    if document.flowchart is None or document.flowchart.name != name:
        raise PatchError(f"Deku Tree story: expected {name} flowchart")
    change(document.flowchart)
    result = evfl.write(document)
    if evfl.read(result) != document:
        raise PatchError(f"Deku Tree story: {name} failed read-back")
    return result


def changes(*, enabled: bool) -> FileChanges:
    if not enabled:
        return {}
    return {
        DEKU_RETURN: partial(_edit, "Dm_SY_BancChange_EscapeDungeon", _return),
        f"Event/EventFlow/{_REWARD}.bfevfl.zs": partial(_edit, _REWARD, _reward),
        mido.FLOW: partial(_edit, "Npc_Kokiri_Mido_Child", _path),
    }
