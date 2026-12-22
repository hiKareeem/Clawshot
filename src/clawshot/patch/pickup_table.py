"""The world-pickups compatibility table (spec 1.1, 1.4, 7.1; plans/world-pickups.md): ``data/world_pickups.toml``.

Per item: its grant type, its world representation (a native floor actor, or a generated ``Obj_Clawshot_*`` actor
whose name is derived from the grant actor) and, per location type, the evidence that admits it there. Per location
type: the grant types its source adapter provides and its collection contract (:class:`Contract`, plan 23.5, W48,
W49, W51): how the game has the player collect a pickup there and whether the Boomerang or the Hookshot can fetch
it. No item entry and no builder option names a collection behaviour. The table holds technical admission only;
policy (songs only with ``songs = anywhere``, the world's items, a given ``location_type_items`` palette, world
``excluded_items``) is applied by the caller afterwards and can only narrow it (spec 1.3).

A generated item has one world actor per contract (plan 23.6): every collection field (the pouch's touch fields, the
lift reference) lives in the actor's pack and rows, which every placement of the actor shares. The actor of the
``button`` contract without fetching keeps the item's generated name; every other contract appends a suffix derived
from the contract alone (:func:`contract_name`). A location type's actor for an item is :meth:`Table.world_actor`.

A native item (the game's own floor actor, W6) follows the location type too (W50): its entry lists the location
types where the game's own actor is used (``native_at``: those whose contract is the actor's own behaviour, which the
build checks against the actor's pack); everywhere else it is a variant the shared builder makes from the item's own
floor pack on the generated body (W53, W54), named :func:`variant_name` plus the contract suffix
(``Obj_Clawshot_Shield_Hylian``, ``Obj_Clawshot_Heart_Piece_TouchFetch``). The red rupee, the last item the builder
refused (a bundle), has its variant since plan task 12 (W62, W63, W65), so no native item keeps the game's own actor
outside its ``native_at`` any more (the former ``NATIVE_LIMITS`` is gone).

A bundle (grant ``bundle``: ammo, the red rupee) is built only by a builder whose ``bundle`` option is ``keep``, and a
``keep`` builder builds only bundles: the pickup keeps the native bundle's grant (plan 12.2, ``patch.pickup_builder``).
A ``keep`` builder also declares ``repeat_get`` (W66; false for every one since W67), whether its pickups play their
get on every pickup; no other builder names it.

A pairing the table does not admit is refused (:meth:`Table.require`, :meth:`Table.require_actor`) with a message
naming the item, the location type and the missing capability: the grant type the adapter does not provide, the
evidence the pairing lacks, the item or location type the table does not know, or (for a raw writer) an actor of
another contract than the location type's. There is no fallback actor.

Everything is read once (:func:`table`) into frozen values; every output keeps the file's order.
"""

import tomllib
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from functools import cache
from pathlib import Path
from types import MappingProxyType
from typing import Any

from clawshot.patch import custom_items, getitem, songs, tokens
from clawshot.patch import items as item_actors
from clawshot.patch.plan import PatchError
from clawshot.progressive import CHAINS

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
# A grant actor that is itself a floor actor (``Obj_ArrowBundle_Medium``, the Skulltula writer's arrow donor) drops its
# ``Obj_`` as a native item's variant does (:func:`variant_name`): ``Obj_Clawshot_ArrowBundle_Medium``.
_OBJ = "Obj_"
FOREIGN_GRANT = "foreign"
PROGRESSIVE_GRANT = "progressive"
"""A progressive copy (plan task 15, W26): the entry is named for its native chain (``clawshot.progressive.CHAINS``)
and its ``actor`` is the chain's first tier, whose pickup every copy shows; the tier a copy gives is picked in the
get flows (``patch.progressive_pickup``). No fixed first tier has an entry beside it (W28): those flows tell a
pickup by its name alone."""
FIRST_TIERS = MappingProxyType({tiers[0].actor: family for family, tiers in CHAINS.items()})
"""First tier actor -> its chain."""
_CUSTOM_PREFIX = "Item_Clawshot_"
FOREIGN_FAMILY = custom_items.FOREIGN.partition("{")[0].rstrip("_")
"""``Item_Clawshot_AP``: the table actor of another player's item. A seed makes one actor per location
(``custom_items.foreign_actors``: ``Item_Clawshot_AP_000``, ...); each is a member of this entry."""
CUSTOM_ITEMS = MappingProxyType(
    {custom_items.NOTHING_ITEM: custom_items.NOTHING, custom_items.FOREIGN_ITEM: FOREIGN_FAMILY}
)
"""The custom items (``patch.custom_items``; no ``item_actors.toml`` line) and the actor each entry names."""
_SECTIONS = frozenset({"location_types", "items", "builders"})
_LOCATION_KEYS = frozenset({"provides", "collection"})
BUTTON, TOUCH, EVENT = "button", "touch", "event"
COLLECT = (BUTTON, TOUCH, EVENT)
"""The closed set of ways a location type has its pickup collected (W49): the pick-up button, touch, or an event
(a gift: no world pickup)."""
_CONTRACT_KEYS = frozenset({"collect", "fetch", "evidence"})


@dataclass(frozen=True)
class Contract:
    """A location type's collection contract (plan 23.5): ``collect`` one of :data:`COLLECT`, ``fetch`` whether the
    Boomerang and the Hookshot can carry the pickup (W51; never with ``event``)."""

    collect: str
    fetch: bool

    @property
    def pickup(self) -> bool:
        """Whether a world pickup is collected under this contract (every contract but ``event``)."""
        return self.collect != EVENT

    @property
    def suffix(self) -> str:
        """The suffix of this contract's generated actor (:func:`contract_name`): none for :data:`PLAIN`, else
        ``_`` + ``Touch`` if collected by touch, then ``Fetch`` if fetchable (``_TouchFetch``, ``_Fetch``,
        ``_Touch``)."""
        if not self.pickup:
            raise PatchError(f"the {self} contract has no world pickup, so no generated actor")
        parts = ("Touch" if self.collect == TOUCH else "") + ("Fetch" if self.fetch else "")
        return "_" + parts if parts else ""

    def __str__(self) -> str:
        return f"({self.collect}, {'fetch' if self.fetch else 'no fetch'})"


PLAIN = Contract(BUTTON, False)
"""The contract whose generated actor keeps the item's generated name (:func:`generated_name`): the pick-up button,
not fetchable, as the game's heart pieces and heart containers (W49, W51). It is also the Skulltula donor's
(``patch.pickup_builder.TOKEN_DONOR``)."""
CONTRACTS = tuple(Contract(collect, fetch) for collect in (BUTTON, TOUCH) for fetch in (False, True))
"""Every contract with a world pickup, :data:`PLAIN` first."""
_BY_SUFFIX = {contract.suffix: contract for contract in CONTRACTS}


def contract_name(world_actor: str, contract: Contract) -> str:
    """The generated actor of ``contract`` for the generated (or per-location member) actor ``world_actor``:
    ``world_actor`` + :attr:`Contract.suffix` (``Obj_Clawshot_Item_Hammer_TouchFetch``,
    ``Obj_Clawshot_AP_007_TouchFetch``); :data:`PLAIN`'s is ``world_actor`` itself."""
    return world_actor + contract.suffix


def split_contract(world_actor: str) -> tuple[str, Contract]:
    """A generated actor's plain name and contract: the inverse of :func:`contract_name` (a name without a contract
    suffix is :data:`PLAIN`'s)."""
    for suffix, contract in _BY_SUFFIX.items():
        if suffix and world_actor.endswith(suffix):
            return world_actor.removesuffix(suffix), contract
    return world_actor, PLAIN


_ITEM_KEYS = frozenset(
    {"actor", "grant", "representation", "world_actor", "native_at", "source", "admitted", "trial", "builder"}
)
DEFAULT_BUILDER = "item"
"""The builder options a generated item without a ``builder`` key is built with."""
BUNDLE_GRANT = "bundle"
KEEP = "keep"
"""The ``bundle`` builder option that builds a bundle keeping its native grant (plan 12.2); every other builder
refuses a bundle (``refuse``)."""
BUILDER_CHOICES: dict[str, tuple[str, ...]] = {
    "animation": ("native", "ocarina"),
    "animation_set": ("same", "body"),
    "pack": ("native", "song_get_effects"),
    "heaps": ("summed", "body"),
    "pouch_get_type": ("explicit", "inherited", "large"),
    "glow": ("light", "song"),
    "identity": ("own", "canonical", "named"),
    "model_variation": ("none", "native"),
    "bundle": ("refuse", KEEP),
}
"""The closed choices of each enumerated builder option (``data/world_pickups.toml`` explains them)."""
_BUILDER_FLAGS = ("large_get", "receipt")
KEEP_FLAGS = ("repeat_get",)
"""The flags only a ``bundle = "keep"`` builder declares, and every one of them does (W66 proposal, BBender,
2026-12-09, run WP31 rows BC1/BC2/A2: the game's own drop plays its Large get once)."""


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
    bundle: str = "refuse"
    """``keep``: the item is a bundle whose grant the pickup keeps (plan 12.2); ``refuse``: a bundle is refused."""
    repeat_get: bool = True
    """With ``bundle = "keep"``: true, the pickup's own pouch member writes ``PlayGetEventManyTimes`` (W63: the get
    plays on every pickup); false, it writes none, so the chain's own value stands (W66 proposal, BBender, 2026-12-09,
    run WP31 rows BC1/BC2/A2: the game's own drop plays its Large get once; W67, BBender, 2026-12-10: every table
    bundle, the item decides how its get looks on a repeat pickup too). A refusing builder declares none: true."""


def generated_name(actor: str) -> str:
    """The generated world actor for the grant ``actor``: ``Obj_Clawshot_`` + ``actor``, the ``Item_Melody_`` and
    ``Item_Ocarina_`` families without their leading ``Item_``, a floor actor without its ``Obj_``
    (``Obj_ArrowBundle_Medium`` -> ``Obj_Clawshot_ArrowBundle_Medium``), a custom item without its ``Item_Clawshot_``
    (``Obj_Clawshot_Nothing``, ``Obj_Clawshot_AP_007``). Always :data:`tokens.GENERATED_PREFIX`."""
    if actor.startswith(_CUSTOM_PREFIX):
        return tokens.GENERATED_PREFIX + actor.removeprefix(_CUSTOM_PREFIX)
    if actor.startswith(_SHORT_FAMILIES):
        actor = actor.removeprefix("Item_")
    return tokens.GENERATED_PREFIX + actor.removeprefix(_OBJ)


def variant_name(world_actor: str) -> str:
    """The plain name of a native item's variant on the generated body (W53): ``Obj_Clawshot_`` + its native floor
    actor without the leading ``Obj_`` (``Obj_Shield_Hylian`` -> ``Obj_Clawshot_Shield_Hylian``); a contract's actor
    appends its suffix (:func:`contract_name`: ``Obj_Clawshot_Heart_Piece_TouchFetch``)."""
    return tokens.GENERATED_PREFIX + world_actor.removeprefix("Obj_")


def glow_user(world_actor: str, actor: str) -> str:
    """The ELink user of a generated pickup's glow, as its builder writes it: a song's is ``songs.user_name``
    (``Clawshot_Song_<Song>``), every other the world actor without ``Obj_`` and without a contract suffix. An item's
    actors of every contract share its one user (as a song's own row and its pickup's already do)."""
    if actor.startswith("Item_Melody_"):
        return songs.user_name(actor)
    return split_contract(world_actor)[0].removeprefix("Obj_")


@dataclass(frozen=True)
class LocationType:
    name: str
    provides: frozenset[str]
    contract: Contract
    """How a pickup here is collected and whether it can be fetched (plan 23.5)."""
    evidence: str
    """Who played or read the contract, which build, which row."""


@dataclass(frozen=True)
class ItemEntry:
    """One item: its grant (``actor``, ``grant``), representation and per-kind evidence (``admitted``, ``trial``)."""

    name: str
    actor: str
    grant: str
    representation: str
    world_actor: str
    """The native floor actor, or :func:`generated_name` of :attr:`actor`: the generated actor of the :data:`PLAIN`
    contract. A location type's actor for the item is :meth:`Table.world_actor` (plan 23.6)."""
    source: str = ""
    admitted: Mapping[str, str] = field(default_factory=lambda: MappingProxyType({}))
    trial: Mapping[str, str] = field(default_factory=lambda: MappingProxyType({}))
    builder: str | None = None
    """The builder options (``[builders.<name>]``) of a generated item (default :data:`DEFAULT_BUILDER`) or of a
    native item's variant (W53); None for a native item without one."""
    native_at: tuple[str, ...] = ()
    """A native item: the location types where the game's own actor is used, those whose contract is its own
    behaviour (W50); at every other it is its variant (:attr:`generated_actor`). Empty for a generated item."""

    @property
    def generated(self) -> bool:
        return self.representation == GENERATED

    @property
    def generated_actor(self) -> str | None:
        """The plain name of the item's actors on the generated body: a generated item's :attr:`world_actor`, a native
        item's variant (:func:`variant_name`) when it has builder options; None for a native item without one."""
        if self.generated:
            return self.world_actor
        return variant_name(self.world_actor) if self.builder is not None else None

    def lifts(self, world_actor: str) -> bool:
        """Whether ``world_actor`` is one of this item's actors on the generated body (of any contract, or a
        per-location member), which rise ``drops.FLOOR_LIFT`` above the source's spot; the game's own actor stays
        put."""
        return self.generated_actor is not None and self.shows(world_actor) and world_actor != self._native

    @property
    def _native(self) -> str | None:
        return None if self.generated else self.world_actor

    @property
    def body(self) -> str:
        """The actor whose body (physics, AI) the item's :attr:`world_actor` has: :data:`BODY` when generated, else
        its own (a native item's variant stands on :data:`BODY`)."""
        return BODY if self.generated else self.world_actor

    @property
    def glow_user(self) -> str | None:
        """The ELink user of the glow of the item's actors on the generated body (one per item); None without them."""
        return glow_user(self.generated_actor, self.actor) if self.generated_actor is not None else None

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
        """Whether ``world_actor`` is one of this entry's actors: the game's own (native), or one on the generated body
        of any contract (:func:`contract_name`), or for a per-location entry one of its members."""
        if world_actor == self._native:
            return True
        if self.generated_actor is None:
            return False
        plain, _ = split_contract(world_actor)
        return plain == self.generated_actor or (self.per_location and _member(plain, self.generated_actor))

    def contract_of(self, world_actor: str) -> Contract | None:
        """The contract of this entry's actor ``world_actor`` on the generated body (one it :meth:`shows`); None for the
        game's own actor, whose behaviour is the game's (:meth:`Table.native_contract`)."""
        if world_actor == self._native:
            return None
        return split_contract(world_actor)[1]


def _member(actor: str, family: str) -> bool:
    number = actor.removeprefix(family + "_")
    return actor.startswith(family + "_") and len(number) == 3 and number.isdecimal()


@dataclass(frozen=True)
class Table:
    items: Mapping[str, ItemEntry]
    location_types: Mapping[str, LocationType]
    builders: Mapping[str, BuilderOptions] = field(default_factory=lambda: MappingProxyType({}))

    def options(self, entry: ItemEntry) -> BuilderOptions:
        """The builder options of a generated item or of a native item's variant; :class:`PatchError` for a native
        item without a variant or undeclared options."""
        if entry.builder is None:
            raise PatchError(f"{entry.name!r}: a native floor actor ({entry.world_actor}); no pickup is generated")
        if entry.builder not in self.builders:
            raise PatchError(f"{entry.name!r}: no [builders.{entry.builder}] options are declared")
        return self.builders[entry.builder]

    def contract(self, kind: str) -> Contract:
        """``kind``'s collection contract (plan 23.5)."""
        return self._kind(kind).contract

    def native_contract(self, entry: ItemEntry) -> Contract:
        """The contract of a native item's own floor actor as the table uses it: that of its ``native_at`` location
        types (one contract, checked by the loader; the build checks it against the actor's pack, W50)."""
        if entry.generated:
            raise PatchError(f"{entry.name!r}: a generated item has no game's own floor actor")
        return self.contract(entry.native_at[0])

    def native_here(self, entry: ItemEntry, kind: str) -> bool:
        """Whether a source of ``kind`` shows ``entry``'s own native floor actor: a native item at a kind of its
        ``native_at``."""
        return not entry.generated and kind in entry.native_at

    def variant_kinds(self, entry: ItemEntry, *, trial: bool = False) -> tuple[str, ...]:
        """The location types admitting ``entry`` (with ``trial``, also its private-trial ones) whose actor is on the
        generated body: every one for a generated item, a native item's outside its ``native_at``."""
        return tuple(kind for kind in entry.kinds(trial=trial) if not self.native_here(entry, kind))

    def world_actor(self, entry: ItemEntry, kind: str, *, member: str | None = None) -> str:
        """The actor a source of ``kind`` shows for ``entry`` (plan 23.6): the actor of ``kind``'s contract on the
        generated body (:func:`contract_name`; ``member``: a per-location entry's own plain actor,
        ``Obj_Clawshot_AP_007``), for a native item its variant (W50, W53); a native item's own floor actor where
        :meth:`native_here`. :class:`PatchError` for a kind whose contract has no world pickup."""
        contract = self.contract(kind)
        if not contract.pickup:
            raise PatchError(
                f"{entry.name!r} at {kind}: {kind} is collected by {contract.collect}, with no world pickup"
            )
        if self.native_here(entry, kind):
            return entry.world_actor
        if entry.generated_actor is None:
            raise PatchError(
                f"{entry.name!r} at {kind}: the game's own {entry.world_actor} is used only at "
                f"{list(entry.native_at)} and the item has no variant (no builder options)"
            )
        plain = entry.generated_actor if member is None else member
        if member is not None and not (entry.per_location and _member(member, entry.world_actor)):
            raise PatchError(f"{entry.name!r} at {kind}: {member!r} is not one of its per-location actors")
        return contract_name(plain, contract)

    def palette(self, kind: str, *, trial: bool = False) -> dict[str, str]:
        """Logic item -> its world actor at ``kind`` (:meth:`world_actor`) for every item admitted at ``kind`` (with
        ``trial``, also its private-trial items), in file order: the technical ceiling before any policy."""
        self._kind(kind)
        return {name: self.world_actor(e, kind) for name, e in self.items.items() if kind in e.kinds(trial=trial)}

    def actors(self, kind: str, *, trial: bool = False) -> frozenset[str]:
        """Every world actor a raw writer for ``kind`` may write: the actors of ``kind``'s contract."""
        return frozenset(self.palette(kind, trial=trial).values())

    def pickup_contracts(self) -> tuple[Contract, ...]:
        """The contracts of the table's location types that have a world pickup, :data:`PLAIN` always among them
        (the Skulltula donor's), in :data:`CONTRACTS` order."""
        used = {PLAIN, *(kind.contract for kind in self.location_types.values() if kind.contract.pickup)}
        return tuple(contract for contract in CONTRACTS if contract in used)

    def lifted_actors(self) -> frozenset[str]:
        """Every world actor that needs the floor lift (on the generated body), of every contract a location type
        uses, admitted anywhere or not; a native item's variants of every contract but its own actor's. A per-location
        entry's members are not listed: ask :meth:`lifted`."""
        return frozenset(
            contract_name(e.generated_actor, contract)
            for e in self.items.values()
            if e.generated_actor is not None
            for contract in self.pickup_contracts()
            if e.generated or contract != self.native_contract(e)
        )

    def lifted(self, world_actor: str) -> bool:
        """Whether ``world_actor`` needs the floor lift: an actor on the generated body (a generated entry's or a
        native item's variant, of any contract) or a per-location member; the lift is the same whatever the contract.
        The game's own floor actors are not lifted."""
        return any(e.lifts(world_actor) for e in self.items.values())

    def require(self, item: str, kind: str, *, trial: bool = False) -> ItemEntry:
        """``item``'s entry if the table admits it at ``kind``; else :class:`PatchError` naming the item, the location
        type and the missing capability."""
        entry = self.items.get(item)
        if entry is None:
            raise PatchError(f"{item!r} at {kind}: not in the compatibility table (unknown item)")
        return self._admit(entry, repr(item), kind, trial)

    def require_actor(self, actor: str, kind: str, *, trial: bool = False) -> ItemEntry:
        """The entry whose world actor is ``actor`` if the table admits it at ``kind`` and ``actor`` is exactly
        ``kind``'s actor for it (:meth:`world_actor`; a raw writer's check, plan 23.6): an actor of another contract,
        the game's own where ``kind`` takes its variant or a variant where ``kind`` takes the game's own, is refused,
        naming the item, the location type, both contracts and the actor ``kind`` takes."""
        found = [e for e in self.items.values() if e.shows(actor)]
        if not found:
            raise PatchError(f"{actor!r} at {kind}: no table item has this world actor")
        label = f"{actor!r} ({found[0].name!r})"
        entry = self._admit(found[0], label, kind, trial)
        plain = split_contract(actor)[0]
        member = plain if entry.per_location and plain != entry.generated_actor else None
        wanted = self.world_actor(entry, kind, member=member)
        if actor != wanted:
            contract = entry.contract_of(actor)
            have = (
                f"the game's own actor, {self.native_contract(entry)}"
                if contract is None
                else f"the actor of the {contract} contract"
            )
            raise PatchError(
                f"{label} at {kind}: {have}; {kind} collects {self.contract(kind)}, its actor is {wanted!r}"
            )
        return entry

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


def _collection(source: str, kind: str, info: Any) -> tuple[Contract, str]:
    """A location type's ``collection = { collect, fetch, evidence }`` (plan 23.5): every key required, no other."""
    where = f"location type {kind!r}"
    if info is None:
        _refuse(source, f"{where} states no collection contract (collection = {{ collect, fetch, evidence }})")
    if not isinstance(info, Mapping):
        _refuse(source, f"{where}: collection must be a table of collect, fetch and evidence, not {info!r}")
    if stray := sorted(set(info) - _CONTRACT_KEYS):
        _refuse(source, f"{where}: unknown collection key {stray[0]!r}; known {sorted(_CONTRACT_KEYS)}")
    if missing := sorted(_CONTRACT_KEYS - set(info)):
        _refuse(source, f"{where}: its collection contract needs {missing}")
    collect, fetch, evidence = info["collect"], info["fetch"], info["evidence"]
    if collect not in COLLECT:
        _refuse(source, f"{where}: unknown collect {collect!r}; known {list(COLLECT)}")
    if not isinstance(fetch, bool):
        _refuse(source, f"{where}: fetch must be true or false, not {fetch!r}")
    if collect == EVENT and fetch:
        _refuse(source, f"{where}: collect {EVENT!r} has no world pickup to fetch; fetch must be false")
    if not isinstance(evidence, str) or not evidence.strip():
        _refuse(source, f"{where}: its collection contract cites no evidence: {evidence!r}")
    return Contract(collect, fetch), evidence


def _native_at(
    source: str, where: str, value: Any, kinds: Mapping[str, LocationType], admitting: Sequence[str]
) -> tuple[str, ...]:
    """A native item's ``native_at`` (W50): a non-empty list of known location types admitting it (or with it on
    trial), each once, all with one world-pickup contract: the game's own actor has one behaviour."""
    if not isinstance(value, list) or not value or not all(isinstance(kind, str) for kind in value):
        _refuse(source, f"{where}: a native item lists native_at, the location types using the game's own actor")
    if len(set(value)) != len(value):
        _refuse(source, f"{where}: native_at names a location type twice: {value!r}")
    for kind in value:
        if kind not in kinds:
            _refuse(source, f"{where}: native_at: unknown location type {kind!r}; known {list(kinds)}")
        if kind not in admitting:
            _refuse(source, f"{where}: native_at: {kind!r} does not admit it (no admitted or trial evidence)")
        if not kinds[kind].contract.pickup:
            _refuse(source, f"{where}: native_at: {kind!r} has no world pickup ({kinds[kind].contract})")
    contracts = {kind: str(kinds[kind].contract) for kind in value}
    if len(set(contracts.values())) != 1:
        _refuse(source, f"{where}: native_at kinds collect differently, the game's own actor has one way: {contracts}")
    return tuple(value)


def _builder(source: str, name: str, info: Any) -> BuilderOptions:
    where = f"builder {name!r}"
    if not isinstance(info, Mapping):
        _refuse(source, f"{where} must be a table of options")
    known = {*BUILDER_CHOICES, *_BUILDER_FLAGS, "pouch_row_dropped"}
    keep = info.get("bundle") == KEEP
    required = known | (set(KEEP_FLAGS) if keep else set())
    if stray := sorted(set(info) - required):
        if stray[0] in KEEP_FLAGS:
            _refuse(source, f'{where}: {stray[0]} is a bundle = "{KEEP}" option; bundle is {info.get("bundle")!r}')
        _refuse(source, f"{where}: unknown option {stray[0]!r}; known {sorted(known)}")
    if missing := sorted(required - set(info)):
        _refuse(source, f"{where}: every option is declared; missing {missing}")
    for key, choices in BUILDER_CHOICES.items():
        if info[key] not in choices:
            _refuse(source, f"{where}: {key} {info[key]!r} is not one of {list(choices)}")
    for key in (*_BUILDER_FLAGS, *(KEEP_FLAGS if keep else ())):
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
        info["bundle"],
        info.get("repeat_get", True),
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
        contract, evidence = _collection(source, name, info.get("collection"))
        kinds[name] = LocationType(name, frozenset(provides), contract, evidence)
    known_items = item_actors.load().actors
    entries: dict[str, ItemEntry] = {}
    owners: dict[str, str] = {}
    for name, info in data.get("items", {}).items():
        where = f"item {name!r}"
        if name not in known_items and name not in CUSTOM_ITEMS and name not in CHAINS:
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
        if name in CHAINS:
            first = CHAINS[name][0].actor
            if (actor, grant, representation) != (first, PROGRESSIVE_GRANT, GENERATED):
                _refuse(
                    source,
                    f"{where}: a progressive chain is its first tier {first!r}, grant {PROGRESSIVE_GRANT!r}, "
                    f"generated; not {(actor, grant, representation)!r}",
                )
        elif grant == PROGRESSIVE_GRANT:
            _refuse(source, f"{where}: only the native chains {list(CHAINS)} have the grant {PROGRESSIVE_GRANT!r}")
        elif actor in FIRST_TIERS:
            _refuse(
                source,
                f"{where}: {actor!r} is the first tier of {FIRST_TIERS[actor]!r}, whose copies its pickup shows; "
                "a fixed first tier has no pickup beside it (W28)",
            )
        if representation == GENERATED:
            if "world_actor" in info:
                _refuse(source, f"{where}: a generated item names no world_actor (it is {generated_name(actor)!r})")
            world_actor = generated_name(actor)
            if split_contract(world_actor)[1] != PLAIN:
                _refuse(source, f"{where}: its generated name {world_actor!r} ends in a contract suffix")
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
        builder, native_at = None, ()
        if representation == GENERATED:
            builder = info.get("builder", DEFAULT_BUILDER)
            if "builder" in info and builder not in builders:
                _refuse(source, f"{where}: unknown builder {builder!r}; declared {list(builders)}")
            if "native_at" in info:
                _refuse(source, f"{where}: a generated item has no game's own floor actor; it names no native_at")
        else:
            native_at = _native_at(source, where, info.get("native_at"), kinds, (*admitted, *trial))
            variant_kinds = [kind for kind in dict.fromkeys((*admitted, *trial)) if kind not in native_at]
            if variant_kinds:
                builder = info.get("builder")
                if builder is None:
                    _refuse(
                        source,
                        f"{where}: at {variant_kinds}, outside native_at, it is a variant on the generated body (W53); "
                        "it needs a builder",
                    )
                if builder not in builders:
                    _refuse(source, f"{where}: unknown builder {builder!r}; declared {list(builders)}")
                variant = variant_name(world_actor)
                if split_contract(variant)[1] != PLAIN:
                    _refuse(source, f"{where}: its variant name {variant!r} ends in a contract suffix")
                if variant in owners:
                    _refuse(source, f"{where}: its variant {variant!r} is already {owners[variant]!r}'s world actor")
                owners[variant] = name
            elif "builder" in info:
                _refuse(source, f"{where}: every location type admitting it is native_at, so it names no builder")
        if builder is not None and builder in builders:  # plan 12.2: a bundle keeps its grant, nothing else is one
            keep = builders[builder].bundle == KEEP
            if grant == BUNDLE_GRANT and not keep:
                _refuse(source, f"{where}: a bundle is built by a builder with bundle = {KEEP!r}, not {builder!r}")
            if keep and grant != BUNDLE_GRANT:
                _refuse(source, f"{where}: builder {builder!r} keeps a bundle's grant; grant {grant!r} is not a bundle")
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
            native_at,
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
