"""Boss-heart pickups, retaining the room's spawn and persistence wiring.

BossHeart destinations accept the compatibility table's native palette (:data:`NATIVE_ITEMS`) and generated
ocarina, song, Boomerang and Megaton Hammer world actors (:func:`floor_items`), never inventory-only Item_*
actors or the bare known-crashing Obj_Arrow_Fire. Generated floor actors use that body's pack through the
shared builder (``patch.pickup_builder``). Ocarina admission is per kind (``ocarina_pickup.KINDS``); the table
now admits Fairy at all three floor kinds after its recorded roof and rupee plays. See r7-drops.md for the eight
Logic_Create gates and the pending King Dodongo Save/Continue check.

A generated item is written as the actor of BossHeart's collection contract (``Table.world_actor``; W49: the
button, no fetch, its plain actor); the raw writer refuses another contract's actor (A23.6). So is a native item
(W50, W53): the game's own heart container and heart piece stand here as they are, the shields and the tunics as
their variants on the generated body (``Obj_Clawshot_Shield_Hylian``), lifted like every generated pickup; so is the
red rupee since plan task 12 (``Obj_Clawshot_Rupee_Red``, a bundle keeping its grant).
"""

from collections.abc import Mapping, Sequence
from dataclasses import replace

from clawshot.census.definitions import Definition
from clawshot.census.scan import HEART_CONTAINER, Location
from clawshot.formats import byml
from clawshot.generate import Settings
from clawshot.generate.fill import shuffled_locations
from clawshot.patch import getitem, ocarina_pickup, pickup_table
from clawshot.patch import items as item_actors
from clawshot.patch.items import ItemActors
from clawshot.patch.plan import PatchError
from clawshot.patch.write import FileChanges
from clawshot.world.model import World

SHUFFLE = "BossHeart"
HEART = "Obj_Heart_Container"  # the boss heart source's own actor
TABLE = pickup_table.table()
NATIVE_ITEMS = {item: actor for item, actor in TABLE.palette(SHUFFLE).items() if not TABLE.items[item].generated}
"""Logical grant -> the actor a boss heart shows for each native item (D27's palette): the game's own floor actor
or its variant (plan 23.6), from the compatibility table; shared with Freestanding, whose contract is the same."""
OCARINA_PICKUPS = {
    item: actor for item, actor in TABLE.palette(SHUFFLE).items() if TABLE.items[item].actor in ocarina_pickup.PICKUPS
}
"""The ocarinas' generated floor actors (ocarina-song-drops-everywhere 1.4) the table admits at boss hearts."""
PICKUPS = TABLE.actors(SHUFFLE)
"""Every actor the boss-heart writer may put on a saved heart: the table's BossHeart actors."""
LIFTED = TABLE.lifted_actors()
"""Generated Arrow-body actors needing lift, every contract variant of each (A23.6: the lift is the body's, not
the contract's); body classification does not admit a destination."""
FLOOR_LIFT = 0.3
"""Metres a lifted pickup floats above the heart's spot. The ocarinas sat very low, one clipping into the Kakariko
cow-pen roof (BBender, run G1, 2026-11-24); 0.3 m is a first value for BBender to judge in game."""


def place(path: str, actor: dict, pickup: str) -> None:
    """Swap a placed heart ``actor`` to ``pickup``; a :data:`LIFTED` pickup also rises :data:`FLOOR_LIFT`."""
    actor["Gyaml"] = pickup
    if not TABLE.lifted(pickup):
        return
    translate = actor.get("Translate")
    if not isinstance(translate, list) or len(translate) != 3:
        raise PatchError(f"{path}: heart {actor.get('Hash')} has no Translate to lift: {translate!r}")
    translate[1] = type(translate[1])(float(translate[1]) + FLOOR_LIFT)


def floor_items(
    world: World, settings: Settings, actors: ItemActors, *, kind: str, trial: bool = False
) -> dict[str, str]:
    """Logic item -> the actor for this floor kind: the compatibility table's palette (with ``trial``, also its
    private-trial items), narrowed by policy only (spec 1.3). Native pickups always stay; a generated one needs its
    item in the world, an ocarina a kind of ``ocarina_pickup.KINDS`` (the table's, plus Token) and a song
    ``songs = anywhere``."""
    out = {}
    for item, actor in TABLE.palette(kind, trial=trial).items():
        if TABLE.items[item].generated:
            native = actors.actors.get(item, "")
            if (
                item not in world.items
                or (native in ocarina_pickup.KINDS and kind not in ocarina_pickup.KINDS[native])
                or (native in getitem.SONG_MODELS and settings.songs != "anywhere")
            ):
                continue
        out[item] = actor
    return out


def pickup_for(
    name: str, item: str, pickups: Mapping[str, str], location_pickups: Mapping[str, str] | None, *, kind: str
) -> str:
    """The world actor ``name`` (a location of ``kind``) shows for ``item`` of the kind's palette ``pickups``: the
    item's actor of ``kind``'s contract, or for another player's item (one actor per location) the one named for this
    location (``pickup_builder.location_pickups``) of that contract (plan 23.6)."""
    if item not in TABLE.items or not TABLE.items[item].per_location:
        return pickups[item]
    if name not in (location_pickups or {}):
        raise PatchError(f"{name}: {item!r} has no pickup named for this location")
    return TABLE.world_actor(TABLE.items[item], kind, member=location_pickups[name])


def changes(placements: Mapping[int, str], census: Sequence[Location]) -> FileChanges:
    """Replace saved heart actors by Hash on every copy, never their script groups."""
    locations = {loc.id: loc for loc in census}
    files: dict[str, dict[int, str]] = {}
    for actor_id, pickup in placements.items():
        loc = locations.get(actor_id)
        if loc is None or loc.kind != HEART_CONTAINER or loc.actor != HEART or not loc.has_save_flag:
            raise PatchError(f"{actor_id}: not a saved boss Heart Container")
        TABLE.check_writer(pickup, SHUFFLE, f"{actor_id}: {pickup!r} is not a supported boss-heart pickup")
        for path in loc.files:
            files.setdefault(path, {})[actor_id] = pickup
    return {path: _transform(path, targets) for path, targets in sorted(files.items())}


def _transform(path: str, targets: Mapping[int, str]):
    def transform(data: bytes) -> bytes:
        document = byml.load(data)
        tree = document.root
        edits = []
        for actor_id, pickup in targets.items():
            found = [a for a in tree.get("Actors", []) if a.get("Hash") == actor_id]
            if len(found) != 1 or found[0].get("Gyaml") != HEART:
                raise PatchError(f"{path}: stale boss heart {actor_id}: {found!r}")
            references = [
                ref
                for group in tree.get("AiGroups", [])
                for ref in group.get("References", [])
                if ref.get("Reference") == actor_id
            ]
            if len(references) != 1 or not references[0].get("Id", "").startswith(HEART + "_"):
                raise PatchError(f"{path}: heart {actor_id} lost its native logic binding: {references!r}")
            for key in ("SimultaneousGroups", "FarDeleteGroups"):
                memberships = [group for group in tree.get(key, []) if actor_id in group]
                if len(memberships) != 1 or memberships[0].count(actor_id) != 1:
                    raise PatchError(f"{path}: heart {actor_id} has invalid {key}: {memberships!r}")
            edits.append((found[0], pickup))
        for actor, pickup in edits:
            place(path, actor, pickup)
        out = byml.dump(document)
        if byml.difference(tree, byml.read(out)) is not None:
            raise PatchError(f"{path}: changed boss hearts do not read back")
        return out

    return transform


def seed_setup(
    world: World,
    settings: Settings,
    census: Sequence[Location],
    definitions: Sequence[Definition],
    vanilla: Mapping[str, str],
    *,
    location_pickups: Mapping[str, str] | None = None,
):
    """Restrict BossHeart destinations to :func:`floor_items` (``Settings.location_type_items``), intersecting a
    palette already given. The fill fills them from that palette first; no other item can reach them."""
    shuffled = shuffled_locations(world, settings)
    checks = [name for name in shuffled if world.locations[name].type == SHUFFLE]
    locations = {loc.id: loc for loc in census}
    linked = {}
    for name in checks:
        found = [d for d in definitions if d.kind == HEART_CONTAINER and (d.oot_randomizer_name or d.name) == name]
        if len(found) != 1 or found[0].id not in locations:
            raise PatchError(f"{name}: expected one census boss heart")
        loc = locations[found[0].id]
        if loc.kind != HEART_CONTAINER or loc.actor != HEART or not loc.has_save_flag:
            raise PatchError(f"{name}: not a saved native boss heart")
        linked[name] = loc.id
    pickups = floor_items(world, settings, item_actors.load(), kind=SHUFFLE)
    palettes = dict(settings.location_type_items)
    palette = [item for item in pickups if item in palettes.get(SHUFFLE, pickups)]
    pickups = {item: pickups[item] for item in palette}
    settings = replace(settings, location_type_items={**palettes, SHUFFLE: tuple(palette)})

    def step(placements: Mapping[str, str]) -> FileChanges:
        targets = {}
        for name, actor_id in linked.items():
            item = placements[name]
            if item not in pickups:
                raise PatchError(f"{name}: {item!r} has no boss-heart pickup in this seed's palette")
            if (pickup := pickup_for(name, item, pickups, location_pickups, kind=SHUFFLE)) != HEART:
                targets[actor_id] = pickup
        return changes(targets, census)

    return settings, step
