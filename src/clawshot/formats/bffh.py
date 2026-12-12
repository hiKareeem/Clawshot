"""BFFH UI layout containers: checked section/name maps and in-place pane transforms.

Offsets are file-relative; pane records have no pointer fields. Unknown UI records remain
opaque. No serialized game records or layout templates live here.
"""

import math
import struct
from dataclasses import dataclass


class BffhError(ValueError):
    pass


@dataclass(frozen=True)
class Section:
    name: str
    offset: int
    size: int
    alignment: int
    descriptor: int


@dataclass(frozen=True)
class NameMap:
    names: tuple[str, ...]
    values: tuple[int, ...]
    hashes: tuple[int, ...]
    descriptor: int
    names_offset: int
    values_offset: int
    hashes_offset: int


@dataclass(frozen=True)
class Pane:
    name: str
    offset: int
    parent: int
    end: int
    x: float
    y: float
    scale_x: float
    scale_y: float
    width: float
    height: float
    parts_index: int


class Layout:
    """Lossless UI layout view; writes only explicitly edited pane transform fields."""

    PANE_SIZE = 68

    def __init__(self, data: bytes):
        self._data = bytearray(data)
        if len(data) < 40 or data[:4] != b"BFFH":
            raise BffhError("not a BFFH container")
        if self.u32(8) != len(data):
            raise BffhError(f"declared length {self.u32(8)} differs from {len(data)}")
        section_table, count = self.u64(16), self.u32(24)
        self.root = self.u64(32)
        self._span(section_table, count * 40)
        sections = []
        for i in range(count):
            at = section_table + i * 40
            if data[at : at + 4] != b"BFSI":
                raise BffhError(f"section {i}: missing BFSI header")
            offset, size, alignment = struct.unpack_from("<III", data, at + 4)
            if alignment == 0 or alignment & (alignment - 1) or offset % alignment:
                raise BffhError(f"section {i}: invalid alignment {alignment} at {offset}")
            self._span(offset, size)
            if self.u64(at + 16) != offset:
                raise BffhError(f"section {i}: inconsistent data offset")
            name = self.cstring(at + 24, at + 40)
            sections.append(Section(name, offset, size, alignment, at))
        if len({s.name for s in sections}) != count:
            raise BffhError("duplicate section names")
        ordered = sorted(sections, key=lambda s: s.offset)
        if any(a.offset + a.size > b.offset for a, b in zip(ordered, ordered[1:], strict=False)):
            raise BffhError("overlapping sections")
        self.sections = tuple(sections)
        self.default = self.section("Default")
        self.strings = self.section("StringPool")
        if not self.default.offset <= self.root < self.default.offset + self.default.size:
            raise BffhError("root is outside Default section")
        if data[self.root : self.root + 4] != b"UIL\0":
            raise BffhError("not a UIL layout resource")
        self.version = self.u32(self.root + 8)
        if self.version != 206:
            raise BffhError(f"unsupported UIL version {self.version}")
        self.pane_map = self.name_map(self.root + 32)
        self._panes = self._read_panes()

    def _span(self, offset: int, size: int) -> None:
        if offset < 0 or size < 0 or offset + size > len(self._data):
            raise BffhError(f"range {offset}:{offset + size} outside {len(self._data)} bytes")

    def u32(self, offset: int) -> int:
        self._span(offset, 4)
        return struct.unpack_from("<I", self._data, offset)[0]

    def u64(self, offset: int) -> int:
        self._span(offset, 8)
        return struct.unpack_from("<Q", self._data, offset)[0]

    def cstring(self, offset: int, end: int | None = None) -> str:
        end = len(self._data) if end is None else end
        self._span(offset, end - offset)
        terminator = self._data.find(0, offset, end)
        if terminator < 0:
            raise BffhError(f"unterminated string at {offset}")
        try:
            return self._data[offset:terminator].decode("utf-8")
        except UnicodeDecodeError as error:
            raise BffhError(f"invalid UTF-8 at {offset}") from error

    def section(self, name: str) -> Section:
        for section in self.sections:
            if section.name == name:
                return section
        raise BffhError(f"missing {name} section")

    def name_map(self, descriptor: int) -> NameMap:
        self._span(descriptor, 32)
        names, values, hashes, count, alignment = struct.unpack_from("<QQQII", self._data, descriptor)
        if alignment != 8:
            raise BffhError(f"name map at {descriptor}: alignment {alignment}, expected 8")
        for offset in (names, values, hashes):
            self._span(offset, count * 8)
        labels = tuple(self.cstring(self.u64(names + i * 8)) for i in range(count))
        if len(set(labels)) != count:
            raise BffhError(f"duplicate names in map at {descriptor}")
        return NameMap(
            labels,
            tuple(self.u64(values + i * 8) for i in range(count)),
            tuple(self.u64(hashes + i * 8) for i in range(count)),
            descriptor,
            names,
            values,
            hashes,
        )

    def _read_panes(self) -> tuple[Pane, ...]:
        panes = []
        count = len(self.pane_map.names)
        for i, (name, offset) in enumerate(zip(self.pane_map.names, self.pane_map.values, strict=True)):
            self._span(offset, self.PANE_SIZE)
            parent = struct.unpack_from("<i", self._data, offset + 40)[0]
            end = self.u32(offset + 52)
            if not -1 <= parent < i or not i < end <= count:
                raise BffhError(f"pane {name}: invalid parent/end {parent}/{end} at index {i}")
            scale_x, scale_y = struct.unpack_from("<ff", self._data, offset + 16)
            x, y = struct.unpack_from("<ff", self._data, offset + 28)
            width, height = struct.unpack_from("<ff", self._data, offset + 44)
            panes.append(
                Pane(name, offset, parent, end, x, y, scale_x, scale_y, width, height, self.u32(offset + 64) >> 16)
            )
        return tuple(panes)

    @property
    def panes(self) -> tuple[Pane, ...]:
        return self._panes

    def set_transform(self, name: str, *, x: float, y: float, scale: float) -> None:
        if not all(math.isfinite(value) for value in (x, y, scale)) or scale <= 0:
            raise BffhError("pane transform must be finite with positive scale")
        pane = next((p for p in self._panes if p.name == name), None)
        if pane is None:
            raise BffhError(f"missing pane {name!r}")
        struct.pack_into("<ff", self._data, pane.offset + 16, scale, scale)
        struct.pack_into("<ff", self._data, pane.offset + 28, x, y)
        self._panes = self._read_panes()

    def append_parts_panes(self, template: str, names: tuple[str, ...]) -> None:
        """Append simple parts instances under the template's trailing parent subtree.

        UIL206 has aligned file-relative string references. Pane POD records and name-hash
        arrays are explicitly excluded from relocation. Callers must qualify opaque
        resource records against their supported source before using this editor.
        """
        if not names or len(set(names)) != len(names) or set(names) & set(self.pane_map.names):
            raise BffhError("new pane names must be nonempty, unique and absent")
        for name in names:
            _short_name_hash(name)
        pane = next((p for p in self._panes if p.name == template), None)
        if pane is None or pane.parent < 0:
            raise BffhError(f"missing non-root template {template!r}")
        parts = self.name_map(self.root + 0xC0)
        if pane.parts_index >= len(parts.names) or parts.names[pane.parts_index] != template:
            raise BffhError("template pane/parts indices disagree")
        source = parts.values[pane.parts_index]
        self._span(source, 0x70)
        if (
            self.u64(source + 8)
            or self.u64(source + 24)
            or self.u64(source + 16)
            or self.u64(source + 32)
            or self.u64(source + 40) != source + 72
            or self.u64(source + 48) != 0x800000001
            or self.u64(source + 56) != source + 96
            or self.u64(source + 72) != source + 80
            or self._data[source + 96 : source + 112] != bytes(16)
        ):
            raise BffhError("template is not a simple one-parameter parts instance")
        old_count, extra_count = len(self._panes), len(names)
        if len(parts.names) + extra_count >= 0xFFFF:
            raise BffhError("parts indices exceed their 16-bit field")
        ancestors, index = [], pane.parent
        while index >= 0:
            ancestor = self._panes[index]
            if ancestor.end != old_count:
                raise BffhError("template parent must end at the last pane")
            ancestors.append(ancestor)
            index = ancestor.parent

        # Scalars can coincidentally equal a file offset. Never relocate pane data or hashes.
        maps = [
            self.name_map(self.root + offset)
            for offset in (0x20, 0x40, 0x60, 0x80, 0xA0, 0xC0, 0xE0, 0x100, 0x140, 0x160, 0x180)
        ]
        scalar_spans = [(p.offset, p.offset + self.PANE_SIZE) for p in self._panes]
        scalar_spans += [(m.hashes_offset, m.hashes_offset + len(m.names) * 8) for m in maps]
        pool_start, pool_end = self.strings.offset, self.strings.offset + self.strings.size
        if pool_end != len(self._data) or self.default.offset + self.default.size != pool_start:
            raise BffhError("editor requires adjacent Default/StringPool sections ending at EOF")
        refs = [
            at
            for at in range(self.default.offset, pool_start - 7, 8)
            if pool_start <= self.u64(at) < pool_end and not any(low <= at < high for low, high in scalar_spans)
        ]
        extra = bytearray()

        def allocate(size: int) -> int:
            padding = (-(pool_start + len(extra))) % 8
            extra.extend(bytes(padding))
            offset = pool_start + len(extra)
            extra.extend(bytes(size))
            return offset

        pane_offsets, part_offsets = [], []
        for i in range(extra_count):
            new_pane = allocate(self.PANE_SIZE)
            extra[new_pane - pool_start : new_pane - pool_start + self.PANE_SIZE] = self._data[
                pane.offset : pane.offset + self.PANE_SIZE
            ]
            struct.pack_into("<I", extra, new_pane - pool_start + 52, old_count + i + 1)
            low_word = self.u32(pane.offset + 64) & 0xFFFF
            struct.pack_into("<I", extra, new_pane - pool_start + 64, ((len(parts.names) + i) << 16) | low_word)
            new_part = allocate(0x70)
            extra[new_part - pool_start : new_part - pool_start + 0x70] = self._data[source : source + 0x70]
            for field, target in ((40, 72), (56, 96), (72, 80)):
                struct.pack_into("<Q", extra, new_part - pool_start + field, new_part + target)
            struct.pack_into("<I", extra, new_part - pool_start + 64, old_count + i)
            pane_offsets.append(new_pane)
            part_offsets.append(new_part)

        arrays = []
        for mapping in (self.pane_map, parts):
            total = len(mapping.names) + extra_count
            arrays.append((allocate(total * 8), allocate(total * 8), allocate(total * 8 + 32)))
        extra.extend(bytes((-(pool_start + len(extra))) % 8))
        delta = len(extra)
        new_strings = bytearray()
        new_name_offsets = []
        for name in names:
            new_name_offsets.append(pool_end + delta + len(new_strings))
            new_strings.extend(name.encode("utf-8") + b"\0")
        out = self._data[:pool_start] + extra + self._data[pool_start:] + new_strings
        for at in refs:
            struct.pack_into("<Q", out, at, self.u64(at) + delta)
        for part in part_offsets:
            for field in (0, 80):
                original = self.u64(source + field)
                if not pool_start <= original < pool_end:
                    raise BffhError("parts blueprint/parameter name is outside StringPool")
                struct.pack_into("<Q", out, part + field, original + delta)
        for mapping, offsets, added_values in (
            (self.pane_map, arrays[0], pane_offsets),
            (parts, arrays[1], part_offsets),
        ):
            name_array, value_array, hash_array = offsets
            old_names = [self.u64(mapping.names_offset + i * 8) + delta for i in range(len(mapping.names))]
            all_names = [*old_names, *new_name_offsets]
            all_values = [*mapping.values, *added_values]
            all_hashes = [*mapping.hashes, *(_short_name_hash(name) for name in names)]
            for array, values in ((name_array, all_names), (value_array, all_values), (hash_array, all_hashes)):
                for i, value in enumerate(values):
                    struct.pack_into("<Q", out, array + i * 8, value)
            struct.pack_into("<QQQII", out, mapping.descriptor, name_array, value_array, hash_array, len(all_names), 8)
        for ancestor in ancestors:
            struct.pack_into("<I", out, ancestor.offset + 52, old_count + extra_count)
        struct.pack_into("<I", out, 8, len(out))
        struct.pack_into("<I", out, self.default.descriptor + 8, self.default.size + delta)
        struct.pack_into(
            "<II", out, self.strings.descriptor + 4, pool_start + delta, self.strings.size + len(new_strings)
        )
        struct.pack_into("<Q", out, self.strings.descriptor + 16, pool_start + delta)
        rebuilt = type(self)(bytes(out))
        self.__dict__.update(rebuilt.__dict__)

    def to_bytes(self) -> bytes:
        return bytes(self._data)


def _short_name_hash(name: str) -> int:
    """CityHash64's 8..16-byte case, the supported appended UI pane-name domain."""
    data = name.encode("utf-8")
    size = len(data)
    if not 8 <= size <= 16 or b"\0" in data:
        raise BffhError("appended pane names must occupy 8..16 UTF-8 bytes without NUL")
    mask = (1 << 64) - 1
    k2 = 0x9AE16A3B2F90404F
    multiplier = (k2 + size * 2) & mask

    def rotate(value: int, shift: int) -> int:
        return ((value >> shift) | (value << (64 - shift))) & mask

    a = (int.from_bytes(data[:8], "little") + k2) & mask
    b = int.from_bytes(data[-8:], "little")
    c = (rotate(b, 37) * multiplier + a) & mask
    d = ((rotate(a, 25) + b) * multiplier) & mask
    first = ((c ^ d) * multiplier) & mask
    first ^= first >> 47
    second = ((d ^ first) * multiplier) & mask
    second ^= second >> 47
    return (second * multiplier) & mask
