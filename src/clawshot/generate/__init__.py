"""Seeds: the fill, the beatability search on every seed, and the spoiler log.

    seed = generate(load_spec(), 12345, Settings())
    text = spoiler_json(seed)

Same seed, settings, world data and generator version give the same placements and the same spoiler bytes: the
only randomness is ``random.Random(seed)``, and every list the fill walks is in world-file order.
"""

import json
import random
from collections import Counter
from collections.abc import Mapping
from dataclasses import asdict, dataclass, replace
from importlib.metadata import version
from typing import Any

from clawshot import starting
from clawshot.generate import entrances, trials
from clawshot.generate import hints as stone_hints
from clawshot.generate import names as location_names
from clawshot.generate import start as starting_inventory
from clawshot.generate.fill import (
    FillError,
    Settings,
    allowed,
    check_beatable,
    check_no_traps,
    fill,
    return_guarantee_conflict,
    shuffled_locations,
    validate_trade_pool,
    with_screens,
)
from clawshot.generate.itembar import age_locked_pickups
from clawshot.generate.prepare import prepare, world_spec
from clawshot.generate.progressive import normalize_pool
from clawshot.generate.route import NoChildOpening, opening
from clawshot.world import fairy_prices, merchants
from clawshot.world.model import World

__all__ = [
    "FillError",
    "Seed",
    "Settings",
    "from_placements",
    "generate",
    "play_note",
    "prepare",
    "spoiler",
    "spoiler_json",
    "world_spec",
]

FILL_ATTEMPTS = 10


@dataclass(frozen=True)
class Seed:
    world: World
    seed: int
    settings: Settings
    placements: dict[str, str]
    """Every placed location (shuffled or vanilla) to its item, in world order."""
    shuffled: list[str]
    """The locations whose items were shuffled, in world order."""
    spheres: list[list[str]]
    """The beatability search's spheres: location names collected in each."""
    hints: tuple[stone_hints.Hint, ...] = ()
    """One hint per Gossip Stone (``clawshot.generate.hints``), in world order; none for a world without stones."""


def generate(
    spec: Mapping[str, Any],
    seed: int,
    settings: Settings,
    attempts: int = FILL_ATTEMPTS,
    vanilla: Mapping[str, str] | None = None,
) -> Seed:
    """Build the world for ``settings`` (:func:`prepare`), fill it from ``random.Random(seed)`` and check it can be
    beaten.

    ``vanilla`` gives the remake's own item for locations where it differs from the world's (OoT Randomizer's):
    the pool is then what the remake hands out (``clawshot.patch.remake_vanilla``).

    A failed fill is retried with the same generator (so a retry is as deterministic as the first try), up to
    ``attempts`` times; then :class:`FillError` is raised.
    """
    settings, world = prepare(spec, settings, seed=seed)
    vanilla = dict(vanilla or {})
    validate_trade_pool(settings, vanilla)
    vanilla.update(normalize_pool(world, settings, vanilla))
    vanilla.update(starting_inventory.replace_pool(world, settings, vanilla))
    unknown = sorted(name for name in vanilla if name not in world.locations)
    if unknown:
        raise FillError(f"vanilla items given for locations the world does not have: {unknown}")
    bad = sorted(item for item in vanilla.values() if item not in world.items)
    if bad:
        raise FillError(f"vanilla items the world does not know: {bad}")
    if settings.excluded_locations:
        from clawshot.generate.exclusions import validate_exclusions

        validate_exclusions(world, settings, vanilla)
    if conflict := return_guarantee_conflict(world, settings, vanilla):
        raise FillError(conflict)
    rng = random.Random(seed)
    errors: list[str] = []
    for _ in range(attempts):
        try:
            placements = fill(world, settings, rng, vanilla)
            break
        except FillError as e:
            errors.append(str(e))
    else:
        context = f" with excluded locations {list(settings.excluded_locations)}" if settings.excluded_locations else ""
        raise FillError(f"no beatable fill in {attempts} attempts{context}; last: {errors[-1]}")
    spheres = check_beatable(world, placements)
    out = Seed(world, seed, settings, placements, shuffled_locations(world, settings), spheres)
    return replace(out, hints=stone_hints.choose(out, settings.hints, settings.hint_distribution))


def from_placements(
    spec: Mapping[str, Any],
    seed: int,
    settings: Settings,
    placements: Mapping[str, str],
    vanilla: Mapping[str, str] | None = None,
) -> Seed:
    """A seed whose shuffled locations hold ``placements`` chosen elsewhere (an Archipelago multiworld's fill), the
    other locations their vanilla items, as :func:`generate` would place them.

    ``placements`` must name exactly the shuffled locations, with items the world knows that the location may take
    (``fill.allowed``: palettes, holds, exclusions, own-dungeon items) under the screens :func:`generate` fills with
    (``fill.with_screens``: fixed-tier order, D25 bomb packs, Skulltula ammo containers), set before any assignment
    is checked. This world's own items may sit in other games' worlds, so the screens hold each item as many times as
    the pool :func:`generate` would fill (refused as there when it cannot be built) or the supplied placements give:
    a lower tier or a container placed remotely still counts as obtainable, never as guaranteed first. The placer
    proves the goal/age-return across its whole multiworld. Local evidenced physical-trap checks still run; they
    never assume a remote future item is already held."""
    settings, world = prepare(spec, settings, seed=seed)
    vanilla = dict(vanilla or {})
    validate_trade_pool(settings, vanilla)
    shuffled = shuffled_locations(world, settings)
    shuffled_set = set(shuffled)
    fixed = {
        name: item
        for name, loc in world.locations.items()
        if name not in shuffled_set and loc.n64_only is None and (item := vanilla.get(name, loc.vanilla)) is not None
    }
    if settings.excluded_locations:
        from clawshot.generate.exclusions import validate_fixed

        validate_fixed(world, settings, fixed)
    pool = {**vanilla, **normalize_pool(world, settings, vanilla)}  # the pool generate would fill with
    pool.update(starting_inventory.replace_pool(world, settings, pool))
    own = Counter(pool.get(name, world.locations[name].vanilla) for name in shuffled)
    given = Counter(placements[name] for name in shuffled if placements.get(name) in world.items)
    screened = with_screens(world, shuffled, list((own | given).elements()), fixed)
    problems = [f"not a shuffled location: {name}" for name in sorted(set(placements) - shuffled_set)]
    problems += [f"no item given for {name}" for name in shuffled if name not in placements]
    problems += [
        f"{name}: unknown item {item!r}" if item not in world.items else f"{name}: may not hold {item!r}"
        for name, item in sorted(placements.items())
        if name in shuffled_set and (item not in world.items or not allowed(screened, settings, name, item))
    ]
    if problems:
        raise FillError("placements do not fit this world:\n  " + "\n  ".join(problems))
    out = {
        name: placements[name] if name in shuffled_set else fixed[name]
        for name in world.locations
        if name in shuffled_set or name in fixed
    }
    check_no_traps(world, out)
    return Seed(world, seed, settings, out, shuffled, spheres=[])


def _required_items(seed: Seed, sources: tuple[str, ...], visits: Mapping[str, dict]) -> list[dict[str, Any]]:
    by_item: dict[str, list[str]] = {}
    for source in sources:
        item = visits[source]["item"] if source in visits else seed.placements[source]
        by_item.setdefault(item, []).append(source)
    return [{"item": item, "count": len(names), "sources": names} for item, names in by_item.items()]


PROGRESSIVE_REPLAY_NOTE = (
    "A progressive copy gives the next native tier of its family when it is opened, so its concrete item depends on"
    " collection order. The canonical replay walks this seed's full search spheres in order, fixed native rewards"
    " included, and names the tier each copy gives there. It is one deterministic order: not a play order, not"
    " gameplay proof and not a promise for another route. Before the return gate opens the search keeps child Link's"
    " inventory as an independent prefix, and a player who opens the same chests in another order receives other"
    " tiers."
)


def _progressive_grants(seed: Seed) -> dict[str, dict[str, Any]]:
    """Each location holding a progressive family (``clawshot.progressive.CHAINS``), in world order: the family, its
    native tiers in order, its canonical sphere, the tier the canonical sphere replay gives there and whether that tier
    was already owned (a harmless leftover); those three are null where the search never collects the location.

    The replay walks ``seed.spheres`` in order, each sphere in its world order, with no randomness. Start items and
    fixed rewards (shuffled or native bonuses) record their tier's canonical pouch identity, never a copy; a fixed
    native magic source (``clawshot.progressive.MAGIC_SOURCES``: a spell, the Lens, magic arrows) records its own
    identity, which models its native one-meter floor and is not a Magic Meter ownership claim. Each progressive copy
    takes :func:`clawshot.progressive.next_tier` of what is owned at that point and records the identity of the tier
    it gives; a copy whose tier is already owned (the chain is complete, for example after a native bonus) is a
    leftover. Unshuffled capacity prizes resolve their native Medium/Large choice before recording ownership;
    shuffled fixed assignments do not inherit that native choice."""
    from clawshot.progressive import CHAINS, FAMILY_BY_ITEM, MAGIC_SOURCES, TIERED_GIFTS, next_tier

    families = {name: item for name, item in seed.placements.items() if item in CHAINS}
    if not families:
        return {}
    fixed = {tier.item: tier.owned for tiers in CHAINS.values() for tier in tiers} | MAGIC_SOURCES
    owned = {fixed[item] for item in seed.world.start_items if item in fixed}
    given: dict[str, tuple[int, str, bool]] = {}
    for index, sphere in enumerate(seed.spheres, 1):
        for name in sphere:
            item = seed.placements[name]
            if item in CHAINS:
                tier = next_tier(item, owned)
                given[name] = (index, tier.item, tier.owned in owned)
                owned.add(tier.owned)
            elif item in fixed:
                native = TIERED_GIFTS.get(name)
                if native and item == native[0] and name not in seed.shuffled:
                    tiers = CHAINS[FAMILY_BY_ITEM[item]]
                    if tiers[1].owned in owned:
                        item = tiers[2].item
                owned.add(fixed[item])
    return {
        name: {
            "family": family,
            "possible_tiers": [tier.item for tier in CHAINS[family]],
            "canonical_sphere": given[name][0] if name in given else None,
            "given_in_canonical_sphere_replay": given[name][1] if name in given else None,
            "leftover_in_canonical_replay": given[name][2] if name in given else None,
        }
        for name, family in families.items()
    }


def spoiler(seed: Seed, item_names: Mapping[str, str] | None = None) -> dict[str, Any]:
    """Keep world-keyed placements/spheres and add physical descriptions, a replayed opening witness and the hints.

    ``opening_route`` is a child-only route or null; ``opening_route_unavailable`` explains a configured opening that
    child Link alone cannot complete in this seed (adult Link first), else null.

    Items keep their logic names everywhere; ``item_names`` in the log adds, for each placed item whose name differs,
    the name the player sees: the remake's (``clawshot.generate.names.item_names``), or the game's where the
    ``item_names`` argument (logic item -> the game's name) gives it. Hints word items with those same names, as the
    stones say them.

    A progressive family keeps its own label ("Progressive Hookshot") in every placement, hint and name, never its
    base tier's. ``progressive_grants`` adds, per location holding one, the family's tiers in order and the tier the
    canonical sphere replay gives (:func:`_progressive_grants`), under :data:`PROGRESSIVE_REPLAY_NOTE`; ``item_names``
    then also covers those tiers."""
    items = seed.world.items
    spheres = [
        {name: seed.placements[name] for name in sphere if items[seed.placements[name]].progression}
        for sphere in seed.spheres
    ]
    catalog = location_names.for_seed(seed)
    shops = location_names.shops(seed)
    scrub_prices = seed.world.settings.get("scrub_sale_prices", {})

    def describe(name: str) -> dict[str, Any]:
        description = catalog.get(name)
        # A custom world has no physical census: retain its own name/region, without inventing IDs or prices.
        result = (
            asdict(description)
            if description is not None
            else {"name": name, "where": seed.world.locations[name].region, "oot_randomizer_name": ""}
        )
        if name in shops:
            result.update(shops[name])
        elif name in merchants.PRICES and seed.settings.merchant_prices == "affordable":
            result.update(
                price=merchants.DISCOUNT,
                where=merchants.describe(name, result["where"]),
                opens="First purchase only",
            )
        elif name in scrub_prices:
            result.update(price=scrub_prices[name], opens="Native scrub puzzle and once-sale gate")
        elif name in seed.world.settings.get("fairy_sale_prices", {}):
            price = seed.world.settings["fairy_sale_prices"][name]
            result.update(price=price, where=fairy_prices.describe(name, result["where"], price))
        return result

    locations = {name: describe(name) for name in seed.shuffled}
    route = opening(seed)
    opening_log = None
    opening_unavailable = None
    if isinstance(route, NoChildOpening):
        opening_unavailable = {"name": route.name, "event": route.event, "region": route.region, "reason": route.reason}
    elif route is not None:
        goal_regions = list(dict.fromkeys(event.region for event in seed.world.events if event.name == route.event))

        def describe_step(step):
            if step.kind == "visit":
                info = route.visits[step.location]
            elif step.kind == "collect":
                info = describe(step.location) | {"item": seed.placements[step.location]}
            else:
                info = {
                    "name": route.name if step.kind == "enter" else route.event,
                    "where": route.region if step.kind == "enter" else " / ".join(goal_regions),
                    "item": None,
                }
            return info | {
                "kind": step.kind,
                "location": step.location,
                "requires": _required_items(seed, step.requires, route.visits),
                "alternatives": [describe_step(alternative) for alternative in step.alternatives],
            }

        opening_log = {
            "name": route.name,
            "event": route.event,
            "region": route.region,
            "steps": [describe_step(step) for step in route.steps],
        }
    progressive = _progressive_grants(seed)
    display = {**location_names.item_names(trade_mode=seed.settings.shuffle_trade_items), **(item_names or {})}
    display.update((entry["family"], entry["family"]) for entry in progressive.values())
    named = {tier for entry in progressive.values() for tier in entry["possible_tiers"]}
    named.update(seed.placements.values())

    def item_name(item: str) -> str:
        return display.get(item, item)

    def location_name(name: str) -> str:
        return catalog[name].name if name in catalog else name

    entrance_log = entrances.metadata(seed.world)
    hint_log = [
        {
            "stone": hint.stone,
            "where": stone_hints.stone_place(hint.stone),
            "label": hint.label,
            "kind": hint.kind,
            "text": stone_hints.text(hint, item_name, location_name),
            "area": stone_hints.area_name(hint.area) if hint.area else None,
            "location": hint.location,
            "item": hint.item,
        }
        for hint in seed.hints
    ]
    return {
        "generator": f"clawshot {version('clawshot')}",
        "seed": seed.seed,
        "settings": seed.settings.as_dict(),
        "settings_string": seed.settings.to_string(),
        **({"excluded_locations": list(seed.settings.excluded_locations)} if seed.settings.excluded_locations else {}),
        **(
            {"ganon_trials": {"remaining": list(trials.remaining(seed.seed, seed.settings.trials_count))}}
            if seed.settings.trials_count != 6
            else {}
        ),
        **({"entrances": entrance_log} if entrance_log is not None else {}),
        "placements": {name: seed.placements[name] for name in seed.shuffled},
        "item_names": {item: display[item] for item in sorted(display.keys() & named) if display[item] != item},
        "locations": locations,
        "progressive_grants": {"note": PROGRESSIVE_REPLAY_NOTE, "locations": progressive},
        "opening_route": opening_log,
        "opening_route_unavailable": opening_unavailable,
        "age_locked_pickups": [asdict(pickup) for pickup in age_locked_pickups(seed)],
        "spheres": [sphere for sphere in spheres if sphere],
        "hints": hint_log,
    }


def spoiler_json(seed: Seed, item_names: Mapping[str, str] | None = None) -> str:
    return json.dumps(spoiler(seed, item_names), indent=2, ensure_ascii=False) + "\n"


def _markdown_cell(text: str) -> str:
    return text.replace("\n", " ").replace("|", r"\|")


def play_note(seed: Seed, log: Mapping[str, Any] | None = None) -> str:
    """Render the logic-derived opening and every shuffled destination from one spoiler snapshot, naming items as the
    player sees them (the log's ``item_names``), and each progressive copy's tiers with the tier the canonical sphere
    replay gives (the log's ``progressive_grants``)."""
    log = spoiler(seed) if log is None else log
    descriptions = log["locations"]
    names = log["item_names"]

    def shown(item: str) -> str:
        return names.get(item, item)

    collected = {name: index for index, sphere in enumerate(seed.spheres, 1) for name in sphere}
    lines = [f"# Clawshot seed {seed.seed}", ""]
    if entrance_log := log.get("entrances"):
        lines.extend(
            [
                "## Dungeon entrances (experimental)",
                "",
                "One map for both ages. Front returns are reciprocal; blue warps stay native.",
                "Earlier adult Forest/Fire front-route and Save/Continue checks passed on Longshot 3.2.0, "
                "not a full playthrough.",
                "Other dungeon mouths, boss doors, songs, owls and interiors stay native.",
                "",
                "| Outer mouth | Dungeon | Entry / clear ages | Native blue-warp landing |",
                "|---|---|---|---|",
            ]
        )
        for connection in entrance_log["connections"]:
            ages = "/".join(connection["entry_ages"]) + " / " + "/".join(connection["clear_ages"])
            values = (connection["outer"], connection["dungeon"], ages, connection["native_blue_warp"])
            lines.append("| " + " | ".join(_markdown_cell(value) for value in values) + " |")
        lines.append("")
    if seed.settings.excluded_locations:
        catalog = location_names.for_seed(seed)
        lines.extend(["## Excluded locations", "", "These checks never hold progression in this seed.", ""])
        for name in seed.settings.excluded_locations:
            description = descriptions.get(name) or catalog.get(name)
            label = description["name"] if isinstance(description, dict) else description.name if description else name
            lines.append(f"- {label}" + (f" (`{name}`)" if label != name else ""))
        lines.append("")
    if seed.settings.starting_items or seed.settings.starting_hearts or seed.settings.starting_full_wallet:
        lines.extend(["## Starting inventory (New Game only)", ""])
        if seed.settings.starting_items:
            lines.append(
                "Owned from the start: " + ", ".join(shown(item) for item in seed.settings.starting_items) + "."
            )
        lines.append(f"Starting health: {3 + seed.settings.starting_hearts} full hearts.")
        if seed.settings.starting_full_wallet:
            lines.append(f"Starting rupees: {starting.wallet(seed.settings.starting_items)[1]} (full wallet).")
        if "Kokiri Sword" in seed.settings.starting_items:
            lines.append(
                "The native starting Sword bypasses Saria's first door greeting; its normal skipped-scene state "
                "(door, talk history and Kokiri map visit) is supplied. Later lessons and farewell stay native."
            )
        lines.extend(
            [
                "Progressive choices include their earlier tiers and weapon containers. Native bag ammunition applies.",
                "Starting pool copies become junk; unshuffled rewards and lesson/story completion stay separate.",
                "Equip sword/shield manually. Existing saves stay unchanged.",
                "One broad New Game start passed on Longshot 3.0.0; other choices are not individually played.",
                "",
            ]
        )
    if seed.settings.trials_count != 6:
        active = trials.remaining(seed.seed, seed.settings.trials_count)
        lines.extend(["## Ganon's trials", "", "Remaining: " + (", ".join(active) if active else "none") + ".", ""])
    lines.extend(
        [
            "## Age-locked items",
            "",
            "New games initialize an empty Deku Nut slot (0/20). Child Bow first followed by working Boomerang use"
            " without a reload passed the 2026-11-12 check.",
            "Existing saves are unchanged. In saves started with older builds, Save and Continue before using"
            " other items after an age-unusable pickup; changing areas does not clear that older item-bar jam.",
            "",
        ]
    )
    if log.get("age_locked_pickups"):
        lines.extend(
            [
                "These shuffled rewards are reachable by the wrong age at their first search frontier.",
                "Both ages in a row means a tie, not that the item is usable by both.",
                "This is an age-usability reference, not a required play order.",
                "",
                "| Item | Usable age | First reachable as | Location | World / OoTR check | Where |",
                "|---|---|---|---|---|---|",
            ]
        )
        for pickup in log["age_locked_pickups"]:
            description = descriptions[pickup["location"]]
            cells = (
                shown(pickup["item"]),
                pickup["usable_age"],
                " / ".join(pickup["first_ages"]),
                description["name"],
                pickup["location"],
                description["where"],
            )
            lines.append("| " + " | ".join(_markdown_cell(cell) for cell in cells) + " |")
    else:
        lines.append("No shuffled age-locked reward is reachable by the wrong age at its first search frontier.")
    lines.append("")
    from clawshot.generate.trade import effective_families, policy

    selected_trade = effective_families(seed.settings.shuffle_trade_items, seed.shuffled)
    if not selected_trade:
        lines.extend(
            [
                "## Trade-slot order",
                "",
                "Trading items stay at their native checks. Wake child Talon with the Cucco and show Zelda's Letter"
                " before taking Anju's adult Pocket Egg.",
                "Child and adult trade items share one displayed slot; an owned adult trade item hides the Cucco."
                " Save and Continue does not change that ownership-based slot choice.",
                "",
            ]
        )
    else:
        lines.extend(
            [
                "## Trade items anywhere (experimental)",
                "",
                f"Shuffled families in this seed: {', '.join(selected_trade)}.",
                "Choose each held trade item in the RB quick-select strip. Native ages and recipient access remain.",
                "Only effectively shuffled sources give assigned rewards; other trade sources stay native.",
            ]
        )
        for family in selected_trade:
            if policy()[family]["cucco_source"] in seed.shuffled:
                cucco = "Cucco" if family == "child" else "Pocket Cucco"
                lines.append(f"{cucco} is shuffled directly; its Egg source gives a shuffled reward, not an extra Egg.")
        if "adult" in selected_trade:
            lines.append("Claim Check still needs its native three-day wait.")
        lines.append("")
    progressive = log.get("progressive_grants") or {}
    outside = any(seed.world.locations[name].type != "Chest" for name in progressive.get("locations", {}))
    if outside:
        destinations = (
            "This seed places progressive copies outside chests. Shops, scrubs and Gold Skulltulas never carry one."
        )
    elif any(kind != "Chest" and kind in seed.settings.shuffle for kind in seed.world.progressive_destinations):
        destinations = "All progressive copies in this seed are in chests."
    else:
        destinations = (
            "Only chests hold progressive copies. Every other check kind (gifts, shops, scrubs, floor pickups,"
            " Skulltulas) cannot choose a tier, so it never carries one."
        )
    sources = "shuffled checks" if outside else "chests"
    lines.extend(
        [
            "## Progressive items",
            "",
            "Hookshot, strength, scale, wallet, bomb bag, quiver, slingshot bag and magic upgrades are always"
            " progressive (confirmed 2026-11-13); no setting turns them back into fixed items.",
            destinations,
            "Where a native check still gives a fixed upgrade (Darunia's Bracelet, a Great Fairy's magic, a Skulltula"
            f" wallet, a minigame bag or scale), the {sources} also hold a full set of copies, one per tier, in place"
            " of ordinary filler. Logic counts only copies toward upgrade tiers; native rewards are bonuses and never"
            " downgrade what you own.",
            "Child-strength exception: logic requires Darunia's native Bracelet route (his door, Zelda's Lullaby and"
            " Saria's Song), without adding a copy tier. An early copy Bracelet can physically work out of logic,"
            " but logic never relies on it. Adult strength remains copy-only."
            " Darunia stays native even with free time travel.",
            "The model rising from a progressive chest is always the family's first tier (the Hookshot, the Goron"
            " Bracelet, ...). The get window and the item you receive are the next tier above the highest one you"
            " own.",
            "A copy opened when its family has no tier left for you (for example after such a native bonus) is a"
            " harmless leftover: it gives the last tier again, and no tier becomes unobtainable.",
            "Progressive Strength gives child Link's Goron Bracelet first while it is missing, even to adult Link;"
            " the gauntlets follow. Progressive Quiver and Progressive Slingshot give their weapon first, then the"
            " bigger bags. Progressive Magic gives the double meter once you have any magic, including the meter a"
            " spell, the Lens or magic arrows open.",
            "",
        ]
    )
    if progressive.get("locations"):
        lines.extend(
            [
                progressive["note"],
                "",
                "| Sphere | Location | World / OoTR check | Family | Tiers in order | Given in canonical replay |",
                "|---|---|---|---|---|---|",
            ]
        )
        grants = sorted(
            progressive["locations"].items(),
            key=lambda entry: entry[1]["canonical_sphere"] or len(seed.spheres) + 1,
        )
        for name, grant in grants:
            given = grant["given_in_canonical_sphere_replay"]
            if not given:
                reward = "— (the search does not collect it)"
            elif grant.get("leftover_in_canonical_replay"):
                reward = f"{shown(given)} again (harmless leftover)"
            else:
                reward = shown(given)
            cells = (
                str(grant["canonical_sphere"] or "—"),
                descriptions[name]["name"] if name in descriptions else name,
                name,
                shown(grant["family"]),
                " → ".join(shown(tier) for tier in grant["possible_tiers"]),
                reward,
            )
            lines.append("| " + " | ".join(_markdown_cell(cell) for cell in cells) + " |")
    else:
        lines.append("This seed places no progressive copy.")
    lines.append("")
    unavailable = log["opening_route_unavailable"]
    if unavailable is not None:
        lines.extend(
            [
                f"## Opening: {unavailable['name']}",
                "",
                unavailable["reason"],
                "The seed passed the beatability search; the spheres below are its full search, not a play order.",
                "",
            ]
        )
    route = log["opening_route"]
    if route is not None:
        lines.extend(
            [
                f"## Opening: {route['name']}",
                "",
                "This is one replayed logic witness, not every optional sphere find.",
                "Entry preparation covers the planned clear, not just reaching the lobby.",
                "Prices are before conditional discounts; logic checks wallet capacity, not cash earned.",
                "An alternative row replaces its visit; it is not an additional required purchase.",
                "",
                "| Step | Action | Check / where / world identity | Item | Needed beforehand | Price / shelf release |",
                "|---|---|---|---|---|---|",
            ]
        )
        indices = {
            step["location"]: i for i, step in enumerate(route["steps"], 1) if step["kind"] in ("collect", "visit")
        }

        def render_step(index: str, step: Mapping[str, Any], alternative: bool = False) -> None:
            action = (
                ("Buy" if "price" in step else "Collect") if step["kind"] == "collect" else step["kind"].capitalize()
            )
            if alternative:
                action += " (alternative)"
            place = f"{step['name']} — {step['where']}"
            if step["location"] not in (step["name"], step["where"]):
                place += f" [{step['location']}]"
            needed = []
            for requirement in step["requires"]:
                item = shown(requirement["item"])
                if requirement["count"] != 1:
                    item += f" × {requirement['count']}"
                references = ", ".join(str(indices[source]) for source in requirement["sources"])
                needed.append(f"{item} (step {references})")
            sale = f"{step['price']} rupees; {step['opens']}" if "price" in step else "—"
            if "not_equipped" in step:
                sale += f"; no {shown(step['not_equipped'])} equipped (unequip it if owned)"
            reward = shown(step["item"]) if step["item"] else "—"
            cells = (index, action, place, reward, "; ".join(needed) or "None", sale)
            lines.append("| " + " | ".join(_markdown_cell(cell) for cell in cells) + " |")

        for index, step in enumerate(route["steps"], 1):
            render_step(str(index), step)
            for alternative in step["alternatives"]:
                render_step(f"{index} alt", alternative, alternative=True)
        lines.append("")
    lines.extend(
        [
            "## All shuffled rewards",
            "",
            "Full search spheres include non-progression finds; this table is not a mandatory play order.",
            "— means the search did not collect that check. Settings are in `spoiler.json`.",
            "",
            "| Sphere | Location | Where | World / OoTR check | Item |",
            "|---|---|---|---|---|",
        ]
    )
    for name in sorted(seed.shuffled, key=lambda name: collected.get(name, len(seed.spheres) + 1)):
        description = descriptions[name]
        cells = (
            str(collected.get(name, "—")),
            description["name"],
            description["where"],
            name,
            shown(seed.placements[name]),
        )
        lines.append("| " + " | ".join(_markdown_cell(cell) for cell in cells) + " |")
    if log.get("hints"):
        mode = log["settings"].get("hints", "always")
        lines.extend(
            [
                "",
                "## Gossip Stones",
                "",
                "Every stone speaks without the Mask of Truth."
                if mode == "always"
                else "Stones speak only to child Link wearing the Mask of Truth.",
                "Which stone of a pair or row carries which label is not settled where its place says so.",
                "",
                "| Stone | Where | Says | Kind | Points at |",
                "|---|---|---|---|---|",
            ]
        )
        for hint in log["hints"]:
            item = shown(hint["item"]) if hint["item"] else None
            target = " — ".join(part for part in (hint["location"], item) if part) or "—"
            cells = (hint["stone"], hint["where"], hint["text"], hint["kind"], target)
            lines.append("| " + " | ".join(_markdown_cell(cell) for cell in cells) + " |")
    return "\n".join(lines) + "\n"
