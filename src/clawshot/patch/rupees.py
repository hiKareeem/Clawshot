"""Ordinary placed rupees: retain native pickup identity and each source's saved Hash.

Every qualified source admits the full authorized palette on every surface class: native floor pickups and
rupee colours, generated Fairy/Time ocarinas, Boomerang, Megaton Hammer and anywhere songs, as the compatibility
table admits them. Explicit world exclusions still narrow a source. Native Hash, placement ID, parameters and
every copy are retained. Scripted sources need their exact fingerprinted wiring, and generated pickups reuse
the existing floor lift. Raw inventory-only major-item actors never enter this writer's palette.

A generated item is written as the actor of Rupee's collection contract (``Table.world_actor``; W49, W51: touch with
the full hold-up, fetchable, its ``_TouchFetch`` actor); the raw writer refuses another contract's actor (A23.6).
A native item too (W50, W53, W54): the rupee colours, the shields and the tunics are the game's own actors, already
touch and fetchable; the heart piece and the heart container are their ``_TouchFetch`` variants on the generated body,
lifted.
"""

# SPDX-License-Identifier: Apache-2.0
# Changed from Goggles of Truth by AbyssDragonModding, src/game/world.zig
# (stageKind, scrub_drop_flag, scanStages) and src/generator/patches.zig (patchActor),
# at 523487f37adf5637c28786c752d5124e5865d06e: Zig -> Python, exact saved-source
# qualification, per-copy snapshots and fail-closed script checks for Clawshot's
# writer. See _goggles/LICENSE.txt, _goggles/THIRD_PARTY.md and root NOTICE.

import copy
import hashlib
import tomllib
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from functools import partial
from pathlib import Path, PurePosixPath
from typing import Any

from clawshot.census.definitions import Definition
from clawshot.census.scan import RUPEE, RUPEE_ACTORS, Location
from clawshot.formats import byml
from clawshot.generate import Settings
from clawshot.generate.fill import shuffled_locations
from clawshot.patch import drops
from clawshot.patch import items as item_actors
from clawshot.patch.drops import TABLE, floor_items, pickup_for
from clawshot.patch.items import ItemActors
from clawshot.patch.plan import PatchError
from clawshot.patch.write import FileChanges
from clawshot.world.model import World

SHUFFLE = "Rupee"
PICKUPS = TABLE.actors(SHUFFLE)
"""The compatibility table's Rupee actors: the native floor palette, the rupee colours and the generated pickups it
admits there (both ocarinas, the songs, the Boomerang and the Megaton Hammer). A major item's own native actor is
never written. A seed's item palette and any explicit world exclusions narrow it per source."""
_NATIVE = {item: actor for item, actor in TABLE.palette(SHUFFLE).items() if not TABLE.items[item].generated}
ITEMS = {**{item: actor for item, actor in sorted(_NATIVE.items()) if actor in RUPEE_ACTORS}, **_NATIVE}
"""Logic item -> the actor a rupee source shows for each native item (the table's native Rupee palette): the source
colours first, by name, then the other native floor pickups; the game's own actor, or the hearts' variants."""
SCRUB_DROP_FLAG = "Enemy_Scrub_Deku_ItemDrop"
EXCLUDED_AREAS = frozenset({"BancBasedResource", "DreamWorld", "SageRoom"})

# Only fingerprints of the two native letter-prefab bindings; no decoded game data.
# Every replacement retains the original group wiring.
_BINDING_CONTRACTS = {
    int(actor_hash): files
    for actor_hash, files in tomllib.loads(
        (Path(__file__).resolve().parents[1] / "data" / "rupee_bindings.toml").read_text(encoding="utf-8")
    ).items()
}


@dataclass(frozen=True)
class Source:
    """A qualified location and private native snapshots, never serialized into the catalogue."""

    location: Location
    copies: tuple[tuple[str, dict[str, Any]], ...]


def _references(tree: Mapping, actor_id: int) -> list[Any]:
    refs = [
        {"AiGroups": group}
        for group in tree.get("AiGroups", [])
        if any(ref.get("Reference") == actor_id for ref in group.get("References", []))
    ]
    for key in ("SimultaneousGroups", "FarDeleteGroups"):
        refs.extend({key: group} for group in tree.get(key, []) if actor_id in group)
    for actor in tree.get("Actors", []):
        refs.extend(
            {"Hash": actor.get("Hash"), "Links": link} for link in actor.get("Links", []) if link.get("Dst") == actor_id
        )
    return refs


def _check_actor(path: str, actor: Mapping, location: Location, tree: Mapping) -> None:
    if actor.get("Gyaml") != location.actor or actor.get("Phive", {}).get("Placement", {}).get("ID") != location.id:
        raise PatchError(f"{path}: rupee {location.id} lost its native actor/placement identity: {actor!r}")
    presence = actor.get("Presence") or {}
    if str(presence.get("FlagName", "")).startswith(SCRUB_DROP_FLAG):
        raise PatchError(f"{path}: rupee {location.id} is a scrub-gated drop")
    if presence:
        raise PatchError(f"{path}: rupee {location.id} has an unaudited Presence: {presence!r}")
    dynamic = actor.get("Dynamic") or {}
    expected = {"IsInZoraRiver": True} if location.area == "ZoraRiver" else {}
    if not byml.same(dynamic, expected):
        raise PatchError(f"{path}: rupee {location.id} has unexpected instance parameters: {dynamic!r}")
    refs = _references(tree, location.id)
    expected_binding = _BINDING_CONTRACTS.get(location.id, {}).get(path)
    fingerprint = hashlib.sha256(byml.write({"bindings": refs})).hexdigest() if refs else None
    if (
        actor.get("Links")
        or actor.get("Rails")
        or (location.id in _BINDING_CONTRACTS and expected_binding is None)
        or fingerprint != expected_binding
    ):
        raise PatchError(
            f"{path}: rupee {location.id} has unaudited script/group/link bindings: "
            f"expected {expected_binding!r}, found {fingerprint!r}: {refs!r}"
        )


def qualify(location: Location, banc: Mapping[str, Any], game_data: Mapping[str, Any]) -> Source:
    """Validate every exact copy and permanent saved row before constructing a writer.

    ``banc`` holds decompressed trees for all files in the census location. Neither
    native data nor snapshots are written to the repository or the player's dump.
    """
    if (
        location.kind != RUPEE
        or location.actor not in RUPEE_ACTORS
        or location.vanilla_item != location.actor
        or not location.has_save_flag
        or not location.files
    ):
        raise PatchError(f"{location.id}: not a saved ordinary placed rupee")
    if len(set(location.files)) != len(location.files):
        raise PatchError(f"{location.id}: duplicate rupee source files")
    observed = {
        path
        for path, tree in banc.items()
        if isinstance(tree, Mapping) and any(actor.get("Hash") == location.id for actor in tree.get("Actors", []))
    }
    if observed != set(location.files):
        raise PatchError(f"{location.id}: rupee copy files differ from census: {sorted(observed)!r}")
    rows = [row for row in game_data.get("Data", {}).get("Bool64bitKey", []) if row.get("Hash") == location.id]
    if len(rows) != 1 or rows[0].get("ResetTypeValue") != 24 or rows[0].get("SaveFileIndex") != 0:
        raise PatchError(f"{location.id}: expected one permanent saved rupee row (reset24/file0): {rows!r}")
    copies = []
    for path in location.files:
        parts = PurePosixPath(path).parts
        if (
            len(parts) != 3
            or parts[0] != "Banc"
            or parts[1] != location.area
            or parts[1] in EXCLUDED_AREAS
            or parts[2].startswith("Demo_")
            or not parts[2].endswith(".bcett.byml.zs")
        ):
            raise PatchError(f"{location.id}: not an eligible rupee placement file: {path!r}")
        tree = banc.get(path)
        if not isinstance(tree, Mapping) or not isinstance(tree.get("Actors"), list):
            raise PatchError(f"{path}: missing rupee placement tree")
        found = [actor for actor in tree["Actors"] if actor.get("Hash") == location.id]
        if len(found) != 1:
            raise PatchError(f"{path}: expected one rupee {location.id}, found {len(found)}: {found!r}")
        _check_actor(path, found[0], location, tree)
        copies.append((path, copy.deepcopy(found[0])))
    return Source(location, tuple(copies))


def _transform(data: bytes, *, path: str, targets: Sequence[tuple[Source, dict, str]]) -> bytes:
    document = byml.load(data)
    tree = document.root
    actors = tree.get("Actors") if isinstance(tree, Mapping) else None
    if not isinstance(actors, list):
        raise PatchError(f"{path}: no Actors list for rupee replacements")
    edits = []
    for source, original, pickup in targets:
        location = source.location
        found = [actor for actor in actors if actor.get("Hash") == location.id]
        if len(found) != 1 or not byml.same(found[0], original):
            raise PatchError(f"{path}: stale rupee {location.id}: {found!r}")
        _check_actor(path, found[0], location, tree)
        edits.append((found[0], pickup))
    for actor, pickup in edits:
        drops.place(path, actor, pickup)
    result = byml.dump(document)
    if (difference := byml.difference(tree, byml.read(result))) is not None:
        raise PatchError(f"{path}: changed rupees do not read back: {difference}")
    return result


def changes(placements: Mapping[int, str], sources: Sequence[Source]) -> FileChanges:
    """Replace a qualified source by its actual pickup actor; generated actors use the existing floor lift.

    Source completion stays independent of the reward actor. A different Hash
    giving the same reward remains an independent check, including across ages.
    Instance parameters and audited script groups are preserved, never dropped to make a replacement fit.
    """
    by_id = {source.location.id: source for source in sources}
    if len(by_id) != len(sources):
        raise PatchError("duplicate qualified rupee source identities")
    files: dict[str, list[tuple[Source, dict, str]]] = {}
    for actor_id, pickup in placements.items():
        source = by_id.get(actor_id)
        if source is None:
            raise PatchError(f"{actor_id}: no qualified rupee source")
        TABLE.check_writer(pickup, SHUFFLE, f"{actor_id}: {pickup!r} is not a qualified native rupee replacement")
        if pickup == source.location.actor:
            continue
        for path, original in source.copies:
            files.setdefault(path, []).append((source, copy.deepcopy(original), pickup))
    return {path: partial(_transform, path=path, targets=tuple(targets)) for path, targets in sorted(files.items())}


def ceiling(world: World, settings: Settings, actors: ItemActors) -> dict[str, str]:
    """Logic item -> actor a Rupee source may take before a seed's palette and exclusions: :data:`ITEMS` (colours
    first), then the floor palette the table admits here (``drops.floor_items``, policy applied)."""
    return {**ITEMS, **floor_items(world, settings, actors, kind=SHUFFLE)}


def seed_setup(
    world: World,
    settings: Settings,
    census: Sequence[Location],
    definitions: Sequence[Definition],
    vanilla: Mapping[str, str],
    *,
    banc: Mapping[str, Any],
    game_data: Mapping[str, Any],
    location_pickups: Mapping[str, str] | None = None,
):
    """Qualify selected ``Rupee`` sources and intersect the full floor palette with any given palette.

    The world's shuffled ``Rupee`` locations are the admission input: a catalogue source without one keeps its
    native rupee and is never read. Selecting the kind with none refuses, never shuffles zero spots. Each needs one
    rupee definition by name, its one census row (definition area/actor, world area) and :func:`qualify`; its remake
    item (``vanilla``, else the world's) must be the :data:`ITEMS` name of that native colour, so an unmoved reward
    writes nothing. ``banc`` holds the parsed tree of every placement file with a selected source (romfs path ->
    tree), ``game_data`` the parsed GameDataList; neither is written. Explicit world ``excluded_items`` narrow a
    source before fill, external placement validation and this patch step.
    """
    if SHUFFLE not in settings.shuffle:
        return settings, None
    checks = [name for name in shuffled_locations(world, settings) if world.locations[name].type == SHUFFLE]
    if not checks:
        raise PatchError(f"{SHUFFLE} shuffle selects no admitted world {SHUFFLE} location: qualification is held")
    named: dict[str, list[Definition]] = {}
    for d in definitions:
        named.setdefault(d.oot_randomizer_name or d.name, []).append(d)
    rows: dict[int | str, list[Location]] = {}
    for loc in census:
        rows.setdefault(loc.id, []).append(loc)
    linked: dict[str, Source] = {}
    for name in checks:
        found = named.get(name, [])
        if len(found) != 1 or found[0].kind != RUPEE:
            raise PatchError(f"{name}: expected one census rupee definition, found {found!r}")
        definition = found[0]
        locs = rows.get(definition.id, [])
        if len(locs) != 1:
            raise PatchError(f"{name}: expected one census row {definition.id}, found {locs!r}")
        loc = locs[0]
        area = world.locations[name].area
        if (loc.kind, loc.area, loc.actor) != (RUPEE, definition.area, definition.vanilla_item) or loc.area != area:
            raise PatchError(f"{name}: definition {definition!r}, census {loc!r} and world area {area!r} disagree")
        item = vanilla.get(name, world.locations[name].vanilla)
        if ITEMS.get(item) != loc.actor:
            raise PatchError(f"{name}: remake item {item!r} is not the native {loc.actor} of its source")
        linked[name] = qualify(loc, banc, game_data)
    if len({source.location.id for source in linked.values()}) != len(linked):
        raise PatchError(f"world {SHUFFLE} locations share a source: {sorted(linked)}")
    palettes = dict(settings.location_type_items)
    given = palettes.get(SHUFFLE)
    pickups = {
        item: actor
        for item, actor in ceiling(world, settings, item_actors.load()).items()
        if item in world.items and (given is None or item in given)
    }
    settings = replace(settings, location_type_items={**palettes, SHUFFLE: tuple(pickups)})
    sources = tuple(linked.values())

    def step(placements: Mapping[str, str]) -> FileChanges:
        targets = {}
        for name, source in linked.items():
            item = placements.get(name)
            if item not in pickups or item in world.locations[name].excluded_items:
                raise PatchError(f"{name}: {item!r} has no admitted pickup in this seed's {SHUFFLE} palette/surface")
            targets[source.location.id] = pickup_for(name, item, pickups, location_pickups, kind=SHUFFLE)
        return changes(targets, sources)

    return settings, step
