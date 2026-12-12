"""Opt-in adult-trade quick-select entries, with the native Items grid unchanged.

Each actor has a real table row and a bound but hidden pause widget. The native strip
uses those rows independently; no ownership aliases, pool admission or public option.
"""

import copy
import hashlib
import struct
from dataclasses import dataclass
from pathlib import Path

from clawshot.formats import bffh, byml, rstb, sarc, zsdic
from clawshot.patch.gamedata import BuiltFile
from clawshot.patch.plan import PatchError
from clawshot.patch.write import FileChanges

TABLE = "UI/Pouch/PouchTable/PouchTable.game__ui__PouchTable.bgyml"
ARCHIVE = "UI/Layout2Archive/Common.Product.100.Nin_Ounce_NVN2.blarc.zs"
MEMBER = "PaItemMenu_00.buil"
LAYOUT_SHA256 = "7d04acbd9673fa0ead4737b467b9401caafbf6197f0b79ea3d00a11ccfaae7ea"
TABLE_SHA256 = "f115dd58b7e09aa0ce77dca026a434d249c07d7427180a769414230d4260afae"
ADULT_ACTORS = (
    "Item_PocketEgg",
    "Item_PocketCucco",
    "Item_CojiroCucco",
    "Item_OddMushroom",
    "Item_OddPowder",
    "Item_PoacherSaw",
    "Item_BrokenSword",
    "Item_Prescription",
    "Item_EyeballFrog",
    "Item_EyeDrop",
    "Item_ClaimCheck",
)
CHILD_ACTORS = frozenset(("Item_ZeldaLetter", "Item_AlarmCucco", "Item_WeirdEgg"))
PANES = tuple(f"Pa_ItemIcon_{i:02d}" for i in range(25, 36))


@dataclass(frozen=True)
class Build:
    changes: FileChanges
    files: tuple[BuiltFile, ...]
    member_size: int
    new_member_size: int


def table_transform(data: bytes) -> bytes:
    document = byml.load(data)
    rows = document.root.get("ItemArray")
    if not isinstance(rows, list) or len(rows) != 24:
        raise PatchError(f"{TABLE}: expected the 24 native item cells")
    trade, amiibo = rows[22:24]
    if trade.get("BtnName") != "Pa_ItemIcon_23" or amiibo.get("BtnName") != "Pa_ItemIcon_24":
        raise PatchError(f"{TABLE}: trade/Amiibo binding differs from supported native layout")
    actors = trade.get("Actor", [])
    indexed = {row.get("ActorShort"): row for row in actors}
    if len(indexed) != len(actors) or set(indexed) != set(ADULT_ACTORS) | CHILD_ACTORS:
        raise PatchError(f"{TABLE}: native trade identities differ: {sorted(indexed, key=str)}")
    # Preserve child ordering/flags and the native trade cell; Amiibo and all other arrays stay native.
    trade["Actor"] = [row for row in actors if row["ActorShort"] in CHILD_ACTORS]
    for name, pane in zip(ADULT_ACTORS, PANES, strict=True):
        rows.append({"Actor": [copy.deepcopy(indexed[name])], "BtnName": pane})
    encoded = byml.dump(document)
    if difference := byml.difference(document.root, byml.read(encoded)):
        raise PatchError(f"{TABLE}: selector table readback differs: {difference}")
    return encoded


def layout_transform(data: bytes, *, expected_sha256: str, enabled: bool = False) -> bytes:
    if not enabled:
        return data
    # Opaque animation/material records contain serialized pointers: qualify the exact input.
    actual = hashlib.sha256(data).hexdigest()
    if actual != expected_sha256:
        raise PatchError(f"{MEMBER}: unqualified layout input {actual}, expected {expected_sha256}")
    layout = bffh.Layout(data)
    old_count = len(layout.panes)
    layout.append_parts_panes("Pa_ItemIcon_23", PANES)
    rebuilt = bytearray(layout.to_bytes())
    # UIL206 initial-visible is bit0 at pane+0x38. Keep native widget bindings, but
    # skip drawing/navigation of the new parts just like native hidden equipment.
    # Stock refresh opens the child layout, not this hidden parent parts pane.
    for pane in layout.panes[old_count:]:
        struct.pack_into("<I", rebuilt, pane.offset + 56, layout.u32(pane.offset + 56) & ~1)
    return bytes(rebuilt)


def build(romfs: str | Path | None = None, *, enabled: bool = False) -> Build:
    if not enabled:
        return Build({}, (), 0, 0)
    if romfs is None:
        raise PatchError("enabled trade selector requires a native RomFS")
    romfs = Path(romfs)
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    table_data = (romfs / TABLE).read_bytes()
    if hashlib.sha256(table_data).hexdigest() != TABLE_SHA256:
        raise PatchError(f"{TABLE}: unqualified native table input")
    archive_data = dictionaries.decompress(ARCHIVE, (romfs / ARCHIVE).read_bytes())
    native = sarc.read(archive_data)
    if MEMBER not in native:
        raise PatchError(f"{ARCHIVE}: missing {MEMBER}")
    files = dict(native)
    files[MEMBER] = layout_transform(native[MEMBER], expected_sha256=LAYOUT_SHA256, enabled=True)
    rebuilt = sarc.write(files)
    if sarc.read(rebuilt) != files:
        raise PatchError(f"{ARCHIVE}: selector archive does not read back")
    table = rstb.read(dictionaries.decompress(rstb.TABLE_PATH, (romfs / rstb.TABLE_PATH).read_bytes()))
    entry = table.get(ARCHIVE)
    if entry is None or len(rebuilt) > len(archive_data) or len(rebuilt) > entry:
        raise PatchError(
            f"{ARCHIVE}: archive cannot retain native allocation: "
            f"old={len(archive_data)} new={len(rebuilt)} entry={entry}"
        )
    compressed = dictionaries.compress(ARCHIVE, rebuilt)
    if dictionaries.decompress(ARCHIVE, compressed) != rebuilt:
        raise PatchError(f"{ARCHIVE}: compressed selector archive does not read back")
    built = BuiltFile(ARCHIVE, compressed, len(archive_data), len(rebuilt), entry)
    return Build({TABLE: table_transform}, (built,), len(native[MEMBER]), len(files[MEMBER]))
