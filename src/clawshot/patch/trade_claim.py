"""First-receipt native Claim wait; internal until the complete trade option is integrated."""

from collections.abc import Callable
from functools import partial
from pathlib import Path

from clawshot.census.gifts import FLOW_VERSIONS, flow_files
from clawshot.formats import byml, evfl, zsdic
from clawshot.patch import gifts, trade_handins, trade_hatch, trade_receipts
from clawshot.patch.gamedata import GAME_DATA_LIST
from clawshot.patch.plan import PatchError
from clawshot.patch.write import FileChanges

CLAIM = "Item_ClaimCheck"
STARTED = "Clawshot.Trade.ClaimWaitStarted"
TIMESTAMP = "GetSwordBigGoron_ElapsedTime"
PRODUCER = "Dm_DeathMtTrail_0050"
BIGGORON = "Npc_Goron_Biggoron_Adult"
_PREFIX = "ClawshotClaim"
_ELAPSED = {
    "Event82": 72,
    "Event71": 72,
    "Event115": 72,
    "Event116": 72,
    "Event120": 60,
    "Event121": 36,
    "Event114": 12,
    "Event136": 60,
    "Event140": 36,
    "Event141": 12,
}


def _read(data: bytes, flow: str) -> evfl.EventFlowFile:
    document = evfl.read(data)
    if document.flowchart is None or document.flowchart.name != flow:
        raise PatchError(f"{flow}: unexpected Claim wait flowchart")
    if any(event.name.startswith(_PREFIX) for event in document.flowchart.events):
        raise PatchError(f"{flow}: Claim wait adapter already applied")
    return document


def _write(document: evfl.EventFlowFile, first: int) -> bytes:
    for index in range(first, len(document.flowchart.events)):
        document.flowchart.events[index].name = f"{_PREFIX}{index}"
    encoded = evfl.write(document)
    if evfl.read(encoded) != document:
        raise PatchError(f"{document.name}: Claim wait does not round-trip")
    return encoded


def _bool(chart: evfl.Flowchart, field: str, yes: int, no: int) -> int:
    return trade_handins._query(
        chart,
        "GameDataActor",
        "EventQueryIsGameDataBool",
        {"GameDataName": field, "Index": -1},
        [(0, yes), (1, no)],
    )


def _initialize(chart: evfl.Flowchart, continuation: int) -> int:
    actor = trade_handins._actor(chart, "GameDataActor")
    marked = len(chart.events)
    chart.events.append(
        evfl.ActionEvent(
            f"{_PREFIX}{marked}",
            actor,
            trade_handins._slot(chart.actors[actor].actions, "EventTriggerSetGameDataBool"),
            continuation,
            {"GameDataName": STARTED, "Index": -1, "Value": True},
        )
    )
    stamped = len(chart.events)
    chart.events.append(
        evfl.ActionEvent(
            f"{_PREFIX}{stamped}",
            actor,
            trade_handins._slot(chart.actors[actor].actions, "EventTriggerSetDayTimeStruct"),
            marked,
            {"GameDataName": TIMESTAMP},
        )
    )
    return _bool(chart, STARTED, continuation, stamped)


def receipt_transform(flow: str, commits: tuple[str, ...]) -> Callable[[bytes], bytes]:
    """Compose after compiled grants/hatch captures; stock alone cannot start a wait."""

    def transform(data: bytes) -> bytes:
        document = _read(data, flow)
        chart = document.flowchart
        first = len(chart.events)
        if not any(actor.name == "GameDataActor" and not actor.secondary_name for actor in chart.actors):
            chart.actors.append(evfl.Actor("GameDataActor"))
        for index in trade_receipts.grant_sites(chart, commits, CLAIM):
            trade_receipts.capture(chart, index, CLAIM, partial(_initialize, chart), prefix=_PREFIX)
        return _write(document, first)

    return transform


def timestamp_cutover(data: bytes) -> bytes:
    """A later Eyedrops hand-over must neither start nor restart the Claim wait."""
    document = _read(data, PRODUCER)
    chart = document.flowchart
    writers = []
    for index, event in enumerate(chart.events):
        if not isinstance(event, evfl.ActionEvent):
            continue
        actor = chart.actors[event.actor]
        if actor.actions[event.action] == "EventTriggerSetDayTimeStruct":
            writers.append((index, event, actor))
    if len(writers) != 1:
        raise PatchError(f"{PRODUCER}: expected one native timestamp writer: {writers}")
    index, event, actor = writers[0]
    if actor.name != "GameDataActor" or event.name != "Event63" or event.params != {"GameDataName": TIMESTAMP}:
        raise PatchError(f"{PRODUCER}: native Claim timestamp writer differs: {event}")
    trade_handins._redirect(chart, index, event.next)
    return _write(document, len(chart.events))


def wait_transform(data: bytes) -> bytes:
    """Preserve native waiting dialogue/scenes; gate every final grant on its own receipt."""
    document = _read(data, BIGGORON)
    chart = document.flowchart
    first = len(chart.events)
    named = {event.name: index for index, event in enumerate(chart.events)}
    if len(named) != first:
        raise PatchError(f"{BIGGORON}: duplicate event names")
    checks, _ = trade_handins.load()
    done = checks["DMT Biggoron"].flag
    observed = {}
    for event in chart.events:
        if not isinstance(event, evfl.SwitchEvent):
            continue
        actor = chart.actors[event.actor]
        params = event.params or {}
        if actor.name == "GameDataActor" and actor.queries[event.query] == "EventQueryCheckElapsedTime":
            if params.get("GameDataName") != TIMESTAMP or params.get("ElapsedMinute") != 0:
                raise PatchError(f"{BIGGORON}: unexpected native elapsed-time query: {event}")
            observed[event.name] = params.get("ElapsedHour")
    if observed != _ELAPSED:
        raise PatchError(f"{BIGGORON}: native Claim wait readers differ: {observed}")
    for name in ("Event49", "Event238"):
        event = chart.events[named[name]]
        if (
            not isinstance(event, evfl.SwitchEvent)
            or chart.actors[event.actor].name != "GameDataActor"
            or chart.actors[event.actor].queries[event.query] != "EventQueryIsGameDataBoolExp"
            or event.params != {"GameDataName": "SubEvent_GetSwordBigGoron_IsCompleted_Exp"}
        ):
            raise PatchError(f"{BIGGORON}/{name}: completion conversation route differs: {event}")
        event.query = trade_handins._slot(chart.actors[event.actor].queries, "EventQueryIsGameDataBool")
        event.params = {"GameDataName": done, "Index": -1}

    # Talk enters the existing completed/waiting conversation subtree, including native
    # camera/init subflows. All other normal talk keeps its original entry and behavior.
    talk = chart.entry_point("Talk")
    claim_talk = named["Event238"]
    waiting = _bool(chart, STARTED, claim_talk, talk.main_event)
    waiting = trade_handins._stock(chart, CLAIM, waiting, talk.main_event)
    talk.main_event = _bool(chart, done, claim_talk, waiting)

    shown = chart.entry_point("SubEvent_GetSwordBigGoron_Step11")
    started = _bool(chart, STARTED, shown.main_event, evfl.NONE)
    shown.main_event = trade_handins._stock(chart, CLAIM, started, evfl.NONE)

    grant_index = named["Event123"]
    grant = chart.events[grant_index]
    if not isinstance(grant, evfl.SubFlowEvent) or (grant.flowchart, grant.entry_point) != (
        "Dm_SY_GetInEvent",
        "GetInEventItemSwordBiggoron",
    ):
        raise PatchError(f"{BIGGORON}: final grant boundary differs: {grant}")
    # Direct grant edges must be guarded too, not just the normal ShowItem path.
    boundary = len(chart.events)
    ready = trade_handins._query(
        chart,
        "GameDataActor",
        "EventQueryCheckElapsedTime",
        {"GameDataName": TIMESTAMP, "ElapsedHour": 72, "ElapsedMinute": 0},
        [(0, grant_index), (1, evfl.NONE)],
    )
    ready = _bool(chart, STARTED, ready, evfl.NONE)
    ready = trade_handins._stock(chart, CLAIM, ready, evfl.NONE)
    ready = _bool(chart, done, evfl.NONE, ready)
    trade_handins._redirect(chart, grant_index, ready, limit=boundary)
    return _write(document, first)


def build(romfs: str | Path, *, enabled: bool = False) -> FileChanges:
    """Internal opt-in composition; disabled output does not read or alter native save data."""
    if not enabled:
        return {}
    root = Path(romfs)
    dictionaries = zsdic.Dictionaries.from_romfs(root)
    versions = byml.read(dictionaries.decompress(FLOW_VERSIONS, (root / FLOW_VERSIONS).read_bytes()))["Versions"]
    paths = flow_files(root, versions)
    return {
        GAME_DATA_LIST: gifts.game_data_transform([STARTED]),
        paths[PRODUCER]: timestamp_cutover,
        paths[BIGGORON]: wait_transform,
        **{paths[flow]: receipt_transform(flow, commits) for flow, commits in trade_hatch.COMMITS.items()},
    }
