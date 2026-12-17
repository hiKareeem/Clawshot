"""Independent trade conversation routes; actor creation/hatch adapters are separate.

Compose these with trade_handins' saved once-state. No option is exposed by this module.
"""

import tomllib
from collections.abc import Callable, Mapping
from pathlib import Path

from clawshot.census.gifts import FLOW_VERSIONS, flow_files
from clawshot.formats import byml, evfl, rstb, zsdic
from clawshot.patch import door_stage
from clawshot.patch.gamedata import GAME_DATA_LIST, BuiltFile
from clawshot.patch.plan import PatchError
from clawshot.patch.trade_handins import Check, load
from clawshot.patch.write import FileChanges
from clawshot.save import key

TALON_READY = "Clawshot.Trade.AnjuTalonReady"
EGG_AVAILABLE = "Clawshot.Trade.AnjuEggOfferAvailable"
CUCCO_AVAILABLE = "Clawshot.Trade.AnjuCuccoAvailable"
WOKE_TALON = "KakarikoVillage_CrowedCucco_Npc_Hylia_Talon_Adult"
TALON_LEFT = "KakarikoVillage_LeaveKakariko_Npc_Hylia_Talon_Adult"
ANJU_SCHEDULE = "Component/AIScheduleParam/Npc_Hylia_049_Adult.game__component__AIScheduleParam.bgyml"
CUCCO_PRELOAD = "Npc_Hylia_049_Adult_ShowItemReplace_PocketCucco"


def route_transform(
    flow: str, routes: Mapping[str, Mapping[str, str]], checks: Mapping[str, Check]
) -> Callable[[bytes], bytes]:
    def transform(data: bytes) -> bytes:
        document = evfl.read(data)
        chart = document.flowchart
        if chart is None or chart.name != flow:
            raise PatchError(f"{flow}: unexpected conversation flowchart")
        indices = {event.name: i for i, event in enumerate(chart.events)}
        if len(indices) != len(chart.events):
            raise PatchError(f"{flow}: duplicate conversation event names")
        for name, route in routes.items():
            if (
                name not in indices
                or ("check" in route) == ("expression" in route)
                or ("check" in route and route["check"] not in checks)
                or ("expression" in route and route["expression"] != TALON_READY)
            ):
                raise PatchError(f"{flow}/{name}: missing conversation event/check identity")
            event = chart.events[indices[name]]
            if not isinstance(event, evfl.SwitchEvent):
                raise PatchError(f"{flow}/{name}: not a native stage query: {event}")
            actor = chart.actors[event.actor]
            if (
                actor.name != "GameDataActor"
                or actor.queries[event.query] != "EventQueryIsGameDataBoolExp"
                or event.params != {"GameDataName": route["native"]}
                or {value for value, _ in event.cases} != {0, 1}
            ):
                raise PatchError(f"{flow}/{name}: native conversation gate differs: {event}")
            command = "EventQueryIsGameDataBool" if "check" in route else "EventQueryIsGameDataBoolExp"
            if command not in actor.queries:
                actor.queries.append(command)
            event.query = actor.queries.index(command)
            event.params = (
                {"GameDataName": checks[route["check"]].flag, "Index": -1}
                if "check" in route
                else {"GameDataName": route["expression"]}
            )
            targets = {}
            for value, target_key in ((0, "true_target"), (1, "false_target")):
                if target_key in route:
                    if route[target_key] not in indices:
                        raise PatchError(f"{flow}/{name}: missing native target {route[target_key]}")
                    targets[value] = indices[route[target_key]]
            event.cases = [(value, targets.get(value, target)) for value, target in event.cases]
        encoded = evfl.write(document)
        if evfl.read(encoded) != document:
            raise PatchError(f"{flow}: independent conversation route does not round-trip")
        return encoded

    return transform


def build_routes(romfs: str | Path) -> FileChanges:
    checks, _ = load()
    data = tomllib.loads(Path(__file__).with_name("trade_checks.toml").read_text(encoding="utf-8"))
    root = Path(romfs)
    dictionaries = zsdic.Dictionaries.from_romfs(root)
    versions = byml.read(dictionaries.decompress(FLOW_VERSIONS, (root / FLOW_VERSIONS).read_bytes()))["Versions"]
    paths = flow_files(root, versions)
    changes = {paths[flow]: route_transform(flow, routes, checks) for flow, routes in data["route"].items()}
    changes[GAME_DATA_LIST] = definitions_transform
    changes[ANJU_SCHEDULE] = anju_schedule_transform
    return changes


def definitions_transform(data: bytes) -> bytes:
    """Append unsaved conditions, after the caller transform adds saved source-check Bools."""
    checks, _ = load()
    egg = checks["Kak Anju as Adult"].flag
    cucco = checks["Kak Anju Trade Pocket Cucco"].flag
    document = byml.load(data)
    tree = document.root["Data"]
    for name in (WOKE_TALON, TALON_LEFT, egg, cucco):
        found = [row for row in tree["Bool"] if row.get("Hash") == key(name)]
        if len(found) != 1 or found[0].get("SaveFileIndex") != 0 or type(found[0].get("DefaultValue")) is not bool:
            raise PatchError(f"Anju availability: missing saved prerequisite/source Bool {name}: {found}")
    conditions = {
        TALON_READY: ((0, WOKE_TALON, False), (0, TALON_LEFT, False)),
        EGG_AVAILABLE: ((0, egg, True),),
        CUCCO_AVAILABLE: ((0, WOKE_TALON, False), (0, TALON_LEFT, False), (0, cucco, True)),
    }
    preload = [row for row in tree["BoolExp"] if row.get("Hash") == key(CUCCO_PRELOAD)]
    native_range = [
        [byml.U64(11), byml.U64(key("Step_SubEvent_GetSwordBigGoron"))],
        [byml.U64(2), byml.U64(key("Ready"))],
        [byml.U64(5)],
        [byml.U64(12), byml.U64(key("Step_SubEvent_GetSwordBigGoron"))],
        [byml.U64(2), byml.U64(key("Step02"))],
        [byml.U64(5)],
        [byml.U64(3)],
    ]
    if (
        len(preload) != 1
        or preload[0].get("SaveFileIndex") != -1
        or not byml.same(preload[0].get("Values"), native_range)
    ):
        raise PatchError(f"Anju availability: native Cucco preload range changed: {preload}")
    # This NPC-specific preload is not the engine's global hatch-stage expression.
    preload[0]["Values"] = door_stage._postfix(((0, cucco, True),))
    hashes = {key(name) for name in conditions}
    if any(row.get("Hash") in hashes for rows in tree.values() for row in rows):
        raise PatchError("Anju availability: condition hash already exists")
    for name, reads in conditions.items():
        tree["BoolExp"].append(
            {
                "Hash": byml.U32(key(name)),
                "ResetTypeValue": byml.I32(0),
                "SaveFileIndex": byml.I32(-1),
                "Values": door_stage._postfix(reads),
            }
        )
    encoded = byml.dump(document)
    if not byml.same(byml.read(encoded), document.root):
        raise PatchError("Anju availability: condition definitions do not round-trip")
    return encoded


def anju_schedule_transform(data: bytes) -> bytes:
    document = byml.load(data)
    rows = document.root.get("ConditionalSchedule", [])
    if (
        len(rows) < 3
        or rows[0].get("ConditionFlag") != "SubEvent_GetSwordBigGoron_IsAfter_Ready_Exp"
        or rows[0].get("IsReverseCondition") is not True
        or rows[2].get("ConditionFlag") != "GetSwordBigGoron_IsAfterReady_AND_AfterGetBrokenSword"
        or rows[2].get("IsReverseCondition", False)
    ):
        raise PatchError("Anju availability: native schedule conditions changed")
    rows[0]["ConditionFlag"] = EGG_AVAILABLE
    rows[0]["IsReverseCondition"] = False
    rows[2]["ConditionFlag"] = CUCCO_AVAILABLE
    encoded = byml.dump(document)
    if not byml.same(byml.read(encoded), document.root):
        raise PatchError("Anju availability: schedule does not round-trip")
    return encoded


def build_schedule(romfs: str | Path) -> BuiltFile:
    """Keep the native allocation for a non-growing, shape-preserving Anju rewrite."""
    root = Path(romfs)
    dictionaries = zsdic.Dictionaries.from_romfs(root)
    table = rstb.read(dictionaries.decompress(rstb.TABLE_PATH, (root / rstb.TABLE_PATH).read_bytes()))
    original = (root / ANJU_SCHEDULE).read_bytes()
    changed = anju_schedule_transform(original)
    entry = table.get(ANJU_SCHEDULE)
    if entry is None or len(original) > entry or len(changed) > len(original):
        raise PatchError(
            f"Anju schedule: native allocation cannot be retained: "
            f"old={len(original)}, new={len(changed)}, entry={entry}"
        )
    return BuiltFile(ANJU_SCHEDULE, changed, len(original), len(changed), entry)
