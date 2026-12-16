"""The chest-only Bomb Bag carrier, separate from the pouch actor the get flow grants.

The Small Bag supplies the body and get presentation. The carrier must have its own
ActorName and effective PouchActor: a chest can mark its content acquired before the
tier selector runs, so a native Bomb Bag cannot also be the chest content.
"""

from bisect import bisect_left
from collections.abc import Mapping
from dataclasses import dataclass
from functools import partial
from pathlib import Path

from clawshot.formats import byml, msbt, sarc, zsdic
from clawshot.patch import actor_packs, custom_items, text
from clawshot.patch.actor_packs import actor_member, component_ref, reference, work_path
from clawshot.patch.plan import PatchError
from clawshot.patch.songs import pouch_member
from clawshot.patch.tokens import BUNDLE_KEY, GRANT_KEY, POUCH_DEFAULT
from clawshot.patch.write import FileChanges, NewFile, NewFiles
from clawshot.save import key

FAMILY = "Progressive Bomb Bag"
CARRIER = "Item_Clawshot_ProgressiveBombBag"
DONOR = "Item_BombBag_Small"
DONOR_PACK = custom_items.PACK.format(actor=DONOR)
CARRIER_PACK = custom_items.PACK.format(actor=CARRIER)
NAME_REF = custom_items.ACTOR_NAME_REF.format(actor=CARRIER)
POUCH_REF = "PouchContentRef"
LARGE_GET_TYPE = byml.U32(key(custom_items.POUCH_ROW["PouchGetType"]))


@dataclass(frozen=True)
class Carrier:
    actors: dict[str, str]  # progressive family -> physical chest content
    changes: FileChanges
    new_files: NewFiles
    flags: list[str]


def _check_chain(members: Mapping[str, bytes], start: str, *, builtin: str | None = None) -> None:
    """Check the shape and termination of an ActorParam or PouchContentParam inheritance chain."""
    seen: set[str] = set()
    name = start
    while True:
        if name in seen:
            raise PatchError(f"{name}: its $parent chain loops")
        if name not in members:
            if name == builtin:
                return
            raise PatchError(f"{DONOR_PACK}: {name} missing from the source pack")
        seen.add(name)
        node = byml.read(members[name])
        if not isinstance(node, dict):
            raise PatchError(f"{name}: not a parameter map")
        if builtin is None and "Components" in node and not isinstance(node["Components"], dict):
            raise PatchError(f"{name}: Components is not a map: {node['Components']!r}")
        if "$parent" not in node:
            return
        parent = node["$parent"]
        name = reference(parent)
        if not name or not name.endswith(".bgyml"):
            raise PatchError(f"{start}: invalid $parent reference {parent!r}")


def _pack(data: bytes) -> tuple[NewFile, str]:
    donor = sarc.read(data)
    donor_param = actor_member(DONOR)
    _check_chain(donor, donor_param)
    source = actor_packs.closure([donor], DONOR)
    donor_key = text.text_key(donor, DONOR)
    if source.components.get("ActorNameRef") != custom_items.ACTOR_NAME_REF.format(actor=donor_key):
        raise PatchError(f"{DONOR}: invalid ActorNameRef {source.components.get('ActorNameRef')!r}")
    model = reference(source.components.get("ModelInfoRef"))
    if not model or model not in source.members:
        raise PatchError(f"{DONOR}: its ModelInfoRef does not name a packed model component: {model!r}")
    parent = reference(source.components.get(POUCH_REF))
    if not parent or not parent.endswith(".game__component__PouchContentParam.bgyml"):
        raise PatchError(f"{DONOR}: invalid {POUCH_REF} {source.components.get(POUCH_REF)!r}")
    _check_chain(donor, parent, builtin=POUCH_DEFAULT)

    actor, pouch = actor_member(CARRIER), pouch_member(CARRIER)
    name_member = NAME_REF.removeprefix("?")
    if taken := sorted({actor, pouch, name_member} & (donor.keys() | source.external | source.actors)):
        raise PatchError(f"{DONOR_PACK}: carrier paths already taken: {taken}")
    components = {"ActorNameRef": NAME_REF, POUCH_REF: component_ref(pouch)}
    own_pouch = {GRANT_KEY: work_path(actor), "GetType": LARGE_GET_TYPE}
    added = {
        actor: {"$parent": work_path(donor_param), "Components": components},
        pouch: {"$parent": work_path(parent), **own_pouch},
    }
    members = donor | {name: byml.write(node) for name, node in added.items()}
    written = sarc.write(members)
    back = sarc.read(written)
    if back != members:
        raise PatchError(f"{CARRIER}: carrier pack failed read-back")
    for name, node in added.items():
        if (difference := byml.difference(node, byml.read(back[name]))) is not None:
            raise PatchError(f"{name}: failed read-back: {difference}")

    packed = actor_packs.closure([back], CARRIER)
    if packed.components != source.components | components or text.text_key(back, CARRIER) != CARRIER:
        raise PatchError(f"{CARRIER}: carrier components do not preserve the donor body and replace its identity")
    if missing := sorted(packed.external - source.external - {name_member}):
        raise PatchError(f"{CARRIER}: references resources the native body does not resolve: {missing}")
    if extra_actors := sorted(packed.actors - source.actors):
        raise PatchError(f"{CARRIER}: carrier adds unexpected actor references: {extra_actors}")
    body_members = source.members.keys() - {reference(source.components["ActorNameRef"])}
    if packed.members.keys() != body_members | {actor, pouch}:
        raise PatchError(f"{CARRIER}: carrier closure does not keep the donor body's packed members")

    effective = actor_packs.resolve_node([back], pouch, builtin=POUCH_DEFAULT)
    if not byml.same({name: effective.get(name) for name in own_pouch}, own_pouch):
        raise PatchError(f"{CARRIER}: effective pouch has the wrong identity or GetType: {effective!r}")
    if any(effective.get(field) for field in (BUNDLE_KEY, "BundleActor", "SmallBagActor")):
        raise PatchError(f"{DONOR}: inherited pouch names a bundle or automatic bag: {effective!r}")

    # The common writer measures the two new members by type (including the leaf's own component count).
    return NewFile(written, copied=dict.fromkeys(donor, DONOR_PACK)), donor_key


def _registry(data: bytes, *, path: str, donor_key: str) -> bytes:
    document = byml.load(data)
    rows = document.root
    if not isinstance(rows, list) or any(
        not isinstance(row, dict) or not isinstance(row.get("__RowId"), str) or not row["__RowId"] for row in rows
    ):
        raise PatchError(f"{path}: not a list of named rows")
    ids = [row["__RowId"] for row in rows]
    if any(a >= b for a, b in zip(ids, ids[1:], strict=False)):
        raise PatchError(f"{path}: rows are not uniquely sorted by __RowId")
    at = bisect_left(ids, DONOR)
    if at == len(ids) or ids[at] != DONOR:
        raise PatchError(f"{path}: no {DONOR} row")
    donor = rows[at]
    at = bisect_left(ids, CARRIER)
    if at < len(ids) and ids[at] == CARRIER:
        raise PatchError(f"{path}: already has a row {CARRIER}")
    if path == custom_items.ACTOR_INFO:
        if any(row.get("ActorName") == CARRIER for row in rows):
            raise PatchError(f"{path}: already has an ActorName {CARRIER}")
        if donor.get("ActorName") != donor_key:
            raise PatchError(f"{path}: {DONOR} ActorName {donor.get('ActorName')!r} disagrees with {donor_key!r}")
        row = {**donor, "ActorName": CARRIER}
    elif path == custom_items.POUCH_ACTOR_INFO:
        row = dict(custom_items.POUCH_ROW)
    else:
        row = dict(donor)
    row["__RowId"] = CARRIER
    rows.insert(at, row)
    written = byml.dump(document)
    if (difference := byml.difference(rows, byml.read(written))) is not None:
        raise PatchError(f"{path}: failed read-back: {difference}")
    return written


def _archive(data: bytes, *, language: str, donor_key: str) -> bytes:
    pouch = sarc.read(data).get(text.POUCH_TEXT)
    if pouch is None:
        raise PatchError(f"{language}: no message file {text.POUCH_TEXT}")
    messages = msbt.read(pouch).messages
    additions = {}
    for suffix in custom_items.TEXT_LABELS:
        label = donor_key + suffix
        if label not in messages:
            raise PatchError(f"{language} {text.POUCH_TEXT}: no message labelled {label}")
        additions[CARRIER + suffix] = messages[label]
    return text.add_messages({text.POUCH_TEXT: additions})(data)


def build(romfs: str | Path) -> Carrier:
    """Build the neutral Bomb Bag chest content and its registry, text and save dependencies."""
    root = Path(romfs)
    if (root / CARRIER_PACK).exists():
        raise PatchError(f"{CARRIER_PACK}: the dump already has the carrier pack")
    for path in (zsdic.PACK_PATH, DONOR_PACK, *custom_items.TABLES):
        if not (root / path).is_file():
            raise PatchError(f"the dump has no {path}, which the Bomb Bag carrier needs")
    languages = text.languages(root)
    if not languages:
        raise PatchError("the dump has no Mals language archives for the Bomb Bag carrier")
    dictionaries = zsdic.Dictionaries.from_romfs(root)
    file, donor_key = _pack(dictionaries.decompress(DONOR_PACK, (root / DONOR_PACK).read_bytes()))
    changes = {path: partial(_registry, path=path, donor_key=donor_key) for path in custom_items.TABLES}
    changes.update(
        {
            text.archive_path(language): partial(_archive, language=language, donor_key=donor_key)
            for language in languages
        }
    )
    flags = [f"{kind}.{CARRIER}" for kind in ("HavePlayedGetEvent", "IsGet")]
    return Carrier({FAMILY: CARRIER}, changes, {CARRIER_PACK: file}, flags)
