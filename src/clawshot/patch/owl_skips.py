"""Optional Kaepora presentation cuts, preserving native state, map banners and flight offers.

The original first-Field/post-song presets and Deku-return quest repair remain unchanged.
Later demos retain their native identity, actors and gameplay/arrival cleanup rather than
their camera shots, animation, speech or waits. Talk NPCs retain native flag/choice branches,
clock/minigame checks, loading waits, fades and flights. Shared NPC initialization is reduced
to its native stateful no-camera entry; mask state is dispatched locally without its message
and camera wrapper. See ``plans/rounds/r30-owl-lostwoods.md`` for the per-flow audit.
"""

from dataclasses import dataclass
from functools import partial

from clawshot.formats import evfl
from clawshot.patch.plan import PatchError
from clawshot.patch.write import FileChanges

FLOW_DIR = "Event/EventFlow"
DEKU_RETURN = f"{FLOW_DIR}/Dm_SY_BancChange_EscapeDungeon.bfevfl.zs"
TALK = "EventTalk"
MESSAGE = "MessageId"
CHOICES = "ChoiceNumber"


@dataclass(frozen=True)
class OwlScene:
    flow: str
    speaker: str
    """The owl's actor in this flow; only its ``EventTalk`` actions are classified."""
    lines: tuple[str, ...]
    """Native event names of the owl's non-choice talks, all omitted."""
    offers: tuple[str, ...] = ()
    """Native event names of the owl's choice talks (flight offers), all kept."""
    shorter: tuple[tuple[str, str], ...] = ()
    """(offer, donor offer): the offer takes the donor's message, a shorter prompt with the same choices."""

    @property
    def path(self) -> str:
        return f"{FLOW_DIR}/{self.flow}.bfevfl.zs"


_OWL = "Npc_Kaepora"
_DMT = "Npc_Kaepora_DeathMountainTrail"
_LAKE = "Npc_Kaepora_LakeHylia"


def _scene(flow: str, speaker: str, lines: str, offers: str = "", shorter: tuple[tuple[str, str], ...] = ()):
    return OwlScene(flow, speaker, tuple(lines.split()), tuple(offers.split()), shorter)


SCENES: tuple[OwlScene, ...] = (
    _scene("Dm_HrlCastle_0000", _OWL, "Event11 Event12 Event15 Event33 Event34"),
    _scene("Dm_HrlField_0030", _OWL, "Event92 Event66 Event31 Event41 Event16 Event57"),
    _scene(
        "Dm_HrlField_0040",
        _OWL,
        "Event65 Event38 Event18 Event32 Event22 Event24 Event26 Event36 Event67 Event69 Event80",
    ),
    _scene(
        "Dm_HrlField_0050",
        _OWL,
        "Event31 Event30 Event56 Event23 Event18 Event28 Event24 Event39 Event47 Event69 Event71 Event96",
    ),
    _scene(
        "Dm_LostWood_0000",
        _OWL,
        "Event151 Event152 Event153 Event154 Event155 Event156 Event166 Event200 Event201 Event202 Event203 Event210"
        " Event1 Event2",
    ),
    _scene("Dm_ZoraRiver_0000", _OWL, "Event4 Event5 Event7 Event19 Event21 Event59"),
    _scene("Dm_ZoraRiver_0005", _OWL, "Event11 Event16 Event28 Event25 Event10"),
    # The first flight offer (Talk_01) takes the repeat offer's prompt (Talk_04); both ask the same yes/no.
    _scene(
        _DMT,
        _DMT,
        "Event1 Event10 Event12 Event15 Event16 Event29 Event30 Event31 Event32 Event40 Event43 Event44 Event46",
        "Event2 Event13",
        (("Event2", "Event13"),),
    ),
    # The offer after a flight (_0005) takes the first offer's prompt (_0008).
    _scene(
        _LAKE,
        _LAKE,
        "Event4 Event5 Event6 Event7 Event9 Event11 Event16 Event17 Event33 Event38",
        "Event8 Event13",
        (("Event13", "Event8"),),
    ),
)


def _successors(event: evfl.Event) -> list[int]:
    """Every event index ``event`` may continue to, a fork's join included."""
    if isinstance(event, evfl.SwitchEvent | evfl.SubFlowSwitchEvent):
        targets = [target for _, target in event.cases]
    elif isinstance(event, evfl.ForkEvent):
        targets = [*event.forks, event.join]
    elif isinstance(event, evfl.ActionEvent | evfl.JoinEvent | evfl.SubFlowEvent):
        targets = [event.next]
    else:
        targets = []
    return [target for target in targets if target != evfl.NONE]


def reachable(fc: evfl.Flowchart, start: int) -> set[int]:
    """The event indices an entry starting at ``start`` can run."""
    seen: set[int] = set()
    stack = [start]
    while stack:
        index = stack.pop()
        if index == evfl.NONE or index in seen:
            continue
        seen.add(index)
        stack.extend(_successors(fc.events[index]))
    return seen


def _owl_talks(fc: evfl.Flowchart, speaker: str) -> dict[str, int]:
    return {
        event.name: index
        for index, event in enumerate(fc.events)
        if isinstance(event, evfl.ActionEvent)
        and fc.actors[event.actor].name == speaker
        and not fc.actors[event.actor].secondary_name
        and fc.actors[event.actor].actions[event.action] == TALK
    }


def _reachable_names(fc: evfl.Flowchart) -> dict[str, set[str]]:
    return {entry.name: {fc.events[i].name for i in reachable(fc, entry.main_event)} for entry in fc.entry_points}


@dataclass(frozen=True)
class _Demo:
    keep: tuple[tuple[str, str, str], ...]
    entries: tuple[tuple[str, tuple[str, ...]], ...]


def _demo(cuts: str, *keep: tuple[str, str, str]) -> _Demo:
    names = tuple(event for event, _, _ in keep)
    return _Demo(keep, (("EntryPoint0", names), *((cut, (names[-1],)) for cut in cuts.split())))


_RESET = "EventTriggerSendReserveCameraResetMessageToPlayerCamera"
_BGM = "EventTriggerSoundStartSceneBgm"
_DEMOS = {
    "Dm_LostWood_0000": _Demo(
        (
            ("Event51", "EventCamera", _RESET),
            ("Event316", "SoundSystemActor", "EventSoundReleaseDucking"),
            ("Event52", "EventCamera", _RESET),
            ("Event287", "UISystemActor", "EventEventFadeIn"),
        ),
        (
            ("EnterFromKokiriForest", ("Event51",)),
            ("EnterFromGoronCity", ("Event316", "Event287", "Event52")),
            *((f"C0{i}", ("Event52",)) for i in range(1, 6)),
            *((f"C0{i}_kokiri", ("Event51",)) for i in range(1, 6)),
        ),
    ),
    "Dm_HrlCastle_0000": _demo(
        "C01 C02 C03 C04 C05",
        ("Event84", "SoundSystemActor", "EventSoundRequestDucking"),
        ("Event64", "Animal_Horse_Wagon", "EventGoOffstageForUser"),
        ("Event81", "Npc_Kaepora", "EventGoOffstageForUser"),
        ("Event13", "UISystemActor", "EventTriggerOpenLocationUI"),
        ("Event51", "EventWorldManagerController", "Event_ResetWindForFlowchart"),
        ("Event104", "SoundSystemActor", "EventSoundReleaseDucking"),
        ("Event53", "EventCamera", _RESET),
    ),
    "Dm_HrlField_0030": _demo(
        "C2 C3 C4 C5",
        ("Event71", "TerrainSystemActor", "EventTerrainCalcCenter"),
        ("Event5", "SoundSystemActor", _BGM),
        ("Event15", "EventCamera", _RESET),
    ),
    "Dm_HrlField_0040": _demo(
        "C1 C2 C3 C4 C6",
        ("Event85", "TerrainSystemActor", "EventTerrainCalcCenter"),
        ("Event79", "SoundSystemActor", _BGM),
    ),
    "Dm_HrlField_0050": _demo(
        "C01 C02 C03 C04 C05 C06",
        ("Event103", "Npc_Bonooru", "EventTriggerParticipateEvent"),
        ("Event104", "Npc_Pierre", "EventTriggerParticipateEvent"),
        ("Event97", "SoundSystemActor", _BGM),
        ("Event21", "EventCamera", _RESET),
    ),
    "Dm_ZoraRiver_0000": _demo(
        "C01 C02 C03 C04 C05",
        ("Event71", "Npc_Hylia_047_Child", "EventTriggerParticipateEvent"),
        ("Event77", "Npc_Kaepora", "EventTriggerSoundEnableSpMode"),
        ("Event75", "SoundSystemActor", "EventSoundChangeListenerPreset"),
        ("Event24", "SoundSystemActor", _BGM),
        ("Event0", "EventCamera", _RESET),
    ),
    "Dm_ZoraRiver_0005": _demo(
        "C01 C02 C03 C04",
        ("Event22", "Npc_Hylia_047_Child", "EventTriggerParticipateEvent"),
        ("Event30", "Npc_Kaepora", "EventTriggerSoundEnableSpMode"),
        ("Event21", "SoundSystemActor", _BGM),
        ("Event60", "EventCamera", _RESET),
    ),
}

# Only scene-local presentation may disappear. State/load/transport operations are not blanket-allowed.
_PRESENTATION = {
    "Npc_Kaepora": {
        "EventTalk",
        "EventWarpToTargetPosAndRot",
        "EventWarpToTargetActor",
        "EventTriggerLookAtObject",
        "EventLookAtObjectImmediate",
        "EventTriggerModelBind",
        "EventPlayAS",
        "EventPlayASWithClothWarp",
        "EventTriggerEmitXLink",
        "EventTriggerVoiceChangeSpVoiceMode",
        "EventNPCTurnToTarget",
        "EventTriggerChangeEmotion",
        "EventTriggerRequestLookAtTheFront",
        "EventTriggerSoundDisableSpMode",
        "EventGoOffstageForUser",
    },
    "Player_Event": {
        "EventTriggerPlayerLookAtObject",
        "EventPlayerPlayASForFlowchart",
        "EventPlayerMove",
        "EventPlayerWarpToTargetPosAndRot",
        "EventPlayerWarpToTargetActor",
        "EventPlayerTurnAndLook",
        "EventGoOffstageForUser",
        "EventPlayerWait",
    },
    "EventCamera": {
        "EventMoveToTargetPosCamera",
        "EventMoveCameraAnimationInstructionsForFlowchart",
        "EventTriggerSendKeepStateMessageToPlayerCamera",
    },
    "Npc_Navi": {
        "EventWarpToTargetActor",
        "EventNaviLookAtObject",
        "EventWarpToTargetPosAndRot",
        "EventNaviFollowPlayer",
        "EventPlayAS",
        "EventNaviMoveAroundToPlayer",
        "EventNaviRequestBallonMessage",
        "EventNaviTrailRestart",
        "EventGoOffstageForUser",
    },
    "EventSystemActor": {"EventWait"},
    "GameSystemActor": {"EventWait"},
    "DevelopEventSystemActor": {"EventDemoProductSupportComment"},
    "Dm_Locator": {"EventWarpToTargetPosAndRot", "EventWarpToTargetActor", "EventPlayAS"},
    "SoundSystemActor": {
        "EventTriggerStopInGameBgm",
        "EventTriggerStartBgmSimple",
        "EventTriggerSoundStopBGM",
        "EventSoundStartSound",
        "EventSoundChangeListenerPreset",
    },
    "PostProcessingActor": {
        "EventNorifyCutChangeForGraphics",
        "EventSetAdvancedDoFForFlowchart",
        "EventOverwriteSceneShadingParams",
    },
    "Animal_Horse_Wagon": {"EventPlayAS"},
    "EventWorldManagerController": {"Event_SetWindForFlowchart"},
}
_PRESENTATION_QUERIES = {
    ("GameDataActor", "EventQueryIsGameDataBoolExp"),
    ("GameDataActor", "EventQueryIsGameDataBool"),
    ("EventCamera", "EventQueryCameraCheckRayCastForMoveToTarget"),
    ("GameSystemActor", "EventQueryIsDistanceBetweenActorsClose"),
}


def _without_demo_presentation(document: evfl.EventFlowFile, plan: _Demo) -> bytes:
    fc = document.flowchart
    label = "Lost Woods" if fc.name == "Dm_LostWood_0000" else fc.name
    entries = dict(plan.entries)
    if (
        len(fc.entry_points) != len(entries)
        or {entry.name for entry in fc.entry_points} != entries.keys()
        or any(entry.variables for entry in fc.entry_points)
    ):
        raise PatchError(f"owl skip: changed {label} entry points")
    kept = []
    for name, performer, operation in plan.keep:
        matches = [event for event in fc.events if event.name == name]
        scale = 5.0 if fc.name in ("Dm_HrlCastle_0000", "Dm_HrlField_0030") else 0.0
        if (
            len(matches) != 1
            or not isinstance(event := matches[0], evfl.ActionEvent)
            or fc.actors[event.actor].name != performer
            or fc.actors[event.actor].secondary_name
            or fc.actors[event.actor].actions[event.action] != operation
            or (
                operation == _RESET
                and event.params
                != {
                    "CameraResetPolicy": 0,
                    "CameraResetInterpolateCountScale": scale,
                }
            )
            or (
                operation == "EventTriggerOpenLocationUI"
                and event.params
                != {
                    "LocationName": "Work/Location/HyruleCastle.game__location__Location.gyml",
                }
            )
        ):
            raise PatchError(f"owl skip: changed {label} cleanup {name}: {matches!r}")
        kept.append(event)
    keep_names = {event.name for event in kept}
    for event in fc.events:
        if isinstance(event, evfl.ActionEvent):
            actor = fc.actors[event.actor]
            operation = actor.actions[event.action]
            if event.name not in keep_names and operation not in _PRESENTATION.get(actor.name, ()):
                raise PatchError(f"owl skip: unaudited {label} effect {event.name}: {actor.name}.{operation}")
        elif isinstance(event, evfl.SwitchEvent):
            actor = fc.actors[event.actor]
            if (actor.name, actor.queries[event.query]) not in _PRESENTATION_QUERIES:
                raise PatchError(f"owl skip: unaudited {label} query {event!r}")
        elif isinstance(event, evfl.SubFlowEvent):
            if event.flowchart not in ("", fc.name) or event.entry_point not in entries or event.params is not None:
                raise PatchError(f"owl skip: unaudited {label} call {event!r}")
        elif not isinstance(event, evfl.ForkEvent | evfl.JoinEvent):
            raise PatchError(f"owl skip: unaudited {label} control flow {event!r}")
    indices = {event.name: i for i, event in enumerate(kept)}
    following = {}
    for chain in entries.values():
        for name, target in zip(chain, (*chain[1:], None), strict=True):
            if name in following and following[name] != target:
                raise PatchError(f"owl skip: conflicting {label} cleanup continuation {name}")
            following[name] = target
    for event in kept:
        target = following[event.name]
        event.next = evfl.NONE if target is None else indices[target]
    fc.events = kept
    for entry in fc.entry_points:
        entry.main_event = indices[entries[entry.name][0]]
        entry.sub_flow_events = []
    result = evfl.write(document)
    if evfl.read(result) != document:
        raise PatchError(f"owl skip: {label} cleanup failed read-back")
    return result


def _operation(fc: evfl.Flowchart, name: str, operation: str, *, query: bool = False) -> tuple[int, int]:
    matches = [i for i, actor in enumerate(fc.actors) if actor.name == name and not actor.secondary_name]
    if len(matches) != 1:
        raise PatchError(f"owl skip: expected one existing {name} binding")
    actor = matches[0]
    operations = fc.actors[actor].queries if query else fc.actors[actor].actions
    if operation not in operations:
        operations.append(operation)
    return actor, operations.index(operation)


def _init_state(fc: evfl.Flowchart) -> str:
    """The native sleeping/woke/posture gates, then native NPC flags without the shared camera/posing fork."""
    name = "ClawshotKaeporaInit"
    if any(entry.name == name for entry in fc.entry_points):
        return name
    first = len(fc.events)
    init = evfl.SubFlowEvent(
        name + "Flags",
        "InitTalk",
        "Sub_InitTalk_Npc",
        evfl.NONE,
        {"Arg_Turn": 4, "Arg_Greeting": 4, "Arg_Actor": evfl.ActorIdentifier("Npc_EventStarter")},
    )
    actor, posture = _operation(fc, "Npc_EventStarter", "EventQueryAIScheduleGetPosture", query=True)
    actor, woke = _operation(fc, "Npc_EventStarter", "EventQueryAIScheduleIsWokeUp", query=True)
    actor, sleeping = _operation(fc, "Npc_EventStarter", "EventQueryAIScheduleIsOwnerSleeping", query=True)
    fc.events.extend(
        (
            init,
            evfl.SwitchEvent(name + "Posture", actor, posture, [(0, first), (1, first), (2, first), (3, first)]),
            evfl.SwitchEvent(name + "Woke", actor, woke, [(0, first), (1, first + 1)], {"Type": 0}),
            evfl.SwitchEvent(name + "Sleeping", actor, sleeping, [(0, first + 2), (1, first)]),
        )
    )
    fc.entry_points.append(evfl.EntryPoint(name, first + 3, [first]))
    return name


def _init_flags(fc: evfl.Flowchart, event: evfl.SubFlowEvent) -> None:
    if event.params != {"Arg_Greeting": 4, "Arg_Turn": 4}:
        raise PatchError(f"owl skip: changed no-greeting initialization {event!r}")
    event.flowchart, event.entry_point, event.params = "", _init_state(fc), None


def _mask_state(fc: evfl.Flowchart, call: evfl.SubFlowSwitchEvent) -> None:
    """Native mask dispatch/flags, without shared mask messages, camera initialization or the one-frame wait."""
    if (
        [value for value, _ in call.cases] != [4205900657, 4155567800]
        or (call.params or {}).get("Arg_Turn_For_IgnoreMaskTalk") != 4
        or (call.params or {}).get("Arg_Turn_For_MaskTalk") != 4
    ):
        raise PatchError(f"owl skip: changed native mask dispatch {call!r}")
    prefix = "ClawshotKaeporaMask"

    def add(event):
        index = len(fc.events)
        fc.events.append(event)
        return index

    def action(label, actor, operation, following, params):
        performer, op = _operation(fc, actor, operation)
        return add(evfl.ActionEvent(prefix + label, performer, op, following, params))

    ignore = add(evfl.ReturnEvent(prefix + "Ignore", 4155567800))
    converse = add(evfl.ReturnEvent(prefix + "Converse", 4205900657))
    mask = action("Mask", "Npc_EventStarter", "EventTriggerForceSetMaskTalkFlag", ignore, {"value": True})
    amiibo = action("Amiibo", "Npc_EventStarter", "EventTriggerForceSetAmiiboMaskTalkFlag", ignore, {"value": True})
    truth = action("Truth", "Npc_EventStarter", "EventTriggerForceSetMaskTalkFlag", converse, {"value": True})
    actor, query = _operation(fc, "Player_Event", "EventQueryPlayerIsEquipMask", query=True)
    other = add(evfl.SwitchEvent(prefix + "AnyMask", actor, query, [(0, amiibo), (1, ignore)]))
    actor, query = _operation(fc, "Player_Event", "EventQueryPlayerIsEquipArmor", query=True)
    for armor, following in reversed(
        (
            ("Keaton", mask),
            ("Skull", mask),
            ("Spooky", mask),
            ("Bunny", mask),
            ("Goron", mask),
            ("Zora", mask),
            ("Gerudo", mask),
            ("Amiibo1", amiibo),
            ("Amiibo0", amiibo),
        )
    ):
        other = add(
            evfl.SwitchEvent(
                prefix + armor,
                actor,
                query,
                [(0, following), (1, other)],
                {"ArmorSlot": 0, "ArmorName": "Armor_Child_Mask_" + armor},
            )
        )

    def init(label, following):
        target = _init_state(fc)
        return add(evfl.SubFlowEvent(prefix + label, "", target, following))

    other = init("InitOther", other)
    no_mask = init("InitIgnore", ignore)
    truth = init("InitTruth", truth)
    start = add(
        evfl.SubFlowSwitchEvent(
            prefix + "Check",
            "NpcCommon",
            "CheckEquipmentMask",
            [(3745441359, other), (1844135360, other), (3362507297, no_mask), (488279774, truth)],
        )
    )
    call.flowchart, call.entry_point, call.params = "", prefix, None
    subflows = sorted(
        i for i in reachable(fc, start) if isinstance(fc.events[i], evfl.SubFlowEvent | evfl.SubFlowSwitchEvent)
    )
    fc.entry_points.append(evfl.EntryPoint(prefix, start, subflows))


def _travel_presentation(fc: evfl.Flowchart) -> set[int]:
    omitted = set()
    # Freeze the native list: state-only mask dispatch appends its own events.
    for i in range(len(fc.events)):
        event = fc.events[i]
        if isinstance(event, evfl.ActionEvent):
            actor = fc.actors[event.actor]
            operation = actor.actions[event.action]
            if actor.name == "Npc_EventStarter" and operation == TALK:
                if (event.params or {}).get(CHOICES) != 0:
                    raise PatchError(f"owl skip: unclassified NPC choice {event!r}")
                omitted.add(i)
            elif (actor.name, operation) in (
                ("Npc_EventStarter", "EventNPCTurnToTarget"),
                ("Player_Event", "EventPlayerPlayASForFlowchart"),
            ):
                omitted.add(i)
        elif isinstance(event, evfl.SubFlowEvent):
            if (event.flowchart, event.entry_point) == ("NpcCommon", "Npc_IsConfront_WithLinkAS"):
                if event.params != {"LinkAS": "EvtTalkYes", "NpcActor": evfl.ActorIdentifier("Npc_EventStarter")}:
                    raise PatchError(f"owl skip: changed confrontation {event!r}")
                omitted.add(i)
            elif (event.flowchart, event.entry_point) == ("InitTalk", "InitTalk"):
                _init_flags(fc, event)
        elif isinstance(event, evfl.SubFlowSwitchEvent) and (event.flowchart, event.entry_point) == (
            "NpcCommon",
            "Mask_Talk_Common_With_InitTalk_NotTalkMonolog",
        ):
            _mask_state(fc, event)
    return omitted


def omit_lines(data: bytes, scene: OwlScene) -> bytes:
    """Drop audited presentation; preserve native state, flight offers and transport."""
    document = evfl.read(data)
    fc = document.flowchart
    if fc is None or fc.name != scene.flow:
        raise PatchError(f"owl skip: {scene.path} holds no {scene.flow} flowchart")
    talks = _owl_talks(fc, scene.speaker)
    classified = {*scene.lines, *scene.offers}
    if set(talks) != classified or len(classified) != len(scene.lines) + len(scene.offers):
        raise PatchError(f"owl skip: {scene.flow}: owl talks {sorted(talks)}, classified {sorted(classified)}")
    choices = {name: (fc.events[index].params or {}).get(CHOICES) for name, index in talks.items()}
    if [name for name in scene.lines if choices[name] != 0] or [name for name in scene.offers if not choices[name]]:
        raise PatchError(f"owl skip: {scene.flow}: changed native talk choices {choices}")
    if scene.flow in _DEMOS:
        return _without_demo_presentation(document, _DEMOS[scene.flow])
    omitted = {talks[name] for name in scene.lines}
    if scene.offers:
        omitted.update(_travel_presentation(fc))
    before = _reachable_names(fc)
    omitted_names = {fc.events[index].name for index in omitted}
    if unreached := sorted(omitted_names - set().union(*before.values())):
        raise PatchError(f"owl skip: {scene.flow}: presentation {unreached} is unreachable natively")

    def resolve(index: int) -> int:
        while index in omitted:
            index = fc.events[index].next
        return index

    kept = [index for index in range(len(fc.events)) if index not in omitted]
    renumber = {old: new for new, old in enumerate(kept)}

    def target(index: int) -> int:
        index = resolve(index)
        return evfl.NONE if index == evfl.NONE else renumber[index]

    for index in kept:
        event = fc.events[index]
        if isinstance(event, evfl.ActionEvent | evfl.JoinEvent | evfl.SubFlowEvent):
            event.next = target(event.next)
        elif isinstance(event, evfl.SwitchEvent | evfl.SubFlowSwitchEvent):
            # A case holding only omitted lines ended after them: without its case the value ends here.
            cases = [(value, target(case)) for value, case in event.cases]
            event.cases = [(value, case) for value, case in cases if case != evfl.NONE]
        elif isinstance(event, evfl.ForkEvent):
            forks = [new for new in map(target, event.forks) if new != evfl.NONE]
            if not forks:
                raise PatchError(f"owl skip: {scene.flow}/{event.name}: every fork branch is an owl line")
            event.forks, event.join = forks, renumber[event.join]
    for entry in fc.entry_points:
        main = target(entry.main_event)
        if main == evfl.NONE:
            raise PatchError(f"owl skip: {scene.flow}: entry {entry.name} would start empty")
        entry.main_event = main
        entry.sub_flow_events = [renumber[index] for index in entry.sub_flow_events if index not in omitted]
    fc.events = [fc.events[index] for index in kept]

    offers = {event.name: event for event in fc.events if event.name in scene.offers}
    for name, donor in scene.shorter:
        offer, source = offers[name], offers[donor]
        mine = {k: v for k, v in offer.params.items() if k != MESSAGE}
        theirs = {k: v for k, v in source.params.items() if k != MESSAGE}
        if mine != theirs or offer.params[MESSAGE] == source.params[MESSAGE]:
            raise PatchError(f"owl skip: {scene.flow}: offer {name} cannot take {donor}'s prompt: {offer!r} {source!r}")
        offer.params = {**offer.params, MESSAGE: source.params[MESSAGE]}

    after = _reachable_names(fc)
    expected = {entry: names - omitted_names for entry, names in before.items()}
    everything = set().union(*(reachable(fc, entry.main_event) for entry in fc.entry_points))
    if after != expected or everything != set(range(len(fc.events))):
        raise PatchError(
            f"owl skip: {scene.flow}: reachable events changed beyond audited presentation: {after} {expected}"
        )
    result = evfl.write(document)
    if evfl.read(result) != document:
        raise PatchError(f"owl skip: {scene.path} does not read back as the edited flow")
    return result


def advance_skipped_field_quest(data: bytes) -> bytes:
    """The legacy skipped Field talk leaves Step02 even after the Deku return initializes Step01."""
    document = evfl.read(data)
    fc = document.flowchart
    if fc is None or fc.name != "Dm_SY_BancChange_EscapeDungeon":
        raise PatchError("owl skip: expected the native dungeon-return flowchart")
    writers = [event for event in fc.events if event.name == "Event4"]
    expected = {
        "IsWaitEnd": True,
        "ChallengeName": "Goto_HyruleCastle",
        "StepName": "Step01",
        "IsIgnoreCompletedChallenge": True,
        "IsIgnoreChallengeProgressUI": False,
    }
    if (
        len(writers) != 1
        or not isinstance(writer := writers[0], evfl.ActionEvent)
        or fc.actors[writer.actor].name != "ChallengeSystemActor"
        or fc.actors[writer.actor].actions[writer.action] != "EventExecuteProgressChallengeStep"
        or writer.params != expected
    ):
        raise PatchError(f"owl skip: changed native Deku-return quest initializer: {writers!r}")
    writer.params = {**writer.params, "StepName": "Step02"}
    result = evfl.write(document)
    if evfl.read(result) != document:
        raise PatchError("owl skip: changed dungeon-return flow failed read-back")
    return result


def changes() -> FileChanges:
    """The Kaepora skip's flow transforms, one per scene; compose with the ``kaepora`` initial values."""
    return {scene.path: partial(omit_lines, scene=scene) for scene in SCENES}
