"""Provisional private-r26 spatial policy; Kareem's played acceptance is still required.

Only the enabled adapter changes the two native NPCs and their colocated hostile actor.
The target is derived from read-only native navigation/terrain, never a stored game-data dump.
These are closed readers for qualified resources, not a general Phive/AINB editor.
"""

import hashlib
import math
import struct
from pathlib import Path

from clawshot.formats import byml, rstb, zsdic
from clawshot.patch.gamedata import BuiltFile
from clawshot.patch.plan import PatchError
from clawshot.patch.write import FileChanges

BANC = "Banc/LostWood/LostWood_Adult_Static.bcett.byml.zs"
LOGIC = "Logic/LostWood_Adult_Prefab_b5e7.logic.module.ainb"
NAVIGATION = "Phive/NavMesh/LostWood_Adult.Nin_Ounce_NVN2.bphnm.zs"
COLLISION = "Phive/StaticCompoundBody/LostWood/LostWood_Adult_X0_Z0.Nin_Ounce_NVN2.bphsc.zs"
GROG = 11959891550395380870
FADO = 4375222428486358625
FADO_ANCHOR = 17404268641527642622
HOSTILE = 10854362429972047231
SOURCE_HASHES = {
    LOGIC: "4261a4ae55afbd8e97e7afa81a32f78e19e78fcf9452bbdf06cc77d897852f64",
    NAVIGATION: "f685f1b7afcaa5aa1b8ae7849ee2ea8906e7a2e2ac4fe70110b49df36e3ea981",
    COLLISION: "853f333dbdc299d8b9539d1586040bd7daaea2240448a436345655cb6e1859af",
}


def _qualified(path: str, data: bytes) -> None:
    actual = hashlib.sha256(data).hexdigest()
    if actual != SOURCE_HASHES[path]:
        raise PatchError(f"trade presence: unsupported {path}: SHA256 {actual}")


def _phive_sections(data: bytes, base: int, kind: int) -> list[tuple[int, int]]:
    if base < 0 or base + 12 > len(data) or data[base : base + 6] != b"Phive\0" or data[base + 10] != kind:
        raise PatchError("trade presence: unexpected Phive container")
    count = data[base + 11]
    if not count or base + 12 + count * 8 > len(data):
        raise PatchError("trade presence: invalid Phive section table")
    offsets = struct.unpack_from(f"<{count}I", data, base + 12)
    sizes = struct.unpack_from(f"<{count}I", data, base + 12 + count * 4)
    result = [(base + offset, size) for offset, size in zip(offsets, sizes, strict=True) if size]
    if any(offset < base or offset + size > len(data) for offset, size in result):
        raise PatchError("trade presence: Phive section outside its source")
    return result


def _havok(data: bytes, section: tuple[int, int]) -> dict[bytes, tuple[int, int]]:
    start, size = section
    leaves = {}

    def visit(at: int, end: int) -> None:
        while at < end:
            if at + 8 > end:
                raise PatchError("trade presence: truncated Havok chunk")
            word = struct.unpack_from(">I", data, at)[0]
            length = word & 0x3FFFFFFF
            if length < 8 or at + length > end:
                raise PatchError("trade presence: Havok chunk outside its parent")
            tag = data[at + 4 : at + 8]
            if word & 0x40000000:
                if tag in leaves:
                    raise PatchError(f"trade presence: repeated Havok leaf {tag!r}")
                leaves[tag] = at + 8, at + length
            else:
                visit(at + 8, at + length)
            at += length

    if data[start + 4 : start + 8] != b"TAG0":
        raise PatchError("trade presence: missing Havok tagfile")
    length = struct.unpack_from(">I", data, start)[0] & 0x3FFFFFFF
    if length > size:
        raise PatchError("trade presence: Havok root exceeds its section")
    visit(start, start + length)
    if b"SDKV" not in leaves or data[slice(*leaves[b"SDKV"])] != b"20250200":
        raise PatchError("trade presence: unsupported Havok SDK")
    if b"DATA" not in leaves or b"ITEM" not in leaves:
        raise PatchError("trade presence: missing Havok data/item arrays")
    return leaves


def _polygon_centroid(data: bytes, origin: tuple[float, float, float], face: int = 4961) -> tuple[float, float]:
    sections = [row for row in _phive_sections(data, 0, 1) if data[row[0] + 4 : row[0] + 8] == b"TAG0"]
    if len(sections) != 1:
        raise PatchError("trade presence: navigation has no unique tagfile")
    tags = _havok(data, sections[0])
    base, end = tags[b"DATA"]
    item_start, item_end = tags[b"ITEM"]
    if (item_end - item_start) % 12:
        raise PatchError("trade presence: invalid navigation item table")
    items = list(struct.iter_unpack("<III", data[item_start:item_end]))

    def table(index: int, kind: int, fmt: str):
        if index >= len(items):
            raise PatchError("trade presence: missing navigation table")
        actual, offset, count = items[index]
        stride = struct.calcsize(fmt)
        if actual != kind or base + offset + stride * count > end:
            raise PatchError(f"trade presence: unsupported navigation table {index}: {items[index]}")
        return list(struct.iter_unpack(fmt, data[base + offset : base + offset + stride * count]))

    faces = table(10, 0x2000000F, "<iiHH")
    edges = table(11, 0x20000011, "<6I")
    vertices = table(12, 0x20000013, "<4f")
    if face >= len(faces):
        raise PatchError("trade presence: missing qualified navigation face")
    first, _, count, _ = faces[face]
    if count < 3 or first < 0 or first + count > len(edges):
        raise PatchError("trade presence: invalid navigation face edges")
    selected = edges[first : first + count]
    if any(
        edge[0] >= len(vertices) or edge[1] != selected[(index + 1) % count][0] for index, edge in enumerate(selected)
    ):
        raise PatchError("trade presence: navigation polygon is not a closed vertex chain")
    polygon = [vertices[edge[0]] for edge in selected]

    def contains(x: float, z: float) -> bool:
        crosses = [
            (b[0] - a[0]) * (z - a[2]) - (b[2] - a[2]) * (x - a[0])
            for a, b in zip(polygon, polygon[1:] + polygon[:1], strict=True)
        ]
        return all(value >= -1e-6 for value in crosses) or all(value <= 1e-6 for value in crosses)

    centre = sum(point[0] for point in polygon) / count, sum(point[2] for point in polygon) / count
    if not contains(origin[0], origin[2]) or not contains(*centre):
        raise PatchError("trade presence: native NPC/candidate is not inside the qualified polygon")
    return centre


def _ground_heights(data: bytes, points: tuple[tuple[float, float], ...]) -> tuple[float, ...]:
    sections = _phive_sections(data, 0, 2)
    nested = [row for row in sections if data[row[0] : row[0] + 6] == b"Phive\0"]
    if len(nested) != 1:
        raise PatchError("trade presence: no unique terrain shape")
    shape = nested[0][0]
    placement = [row for row in sections if row[1] == 0x30 and row[0] + row[1] == shape]
    if len(placement) != 1:
        raise PatchError("trade presence: no qualified terrain placement")
    offset = placement[0][0]
    if (
        struct.unpack_from("<3f", data, offset) != (1.0, 1.0, 1.0)
        or data[offset + 12 : offset + 24] != bytes(12)
        or struct.unpack_from("<I", data, offset + 36)[0] != 6
    ):
        raise PatchError("trade presence: unsupported terrain placement transform")
    translate = struct.unpack_from("<3f", data, offset + 24)
    sections = [row for row in _phive_sections(data, shape, 0) if data[row[0] + 4 : row[0] + 8] == b"TAG0"]
    if len(sections) != 1:
        raise PatchError("trade presence: no unique terrain tagfile")
    tags = _havok(data, sections[0])
    root, end = tags[b"DATA"]
    if root + 0x90 > end or data[root + 0x18] != 7:
        raise PatchError("trade presence: terrain is not the supported native mesh")
    scale = struct.unpack_from("<3f", data, root + 0x50)
    relative, count = struct.unpack_from("<iI", data, root + 0x88)
    first = root + 0x88 + relative
    if not all(math.isfinite(value) and 0 < value < 1 for value in scale) or first < root or first + count * 64 > end:
        raise PatchError("trade presence: invalid terrain geometry sections")
    hits = [[] for _ in points]
    local_points = [(x - translate[0], z - translate[2]) for x, z in points]

    def array(section: int, field: int, stride: int) -> tuple[int, int]:
        at = section + field
        relative, size = struct.unpack_from("<iI", data, at)
        start = at + relative
        if start < root or start + size * stride > end:
            raise PatchError("trade presence: terrain array outside data")
        return start, size

    for index in range(count):
        section = first + index * 64
        primitive_at, primitive_count = array(section, 8, 4)
        vertex_at, vertex_bytes = array(section, 16, 1)
        primitives = list(struct.iter_unpack("<4B", data[primitive_at : primitive_at + primitive_count * 4]))
        if not primitives:
            continue
        vertex_count = max(max(primitive) for primitive in primitives) + 1
        if vertex_count * 6 > vertex_bytes:
            raise PatchError("trade presence: truncated quantized terrain vertices")
        origin = struct.unpack_from("<3i", data, section + 32)
        if origin == (0x7FFFFFFF,) * 3:
            raise PatchError("trade presence: unqualified unquantized terrain section")
        vertices = [
            tuple(
                (value + origin[axis]) * scale[axis]
                for axis, value in enumerate(struct.unpack_from("<3H", data, vertex_at + vertex * 6))
            )
            for vertex in range(vertex_count)
        ]
        for point_index, (x, z) in enumerate(local_points):
            if not (
                min(v[0] for v in vertices) <= x <= max(v[0] for v in vertices)
                and min(v[2] for v in vertices) <= z <= max(v[2] for v in vertices)
            ):
                continue
            for a, b, c, d in primitives:
                triples = ((a, b, c), (a, c, d)) if c != d else ((a, b, c),)
                for ia, ib, ic in triples:
                    va, vb, vc = vertices[ia], vertices[ib], vertices[ic]
                    denominator = (vb[2] - vc[2]) * (va[0] - vc[0]) + (vc[0] - vb[0]) * (va[2] - vc[2])
                    if abs(denominator) < 1e-10:
                        continue
                    u = ((vb[2] - vc[2]) * (x - vc[0]) + (vc[0] - vb[0]) * (z - vc[2])) / denominator
                    v = ((vc[2] - va[2]) * (x - vc[0]) + (va[0] - vc[0]) * (z - vc[2])) / denominator
                    if min(u, v, 1 - u - v) >= -1e-7:
                        hits[point_index].append(u * va[1] + v * vb[1] + (1 - u - v) * vc[1] + translate[1])
    floors = []
    for values in hits:
        if not values or max(values) - min(values) > 1e-5:
            raise PatchError(f"trade presence: missing/ambiguous terrain floor: {values}")
        floors.append(values[0])
    return tuple(floors)


def logic_transform(data: bytes) -> bytes:
    _qualified(LOGIC, data)
    content = bytearray(data)
    # Qualified actor inputs: Fado, the colocated hostile, Grog. Native AnchorAction1 uses
    # precisely this default-input form; zero query count disconnects obsolete step predicates.
    for record, query_count, node, alive in (
        (0x1640, 0x9A, 9, True),
        (0x16B0, 0x112, 15, False),
        (0x1720, 0x18A, 7, True),
    ):
        if (
            struct.unpack_from("<3I", data, record + 4) != (node | (1 << 16), 0, 1)
            or struct.unpack_from("<H", data, query_count)[0] != 1
        ):
            raise PatchError("trade presence: qualified creation input differs")
        struct.pack_into("<3I", content, record + 4, 0xFFFF, 0x1800000, int(alive))
        struct.pack_into("<H", content, query_count, 0)
    return bytes(content)


def _actor(tree: dict, identity: int, gyaml: str) -> dict:
    found = [actor for actor in tree["Actors"] if actor.get("Hash") == identity]
    if len(found) != 1 or found[0].get("Gyaml") != gyaml:
        raise PatchError(f"trade presence: native actor identity changed: {identity}")
    return found[0]


def build_presence(romfs: str | Path, *, enabled: bool = False) -> tuple[FileChanges, list[BuiltFile]]:
    if not enabled:
        return {}, []
    root = Path(romfs)
    dictionaries = zsdic.Dictionaries.from_romfs(root)

    def read(path: str) -> bytes:
        raw = (root / path).read_bytes()
        data = dictionaries.decompress(path, raw) if path.endswith(".zs") else raw
        if path in SOURCE_HASHES:
            _qualified(path, data)
        return data

    native = byml.read(read(BANC))
    fado = _actor(native, FADO, "Npc_Kokiri_Fado_Adult")
    anchor = _actor(native, FADO_ANCHOR, "AnchorAction1")
    _actor(native, GROG, "Npc_Hylia_017_Adult")
    _actor(native, HOSTILE, "Enemy_SkullKid")
    if fado.get("Translate") != anchor.get("Translate"):
        raise PatchError("trade presence: Fado no longer shares her native anchor")
    origin = tuple(float(value) for value in fado["Translate"])
    x, z = _polygon_centroid(read(NAVIGATION), origin)
    original_floor, target_floor = _ground_heights(read(COLLISION), ((origin[0], origin[2]), (x, z)))
    target = [byml.F32(x), byml.F32(target_floor + origin[1] - original_floor), byml.F32(z)]

    def relocate(data: bytes) -> bytes:
        document = byml.load(data)
        for identity, gyaml, expected in (
            (FADO, "Npc_Kokiri_Fado_Adult", fado),
            (FADO_ANCHOR, "AnchorAction1", anchor),
        ):
            actor = _actor(document.root, identity, gyaml)
            if not byml.same(actor, expected):
                raise PatchError(f"trade presence: actor changed before relocation: {identity}")
            actor["Translate"] = target.copy()
        encoded = byml.dump(document)
        if not byml.same(byml.read(encoded), document.root):
            raise PatchError("trade presence: relocated Banc does not round-trip")
        return encoded

    data = read(LOGIC)
    content = logic_transform(data)
    table = rstb.read(dictionaries.decompress(rstb.TABLE_PATH, (root / rstb.TABLE_PATH).read_bytes()))
    entry = table.get(LOGIC)
    if len(content) != len(data) or entry is None or entry < len(content):
        raise PatchError(f"trade presence: missing/short native module allocation {entry!r}")
    return {BANC: relocate}, [BuiltFile(LOGIC, content, len(data), len(content), entry)]
