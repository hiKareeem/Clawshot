"""The shared world-pickup builder (plans/world-pickups.md, plan task 6; spec 2.1-2.4, 2.6).

One builder makes every generated world pickup ``Obj_Clawshot_*`` from three inputs: the item's entry in the
compatibility table (``data/world_pickups.toml``, read by ``patch.pickup_table``), the item's native pack and the
``Obj_Arrow_Fire`` body, the native free-standing item pickup played at floors, boss hearts and Skulltulas. The songs,
both ocarinas and the Boomerang are built here; a new single item needs a table entry, not code (the Megaton Hammer).

- the pack (:func:`pickup_pack`, on :func:`arrow_pickup_pack`): the arrow's pack with its ActorParam renamed and
  pointing at the item (its ActorName, its native ModelInfo member, an AnimationParam, a PouchContentParam ``{$parent:
  the item's, GetDemoOffsetPos: the arrow's, PouchActor: the item}`` and an ELinkParam naming its glow user); the
  arrow's GameParameterTable, SLink and Capture references dropped; every other member, the item base's AI and the
  pickup body included, copied unchanged. The item's copied members keep their provenance (``NewFile.copied``). The
  pack's closure must resolve to its members plus only the residents the arrow body and the item's own pack already
  use, the only actor it names is the grant, and that grant is the canonical item once with its native get.
- the rows: ``ActorInfo`` is the arrow's without its SLink user, with the shown model's fields, ``ActorName``,
  animations and the glow user (:func:`actor_info_rows`); ``GameActorInfo`` the arrow's (world behaviour);
  ``PouchActorInfo`` the item's own, renamed. These builder transforms leave native rows unchanged;
  the separate W35 transform below changes the canonical song/ocarina get types.
- the glow: the warm-white ``Wait`` floor light and none in the get pose (:func:`patch_glow`), or a song's own effect
  user, which the song step writes (``songs.patch_elink``).

What differs per item is a declared option of the item's ``[builders.<name>]`` (``pickup_table.BuilderOptions``):
how the animation is made (``native``: the item's own member, whose animation set must be the arrow body's, else the
item is refused; never a guessed resource name), which pack the members come from, the heaps, whether the pouch
component writes the native GetType itself, whether the item must have the Large get, the PouchActorInfo fields left
out, the glow and the ocarina receipt (``ocarina_pickup.receipt_changes``, composed by ``make_seed``).

The generated get types (W10, W34): every generated pickup has Large in both representations. The pouch component's
``GetType`` and the registry's ``PouchGetType`` are separate contracts (rounds/r22-pr42-integration.md) that must agree:
a GetType written anywhere in the pickup's pouch chain must be its registry row's (murmur3 of its name). Single
items must be Large natively (``large_get``) and write it themselves. W34 writes both fields Large on generated
song/Fairy pickups (``pouch_get_type = "large"``); Time inherits Large. Those builder transforms leave native packs
and rows unchanged. Separately, W35 (:func:`large_get_changes`) sets Large on the canonical song/ocarina rows in
every seed. That registry change does not replace scripted gifts' or lessons' own presentation.

Which packs a seed writes is chosen by settings, not placements (W18): the song step (``songs.pickups_possible``), the
ocarina pickups (``ocarina_pickup.pickups_for``) and every other item (:func:`items_for`: admitted at a shuffled
location type) each call :func:`build`.
"""

import copy
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from functools import partial
from pathlib import Path

from clawshot.formats import byml, elink, sarc, zsdic
from clawshot.patch import actor_packs, getitem, pickup_table, songs, tokens
from clawshot.patch.actor_packs import actor_member, reference
from clawshot.patch.pickup_table import BuilderOptions, ItemEntry
from clawshot.patch.plan import PatchError
from clawshot.patch.shops import actor_path
from clawshot.patch.songs import PICKUP_DONOR, PICKUP_DROPPED, _insert, _need, _rows
from clawshot.patch.write import FileChanges, NewFile
from clawshot.save import murmur3_32

BODY = PICKUP_DONOR  # Obj_Arrow_Fire
DROPPED = PICKUP_DROPPED
ROW_DROPPED = ("SLinkUserName",)
ACTOR_INFO = getitem.ACTOR_INFO
GAME_ACTOR_INFO = songs.GAME_ACTOR_INFO
POUCH_ACTOR_INFO = songs.POUCH_ACTOR_INFO
LARGE = "Large"  # PouchActorInfo's PouchGetType
MODEL_VARIATION_FIELDS = ("ModelVariationFmabName", "ModelVariationFmabFrame")  # ActorInfo (model_variation)
GAME_MODEL_VARIATION = "ModelVariationAnims"  # GameActorInfo (model_variation)
LARGE_GET_TYPE = byml.U32(murmur3_32(LARGE.encode()))  # PouchContentParam's GetType, as the native item's
HEAP, RENDER_HEAP = "InstanceHeapSize", "PreActorRenderInfoHeapSize"
NATIVE_ANIMATION_REFS = ("ActorNameRef", "ModelInfoRef", "AnimationRef", "PouchContentRef", "ASRef")
SHOWN_REFS = ("ModelInfoRef", "PouchContentRef")  # what every item's ActorParam must name
# The glow (BBender, 2026-11-24): the songs' light clone alone, sized as Prelude of Light's floor light
# (song_effects.toml, played), in warm white. At Prelude's -0.15 m it lit the ocarina harshly from close below
# (BBender, run TG1), so it sits at the floor the pickup was lifted from (drops.FLOOR_LIFT), and the get pose has none.
GLOW_COLOUR = (0.6, 0.55, 0.45)
GLOW_HEIGHT = -0.3
GLOW = {
    "RuntimeAssetName": songs.LIGHT,
    "PositionX": 0.0,
    "PositionZ": 0.0,
    "RotationX": -1.5708,
    "Scale": 0.6,
    "LifeScale": 0.5,
    "PositionY": GLOW_HEIGHT,
    "Red": GLOW_COLOUR[0],
    "Green": GLOW_COLOUR[1],
    "Blue": GLOW_COLOUR[2],
}
GET_POSE_GLOW = {**GLOW, "Red": 0.0, "Green": 0.0, "Blue": 0.0}  # no light while held up


# ---------------------------------------------------------------------------------------------------------------
# The table's generated items


def entry(actor: str) -> ItemEntry:
    """The generated table entry granting ``actor``; :class:`PatchError` for an unknown or native one."""
    table = pickup_table.table()
    found = [e for e in table.items.values() if e.grants(actor)]
    if not found:
        raise PatchError(f"{actor}: no world pickup (not in the compatibility table)")
    table.options(found[0])  # refuses a native floor actor
    return found[0]


def options(actor: str) -> BuilderOptions:
    """The declared builder options of the generated item granting ``actor``."""
    return pickup_table.table().options(entry(actor))


def pickup_name(actor: str) -> str:
    """The pickup's world actor: the entry's, or for a member of a per-location entry the member's own."""
    found = entry(actor)
    return found.world_actor if actor == found.actor else pickup_table.generated_name(actor)


def glow_user(actor: str) -> str:
    """The ELink user the pickup's ELinkParam names (``pickup_table.glow_user``)."""
    return pickup_table.glow_user(pickup_name(actor), actor)


def generated_actors() -> list[str]:
    """Every generated item's grant actor whose pack the dump holds, in table order. The custom items are left out:
    their actors are the seed's own (``patch.custom_items``), built from the letter's pack."""
    return [
        e.actor for e in pickup_table.table().items.values() if e.generated and e.grant != pickup_table.FOREIGN_GRANT
    ]


def items_for(shuffle: Iterable[str], *, trial: bool = False) -> list[str]:
    """The generated items outside the song and ocarina families whose pickups the settings can need (W18): the table
    admits them at a shuffled location type (with ``trial``, also their private-trial types), in table order. Songs
    and ocarinas keep their own settings rules (``songs.pickups_possible``, ``ocarina_pickup.pickups_for``)."""
    shuffle = set(shuffle)
    return [
        e.actor
        for e in pickup_table.table().items.values()
        if e.generated
        and e.actor not in getitem.SONG_MODELS
        and e.actor not in (getitem.FAIRY, getitem.TIME)
        and e.grant != pickup_table.FOREIGN_GRANT  # built for the locations that hold one
        and shuffle.intersection(e.kinds(trial=trial))
    ]


def location_pickups(foreign: Mapping[str, object]) -> dict[str, str]:
    """Location -> the world pickup of the other player's item it holds (``foreign``: ``make_seed``'s): the pickup of
    that location's own actor (``custom_items.foreign_actors``), ``Obj_Clawshot_AP_000``, ..."""
    from clawshot.patch import custom_items

    actors = custom_items.foreign_actors(foreign)
    return {location: pickup_table.generated_name(actor) for location, actor in actors.items()}


def _actors(actors: Iterable[str]) -> list[str]:
    """``actors`` once each, every one a generated table item, ordered by pickup name: a fixed order whatever the
    caller's (the ocarinas' glow users stay Fairy, then Time)."""
    unique = list(dict.fromkeys(actors))
    for actor in unique:
        options(actor)
    return sorted(unique, key=lambda actor: pickup_name(actor).encode("utf-8"))


# ---------------------------------------------------------------------------------------------------------------
# The pack


def arrow_pickup_pack(
    arrow: bytes,
    *,
    pickup: str,
    item: str,
    item_members: Mapping[str, bytes],
    item_pack: str,
    model: str,
    pouch_parent: str,
    animation: str,
    animation_data: bytes | None,
    user: str,
    pouch_fields: Mapping[str, object] | None = None,
    dependencies: Sequence[str] = (),
    name: str | None = None,
) -> NewFile:
    """The Arrow-body floor pickup: ``Obj_Arrow_Fire``'s pack (``arrow``, decompressed) with its ActorParam renamed
    to ``pickup`` and pointing at ``item`` (its ActorName, the ``model`` ModelInfo member, the ``animation``
    AnimationParam member, a PouchContentParam of its own ``{$parent: pouch_parent, GetDemoOffsetPos: the arrow's,
    PouchActor: item, **pouch_fields}`` and an ELinkParam naming ``user``); the arrow's GameParameterTable, SLink and
    Capture references dropped; every other member, the item base's AI and the pickup body included, copied unchanged.

    ``model`` and ``pouch_parent`` are copied from ``item_members``, the members of ``item_pack`` as the seed writes
    it (their copy provenance); so is ``animation`` when ``animation_data`` is None, else it is that AnimationParam,
    built in code; so are ``dependencies``, further members these reach. A copied member the arrow's pack already
    holds with the same bytes stays the arrow's copy (the magic arrows show the body's own AnimationParam). ``name``
    (default ``item``) is the actor the ActorName and the pouch's grant name: an item named for its equipment
    (``identity = "canonical"``) keeps that name. Raises :class:`PatchError` for a donor or item pack that lacks what
    this reads, for a new member the arrow's pack already holds, and for a copied one it holds with other bytes."""
    donor = sarc.read(arrow)
    old_param = actor_member(PICKUP_DONOR)
    if old_param not in donor:
        raise PatchError(f"{PICKUP_DONOR}: the pack has no {old_param}")
    copied_members = (model, pouch_parent, *((animation,) if animation_data is None else ()), *dependencies)
    for member in copied_members:
        if member not in item_members:
            raise PatchError(f"{item}: {member!r} is not a member of its pack")
    pack = dict(donor)
    document = byml.load(pack.pop(old_param))
    components = document.root["Components"]
    for key in ("ModelInfoRef", "PouchContentRef", "AnimationRef"):
        if key not in components:
            raise PatchError(f"{PICKUP_DONOR}: its ActorParam has no {key}")
    donor_pouch = byml.read(donor[reference(components["PouchContentRef"])])
    if "GetDemoOffsetPos" not in donor_pouch:
        raise PatchError(f"{PICKUP_DONOR}: its pouch component has no GetDemoOffsetPos")
    for key in PICKUP_DROPPED:
        components.pop(key, None)
    param, link, pouch = actor_member(pickup), songs.elink_member(pickup), songs.pouch_member(pickup)
    for member in (param, pouch, link, *((animation,) if animation_data is not None else ())):
        if member in pack:
            raise PatchError(f"{PICKUP_DONOR}: the pack already holds {member}")
    shared = [member for member in copied_members if member in pack]
    for member in shared:
        if pack[member] != item_members[member]:
            raise PatchError(f"{item}: its member {member} differs from {PICKUP_DONOR}'s")
    name = item if name is None else name
    components["ActorNameRef"] = f"?ActorSystem/ActorName/{name}.engine__actor__ActorName.bgyml"
    components["ModelInfoRef"] = "?" + model
    components["AnimationRef"] = "?" + animation
    components["PouchContentRef"] = "?" + pouch
    components["ELinkRef"] = "?" + link
    pack[link] = byml.write({"UserName": user})
    pack[model] = item_members[model]
    pack[pouch_parent] = item_members[pouch_parent]
    pack[animation] = item_members[animation] if animation_data is None else animation_data
    for member in dependencies:
        pack[member] = item_members[member]
    pack[pouch] = byml.write(
        {
            "$parent": "Work/" + pouch_parent.replace(".bgyml", ".gyml"),
            "GetDemoOffsetPos": donor_pouch["GetDemoOffsetPos"],
            "PouchActor": actor_path(name),
            **(pouch_fields or {}),
        }
    )
    pack[param] = byml.dump(document)
    data = sarc.write(pack)
    if sarc.read(data) != pack:
        raise PatchError(f"{pickup}: the pickup pack does not read back")
    copied = {name: getitem.pack_path(PICKUP_DONOR) for name in donor if name != old_param}
    for member in copied_members:
        if member not in shared:
            copied[member] = item_pack
    return NewFile(data, copied=copied)


def _pouch(sources: actor_packs.Sources, components: Mapping[str, str]) -> dict:
    """The effective pouch component of an actor's ``components``, down to the engine's built-in default."""
    return actor_packs.resolve_node(sources, reference(components["PouchContentRef"]), builtin=tokens.POUCH_DEFAULT)


def _body(donor: Mapping[str, bytes]) -> actor_packs.Closure:
    """The arrow body as every Arrow-body pickup keeps it: its pack with the dropped references left out."""
    param = actor_member(PICKUP_DONOR)
    node = byml.read(donor[param])
    node["Components"] = {k: v for k, v in node["Components"].items() if k not in PICKUP_DROPPED}
    return actor_packs.closure([{**donor, param: byml.write(node)}], PICKUP_DONOR)


def _dependencies(
    item: str, members: Mapping[str, bytes], donor: Mapping[str, bytes], roots: Iterable[str]
) -> list[str]:
    """The members of the item's pack that ``roots`` (its model, pouch and copied animation members) reach through
    their references and ``$parent`` chains, transitively, and the arrow's pack does not already hold, in walk order.
    Other actors' parameters load from their own packs; a member the arrow's pack holds with other bytes is refused."""
    todo = [root for root in roots if root in members]
    seen, out = set(todo), []
    while todo:
        name = todo.pop(0)
        if not name.endswith(".bgyml"):
            continue
        for ref in map(reference, actor_packs.strings(byml.read(members[name]))):
            if not ref or ref in seen or ref not in members or ref.endswith(".engine__actor__ActorParam.bgyml"):
                continue
            seen.add(ref)
            todo.append(ref)
            if ref not in donor:
                out.append(ref)
            elif donor[ref] != members[ref]:
                raise PatchError(f"{item}: its member {ref} differs from {PICKUP_DONOR}'s")
    return out


def pickup_pack(actor: str, *, arrow: bytes, item_pack: bytes, source: str | None = None) -> NewFile:
    """The generated pickup of ``actor`` from ``Obj_Arrow_Fire``'s pack (``arrow``) and the item's pack
    (``item_pack``: its native pack, or the song pack as the song step writes it), both decompressed, built with the
    item's declared options. Raises :class:`PatchError` when the item's ActorParam lacks what the pickup shows or
    grants, its own animation set is not the arrow body's, its pouch is not a single canonical grant of the item (with
    the Large get where its options require it), or the pack's closure names a reference neither pack resolves or
    another actor than the grant."""
    choice = options(actor)
    pickup = pickup_name(actor)
    donor, members = sarc.read(arrow), sarc.read(item_pack)
    if actor_member(actor) not in members:
        raise PatchError(f"{actor}: the pack has no {actor_member(actor)}")
    native = actor_packs.closure([members], actor)
    own_animation = choice.animation == "native"
    for key in NATIVE_ANIMATION_REFS if own_animation else SHOWN_REFS:
        if not reference(native.components.get(key)):
            raise PatchError(f"{actor}: its ActorParam has no {key}")
    name = tokens.canonical(native.components) or actor
    if choice.identity == "own" and name != actor:
        raise PatchError(f"{actor}: its ActorName is {name!r}, not its own")
    if choice.identity == "canonical" and name == actor:
        raise PatchError(f'{actor}: its ActorName is its own; identity = "canonical" is for an item named for another')
    grant = actor_path(name)
    effective = _pouch([members], native.components)
    if effective.get(tokens.BUNDLE_KEY):
        raise PatchError(f"{actor}: a bundle, whose grant a world pickup would change")
    if effective.get(tokens.GRANT_KEY, grant) != grant:
        raise PatchError(f"{actor}: its pouch grants {effective[tokens.GRANT_KEY]!r}, not {name}")
    get_type = effective.get("GetType")
    if choice.large_get and not byml.same(get_type, LARGE_GET_TYPE):
        raise PatchError(f"{actor}: its pouch GetType is {get_type!r}, not the Large get")
    if choice.pouch_get_type == "explicit" and get_type is None:
        raise PatchError(f"{actor}: its pouch names no GetType for the pickup to write")
    pouch_fields = {"GetType": get_type} if choice.pouch_get_type == "explicit" else None
    if choice.pouch_get_type == "large":  # W34: Large on the pickup, whatever the native item's get is
        if not byml.same(get_type, LARGE_GET_TYPE):
            pouch_fields = {"GetType": LARGE_GET_TYPE}
        get_type = LARGE_GET_TYPE
    model, pouch = (reference(native.components[key]) for key in SHOWN_REFS)
    if own_animation:
        animation, animation_data = reference(native.components["AnimationRef"]), None
        roots = [model, pouch, animation]
    else:  # the shown ocarina's AnimationParam, built in code (getitem.animation_param)
        animation = getitem.animation_member(pickup)
        animation_data = getitem.animation_param(getitem.model_actor(actor))
        roots = [model, pouch]
    file = arrow_pickup_pack(
        arrow,
        pickup=pickup,
        item=actor,
        item_members=members,
        # A pack the seed made holds a dump actor's members: their provenance is that actor's pack (``source``).
        item_pack=getitem.pack_path(actor if source is None else source),
        model=model,
        pouch_parent=pouch,
        animation=animation,
        animation_data=animation_data,
        user=glow_user(actor),
        pouch_fields=pouch_fields,
        dependencies=_dependencies(actor, members, donor, roots),
        name=name,
    )
    built = sarc.read(file.data)
    packed = actor_packs.closure([built], pickup)
    same_set = own_animation and choice.animation_set == "same"
    if same_set and packed.components.get("ASRef") != native.components["ASRef"]:
        raise PatchError(
            f"{actor}: its animation set {native.components['ASRef']!r} is not the arrow body's "
            f"{packed.components.get('ASRef')!r}, whose floor spin plays its animations"
        )
    name_ref = reference(packed.components["ActorNameRef"])
    if missing := sorted(packed.external - _body(donor).external - native.external - {name_ref}):
        raise PatchError(f"{pickup}: {missing} resolve in neither its pack nor the residents its sources use")
    if packed.actors != {actor_member(name)}:
        raise PatchError(f"{pickup}: names the actors {sorted(packed.actors)}, not only its grant {name}")
    own = _pouch([built], packed.components)
    if tokens.pouch_grant(own, packed.components) != grant or not byml.same(own.get("GetType"), get_type):
        raise PatchError(f"{pickup}: its pouch does not grant {name} with the get {get_type!r}: {own!r}")
    return file


def pouch_get_type(members: Mapping[str, bytes], actor: str):
    """The GetType an actor's pouch chain writes in ``members`` (its own pack), or None: the engine's default."""
    return _pouch([members], actor_packs.closure([members], actor).components).get("GetType")


# ---------------------------------------------------------------------------------------------------------------
# The rows


def actor_info_rows(
    rows: Mapping[str, dict], actors: Iterable[str], *, packs: Mapping[str, Mapping[str, bytes]] | None = None
) -> list[dict]:
    """Each pickup's ``ActorInfo`` row from ``rows`` (a table earlier steps may have changed): ``Obj_Arrow_Fire``'s
    without its SLink user, with the shown model's fields (``getitem.model_actor``: a song shows its ocarina), the
    item's ``ActorName``, its animations (its own row's, or the code-built AnimationParam's) and the glow user; heaps
    the arrow's, or with ``heaps = "summed"`` ``InstanceHeapSize`` both natives' summed and
    ``PreActorRenderInfoHeapSize`` the larger (an upper reservation, not a measured minimum). With ``packs`` (actor ->
    the members of its :func:`pickup_pack`) each row must agree with its pack (``tokens._check_display_row``)."""
    actors = _actors(actors)
    shown = {actor: getitem.model_actor(actor) for actor in actors}
    _need(rows, ACTOR_INFO, PICKUP_DONOR, *dict.fromkeys([*actors, *shown.values()]))
    arrow = rows[PICKUP_DONOR]
    new = []
    for actor in actors:
        choice, pickup = options(actor), pickup_name(actor)
        summed, own_animation = choice.heaps == "summed", choice.animation == "native"
        heaps = (HEAP, RENDER_HEAP) if summed else ()
        named = ("ActorName",) if choice.identity == "canonical" else ()
        needs = (
            (PICKUP_DONOR, arrow, heaps),
            (shown[actor], rows[shown[actor]], getitem.MODEL_FIELDS),
            (actor, rows[actor], (*(("AnimationResources",) if own_animation else ()), *heaps, *named)),
        )
        for name, row, fields in needs:
            if missing := [field for field in fields if field not in row]:
                raise PatchError(f"{ACTOR_INFO}: {name} has no {missing}")
        native = rows[actor]
        row = {k: copy.deepcopy(v) for k, v in arrow.items() if k not in ROW_DROPPED}
        row["__RowId"] = pickup
        for field in getitem.MODEL_FIELDS:
            row[field] = copy.deepcopy(rows[shown[actor]][field])
        if own_animation:
            row["AnimationResources"] = copy.deepcopy(native["AnimationResources"])
        else:
            row["AnimationResources"] = byml.read(getitem.animation_param(shown[actor]))["AnimationResources"]
        row["ActorName"] = native["ActorName"] if named else actor
        if choice.model_variation == "native":
            for field in MODEL_VARIATION_FIELDS:
                row.pop(field, None)
                if field in native:
                    row[field] = copy.deepcopy(native[field])
        row["ELinkUserName"] = glow_user(actor)
        if summed:
            row[HEAP] = type(arrow[HEAP])(int(arrow[HEAP]) + int(native[HEAP]))
            row[RENDER_HEAP] = type(arrow[RENDER_HEAP])(max(int(arrow[RENDER_HEAP]), int(native[RENDER_HEAP])))
        if packs is not None:
            members = packs[actor]
            components = actor_packs.closure([members], pickup).components
            tokens._check_display_row(pickup, row, [members], components)
        new.append(row)
    return new


def patch_actor_info(
    data: bytes, actors: Iterable[str], *, packs: Mapping[str, Mapping[str, bytes]] | None = None
) -> bytes:
    """Insert :func:`actor_info_rows` by name. Works on a table earlier steps changed; every other row is unchanged."""
    document, rows = _rows(data, ACTOR_INFO)
    return _insert(document, ACTOR_INFO, actor_info_rows(rows, actors, packs=packs))


def patch_game_actor_info(data: bytes, actors: Iterable[str]) -> bytes:
    """Insert ``Obj_Arrow_Fire``'s row (world behaviour), renamed, for each pickup."""
    document, rows = _rows(data, GAME_ACTOR_INFO)
    _need(rows, GAME_ACTOR_INFO, PICKUP_DONOR)
    new = []
    for actor in _actors(actors):
        row = {**copy.deepcopy(rows[PICKUP_DONOR]), "__RowId": pickup_name(actor)}
        if options(actor).model_variation == "native":
            _need(rows, GAME_ACTOR_INFO, actor)
            row.pop(GAME_MODEL_VARIATION, None)
            if GAME_MODEL_VARIATION in rows[actor]:
                row[GAME_MODEL_VARIATION] = copy.deepcopy(rows[actor][GAME_MODEL_VARIATION])
        new.append(row)
    return _insert(document, GAME_ACTOR_INFO, new)


def patch_pouch_actor_info(
    data: bytes, actors: Iterable[str], *, packs: Mapping[str, Mapping[str, bytes]] | None = None
) -> bytes:
    """Insert each item's own row, renamed, without its options' ``pouch_row_dropped`` fields; ``PouchGetType`` is
    the native item's, which ``large_get`` items must have as Large, or Large with ``pouch_get_type = "large"``
    (W34). With ``packs`` (actor -> its pickup pack's members) a GetType the pickup's pouch chain writes must be that
    PouchGetType. Every native row is unchanged."""
    document, rows = _rows(data, POUCH_ACTOR_INFO)
    actors = _actors(actors)
    _need(rows, POUCH_ACTOR_INFO, *actors)
    new = []
    for actor in actors:
        choice, pickup, native = options(actor), pickup_name(actor), rows[actor]
        value = native.get("PouchGetType")
        if choice.large_get and value != LARGE:
            raise PatchError(f"{POUCH_ACTOR_INFO}: {actor} has PouchGetType {value!r}, not {LARGE!r}")
        if choice.pouch_get_type == "large":
            value = LARGE
        get_type = pouch_get_type(packs[actor], pickup) if packs is not None else None
        if get_type is not None and (not isinstance(value, str) or int(get_type) != murmur3_32(value.encode())):
            raise PatchError(
                f"{POUCH_ACTOR_INFO}: {pickup}'s pouch GetType {get_type!r} and PouchGetType {value!r} disagree"
            )
        row = {k: copy.deepcopy(v) for k, v in native.items() if k not in choice.pouch_row_dropped}
        if choice.pouch_get_type == "large":
            row["PouchGetType"] = LARGE
        new.append({**row, "__RowId": pickup})
    return _insert(document, POUCH_ACTOR_INFO, new)


def large_get_actors() -> list[str]:
    """The canonical items whose ``PouchGetType`` W35 sets to Large: generated items built with
    ``pouch_get_type = "large"`` (the songs and the ocarinas), in table order."""
    return [actor for actor in generated_actors() if options(actor).pouch_get_type == "large"]


def patch_large_gets(data: bytes) -> bytes:
    """Set ``PouchGetType`` Large on the own ``PouchActorInfo`` row of every :func:`large_get_actors` item (W35).

    The granted item's row, not the pickup's, controls its native get type (played: BBender, WP-B2 and WP-B2b,
    2026-12-01, ``plans/world-pickups.md``). W35 changes that field independently of location; scripted gifts and
    lessons can retain their own scenes. An already-Large row (Time's), every other field and row stay unchanged."""
    document, rows = _rows(data, POUCH_ACTOR_INFO)
    actors = large_get_actors()
    _need(rows, POUCH_ACTOR_INFO, *actors)
    for actor in actors:
        rows[actor]["PouchGetType"] = LARGE
    return _insert(document, POUCH_ACTOR_INFO, [])


def large_get_changes() -> dict:
    """The file change of :func:`patch_large_gets`, for every seed."""
    return {POUCH_ACTOR_INFO: patch_large_gets}


# ---------------------------------------------------------------------------------------------------------------
# The glow


def patch_glow(data: bytes, users: Sequence[str], *, effects: songs.SongEffects) -> bytes:
    """The ``.110`` ELink table with a glow user per name of ``users``, in that order: the heart container's user
    copied (as the song users are), its ``Wait`` (floor) call a container of :data:`GLOW` alone and its ``GetDemo``
    call one of the unlit :data:`GET_POSE_GLOW`, under the songs' floor and get-pose conditions. Every other user
    decodes as before."""
    try:
        table = elink.decode(data)
        for user in users:
            if table.has_user(user):
                raise PatchError(f"{songs.ELINK}: already has the user {user}")
            table.add_user_copy(songs.EFFECT_DONOR, user)
        for user in users:
            for key in ("Wait", "GetDemo"):  # the child copies these records: bone Root
                table.set_call_params(user, key, {"RuntimeAssetName": songs.CHARGE, "Bone": "Root"})
        for user in users:
            table.make_container(user, "GetDemo", [dict(GET_POSE_GLOW)], effects.get_pose_condition)
            table.make_container(user, "Wait", [dict(GLOW)], effects.floor_condition)
        out = table.encode()
        again = elink.decode(out)
    except elink.ElinkError as error:
        raise PatchError(f"{songs.ELINK}: {error}") from error
    if again.encode() != out or sorted(again.user_names()) != sorted(table.user_names()):
        raise PatchError(f"{songs.ELINK}: the glow users do not read back")
    return out


def patch_elink(data: bytes, actors: Iterable[str], *, effects: songs.SongEffects) -> bytes:
    """The ``.110`` ELink table with the glow user of each item whose glow is ``light``, in :func:`_actors` order."""
    users = [glow_user(actor) for actor in _actors(actors) if options(actor).glow == "light"]
    return patch_glow(data, users, effects=effects)


# ---------------------------------------------------------------------------------------------------------------
# The step


@dataclass(frozen=True)
class Delivery:
    """``changes`` (the three tables, and with a light glow the ELink table and maybe ``static``) for the common
    writer's ``extra_changes``, ``new_files`` (the packs) for its ``new_files``, and ``receipt``: whether an item's
    options ask for the ocarina receipt (``ocarina_pickup.receipt_changes``, composed by ``make_seed``)."""

    changes: FileChanges
    new_files: Mapping[str, NewFile]
    receipt: bool = False


def _uses(actors: Sequence[str], **wanted) -> bool:
    return any(all(getattr(options(actor), key) == value for key, value in wanted.items()) for actor in actors)


def native_inputs(actors: Iterable[str], *, made: Iterable[str] = ()) -> tuple[str, ...]:
    """Every romfs file :func:`build` and its transforms read for ``actors``, the dictionaries' pack included. The model
    and animation files the copied members name are not read (the game loads them from its own romfs)."""
    actors, made = _actors(actors), set(made)
    return (
        zsdic.PACK_PATH,
        ACTOR_INFO,
        GAME_ACTOR_INFO,
        POUCH_ACTOR_INFO,
        *((songs.ELINK, songs.STATIC) if _uses(actors, glow="light") else ()),
        getitem.pack_path(PICKUP_DONOR),
        *((getitem.pack_path(songs.EFFECT_DONOR),) if _uses(actors, pack="song_get_effects") else ()),
        *(getitem.pack_path(actor) for actor in actors if actor not in made),
    )


def build(
    romfs: str | Path,
    actors: Iterable[str],
    *,
    with_static: bool = True,
    item_packs: Mapping[str, bytes] | None = None,
) -> Delivery:
    """The pickups of ``actors`` (grant actors of generated table items): each pack as a new file, the three table
    changes, and for a light glow the ELink table and ``static``'s light clone (unless ``with_static`` is false
    because another step of the seed adds it). ``item_packs`` holds the decompressed pack of each actor the seed
    itself makes (the custom items, ``patch.custom_items``); their table rows must be added before this
    delivery's changes run. Raises :class:`PatchError` for no actor, a native or unknown one, a missing native
    input, or a pack the dump already has."""
    romfs, actors = Path(romfs), _actors(actors)
    item_packs = dict(item_packs or {})
    if not actors:
        raise PatchError("no world pickup to build")
    if stray := sorted(set(item_packs) - set(actors)):
        raise PatchError(f"packs given for {stray}, which are not built")
    for path in native_inputs(actors, made=item_packs):
        if not (romfs / path).is_file():
            raise PatchError(f"the dump has no {path}, which the world pickups read")
    for actor in actors:
        if (romfs / getitem.pack_path(pickup_name(actor))).exists():
            raise PatchError(f"the dump already has {getitem.pack_path(pickup_name(actor))}")
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)

    def read(path: str) -> bytes:
        return dictionaries.decompress(path, (romfs / path).read_bytes())

    arrow = read(getitem.pack_path(PICKUP_DONOR))
    heart = read(getitem.pack_path(songs.EFFECT_DONOR)) if _uses(actors, pack="song_get_effects") else b""

    def item_pack(actor: str) -> bytes:
        if actor in item_packs:
            return item_packs[actor]
        data = read(getitem.pack_path(actor))
        if options(actor).pack == "song_get_effects":
            data = songs.patch_song_pack(data, song=actor, effect_donor=heart)
        return data

    files = {
        actor: pickup_pack(
            actor,
            arrow=arrow,
            item_pack=item_pack(actor),
            source=getitem.model_actor(actor) if actor in item_packs else None,
        )
        for actor in actors
    }
    packs = {actor: sarc.read(file.data) for actor, file in files.items()}
    changes: dict = {
        ACTOR_INFO: partial(patch_actor_info, actors=actors, packs=packs),
        GAME_ACTOR_INFO: partial(patch_game_actor_info, actors=actors),
        POUCH_ACTOR_INFO: partial(patch_pouch_actor_info, actors=actors, packs=packs),
    }
    if _uses(actors, glow="light"):
        try:
            effects = songs.load_effects()
        except songs.SongEffectsError as error:
            raise PatchError(f"{songs.EFFECTS_TOML.name}: {error}") from error
        changes[songs.ELINK] = partial(patch_elink, actors=actors, effects=effects)
        if with_static:
            changes[songs.STATIC] = partial(songs.patch_static, effects=effects)
    new_files = {getitem.pack_path(pickup_name(actor)): files[actor] for actor in actors}
    return Delivery(changes, new_files, receipt=_uses(actors, receipt=True))
