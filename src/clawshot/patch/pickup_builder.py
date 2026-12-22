"""The shared world-pickup builder (plans/world-pickups.md, plan task 6; spec 2.1-2.4, 2.6).

One builder makes every generated world pickup ``Obj_Clawshot_*`` from three inputs: the item's entry in the
compatibility table (``data/world_pickups.toml``, read by ``patch.pickup_table``), the item's native pack and the
``Obj_Arrow_Fire`` body, the native free-standing item pickup played at floors, boss hearts and Skulltulas. The songs,
both ocarinas and the Boomerang are built here; a new single item needs a table entry, not code (the Megaton Hammer).

- the pack (:func:`pickup_pack`, on :func:`arrow_pickup_pack`): the arrow's pack with its ActorParam renamed and
  pointing at the item (its ActorName, its native ModelInfo member, an AnimationParam, a PouchContentParam ``{$parent:
  the item's, GetDemoOffsetPos: the arrow's, PouchActor: the item}`` and an ELinkParam naming its glow user); the
  arrow's GameParameterTable, SLink and Capture references dropped and a GameParameterTable of its own named
  (:data:`PARAMETER_TABLE`: without it a pickup was lost on a load, probe WP25); every other member, the item base's
  AI and the pickup body included, copied unchanged. The item's copied members keep their provenance
  (``NewFile.copied``). The pack's closure must resolve to its members plus only the residents the arrow body and the
  item's own pack already use, the only actor it names is the grant (a ``PouchActor`` a nearer member of its pouch
  chain overrides is not counted, W56: the Zora Tunic's chain inherits the Goron Tunic's), and that grant, the
  effective one, is the canonical item once with its native get.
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
out, the glow, the ocarina receipt (``ocarina_pickup.receipt_changes``, composed by ``make_seed``) and whether the item
is a bundle whose grant the pickup keeps (``bundle = "keep"``, plan task 12: the ammo and the red rupee's variant; its
own pouch member is ``$parent`` + its options' GetType (W65: none) + the contract's fields + :data:`BUNDLE_FIELDS`,
never a ``PouchActor`` or a bundle field, and its pack may name only its own actor and the bundled one; with
``repeat_get = false`` neither the contract's fields nor W63's include :data:`REPEAT_GET`, :func:`pouch_fields_for`;
every other builder refuses a bundle).

The generated get types (W10, W34): every generated pickup but a bundle has Large in both representations; a bundle
keeps its own get (W65, BBender, 2026-12-09: the spot decides how a pickup is collected, the item how its get looks).
The pouch component's ``GetType`` and the registry's ``PouchGetType`` are separate contracts
(rounds/r22-pr42-integration.md) that must agree: a GetType written anywhere in the pickup's pouch chain must be its
registry row's (murmur3 of its name). Single items must be Large natively (``large_get``) and write it themselves. W34
writes both fields Large on generated song/Fairy pickups (``pouch_get_type = "large"``); Time inherits Large. Those
builder transforms leave native packs and rows unchanged. Separately, W35 (:func:`large_get_changes`) sets Large on the
canonical song/ocarina rows in every seed. That registry change does not replace scripted gifts' or lessons' own
presentation.

Which packs a seed writes is chosen by settings, not placements (W18): the song step (``songs.pickups_possible``), the
ocarina pickups (``ocarina_pickup.pickups_for``) and every other item (:func:`items_for`: admitted at a shuffled
location type) each call :func:`build`.

The collection contract (plan task 23, A23.5/A23.6; W48, W49, W51): how a pickup is collected belongs to the location
type, never to the item or a builder option. An item gets one actor per contract a seed needs
(:func:`seed_contracts`: the contracts of the shuffled location types admitting it, plus the plain actor as the
Skulltula donor of songs and ocarinas), named by :func:`pickup_name` (``pickup_table.contract_name``: the plain
``(button, no fetch)`` actor keeps the unsuffixed name). The contract's fields are written in the pack: touch is the
two :data:`TOUCH_FIELDS` on the pickup's own pouch member (W67; run WP19, row P1 played three) and a
``PickUpItem``-shaped attention sender of the pickup's own whose Catch client holds the game's rupee's check list
(:func:`catch_client`, probe WP27 row T3: taken at a rupee's distance with the full hold-up; the arrow's own client
reached about three times as far); no fetch is an empty ``LiftableRef`` at the pickup's ActorParam, as the game's
heart piece writes it; the
button over an item whose pouch chain sets ``DefaultAutoGet`` writes it false there (run WP20, row N4). Every other
member and every row field is the same between an item's contracts, and they share one glow user (:func:`glow_user`).
:func:`collection` reads a pack's contract back, a built pickup's or the game's own floor actor's.

The game's own floor actors (W50, W53, W54): away from the location types where the game's own actor stands
(``native_at``), a native item is a variant built here like any generated pickup, from its own floor pack
(``Obj_Shield_Hylian``'s, ``Obj_Heart_Piece``'s) with its ``[builders.<name>]`` options, named
``pickup_table.variant_name`` plus the contract suffix; its grant and get stay the native item's. Its build checks that
the game's own actor carries the contract the table places it for (:func:`native_check`).
"""

import copy
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from dataclasses import field as dataclass_field
from functools import partial
from pathlib import Path

from clawshot.formats import byml, elink, rstb, sarc, zsdic
from clawshot.patch import actor_packs, getitem, pickup_table, songs, tokens
from clawshot.patch.actor_packs import actor_member, reference
from clawshot.patch.pickup_table import PLAIN, TOUCH, BuilderOptions, Contract, ItemEntry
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
LIFT_KEY = "LiftableRef"  # what the Boomerang and the Hookshot carry an actor by (plans/world-pickups.md, Fetching)
NO_LIFT = ""  # the empty reference the game's Obj_Heart_Piece and Obj_Heart_Container write over Obj_Item_Base's
TOUCH_FIELDS = {"DefaultAutoGet": True, "IsPlayGetEventPouchMax": True}
"""The pouch fields of a touch pickup (W49, W67): DefaultAutoGet, the trigger, and IsPlayGetEventPouchMax, the project
rule that a check can always be collected, also at a full pouch (the kept half of W63). Never PlayGetEventManyTimes:
what plays when an item is picked up again is the item's own, so its pouch chain's value stands (W67, BBender,
2026-12-10; plan 13.6). Until then the contract wrote all three, as the token writer did, and with them on the arrow
body, its PickUpItem sender kept, a generated pickup was collected by touch with the full hold-up (run WP19, row P1;
the row with the rupee's sender too lost the hold-up, P3); touch without PlayGetEventManyTimes was played for the
Bombchus (run WP32, BC1 to BC5) and the floor types (runs WP35, WP36). The token writer keeps the third field
(``tokens.POLICY``): a Skulltula reward's source closes only through a get event (run WP35, probe WP37)."""
SENDER_KEY = "AttentionSenderRef"
SENDER = "Component/AttentionSenderParam/PickUpItem.game__component__AttentionSenderParam.bgyml"  # the arrow body's
CATCH = "Attention/ClientParam/Item_Catch.game__attention__ClientParam.bgyml"  # its Catch client
CATCH_DONOR = "Obj_Rupee_Green"
CATCH_DONOR_CLIENT = "Attention/ClientParam/Auto_Item_Catch.game__attention__ClientParam.bgyml"
CATCH_CHECKS = ("BlackBoard", "ActionVerb", "AreaFanSelectPlayer", "RideHorse", "Line")
CATCH_SHARED = ("ActionType", "AttentionType", "ClientName", "IsPickupableMarkerDefaultValid", "PriorityType")
SENDER_KEYS = frozenset({"$parent", "ClientList"})
"""A touch pickup's own attention sender and Catch client (probe WP27 row T3, BBender, 2026-12-08, Longshot v3.2.0,
build 1.1.1; plans/world-pickups.md). With the arrow's sender ``PickUpItem`` and its client ``Item_Catch`` (a 120
degree fan of 1.2 m, the client's size counted) a generated pickup was taken about three times as far as the game's
rupee (rows T0, WP21 A2..A7); with the radius alone halved it was still far (T1), with only the rupee's area check the
hold-up was unreliable (T2). T3 played the rupee's distance with the full hold-up: two members named for the pickup,
in the game's own pattern (``Auto_Item_Catch_Token_Gold`` is ``$parent`` + ``CheckList``):

- ``Component/AttentionSenderParam/<pickup>`` = ``{$parent: PickUpItem, ClientList: PickUpItem's with Item_Catch
  replaced by the own client}`` (in the dump ``[own client, LookOnly_High_Medium]``), which the ActorParam's
  :data:`SENDER_KEY` names;
- ``Attention/ClientParam/<pickup>`` = ``{$parent: Item_Catch, CheckList: the game's rupee's}``: the five checks of
  ``Auto_Item_Catch`` (:data:`CATCH_CHECKS`), read from :data:`CATCH_DONOR`'s pack at build time, never copied into
  the repository. Its other fields come from ``Item_Catch``, which must equal ``Auto_Item_Catch``'s
  (:data:`CATCH_SHARED`).

Swapping the whole sender for the rupee's ``AutoPickUpItem`` lost the hold-up (run WP19, row P3), so the sender keeps
``PickUpItem``'s shape. A button pickup keeps the arrow's sender and client unchanged."""
AUTO_GET = "DefaultAutoGet"
BUNDLE_FIELDS = {"PlayGetEventManyTimes": True, "IsPlayGetEventPouchMax": True}
"""W63 (BBender, 2026-12-08): every bundle pickup (``bundle = "keep"``) writes these on its own pouch member, at every
contract: at a full container the get plays, the source is used up and nothing is added, as the Skulltula writer's
bundles (``tokens.POLICY``). At a button spot ``DefaultAutoGet`` stays false or unset. A ``repeat_get = false``
builder (W66 the Bombchus; W67 every table bundle) writes ``IsPlayGetEventPouchMax`` alone (:data:`REPEAT_GET`)."""
REPEAT_GET = "PlayGetEventManyTimes"
"""The field a ``repeat_get = false`` builder never writes, neither as a touch field nor as W63's (W66 proposal,
BBender, 2026-12-09, run WP31 rows BC1/BC2/A2: the game's own drop plays its Large get once). The game's
``Obj_Bombchu`` sets ``DefaultAutoGet`` and not this, and played the Large get on the first Bombchus only (BC1, BC2);
ours, with it, played the Large get with Bombchus owned (A2). Its bundle's chain must not set it true."""


PROGRESSIVE_FIELDS = {"PlayGetEventManyTimes": True, "IsPlayGetEventPouchMax": True}
"""W26 (plan task 15): a progressive copy's pickup (the table's grant ``progressive``) writes both on its own pouch
member at every contract. Every copy is a new item, so its get has to play with the first tier owned and at a full
container; the tier is picked inside that get (``patch.progressive_pickup``), and a pickup whose get does not play
is not used up (run WP35, probe WP37). This is the item's own behaviour on a repeat pickup (W67), not the contract's.
Played (BBender, 2026-12-21, run wp39b and after: a second and third copy play their get with lower tiers owned)."""


def pouch_fields_for(choice: BuilderOptions, *, touch: bool) -> tuple[dict[str, bool], dict[str, bool]]:
    """The touch fields (:data:`TOUCH_FIELDS` when ``touch``, else none) and the kept bundle's fields
    (:data:`BUNDLE_FIELDS` with ``bundle = "keep"``, else none) a pickup of ``choice`` writes on its own pouch member:
    with ``repeat_get = false`` (W66 proposal) neither holds :data:`REPEAT_GET`. Raises :class:`PatchError` for
    ``repeat_get = false`` on a builder that does not keep a bundle (the table's loader refuses it)."""
    keep = choice.bundle == pickup_table.KEEP
    if not choice.repeat_get and not keep:
        raise PatchError(f'builder {choice.name!r}: repeat_get = false is a bundle = "keep" option')
    dropped = () if choice.repeat_get else (REPEAT_GET,)
    touch_fields = {key: value for key, value in TOUCH_FIELDS.items() if key not in dropped} if touch else {}
    bundle_fields = {key: value for key, value in BUNDLE_FIELDS.items() if key not in dropped} if keep else {}
    return touch_fields, bundle_fields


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
TABLE_KEY = "GameParameterTableRef"
PARAMETER_TABLE = {
    "Category": "GameParameterTableDefault",
    "Components": {
        "GamePhysicsControllerParam": (
            "?GameParameter/GamePhysicsControllerParam/Obj_Item_Base.game__physics__GamePhysicsControllerParam.bgyml"
        ),
    },
}
"""Every Arrow-body pickup's own GameParameterTable (:func:`table_member`), which its ActorParam names: the item base's
physics controller parameter, a member of the arrow's pack. The arrow's own table (the arrow's item, price and
ability parameters) is dropped, and without a table of its own the pickup inherited ``Obj_Item_Base``'s, whose file is
in no generated pack: such a pickup at a heart piece spot was missing after a save made beside it was loaded (runs
WP17, WP24 D1/D2, WP25 V0). With this table it was there (probe WP25 row V3, BBender, 2026-12-08, Longshot v3.2.0,
build 1.1.1; plans/world-pickups.md); an own collision mask (V1) and a life condition (V2) did not help."""


# ---------------------------------------------------------------------------------------------------------------
# The table's generated items


def entry(actor: str) -> ItemEntry:
    """The table entry granting ``actor`` whose pickups the builder makes: a generated item, or a native item with a
    variant (W53); :class:`PatchError` for an unknown one or a native one without builder options."""
    table = pickup_table.table()
    found = [e for e in table.items.values() if e.grants(actor)]
    if not found:
        raise PatchError(f"{actor}: no world pickup (not in the compatibility table)")
    table.options(found[0])  # refuses a native floor actor
    return found[0]


def options(actor: str) -> BuilderOptions:
    """The declared builder options of the generated item granting ``actor``."""
    return pickup_table.table().options(entry(actor))


def pickup_name(actor: str, contract: Contract = PLAIN) -> str:
    """The pickup's world actor of ``contract`` (``pickup_table.contract_name``): the entry's, or for a member of a
    per-location entry the member's own, with the contract's suffix (none for :data:`PLAIN`)."""
    found = entry(actor)
    plain = found.generated_actor if actor == found.actor else pickup_table.generated_name(actor)
    return pickup_table.contract_name(plain, contract)


def glow_user(actor: str) -> str:
    """The ELink user the pickup's ELinkParam names (``pickup_table.glow_user``): one per item, shared by its actors
    of every contract (one set of effect entries, as a song's own row and its pickup share theirs)."""
    return pickup_table.glow_user(pickup_name(actor), actor)


TOKEN = "Token"
"""The Skulltula location type: not a table location type until phase 6 (plan 17.6)."""
TOKEN_DONOR = PLAIN
"""The contract of the actor the Skulltula writer takes as its donor (``tokens.GeneratedDonor``; the songs and the
ocarinas): the plain-named one, ``Obj_Clawshot_Melody_<Song>`` and ``Obj_Clawshot_Ocarina_<Kind>``. The writer
reads its identity, display and pouch, never its lift reference, and writes its policy (``tokens.POLICY``) on a
derived pouch only when the donor's pouch lacks them; so the plain actor keeps the token output byte-identical
(A17.1), where a touch actor would not. Phase 6 (17.6) moves the token's own contract into the table."""


def token_donor(actor: str) -> bool:
    """Whether the Skulltula writer takes ``actor``'s pickup as its donor (the songs and both ocarinas)."""
    return actor in getitem.SONG_MODELS or actor in (getitem.FAIRY, getitem.TIME)


def seed_contracts(actors: Iterable[str], shuffle: Iterable[str]) -> dict[str, tuple[Contract, ...]]:
    """Grant actor -> its settings-compatible contract ceiling (W18, plan 23.6), not actual seed output: the
    contract of each admitting shuffled kind that uses the generated body, plus :data:`TOKEN_DONOR` when Token
    is shuffled and the actor is a song/ocarina donor, in :data:`pickup_table.CONTRACTS` order.
    Seed composition selects actual placed pairs separately. The contract is location data, never item policy.
    Raises :class:`PatchError` for an actor with no compatible shuffled pickup kind."""
    table, shuffle = pickup_table.table(), set(shuffle)
    out = {}
    for actor in dict.fromkeys(actors):
        found = entry(actor)
        wanted = {table.contract(kind) for kind in table.variant_kinds(found) if kind in shuffle}
        wanted = {contract for contract in wanted if contract.pickup}
        if TOKEN in shuffle and token_donor(actor):
            wanted.add(TOKEN_DONOR)
        if not wanted:
            raise PatchError(f"{actor}: no shuffled location type collects a world pickup of it ({sorted(shuffle)})")
        out[actor] = tuple(contract for contract in pickup_table.CONTRACTS if contract in wanted)
    return out


def generated_actors() -> list[str]:
    """Every generated item's grant actor whose pack the dump holds, in table order. The custom items are left out:
    their actors are the seed's own (``patch.custom_items``), built from the letter's pack."""
    return [
        e.actor for e in pickup_table.table().items.values() if e.generated and e.grant != pickup_table.FOREIGN_GRANT
    ]


def variant_actors() -> list[str]:
    """Every native item with a variant on the generated body (W53): its grant actor (its own floor actor, whose pack
    the variant is built from), in table order."""
    return [e.actor for e in pickup_table.table().items.values() if not e.generated and e.builder is not None]


def items_for(shuffle: Iterable[str], *, trial: bool = False) -> list[str]:
    """The generated items outside the song and ocarina families whose pickups the settings can need (W18): the table
    admits them at a shuffled location type (with ``trial``, also their private-trial types), in table order. Songs
    and ocarinas keep their own settings rules (``songs.pickups_possible``, ``ocarina_pickup.pickups_for``); the native
    items' variants theirs (:func:`variants_for`)."""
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


def variants_for(shuffle: Iterable[str], *, trial: bool = False) -> list[str]:
    """The native items whose variants the settings can need (W18, plan 23.6): a location type the table shows the
    variant at (``Table.variant_kinds``: admitting the item, outside its ``native_at``; with ``trial``, also its
    private-trial types) is shuffled; in table order. A seed shuffling only the kinds where the game's own actor stands
    builds none."""
    table, shuffle = pickup_table.table(), set(shuffle)
    return [
        e.actor
        for e in table.items.values()
        if not e.generated and e.builder is not None and shuffle.intersection(table.variant_kinds(e, trial=trial))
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


Contracts = Mapping[str, Iterable[Contract]]
"""Grant actor -> the contracts of the pickups built for it (:func:`seed_contracts`)."""


def _pickups(actors: Iterable[str], contracts: Contracts | None) -> list[tuple[str, Contract]]:
    """Each (grant actor, contract) of ``actors`` to build, ordered by pickup name: with no ``contracts``, each actor's
    :data:`PLAIN` one; else each actor's contracts there (every actor named, none else)."""
    actors = _actors(actors)
    if contracts is None:
        contracts = dict.fromkeys(actors, (PLAIN,))
    if stray := sorted(set(contracts) - set(actors)):
        raise PatchError(f"contracts given for {stray}, which are not built")
    out = []
    for actor in actors:
        chosen = tuple(dict.fromkeys(contracts.get(actor, ())))
        if not chosen:
            raise PatchError(f"{actor}: no contract to build its pickup for")
        for contract in chosen:
            if not contract.pickup:
                raise PatchError(f"{actor}: the {contract} contract has no world pickup")
            out.append((actor, contract))
    return sorted(out, key=lambda pickup: pickup_name(*pickup).encode("utf-8"))


# ---------------------------------------------------------------------------------------------------------------
# The pack


def table_member(pickup: str) -> str:
    """The pickup's own GameParameterTable member (:data:`PARAMETER_TABLE`), named for the pickup as in probe WP25 V3
    (a member path must hold the same bytes in every pack that has it)."""
    return f"GameParameter/GameParameterTable/{pickup}{rstb.GAME_PARAMETER_TABLE}"


def sender_member(pickup: str) -> str:
    """A touch pickup's own attention sender member (:data:`SENDER_KEYS`), named for the pickup as in probe WP27 T3."""
    return f"Component/AttentionSenderParam/{pickup}{rstb.ATTENTION_SENDER_PARAM}"


def client_member(pickup: str) -> str:
    """A touch pickup's own Catch client member (:data:`CATCH_CHECKS`), named for the pickup as in probe WP27 T3."""
    return f"Attention/ClientParam/{pickup}{rstb.CLIENT_PARAM}"


def _check_types(node: Mapping) -> list:
    return [node.get("CheckType") for node in node.get("CheckList", [])]


def catch_client(donor: bytes) -> dict:
    """The game rupee's Catch client (``Auto_Item_Catch``) read from :data:`CATCH_DONOR`'s pack (``donor``,
    decompressed): its own fields, whose ``CheckList`` a touch pickup's own client holds. Raises :class:`PatchError`
    when the pack lacks it, it inherits (``$parent``: its effective fields would be elsewhere), or its checks are not
    :data:`CATCH_CHECKS` in that order (the list probe WP27 T3 played)."""
    members = sarc.read(donor)
    if CATCH_DONOR_CLIENT not in members:
        raise PatchError(f"{CATCH_DONOR}: the pack has no {CATCH_DONOR_CLIENT}")
    node = byml.read(members[CATCH_DONOR_CLIENT])
    if not isinstance(node, dict) or "$parent" in node or not isinstance(node.get("CheckList"), list):
        raise PatchError(f"{CATCH_DONOR}: {CATCH_DONOR_CLIENT} is not a CheckList of its own: {node!r}")
    expected = [byml.U32(murmur3_32(name.encode())) for name in CATCH_CHECKS]
    found = _check_types(node)
    if len(found) != len(expected) or not all(map(byml.same, found, expected)):
        raise PatchError(
            f"{CATCH_DONOR}: {CATCH_DONOR_CLIENT}'s checks are {found!r}, not {list(CATCH_CHECKS)} {expected!r}"
        )
    return node


def _catch_members(pack: Mapping[str, bytes], components: Mapping, pickup: str, catch: Mapping) -> dict[str, bytes]:
    """A touch pickup's own sender and Catch client (:data:`SENDER_KEYS`) from the arrow's pack (``pack``, its
    ActorParam's own ``components``) and the rupee's client ``catch`` (:func:`catch_client`)."""
    if components.get(SENDER_KEY) != actor_packs.component_ref(SENDER):
        raise PatchError(f"{PICKUP_DONOR}: its {SENDER_KEY} is {components.get(SENDER_KEY)!r}, not ?{SENDER}")
    for member in (SENDER, CATCH):
        if member not in pack:
            raise PatchError(f"{PICKUP_DONOR}: the pack has no {member}")
    sender, item_catch = byml.read(pack[SENDER]), byml.read(pack[CATCH])
    clients = sender.get("ClientList") if isinstance(sender, dict) else None
    if not isinstance(clients, list) or set(sender) - SENDER_KEYS or clients.count(actor_packs.work_path(CATCH)) != 1:
        raise PatchError(f"{PICKUP_DONOR}: {SENDER} is not $parent and a ClientList naming {CATCH} once: {sender!r}")
    if not isinstance(item_catch, dict) or "$parent" in item_catch:
        raise PatchError(f"{PICKUP_DONOR}: {CATCH} inherits; its fields would not be its own: {item_catch!r}")
    if differ := [k for k in CATCH_SHARED if not byml.same(item_catch.get(k), catch.get(k))]:
        ours, theirs = ({k: node.get(k) for k in differ} for node in (item_catch, catch))
        raise PatchError(
            f"{PICKUP_DONOR}: {CATCH} and {CATCH_DONOR}'s {CATCH_DONOR_CLIENT} differ in {differ}: {ours} != {theirs}"
        )
    client = client_member(pickup)
    own = [actor_packs.work_path(client) if name == actor_packs.work_path(CATCH) else name for name in clients]
    return {
        client: byml.write({"$parent": actor_packs.work_path(CATCH), "CheckList": copy.deepcopy(catch["CheckList"])}),
        sender_member(pickup): byml.write({"$parent": actor_packs.work_path(SENDER), "ClientList": own}),
    }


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
    fetch: bool = True,
    catch: Mapping | None = None,
    grant: bool = True,
    grant_actor: str | None = None,
) -> NewFile:
    """The Arrow-body floor pickup: ``Obj_Arrow_Fire``'s pack (``arrow``, decompressed) with its ActorParam renamed
    to ``pickup`` and pointing at ``item`` (its ActorName, the ``model`` ModelInfo member, the ``animation``
    AnimationParam member, a PouchContentParam of its own ``{$parent: pouch_parent, GetDemoOffsetPos: the arrow's,
    PouchActor: item, **pouch_fields}`` and an ELinkParam naming ``user``); the arrow's GameParameterTable, SLink and
    Capture references dropped and a GameParameterTable of its own named instead (:data:`PARAMETER_TABLE`, at
    :func:`table_member`); every other member, the item base's AI and the pickup body included, copied unchanged.
    Without ``fetch`` (W51) the ActorParam's ``LiftableRef`` is the empty reference, written at the pickup's own level
    as the game's heart piece and heart container write it, so neither the Boomerang nor the Hookshot can carry it;
    the arrow's lift member stays in the pack, unreferenced. With ``catch`` (a touch pickup: the game rupee's Catch
    client, :func:`catch_client`) the pack also holds a sender and a Catch client of the pickup's own
    (:data:`SENDER_KEYS`, at :func:`sender_member` and :func:`client_member`), and the ActorParam's
    ``AttentionSenderRef`` names that sender; the arrow's sender and client stay in the pack, its ``LookOnly`` client
    still named. Without ``grant`` (a bundle keeping its grant, plan 12.2) the pickup's own pouch member is only
    ``{$parent: pouch_parent, **pouch_fields}``: no ``PouchActor`` and no ``GetDemoOffsetPos``, the bundle's own grant
    (``BundleActor`` and its count) inherited unchanged.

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
    table = table_member(pickup)
    attention = _catch_members(pack, components, pickup, catch) if catch is not None else {}
    for member in (param, pouch, link, table, *attention, *((animation,) if animation_data is not None else ())):
        if member in pack:
            raise PatchError(f"{PICKUP_DONOR}: the pack already holds {member}")
    for value in PARAMETER_TABLE["Components"].values():
        if reference(value) not in pack:
            raise PatchError(f"{PICKUP_DONOR}: the pack has no {reference(value)}, which the pickup's table names")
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
    components[TABLE_KEY] = "?" + table
    if not fetch:
        components[LIFT_KEY] = NO_LIFT
    if attention:
        components[SENDER_KEY] = actor_packs.component_ref(sender_member(pickup))
        pack.update(attention)
    pack[link] = byml.write({"UserName": user})
    pack[table] = byml.write(PARAMETER_TABLE)
    pack[model] = item_members[model]
    pack[pouch_parent] = item_members[pouch_parent]
    pack[animation] = item_members[animation] if animation_data is None else animation_data
    for member in dependencies:
        pack[member] = item_members[member]
    # ``grant_actor`` (default ``name``): an item named for another actor whose pouch grants the item itself.
    pouch_actor = actor_path(name if grant_actor is None else grant_actor)
    granted = {"GetDemoOffsetPos": donor_pouch["GetDemoOffsetPos"], "PouchActor": pouch_actor} if grant else {}
    pack[pouch] = byml.write(
        {"$parent": "Work/" + pouch_parent.replace(".bgyml", ".gyml"), **granted, **(pouch_fields or {})}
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


BUNDLE_ACTOR = "BundleActor"
SMALL_BAG = "SmallBagActor"
OVERRIDABLE = (tokens.GRANT_KEY,)
"""The pouch fields naming an actor whose overridden values the closure check leaves out (W56): the grant."""
BUNDLE_OVERRIDABLE = (tokens.GRANT_KEY, BUNDLE_ACTOR, SMALL_BAG)
"""With ``bundle = "keep"`` (plan 12.2) also the bundle's own actor and its bag: ``Obj_Rupee_Red``'s pouch member
writes ``SmallBagActor`` empty over ``RupeeDefault``'s ``Item_Wallet_Small`` (read from the 1.1.1 dump, plan task 12
research), so the wallet is named by no effective field."""


def _overridden(
    sources: actor_packs.Sources, components: Mapping[str, str], keys: Sequence[str] = OVERRIDABLE
) -> dict[str, dict[str, object]]:
    """Pouch member -> the fields of ``keys`` it writes that a member nearer the actor in its pouch chain (``$parent``
    walk from the actor's own pouch member) writes again, so they are never the actor's (W56): an inherited grant, as
    ``Obj_Armor_Zora``'s pouch member inherits ``Obj_Armor_Goron``'s, which names ``Armor_Adult_Goron``. The effective
    value (the nearest one) is not listed; neither is a member past the chain."""
    out: dict[str, dict[str, object]] = {}
    written, seen = set(), set()
    name = reference(components.get("PouchContentRef"))
    while name and name not in seen and (data := actor_packs.find(sources, name)) is not None:
        seen.add(name)
        node = byml.read(data)
        if shadowed := {key: node[key] for key in keys if key in node and key in written}:
            out[name] = shadowed
        written.update(key for key in keys if key in node)
        name = reference(node.get("$parent"))
    return out


def _overridden_grants(sources: actor_packs.Sources, components: Mapping[str, str]) -> dict[str, object]:
    """Pouch member -> the ``PouchActor`` it names that a member nearer the actor in its pouch chain names again
    (:func:`_overridden` of the grant alone, W56)."""
    return {name: fields[tokens.GRANT_KEY] for name, fields in _overridden(sources, components).items()}


def _named_actors(
    members: Mapping[str, bytes], actor: str, overridden: Mapping[str, Mapping[str, object]]
) -> frozenset[str]:
    """The other actors ``actor``'s pack closure names (``actor_packs.Closure.actors``) with the overridden fields of
    its pouch chain (:func:`_overridden`) left out: only those fields, every other reference of those members and of
    the rest of the pack still counts (W56)."""
    view = dict(members)
    for name, fields in overridden.items():
        if name not in members:  # a resident the closure does not walk
            continue
        node = byml.read(members[name])
        for key in fields:
            del node[key]
        view[name] = byml.write(node)
    return actor_packs.closure([view], actor).actors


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


def pickup_pack(
    actor: str,
    *,
    arrow: bytes,
    item_pack: bytes,
    source: str | None = None,
    contract: Contract = PLAIN,
    catch_donor: bytes | None = None,
) -> NewFile:
    """The generated pickup of ``actor`` for ``contract`` (its location type's, plan 23.6) from ``Obj_Arrow_Fire``'s
    pack (``arrow``) and the item's pack (``item_pack``: its native pack, or the song pack as the song step writes it),
    both decompressed, built with the item's declared options. For a native item (W53) ``item_pack`` is its own floor
    actor's pack and the pickup is its variant (``pickup_table.variant_name``). The contract decides only these,
    whatever the item: ``touch`` adds :data:`TOUCH_FIELDS` (a ``repeat_get = false`` bundle's without
    :data:`REPEAT_GET`, :func:`pouch_fields_for`) to the pickup's own pouch member and a sender and Catch
    client of its own with the game rupee's check list, read from ``catch_donor`` (:data:`CATCH_DONOR`'s pack,
    decompressed; required for touch, unread otherwise; probe WP27 T3), a button contract writes ``DefaultAutoGet``
    false there where the item's pouch chain sets it (run WP20, row N4), no ``fetch`` empties its ``LiftableRef``;
    everything else is the same for every contract. Raises :class:`PatchError` when a touch pickup has no
    ``catch_donor`` or it or the arrow lacks what the sender needs (:func:`catch_client`), when the item's
    ActorParam lacks what the pickup shows or grants, its own animation set is not the arrow body's, its pouch is not a
    single canonical grant of the item (with the Large get where its options require it), the pack's closure names a
    reference neither pack resolves or another actor than the grant (a ``PouchActor`` that a nearer member of its pouch
    chain overrides is not counted, W56), the built pack does not carry ``contract``, or,
    for a native item, its own actor does not carry the contract the table uses it for (:func:`native_check`) or
    already serves ``contract``."""
    choice = options(actor)
    if not contract.pickup:
        raise PatchError(f"{actor}: the {contract} contract has no world pickup")
    pickup = pickup_name(actor, contract)
    donor, members = sarc.read(arrow), sarc.read(item_pack)
    if actor_member(actor) not in members:
        raise PatchError(f"{actor}: the pack has no {actor_member(actor)}")
    found = entry(actor)
    if not found.generated:
        own_contract = native_check(found, members)
        if contract == own_contract:
            raise PatchError(
                f"{actor}: the game's own actor serves the {contract} contract (native_at {list(found.native_at)}); "
                "no variant is built for it"
            )
    native = actor_packs.closure([members], actor)
    own_animation = choice.animation == "native"
    for key in NATIVE_ANIMATION_REFS if own_animation else SHOWN_REFS:
        if not reference(native.components.get(key)):
            raise PatchError(f"{actor}: its ActorParam has no {key}")
    name = tokens.canonical(native.components) or actor
    if choice.identity == "own" and name != actor:
        raise PatchError(f"{actor}: its ActorName is {name!r}, not its own")
    if choice.identity != "own" and name == actor:
        raise PatchError(
            f'{actor}: its ActorName is its own; identity = "{choice.identity}" is for an item named for another'
        )
    # "named" (plan task 15, the Goron Bracelet): named for another actor, its pouch grants the item itself.
    granted = actor if choice.identity == "named" else name
    grant = actor_path(granted)
    effective = _pouch([members], native.components)
    keep = choice.bundle == pickup_table.KEEP
    if effective.get(tokens.BUNDLE_KEY) and not keep:
        raise PatchError(f"{actor}: a bundle, whose grant a world pickup would change")
    if keep:  # plan 12.2: the bundle's own grant (BundleActor x BundleActorNum) is the pickup's, unchanged
        bundled = reference(effective.get(BUNDLE_ACTOR))
        if not effective.get(tokens.BUNDLE_KEY) or not bundled:
            raise PatchError(
                f'{actor}: bundle = "keep", but its pouch is no bundle ({tokens.BUNDLE_KEY} '
                f"{effective.get(tokens.BUNDLE_KEY)!r}, {BUNDLE_ACTOR} {effective.get(BUNDLE_ACTOR)!r})"
            )
        if effective.get(tokens.GRANT_KEY):
            raise PatchError(f"{actor}: a bundle whose pouch names {effective[tokens.GRANT_KEY]!r}; none is kept")
    elif choice.identity == "named" and effective.get(tokens.GRANT_KEY) != grant:
        raise PatchError(
            f'{actor}: its pouch grants {effective.get(tokens.GRANT_KEY)!r}, not the item itself (identity = "named")'
        )
    elif effective.get(tokens.GRANT_KEY, grant) != grant:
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
    touch = contract.collect == TOUCH
    touch_fields, bundle_fields = pouch_fields_for(choice, touch=touch)
    catch = None
    if touch:  # W49: the location type's touch, on the pickup's own pouch member (run WP19, row P1)
        pouch_fields = {**(pouch_fields or {}), **touch_fields}
        if catch_donor is None:
            raise PatchError(f"{pickup}: a touch pickup needs {CATCH_DONOR}'s pack for its Catch client (WP27 T3)")
        catch = catch_client(catch_donor)
    elif effective.get(AUTO_GET):  # the button over a chain that sets it (the shields, the tunics): run WP20, row N4
        pouch_fields = {**(pouch_fields or {}), AUTO_GET: False}
    if keep:  # W63: the get plays at a full container too, and the source is used up (W66: once, with repeat_get false)
        pouch_fields = {**(pouch_fields or {}), **bundle_fields}
    progressive = found.grant == pickup_table.PROGRESSIVE_GRANT
    if progressive:  # W26: every copy is a new item, whatever the first tier's own chain says
        pouch_fields = {**(pouch_fields or {}), **PROGRESSIVE_FIELDS}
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
        fetch=contract.fetch,
        catch=catch,
        grant=not keep,
        grant_actor=granted,
    )
    built = sarc.read(file.data)
    packed = actor_packs.closure([built], pickup)
    same_set = own_animation and choice.animation_set == "same"
    if same_set and packed.components.get("ASRef") != native.components["ASRef"]:
        raise PatchError(
            f"{actor}: its animation set {native.components['ASRef']!r} is not the arrow body's "
            f"{packed.components.get('ASRef')!r}, whose floor spin plays its animations"
        )
    if packed.components.get(TABLE_KEY) != "?" + table_member(pickup):
        raise PatchError(f"{pickup}: its {TABLE_KEY} is {packed.components.get(TABLE_KEY)!r}, not its own table")
    name_ref = reference(packed.components["ActorNameRef"])
    if missing := sorted(packed.external - _body(donor).external - native.external - {name_ref}):
        raise PatchError(f"{pickup}: {missing} resolve in neither its pack nor the residents its sources use")
    overridden = _overridden([built], packed.components, BUNDLE_OVERRIDABLE if keep else OVERRIDABLE)
    named = _named_actors(built, pickup, overridden) if overridden else packed.actors
    if keep:  # its own name (ConnectionActor) and the bundled actor, nothing else
        allowed = {actor_member(name), reference(effective[BUNDLE_ACTOR])}
        if not named <= allowed:
            raise PatchError(
                f"{pickup}: names the actors {sorted(named)}, not only {name} and the bundled "
                f"{effective[BUNDLE_ACTOR]!r} (overridden in its pouch chain, not counted: {overridden})"
            )
    elif named != {actor_member(granted)}:
        raise PatchError(
            f"{pickup}: names the actors {sorted(named)}, not only its grant {granted} (overridden in its pouch "
            f"chain, not counted: {overridden})"
        )
    own = _pouch([built], packed.components)
    if keep:
        _check_kept_bundle(pickup, own, effective, get_type, bundle_fields)
    elif tokens.pouch_grant(own, packed.components) != grant or not byml.same(own.get("GetType"), get_type):
        raise PatchError(f"{pickup}: its pouch does not grant {granted} with the get {get_type!r}: {own!r}")
    if progressive and (missing := {k: own.get(k) for k, v in PROGRESSIVE_FIELDS.items() if own.get(k) != v}):
        raise PatchError(f"{pickup}: a progressive copy's pouch lacks the fields {PROGRESSIVE_FIELDS}: {missing}")
    if collection(built, pickup) != contract:
        raise PatchError(
            f"{pickup}: its pack does not carry the {contract} contract: {collection(built, pickup)} "
            f"({AUTO_GET} {own.get(AUTO_GET)!r}, {LIFT_KEY} {packed.components.get(LIFT_KEY)!r})"
        )
    if touch and (missing := {k: own.get(k) for k, v in touch_fields.items() if own.get(k) != v}):
        raise PatchError(f"{pickup}: its touch pouch lacks the fields {touch_fields}: {missing}")
    sender = sender_member(pickup)
    if touch and (
        packed.components.get(SENDER_KEY) != actor_packs.component_ref(sender)
        or not {sender, client_member(pickup)} <= set(packed.members)
    ):
        raise PatchError(f"{pickup}: its {SENDER_KEY} is {packed.components.get(SENDER_KEY)!r}, not its own {sender}")
    return file


def _check_kept_bundle(pickup: str, own: Mapping, native: Mapping, get_type, fields: Mapping[str, bool]) -> None:
    """A ``bundle = "keep"`` pickup's effective pouch (``own``) against the native bundle's (``native``): no
    ``PouchActor``, the get ``get_type`` (its options'), its W63 ``fields`` true (:func:`pouch_fields_for`), and every
    other field (``IsBundle``, ``BundleActor``, ``BundleActorNum``, the bags; the GetType too unless its options change
    it) the native bundle's (plan 12.2: its grant is unchanged): it may differ only in the contract's ``DefaultAutoGet``
    and ``fields``. Its get is its builder's ``pouch_get_type`` (W65: ``inherited``, the native bundle's own). Without
    :data:`REPEAT_GET` in ``fields`` (``repeat_get = false``, W66 proposal) that field is the native bundle's and not
    true: the get plays once."""
    if tokens.GRANT_KEY in own:
        raise PatchError(f"{pickup}: a kept bundle's pouch names {own[tokens.GRANT_KEY]!r}; it names none")
    if not byml.same(own.get("GetType"), get_type):
        raise PatchError(f"{pickup}: its pouch get is {own.get('GetType')!r}, not {get_type!r}")
    if missing := {key: own.get(key) for key, value in fields.items() if own.get(key) != value}:
        raise PatchError(f"{pickup}: its bundle pouch lacks the fields {dict(fields)} (W63): {missing}")
    if REPEAT_GET not in fields and own.get(REPEAT_GET) is True:
        raise PatchError(
            f"{pickup}: repeat_get = false (W66), but its pouch chain sets {REPEAT_GET} true: {own!r}, the native "
            f"{native!r}"
        )
    free = (AUTO_GET, *fields, *(() if byml.same(native.get("GetType"), get_type) else ("GetType",)))
    mine = {key: value for key, value in own.items() if key not in free}
    theirs = {key: value for key, value in native.items() if key not in free}
    if mine != theirs:
        changed = sorted(key for key in {*mine, *theirs} if mine.get(key) != theirs.get(key))
        raise PatchError(f"{pickup}: its pouch changes the bundle's {changed}: {own!r}, the native {native!r}")


def collection(members: Mapping[str, bytes], actor: str) -> Contract:
    """The contract an actor's pack carries (plan 23.5), a generated pickup's or the game's own floor actor's: touch
    when its pouch chain sets ``DefaultAutoGet`` (the field that names the automatic get; a generated touch pickup
    also carries the other of :data:`TOUCH_FIELDS`), else the button; fetchable unless its
    ActorParam's ``LiftableRef`` is the empty reference (the game's heart piece and heart container)."""
    packed = actor_packs.closure([members], actor)
    own = _pouch([members], packed.components)
    fetch = packed.components.get(LIFT_KEY) != NO_LIFT
    return Contract(TOUCH if own.get(AUTO_GET) else pickup_table.BUTTON, fetch)


def native_check(found: ItemEntry, members: Mapping[str, bytes]) -> Contract:
    """The contract the game's own floor actor of the native item ``found`` carries, read from its pack ``members``
    (:func:`collection`), which must be the contract of the location types where the table places that actor
    (``native_at``, W50); :class:`PatchError` with the read values otherwise."""
    expected = pickup_table.table().native_contract(found)
    own = collection(members, found.world_actor)
    if own != expected:
        packed = actor_packs.closure([members], found.world_actor)
        pouch = _pouch([members], packed.components)
        raise PatchError(
            f"{found.world_actor}: the game's own actor carries {own} ({AUTO_GET} {pouch.get(AUTO_GET)!r}, "
            f"{LIFT_KEY} {packed.components.get(LIFT_KEY)!r}), but the table places it at {list(found.native_at)}, "
            f"which collect {expected}"
        )
    return own


def pouch_get_type(members: Mapping[str, bytes], actor: str):
    """The GetType an actor's pouch chain writes in ``members`` (its own pack), or None: the engine's default."""
    return _pouch([members], actor_packs.closure([members], actor).components).get("GetType")


# ---------------------------------------------------------------------------------------------------------------
# The rows


def actor_info_rows(
    rows: Mapping[str, dict],
    actors: Iterable[str],
    *,
    packs: Mapping[str, Mapping[str, bytes]] | None = None,
    contracts: Contracts | None = None,
) -> list[dict]:
    """Each pickup's ``ActorInfo`` row from ``rows`` (a table earlier steps may have changed): ``Obj_Arrow_Fire``'s
    without its SLink user, with the shown model's fields (``getitem.model_actor``: a song shows its ocarina), the
    item's ``ActorName``, its animations (its own row's, or the code-built AnimationParam's) and the glow user; heaps
    the arrow's, or with ``heaps = "summed"`` ``InstanceHeapSize`` both natives' summed and
    ``PreActorRenderInfoHeapSize`` the larger (an upper reservation, not a measured minimum). One row per pickup of
    ``contracts`` (default: each actor's :data:`PLAIN` one), the same but for its name. With ``packs`` (actor -> the
    members of its :func:`pickup_pack` of every contract built) each row must agree with its pack
    (``tokens._check_display_row``)."""
    pickups = _pickups(actors, contracts)
    actors = _actors(actors)
    shown = {actor: getitem.model_actor(actor) for actor in actors}
    _need(rows, ACTOR_INFO, PICKUP_DONOR, *dict.fromkeys([*actors, *shown.values()]))
    arrow = rows[PICKUP_DONOR]
    new = []
    for actor, contract in pickups:
        choice, pickup = options(actor), pickup_name(actor, contract)
        summed, own_animation = choice.heaps == "summed", choice.animation == "native"
        heaps = (HEAP, RENDER_HEAP) if summed else ()
        named = ("ActorName",) if choice.identity != "own" else ()  # "canonical", "named": named for another actor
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
    data: bytes,
    actors: Iterable[str],
    *,
    packs: Mapping[str, Mapping[str, bytes]] | None = None,
    contracts: Contracts | None = None,
) -> bytes:
    """Insert :func:`actor_info_rows` by name. Works on a table earlier steps changed; every other row is unchanged."""
    document, rows = _rows(data, ACTOR_INFO)
    return _insert(document, ACTOR_INFO, actor_info_rows(rows, actors, packs=packs, contracts=contracts))


def patch_game_actor_info(data: bytes, actors: Iterable[str], *, contracts: Contracts | None = None) -> bytes:
    """Insert ``Obj_Arrow_Fire``'s row (world behaviour), renamed, for each pickup (of each of ``contracts``)."""
    document, rows = _rows(data, GAME_ACTOR_INFO)
    _need(rows, GAME_ACTOR_INFO, PICKUP_DONOR)
    new = []
    for actor, contract in _pickups(actors, contracts):
        row = {**copy.deepcopy(rows[PICKUP_DONOR]), "__RowId": pickup_name(actor, contract)}
        if options(actor).model_variation == "native":
            _need(rows, GAME_ACTOR_INFO, actor)
            row.pop(GAME_MODEL_VARIATION, None)
            if GAME_MODEL_VARIATION in rows[actor]:
                row[GAME_MODEL_VARIATION] = copy.deepcopy(rows[actor][GAME_MODEL_VARIATION])
        new.append(row)
    return _insert(document, GAME_ACTOR_INFO, new)


def patch_pouch_actor_info(
    data: bytes,
    actors: Iterable[str],
    *,
    packs: Mapping[str, Mapping[str, bytes]] | None = None,
    contracts: Contracts | None = None,
) -> bytes:
    """Insert each item's own row, renamed for each pickup (of each of ``contracts``), without its options'
    ``pouch_row_dropped`` fields; ``PouchGetType`` is the native item's, which ``large_get`` items must have as Large,
    or Large with ``pouch_get_type = "large"`` (W34). With ``packs`` (actor -> its pickup packs' members) a GetType the
    pickup's pouch chain writes must be that PouchGetType. Every native row is unchanged."""
    document, rows = _rows(data, POUCH_ACTOR_INFO)
    pickups = _pickups(actors, contracts)
    _need(rows, POUCH_ACTOR_INFO, *_actors(actors))
    new = []
    for actor, contract in pickups:
        choice, pickup, native = options(actor), pickup_name(actor, contract), rows[actor]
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
    writer's ``extra_changes``, ``new_files`` (the packs, one per pickup and contract) for its ``new_files``,
    ``receipt``: whether an item's options ask for the ocarina receipt (``ocarina_pickup.receipt_changes``, composed by
    ``make_seed``), and ``members``: grant actor -> the members of all its pickup packs (the rows' check input)."""

    changes: FileChanges
    new_files: Mapping[str, NewFile]
    receipt: bool = False
    members: Mapping[str, Mapping[str, bytes]] = dataclass_field(default_factory=dict)


def _uses(actors: Sequence[str], **wanted) -> bool:
    return any(all(getattr(options(actor), key) == value for key, value in wanted.items()) for actor in actors)


def native_inputs(actors: Iterable[str], *, made: Iterable[str] = (), touch: bool = False) -> tuple[str, ...]:
    """Every romfs file :func:`build` and its transforms read for ``actors``, the dictionaries' pack included; with
    ``touch`` (a touch pickup is built) also :data:`CATCH_DONOR`'s pack, whose Catch client it reads. The model and
    animation files the copied members name are not read (the game loads them from its own romfs)."""
    actors, made = _actors(actors), set(made)
    return (
        zsdic.PACK_PATH,
        ACTOR_INFO,
        GAME_ACTOR_INFO,
        POUCH_ACTOR_INFO,
        *((songs.ELINK, songs.STATIC) if _uses(actors, glow="light") else ()),
        getitem.pack_path(PICKUP_DONOR),
        *((getitem.pack_path(CATCH_DONOR),) if touch else ()),
        *((getitem.pack_path(songs.EFFECT_DONOR),) if _uses(actors, pack="song_get_effects") else ()),
        *(getitem.pack_path(actor) for actor in actors if actor not in made),
    )


def build(
    romfs: str | Path,
    actors: Iterable[str],
    *,
    with_static: bool = True,
    item_packs: Mapping[str, bytes] | None = None,
    contracts: Contracts | None = None,
) -> Delivery:
    """The pickups of ``actors`` (grant actors of generated table items), one per contract of ``contracts`` (grant
    actor -> its contracts, :func:`seed_contracts`: the contracts of the location types the seed shuffles; default:
    each actor's :data:`PLAIN` one): each pack as a new file, the three table changes, and for a light glow the ELink
    table and ``static``'s light clone (unless ``with_static`` is false because another step of the seed adds it). An
    item's pickups differ only in their contract's fields (:func:`pickup_pack`) and share one glow user. ``item_packs``
    holds the decompressed pack of each actor the seed itself makes (the custom items, ``patch.custom_items``); their
    table rows must be added before this delivery's changes run. Raises :class:`PatchError` for no actor, a native or
    unknown one, a missing native input, or a pack the dump already has."""
    romfs, actors = Path(romfs), _actors(actors)
    item_packs = dict(item_packs or {})
    if not actors:
        raise PatchError("no world pickup to build")
    if stray := sorted(set(item_packs) - set(actors)):
        raise PatchError(f"packs given for {stray}, which are not built")
    pickups = _pickups(actors, contracts)
    contracts = {actor: tuple(c for a, c in pickups if a == actor) for actor in actors}
    touch = any(contract.collect == TOUCH for _, contract in pickups)
    for path in native_inputs(actors, made=item_packs, touch=touch):
        if not (romfs / path).is_file():
            raise PatchError(f"the dump has no {path}, which the world pickups read")
    for actor, contract in pickups:
        if (romfs / getitem.pack_path(pickup_name(actor, contract))).exists():
            raise PatchError(f"the dump already has {getitem.pack_path(pickup_name(actor, contract))}")
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)

    def read(path: str) -> bytes:
        return dictionaries.decompress(path, (romfs / path).read_bytes())

    arrow = read(getitem.pack_path(PICKUP_DONOR))
    catch = read(getitem.pack_path(CATCH_DONOR)) if touch else None
    heart = read(getitem.pack_path(songs.EFFECT_DONOR)) if _uses(actors, pack="song_get_effects") else b""

    def item_pack(actor: str) -> bytes:
        if actor in item_packs:
            return item_packs[actor]
        data = read(getitem.pack_path(actor))
        if options(actor).pack == "song_get_effects":
            data = songs.patch_song_pack(data, song=actor, effect_donor=heart)
        return data

    sources = {actor: item_pack(actor) for actor in actors}
    files = {
        (actor, contract): pickup_pack(
            actor,
            arrow=arrow,
            item_pack=sources[actor],
            source=getitem.model_actor(actor) if actor in item_packs else None,
            contract=contract,
            catch_donor=catch,
        )
        for actor, contract in pickups
    }
    packs: dict[str, dict[str, bytes]] = {actor: {} for actor in actors}
    for (actor, _), file in files.items():
        for name, data in sarc.read(file.data).items():
            if packs[actor].setdefault(name, data) != data:
                raise PatchError(f"{actor}: its pickups hold {name} with different bytes")
    changes: dict = {
        ACTOR_INFO: partial(patch_actor_info, actors=actors, packs=packs, contracts=contracts),
        GAME_ACTOR_INFO: partial(patch_game_actor_info, actors=actors, contracts=contracts),
        POUCH_ACTOR_INFO: partial(patch_pouch_actor_info, actors=actors, packs=packs, contracts=contracts),
    }
    if _uses(actors, glow="light"):
        try:
            effects = songs.load_effects()
        except songs.SongEffectsError as error:
            raise PatchError(f"{songs.EFFECTS_TOML.name}: {error}") from error
        changes[songs.ELINK] = partial(patch_elink, actors=actors, effects=effects)
        if with_static:
            changes[songs.STATIC] = partial(songs.patch_static, effects=effects)
    new_files = {getitem.pack_path(pickup_name(*pickup)): files[pickup] for pickup in pickups}
    return Delivery(changes, new_files, receipt=_uses(actors, receipt=True), members=packs)
