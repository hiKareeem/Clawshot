"""Saved one-time scrub rewards and the Scrub Business Seed's summoned shop.

Keep the Banc offer selectors: the common flow dispatches known names, not arbitrary
items. Rewrite every grant of a logical check, including both capacity tiers, and
its explicit selection identity. When native gates hide every repeat offer, finish
before opening the shop UI. Puzzle, cancel/shortfall paths, ordinary menus and
success-only saved flags stay native. Placed repeat vendors keep their own prices.
A shield reward also removes the shared get's equipment prerequisite (``patch.scrub_shields``).
"""

import tomllib
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from functools import partial
from typing import Any

from clawshot.formats import evfl
from clawshot.generate import Settings, prepare
from clawshot.generate import tokens as token_policy
from clawshot.patch import items as item_actors
from clawshot.patch import pickup_table, scrub_shields
from clawshot.patch.plan import PatchError
from clawshot.patch.shops import SHOPS_TOML
from clawshot.patch.write import FileChanges
from clawshot.settings import CATALOG

FLOW = "Enemy_Scrub_Business_Common"
PATH = f"Event/EventFlow/{FLOW}.bfevfl.zs"
SUMMONED_FLOW = "Enemy_Scrub_Business_Seed"
SUMMONED_PATH = f"Event/EventFlow/{SUMMONED_FLOW}.bfevfl.zs"
SHUFFLE = "Scrub"
CAPACITIES = ("Deku Stick Capacity", "Deku Nut Capacity")

# Both heart-piece sellers share a native message. Seed offers need separate labels.
OFFER_LABELS = {
    "HF Deku Scrub Grotto": "Clawshot_Scrub_HF",
    "DMC Deku Scrub": "Clawshot_Scrub_DMC",
    "LW Deku Scrub Near Bridge": "Clawshot_Scrub_Stick",
    "LW Deku Scrub Grotto Front": "Clawshot_Scrub_Nut",
}
OFFER_FILE = "EventFlowMsg/Enemy_Event"
NATIVE_OFFERS = {
    "HF Deku Scrub Grotto": "Enemy_Scrub_Business_Heart_01",
    "DMC Deku Scrub": "Enemy_Scrub_Business_Heart_01",
    "LW Deku Scrub Near Bridge": "Enemy_Scrub_Business_DekuStickPouch_01",
    "LW Deku Scrub Grotto Front": "Enemy_Scrub_Business_DekuNutsPouch_01",
}


@dataclass(frozen=True)
class Sale:
    ids: tuple[int, ...]
    flag: str
    price: int
    grants: tuple[tuple[str, str], ...]
    selection: str | None = None


SALES = {
    "HF Deku Scrub Grotto": Sale(
        (1888007325063123154, 10364468093017215295),
        "HyruleField_Enemy_Scrub_Business_HeartPiece_01",
        100,
        (("Event645", "Obj_Heart_Piece"),),
        "Event653",
    ),
    "DMC Deku Scrub": Sale(
        (2518138296199711695,),
        "DeathMountain_Enemy_Scrub_Business_HeartPiece_01",
        100,
        (("Event293", "Obj_Heart_Piece"),),
        "Event144",
    ),
    "LW Deku Scrub Near Bridge": Sale(
        (182031956235860994, 7488448334396031424, 5406759280757349546, 11192313919554167152),
        "LostWood_Enemy_Scrub_Business_DekuStickPouch_01",
        40,
        (
            ("Event317", "Item_StickBag_Large"),
            ("Event322", "Item_StickBag_Medium"),
            ("Event555", "Item_StickBag_Medium"),
        ),
    ),
    "LW Deku Scrub Grotto Front": Sale(
        (4328741615941752705, 5764461665617243979),
        "Lostwood_Enemy_Scrub_Business_DekuNutsPouch_01",
        40,
        (("Event318", "Item_NutBag_Large"), ("Event326", "Item_NutBag_Medium")),
    ),
}


# The summoned shop's Variable entry dispatches the four menu slots to these calls.
# Placed vendors call the same Common helpers from a different file, with their own fees.
SUMMONED_OFFERS = {
    "Event83": ("Item_BombBundle_Small", 35),
    "Event100": ("Shop_DekuStickBundle_Medium", 40),
    "Event104": ("Shop_DekuNutBundle_01", 20),
    "Event105": ("Shop_DekuSeedBundle_02", 15),
    "Event106": ("Shop_ArrowBundle_01", 20),
    "Event107": ("Shop_BombchuBundle_01", 100),
    "Event108": ("Shop_Weapon_Shield_Deku", 40),
    "Event109": ("Item_Bottle_RedPotion", 30),
    "Event110": ("Item_Bottle_GreenPotion", 30),
    "Event59": ("Item_Bottle_Bug", 30),
    "Event80": ("Shop_MagicJar_Small", 10),
    "Event66": ("Shop_Heart", 10),
    "Event74": ("Shop_Heart_Bundle", 20),
}


def _summoned_fee(data: bytes, *, price: int) -> bytes:
    """Common uses this single argument for the localized quote, funds check and debit."""
    document = evfl.read(data)
    fc = document.flowchart
    if fc is None or fc.name != SUMMONED_FLOW:
        raise PatchError(f"{SUMMONED_PATH}: expected {SUMMONED_FLOW} flowchart")
    entries = [entry for entry in fc.entry_points if entry.name == "Variable"]
    if len(entries) != 1:
        raise PatchError(f"{SUMMONED_FLOW}: expected one Variable dispatch, found {len(entries)}")
    remaining = SUMMONED_OFFERS.copy()
    seller = evfl.ActorIdentifier(SUMMONED_FLOW, "seed")
    for index in entries[0].sub_flow_events:
        event = fc.events[index]
        expected = remaining.pop(event.name, None)
        if not expected or not isinstance(event, evfl.SubFlowEvent):
            raise PatchError(f"{SUMMONED_FLOW}: unexpected offer {event!r}")
        actor, native = expected
        bottle = actor.startswith("Item_Bottle_")
        helper = "Bottle" if bottle else "Consume"
        params = event.params or {}
        if not (
            event.flowchart == FLOW
            and event.entry_point == f"SimpleShopSub_Scrub_Business_Seed_{helper}"
            and params.get("Enemy_Scrub_Business") == seller
            and params.get("DisplayActor" if bottle else "Actor") == actor
            and params.get("Price") == native
        ):
            raise PatchError(f"{SUMMONED_FLOW}/{event.name}: stale offer {event!r}")
        params["Price"] = price
    if remaining:
        raise PatchError(f"{SUMMONED_FLOW}: missing offers {sorted(remaining)}")
    written = evfl.write(document)
    if evfl.read(written) != document:
        raise PatchError(f"{SUMMONED_PATH}: changed flow does not read back")
    return written


def patch_flowchart(
    fc: evfl.Flowchart, placements: Mapping[str, str], *, prices: Mapping[str, int] | None = None
) -> None:
    """Validate before mutation; guard empty menus and preserve purchase/flag gates."""
    if fc.name != FLOW or set(placements) - SALES.keys():
        raise PatchError(f"{FLOW}: invalid flow or unsupported scrub checks {sorted(placements)}")
    prices = dict(prices or {})
    if prices.keys() - placements.keys() or any(type(p) is not int or not 0 <= p <= 1000 for p in prices.values()):
        raise PatchError(f"{FLOW}: invalid fixed scrub prices {prices!r}")
    edits = []
    for check, item in placements.items():
        if not isinstance(item, str) or not item:
            raise PatchError(f"{check}: empty or invalid reward")
        sale = SALES[check]
        for name, old in sale.grants:
            found = [e for e in fc.events if e.name == name]
            if len(found) != 1:
                raise PatchError(f"{FLOW}/{name}: expected one grant, found {len(found)}")
            event = found[0]
            if not (
                isinstance(event, evfl.SubFlowEvent)
                and event.flowchart in ("", FLOW)
                and event.entry_point == "SimpleShopSub_Scrub_Business_OneTime"
                and (event.params or {}).get("ActorName") == old
                and event.params.get("Price") == sale.price
            ):
                raise PatchError(f"{FLOW}/{name}: stale sale {event!r}")
            edits.append((event.params, "ActorName", item))
            if check in prices:
                edits.append((event.params, "Price", prices[check]))
        if sale.selection:
            found = [e for e in fc.events if e.name == sale.selection]
            if len(found) != 1:
                raise PatchError(f"{FLOW}/{sale.selection}: expected one selection event")
            event = found[0]
            if not (
                isinstance(event, evfl.ActionEvent)
                and fc.actors[event.actor].name == "GameDataActor"
                and fc.actors[event.actor].actions[event.action] == "EventTriggerSetGameDataString64"
                and (event.params or {}).get("GameDataName") == "Shop_SelectItemName"
                and event.params.get("Value") == "Obj_Heart_Piece"
            ):
                raise PatchError(f"{FLOW}/{sale.selection}: stale selection {event!r}")
            edits.append((event.params, "Value", item))
    # Both repeat-vendor initializers finish their native offer filtering here,
    # before Event119 opens the shop UI. A degenerate Leave-only menu can strand
    # the dialog (#26); reuse the native no-goods goodbye instead. Do not alter
    # the normal initial/return menus or the purchase/cancel cleanup.
    index = {event.name: i for i, event in enumerate(fc.events)}
    required = ("Event192", "Event334", "Event119", "Event395", "Event140")
    if any(sum(event.name == name for event in fc.events) != 1 for name in required):
        raise PatchError(f"{FLOW}: missing or duplicate empty-offer guard anchors")
    incoming = [fc.events[index[name]] for name in required[:2]]
    target, goodbye, finish = (fc.events[index[name]] for name in required[2:])
    if not all(
        isinstance(event, evfl.SubFlowEvent)
        and event.flowchart in ("", FLOW)
        and event.entry_point == "Unopened_Check"
        and event.next == index["Event119"]
        and (event.params or {}).get("GameData_Item") == "Scrub_Business_TempItemName_02"
        and event.params.get("GameDate_Unopend") == "Enemy_Scrub_Business_Unopened03"
        for event in incoming
    ):
        raise PatchError(f"{FLOW}: stale offer-filter completion {incoming!r}")
    if not (
        isinstance(target, evfl.ActionEvent)
        and fc.actors[target.actor].name == "UISystemActor"
        and fc.actors[target.actor].actions[target.action] == "EventTriggerSetDisplayHeartGauge"
        and (target.params or {}).get("IsDisplayHeartGauge") is True
        and isinstance(goodbye, evfl.ActionEvent)
        and fc.actors[goodbye.actor].name == "Enemy_Scrub_Business"
        and fc.actors[goodbye.actor].actions[goodbye.action] == "EventTalk"
        and (goodbye.params or {}).get("IsCloseDialog") is True
        and goodbye.params.get("ChoiceNumber") == 0
        and goodbye.params.get("MessageId") == "EventFlowMsg/Enemy_Event:Enemy_Scrub_Business_Common_018"
        and goodbye.next == index["Event140"]
        and isinstance(finish, evfl.ActionEvent)
        and fc.actors[finish.actor].name == "Enemy_Scrub_Business"
        and fc.actors[finish.actor].actions[finish.action] == "EventScrubBusinessOnIsFinishDoEvent"
        and finish.next == evfl.NONE
    ):
        raise PatchError(f"{FLOW}: stale no-goods exit {target!r}, {goodbye!r}, {finish!r}")
    actors = [(i, actor) for i, actor in enumerate(fc.actors) if actor.name == "GameDataActor"]
    if len(actors) != 1 or not {"EventQueryIsGameDataBool", "EventQueryIsGameDataString64"}.issubset(
        actors[0][1].queries
    ):
        raise PatchError(f"{FLOW}: missing offer-gate queries")
    actor_id, actor = actors[0]
    start = len(fc.events)
    guards = []
    for slot in range(3):
        unavailable = start + 2 * (slot + 1) if slot < 2 else index["Event395"]
        guards.extend(
            (
                evfl.SwitchEvent(
                    f"ClawshotScrubOfferEmpty{slot}",
                    actor_id,
                    actor.queries.index("EventQueryIsGameDataString64"),
                    [(0, unavailable), (1, start + 2 * slot + 1)],
                    {"GameDataName": f"Scrub_Business_TempItemName_{slot:02}", "Value": "", "Index": -1},
                ),
                evfl.SwitchEvent(
                    f"ClawshotScrubOfferHidden{slot}",
                    actor_id,
                    actor.queries.index("EventQueryIsGameDataBool"),
                    [(0, unavailable), (1, index["Event119"])],
                    {"GameDataName": f"Enemy_Scrub_Business_Unopened{slot + 1:02}", "Index": -1},
                ),
            )
        )
    for params, key, value in edits:
        params[key] = value
    for event in incoming:
        event.next = start
    fc.events.extend(guards)


def changes(placements: Mapping[str, str], *, prices: Mapping[str, int] | None = None) -> FileChanges:
    """One-time rewards plus the no-offers guard, even without Scrub shuffle."""
    if unknown := set(placements) - SALES.keys():
        raise PatchError(f"unsupported scrub checks: {sorted(unknown)}")
    placements = dict(placements)
    prices = dict(prices or {})

    def transform(data: bytes) -> bytes:
        tree = evfl.read(data)
        if tree.flowchart is None:
            raise PatchError(f"{PATH}: no flowchart")
        patch_flowchart(tree.flowchart, placements, prices=prices)
        out = evfl.write(tree)
        if evfl.read(out) != tree:
            raise PatchError(f"{PATH}: changed flow does not read back")
        return out

    if any(actor in scrub_shields.SHIELDS for actor in placements.values()):
        return {PATH: transform, **scrub_shields.changes()}
    return {PATH: transform}


def offer_changes(checks: Sequence[str]) -> FileChanges:
    """Bind only shuffled once-sales to their source-specific static offer text."""
    selected = tuple(checks)
    if not selected:
        return {}
    if unknown := sorted(set(selected) - SALES.keys()):
        raise PatchError(f"unsupported scrub offers: {unknown}")

    def transform(data: bytes) -> bytes:
        document = evfl.read(data)
        fc = document.flowchart
        if fc is None or fc.name != FLOW:
            raise PatchError(f"{FLOW}: no matching offer flowchart")
        events = {event.name: event for event in fc.events}
        edits = []
        for check in selected:
            for name, _ in SALES[check].grants:
                event = events.get(name)
                label = NATIVE_OFFERS[check]
                if name == "Event555":
                    label = "Enemy_Scrub_Business_DekuStickPouch_02"
                native = f"{OFFER_FILE}:{label}"
                if not (
                    isinstance(event, evfl.SubFlowEvent)
                    and event.entry_point == "SimpleShopSub_Scrub_Business_OneTime"
                    and (event.params or {}).get("SellerMessageId") == native
                ):
                    raise PatchError(f"{FLOW}/{name}: stale offer {event!r}")
                edits.append((event.params, f"{OFFER_FILE}:{OFFER_LABELS[check]}"))
        for params, message in edits:
            params["SellerMessageId"] = message
        written = evfl.write(document)
        if evfl.read(written) != document:
            raise PatchError(f"{FLOW}: written offers do not read back")
        return written

    return {PATH: transform}


def sale_prices(settings: Settings) -> dict[str, int]:
    """Each once-sale's price under ``settings.scrub_prices``."""
    return {
        name: settings.scrub_price if settings.scrub_prices == "fixed" else sale.price for name, sale in SALES.items()
    }


def logic_spec(spec: Mapping[str, Any], settings: Settings) -> dict[str, Any]:
    """Scrub shuffle's spec change, dump-free: the once-sales become Scrub checks whose rules add the wallet tier
    their price needs, and repeat/rotating vendors stay vanilla. Shared with the tracker's logic world
    (``clawshot.patch.logic_world``)."""
    locations = {}
    for name, info in spec["locations"].items():
        if name in SALES:
            info = {**info, "type": SHUFFLE}
        elif info.get("type") in ("Scrub", "GrottoScrub") and not info.get("keep_vanilla"):
            info = {**info, "keep_vanilla": "scrub shuffle: repeat/rotating vendor, not a saved one-time family"}
        locations[name] = info
    prices = sale_prices(settings)
    with SHOPS_TOML.open("rb") as stream:
        wallets = tomllib.load(stream)["wallet"]
    regions = []
    for region in spec["regions"]:
        rules = dict(region.get("locations", {}))
        for name in rules:
            if name not in prices:
                continue
            old = rules[name]
            rule = old if isinstance(old, str) else old["rule"]
            source = spec["locations"][name].get("source", "") if isinstance(old, str) else old.get("source", "")
            wallet = next((tier["rule"] for tier in wallets if prices[name] <= tier["capacity"]), "False")
            rules[name] = {
                "rule": f"({rule}) and ({wallet})",
                "source": (
                    f"scrub_prices={settings.scrub_prices}: {prices[name]} rupees; "
                    f"native puzzle/once gate retained; {source}"
                ),
            }
        regions.append({**region, "locations": rules})
    return {
        **spec,
        "regions": regions,
        "locations": locations,
        "settings": {
            **spec.get("settings", {}),
            "scrub_sale_prices": prices,
        },
    }


def seed_setup(spec: Mapping[str, Any], settings: Settings):
    """Four reviewed once-sale families; one pool reward per shared saved flag.

    Public Scrub covers the two translated scrub types without exposing an internal
    alias in the settings string. Capacities use fixed Medium actors (D16).
    Played Medium actors may also use chests, through the actor-specific chest
    verification catalog. Fixed-capacity Token members retain native capacities
    (token_rewards.toml, plans/rounds/r22-lifts.md). A floor type (plan task 12) joins only where the world-pickups
    table admits the capacity there and the seed shuffles it.
    """
    spec = logic_spec(spec, settings)
    prices = sale_prices(settings)
    actors = item_actors.load()
    held = dict(settings.item_location_types)
    for item in CAPACITIES:
        destinations = ("Chest", SHUFFLE) if actors.actor(item) in CATALOG["chest_verified"] else (SHUFFLE,)
        if token_policy.SHUFFLE in settings.shuffle:
            destinations += (token_policy.SHUFFLE,)
        entry = pickup_table.table().items.get(item)
        destinations += tuple(kind for kind in (entry.kinds() if entry else ()) if kind in settings.shuffle)
        held[item] = destinations if item not in held else tuple(t for t in held[item] if t in destinations)
    settings = replace(settings, item_location_types=held)
    _, world = prepare(spec, settings)
    checks = tuple(
        name
        for name, loc in world.locations.items()
        if name in SALES and loc.vanilla is not None and not loc.n64_only and not loc.keep_vanilla
    )

    def step(placements: Mapping[str, str]) -> FileChanges:
        # Even an unchanged capacity placement must normalize both native tier
        # branches to the single fixed item represented in the pool.
        edits = changes(
            {name: actors.actor(placements[name]) for name in checks}, prices={name: prices[name] for name in checks}
        )
        # Only Scrub shuffle installs this step. The summoned shop is not a placement or logic source.
        if settings.scrub_prices == "fixed":
            return {**edits, SUMMONED_PATH: partial(_summoned_fee, price=settings.scrub_price)}
        return edits

    return spec, settings, step
