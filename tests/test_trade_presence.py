"""Synthetic geometry only: preserve floor offsets and reject ambiguous/unsupported terrain."""

import struct

import pytest

from clawshot.patch import trade_presence as presence
from clawshot.patch.plan import PatchError


def chunk(tag, payload, *, container=False):
    return struct.pack(">I4s", len(payload) + 8 | (0 if container else 0x40000000), tag) + payload


def phive(kind, sections):
    count = len(sections)
    header = (12 + count * 8 + 15) & ~15
    result = bytearray(header)
    result[:6] = b"Phive\0"
    result[10:12] = bytes((kind, count))
    offsets, sizes = [], []
    for section in sections:
        offsets.append(len(result))
        sizes.append(len(section))
        result.extend(section)
    struct.pack_into(f"<{count}I", result, 12, *offsets)
    struct.pack_into(f"<{count}I", result, 12 + count * 4, *sizes)
    return bytes(result)


def tagfile(data, items=b""):
    return chunk(
        b"TAG0",
        chunk(b"SDKV", b"20250200") + chunk(b"DATA", data) + chunk(b"INDX", chunk(b"ITEM", items), container=True),
        container=True,
    )


def navigation(*, closed=True):
    data = bytearray(0xC0)
    struct.pack_into("<iiHH", data, 0, 0, -1, 4, 0)
    for index in range(4):
        struct.pack_into("<6I", data, 0x10 + index * 24, index, (index + 1) % 4 if closed else index, 0, 0, 0, 0)
    vertices = ((-2.0, 0.0, -2.0, 0.0), (2.0, 0.0, -2.0, 0.0), (2.0, 0.0, 2.0, 0.0), (-2.0, 0.0, 2.0, 0.0))
    for index, vertex in enumerate(vertices):
        struct.pack_into("<4f", data, 0x70 + index * 16, *vertex)
    items = [(0, 0, 0)] * 13
    items[10] = 0x2000000F, 0, 1
    items[11] = 0x20000011, 0x10, 4
    items[12] = 0x20000013, 0x70, 4
    return phive(1, [tagfile(bytes(data), b"".join(struct.pack("<III", *item) for item in items))])


def terrain(*, ambiguous=False, unquantized=False, scale=1.0):
    count = 2 if ambiguous else 1
    data = bytearray(0x90 + count * 64 + count * 28)
    data[0x18] = 7
    struct.pack_into("<3f", data, 0x50, 0.5, 0.5, 0.5)
    struct.pack_into("<iI", data, 0x88, 8, count)
    for index in range(count):
        section = 0x90 + index * 64
        primitives = 0x90 + count * 64 + index * 28
        vertices = primitives + 4
        struct.pack_into("<iI", data, section + 8, primitives - section - 8, 1)
        struct.pack_into("<iI", data, section + 16, vertices - section - 16, 24)
        origin = (0x7FFFFFFF,) * 3 if unquantized else (0, index * 20, 0)
        struct.pack_into("<3i", data, section + 32, *origin)
        struct.pack_into("<4B", data, primitives, 0, 1, 2, 3)
        for vertex, point in enumerate(((0, 0, 0), (8, 0, 0), (8, 4, 8), (0, 4, 8))):
            struct.pack_into("<3H", data, vertices + vertex * 6, *point)
    placement = bytearray(0x30)
    struct.pack_into("<3f", placement, 0, scale, scale, scale)
    struct.pack_into("<3fI", placement, 24, -2.0, 10.0, -2.0, 6)
    return phive(2, [bytes(placement), phive(0, [tagfile(bytes(data))])])


def test_target_stays_inside_the_native_polygon_containing_the_actor():
    assert presence._polygon_centroid(navigation(), (-1.0, 0.0, -1.0), face=0) == (0.0, 0.0)
    with pytest.raises(PatchError, match="not inside"):
        presence._polygon_centroid(navigation(), (5.0, 0.0, 5.0), face=0)
    with pytest.raises(PatchError, match="closed vertex chain"):
        presence._polygon_centroid(navigation(closed=False), (-1.0, 0.0, -1.0), face=0)


def test_terrain_interpolation_preserves_native_origin_offset_over_a_slope():
    original_floor, target_floor = presence._ground_heights(terrain(), ((-1.0, -1.0), (0.0, 0.0)))
    native_origin = 10.625
    relocated_origin = target_floor + native_origin - original_floor
    assert (original_floor, target_floor, relocated_origin) == (10.5, 11.0, 11.125)
    assert relocated_origin - target_floor == native_origin - original_floor


@pytest.mark.parametrize(
    "options,message",
    [
        ({"ambiguous": True}, "ambiguous terrain floor"),
        ({"unquantized": True}, "unquantized terrain"),
        ({"scale": 2.0}, "terrain placement transform"),
    ],
)
def test_unsupported_terrain_never_uses_a_guessed_height(options, message):
    with pytest.raises(PatchError, match=message):
        presence._ground_heights(terrain(**options), ((0.0, 0.0),))


def test_missing_terrain_is_not_replaced_with_navmesh_average_height():
    with pytest.raises(PatchError, match="missing/ambiguous terrain floor"):
        presence._ground_heights(terrain(), ((100.0, 100.0),))
