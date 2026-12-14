"""Accept the native-selected white stray for Richard's first reward.

Keep canonical Richard and repeat returns unchanged. The native stray selector
supplies a typed actor/instance, not a nearest-dog lookup or a placement-hash
cast to Dog_CurrentBringAlong. Stop following through the native dog action;
never manufacture BringRichard or clear an assumed UInt64 representation.
"""

from copy import deepcopy

from clawshot.census.gifts import reachable
from clawshot.formats import evfl
from clawshot.patch.plan import PatchError
from clawshot.patch.write import FileChanges

FLOW = "Event/EventFlow/SubEvent_FindRichard.bfevfl.zs"
ENTRY = "ClawshotWhiteDogReturn"
PREFIX = "ClawshotWhiteDog"
_ARGUMENT = "Animal_Dog_Actor"
_STOP = "EventStrayDogSetTakenAwayDisableAll"
_PARTICIPATE = "EventTriggerParticipateEvent"
_COMPLETE = "SubEvent_FindRichard_IsCompleted_Exp"
_WARP = (
    "Event277",
    "Event278",
    "Event279",
    "Event280",
    "Event281",
    "Event282",
    "Event283",
    "Event284",
    "Event285",
    "Event288",
)
_ENDING = ("Event88", "Event89", "Event90", "Event105", "Event128", "Event91", "Event145")
_COPIED = (*_WARP, "Event289", "Event82", "Event164", "Event16", "Event55", "Event32", "Event48", *_ENDING)


def _edges(event: evfl.Event) -> list[int]:
    if isinstance(event, evfl.ForkEvent):
        return [*event.forks, event.join]
    if isinstance(event, evfl.SwitchEvent | evfl.SubFlowSwitchEvent):
        return [target for _, target in event.cases]
    return [event.next] if hasattr(event, "next") else []


def _same_params(actual: dict | None, expected: dict) -> bool:
    return actual == expected and all(type(actual[key]) is type(value) for key, value in expected.items())


def patch(data: bytes) -> bytes:
    document = evfl.read(data)
    chart = document.flowchart
    if chart is None or chart.name != "SubEvent_FindRichard":
        raise PatchError("Richard white dog: expected SubEvent_FindRichard")
    named = {event.name: i for i, event in enumerate(chart.events)}
    if any(name.startswith(PREFIX) for name in named) or any(e.name == ENTRY for e in chart.entry_points):
        raise PatchError("Richard white dog: already patched")
    required = {*_COPIED, "Event50", "Event73", "Event266", "Event110", "Event111", "Event133"}
    if missing := required - named.keys():
        raise PatchError(f"Richard white dog: missing events {sorted(missing)}")

    def event(name: str) -> evfl.Event:
        return chart.events[named[name]]

    def action(name: str, actor: str, operation: str) -> evfl.ActionEvent:
        node = event(name)
        if (
            not isinstance(node, evfl.ActionEvent)
            or chart.actors[node.actor].name != actor
            or chart.actors[node.actor].actions[node.action] != operation
        ):
            raise PatchError(f"Richard white dog: unexpected {name}: {node!r}")
        return node

    def flag(name: str, field: str, value: bool) -> None:
        node = action(name, "GameDataActor", "EventTriggerSetGameDataBool")
        if not _same_params(node.params, {"GameDataName": field, "Index": -1, "Value": value}):
            raise PatchError(f"Richard white dog: unexpected flag {name}: {node!r}")

    completion = event("Event50")
    selector = event("Event266")
    if (
        not isinstance(completion, evfl.SwitchEvent)
        or chart.actors[completion.actor].name != "GameDataActor"
        or chart.actors[completion.actor].queries[completion.query] != "EventQueryIsGameDataBoolExp"
        or not _same_params(completion.params, {"GameDataName": _COMPLETE})
        or completion.cases != [(0, named["Event73"]), (1, named["Event16"])]
        or not isinstance(selector, evfl.SwitchEvent)
        or chart.actors[selector.actor].name != "GameDataActor"
        or chart.actors[selector.actor].queries[selector.query] != "EventQueryGameDataCheckStrayDogTakenAway"
        or selector.params is not None
    ):
        raise PatchError(f"Richard white dog: unexpected admission: {completion!r}, {selector!r}")
    for case, name, instance in (
        (8, "Event110", "Stray_White_01"),
        (9, "Event111", "Stray_White_02"),
        (10, "Event133", "Stray_White_03"),
    ):
        call = event(name)
        expected = {
            "Animal_Dog_ActorName": "Animal_Dog_White",
            "InstanceName": instance,
            _ARGUMENT: evfl.ActorIdentifier("Animal_Dog_White", instance),
        }
        if (
            dict(selector.cases).get(case) != named[name]
            or not isinstance(call, evfl.SubFlowEvent)
            or (call.flowchart, call.entry_point, call.next) != ("", "StrayDog", evfl.NONE)
            or not _same_params(call.params, expected)
        ):
            raise PatchError(f"Richard white dog: unexpected white binding {case}: {call!r}")

    stray = chart.entry_point("StrayDog")
    if stray.main_event != named["Event277"]:
        raise PatchError(f"Richard white dog: unexpected stray entry: {stray!r}")
    stray_index = chart.entry_points.index(stray)
    candidates = [
        i
        for i, actor in enumerate(chart.actors)
        if actor.entry_point == stray_index and actor.argument_name == _ARGUMENT
    ]
    if len(candidates) != 1:
        raise PatchError(f"Richard white dog: stray actor bindings: {candidates!r}")
    old_dog = candidates[0]
    warp = action("Event279", chart.actors[old_dog].name, "EventAIScheduleWarpToAnchor")
    sit = action("Event280", chart.actors[old_dog].name, "EventPlayAS")
    if (
        warp.actor != old_dog
        or sit.actor != old_dog
        or (warp.params or {}).get("InstanceName") != "Richard_Stay"
        or (sit.params or {}).get("ASName") != "SitGround"
    ):
        raise PatchError(f"Richard white dog: unexpected bound warp: {warp!r}, {sit!r}")
    turn = action("Event289", "Npc_Hylia_052_Child", "EventNPCTurnToTarget")
    if any(
        type((turn.params or {}).get(key)) is not evfl.Argument or turn.params[key] != value
        for key, value in (("ActorName", "Animal_Dog_ActorName"), ("InstanceName", "InstanceName"))
    ):
        raise PatchError(f"Richard white dog: unexpected dog turn: {turn!r}")
    camera = event("Event82")
    forwarded_camera = {
        "Animal_Dog_InstanceName": evfl.Argument("InstanceName"),
        "Animal_Dog_ActorName": evfl.Argument("Animal_Dog_ActorName"),
        _ARGUMENT: evfl.Argument(_ARGUMENT),
    }
    if (
        not isinstance(camera, evfl.SubFlowEvent)
        or (camera.flowchart, camera.entry_point) != ("", "DogCamera")
        or not _same_params(camera.params, forwarded_camera)
    ):
        raise PatchError(f"Richard white dog: unexpected camera binding: {camera!r}")
    talk = action("Event164", "Npc_EventStarter", "EventTalk")
    grant = event("Event16")
    if (
        (talk.params or {}).get("MessageId") != "EventFlowMsg/Npc_Hylia_052_Child:Talk_43_2"
        or not isinstance(grant, evfl.SubFlowEvent)
        or grant.next != named["Event55"]
    ):
        raise PatchError(f"Richard white dog: unexpected success boundary: {talk!r}, {grant!r}")
    flag("Event55", "SubEvent_FindRichard_GetHeartPiece", True)
    flag("Event48", "Market_Npc_Hylia_052_Child_RichardGoHome", True)
    complete = action("Event32", "ChallengeSystemActor", "EventExecuteProgressChallengeStep")
    if (complete.params or {}).get("ChallengeName") != "SubEvent_FindRichard" or complete.params.get(
        "StepName"
    ) != "Complete":
        raise PatchError(f"Richard white dog: unexpected completion: {complete!r}")
    for name, field, value in (
        ("Event88", "SubEvent_FindRichard_RandomAppear_01", False),
        ("Event89", "SubEvent_FindRichard_RandomAppear_02", False),
        ("Event90", "SubEvent_FindRichard_RandomAppear_03", False),
        ("Event105", "Market_SubEvent_FindRichard_MadamSayThankyou", True),
        ("Event91", "SubEvent_FindRichard_RichardRivival", True),
    ):
        flag(name, field, value)
    timestamp = action("Event128", "GameDataActor", "EventTriggerSetDayTimeStruct")
    if not _same_params(timestamp.params, {"GameDataName": "Market_Npc_Hylia_052_Child_FoundRichard_ElapsedTime"}):
        raise PatchError(f"Richard white dog: unexpected timestamp: {timestamp!r}")
    for name, next_name in zip(_ENDING, (*_ENDING[1:], None), strict=True):
        if getattr(event(name), "next", None) != (evfl.NONE if next_name is None else named[next_name]):
            raise PatchError(f"Richard white dog: unexpected ending {name}: {event(name)!r}")

    # Copy only the generic warp fork, not its rejection dialogue or Richard-only schedules.
    pending, seen = [stray.main_event], set()
    while pending:
        index = pending.pop()
        if index == evfl.NONE or index in seen:
            continue
        seen.add(index)
        if index != named["Event288"]:
            pending.extend(_edges(chart.events[index]))
    if seen != {named[name] for name in _WARP}:
        raise PatchError(f"Richard white dog: unexpected warp closure: {[chart.events[i].name for i in sorted(seen)]}")

    entry_index, dog_index = len(chart.entry_points), len(chart.actors)
    dog = deepcopy(chart.actors[old_dog])
    dog.entry_point, dog.secondary_name = entry_index, f"{ENTRY}({_ARGUMENT})"
    for operation in (_STOP, _PARTICIPATE):
        if operation not in dog.actions:
            dog.actions.append(operation)
    chart.actors.append(dog)
    copied = {named[name]: len(chart.events) + i for i, name in enumerate(_COPIED)}
    overrides = {
        "Event288": "Event289",
        "Event289": "Event82",
        "Event82": "Event164",
        "Event164": "Event16",
        "Event55": "Event32",
        "Event32": "Event88",
        "Event48": "Event277",
    }
    for name in _COPIED:
        original = event(name)
        clone = deepcopy(original)
        clone.name = PREFIX + name
        if isinstance(clone, evfl.ActionEvent) and clone.actor == old_dog:
            clone.actor = dog_index
        if isinstance(clone, evfl.ForkEvent):
            clone.forks = [copied[target] for target in clone.forks]
            clone.join = copied[clone.join]
        elif name in overrides:
            clone.next = copied[named[overrides[name]]]
        elif hasattr(clone, "next"):
            clone.next = copied[clone.next] if clone.next != evfl.NONE else evfl.NONE
        else:
            raise PatchError(f"Richard white dog: unsupported copied event: {original!r}")
        chart.events.append(clone)

    fallback = len(chart.events)
    chart.events.append(
        evfl.SubFlowEvent(
            PREFIX + "AlreadyComplete",
            "",
            "StrayDog",
            params={key: evfl.Argument(key) for key in ("Animal_Dog_ActorName", "InstanceName", _ARGUMENT)},
        )
    )
    participate = len(chart.events)
    chart.events.append(
        evfl.ActionEvent(PREFIX + "Participate", dog_index, dog.actions.index(_PARTICIPATE), participate + 1)
    )
    chart.events.append(
        evfl.ActionEvent(
            PREFIX + "StopFollowing", dog_index, dog.actions.index(_STOP), copied[named["Event48"]], {"IsWaitEnd": True}
        )
    )
    check = deepcopy(completion)
    check.name, check.cases = PREFIX + "FirstOnly", [(0, fallback), (1, participate)]
    root = len(chart.events)
    chart.events.append(check)
    calls = sorted(
        i for i in reachable(chart, root) if isinstance(chart.events[i], evfl.SubFlowEvent | evfl.SubFlowSwitchEvent)
    )
    chart.entry_points.append(evfl.EntryPoint(ENTRY, root, calls))
    for name in ("Event110", "Event111", "Event133"):
        event(name).entry_point = ENTRY
    result = evfl.write(document)
    if evfl.read(result) != document:
        raise PatchError("Richard white dog: written flow does not read back")
    return result


def changes() -> FileChanges:
    return {FLOW: patch}
