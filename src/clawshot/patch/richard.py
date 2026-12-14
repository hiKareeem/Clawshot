"""Richard's own quest can start without opening Kakariko's mountain gate.

The Challenge dependency activates the owner's Ready/Step01 schedules. Three readers in two Richard-only
population modules must agree: roaming dogs, the owner's interaction areas, and removal of her ordinary pet.
Only these dependencies use our unsaved true Bool. Native schedules, dog selection, rewards and repeats stay.
"""

import hashlib
import struct
from dataclasses import dataclass
from pathlib import Path

from clawshot.formats import byml, rstb, zsdic
from clawshot.patch import gifts
from clawshot.patch.gamedata import BuiltFile
from clawshot.patch.plan import PatchError
from clawshot.patch.write import FileChanges
from clawshot.save import key

GAME_DATA = "GameData/GameDataList.Product.110.byml.zs"
CHALLENGES = "RSDB/Challenge.Product.111.rstbl.byml.zs"
CHALLENGE = "Work/Challenge/SubEvent_FindRichard.game__challenge__Challenge.gyml"
MOUNTAIN_GATE = "Npc_Hylia_Soldier_003_GateOpen"
READY = "Clawshot.RichardReady"
POOL_POINTER = 0x24


@dataclass(frozen=True)
class Module:
    path: str
    sha256: str
    references: tuple[int, ...]  # native String-input defaults, relative to the unchanged string pool


MODULES = (
    Module(
        "Logic/HrlMarket_Child_Dog_Prefab_7574.logic.module.ainb",
        "a570629fe595bcfc4d00724596b6ff74bbc812030e6e0f7225d6a17a52cbd11a",
        (0x2420,),  # node 2: roaming Richards and replacement strays
    ),
    Module(
        "Logic/Market_Child_Prefab_f3a2.logic.module.ainb",
        "3cb51dd7e20e9dc7e00b280d20f72f8941977468ee36efa2df8768b3edceb0eb",
        (0x2438, 0x2478),  # nodes 7/14: owner's interaction areas and ordinary-pet population
    ),
)


def _checked(document) -> bytes:
    result = byml.dump(document)
    if difference := byml.difference(document.root, byml.read(result)):
        raise PatchError(f"Richard: BYML failed read-back: {difference}")
    return result


def ready_flag(data: bytes) -> bytes:
    """An unsaved, always-true dependency; no saved quest, inventory or mountain default is changed."""
    document = byml.load(data)
    tables = document.root["Data"]
    fingerprint = key(READY)
    if any(int(row["Hash"]) == fingerprint for rows in tables.values() for row in rows):
        raise PatchError(f"Richard: GameData already holds {READY} (duplicate or hash collision)")
    tables["Bool"].append(
        {
            "DefaultValue": True,
            "Hash": byml.U32(fingerprint),
            "ResetTypeValue": byml.I32(0),
            "SaveFileIndex": byml.I32(-1),
        }
    )
    # Unsaved Bools are absent from named save-file tables but still occupy one pair in AllData.
    for name in ("AllDataSaveOffset", "AllDataSaveSize"):
        document.root["MetaData"][name] = byml.I32(int(document.root["MetaData"][name]) + gifts.ENTRY_SIZE)
    return _checked(document)


def quest_dependency(data: bytes) -> bytes:
    """Let the native quest manager activate the original giver/dog schedules, without forcing a quest step."""
    document = byml.load(data)
    rows = [row for row in document.root if row.get("__RowId") == CHALLENGE]
    if len(rows) != 1 or rows[0].get("DependFlagName") != MOUNTAIN_GATE:
        raise PatchError(f"Richard: changed native challenge dependency: {rows!r}")
    rows[0]["DependFlagName"] = READY
    return _checked(document)


def population(data: bytes, *, module: Module) -> bytes:
    """Rebind only a sealed Richard module's flag-name slot; all nodes, links and byte offsets stay native."""
    digest = hashlib.sha256(data).hexdigest()
    if digest != module.sha256:
        raise PatchError(f"Richard: {module.path} native fingerprint changed (sha256 {digest})")
    pool = struct.unpack_from("<I", data, POOL_POINTER)[0]
    needle = MOUNTAIN_GATE.encode("ascii") + b"\0"
    if data.count(needle, pool) != 1:
        raise PatchError(f"Richard: {module.path} expected one mountain-gate string slot")
    start = data.index(needle, pool)
    observed = tuple(struct.unpack_from("<I", data, offset)[0] for offset in module.references)
    if observed != (start - pool,) * len(module.references):
        raise PatchError(f"Richard: {module.path} changed flag-name references: {observed!r}")
    result = bytearray(data)
    result[start : start + len(needle)] = (READY.encode("ascii") + b"\0").ljust(len(needle), b"\0")
    written = bytes(result)
    for offset in module.references:
        position = pool + struct.unpack_from("<I", written, offset)[0]
        end = written.index(b"\0", position)
        if written[position:end] != READY.encode("ascii") or len(written) != len(data):
            raise PatchError(f"Richard: {module.path} failed same-size flag read-back")
    return written


def build(romfs: str | Path) -> list[BuiltFile]:
    """Keep native allocations for both modules and the unchanged-shape, non-growing Challenge table."""
    romfs = Path(romfs)
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    table = rstb.read(dictionaries.decompress(rstb.TABLE_PATH, (romfs / rstb.TABLE_PATH).read_bytes()))
    built = []
    for module in MODULES:
        data = (romfs / module.path).read_bytes()
        content = population(data, module=module)
        entry = table.get(module.path)
        if entry is None or entry < len(content):
            raise PatchError(f"Richard: {module.path}: missing/short native allocation {entry!r}")
        built.append(BuiltFile(module.path, content, len(data), len(content), entry))
    data = dictionaries.decompress(CHALLENGES, (romfs / CHALLENGES).read_bytes())
    content = quest_dependency(data)
    entry = table.get(CHALLENGES)
    if entry is None or len(content) > len(data) or len(content) > entry:
        raise PatchError(
            f"Richard: {CHALLENGES}: cannot retain native allocation: {len(data)} -> {len(content)}, entry={entry!r}"
        )
    compressed = dictionaries.compress(CHALLENGES, content)
    if dictionaries.decompress(CHALLENGES, compressed) != content:
        raise PatchError(f"Richard: {CHALLENGES}: compressed dependency failed read-back")
    built.append(BuiltFile(CHALLENGES, compressed, len(data), len(content), entry))
    return built


def changes() -> FileChanges:
    return {
        GAME_DATA: ready_flag,
    }
