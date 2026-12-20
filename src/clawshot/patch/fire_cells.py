"""Keep the nine Fire Temple prisoner chests openable after the native quest completes.

Each chest reads an unsaved expression: its original rescue-talk Bool OR the native
SageOfFire completion expression. The last chest's player-contact AND, the cage
switches, prisoner deletion, rewards and collection flags remain native. This is
always on; it neither rescues a prisoner nor marks any chest collected.

The AINB changes are bounded query substitutions, not a general format writer.
Native fingerprints and fields are checked before appending three pool strings;
all existing pool bytes, node connections and other graph records stay intact.
"""

import hashlib
import struct
from dataclasses import dataclass
from functools import partial

from clawshot.formats import byml
from clawshot.patch.gamedata import GAME_DATA_LIST
from clawshot.patch.plan import PatchError
from clawshot.patch.write import FileChanges
from clawshot.save import key

COMPLETE = "SageOfFire_IsCompleted_Exp"
STEP = "Step_SageOfFire"
STEPS = (
    "NotReady",
    "Ready",
    "StopDaruniaJr",
    "TalkDaruniaJr",
    "MoveStatue",
    "EnterCrater",
    "MeetSheik",
    "EnterTemple",
    "MeetDarunia",
    "GetBossKey",
    "MeetBoss",
    "DefeatBoss",
    "GoToWarpPoint",
    "Complete",
)
_CLASS = "HoldGameDataGetBoolExpSimple"
_PARAMETER = "GameDataNameBoolExp"


@dataclass(frozen=True)
class Cell:
    goron: str
    room: str
    suffix: str
    chest_hash: int
    digest: str

    @property
    def path(self) -> str:
        return f"Logic/FireTemple_Level_Room_{self.room}_Prefab_{self.suffix}.logic.module.ainb"

    @property
    def rescued(self) -> str:
        return f"Npc_Goron_{self.goron}_Delete"

    @property
    def expression(self) -> str:
        return f"Clawshot.FireCell.{self.goron}"

    @property
    def node(self) -> int:
        return 1 if self.goron == "010" else 2

    @property
    def string_input(self) -> int:
        return 0x6E0 if self.goron == "010" else 0x47C


CELLS = (
    Cell("005", "02", "3004", 5634724236470386190, "877e439625d54e94ea6fff0ce19ff4213e31caf14afc66b39d83e47c428d803a"),
    Cell("001", "20", "7421", 3949488292768750868, "91d024fabcf2ed08ecb119f5054e74add65d42012739290828f22a5ec51e16fd"),
    Cell("003", "22", "e0c9", 1705064956286753527, "b1825485af0642d37b9d6ea74930a67049b3a94df8fd53f8b3f7694ebac59d95"),
    Cell("007", "23", "efdf", 12567412825200613393, "bb17e3992ec69724c7f108d5025d5714f70deeb003940f3dc383405bc0c6ab8b"),
    Cell("004", "10", "b3bc", 12945617941305968586, "6f6bf60fffc09f6bf31ae0af07b4baddf762589248a5c6e32561bb864d774fe1"),
    Cell("002", "04", "d826", 16785682308850448108, "fd55c9be69a912de9458ff5581ce1afcea1ab1596babfb391b1a4b0170e44565"),
    Cell("008", "05", "5b8f", 9634924691849556346, "97b8479021285d3c7b8adeee045df829344478e938d19765e163819f96c26839"),
    Cell("009", "11", "c20f", 10521366928524045067, "01eb1901da916f7bb7024153c06154448daa0eb6058bc5153246913894e0cab8"),
    Cell("010", "17", "a4ce", 14060099092170010696, "75c67694f057ad65002cc1ac98dfc201ede41d86e0fb969b84118f777b29b8b1"),
)


def add_expressions(tree: dict) -> None:
    """Append only unsaved rows; check native inputs and reject duplicate/colliding hashes."""
    data = tree["Data"]
    for cell in CELLS:
        found = [row for row in data["Bool"] if row["Hash"] == key(cell.rescued)]
        expected = {
            "Hash": byml.U32(key(cell.rescued)),
            "DefaultValue": False,
            "ResetTypeValue": byml.I32(8),
            "SaveFileIndex": byml.I32(0),
        }
        if len(found) != 1 or not byml.same(found[0], expected):
            raise PatchError(f"Fire cells: changed rescue Bool {cell.rescued}: {found!r}")
    expected = {
        "Hash": byml.U32(key(COMPLETE)),
        "ResetTypeValue": byml.I32(0),
        "SaveFileIndex": byml.I32(-1),
        "Values": [[byml.U64(1), byml.U64(key(STEP))], [byml.U64(2), byml.U64(key("Complete"))]],
    }
    found = [row for row in data["BoolExp"] if row["Hash"] == key(COMPLETE)]
    if len(found) != 1 or not byml.same(found[0], expected):
        raise PatchError(f"Fire cells: changed completion expression: {found!r}")
    steps = [row for row in data["Enum"] if row["Hash"] == key(STEP)]
    if (
        len(steps) != 1
        or list(steps[0].get("RawValues", ())) != list(STEPS)
        or list(steps[0].get("Values", ())) != [key(step) for step in STEPS]
    ):
        raise PatchError(f"Fire cells: changed native quest steps: {steps!r}")
    added = {key(cell.expression) for cell in CELLS}
    if len(added) != len(CELLS) or any(row["Hash"] in added for rows in data.values() for row in rows):
        raise PatchError("Fire cells: expression hash collision or second application")
    for cell in CELLS:
        data["BoolExp"].append(
            {
                "Hash": byml.U32(key(cell.expression)),
                "ResetTypeValue": byml.I32(0),
                "SaveFileIndex": byml.I32(-1),
                "Values": [
                    [byml.U64(0), byml.U64(key(cell.rescued))],
                    [byml.U64(10), byml.U64(key(COMPLETE))],
                    [byml.U64(4)],
                ],
            }
        )


def _game_data(data: bytes) -> bytes:
    document = byml.load(data)
    add_expressions(document.root)
    result = byml.dump(document)
    if difference := byml.difference(document.root, byml.read(result)):
        raise PatchError(f"Fire cells: GameData round-trip differs: {difference}")
    return result


def changes() -> FileChanges:
    """The chest queries and unsaved expressions only; no NPC, placement, flow or saved-state writes."""
    return {GAME_DATA_LIST: _game_data, **{cell.path: partial(stage, cell) for cell in CELLS}}


def stage(cell: Cell, data: bytes) -> bytes:
    """Rewrite one fingerprinted query, leaving all connections (including the last AND) unchanged."""
    where = f"Fire cells: {cell.path}"
    if (digest := hashlib.sha256(data).hexdigest()) != cell.digest:
        raise PatchError(f"{where}: native fingerprint differs: {digest}")
    pool = struct.unpack_from("<I", data, 0x24)[0]
    node_name = 0x74 + 0x3C * cell.node + 8

    def text(index: int) -> str:
        return data[pool + index : data.index(b"\0", pool + index)].decode("ascii")

    name, fingerprint = struct.unpack_from("<2I", data, node_name)
    parameter, source, output, flags, default = struct.unpack_from("<IhhII", data, cell.string_input)
    if (text(name), fingerprint, text(parameter), source, output, flags, text(default)) != (
        "HoldGameDataGetBoolSimple",
        key("HoldGameDataGetBoolSimple"),
        "GameDataNameBool",
        -1,
        0,
        0x800000,
        cell.rescued,
    ):
        raise PatchError(f"{where}: changed native query class/input")
    result = bytearray(data)
    indices = []
    for value in (_CLASS, _PARAMETER, cell.expression):
        indices.append(len(result) - pool)
        result.extend(value.encode("ascii") + b"\0")
    struct.pack_into("<2I", result, node_name, indices[0], key(_CLASS))
    struct.pack_into("<I", result, cell.string_input, indices[1])
    struct.pack_into("<I", result, cell.string_input + 12, indices[2])
    return bytes(result)
