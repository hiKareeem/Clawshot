"""Synthetic UIL records, constructed here: no extracted layout fixture."""

import struct

import pytest

from clawshot.formats.bffh import BffhError, Layout, _short_name_hash


def layout_fixture(template="PaneSeed"):
    root = 0x100
    data = bytearray(0x300)
    for relative in (0x20, 0x40, 0x60, 0x80, 0xA0, 0xC0, 0xE0, 0x100, 0x140, 0x160, 0x180):
        struct.pack_into("<QQQII", data, root + relative, 0, 0, 0, 0, 8)

    def allocate(size):
        data.extend(bytes((-len(data)) % 8))
        at = len(data)
        data.extend(bytes(size))
        return at

    pane_offsets = [allocate(68), allocate(68)]
    for i, at in enumerate(pane_offsets):
        struct.pack_into("<ff", data, at + 16, 1.0, 1.0)
        struct.pack_into("<i", data, at + 40, -1 if i == 0 else 0)
        struct.pack_into("<ff", data, at + 44, 100.0, 120.0)
        struct.pack_into("<I", data, at + 52, 2)
        struct.pack_into("<I", data, at + 64, 0xFFFFFFFF if i == 0 else 0xFFFF)
    part = allocate(0x70)
    for field, target in ((40, 72), (56, 96), (72, 80)):
        struct.pack_into("<Q", data, part + field, part + target)
    struct.pack_into("<II", data, part + 48, 1, 8)
    struct.pack_into("<I", data, part + 64, 1)
    struct.pack_into("<f", data, part + 88, 3.5)

    maps = []
    for relative, names, values in (
        (0x20, ("RootPane", template), pane_offsets),
        (0xC0, (template,), [part]),
    ):
        name_array, value_array, hash_array = (
            allocate(len(names) * 8),
            allocate(len(names) * 8),
            allocate(len(names) * 8 + 32),
        )
        struct.pack_into("<QQQII", data, root + relative, name_array, value_array, hash_array, len(names), 8)
        for i, value in enumerate(values):
            struct.pack_into("<Q", data, value_array + i * 8, value)
        maps.append((names, name_array, hash_array))
    pool = len(data)
    strings = bytearray()

    def string(text):
        at = pool + len(strings)
        strings.extend(text.encode() + b"\0")
        return at

    addresses = {text: string(text) for text in ("RootPane", template, "PartBase", "Pattern0", "Layout00")}
    for names, name_array, hash_array in maps:
        for i, name in enumerate(names):
            struct.pack_into("<Q", data, name_array + i * 8, addresses[name])
            struct.pack_into("<Q", data, hash_array + i * 8, _short_name_hash(name))
    struct.pack_into("<Q", data, part, addresses["PartBase"])
    struct.pack_into("<Q", data, part + 80, addresses["Pattern0"])
    struct.pack_into("<Q", data, root + 24, addresses["Layout00"])
    binary = b"\x7f\x19\x00\x81\x04\x00"
    binary_at = pool + len(strings)
    struct.pack_into("<Q", data, root + 16, binary_at)
    strings.extend(binary)
    # Legal scalar bytes deliberately resemble an offset: never treat pane/hash POD as pointers.
    struct.pack_into("<Q", data, pane_offsets[1], addresses[template])
    struct.pack_into("<Q", data, maps[0][2], addresses[template])
    data.extend(strings)
    data[:4] = b"BFFH"
    struct.pack_into("<IIQIIQ", data, 8, len(data), 8, 0x80, 2, 0x28, root)
    data[0x28:0x2B] = b"UI\0"
    for descriptor, offset, size, alignment, name in (
        (0x80, root, pool - root, 8, b"Default"),
        (0xA8, pool, len(strings), 1, b"StringPool"),
    ):
        struct.pack_into("<4sIIIQ", data, descriptor, b"BFSI", offset, size, alignment, offset)
        data[descriptor + 24 : descriptor + 24 + len(name)] = name
    data[root : root + 4] = b"UIL\0"
    struct.pack_into("<I", data, root + 8, 206)
    return bytes(data), pane_offsets, binary, addresses


def test_appended_parts_preserve_existing_scalars_strings_and_instance_links():
    original, offsets, binary, addresses = layout_fixture()
    layout = Layout(original)
    old_pool = original[layout.strings.offset :]
    scalar = original[offsets[1] : offsets[1] + 8]
    old_hash = layout.pane_map.hashes[0]
    layout.append_parts_panes("PaneSeed", ("PaneNew1", "PaneNew2", "PaneNew3"))
    written = layout.to_bytes()
    readback = Layout(written)
    assert readback.pane_map.names == ("RootPane", "PaneSeed", "PaneNew1", "PaneNew2", "PaneNew3")
    assert written[readback.strings.offset : readback.strings.offset + len(old_pool)] == old_pool
    assert written[offsets[1] : offsets[1] + 8] == scalar
    assert readback.pane_map.hashes[0] == old_hash
    pointer = readback.u64(readback.root + 16)
    assert written[pointer : pointer + len(binary)] == binary
    parts = readback.name_map(readback.root + 0xC0)
    for i, pane in enumerate(readback.panes[2:], start=1):
        assert pane.parent == 0 and pane.end == i + 2 and pane.parts_index == i
        record = parts.values[i]
        assert readback.u32(record + 64) == i + 1
        assert readback.u64(record + 40) == record + 72
        assert readback.u64(record + 56) == record + 96
        assert readback.u64(record + 72) == record + 80
        assert readback.cstring(readback.u64(record)) == "PartBase"
        assert readback.cstring(readback.u64(record + 80)) == "Pattern0"
    assert readback.panes[0].end == 5
    assert readback.panes[1].end == 2


def test_repositioning_only_updates_the_requested_transform_fields():
    data, offsets, _, _ = layout_fixture()
    layout = Layout(data)
    layout.set_transform("PaneSeed", x=12.5, y=-40, scale=0.5)
    written = layout.to_bytes()
    changed = set(range(offsets[1] + 16, offsets[1] + 24)) | set(range(offsets[1] + 28, offsets[1] + 36))
    assert all(before == after for i, (before, after) in enumerate(zip(data, written, strict=True)) if i not in changed)
    pane = Layout(written).panes[1]
    assert (pane.x, pane.y, pane.scale_x, pane.scale_y) == (12.5, -40, 0.5, 0.5)


@pytest.mark.parametrize("names", [(), ("PaneSeed",), ("PaneNew1", "PaneNew1"), ("short",)])
def test_invalid_extension_does_not_mutate_the_layout(names):
    data, _, _, _ = layout_fixture()
    layout = Layout(data)
    with pytest.raises(BffhError):
        layout.append_parts_panes("PaneSeed", names)
    assert layout.to_bytes() == data


def test_unterminated_section_name_is_rejected_before_layout_access():
    data, _, _, _ = layout_fixture()
    invalid = bytearray(data)
    invalid[0x98:0xA8] = b"X" * 16
    with pytest.raises(BffhError, match="unterminated"):
        Layout(bytes(invalid))
