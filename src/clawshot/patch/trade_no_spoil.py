"""Internal adult-trade C adapter: no delivery clock or spoilage; minigames keep their timer.

Compose after independent callers/availability, before writing. No partial public option is
exposed here. Disabling the adapter returns before source reads and leaves native bytes alone.
"""

import hashlib
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from clawshot.census.gifts import FLOW_VERSIONS, flow_files, reachable
from clawshot.formats import byml, evfl, zsdic
from clawshot.patch import door_stage, trade_handins, trade_text
from clawshot.patch.gamedata import GAME_DATA_LIST
from clawshot.patch.plan import PatchError
from clawshot.patch.write import FileChanges
from clawshot.save import key

COMMON = "SubEvent_GetSwordBigGoron"
SLEEP = "LinkSleepInBed"
COUNTING = "SubEvent_GetSwordBigGoron_TimerCountingStep"
TIMER_COUNTING = "MiniGame_IsTimerCounting"
NATIVE_EXPRESSION_SHA256 = "dd86166baba8fa382783ab2e4007bb3e90b4987a76806a59f1d179ba5abc0796"
ITEMS = ("Item_OddMushroom", "Item_EyeballFrog", "Item_EyeDrop")
STARTS = {
    "BigGoronTimer_Step04": ("Event24", 14400),
    "BigGoronTimer_Step09": ("Event30", 9000),
    "BigGoronTimer_Step10": ("Event38", 12600),
}


@dataclass(frozen=True)
class Giver:
    flow: str
    item: str
    fallback: str
    retry_entries: tuple[str, ...]
    grants: tuple[tuple[str, str], ...]
    give_up_take: str


GIVERS = (
    Giver(
        "Npc_Hylia_017_Adult",
        ITEMS[0],
        "Event31",
        ("SubEvent_GetSwordBigGoron_Step04Retry", "Giveup"),
        (("Event116", "ReveiveItem"),),
        "Event56",
    ),
    Giver(
        "Npc_Zora_KingZora_adult",
        ITEMS[1],
        "Event22",
        ("SubEvent_GetSwordBigGoron_Step09Retry", "EyeballFrogFailed"),
        (("Event87", "ActorName"),),
        "Event47",
    ),
    Giver(
        "Npc_Hylia_045_Adult",
        ITEMS[2],
        "Event154",
        ("SubEvent_GetSwordBigGoron_Step09Retry", "CarryMedicine"),
        (("Event27", "ReveiveItem"), ("Event45", "ReveiveItem")),
        "Event137",
    ),
)


def _read(data: bytes, flow: str) -> tuple[evfl.EventFlowFile, evfl.Flowchart, dict[str, int]]:
    document = evfl.read(data)
    chart = document.flowchart
    if chart is None or chart.name != flow:
        raise PatchError(f"trade no-spoil: expected {flow} flowchart")
    named = {node.name: i for i, node in enumerate(chart.events)}
    if len(named) != len(chart.events):
        raise PatchError(f"trade no-spoil: duplicate event names in {flow}")
    return document, chart, named


def _write(document: evfl.EventFlowFile) -> bytes:
    data = evfl.write(document)
    if evfl.read(data) != document:
        raise PatchError(f"trade no-spoil: {document.name} does not round-trip")
    return data


def _action(chart: evfl.Flowchart, index: int, actor: str, command: str) -> evfl.ActionEvent:
    node = chart.events[index]
    if (
        not isinstance(node, evfl.ActionEvent)
        or chart.actors[node.actor].name != actor
        or chart.actors[node.actor].actions[node.action] != command
    ):
        raise PatchError(f"trade no-spoil: changed action {chart.name}/{node}")
    return node


def state_transform(data: bytes, *, expected_values_sha256: str = NATIVE_EXPRESSION_SHA256) -> bytes:
    """Make native type-0 selection and every event reader false, without changing save layout."""
    document = byml.load(data)
    rows = [row for row in document.root["Data"]["BoolExp"] if row.get("Hash") == key(COUNTING)]
    if len(rows) != 1 or rows[0].get("ResetTypeValue") != 0 or rows[0].get("SaveFileIndex") != -1:
        raise PatchError(f"trade no-spoil: changed native counting condition: {rows}")
    digest = hashlib.sha256(byml.write({"Values": rows[0].get("Values")})).hexdigest()
    if digest != expected_values_sha256:
        raise PatchError(f"trade no-spoil: native counting expression SHA256 {digest}")
    # Existing proven Bool/NOT/AND operators: x AND NOT x. No saved default, timer
    # value, counting flag or race expression is written, and no new opcode is assumed.
    rows[0]["Values"] = door_stage._postfix(((0, TIMER_COUNTING, False), (0, TIMER_COUNTING, True)))
    encoded = byml.dump(document)
    if not byml.same(byml.read(encoded), document.root):
        raise PatchError("trade no-spoil: counting condition does not round-trip")
    return encoded


def common_transform(data: bytes) -> bytes:
    document, chart, named = _read(data, COMMON)
    for entry, (setting, limit) in STARTS.items():
        node = _action(chart, named[setting], "ChallengeSystemActor", "EventTriggerMiniGameTimerSetting")
        if node.params != {"IsCountDown": True, "TimerLimit": limit}:
            raise PatchError(f"trade no-spoil: changed timer setting {node}")
        point = chart.entry_point(entry)
        if point.main_event != named[setting]:
            raise PatchError(f"trade no-spoil: changed delivery timer entry {entry}")
        # A completed empty subflow still rejoins the producer's native fork. It must
        # not write, stop, reset or hide a minigame's already-running singleton timer.
        point.main_event = evfl.NONE
    _action(chart, named["Event50"], "ChallengeSystemActor", "EventTriggerMiniGameTimerStop")
    _action(chart, named["Event49"], "ChallengeSystemActor", "EventTriggerUnshowTimerUI")
    _action(chart, named["Event51"], "GameSystemActor", "EventTriggerRequestAutoSave")
    stop = chart.entry_point("BigGoronTimerStop")
    if stop.main_event != named["Event50"]:
        raise PatchError("trade no-spoil: changed delivery stop entry")
    stop.main_event = named["Event51"]  # Keep the native save, not the timer stop/hide.
    return _write(document)


def sleep_transform(data: bytes) -> bytes:
    """Close the separate dream-loss request/removal even if its native flag becomes true."""
    document, chart, named = _read(data, SLEEP)
    for name, actor, command in (
        ("Event57", "UISystemActor", "EventTriggerRequestOpenVanishExchangeItemSimpleInfo"),
        ("Event175", "PouchSystemActor", "EventTriggerRemoveSwordBigGoronChallengeActor"),
    ):
        index = named[name]
        node = _action(chart, index, actor, command)
        trade_handins._redirect(chart, index, node.next)
    return _write(document)


def giver_transform(giver: Giver) -> Callable[[bytes], bytes]:
    """Route obsolete retry/give-up services to existing native dialogue, never another grant."""

    def transform(data: bytes) -> bytes:
        document, chart, named = _read(data, giver.flow)
        fallback = named[giver.fallback]
        if giver.flow == "Npc_Hylia_017_Adult":
            node = _action(chart, fallback, giver.flow, "EventTalk")
            if (node.params or {}).get("MessageId") != f"EventFlowMsg/{giver.flow}:Talk_09":
                raise PatchError(f"trade no-spoil: changed Grog repeat dialogue: {node}")
        else:
            node = chart.events[fallback]
            field = (
                "Npc_Zora_KingZora_SageOfWaterClearedTalk"
                if giver.flow == "Npc_Zora_KingZora_adult"
                else "Npc_Hylia_045_Child_Medicine"
            )
            if (
                not isinstance(node, evfl.SwitchEvent)
                or chart.actors[node.actor].name != "GameDataActor"
                or chart.actors[node.actor].queries[node.query] != "EventQueryIsGameDataBool"
                or node.params != {"GameDataName": field, "Index": -1}
            ):
                raise PatchError(f"trade no-spoil: changed native repeat dialogue: {node}")
        if giver.flow == "Npc_Zora_KingZora_adult":
            # Keep Event22's real before/after-Water conversation split. Only its old
            # trade-stage branch is bypassed; never force the post-Water story early.
            for name, expression in (("Event103", "Step08_01"), ("Event37", "Step08")):
                index = named[name]
                node = chart.events[index]
                if not isinstance(node, evfl.SwitchEvent) or node.params != {
                    "GameDataName": f"SubEvent_GetSwordBigGoron_IsAfter_{expression}_Exp"
                }:
                    raise PatchError(f"trade no-spoil: changed King Zora trade conversation: {node}")
                trade_handins._redirect(chart, index, named["Event176"])
        for entry in giver.retry_entries:
            chart.entry_point(entry).main_event = fallback
        for name, parameter in giver.grants:
            index = named[name]
            node = chart.events[index]
            if not isinstance(node, evfl.SubFlowEvent) or (node.params or {}).get(parameter) != giver.item:
                raise PatchError(f"trade no-spoil: changed replacement grant {giver.flow}/{node}")
            trade_handins._redirect(chart, index, fallback)
        index = named[giver.give_up_take]
        node = _action(chart, index, "PouchSystemActor", "EventTriggerAddOrRemovePouchContent")
        if (node.params or {}).get("Actor") != giver.item or (node.params or {}).get("Num") != -1:
            raise PatchError(f"trade no-spoil: changed give-up removal {giver.flow}/{node}")
        trade_handins._redirect(chart, index, fallback)
        for name in giver.retry_entries:
            entry = chart.entry_point(name)
            entry.sub_flow_events = [
                index
                for index in sorted(reachable(chart, entry.main_event))
                if isinstance(chart.events[index], evfl.SubFlowEvent | evfl.SubFlowSwitchEvent)
            ]
        return _write(document)

    return transform


def build(romfs: str | Path, *, enabled: bool = False) -> FileChanges:
    if not enabled:
        return {}
    root = Path(romfs)
    dictionaries = zsdic.Dictionaries.from_romfs(root)
    versions = byml.read(dictionaries.decompress(FLOW_VERSIONS, (root / FLOW_VERSIONS).read_bytes()))["Versions"]
    paths = flow_files(root, versions)
    return {
        GAME_DATA_LIST: state_transform,
        paths[COMMON]: common_transform,
        paths[SLEEP]: sleep_transform,
        **{paths[giver.flow]: giver_transform(giver) for giver in GIVERS},
        **trade_text.changes(),
    }
