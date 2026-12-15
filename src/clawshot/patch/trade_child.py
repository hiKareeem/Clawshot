"""Child Cucco/Letter sources and a Castle-only Malon instance.

The native source flow/event and placement Hash remain stable. The other Malon
instances retain their original pack, schedule and dialogue, including the Ranch song.
"""

from collections.abc import Callable, Mapping
from copy import deepcopy
from dataclasses import dataclass
from functools import partial
from pathlib import Path

from clawshot.census.gifts import reachable
from clawshot.census.hints import flow_path
from clawshot.formats import byml, evfl, sarc, zsdic
from clawshot.patch import door_stage, gifts, receive_event, saria_farewell, trade_handins, trade_receipts
from clawshot.patch.actor_packs import actor_member
from clawshot.patch.gamedata import GAME_DATA_LIST
from clawshot.patch.plan import PatchError
from clawshot.patch.write import FileChanges, NewFile
from clawshot.save import key

MALON = "Npc_Hylia_Malon_Child"
CASTLE_MALON = "Npc_Hylia_Malon_Child_Trade"
SOURCE_FLOW = "ClawshotTradeChildMalon"
PLACEMENT = "Banc/HyruleCastle/HyruleCastle_Static.bcett.byml.zs"
MALON_HASH = 3576280271882277111
HIDDEN = "Clawshot.Trade.ChildMalonRetired"
AFTER_HATCH = "Goto_HyruleCastle_IsAfter_Step03_02_Exp"
CHECKS = (
    trade_handins.Check(
        "HC Malon Egg",
        "Goto_HyruleCastle",
        "Event35",
        "ActorName",
        "Item_WeirdEgg",
        "Dm_SY_GetInEvent",
        "GetInEvent_NotTurn",
        (),
    ),
    trade_handins.Check(
        "HC Zeldas Letter",
        "Dm_HrlCastle_0050",
        "Event59",
        "ActorName",
        "Item_ZeldaLetter",
        "Dm_SY_GetInEvent",
        "GetInEvent_Zeldaletter",
        (),
    ),
)
SETTINGS = "RSDB/EventSetting.Product.111.rstbl.byml.zs"
ANALYZED = "RSDB/GameAnalyzedEventInfo.Product.111.rstbl.byml.zs"
ENTRIES = ("Npc_Hylia_Malon_Child_C1_T", "Npc_Hylia_Malon_Child_DC1_NN")
PROGRESS = {
    "Goto_HyruleCastle": {
        "Event14": ("Goto_HyruleCastle", "Step02"),
        "Event30": ("Goto_HyruleCastle", "Complete"),
        "Event51": ("Goto_HyruleCastle", "Step02_01"),
        "Event88": ("Goto_HyruleCastle", "Step03_02"),
    },
    "Dm_HrlCastle_0020": {"Event121": ("Goto_HyruleCastle", "Step04")},
    "Dm_SY_BancChange_EscapeDungeon": {"Event4": ("Goto_HyruleCastle", "Step01")},
    "DoorOfTime": {"Event62": ("Get_StoneOfFire", "KakarikoVillageNpc")},
    "Get_StoneOfFire": {"Event152": ("Get_StoneOfFire", "DeathMtTrailIn")},
}


def before_flag(quest: str, step: str) -> str:
    return f"Clawshot.Trade.ChildBefore.{quest}.{step}"


def _encode(document: evfl.EventFlowFile) -> bytes:
    encoded = evfl.write(document)
    if evfl.read(encoded) != document:
        raise PatchError(f"{document.name}: child trade flow does not round-trip")
    return encoded


def _chart(document: evfl.EventFlowFile, name: str) -> evfl.Flowchart:
    if document.flowchart is None or document.flowchart.name != name:
        raise PatchError(f"{name}: child trade flowchart differs")
    return document.flowchart


def _named(chart: evfl.Flowchart, name: str) -> int:
    found = [i for i, event in enumerate(chart.events) if event.name == name]
    if len(found) != 1:
        raise PatchError(f"{chart.name}: expected one {name}, found {len(found)}")
    return found[0]


def _rename(value: object) -> object:
    if isinstance(value, evfl.ActorIdentifier):
        return evfl.ActorIdentifier(CASTLE_MALON, value.secondary_name) if value.name == MALON else value
    if isinstance(value, evfl.Argument):
        return value
    if isinstance(value, str):
        return CASTLE_MALON if value == MALON else value
    if isinstance(value, dict):
        return {name: _rename(member) for name, member in value.items()}
    if isinstance(value, list):
        return [_rename(member) for member in value]
    return value


def _bind_malon(chart: evfl.Flowchart) -> None:
    count = 0
    for actor in chart.actors:
        if actor.name == MALON:
            actor.name = CASTLE_MALON
            count += 1
    if count != 1:
        raise PatchError(f"{chart.name}: expected one Castle Malon binding, found {count}")
    for event in chart.events:
        if getattr(event, "params", None) is not None:
            event.params = _rename(event.params)


def source_transform(check: trade_handins.Check, reward: str, *, bind_malon: bool = False) -> Callable[[bytes], bytes]:
    def transform(data: bytes) -> bytes:
        document = evfl.read(data)
        chart = _chart(document, check.flow)
        at = _named(chart, check.grant)
        grant = chart.events[at]
        if (
            not isinstance(grant, evfl.SubFlowEvent)
            or (grant.flowchart, grant.entry_point) != (check.wrapper_flow, check.wrapper_entry)
            or (grant.params or {}).get(check.param) != check.vanilla
        ):
            raise PatchError(f"{check.name}: child source grant differs: {grant}")
        grant.params[check.param] = reward
        trade_receipts.global_actor(chart, "PouchSystemActor")
        actor = trade_handins._actor(chart, "GameDataActor")
        done = len(chart.events)
        chart.events.append(
            evfl.ActionEvent(
                f"ClawshotChild{done}",
                actor,
                trade_handins._slot(chart.actors[actor].actions, "EventTriggerSetGameDataBool"),
                grant.next,
                {"GameDataName": check.flag, "Index": -1, "Value": True},
            )
        )
        grant.next = done
        first = len(chart.events)
        admitted = trade_handins._admission(chart, check, reward, at, evfl.NONE)
        trade_handins._redirect(chart, at, admitted, limit=first)
        if check == CHECKS[0]:
            old = chart.events[_named(chart, "Event41")]
            if not isinstance(old, evfl.SwitchEvent) or old.params != {
                "GameDataName": "Goto_HyruleCastle_IsAfter_Step02_01_Exp"
            }:
                raise PatchError(f"child Malon: native source gate differs: {old}")
            old.query = trade_handins._slot(chart.actors[old.actor].queries, "EventQueryIsGameDataBool")
            old.params = {"GameDataName": check.flag, "Index": -1}
            # The old source always gave an Egg. A shuffled reward is not a hatch receipt.
            start = _named(chart, "Event46")
            event = chart.events[start]
            if (
                not isinstance(event, evfl.ActionEvent)
                or chart.actors[event.actor].name != "ChallengeSystemActor"
                or chart.actors[event.actor].actions[event.action] != "EventExecuteProgressChallengeStep"
                or (event.params or {}).get("ChallengeName") != "Goto_HyruleCastle"
                or (event.params or {}).get("StepName") != "Step03"
            ):
                raise PatchError(f"child Malon: native hatch initializer differs: {event}")
            trade_handins._redirect(chart, start, event.next)
            if bind_malon:
                _bind_malon(chart)
        return _encode(document)

    return transform


def progress_transform(flow: str, writes: Mapping[str, tuple[str, str]]) -> Callable[[bytes], bytes]:
    def transform(data: bytes) -> bytes:
        document = evfl.read(data)
        chart = _chart(document, flow)
        for name, (quest, step) in writes.items():
            at = _named(chart, name)
            event = chart.events[at]
            allowed_steps = (step,)
            if (flow, name, quest, step) == (
                "Dm_SY_BancChange_EscapeDungeon",
                "Event4",
                "Goto_HyruleCastle",
                "Step01",
            ):
                # Kaepora's fast-start writer runs first and advances the native initializer.
                allowed_steps = (step, "Step02")
            if (
                not isinstance(event, evfl.ActionEvent)
                or chart.actors[event.actor].name != "ChallengeSystemActor"
                or chart.actors[event.actor].actions[event.action] != "EventExecuteProgressChallengeStep"
                or (event.params or {}).get("ChallengeName") != quest
                or event.params.get("StepName") not in allowed_steps
            ):
                raise PatchError(f"{flow}/{name}: child progress boundary differs: {event}")
            first = len(chart.events)
            guard = trade_handins._query(
                chart,
                "GameDataActor",
                "EventQueryIsGameDataBoolExp",
                {"GameDataName": before_flag(quest, event.params["StepName"])},
                [(0, at), (1, event.next)],
            )
            trade_handins._redirect(chart, at, guard, limit=first)
        return _encode(document)

    return transform


def handin_transform(flow: str, entry: str, item: str, *, completed: str | None = None) -> Callable[[bytes], bytes]:
    def transform(data: bytes) -> bytes:
        document = evfl.read(data)
        chart = _chart(document, flow)
        root = chart.entry_point(entry)
        guard = trade_handins._stock(chart, item, root.main_event, evfl.NONE)
        if completed is not None:
            guard = trade_handins._query(
                chart,
                "GameDataActor",
                "EventQueryIsGameDataBool",
                {"GameDataName": completed, "Index": -1},
                [(0, evfl.NONE), (1, guard)],
            )
        root.main_event = guard
        return _encode(document)

    return transform


def gate_transform(data: bytes) -> bytes:
    """Change only the outer gate's acquired-item history; native capture and payment stay intact."""
    document = evfl.read(data)
    chart = _chart(document, "Npc_Hylia_Soldier_009_Child")
    event = chart.events[_named(chart, "Event6")]
    if (
        not isinstance(event, evfl.SwitchEvent)
        or chart.actors[event.actor].name != "GameDataActor"
        or chart.actors[event.actor].queries[event.query] != "EventQueryIsGameDataBool"
        or event.params != {"Index": -1, "GameDataName": "IsGet.Item_WeirdEgg"}
    ):
        raise PatchError(f"child trade: outer gate history predicate differs: {event}")
    event.params["GameDataName"] = "IsGet.Item_AlarmCucco"
    return _encode(document)


def definitions_transform(data: bytes) -> bytes:
    document = byml.load(gifts.game_data_transform(tuple(check.flag for check in CHECKS))(data))
    tree = document.root["Data"]
    expressions = {HIDDEN: door_stage._postfix(((0, CHECKS[0].flag, False), (10, AFTER_HATCH, False)))}
    for writes in PROGRESS.values():
        for quest, step in writes.values():
            expressions[before_flag(quest, step)] = [
                [byml.U64(11), byml.U64(key("Step_" + quest))],
                [byml.U64(2), byml.U64(key(step))],
            ]
    taken = {int(row["Hash"]) for rows in tree.values() for row in rows}
    for name, values in expressions.items():
        if key(name) in taken:
            raise PatchError(f"child trade definition already exists: {name}")
        tree["BoolExp"].append(
            {
                "Hash": byml.U32(key(name)),
                "ResetTypeValue": byml.I32(0),
                "SaveFileIndex": byml.I32(-1),
                "Values": values,
            }
        )
        taken.add(key(name))
    return byml.dump(document)


def placement_transform(data: bytes) -> bytes:
    document = byml.load(data)
    actors = [actor for actor in document.root["Actors"] if actor.get("Hash") == MALON_HASH]
    if (
        len(actors) != 1
        or actors[0].get("Gyaml") != MALON
        or actors[0].get("Presence")
        != {
            "FlagName": AFTER_HATCH,
            "IsCheckLazy": False,
            "IsNegation": True,
        }
    ):
        raise PatchError(f"child trade: Castle Malon placement differs: {actors}")
    actors[0]["Gyaml"] = CASTLE_MALON
    actors[0]["Presence"]["FlagName"] = HIDDEN
    return byml.dump(document)


def _clone_rows(data: bytes, *, path: str, entries: tuple[str, ...]) -> bytes:
    document = byml.load(data)
    rows = document.root
    for name in entries:
        source = receive_event._row(rows, name, path)
        row = deepcopy(source)
        row["__RowId"] = name.replace(MALON, CASTLE_MALON, 1)
        if path == SETTINGS:
            if Path(row.get("FlowchartFileName", "")).stem != MALON:
                raise PatchError(f"child trade: Malon event setting differs: {source}")
            row["FlowchartFileName"] = f"Work/Event/EventFlow/{CASTLE_MALON}.evfc"
        if path == ANALYZED:
            row = _rename(row)
            row["SubFlowList"] = sorted(set(row.get("SubFlowList", ())) | {SOURCE_FLOW, CASTLE_MALON})
        receive_event._insert(rows, row, path)
    return byml.dump(document)


def _schedule(data: bytes) -> bytes:
    document = byml.load(data)
    rows = document.root.get("ConditionalSchedule", [])
    if len(rows) < 2 or rows[1].get("ConditionFlag") != AFTER_HATCH or rows[1].get("IsReverseCondition") is not True:
        raise PatchError("child trade: Malon's native Castle schedule differs")
    schedule = deepcopy(rows[1])
    schedule.pop("ConditionFlag")
    schedule.pop("IsReverseCondition")
    for event in schedule["EventEntry"]:
        name = Path(event["EventName"]).name.split(".", 1)[0]
        if name not in ENTRIES:
            raise PatchError(f"child trade: unaudited Castle Malon event: {name}")
        event["EventName"] = event["EventName"].replace(name, name.replace(MALON, CASTLE_MALON, 1))
    document.root.clear()
    document.root["DefaultSchedule"] = schedule
    return byml.dump(document)


def _flow(data: bytes) -> bytes:
    document = evfl.read(data)
    chart = _chart(document, MALON)
    _bind_malon(chart)
    document.name = chart.name = CASTLE_MALON
    for event in chart.events:
        if isinstance(event, evfl.SubFlowEvent | evfl.SubFlowSwitchEvent) and event.flowchart == MALON:
            event.flowchart = CASTLE_MALON
        if isinstance(event, evfl.SubFlowEvent | evfl.SubFlowSwitchEvent) and (event.flowchart, event.entry_point) == (
            "Goto_HyruleCastle",
            "Goto_HyruleCastle_AfterMalonAppear",
        ):
            event.flowchart = SOURCE_FLOW
    return _encode(document)


def _source_flow(data: bytes, reward: str) -> bytes:
    data = source_transform(CHECKS[0], reward, bind_malon=True)(data)
    data = progress_transform("Goto_HyruleCastle", PROGRESS["Goto_HyruleCastle"])(data)
    document = evfl.read(data)
    chart = _chart(document, "Goto_HyruleCastle")
    document.name = chart.name = SOURCE_FLOW
    for event in chart.events:
        if isinstance(event, evfl.SubFlowEvent | evfl.SubFlowSwitchEvent):
            if event.flowchart == "Goto_HyruleCastle":
                event.flowchart = SOURCE_FLOW
            elif event.flowchart == MALON:
                event.flowchart = CASTLE_MALON
    return _encode(document)


def _identifiers(value: object):
    if isinstance(value, evfl.ActorIdentifier):
        yield value
    elif isinstance(value, dict):
        for member in value.values():
            yield from _identifiers(member)
    elif isinstance(value, list):
        for member in value:
            yield from _identifiers(member)


def _helpers(malon: bytes, source: bytes, roots: tuple[str, ...]) -> tuple[bytes, bytes]:
    """Keep only the two helpers' called closure, remapping event/actor/entry indices."""
    documents = {name: evfl.read(data) for name, data in ((CASTLE_MALON, malon), (SOURCE_FLOW, source))}
    charts = {name: _chart(document, name) for name, document in documents.items()}
    entries = {name: set() for name in charts}
    events = {name: set() for name in charts}
    pending = [(CASTLE_MALON, entry) for entry in roots]
    while pending:
        flow, name = pending.pop()
        if name in entries[flow]:
            continue
        chart = charts[flow]
        entry = chart.entry_point(name)
        entries[flow].add(name)
        called = reachable(chart, entry.main_event)
        events[flow].update(called)
        for index in sorted(called):
            event = chart.events[index]
            if isinstance(event, evfl.SubFlowEvent | evfl.SubFlowSwitchEvent):
                target = event.flowchart or flow
                if target in charts:
                    pending.append((target, event.entry_point))
    if not entries[SOURCE_FLOW]:
        raise PatchError(f"child Malon source is outside her conversation closure: {entries}")
    for flow, chart in charts.items():
        kept_entries = [(i, entry) for i, entry in enumerate(chart.entry_points) if entry.name in entries[flow]]
        entry_indices = {old: new for new, (old, _) in enumerate(kept_entries)}
        event_indices = {old: new for new, old in enumerate(sorted(events[flow]))}
        entry_calls = {
            entry.name: [
                event_indices[i]
                for i in sorted(reachable(chart, entry.main_event))
                if isinstance(chart.events[i], evfl.SubFlowEvent | evfl.SubFlowSwitchEvent)
            ]
            for _, entry in kept_entries
        }
        used_actors = set()
        for index in event_indices:
            event = chart.events[index]
            if isinstance(event, evfl.ActionEvent | evfl.SwitchEvent):
                used_actors.add(event.actor)
            identifiers = set(_identifiers(getattr(event, "params", None)))
            used_actors.update(
                i
                for i, actor in enumerate(chart.actors)
                if evfl.ActorIdentifier(actor.name, actor.secondary_name) in identifiers
            )
        actor_indices = {old: new for new, old in enumerate(sorted(used_actors))}
        for index in actor_indices:
            actor = chart.actors[index]
            if actor.entry_point != evfl.NONE:
                if actor.entry_point not in entry_indices:
                    raise PatchError(f"{flow}: retained actor is bound outside its closure: {actor}")
                actor.entry_point = entry_indices[actor.entry_point]

        def target(index: int, indices: Mapping[int, int] = event_indices) -> int:
            return evfl.NONE if index == evfl.NONE else indices[index]

        for index in event_indices:
            event = chart.events[index]
            if isinstance(event, evfl.ActionEvent | evfl.SwitchEvent):
                event.actor = actor_indices[event.actor]
            for field in ("next", "join"):
                if hasattr(event, field):
                    setattr(event, field, target(getattr(event, field)))
            if hasattr(event, "cases"):
                event.cases = [(value, target(destination)) for value, destination in event.cases]
            if hasattr(event, "forks"):
                event.forks = [target(destination) for destination in event.forks]
        for _, entry in kept_entries:
            entry.main_event = target(entry.main_event)
            entry.sub_flow_events = entry_calls[entry.name]
        chart.actors = [chart.actors[i] for i in actor_indices]
        chart.events = [chart.events[i] for i in event_indices]
        chart.entry_points = [entry for _, entry in kept_entries]
    return _encode(documents[CASTLE_MALON]), _encode(documents[SOURCE_FLOW])


def letter_admission(reward: str) -> Callable[[bytes], bytes]:
    """Reject capacity before the letter movie, rather than retiring its native story on failure."""

    def transform(data: bytes) -> bytes:
        document = evfl.read(data)
        chart = _chart(document, "Goto_HyruleCastle")
        at = _named(chart, "Event31")
        event = chart.events[at]
        if (
            not isinstance(event, evfl.ActionEvent)
            or chart.actors[event.actor].name != "EventSystemActor"
            or chart.actors[event.actor].actions[event.action] != "EventTransition"
            or (event.params or {}).get("EventName") != "Dm_HrlCastle_0050"
        ):
            raise PatchError(f"child Zelda: native movie admission differs: {event}")
        first = len(chart.events)
        capacity = trade_handins._query(
            chart,
            "PouchSystemActor",
            "EventQueryCanAddToPorch",
            {"Actor": reward},
            [(0, at), (1, at), (2, evfl.NONE)],
        )
        guard = trade_handins._query(
            chart,
            "GameDataActor",
            "EventQueryIsGameDataBool",
            {"GameDataName": CHECKS[1].flag, "Index": -1},
            [(0, event.next), (1, capacity)],
        )
        trade_handins._redirect(chart, at, guard, limit=first)
        return _encode(document)

    return transform


@dataclass(frozen=True)
class Build:
    changes: tuple[FileChanges, ...]
    new_files: dict[str, NewFile]


def build(romfs: str | Path, rewards: Mapping[str, str]) -> Build:
    if not rewards:
        return Build((), {})
    root = Path(romfs)
    source_changes = {
        flow_path(root, check.flow): source_transform(check, rewards[check.name])
        for check in CHECKS
        if check.name in rewards
    }
    source_changes[GAME_DATA_LIST] = definitions_transform
    files = {}
    if CHECKS[0].name in rewards:
        dictionaries = zsdic.Dictionaries.from_romfs(root)
        schedule_path = saria_farewell.schedule_path
        pack_path = saria_farewell.pack_path
        pack = sarc.read(dictionaries.decompress(pack_path(MALON), (root / pack_path(MALON)).read_bytes()))
        pack = dict(pack)
        actor = byml.load(pack.pop(actor_member(MALON)))
        if actor.root["Components"].get("AIScheduleRef") != "?" + schedule_path(MALON):
            raise PatchError("child trade: Malon native schedule binding differs")
        actor.root["Components"]["AIScheduleRef"] = "?" + schedule_path(CASTLE_MALON)
        pack[actor_member(CASTLE_MALON)] = byml.dump(actor)
        native_schedule = (root / schedule_path(MALON)).read_bytes()
        schedule = _schedule(native_schedule)
        growth = max(0, (len(schedule) + 31) // 32 * 32 - (len(native_schedule) + 31) // 32 * 32)
        native_flow = flow_path(root, MALON)
        clone_flow = _flow(dictionaries.decompress(native_flow, (root / native_flow).read_bytes()))
        source_path = flow_path(root, "Goto_HyruleCastle")
        source_data = _source_flow(
            dictionaries.decompress(source_path, (root / source_path).read_bytes()), rewards[CHECKS[0].name]
        )
        registry = byml.read(dictionaries.decompress(SETTINGS, (root / SETTINGS).read_bytes()))
        roots = tuple(row["EntryPointName"] for row in registry if row.get("__RowId") in ENTRIES)
        if len(roots) != len(ENTRIES):
            raise PatchError(f"child Malon conversation roots differ: {roots}")
        clone_flow, source_data = _helpers(clone_flow, source_data, roots)
        files = {
            pack_path(CASTLE_MALON): NewFile(
                sarc.write(pack),
                copied={member: pack_path(MALON) for member in pack if member != actor_member(CASTLE_MALON)},
            ),
            schedule_path(CASTLE_MALON): NewFile(schedule, sized_like=(schedule_path(MALON), growth)),
            f"Event/EventFlow/{CASTLE_MALON}.bfevfl.zs": NewFile(clone_flow),
            f"Event/EventFlow/{SOURCE_FLOW}.bfevfl.zs": NewFile(source_data),
        }
        source_changes[PLACEMENT] = placement_transform
        for path in (*saria_farewell.TABLES, SETTINGS, ANALYZED):
            entries = ENTRIES if path in (SETTINGS, ANALYZED) else (MALON,)
            source_changes[path] = partial(_clone_rows, path=path, entries=entries)
    progress = {flow_path(root, flow): progress_transform(flow, writes) for flow, writes in PROGRESS.items()}
    handins = {
        flow_path(root, "Goto_HyruleCastle"): handin_transform(
            "Goto_HyruleCastle",
            "Goto_HyruleCastle_AfterWakeUpTalon",
            "Item_AlarmCucco",
            completed="Talon_AfterWakeUp",
        ),
        flow_path(root, "Npc_Hylia_Soldier_003"): handin_transform(
            "Npc_Hylia_Soldier_003",
            "ShowItem_ZeldaLetter",
            "Item_ZeldaLetter",
            completed="Npc_Hylia_Soldier_003_GateOpen",
        ),
    }
    admission = (
        {flow_path(root, "Goto_HyruleCastle"): letter_admission(rewards[CHECKS[1].name])}
        if CHECKS[1].name in rewards
        else {}
    )
    gate = {flow_path(root, "Npc_Hylia_Soldier_009_Child"): gate_transform}
    return Build((source_changes, progress, handins, admission, gate), files)
