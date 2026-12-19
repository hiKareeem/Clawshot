"""The resource size table (``System/Resource/ResourceSizeTable.Product.111.Nin_Ounce_NVN2.rsizetable.zs``).

The game sizes a file's load buffer from this table, as Tears of the Kingdom's RESTBL does. The file is plain zstd
around, little-endian:

- header (22 bytes): magic ``RESTBL``, u32 version (1), u32 name field size (160), u32 hash entry count, u32 name
  entry count;
- hash entries, sorted by hash: u32 CRC32 of the resource path, u32 size;
- name entries, sorted by name: the resource path, NUL-padded to the name field size, u32 size. These hold paths
  whose CRC32 collides with another path's; such a CRC32 has no hash entry (:meth:`ResourceSizeTable.add`).

The resource path is the romfs path without ``.zs`` (:func:`resource_path`). A path in the name entries is looked up
by name, any other by CRC32.
"""

import struct
import zlib
from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Any

TABLE_PATH = "System/Resource/ResourceSizeTable.Product.111.Nin_Ounce_NVN2.rsizetable.zs"
MAGIC = b"RESTBL"
_HEADER = struct.Struct("<6sIIII")
_HASH_ENTRY = struct.Struct("<II")

# Resource path suffix -> what an entry adds to the file size rounded up to 32 bytes, for the types checked against
# every such file in the game (build e0f3ccfa; plans/03-game-data.md, section 11). Other types are not covered.
OVERHEAD: dict[str, int] = {
    ".bcett.byml": 264,  # placement files (160 of 160)
    ".bfevfl": 272,  # event flows (914 of 914)
    ".sarc": 312,  # message archives (16 of 16)
    ".pack": 312,  # packs (8384 of 8384 that have an entry; Pack/ZsDic.pack.zs has none)
    # Round 15: pouch components inside actor packs; a constant parsed size whatever fields they set (166 of 166).
    ".game__component__PouchContentParam.bgyml": 5216,
    # Effect-user components inside actor packs (1309 of 1309 unique members, dump 1.1.1; section 51).
    ".engine__component__ELinkParam.bgyml": 5064,
    # Effect files (1431 of 1432, dump 1.1.1; section 51): ``static`` has its own formula (OWN_FORMULA).
    ".vsetb.byml": 264,
}
ELINK_PARAM = ".engine__component__ELinkParam.bgyml"
# ELink tables (``ELink2/elink2.Product.*.belnk``): both native tables fit size + 272 and size rounded to 32 + 264
# (dump 1.1.1; section 51). The two differ for other sizes, so an entry takes the larger (BBender, 2026-11-23).
ELINK_TABLE = ".belnk"
ELINK_TABLE_OVERHEAD = 272
ALIGNMENT = 32

# Actor parameter files inside actor packs (Round 15): 5144 plus 48 per entry of the file's own ``Components`` map,
# whether or not it has a ``$parent`` (8374 of 8374 unique ``*.engine__actor__ActorParam.bgyml`` members).
ACTOR_PARAM = ".engine__actor__ActorParam.bgyml"
ACTOR_PARAM_OVERHEAD = 5144
ACTOR_PARAM_PER_COMPONENT = 48

# Game parameter tables inside actor packs: 5128 plus 48 per entry of the file's own ``Components`` map, as the actor
# parameter files count theirs. Read from the dump (build 1.1.1) by the WP25 probe's author: every table of the packs
# read (Obj_Heart_Piece, Obj_Item_Base, Item_Arrow_Fire, Obj_Rupee_Green) fits; checked against every unique member of
# the dump by tests/test_rstb_dump.py. In game (probe WP25 row V3, BBender, 2026-12-08, Longshot v3.2.0, build 1.1.1;
# plans/world-pickups.md): a generated pickup's own table loaded and the pickup worked, sized 5592 there (the larger
# of this formula's 5464 and Obj_Rupee_Green's table entry); the formula's own value is first played in WP26.
GAME_PARAMETER_TABLE = ".engine__actor__GameParameterTable.bgyml"
GAME_PARAMETER_TABLE_OVERHEAD = 5128
GAME_PARAMETER_TABLE_PER_COMPONENT = 48

# The member types whose entry counts the entries of their own ``Components`` map: suffix -> (overhead, per entry).
COMPONENT_FORMULA: dict[str, tuple[int, int]] = {
    ACTOR_PARAM: (ACTOR_PARAM_OVERHEAD, ACTOR_PARAM_PER_COMPONENT),
    GAME_PARAMETER_TABLE: (GAME_PARAMETER_TABLE_OVERHEAD, GAME_PARAMETER_TABLE_PER_COMPONENT),
}
COMPONENT_COUNTED = tuple(COMPONENT_FORMULA)

# Animation parameter files inside actor packs: 5096 plus 88 per entry of the file's own ``AnimationResources`` list,
# whether or not it has a ``$parent`` (544 of 544 unique ``*.engine__component__AnimationParam.bgyml`` members, dump
# 1.1.1; plans/03-game-data.md, section 50).
ANIMATION_PARAM = ".engine__component__AnimationParam.bgyml"
ANIMATION_PARAM_OVERHEAD = 5096
ANIMATION_PARAM_PER_RESOURCE = 88

# Attention members inside actor packs, sized by the length of one list of their own (read from the dump, build
# 1.1.1, by probe WP27's author: wp-collection-research/touch-radius; checked against every unique member of the dump
# by tests/test_rstb_dump.py). A Catch client (``*.game__attention__ClientParam.bgyml``): 5152 plus 3088 per entry of
# its own ``CheckList`` (696 of 696, whether or not it has a ``$parent``). An attention sender
# (``*.game__component__AttentionSenderParam.bgyml``) whose own keys are only ``$parent`` and ``ClientList``: 5120
# plus 8 per client (347 of 347); a sender with other own keys has no checked formula. In game (probe WP27 row T3,
# BBender, 2026-12-08, Longshot v3.2.0, build 1.1.1; plans/world-pickups.md): a touch pickup's own client (five
# checks, 27248) and sender (two clients, 5520), sized by these formulas, loaded and the pickup worked.
CLIENT_PARAM = ".game__attention__ClientParam.bgyml"
ATTENTION_SENDER_PARAM = ".game__component__AttentionSenderParam.bgyml"
SENDER_OWN_KEYS = frozenset({"$parent", "ClientList"})
# Suffix -> (the counted list, overhead, per entry).
LIST_FORMULA: dict[str, tuple[str, int, int]] = {
    CLIENT_PARAM: ("CheckList", 5152, 3088),
    ATTENTION_SENDER_PARAM: ("ClientList", 5120, 8),
}
LIST_COUNTED = tuple(LIST_FORMULA)

# Round 25: all 80 loose native GameBancParam files exactly match this shape formula
# (build e0f3ccfa; plans/rounds/r25-entrances.md). Counts are this file's OWN arrays,
# not inherited arrays. The modified front preloads retain their array shapes.
BANC_PARAM = ".game__banc__GameBancParam.bgyml"
BANC_PARAM_OVERHEAD = 6424
BANC_PARAM_ARRAY_COST = {
    "EnemyAutoPlacementParams": 8,
    "FaroreWindExtraGameDataBool": 8,
    "FaroreWindExtraGameDataInt": 8,
    "NavMeshSceneAndConditionUnits": 88,
    "OverwriteWaterFogParam": 168,
    "WetAreaParam": 128,
    "NpcIgnoreFootIKAreaInfoArray": 96,
}

# R26: exact PouchTable resource; native TypeInfo sizes and array pointers are recorded in the round file.
POUCH_TABLE = "UI/Pouch/PouchTable/PouchTable.game__ui__PouchTable.bgyml"
_POUCH_ARRAYS = (
    "CollectArray",
    "EquipmentArray",
    "ItemArray",
    "MedalArray",
    "NoDisplayArray",
    "OcarinaArray",
    "StoneArray",
)

# Files with a formula of their own: resource path -> (alignment, overhead). GameDataList is one file: its entry
# (1,463,176) is its size (1,462,888, a multiple of 8) + 288, which rounding to 32 would overshoot.
OWN_FORMULA: dict[str, tuple[int, int]] = {
    "GameData/GameDataList.Product.110.byml": (8, 288),
    # Round 22: bag-bomb lift component, native 992 -> 7168 (6176 parsed overhead). The private clone changes
    # only its U32 LiftGrade; no generic LiftableParam rule (36 native members have shape-dependent overhead).
    # Same-shape native/private paths only; audit and provenance in plans/rounds/r22-games.md.
    "Component/LiftableParam/Item_Bomb.game__component__LiftableParam.bgyml": (32, 6176),
    "Component/LiftableParam/Clawshot_BagBomb.game__component__LiftableParam.bgyml": (32, 6176),
    # ActorInfo: 1,934,492 raw -> 1,937,560; Round 7 same-shape model/heap field substitutions, and Round 15's
    # inserted generated-pickup rows (structural growth with the same native formula; unplayed).
    "RSDB/ActorInfo.Product.111.rstbl.byml": (32, 3064),
    # GameActorInfo 574,824 -> 575,112 and PouchActorInfo 49,380 -> 49,672: rounded + 264, the placement files'
    # overhead (build e0f3ccfa, read 2026-11-12). [Inference] the same holds when custom_items adds rows.
    "RSDB/GameActorInfo.Product.111.rstbl.byml": (32, 264),
    "RSDB/PouchActorInfo.Product.111.rstbl.byml": (32, 264),
    # Round 12: EventSetting 509212 -> 509480; same +264 observed in 19/19
    # non-ActorInfo RSDB tables; growth is enabled for these two event registries.
    "RSDB/EventSetting.Product.111.rstbl.byml": (32, 264),
    # The matching analyzed-event registry: 247276 raw -> 247560 allocated.
    "RSDB/GameAnalyzedEventInfo.Product.111.rstbl.byml": (32, 264),
    # R13 native new-game Sequence: 5916 raw -> 6296 allocated, rounded32 +376.
    # 107/108 native Sequence AINBs share this overhead; not a generic AINB rule.
    "Sequence/SetPouchAndStatusForGameStart.module.ainb": (32, 376),
    # R32 Fire chest modules, native 1.1.1/v131072: eight 1597 -> 1976, last 2501 -> 2904.
    # All nine fit round32(size)+376; only the query strings grow, not the graph.
    # Grown files are unplayed until the Fire-cell rows; this is not a generic AINB rule.
    "Logic/FireTemple_Level_Room_02_Prefab_3004.logic.module.ainb": (32, 376),
    "Logic/FireTemple_Level_Room_20_Prefab_7421.logic.module.ainb": (32, 376),
    "Logic/FireTemple_Level_Room_22_Prefab_e0c9.logic.module.ainb": (32, 376),
    "Logic/FireTemple_Level_Room_23_Prefab_efdf.logic.module.ainb": (32, 376),
    "Logic/FireTemple_Level_Room_10_Prefab_b3bc.logic.module.ainb": (32, 376),
    "Logic/FireTemple_Level_Room_04_Prefab_d826.logic.module.ainb": (32, 376),
    "Logic/FireTemple_Level_Room_05_Prefab_5b8f.logic.module.ainb": (32, 376),
    "Logic/FireTemple_Level_Room_11_Prefab_c20f.logic.module.ainb": (32, 376),
    "Logic/FireTemple_Level_Room_17_Prefab_a4ce.logic.module.ainb": (32, 376),
    # The always-loaded effect file: 52,401,096 raw -> 52,405,256, rounded + 4136, where every other effect file is
    # rounded + 264; nothing measured on them predicts the difference (section 51). Measured on this one file, so
    # it equals the native entry plus the rounded growth (BBender, 2026-11-23).
    "Effect/static.Nin_Ounce_NVN2.vsetb.byml": (32, 4136),
}


class RstbError(ValueError):
    pass


@dataclass
class ResourceSizeTable:
    hashes: dict[int, int] = field(default_factory=dict)  # CRC32 of the resource path -> size
    names: dict[str, int] = field(default_factory=dict)  # resource path -> size, for paths whose CRC32 collides
    version: int = 1
    name_size: int = 160

    def get(self, path: str) -> int | None:
        """The entry for a resource path (or a romfs path with ``.zs``), or None when the table has none."""
        path = resource_path(path)
        if path in self.names:
            return self.names[path]
        return self.hashes.get(path_hash(path))

    def set(self, path: str, size: int) -> None:
        """Set the entry for a resource path (or a romfs path with ``.zs``); a new path gets a hash entry."""
        _check_size(path, size)
        path = resource_path(path)
        if path in self.names:
            self.names[path] = size
        else:
            self.hashes[path_hash(path)] = size

    def add(self, path: str, size: int, owner: str | None = None) -> None:
        """Add the entry of a path the table has none for: a hash entry, unless its CRC32 is taken.

        The game's table keeps colliding paths by name and no hash entry for their CRC32 (dump 1.1.1: its 10 name
        entries are 5 pairs of paths sharing a CRC32, none of which has a hash entry). So when another path's hash entry
        holds the CRC32, that path is ``owner`` and its entry moves unchanged into the name entries beside the new one;
        a path whose CRC32 name entries already share joins them. A taken CRC32 without an owner, or an owner that does
        not share it, raises: the entry might be the path's own (an existing resource)."""
        _check_size(path, size)
        path = resource_path(path)
        if path in self.names:
            raise RstbError(f"{path} already has a name entry")
        crc = path_hash(path)
        if crc in self.hashes:
            if owner is None:
                raise RstbError(
                    f"{path}: its CRC32 0x{crc:08x} already has entry {self.hashes[crc]}, and no other path is named "
                    "as its owner"
                )
            owner = resource_path(owner)
            if owner == path or path_hash(owner) != crc or owner in self.names:
                raise RstbError(f"{path}: {owner} does not hold the hash entry of its CRC32 0x{crc:08x}")
            self._check_name(owner)
            self._check_name(path)
            self.names[owner] = self.hashes.pop(crc)
            self.names[path] = size
        elif owner is not None:
            raise RstbError(f"{path}: no hash entry of its CRC32 0x{crc:08x} for {owner} to hold")
        elif any(path_hash(name) == crc for name in self.names):
            self._check_name(path)
            self.names[path] = size
        else:
            self.hashes[crc] = size

    def _check_name(self, path: str) -> None:
        if len(path.encode("utf-8")) >= self.name_size:
            raise RstbError(f"name {path!r} does not fit the {self.name_size}-byte name field with its NUL")


def _check_size(path: str, size: int) -> None:
    if not 0 <= size <= 0xFFFFFFFF:
        raise RstbError(f"size {size} for {path} does not fit in 32 bits")


def resource_path(path: str) -> str:
    """``Banc/A/A_Static.bcett.byml.zs`` -> ``Banc/A/A_Static.bcett.byml``: the key the table uses."""
    return path.removesuffix(".zs")


def path_hash(path: str) -> int:
    return zlib.crc32(resource_path(path).encode("utf-8"))


def read(data: bytes) -> ResourceSizeTable:
    """Parse a decompressed table."""
    if len(data) < _HEADER.size:
        raise RstbError(f"too short for a RESTBL header: {len(data)} bytes")
    magic, version, name_size, hash_count, name_count = _HEADER.unpack_from(data, 0)
    if magic != MAGIC:
        raise RstbError(f"not a RESTBL: magic {magic!r}")
    if version != 1:
        raise RstbError(f"RESTBL version {version} is not supported (only 1)")
    name_entry = struct.Struct(f"<{name_size}sI")
    expected = _HEADER.size + hash_count * _HASH_ENTRY.size + name_count * name_entry.size
    if len(data) != expected:
        raise RstbError(
            f"RESTBL of {hash_count} hash and {name_count} name entries is {expected} bytes, not {len(data)}"
        )
    table = ResourceSizeTable(version=version, name_size=name_size)
    offset = _HEADER.size
    for _ in range(hash_count):
        crc, size = _HASH_ENTRY.unpack_from(data, offset)
        if crc in table.hashes:
            raise RstbError(f"hash 0x{crc:08x} appears twice")
        table.hashes[crc] = size
        offset += _HASH_ENTRY.size
    for _ in range(name_count):
        raw_name, size = name_entry.unpack_from(data, offset)
        name = raw_name.split(b"\0", 1)[0].decode("utf-8")
        if name in table.names:
            raise RstbError(f"name {name!r} appears twice")
        table.names[name] = size
        offset += name_entry.size
    return table


def write(table: ResourceSizeTable) -> bytes:
    """The decompressed table, entries sorted (hashes by value, names by UTF-8 bytes) as the game's are."""
    name_entry = struct.Struct(f"<{table.name_size}sI")
    out = bytearray(_HEADER.pack(MAGIC, table.version, table.name_size, len(table.hashes), len(table.names)))
    for crc in sorted(table.hashes):
        out += _HASH_ENTRY.pack(crc, table.hashes[crc])
    for name in sorted(table.names, key=lambda n: n.encode("utf-8")):
        encoded = name.encode("utf-8")
        if len(encoded) >= table.name_size:
            raise RstbError(f"name {name!r} does not fit the {table.name_size}-byte name field with its NUL")
        out += name_entry.pack(encoded, table.names[name])
    return bytes(out)


def game_banc_param_size(size: int, tree: Mapping[str, Any]) -> int:
    """Own GameBancParam arrays plus its raw bytes, checked against every native file.

    A preload unit costs 160 bytes plus its Vector3 array (12 bytes/point, aligned
    to 8). Height-map layers use the same vector allocation. String references
    and the other variable schema arrays have the measured per-element costs above.
    """
    if not isinstance(tree, Mapping):
        raise RstbError("GameBancParam must be a map")
    known = set(BANC_PARAM_ARRAY_COST) | {"OptimizeChangeBancUnits"}
    if unknown := sorted(key for key, value in tree.items() if isinstance(value, list) and key not in known):
        raise RstbError(f"unmeasured GameBancParam arrays: {unknown}")

    def listed(node: Mapping[str, Any], key: str) -> list:
        value = node.get(key, [])
        if not isinstance(value, list):
            raise RstbError(f"GameBancParam {key} must be an array")
        return value

    def vectors(count: int) -> int:
        return (12 * count + 7) // 8 * 8

    units = listed(tree, "OptimizeChangeBancUnits")
    if any(not isinstance(unit, Mapping) for unit in units):
        raise RstbError("GameBancParam preload units must be maps")
    heights = tree.get("HeightMapParam", {})
    if not isinstance(heights, Mapping):
        raise RstbError("GameBancParam HeightMapParam must be a map")
    raw = (size + ALIGNMENT - 1) // ALIGNMENT * ALIGNMENT
    return (
        raw
        + BANC_PARAM_OVERHEAD
        + sum(160 + vectors(len(listed(unit, "BasePos"))) for unit in units)
        + vectors(len(listed(heights, "MultiLayeredMapHeight")))
        + sum(cost * len(listed(tree, key)) for key, cost in BANC_PARAM_ARRAY_COST.items())
    )


def listed_count(path: str, tree: Any) -> int:
    """The length of the list a :data:`LIST_COUNTED` member's entry counts (:data:`LIST_FORMULA`), from its parsed
    ``tree``. Raises :class:`RstbError` for another type, a tree without that list of its own, or an attention sender
    with own keys besides :data:`SENDER_OWN_KEYS` (no formula was checked for those)."""
    path = resource_path(path)
    if not path.endswith(LIST_COUNTED):
        raise RstbError(f"{path}: a list count only applies to {', '.join(LIST_COUNTED)} files")
    key = next(f[0] for s, f in LIST_FORMULA.items() if path.endswith(s))
    listed = tree.get(key, []) if isinstance(tree, Mapping) else None
    if not isinstance(listed, list):
        raise RstbError(f"{path}: no {key} list of its own")
    if path.endswith(ATTENTION_SENDER_PARAM) and (other := sorted(set(tree) - SENDER_OWN_KEYS)):
        raise RstbError(f"{path}: an attention sender with own keys {other} besides $parent and ClientList")
    return len(listed)


def pouch_table_size(size: int, tree: Mapping[str, Any]) -> int:
    """Measured native PouchTable allocation; reject unmeasured fields and container shapes."""
    arrays = set(_POUCH_ARRAYS) | {"ImportantDoF"}
    scalars = {
        "AutoRotateDegree",
        "AutoRotateStartFrame",
        "EquipCameraMoveSpeed",
        "FitSEStartFrameOffset",
        "ImportantActorApproachRatio",
        "ImportantInCameraSpeed",
        "ImportantOutCameraSpeed",
        "ImportantRotateFrameOffset",
        "ImportantStoneOnlyFovy",
    }
    vectors = {"ImportantInOutPos", "ImportantStoneOnlyCameraAt", "ImportantStoneOnlyCameraPos"}

    def checked(node: Any, schema: Mapping[str, type], label: str) -> None:
        if not isinstance(node, Mapping):
            raise RstbError(f"PouchTable {label} must be a map")
        for key, value in node.items():
            expected = schema.get(key)
            if expected is None or not isinstance(value, expected) or (expected is int and isinstance(value, bool)):
                raise RstbError(f"unmeasured PouchTable {label}.{key} shape: {type(value).__name__}")

    if not isinstance(size, int) or isinstance(size, bool) or size < 0:
        raise RstbError("PouchTable raw size must be a nonnegative integer")
    checked(
        tree,
        {**dict.fromkeys(arrays, list), **dict.fromkeys(scalars, float), **dict.fromkeys(vectors, Mapping)},
        "root",
    )
    for key in vectors:
        if key in tree:
            checked(tree[key], dict.fromkeys(("X", "Y", "Z"), float), key)
    cell_schema = {
        "Actor": list,
        "AssignableItemEnum": int,
        "BtnName": str,
        "SpecialDeal": str,
        "IsChangeActorEquipState": bool,
        "IsChangeMenuIfInputLeftRight": bool,
        "IsChangeRouteByAmiiboMask": bool,
        "LeftBtnParts": str,
        "RightBtnParts": str,
        "RightBtnPartsConsiderAmiiboMask": str,
    }
    actor_schema = {"ActorShort": str, "PouchActorShort": str, "IsUsableAdult": bool, "IsUsableChild": bool}
    buttons = actors = 0
    for key in _POUCH_ARRAYS:
        cells = tree.get(key, [])
        buttons += len(cells)
        for cell in cells:
            checked(cell, cell_schema, key)
            for actor in cell.get("Actor", []):
                checked(actor, actor_schema, f"{key}.Actor")
                actors += 1
    dof = tree.get("ImportantDoF", [])
    for entry in dof:
        checked(entry, {"DoFType": int, "ForcalDist": float, "ForcalRange": float}, "ImportantDoF")
    rounded = (size + ALIGNMENT - 1) // ALIGNMENT * ALIGNMENT
    # Generic parameter resource4992 + root472; every dynamic entry also has an eight-byte pointer.
    return rounded + 4992 + 472 + buttons * (168 + 8) + actors * (80 + 8) + len(dof) * (80 + 8)


def required_size(
    path: str, size: int, components: int | None = None, *, resources: int | None = None, listed: int | None = None
) -> int:
    """The entry a file at ``path`` (resource or romfs path) needs when its decompressed size is ``size``:
    ``size`` rounded up to 32 bytes plus the overhead of its type (:data:`OVERHEAD`), or a file's own formula
    (:data:`OWN_FORMULA`). An actor parameter file (:data:`ACTOR_PARAM`) or a game parameter table
    (:data:`GAME_PARAMETER_TABLE`) also needs ``components``, the number of entries in its own ``Components`` map
    (:data:`COMPONENT_FORMULA`), an animation parameter file (:data:`ANIMATION_PARAM`) ``resources``, the number of
    entries in its own ``AnimationResources`` list, and a Catch client or an attention sender (:data:`LIST_FORMULA`)
    ``listed``, the length of its own counted list (:func:`listed_count`); no other type takes any of them.

    Raises :class:`RstbError` for a type whose formula has not been checked against the game.
    """
    path = resource_path(path)
    rounded = (size + ALIGNMENT - 1) // ALIGNMENT * ALIGNMENT
    if path.endswith(LIST_COUNTED):
        if components is not None or resources is not None:
            raise RstbError(f"{path}: its entry counts its own list, not components or animation resources")
        key, overhead, per_entry = next(f for s, f in LIST_FORMULA.items() if path.endswith(s))
        if listed is None or listed < 0:
            raise RstbError(f"{path}: its entry needs the length of its own {key}, not {listed}")
        return rounded + overhead + per_entry * listed
    if listed is not None:
        raise RstbError(f"{path}: a list count only applies to {', '.join(LIST_COUNTED)} files")
    if path.endswith(ANIMATION_PARAM):
        if components is not None:
            raise RstbError(f"{path}: a component count only applies to {', '.join(COMPONENT_COUNTED)} files")
        if resources is None or resources < 0:
            raise RstbError(f"{path}: an animation parameter's entry needs its own AnimationResources count")
        return rounded + ANIMATION_PARAM_OVERHEAD + ANIMATION_PARAM_PER_RESOURCE * resources
    if resources is not None:
        raise RstbError(f"{path}: an AnimationResources count only applies to animation parameter files")
    if path.endswith(COMPONENT_COUNTED):
        if components is None or components < 0:
            raise RstbError(f"{path}: its entry needs its own component count, not {components}")
        overhead, per_component = next(f for s, f in COMPONENT_FORMULA.items() if path.endswith(s))
        return rounded + overhead + per_component * components
    if components is not None:
        raise RstbError(f"{path}: a component count only applies to {', '.join(COMPONENT_COUNTED)} files")
    if path in OWN_FORMULA:
        alignment, overhead = OWN_FORMULA[path]
        return (size + alignment - 1) // alignment * alignment + overhead
    if path.startswith("ELink2/") and path.endswith(ELINK_TABLE):
        return max(size + ELINK_TABLE_OVERHEAD, rounded + OVERHEAD[".bcett.byml"])
    for suffix, overhead in OVERHEAD.items():
        if path.endswith(suffix):
            return rounded + overhead
    raise RstbError(
        f"no size formula for {path}: only "
        f"{', '.join([*OVERHEAD, *COMPONENT_COUNTED, ANIMATION_PARAM, *LIST_COUNTED, ELINK_TABLE])} "
        "are checked against the game"
    )
