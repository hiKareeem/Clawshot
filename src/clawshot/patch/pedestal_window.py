"""Name the already-credited pedestal item in Rauru's existing acquisition text.

Never add UI to the white-faded receipt, move a grant, or alter its once-only state.
The source-local get clone retains the existing Rauru UI and every grant verbatim.
"""

import copy
from collections.abc import Mapping, Sequence
from pathlib import Path

from clawshot.census.gifts import reachable
from clawshot.formats import evfl, msbt, sarc, zsdic
from clawshot.generate.rewards import catalog
from clawshot.patch import event_lines, get_text, gifts, keys, master_sword, text
from clawshot.patch.items import ItemActors
from clawshot.patch.plan import PatchError
from clawshot.patch.write import FileChanges

SOURCE = "Dm_SageRoom_0005"
GET = "GetPouchContentByActorName"
PREFIX = "ClawshotPedestalReceipt_"
ENTRY = PREFIX + GET
MESSAGES = "EventFlowMsg/Dm_SY_Get.msbt"
NATIVE_MESSAGE = "EventFlowMsg/Dm_SY_Get:GetMessage"
LABEL = "Clawshot_PedestalReceipt"
MESSAGE = "EventFlowMsg/Dm_SY_Get:" + LABEL
WIDTH = 40
ROWS = 2
# Our source-attribution wording, not text copied from the game. Item names use
# the existing native reward renderer, including its declined-forms tags.
HEADERS = {
    "CNzh": "也从时之台座获得：",
    "EUde": "Auch vom Zeitfels erhalten:",
    "EUen": "Also received from the Pedestal of Time:",
    "EUes": "También del Pedestal del Tiempo:",
    "EUfr": "Reçu aussi du Piédestal du Temps :",
    "EUit": "Anche dal Piedistallo del Tempo:",
    "EUnl": "Ook van het Tijdvoetstuk ontvangen:",
    "EUpl": "Otrzymano też z Postumentu Czasu:",
    "EUru": "Также с Пьедестала Времени:",
    "JPja": "時の台座からも 受け取った：",
    "KRko": "시간의 제단에서 추가로 받음:",
    "TWzh": "也從時之臺座獲得：",
    "USen": "Also received from the Pedestal of Time:",
    "USes": "También del Pedestal del Tiempo:",
    "USfr": "Reçu aussi du Piédestal du Temps :",
    "USpt": "Também do Pedestal do Tempo:",
}


def receipt(language: str, name: Sequence[msbt.Part]) -> list[msbt.Part]:
    """Explicit source attribution, two 40-cell rows per page, without truncating a reward."""
    if language not in HEADERS:
        raise PatchError(f"pedestal receipt: unsupported message locale {language!r}")
    visible = event_lines.raw_text(name)
    if not visible.strip():
        raise PatchError(f"pedestal receipt: empty reward name in {language}")
    lines = [HEADERS[language], *get_text.wrap(visible, WIDTH).split("\n")]
    if any(get_text.cells(line) > WIDTH for line in lines):
        raise PatchError(f"pedestal receipt: source heading exceeds its box in {language}")
    result: list[msbt.Part] = []
    for start in range(0, len(lines), ROWS):
        if start:
            result.append(text.PAGE_BREAK)
        result.append("\n".join(lines[start : start + ROWS]))
    return result


def _chart(data: bytes, name: str) -> evfl.EventFlowFile:
    document = evfl.read(data)
    if document.flowchart is None or document.flowchart.name != name:
        raise PatchError(f"pedestal receipt: expected {name} flowchart")
    return document


def _event(chart: evfl.Flowchart, name: str) -> evfl.Event:
    found = [event for event in chart.events if event.name == name]
    if len(found) != 1:
        raise PatchError(f"pedestal receipt: {chart.name} needs one {name}, found {found!r}")
    return found[0]


def _entry(chart: evfl.Flowchart, name: str) -> evfl.EntryPoint:
    found = [entry for entry in chart.entry_points if entry.name == name]
    if len(found) != 1:
        raise PatchError(f"pedestal receipt: missing or ambiguous {chart.name}:{name}")
    return found[0]


def _operation(chart: evfl.Flowchart, event: evfl.Event) -> tuple[str, str]:
    if not isinstance(event, evfl.ActionEvent | evfl.SwitchEvent):
        return "", ""
    actor = chart.actors[event.actor]
    return actor.name, actor.actions[event.action] if isinstance(event, evfl.ActionEvent) else actor.queries[
        event.query
    ]


def _qualify_door(chart: evfl.Flowchart, actor: str) -> None:
    """An altered boot must fail before writing a seed, never silently lose its receipt."""
    named = {event.name: index for index, event in enumerate(chart.events)}
    gate = _event(chart, "Event23")
    if (
        _entry(chart, "DoorOfTime_Draw").main_event != named[gate.name]
        or _operation(chart, gate) != ("GameDataActor", "EventQueryHavePlayedEvent")
        or gate.params != {"EventName": "Dm_TimeTemple_0040"}
        or set(dict(gate.cases)) != {0, 1}
    ):
        raise PatchError(f"pedestal receipt: first/repeat admission differs: {gate!r}")
    for name, banc, boot in (
        ("Event97", "SageRoom", "SageRoom_MeetGanondorf"),
        ("Event144", "SageRoom", "SageRoom_MeetRauru"),
        ("Event96", "Market_Adult", "Market_Adult_AllSage_Start"),
    ):
        event = _event(chart, name)
        if _operation(chart, event) != ("GameSystemActor", "EventReserveBancChange") or any(
            (event.params or {}).get(key) != value for key, value in {"NextBanc": banc, "BootEventName": boot}.items()
        ):
            raise PatchError(f"pedestal receipt: no guaranteed Rauru handoff: {event!r}")
    if named["Event97"] not in reachable(chart, dict(gate.cases)[1]):
        raise PatchError("pedestal receipt: first pull no longer reserves the capture boot")
    if named["Event115"] in reachable(chart, dict(gate.cases)[0]):
        raise PatchError("pedestal receipt: repeat path reaches the pedestal grant")
    era, age = _event(chart, "Event98"), _event(chart, "Event103")
    if (
        not isinstance(era, evfl.SubFlowEvent)
        or era.flowchart != "ReplaceEquipmentForEraChange"
        or era.next != named["Event103"]
        or _operation(chart, age) != ("GameDataActor", "EventTriggerSetGameDataBool")
        or (age.params or {}).get("GameDataName") != "Sequence_IsChildhood"
        or (age.params or {}).get("Value") is not False
        or age.next != named["Event144"]
    ):
        raise PatchError(f"pedestal receipt: age/ownership handoff differs: {era!r}, {age!r}")
    reaches = {named["Event98"]: True, evfl.NONE: False}
    visiting = set()

    def reaches_era(index: int) -> bool:
        if index in reaches:
            return reaches[index]
        if index in visiting:
            return False
        visiting.add(index)
        edges = keys._edges(chart.events[index])
        result = bool(edges) and all(reaches_era(target) for target in edges)
        visiting.remove(index)
        reaches[index] = result
        return result

    if not reaches_era(named["Event115"]):
        raise PatchError("pedestal receipt: grant does not reach the native age/Rauru handoff")
    before_era = reachable(chart, named["Event115"]) - reachable(chart, named["Event98"])
    grants = [chart.events[index] for index in before_era]
    if not any(
        _operation(chart, event) == ("PouchSystemActor", "EventTriggerAddOrRemovePouchContent")
        and (event.params or {}).get("Actor") == actor
        and (event.params or {}).get("Num") == 1
        and (event.params or {}).get("IsGetEvent") is False
        for event in grants
    ) or any(isinstance(event, evfl.SubFlowEvent) for event in grants):
        raise PatchError("pedestal receipt: opaque or interactive pedestal grant; keep its atomic ownership timing")
    if _entry(chart, "SageRoom_MeetRauru").main_event != named["Event142"]:
        raise PatchError("pedestal receipt: Rauru boot entry differs")
    for before, after in (("Event142", "Event95"), ("Event95", "Event101"), ("Event101", "Event96")):
        if getattr(_event(chart, before), "next", None) != named[after]:
            raise PatchError(f"pedestal receipt: Rauru get may be bypassed at {before}; no silent configuration")
    for name, target in (("Event95", "Dm_SageRoom_0000"), ("Event101", SOURCE)):
        event = _event(chart, name)
        if (
            _operation(chart, event) != ("EventSystemActor", "EventTransition")
            or (event.params or {}).get("EventName") != target
        ):
            raise PatchError(f"pedestal receipt: missing native Rauru get (compile before first-pull skip): {event!r}")


# Native CheckUIMessageTargetActorName results; the other seven admitted sage
# rewards use DefaultGetMessage (r11-ocarina, native actor-graph/EVFL study).
STONE_GET_PINS = {"Item_Stone_Fire": 7, "Item_Stone_Water": 8}


def _path_counts(
    chart: evfl.Flowchart,
    entry_name: str,
    *,
    reward: str | None = None,
    message: str = NATIVE_MESSAGE,
    cut_grant: int | None = None,
) -> frozenset[tuple[int, int]]:
    """Waited receipt / source-add counts on every selected terminating path.

    Forks execute all arms, not one alternative. Unknown switch results include
    the implicit return; local calls retain their continuations. Saturating at
    two keeps the proof bounded: zero/one/multiple is all admission needs.
    """
    zero = frozenset({(0, 0)})
    memo = {}
    active = set()

    def combine(left, right):
        return frozenset((min(2, a + c), min(2, b + d)) for a, b in left for c, d in right)

    def resolved(value):
        if isinstance(value, evfl.Argument):
            if str(value) != "ActorName" or reward is None:
                raise PatchError(f"pedestal receipt: unqualified get argument {value!r}")
            return reward
        return value

    def walk(index, stop=evfl.NONE):
        if index in (evfl.NONE, stop):
            return zero
        key = index, stop
        if key in memo:
            return memo[key]
        if key in active:
            raise PatchError("pedestal receipt: cyclic selected get/cut path; cannot guarantee one receipt")
        active.add(key)
        event = chart.events[index]
        params = getattr(event, "params", None) or {}
        if isinstance(event, evfl.ForkEvent):
            if event.join == evfl.NONE or not isinstance(chart.events[event.join], evfl.JoinEvent):
                raise PatchError("pedestal receipt: unqualified acquisition fork join")
            counts = zero
            for branch in event.forks:
                counts = combine(counts, walk(branch, event.join))
            result = combine(counts, walk(event.join, stop))
        elif isinstance(event, evfl.SwitchEvent):
            actor = chart.actors[event.actor]
            operation = actor.queries[event.query]
            cases = dict(event.cases)
            if len(cases) != len(event.cases):
                raise PatchError("pedestal receipt: duplicate selected dispatch result")
            if reward is not None and (actor.name, operation) == (
                "PouchSystemActor",
                "EventQueryCheckUIMessageTargetActorName",
            ):
                pin = STONE_GET_PINS.get(reward, 0)
                if pin not in cases:
                    raise PatchError(f"pedestal receipt: missing selected get dispatch {pin}")
                targets = (cases[pin],)
            else:
                # The known native Bool expression is total on 0/1. Other
                # query contracts are opaque, so an omitted result may return.
                targets = tuple(cases.values())
                if (actor.name, operation) != ("GameDataActor", "EventQueryIsGameDataBoolExp") or not {
                    0,
                    1,
                } <= cases.keys():
                    targets += (evfl.NONE,)
            result = frozenset().union(*(walk(target, stop) for target in targets))
        elif isinstance(event, evfl.SubFlowEvent):
            if index == cut_grant:
                counts = frozenset({(0, 1)})
            elif event.flowchart in ("", chart.name):
                if "ActorName" in params and resolved(params["ActorName"]) != reward:
                    raise PatchError("pedestal receipt: selected get changes its reward argument")
                counts = walk(_entry(chart, event.entry_point).main_event)
            else:
                raise PatchError(f"pedestal receipt: opaque selected get/cut call {event!r}")
            result = combine(counts, walk(event.next, stop))
        elif isinstance(event, evfl.ActionEvent | evfl.JoinEvent):
            receipts = grants = 0
            operation = _operation(chart, event)
            if cut_grant is not None and operation == ("PouchSystemActor", "EventTriggerAddOrRemovePouchContent"):
                raise PatchError("pedestal receipt: unqualified direct grant in selected Rauru cut")
            if isinstance(event, evfl.ActionEvent) and reward is not None:
                if operation == ("SystemTextNPC", "EventTalk") and params.get("MessageId") == message:
                    if params.get("IsWaitEnd") is not True:
                        raise PatchError("pedestal receipt: selected acquisition text is not waited")
                    receipts = 1
                if (
                    operation == ("PouchSystemActor", "EventTriggerSetForGetWindow")
                    and resolved(params.get("Actor")) != reward
                ):
                    raise PatchError("pedestal receipt: selected get changes its message target")
                if operation == ("PouchSystemActor", "EventTriggerAddOrRemovePouchContent"):
                    if resolved(params.get("Actor")) != reward or params.get("Num") != 1:
                        raise PatchError("pedestal receipt: unqualified selected reward grant")
                    grants = 1
            result = combine(frozenset({(receipts, grants)}), walk(event.next, stop))
        elif isinstance(event, evfl.ReturnEvent):
            result = zero
        else:
            raise PatchError(f"pedestal receipt: unqualified selected return dispatch {event!r}")
        active.remove(key)
        memo[key] = result
        return result

    return walk(_entry(chart, entry_name).main_event)


def _qualify_cut(chart: evfl.Flowchart) -> None:
    grant = chart.events.index(_event(chart, "Event48"))
    counts = _path_counts(chart, "Shine_Get_C18", cut_grant=grant)
    if counts != {(0, 1)}:
        raise PatchError(f"pedestal receipt: selected Rauru cut must call its grant exactly once, found {counts!r}")


def _qualify_get(chart: evfl.Flowchart, reward: str) -> None:
    # This ordinary get opens its message before adding the reward, even when
    # HavePlayedGetEvent is already true. Do not append only to a first-time caption.
    wrapper = chart.events[_entry(chart, GET).main_event]
    target = chart.events[_entry(chart, "GetPouchContent").main_event]
    opened = chart.events[target.next] if isinstance(target, evfl.ActionEvent) and target.next != evfl.NONE else None
    default = chart.events[_entry(chart, "DefaultGetMessage").main_event]
    if (
        not isinstance(wrapper, evfl.SubFlowEvent)
        or (wrapper.flowchart or chart.name, wrapper.entry_point) != (keys.POUCH, "GetPouchContent")
        or (wrapper.params or {}).get("ActorName") != evfl.Argument("ActorName")
        or _operation(chart, target) != ("PouchSystemActor", "EventTriggerSetForGetWindow")
        or (target.params or {}).get("Actor") != evfl.Argument("ActorName")
        or not isinstance(opened, evfl.SubFlowEvent)
        or (opened.flowchart or chart.name, opened.entry_point) != (keys.POUCH, "OpenGetWindow")
        or _operation(chart, default) != ("SystemTextNPC", "EventTalk")
        or (default.params or {}).get("MessageId") != NATIVE_MESSAGE
        or (default.params or {}).get("IsWaitEnd") is not True
    ):
        raise PatchError("pedestal receipt: no guaranteed ordinary Rauru acquisition message; configuration refused")
    counts = _path_counts(chart, GET, reward=reward)
    if counts != {(1, 1)}:
        raise PatchError(f"pedestal receipt: selected get must wait one receipt and add once on every path: {counts!r}")


def _clone_get(chart: evfl.Flowchart, reward: str) -> str:
    """Specialize only this source's local call closure; never change another get."""
    copies: dict[str, str] = {}

    def clone(entry_name: str) -> str:
        if entry_name in copies:
            return copies[entry_name]
        target = PREFIX + entry_name
        copies[entry_name] = target
        entry = _entry(chart, entry_name)
        replacements = {}
        for index in sorted(reachable(chart, entry.main_event)):
            event = chart.events[index]
            if isinstance(event, evfl.SubFlowEvent | evfl.SubFlowSwitchEvent) and event.flowchart in ("", keys.POUCH):
                changed = copy.deepcopy(event)
                changed.entry_point = clone(event.entry_point)
                replacements[event.name] = changed
            elif (
                _operation(chart, event) == ("SystemTextNPC", "EventTalk")
                and (event.params or {}).get("MessageId") == NATIVE_MESSAGE
            ):
                changed = copy.deepcopy(event)
                changed.params["MessageId"] = MESSAGE
                replacements[event.name] = changed
        gifts._clone_entry(chart, entry_name, replacements, name=target)
        return target

    result = clone(GET)
    counts = _path_counts(chart, result, reward=reward, message=MESSAGE)
    if counts != {(1, 1)}:
        raise PatchError(f"pedestal receipt: cloned selected get has no exactly-once presentation: {counts!r}")
    return result


def _frozen(before: evfl.EventFlowFile, after: evfl.EventFlowFile):
    encoded = evfl.write(after)
    if evfl.read(encoded) != after:
        raise PatchError("pedestal receipt: edited source does not read back")

    def transform(data: bytes) -> bytes:
        if evfl.read(data) != before:
            raise PatchError("pedestal receipt: source changed after compilation")
        return encoded

    return transform


def changes(
    romfs: str | Path,
    placements: Mapping[str, str],
    actors: ItemActors,
    *,
    prior_changes: Sequence[FileChanges] = (),
    location_actors: Mapping[str, str] | None = None,
) -> FileChanges:
    if master_sword.PEDESTAL not in placements:
        raise PatchError("pedestal receipt: missing pedestal placement")
    actor = (location_actors or {}).get(master_sword.PEDESTAL) or actors.actor(placements[master_sword.PEDESTAL])
    if actor == master_sword.MASTER:
        return {}
    root = Path(romfs)
    dictionaries = zsdic.Dictionaries.from_romfs(root)

    def read(path: str) -> bytes:
        data = dictionaries.decompress(path, (root / path).read_bytes())
        for step in prior_changes:
            if path in step:
                data = step[path](data)
        return data

    _qualify_door(_chart(read(master_sword.DOOR), "DoorOfTime").flowchart, actor)
    source_path, pouch_path = keys.flow_path(SOURCE), keys.flow_path(keys.POUCH)
    source_before, pouch_before = _chart(read(source_path), SOURCE), _chart(read(pouch_path), keys.POUCH)
    source, pouch = copy.deepcopy(source_before), copy.deepcopy(pouch_before)
    grant = _event(source.flowchart, "Event48")
    reward_actors = {slot["actor"] for slot in catalog()["slots"].values()}
    if (
        not isinstance(grant, evfl.SubFlowEvent)
        or (grant.flowchart, grant.entry_point) != (keys.POUCH, GET)
        or (grant.params or {}).get("ActorName") not in reward_actors
    ):
        raise PatchError(f"pedestal receipt: Rauru has no qualified native reward window: {grant!r}")
    _qualify_cut(source.flowchart)
    _qualify_get(pouch.flowchart, grant.params["ActorName"])
    grant.entry_point = _clone_get(pouch.flowchart, grant.params["ActorName"])
    result = {source_path: _frozen(source_before, source), pouch_path: _frozen(pouch_before, pouch)}
    name_key = event_lines._text_key(root, actor, dictionaries)
    languages = text.languages(root)
    if set(languages) != set(HEADERS):
        raise PatchError(f"pedestal receipt: expected all 16 locales, found {languages!r}")
    for language in languages:
        path = text.archive_path(language)
        archive = sarc.read(read(path))
        if MESSAGES not in archive or text.POUCH_TEXT not in archive:
            raise PatchError(f"pedestal receipt: missing reward message tables in {language}")
        messages = msbt.read(archive[MESSAGES])
        if "GetMessage" not in messages.messages:
            raise PatchError(f"pedestal receipt: no native acquisition message in {language}")
        name = text.item_name(msbt.read(archive[text.POUCH_TEXT]), name_key)
        parts = [*messages.messages["GetMessage"], text.PAGE_BREAK, *receipt(language, name)]
        result[path] = text.add_messages({MESSAGES: {LABEL: parts}})
    return result
