"""The world-pickups compatibility table (spec 1.1, 1.4, 7.1; plans/world-pickups.md): ``data/world_pickups.toml``.

Per item: its grant type, its world representation (a native floor actor, or a generated ``Obj_Clawshot_*`` actor
whose name is derived from the grant actor) and, per location type, the evidence that admits it there. Per location
type: the grant types its source adapter provides. The table holds technical admission only; policy (songs only with
``songs = anywhere``, the world's items, a given ``location_type_items`` palette, world ``excluded_items``) is applied
by the caller afterwards and can only narrow it (spec 1.3).

A pairing the table does not admit is refused (:meth:`Table.require`, :meth:`Table.require_actor`) with a message
naming the item, the location type and the missing capability: the grant type the adapter does not provide, the
evidence the pairing lacks, or the item or location type the table does not know. There is no fallback actor.

Everything is read once (:func:`table`) into frozen values; every output keeps the file's order.
"""

import tomllib
from collections.abc import Mapping
from dataclasses import dataclass, field
from functools import cache
from pathlib import Path
from types import MappingProxyType
from typing import Any

from clawshot.patch import custom_items, getitem, songs, tokens
from clawshot.patch import items as item_actors
from clawshot.patch.plan import PatchError

TABLE_TOML = Path(__file__).resolve().parents[1] / "data" / "world_pickups.toml"
GRANT_TYPES = ("single", "equipment", "bundle", "bottle", "progressive", "foreign")
"""The closed set of grant types (spec 1.1)."""
NATIVE, GENERATED = "native", "generated"
REPRESENTATIONS = (NATIVE, GENERATED)
BODY = songs.PICKUP_DONOR
"""The body every generated pickup stands on (``Obj_Arrow_Fire``)."""
NATIVE_AMOUNT = "native"
"""Every grant's amount is the native one: a reader takes it from the dump's ``RSDB/PouchActorInfo`` row of the
item's :attr:`ItemEntry.actor` (``BundleActor``/``BundleActorNum``, as ``patch.tokens.grant_family`` reads it); the
table never copies game values."""
# Families whose generated name drops the leading ``Item_`` (the played names Obj_Clawshot_Melody_<Song>,
# Obj_Clawshot_Ocarina_<Kind>).
_SHORT_FAMILIES = ("Item_Melody_", "Item_Ocarina_")
FOREIGN_GRANT = "foreign"
_CUSTOM_PREFIX = "Item_Clawshot_"
FOREIGN_FAMILY = custom_items.FOREIGN.partition("{")[0].rstrip("_")
"""``Item_Clawshot_AP``: the table actor of another player's item. A seed makes one actor per location
(``custom_items.foreign_actors``: ``Item_Clawshot_AP_000``, ...); each is a member of this entry."""
CUSTOM_ITEMS = MappingProxyType(
    {custom_items.NOTHING_ITEM: custom_items.NOTHING, custom_items.FOREIGN_ITEM: FOREIGN_FAMILY}
)
"""The custom items (``patch.custom_items``; no ``item_actors.toml`` line) and the actor each entry names."""
_SECTIONS = frozenset({"location_types", "items", "builders"})
_LOCATION_KEYS = frozenset({"provides"})
_ITEM_KEYS = frozenset({"actor", "grant", "representation", "world_actor", "source", "admitted", "trial", "builder"})
DEFAULT_BUILDER = "item"
"""The builder options a generated item without a ``builder`` key is built with."""
BUILDER_CHOICES: dict[str, tuple[str, ...]] = {
    "animation": ("native", "ocarina"),
    "animation_set": ("same", "body"),
    "pack": ("native", "song_get_effects"),
    "heaps": ("summed", "body"),
    "pouch_get_type": ("explicit", "inherited", "large"),
    "glow": ("light", "song"),
    "identity": ("own", "canonical"),
    "model_variation": ("none", "native"),
}
"""The closed choices of each enumerated builder option (``data/world_pickups.toml`` explains them)."""
_BUILDER_FLAGS = ("large_get", "receipt")


@dataclass(frozen=True)
class BuilderOptions:
    """How the shared builder (``patch.pickup_builder``) makes one family of generated pickups; every field is a
    declared choice of :data:`BUILDER_CHOICES` (or a flag, or row field names), never a resource name."""

    name: str
    animation: str
    animation_set: str
    pack: str
    heaps: str
    pouch_get_type: str
    large_get: bool
    pouch_row_dropped: tuple[str, ...]
    glow: str
    receipt: bool
    identity: str
    model_variation: str


def generated_name(actor: str) -> str:
    """The generated world actor for the grant ``actor``: ``Obj_Clawshot_`` + ``actor``, the ``Item_Melody_`` and
    ``Item_Ocarina_`` families without their leading ``Item_``, a custom item without its ``Item_Clawshot_``
    (``Obj_Clawshot_Nothing``, ``Obj_Clawshot_AP_007``). Always :data:`tokens.GENERATED_PREFIX`."""
    if actor.startswith(_CUSTOM_PREFIX):
        return tokens.GENERATED_PREFIX + actor.removeprefix(_CUSTOM_PREFIX)
    if actor.startswith(_SHORT_FAMILIES):
        actor = actor.removeprefix("Item_")
    return tokens.GENERATED_PREFIX + actor


def glow_user(world_actor: str, actor: str) -> str:
    """The ELink user of a generated pickup's glow, as its builder writes it: a song's is ``songs.user_name``
    (``Clawshot_Song_<Song>``), every other the world actor without ``Obj_``."""
    if actor.startswith("Item_Melody_"):
        return songs.user_name(actor)
    return world_actor.removeprefix("Obj_")


@dataclass(frozen=True)
class LocationType:
    name: str
    provides: frozenset[str]


@dataclass(frozen=True)
class ItemEntry:
    """One item: its grant (``actor``, ``grant``), representation and per-kind evidence (``admitted``, ``trial``)."""

    name: str
    actor: str
    grant: str
    representation: str
    world_actor: str
    """The actor a source shows: the native floor actor, or :func:`generated_name` of :attr:`actor`."""
    source: str = ""
    admitted: Mapping[str, str] = field(default_factory=lambda: MappingProxyType({}))
    trial: Mapping[str, str] = field(default_factory=lambda: MappingProxyType({}))
    builder: str | None = None
    """A generated item's builder options (``[builders.<name>]``, default :data:`DEFAULT_BUILDER`); None if native."""

    @property
    def generated(self) -> bool:
        return self.representation == GENERATED

    @property
    def lifted(self) -> bool:
        """A generated pickup rises ``drops.FLOOR_LIFT`` above the source's spot; a native one stays put."""
        return self.generated

    @property
    def body(self) -> str:
        """The actor whose body (physics, AI) the pickup has: :data:`BODY` when generated, else its own."""
        return BODY if self.generated else self.world_actor

    @property
    def glow_user(self) -> str | None:
        return glow_user(self.world_actor, self.actor) if self.generated else None

    @property
    def amount(self) -> str:
        return NATIVE_AMOUNT

    @property
    def pack(self) -> str:
        """The world actor's pack: generated into the output when generated, the dump's own when native."""
        return getitem.pack_path(self.world_actor)

    @property
    def native_pack(self) -> str:
        """The grant actor's pack in the dump: a generated pickup copies its model, animation and pouch members and
        their dependencies from it (resolved by the builder at build time, never listed here)."""
        return getitem.pack_path(self.actor)

    def kinds(self, *, trial: bool = False) -> tuple[str, ...]:
        """The location types admitting this item (with ``trial``, also its private-trial ones), in file order."""
        if not trial:
            return tuple(self.admitted)
        return (*self.admitted, *(kind for kind in self.trial if kind not in self.admitted))

    @property
    def per_location(self) -> bool:
        """Another player's item: one actor per location (:data:`FOREIGN_FAMILY` + ``_NNN``), all this entry's."""
        return self.actor == FOREIGN_FAMILY

    def grants(self, actor: str) -> bool:
        """Whether ``actor`` is this entry's grant actor, or for a per-location entry one of its members."""
        return actor == self.actor or (self.per_location and _member(actor, self.actor))

    def shows(self, world_actor: str) -> bool:
        """Whether ``world_actor`` is this entry's world actor, or for a per-location entry one of its members."""
        return world_actor == self.world_actor or (self.per_location and _member(world_actor, self.world_actor))


def _member(actor: str, family: str) -> bool:
    number = actor.removeprefix(family + "_")
    return actor.startswith(family + "_") and len(number) == 3 and number.isdecimal()


@dataclass(frozen=True)
class Table:
    items: Mapping[str, ItemEntry]
    location_types: Mapping[str, LocationType]
    builders: Mapping[str, BuilderOptions] = field(default_factory=lambda: MappingProxyType({}))

    def options(self, entry: ItemEntry) -> BuilderOptions:
        """The builder options of a generated item; :class:`PatchError` for a native one or undeclared options."""
        if not entry.generated:
            raise PatchError(f"{entry.name!r}: a native floor actor ({entry.world_actor}); no pickup is generated")
        if entry.builder not in self.builders:
            raise PatchError(f"{entry.name!r}: no [builders.{entry.builder}] options are declared")
        return self.builders[entry.builder]

    def palette(self, kind: str, *, trial: bool = False) -> dict[str, str]:
        """Logic item -> world actor for every item admitted at ``kind`` (with ``trial``, also its private-trial
        items), in file order: the technical ceiling before any policy."""
        self._kind(kind)
        return {name: e.world_actor for name, e in self.items.items() if kind in e.kinds(trial=trial)}

    def actors(self, kind: str, *, trial: bool = False) -> frozenset[str]:
        """Every world actor a raw writer for ``kind`` may write."""
        return frozenset(self.palette(kind, trial=trial).values())

    def lifted_actors(self) -> frozenset[str]:
        """Every world actor that needs the floor lift (generated), admitted anywhere or not. A per-location
        entry's members are not listed: ask :meth:`lifted`."""
        return frozenset(e.world_actor for e in self.items.values() if e.lifted)

    def lifted(self, world_actor: str) -> bool:
        """Whether ``world_actor`` needs the floor lift: a generated entry's actor or per-location member."""
        return any(e.lifted and e.shows(world_actor) for e in self.items.values())

    def require(self, item: str, kind: str, *, trial: bool = False) -> ItemEntry:
        """``item``'s entry if the table admits it at ``kind``; else :class:`PatchError` naming the item, the location
        type and the missing capability."""
        entry = self.items.get(item)
        if entry is None:
            raise PatchError(f"{item!r} at {kind}: not in the compatibility table (unknown item)")
        return self._admit(entry, repr(item), kind, trial)

    def require_actor(self, actor: str, kind: str, *, trial: bool = False) -> ItemEntry:
        """The entry whose world actor is ``actor`` if the table admits it at ``kind`` (a raw writer's check)."""
        found = [e for e in self.items.values() if e.shows(actor)]
        if not found:
            raise PatchError(f"{actor!r} at {kind}: no table item has this world actor")
        return self._admit(found[0], f"{actor!r} ({found[0].name!r})", kind, trial)

    def check_writer(self, actor: str, kind: str, refused: str, *, trial: bool = False) -> ItemEntry:
        """:meth:`require_actor` for a raw writer: a refusal reads ``refused``, then the 1.4 reason."""
        try:
            return self.require_actor(actor, kind, trial=trial)
        except PatchError as reason:
            raise PatchError(f"{refused}: {reason}") from None

    def by_actor(self, actor: str) -> ItemEntry:
        """The entry whose canonical grant is ``actor`` (a per-location entry's for each of its members)."""
        found = [e for e in self.items.values() if e.grants(actor)]
        if len(found) != 1:
            raise PatchError(f"{actor!r}: expected one table item granting it, found {[e.name for e in found]}")
        return found[0]

    def _kind(self, kind: str) -> LocationType:
        if kind not in self.location_types:
            raise PatchError(f"{kind!r}: unknown location type; the table knows {list(self.location_types)}")
        return self.location_types[kind]

    def _admit(self, entry: ItemEntry, label: str, kind: str, trial: bool) -> ItemEntry:
        if kind not in self.location_types:
            raise PatchError(f"{label} at {kind}: unknown location type; the table knows {list(self.location_types)}")
        if entry.grant not in self.location_types[kind].provides:
            raise PatchError(f"{label} at {kind}: {kind} does not provide grant type {entry.grant!r}")
        if kind in entry.kinds(trial=trial):
            return entry
        if kind in entry.trial:
            raise PatchError(f"{label} at {kind}: on trial only (played in part; no seed builds it until admitted)")
        raise PatchError(f"{label} at {kind}: no evidence (played row) admits it there")


def _refuse(source: str, message: str):
    raise PatchError(f"{source}: compatibility table: {message}")


def _evidence(source: str, where: str, value: Any, kinds: Mapping[str, LocationType]) -> dict[str, str]:
    if not isinstance(value, Mapping):
        _refuse(source, f"{where} must be a table of location type -> evidence, not {value!r}")
    out = {}
    for kind, evidence in value.items():
        if kind not in kinds:
            _refuse(source, f"{where}: unknown location type {kind!r}; known {list(kinds)}")
        if not isinstance(evidence, str) or not evidence.strip():
            _refuse(source, f"{where}.{kind} cites no evidence (who played it, which build, which row): {evidence!r}")
        out[kind] = evidence
    return out


def _builder(source: str, name: str, info: Any) -> BuilderOptions:
    where = f"builder {name!r}"
    if not isinstance(info, Mapping):
        _refuse(source, f"{where} must be a table of options")
    known = {*BUILDER_CHOICES, *_BUILDER_FLAGS, "pouch_row_dropped"}
    if stray := sorted(set(info) - known):
        _refuse(source, f"{where}: unknown option {stray[0]!r}; known {sorted(known)}")
    if missing := sorted(known - set(info)):
        _refuse(source, f"{where}: every option is declared; missing {missing}")
    for key, choices in BUILDER_CHOICES.items():
        if info[key] not in choices:
            _refuse(source, f"{where}: {key} {info[key]!r} is not one of {list(choices)}")
    for key in _BUILDER_FLAGS:
        if not isinstance(info[key], bool):
            _refuse(source, f"{where}: {key} must be true or false, not {info[key]!r}")
    dropped = info["pouch_row_dropped"]
    if not isinstance(dropped, list) or not all(isinstance(f, str) and f and f != "__RowId" for f in dropped):
        _refuse(source, f"{where}: pouch_row_dropped must be a list of row field names, not {dropped!r}")
    return BuilderOptions(
        name,
        info["animation"],
        info["animation_set"],
        info["pack"],
        info["heaps"],
        info["pouch_get_type"],
        info["large_get"],
        tuple(dropped),
        info["glow"],
        info["receipt"],
        info["identity"],
        info["model_variation"],
    )


def parse(data: Mapping[str, Any], *, source: str = "<data>") -> Table:
    """Validate a parsed table (A4.2) and build it; any fault is a :class:`PatchError` naming ``source``."""
    if stray := sorted(set(data) - _SECTIONS):
        _refuse(source, f"unknown section {stray}")
    builders = {name: _builder(source, name, info) for name, info in data.get("builders", {}).items()}
    kinds: dict[str, LocationType] = {}
    for name, info in data.get("location_types", {}).items():
        if stray := sorted(set(info) - _LOCATION_KEYS):
            _refuse(source, f"location type {name!r}: unknown key {stray[0]!r}")
        provides = info.get("provides") or []
        if not provides:
            _refuse(source, f"location type {name!r} provides no grant type")
        for grant in provides:
            if grant not in GRANT_TYPES:
                _refuse(source, f"location type {name!r}: unknown grant type {grant!r}; known {list(GRANT_TYPES)}")
        kinds[name] = LocationType(name, frozenset(provides))
    known_items = item_actors.load().actors
    entries: dict[str, ItemEntry] = {}
    owners: dict[str, str] = {}
    for name, info in data.get("items", {}).items():
        where = f"item {name!r}"
        if name not in known_items and name not in CUSTOM_ITEMS:
            _refuse(source, f"unknown item {name!r}: not a logic item of data/item_actors.toml")
        if stray := sorted(set(info) - _ITEM_KEYS):
            _refuse(source, f"{where}: unknown key {stray[0]!r} (a generated name is derived, never given)")
        for key in ("actor", "grant", "representation"):
            if not isinstance(info.get(key), str) or not info[key]:
                _refuse(source, f"{where}: needs {key}")
        actor, grant, representation = info["actor"], info["grant"], info["representation"]
        if grant not in GRANT_TYPES:
            _refuse(source, f"{where}: unknown grant type {grant!r}; known {list(GRANT_TYPES)}")
        if name in CUSTOM_ITEMS and (actor, grant, representation) != (CUSTOM_ITEMS[name], FOREIGN_GRANT, GENERATED):
            _refuse(
                source,
                f"{where}: a custom item is actor {CUSTOM_ITEMS[name]!r}, grant {FOREIGN_GRANT!r}, generated; "
                f"not {(actor, grant, representation)!r}",
            )
        if grant == FOREIGN_GRANT and name not in CUSTOM_ITEMS:
            _refuse(source, f"{where}: only the custom items {list(CUSTOM_ITEMS)} have the grant {FOREIGN_GRANT!r}")
        if representation == GENERATED:
            if "world_actor" in info:
                _refuse(source, f"{where}: a generated item names no world_actor (it is {generated_name(actor)!r})")
            world_actor = generated_name(actor)
        elif representation == NATIVE:
            world_actor = info.get("world_actor")
            if not isinstance(world_actor, str) or not world_actor:
                _refuse(source, f"{where}: a native item needs a world_actor (its native floor actor)")
        else:
            _refuse(source, f"{where}: unknown representation {representation!r}; known {list(REPRESENTATIONS)}")
        if world_actor in owners:
            _refuse(source, f"{where}: world actor {world_actor!r} is already {owners[world_actor]!r}'s")
        owners[world_actor] = name
        admitted = _evidence(source, f"{where}.admitted", info.get("admitted", {}), kinds)
        trial = _evidence(source, f"{where}.trial", info.get("trial", {}), kinds)
        for kind in (*admitted, *trial):
            if grant not in kinds[kind].provides:
                _refuse(source, f"{where} at {kind}: {kind} does not provide grant type {grant!r}")
        source_text = info.get("source", "")
        if not isinstance(source_text, str):
            _refuse(source, f"{where}: source must be text")
        builder = None
        if representation == GENERATED:
            builder = info.get("builder", DEFAULT_BUILDER)
            if "builder" in info and builder not in builders:
                _refuse(source, f"{where}: unknown builder {builder!r}; declared {list(builders)}")
        elif "builder" in info:
            _refuse(source, f"{where}: a native item is not built; it names no builder")
        entries[name] = ItemEntry(
            name,
            actor,
            grant,
            representation,
            world_actor,
            source_text,
            MappingProxyType(admitted),
            MappingProxyType(trial),
            builder,
        )
    return Table(MappingProxyType(entries), MappingProxyType(kinds), MappingProxyType(builders))


def load(path: str | Path = TABLE_TOML) -> Table:
    """Read and validate the table at ``path``."""
    path = Path(path)
    return parse(tomllib.loads(path.read_text(encoding="utf-8")), source=path.name)


@cache
def table() -> Table:
    """The project's table (:data:`TABLE_TOML`), read once."""
    return load()
