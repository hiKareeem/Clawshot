"""Which open checks are reachable now, conditional on approved resources, or not reachable.

    loaded = load_world(seed)                     # once per loaded seed; never reads the dump
    logic = SeedLogic(loaded)
    state = build_state(seed, save, logic=logic)  # adds state["logic"]

The world is the one the generator searched: the spoiler's settings string through ``app.schema.validate`` and the
seed pipeline's shared builder (``clawshot.patch.logic_world``, spec ``tracker-in-logic`` D15). It is rebuilt only
when the spoiler's ``generator`` is this installed version and every location the spoiler names exists in the rebuilt
world (D14); otherwise logic is unavailable with a reason, and item tracking carries on.

State fields:

- ``state["logic"]``: ``available`` (bool); ``reason`` (why not, or None); ``unknown_items`` (ids of the save cells
  that could not be read, which count as not held, D4: the result may be conservative); ``save_age`` (``child``,
  ``adult`` or None, from ``Sequence_IsChildhood``, :func:`save_age`).
- each open check gains ``in_logic``: ``{child, adult, either}``, the union of the saved-quantity search and
  reachable replenishment. Collected, marked and skipped checks have none. ``reachable_now`` distinguishes the
  saved-quantity search; older assumed sources (bugs, vanilla shelves) are still shown as hollow diamonds.
  ``tracker_adjustments`` names held-item exceptions by age only where the check needs them.
  ``collectible_as`` is the optimistic collection age (child, adult, both or neither), not a save result.
- ``restock`` on open checks gives per-age known-shortage flags; on areas it counts hollow-diamond routes,
  including legacy assumed sources. ``restock_requirements`` names one sufficient set of approved shortages,
  source routes and price thresholds. ``supplies_on_hand`` names one sufficient set of held consumables.
  ``after_steps`` lists story phrases and route-specific first steps (age, collecting age, wording,
  whether completion is unknown and whether the age view must exclude the check).
  ``after_puzzles`` names reachable, unsolved silver-rupee puzzles required by a route; this never marks a
  puzzle or a check collected. ``silver_rupees_reason`` explains when shuffled silver sources disable projection.
  Conditional searches never collect shuffled placements or modify the seed's world.
- marked or skipped checks with a false save read gain ``would_be_in_logic`` for review only. This uses the same
  per-age test as ``in_logic`` but contributes nothing to open counts, supply details or area readiness.
- each area gains ``in_logic``: ``{child, adult, either}``, the number of its open checks in logic for each.
- ``state["vanilla_areas"]`` (spec D19, section 8): the fixed vanilla pick-ups, grouped by area like ``areas``
  (``name``, ``total``, ``collected``, ``unknown``, ``marked``, ``in_logic``, ``checks``). These are locations the
  seed does not shuffle whose vanilla item is progression and read by the seed's logic (:func:`vanilla_rows`, scope
  :data:`VANILLA_SCOPE`), so the player sees a pick-up such as Ruto's Letter that gates an area. Each row has
  ``vanilla: true`` and always names its item (the settings decide it, not the seed); ``collected`` comes from the
  logic inventory (:func:`vanilla_collected`). Absent while logic is unavailable. ``areas`` and its counts are
  unchanged by them.

Nothing is written anywhere: the seed's spoiler and the save are only read.
"""

import ast
import json
import sys
import tomllib
from collections import Counter
from collections.abc import Mapping
from dataclasses import dataclass, field, replace
from functools import cache
from pathlib import Path
from typing import Any

from clawshot import save as save_format
from clawshot.app.schema import validate
from clawshot.generate import Settings
from clawshot.generate.entrances import metadata as entrance_metadata
from clawshot.generate.fill import shuffled_locations
from clawshot.generate.rewards import catalog as reward_catalog
from clawshot.patch import shops
from clawshot.patch.logic_world import logic_world
from clawshot.settings import shop_price
from clawshot.tracker import age_steps, beans, seeds, silver, state
from clawshot.tracker.seeds import DUNGEON_INFO, OTHER_AREA, Seed, installed_version
from clawshot.tracker.state import _Reader, skip_fields
from clawshot.world import fairy_prices
from clawshot.world.load import load_spec
from clawshot.world.model import Event, Location, World
from clawshot.world.rules import ADULT, ALL_TIMES, CHILD, Compiler, ItemFacts, Rule, RuleError
from clawshot.world.search import Search

CHILDHOOD = "Sequence_IsChildhood"
AGE_KEYS = ("child", "adult", "either")
MAPPING_TOML = Path(__file__).resolve().parents[1] / "data" / "tracker_logic.toml"
_FAMILY_PLURALS = {"small_key": "small keys", "boss_key": "boss keys", "map": "maps", "compass": "compasses"}
VANILLA_SCOPE = "unique"
"""Which fixed vanilla pick-ups get a row (spec D19, Q3): ``unique``, those whose vanilla item no other world location
gives, or ``all``, every progression vanilla item; either way only items the seed's logic reads (:func:`vanilla_rows`).
``unique`` was proposed by Claude and chosen by BBender; accepted, narrowed to items the logic reads, decided by
Claude for the maintainer, 2026-11-21."""
VANILLA_SKIPPED_TYPES = frozenset({"Shop", "Event", "Drop"})
"""Location types never listed as vanilla rows: shelves restock (no one-time check), events and drops are derived by
the search itself."""


@dataclass(frozen=True)
class CellMap:
    """What one held tracker cell is worth to the logic (``data/tracker_logic.toml`` ``[cells.<id>]``)."""

    item: str | None = None
    count: bool = False
    tiers: tuple[Mapping[str, int], ...] = ()
    acquired: bool = False
    requires: str | None = None

    def grants(self, tier: int) -> dict[str, int]:
        """Logic item -> copies for the cell held at ``tier`` (1 = lowest); a single cell's tier is 1."""
        if tier <= 0:
            return {}
        if self.tiers:
            return dict(self.tiers[min(tier, len(self.tiers)) - 1])
        return {self.item: 1} if self.item else {}

    def names(self) -> set[str]:
        return {name for grants in self.tiers for name in grants} | ({self.item} if self.item else set())


@dataclass(frozen=True)
class StoryStep:
    """A saved logic name (``[story.<name>]``). ``vanilla_at`` limits item credit to its fixed source.
    ``saved_only`` keeps downstream completion saved; ``local_regions`` may project direct encounter references.
    ``after`` labels a saved-only area gate or a projected step in a check's details."""

    flag: str
    source: str
    vanilla_at: str | None = None
    saved_only: bool = False
    after: str | None = None
    local_regions: tuple[str, ...] = ()


@dataclass(frozen=True)
class SilverPuzzle:
    """A silver puzzle's saved completion, group size and player-facing route phrase.
    Raw inventory still counts only a saved clear; reachable groups are projected into searches separately."""

    flag: str
    count: int
    source: str
    after: str


@dataclass(frozen=True)
class Mapping_:
    """The whole mapping file, parsed."""

    cells: Mapping[str, CellMap]
    bottles: Mapping[str, str]
    hearts: Mapping[str, Any]
    tokens: Mapping[str, str]
    dungeon_items: Mapping[str, str]
    story: Mapping[str, StoryStep]
    unmapped: Mapping[str, str] = field(default_factory=dict)
    stock: Mapping[str, Mapping[str, str]] = field(default_factory=dict)  # actor -> {item, label}
    silver_rupees: Mapping[str, SilverPuzzle] = field(default_factory=dict)
    restock: Mapping[str, Mapping[str, Any]] = field(default_factory=dict)
    bean_spots: Mapping[str, Mapping[str, Any]] = field(default_factory=dict)
    age_steps: Mapping[tuple[str, str | None], Mapping[str, Any]] = field(default_factory=dict)
    age_actions: Mapping[str, str] = field(default_factory=dict)
    age_passages: tuple[Mapping[str, Any], ...] = ()

    def logic_names(self) -> set[str]:
        """Every logic name a save can grant, dungeon items named for each of ``seeds.DUNGEON_INFO``'s dungeons."""
        names = {name for cell in self.cells.values() for name in cell.names()}
        names |= {entry["item"] for entry in self.stock.values()}
        names |= {self.bottles["bottle"], self.bottles["letter"], self.hearts["item"], self.tokens["item"]}
        names |= {template.format(dungeon=d) for template in self.dungeon_items.values() for d in DUNGEON_INFO}
        return names | set(self.story) | set(self.silver_rupees)


@cache
def load_mapping() -> Mapping_:
    """``data/tracker_logic.toml``, parsed (see its header for the keys)."""
    with MAPPING_TOML.open("rb") as stream:
        data = tomllib.load(stream)
    cells = {
        cell_id: CellMap(
            item=info.get("item"),
            count=bool(info.get("count", False)),
            tiers=tuple(dict(tier) for tier in info.get("tiers", ())),
            acquired=bool(info.get("acquired", False)),
            requires=info.get("requires"),
        )
        for cell_id, info in data["cells"].items()
    }
    story = {
        name: StoryStep(
            info["flag"],
            info["source"],
            info.get("vanilla_at"),
            bool(info.get("saved_only", False)),
            info.get("after"),
            tuple(info.get("local_regions", ())),
        )
        for name, info in data["story"].items()
    }
    return Mapping_(
        cells=cells,
        bottles=dict(data["bottles"]),
        hearts=dict(data["hearts"]),
        tokens=dict(data["tokens"]),
        dungeon_items=dict(data["dungeon_items"]),
        story=story,
        unmapped=dict(data["unmapped"]),
        stock={actor: dict(entry) for actor, entry in data.get("stock", {}).items()},
        silver_rupees={
            name: SilverPuzzle(info["flag"], int(info["count"]), info["source"], info["after"])
            for name, info in data.get("silver_rupees", {}).items()
        },
        restock={name: dict(entry) for name, entry in data.get("restock", {}).items()},
        bean_spots={name: dict(entry) for name, entry in data.get("bean_spots", {}).items()},
        age_steps={(name, entry.get("expression")): entry for name, entry in data["age_steps"].items()},
        age_actions=data["age_actions"],
        age_passages=tuple(data["age_passages"]),
    )


def world_spec() -> Mapping[str, Any] | None:
    """The world spec seeds are made from; None is the generator's own (``world.load.load_spec``). Tests replace
    this function."""
    return None


@dataclass(frozen=True)
class LogicWorld:
    """The seed's logic world, or why there is none."""

    available: bool
    reason: str | None = None
    settings: Settings | None = None
    world: World | None = None


def _unavailable(reason: str) -> LogicWorld:
    return LogicWorld(False, reason)


def load_world(seed: Seed) -> LogicWorld:
    """Rebuild the world the seed's generator searched, or say why it cannot be (D14)."""
    expected = f"clawshot {installed_version()}"
    if not seed.generator:
        return _unavailable("The spoiler does not name the generator that made this seed.")
    if seed.generator != expected:
        return _unavailable(
            f"This seed was made by {seed.generator}; in-logic needs a seed made by {expected}, the version reading it."
        )
    if not seed.settings_string:
        return _unavailable("The spoiler has no settings string to rebuild the seed's logic from.")
    spec = world_spec()
    try:
        number = seed.metadata.get("seed")
        settings = validate(text=seed.settings_string, spec=spec, seed=number if type(number) is int else None)
        if settings.trials_count != 6 and type(number) is not int:
            raise ValueError("A partial-trials seed needs its seed number to rebuild the selected trials.")
        if settings.dungeon_entrances != "off" and type(number) is not int:
            raise ValueError("A shuffled-entrance seed needs its seed number to rebuild the entrance map.")
        settings, world = logic_world(settings, spec, seed=number if type(number) is int else 0)
        expected_entrances = entrance_metadata(world)
        if expected_entrances is not None:
            if (
                not isinstance(seed.entrances, dict)
                or type(seed.entrances.get("version")) is not int
                or seed.entrances != expected_entrances
            ):
                raise ValueError("The entrance spoiler map is missing, incompatible or differs from this seed.")
        elif seed.entrances is not None:
            raise ValueError("A native-entrance seed cannot carry a shuffled entrance map.")
    except Exception as error:  # noqa: BLE001 - any failure to rebuild disables logic, never the tracker
        return _unavailable(f"The seed's settings could not be rebuilt into its logic: {error}")
    missing = [check.location for check in seed.checks if check.location not in world.locations]
    if missing:
        more = f" and {len(missing) - 1} more" if len(missing) > 1 else ""
        return _unavailable(
            f"The spoiler names {missing[0]!r}{more}, which this version's logic does not have: the seed was made "
            "from different world data."
        )
    return LogicWorld(True, None, settings, world)


@dataclass(frozen=True)
class Inventory:
    """The save's holdings as logic counts and unread cells. ``source_exceptions`` preserves read-False fixed
    sources even when stock is unreadable, or an unread source while its stock is held (False/None)."""

    counts: Mapping[str, int]
    unknown: tuple[str, ...]
    rupees: int | None = None
    source_exceptions: Mapping[str, bool | None] = field(default_factory=dict)
    planted_beans: frozenset[str] = frozenset()
    bean_sales: int | None = None
    bean_seller_vanilla: bool = True
    receipts: age_steps.Receipts = field(default_factory=dict)
    passages: tuple[age_steps.Passage, ...] = ()

    def as_json(self) -> str:
        return json.dumps(
            {
                "counts": dict(self.counts),
                "unknown": list(self.unknown),
                "rupees": self.rupees,
                "source_exceptions": dict(self.source_exceptions),
                "planted_beans": sorted(self.planted_beans),
                "bean_sales": self.bean_sales,
                "bean_seller_vanilla": self.bean_seller_vanilla,
                "receipts": self.receipts,
                "passages": self.passages,
            },
            sort_keys=True,
        )


def _cells(save: save_format.Save | None) -> dict[str, dict[str, Any]]:
    return {cell["id"]: cell for cell in (*state.items(save), *state.songs(save), *state.rewards(save))}


def _tier_actors() -> dict[str, tuple[str, ...]]:
    return {cell_id: tuple(actor for _, actor in tiers) for cell_id, _, tiers, _ in state.TIERS}


def inventory(seed: Seed, save: save_format.Save | None, world: World, mapping: Mapping_ | None = None) -> Inventory:
    """The logic inventory the save holds (D1-D4, D17, D18): only what the save reads, never the spoiler's
    placements. Per logic name the largest grant of any source counts; names the world lacks are dropped. A silver
    rupee puzzle counts its whole group once its saved clear Bool is set (``[silver_rupees]``), otherwise none."""
    mapping = mapping or load_mapping()
    reader = state._Reader(save)
    cells = _cells(save)
    tier_actors = _tier_actors()
    counts: dict[str, int] = {}
    unknown: set[str] = set()
    source_exceptions: dict[str, bool | None] = {}

    def grant(grants: Mapping[str, int]) -> None:
        for name, copies in grants.items():
            counts[name] = max(counts.get(name, 0), copies)

    for cell_id, cell_map in mapping.cells.items():
        cell = cells[cell_id]
        if cell_map.requires is not None and cells[cell_map.requires]["held"] is not True:
            if cells[cell_map.requires]["held"] is None and cell["held"] is not False:
                unknown.add(cell_id)
            continue
        if cell_map.acquired and cell_map.tiers:
            # Each tier on its own: held now (stock) or ever acquired (IsGet) (D2).
            for n, actor in enumerate(tier_actors[cell_id], start=1):
                held, ever = state._held(reader.stock(actor)), reader.isget(actor)
                if held or ever:
                    grant(cell_map.grants(n))
                elif held is None and ever is None:
                    unknown.add(cell_id)
            continue
        if cell["held"] is None and not (cell_map.acquired and cell["ever"]):
            unknown.add(cell_id)
            continue
        if cell_map.tiers:
            grant(cell_map.grants(cell["tier"] or 0))
        elif cell["held"] or (cell_map.acquired and cell["ever"]):
            grant({cell_map.item: cell["count"] or 0} if cell_map.count else cell_map.grants(1))

    for actor, entry in mapping.stock.items():
        held = reader.stock(actor)
        if held is None:
            unknown.add(entry["label"])
        elif held > 0:
            grant({entry["item"]: 1})

    contents = cells["bottles"]["contents"]
    letter_ever = reader.isget(mapping.bottles["letter_actor"])
    if contents is None:
        unknown.add("bottles")
    else:
        letters = sum(slot["content"] == "Ruto's Letter" for slot in contents)
        grant({mapping.bottles["bottle"]: len(contents) - letters})
        grant({mapping.bottles["letter"]: 1 if letters or letter_ever else 0})
    if contents is None and letter_ever:
        grant({mapping.bottles["letter"]: 1})

    containers = state.hearts(save)["containers"]
    if containers is None:
        unknown.add("hearts")
    else:
        per, start = mapping.hearts["pieces_per_heart"], mapping.hearts["starting_hearts"]
        grant({mapping.hearts["item"]: max(0, containers - start) * per})
    tokens = reader.stock("Item_Token_Gold")
    if tokens is None:
        unknown.add("tokens")
    else:
        grant({mapping.tokens["item"]: tokens})

    families = {
        "small_key": seed.small_keys,
        "boss_key": seed.boss_keys,
        "map": seed.maps,
        "compass": seed.compasses,
    }
    for entry in state.dungeons(seed, save):
        dungeon = entry["dungeon"]
        values = {
            "small_key": entry["small_keys"]["found"],
            "boss_key": entry["boss_key"],
            "map": entry["map"],
            "compass": entry["compass"],
        }
        for family, value in values.items():
            if value is None:
                if families[family].get(dungeon, 0) > 0:
                    unknown.add(f"{state.DUNGEON_LABELS[dungeon]} {_FAMILY_PLURALS[family]}")
                continue
            grant({mapping.dungeon_items[family].format(dungeon=dungeon): int(value)})

    shuffled = {check.location for check in seed.checks}
    for name, step in mapping.story.items():
        value = False if step.vanilla_at in shuffled else reader.flag(step.flag)
        if step.vanilla_at is not None and value is not True and (counts.get(name) or value is False):
            # Source completion is independent of held stock, including stock the save cannot read.
            source_exceptions[name] = value
        elif value is None:
            unknown.add(f"story: {name}")
        elif value:
            grant({name: 1})

    for name, puzzle in mapping.silver_rupees.items():
        value = reader.flag(puzzle.flag)
        if value is None:
            unknown.add(name)
        elif value:
            grant({name: puzzle.count})

    known = set(world.items) | {event.name for event in world.events}
    kept = {name: n for name, n in sorted(counts.items()) if n > 0 and name in known}
    planted = frozenset(
        region
        for region, entry in mapping.bean_spots.items()
        if region in world.regions and reader.flag(entry["flag"]) is True
    )
    # Evidence for an age-specific route, deliberately separate from the original Either inventory.
    sales = None if save is None else save.int_value("Get_MagicBeans")
    seller = "ZR Magic Bean Salesman"
    vanilla_seller = seller not in shuffled
    if seller in world.locations and sales is None:
        unknown.add("bean seller stock")
    never_bought = (
        sales == 0
        and vanilla_seller
        and "magic_beans" not in unknown
        and not kept.get("Magic Bean")
        and beans.seller_only(world)
    )
    receipts = {}
    passages = [
        age_steps.Passage(edge["from"], edge["to"], reader.flag(edge["flag"]), edge["after"])
        for edge in mapping.age_passages
        if edge["from"] in world.regions
    ]
    for event in world.events:
        if step := mapping.age_steps.get(age_steps.key(event)):
            phrase = step["after"]
            if "enum" in step:
                value = reader.enum(step["enum"])
                done = True if value in step["open"] else False if value in step["before"] else None
            else:
                done = reader.flag(step["flag"]) if "flag" in step else None
                if "completed" in step:
                    # Only the last receipt proves the result. Earlier receipts can
                    # remove their own tests, not the walk to the final action.
                    passages.append(age_steps.Passage(event.name, None, done, step["passage"]))
                    if done:
                        phrase = step["remaining"]
                    done = reader.flag(step["completed"])
            receipts[event.name] = done, phrase
        elif event.name in mapping.story and not mapping.story[event.name].saved_only:
            story = mapping.story[event.name]
            receipts[event.name] = reader.flag(story.flag), story.after or age_steps.action(event, mapping.age_actions)
        elif (
            event.source == "here()/at()"
            and (event.rule.text == "can_plant_bean" or event.rule.text.startswith("can_plant_bean and "))
            and event.region not in planted  # held_world applies saved soil without granting the rest of a conjunction
            and (soil := mapping.bean_spots.get(event.region))
        ):
            planted_here = reader.flag(soil["flag"])
            if planted_here is None and never_bought:
                planted_here = False
            receipts[event.name] = planted_here, soil.get("after", f"Plant a Magic Bean in {event.region}")
    for refill in mapping.restock.values():
        if refill["unknown"] not in unknown and counts.get(refill["item"], 0) < refill["count"]:
            for name in refill["events"]:
                receipts[name] = False, ""
    return Inventory(
        kept,
        tuple(sorted(unknown)),
        cells["wallet"]["count"],
        source_exceptions,
        planted,
        sales,
        vanilla_seller,
        receipts,
        tuple(passages),
    )


def search_items(inv: Inventory, world: World) -> list[str]:
    """The items to hand ``Search`` as its constructor ``items`` (D16), sorted. ``Search`` adds the world's starting
    items itself, so each name is fed as the save's count less the starting count (never below 0): the search counts
    the larger of the two (P5.b)."""
    start = Counter(world.start_items)
    return [name for name, n in inv.counts.items() for _ in range(max(0, n - start[name]))]


@dataclass(frozen=True)
class VanillaRow:
    """One fixed vanilla pick-up (spec D19). ``shared``: another check can give the item, so ownership is ambiguous.
    ``track`` reads a dungeon reward's native source receipt instead of its item, when version-compatible."""

    location: str
    label: str
    where: str
    area: str
    dungeon: str | None
    item: str
    item_label: str
    shared: bool
    kind: str
    track: tuple[Any, ...] = ()


def logic_reads(world: World) -> frozenset[str] | None:
    """Every item and event name a rule of ``world`` reads (``Rule.reads``): the rules of its locations, exits,
    events, Gossip Stones and goal. None when some rule's reads are not known, so that nothing can be ruled out."""
    rules = [world.goal, *(loc.rule for loc in world.locations.values()), *(event.rule for event in world.events)]
    rules += [exit.rule for region in world.regions.values() for exit in region.exits]
    rules += [stone.rule for stone in world.hint_stones.values()]
    reads: set[str] = set()
    for rule in rules:
        if rule.reads is None:
            return None
        reads |= rule.reads
    return frozenset(reads)


def search_counts(world: World, item: str) -> frozenset[str]:
    """The counts that collecting ``item`` raises in ``world``'s search (``Search._collect_item``): the item itself
    and its alias target. Empty for a chain counter that a copies-only world (``World.progressive_copies_only``)
    keeps for its chain copies, such as a fixed Bow (``Search._copy_only_counters``)."""
    if world.progressive_copies_only and item in set(world.progressive.values()) - set(world.progressive):
        return frozenset()
    info = world.items.get(item)
    return frozenset({item, info.alias[0]} if info is not None and info.alias else {item})


def _can_give(world: World, given: str, item: str) -> bool:
    """Whether a check holding ``given`` can raise what the tracker counts for ``item`` (8.3): the same item, an item
    whose alias adds to it, or, for a fixed tier (``Item.tier``), its chain's counter, an item adding to the chain or
    a tier at least as high."""
    if given == item:
        return True
    info, other = world.items.get(item), world.items.get(given)
    alias = other.alias if other is not None else None
    if alias is not None and alias[0] == item and not other.tier:
        return True
    if info is None or not info.tier or info.alias is None:
        return False
    chain, need = info.alias
    return given == chain or (alias is not None and alias[0] == chain and (not other.tier or alias[1] >= need))


def vanilla_rows(seed: Seed, world: World, scope: str | None = None) -> tuple[VanillaRow, ...]:
    """The seed's fixed vanilla pick-ups in world order (8.1): world locations not in the spoiler's placements whose
    vanilla item is progression, not N64-only, not of :data:`VANILLA_SKIPPED_TYPES`, in ``scope``
    (:data:`VANILLA_SCOPE` by default), and read by the seed's logic: collecting it raises a count some rule of the
    world reads (:func:`logic_reads`, :func:`search_counts`). The search waits only on those counts, so any other
    item cannot change what is in logic. In a seed's world that leaves out the native chains' fixed tiers (Silver
    and Golden Scale, the wallets, the Great Fairies' magic meters), which count as a bonus only.

    Rows depend on the settings only, never on what the seed placed where. The placements give only the set of
    shuffled locations, which the settings decide and the tracker lists anyway. ``shared`` compares the row's item
    with those locations' vanilla items, the pool the settings give (``generate.fill.fill``), not with the items the
    spoiler placed. Two parts of the real pool are not seen. The remake's own chest contents
    (``patch.plan.remake_vanilla``) are read from the dump; on the tested seeds they differ from the world's only in
    Bombchu amounts, one more Deku Shield and one fewer Bottom of the Well small key, none an item that one location
    alone gives (the default scope). The chain copies that replace filler (``generate.progressive.normalize_pool``)
    count only toward their chains."""
    from clawshot.generate import names

    scope = scope or VANILLA_SCOPE
    if scope not in ("unique", "all"):
        raise ValueError(f"unknown vanilla scope {scope!r}")
    reads = logic_reads(world)
    placed = {check.location for check in seed.checks}
    pool = {loc.vanilla for name in placed if (loc := world.locations.get(name)) is not None and loc.vanilla}
    sources = Counter(loc.vanilla for loc in world.locations.values() if loc.vanilla is not None)
    places = seeds.location_index()
    catalog = seeds.location_catalog()
    shown = names.item_names()
    rows = []
    reward_sources = reward_catalog()["slots"]
    same_version = seed.generator == f"clawshot {installed_version()}"
    for name, loc in world.locations.items():
        item = world.items.get(loc.vanilla) if loc.vanilla is not None else None
        if name in placed or item is None or not item.progression or loc.n64_only is not None:
            continue
        if loc.type in VANILLA_SKIPPED_TYPES or (scope == "unique" and sources[loc.vanilla] != 1):
            continue
        if reads is not None and not search_counts(world, item.name) & reads:
            continue
        place = places.get(name)
        described = catalog.get(name)
        rows.append(
            VanillaRow(
                location=name,
                label=described.name if described else name,
                where=(
                    fairy_prices.describe(name, described.where, world.settings["fairy_sale_prices"][name])
                    if described and name in world.settings.get("fairy_sale_prices", {})
                    else described.where
                    if described
                    else ""
                ),
                area=place.area if place else OTHER_AREA,
                dungeon=place.dungeon if place else world.regions[loc.region].dungeon,
                item=loc.vanilla,
                item_label=shown.get(loc.vanilla, loc.vanilla),
                shared=any(_can_give(world, given, item.name) for given in pool),
                kind=seeds._classify(name, place, described.ids if described else (), {}, {}, {}, track=same_version)[
                    0
                ],
                track=seeds._gift_track(name) if same_version and name in reward_sources else (),
            )
        )
    return tuple(rows)


def _unknown_sources(mapping: Mapping_) -> dict[str, set[str]]:
    """Logic name -> the :class:`Inventory` ``unknown`` ids whose cells could grant it."""
    out: dict[str, set[str]] = {}

    def add(tag: str, names: set[str]) -> None:
        for name in names:
            out.setdefault(name, set()).add(tag)

    for cell_id, cell_map in mapping.cells.items():
        add(cell_id, cell_map.names())
    for entry in mapping.stock.values():
        add(entry["label"], {entry["item"]})
    add("bottles", {mapping.bottles["bottle"], mapping.bottles["letter"]})
    add("hearts", {mapping.hearts["item"]})
    add("tokens", {mapping.tokens["item"]})
    for family, template in mapping.dungeon_items.items():
        for dungeon in DUNGEON_INFO:
            add(f"{state.DUNGEON_LABELS[dungeon]} {_FAMILY_PLURALS[family]}", {template.format(dungeon=dungeon)})
    for name in mapping.story:
        add(f"story: {name}", {name})
    for name in mapping.silver_rupees:
        add(name, {name})
    return out


@dataclass(frozen=True)
class _Reading:
    """How the logic inventory shows a vanilla row's item (8.3). ``levels``: each logic name whose count shows it, with
    the chain level one copy stands for (None: the count is the level); ``need``: the level that means held;
    ``unknown``: the :class:`Inventory` ``unknown`` ids whose cells could grant one of them. No ``levels``: the tracker
    does not read the item from the save."""

    levels: tuple[tuple[str, int | None], ...]
    need: int
    unknown: frozenset[str]

    def level(self, counts: Mapping[str, int]) -> int:
        return max(
            (counts.get(name, 0) if per is None else per * (counts.get(name, 0) > 0) for name, per in self.levels),
            default=0,
        )


def _reading(item: str, world: World, known: set[str], sources: Mapping[str, set[str]]) -> _Reading:
    """``item``'s :class:`_Reading`; ``known`` is ``Mapping_.logic_names()``, ``sources`` :func:`_unknown_sources`."""
    info = world.items.get(item)
    if info is not None and info.tier and info.alias is not None:
        # A fixed tier counts once its chain reaches it: the chain's counter, or the highest tier the save shows.
        chain, need = info.alias
        levels: list[tuple[str, int | None]] = [(chain, None)]
        levels += [
            (name, other.alias[1])
            for name, other in world.items.items()
            if other.tier and other.alias is not None and other.alias[0] == chain
        ]
    else:
        levels, need = [(item, None)], 1
    kept = tuple((name, per) for name, per in levels if name in known)
    return _Reading(kept, need, frozenset(tag for name, _ in kept for tag in sources.get(name, ())))


def _collected(
    row: VanillaRow, inv: Inventory, reading: _Reading, save: save_format.Save | None = None
) -> tuple[bool | None, str | None]:
    if row.track:
        return (None, "no save read") if save is None else state._track(row.track, save)
    if row.shared:
        return None, f"A shuffled check of this seed can also give {row.item_label}."
    if row.item in inv.source_exceptions:
        collected = inv.source_exceptions[row.item]
        return (
            collected,
            None if collected is not None else f"The save could not be read for {row.item_label}'s source.",
        )
    if not reading.levels:
        return None, f"The tracker does not read {row.item_label} from the save."
    if reading.level(inv.counts) >= reading.need:
        return True, None
    if reading.unknown & set(inv.unknown):
        return None, f"The save could not be read for {row.item_label}."
    return False, None


def vanilla_collected(
    row: VanillaRow,
    inv: Inventory,
    world: World,
    mapping: Mapping_ | None = None,
    *,
    save: save_format.Save | None = None,
) -> tuple[bool | None, str | None]:
    """(collected, reason when unknown) for a vanilla row (8.3), from the logic inventory: True when it counts the
    row's item (a fixed tier of a progressive item: the chain at that tier or higher, so Saria's Fairy Ocarina counts
    once the save holds the Ocarina of Time), False when every cell that could grant it was read, None when one was
    not, the save has no cell for the item, or a shuffled check can also give it. Dungeon reward receipts read
    ``save`` instead; ownership of any reward is not evidence of taking that source."""
    mapping = mapping or load_mapping()
    return _collected(row, inv, _reading(row.item, world, mapping.logic_names(), _unknown_sources(mapping)), save)


def save_age(save: save_format.Save | None) -> str | None:
    """The save's age from ``Sequence_IsChildhood`` (Bool, file 0, default true; plans/rounds/
    r18-master-sword-design.md): ``child`` when true, ``adult`` when false, None when unreadable. Natural play keeps it
    right; Longshot's debug age switch does not change it."""
    value = None if save is None else save.flag(CHILDHOOD)
    return None if value is None else CHILD if value else ADULT


class _SourceLogic:
    """Explain reachable checks without changing the authoritative search.

    Minimize resource grants and projected puzzles together, without removing story events. Separately test
    each labelled story step against all routes under this same restock allowance and price limit.
    Searches and explanations live only as long as the saved inventory; no placed reward is consulted.
    """

    def __init__(
        self,
        world: World,
        inv: Inventory,
        full: Search,
        purchases: Mapping[int, Mapping[str, Any]],
        puzzles: silver.Collection,
        originals: Mapping[int, Event],
    ) -> None:
        self.world = world
        self.originals = originals
        self.items = search_items(inv, world)
        self.purchases = purchases
        self.budget = "saved rupees" if inv.rupees is not None else "wallet capacity"
        self.collector, self.unknown = puzzles, inv.unknown
        resource_names = {
            event.name
            for event in world.events
            if event.name in world.items
            and world.items[event.name].type != "Event"
            and not inv.counts.get(event.name)
            and event.name not in world.start_items
        }
        self.names = tuple(
            dict.fromkeys(
                event.name
                for event in world.events
                if event.name in resource_names
                and any(full.inventory(age).get(event.name, 0) for age in (CHILD, ADULT))
            )
        )
        self.searches: dict[tuple[frozenset[str], frozenset[str]], Search] = {}
        self.explanations: dict[tuple[str, str], tuple[list[dict[str, Any]], list[str]]] = {}
        self.adjusted = frozenset(name for name in inv.source_exceptions if inv.counts.get(name))
        self._unadjusted: Search | None = None
        self.puzzle_names = puzzles.derived(full)
        self.searches[frozenset(self.names), frozenset(self.puzzle_names)] = full

        # Share one fresh search per unsaved step across checks and ages. Recompute puzzle access too:
        # a puzzle might only become reachable after the step. Never start from the full search's gains.
        self.without_steps: dict[str, Search] = {}
        for name, step in load_mapping().story.items():
            if step.saved_only or not step.after or inv.counts.get(name) or f"story: {name}" in inv.unknown:
                continue
            if full.holds(name):
                without = replace(world, events=[event for event in world.events if event.name != name])
                self.without_steps[step.after] = puzzles.search(without, self.items, self.unknown)

    def _search(self, allowed: frozenset[str], puzzles: frozenset[str]) -> Search:
        key = allowed, puzzles
        if key not in self.searches:
            excluded = set(self.names) - allowed
            world = (
                replace(self.world, events=[event for event in self.world.events if event.name not in excluded])
                if excluded
                else self.world
            )
            self.searches[key] = self.collector.search(
                world, self.items, self.unknown, excluded=frozenset(self.puzzle_names) - puzzles
            )
        return self.searches[key]

    def explain(self, location: Location, key: str) -> tuple[list[dict[str, Any]], list[str]]:
        """Minimise supplies and projected puzzles together, so alternatives cannot erase both explanations."""
        cached = (location.name, key)
        if cached in self.explanations:
            return self.explanations[cached]
        age = None if key == "either" else key
        needed, puzzles = frozenset(self.names), frozenset(self.puzzle_names)
        if (needed or puzzles) and self._search(frozenset(), frozenset()).can_access(location, age):
            needed, puzzles = frozenset(), frozenset()
        else:
            for name in self.names:
                without = needed - {name}
                if self._search(without, puzzles).can_access(location, age):
                    needed = without
            for name in self.puzzle_names:
                without = puzzles - {name}
                if self._search(needed, without).can_access(location, age):
                    puzzles = without
        result = []
        for name in self.names:
            if name not in needed:
                continue
            sources = []
            first_source = self._search(needed - {name}, puzzles)
            for event in self.world.events:
                if event.name != name:
                    continue
                # The proof chooses a usable source, not a new age limit on the shelf or drop.
                if not first_source.can_access(event):
                    continue
                source = self.originals.get(id(event), event)
                ages = [a for a in (CHILD, ADULT) if first_source.can_access(source, a)]
                if ages:
                    detail = {"region": event.region, "ages": ages, "rule": event.rule.text}
                    if purchase := self.purchases.get(id(event)):
                        detail["purchase"] = {**purchase, "budget": self.budget}
                    sources.append(detail)
            result.append({"item": name, "sources": sources})
        self.explanations[cached] = (
            result,
            [self.collector.after[name] for name in self.puzzle_names if name in puzzles],
        )
        return self.explanations[cached]

    def adjustments(self, location: Location, key: str) -> list[str]:
        """Held credit that makes this route possible but the seed's own source policy would not count."""
        if not self.adjusted:
            return []
        if self._unadjusted is None:
            self._unadjusted = self.collector.search(
                self.world, [name for name in self.items if name not in self.adjusted], self.unknown
            )
        return [] if self._unadjusted.can_access(location, None if key == "either" else key) else sorted(self.adjusted)


class _RestockLogic:
    """Saved quantities versus reachable replenishment; never collect shuffled placements or invent stock."""

    def __init__(
        self, world: World, inv: Inventory, purchases: Mapping, prices: Mapping, puzzles: silver.Collection
    ) -> None:
        self.inv, self.purchases, self.prices = inv, dict(purchases), dict(prices)
        self.collector = puzzles
        self.refills = load_mapping().restock
        # Unread stock is not a known shortage; retain its existing reachable-source assumptions.
        self.events = {
            event for entry in self.refills.values() if entry["unknown"] not in inv.unknown for event in entry["events"]
        }
        seller = world.locations.get("ZR Magic Bean Salesman")
        if (
            seller is not None
            and inv.bean_seller_vanilla
            and seller.vanilla == "Buy Magic Bean"
            and inv.bean_sales is not None
            and 0 <= inv.bean_sales < 10
        ):
            event = Event("Magic Bean", seller.region, seller.rule, seller.source)
            purchase = {"location": seller.name, "shop": "Magic Bean seller", "price": 10 * (inv.bean_sales + 1)}
            self.purchases[id(event)] = purchase
            self.prices[seller.name] = purchase
            world = replace(world, events=[*world.events, event])
        resource_items = self.events | {entry["item"] for entry in self.refills.values()}
        # Starting consumables are not immortal: actual saved quantities replace the starting grant.
        start = tuple(
            name
            for name in world.start_items
            if name not in resource_items
            and not (world.items.get(name) and world.items[name].alias and world.items[name].alias[0] in resource_items)
        )
        self.world = replace(world, start_items=start) if start != world.start_items else world
        event_names = {event.name for event in world.events}
        self.available = frozenset(
            name
            for name, entry in self.refills.items()
            if entry["unknown"] not in inv.unknown
            and inv.counts.get(entry["item"], 0) < entry["count"]
            and event_names.intersection(entry["events"])
        )
        self.thresholds = sorted({entry["price"] for entry in self.prices.values()})
        if inv.rupees is not None and any(price > inv.rupees for price in self.thresholds):
            self.available |= {"rupees"}
        self.searches: dict[tuple[frozenset[str], int | None], Search] = {}
        self.source_logics: dict[frozenset[str], _SourceLogic] = {}
        self.routes: dict[tuple[str, str], frozenset[str]] = {}
        self.explanations: dict[tuple[str, str], list[dict[str, Any]]] = {}
        self.held = frozenset(
            name
            for name, entry in self.refills.items()
            if entry["unknown"] not in inv.unknown and inv.counts.get(entry["item"], 0) >= entry["count"]
        )
        if inv.rupees is not None and inv.rupees > 0:
            self.held |= {"rupees"}
        self.held_searches: dict[tuple[frozenset[str], int | None], Search] = {}
        self.projections: dict[tuple[Search, str], age_steps.Routes] = {}
        self.views: dict[Search, _RestockLogic] = {}
        self.originals: dict[int, Event] = {}

    def projection(self, search: Search, age: str, *, extra: str | None = None) -> age_steps.Routes:
        key = search, age
        if key not in self.projections:
            items = search_items(self.inv, search.world)
            if extra:
                items.append(extra)
            self.projections[key] = age_steps.Routes(
                search,
                age,
                items,
                self.inv.receipts,
                self.collector,
                self.inv.unknown,
                self.inv.passages,
                load_mapping().age_actions,
            )
        return self.projections[key]

    def view(self, proof: Search) -> "_RestockLogic":
        """Keep the proof's receipts and producer restrictions while removing supplies, never vice versa."""
        full = self.search(self.available)
        if proof is full:
            return self
        if proof not in self.views:
            purchases, originals = {}, {}
            for old, new in zip(full.world.events, proof.world.events, strict=True):
                if id(old) in self.purchases:
                    purchases[id(new)] = self.purchases[id(old)]
                if old is not new:
                    originals[id(new)] = old
            # This world already includes the finite seller at the saved price.
            inv = replace(self.inv, bean_seller_vanilla=False)
            view = _RestockLogic(proof.world, inv, purchases, self.prices, self.collector)
            view.originals = originals
            budget = None if "rupees" in view.available else inv.rupees
            view.searches[view.available, budget] = proof
            self.views[proof] = view
        return self.views[proof]

    def search(self, allowed: frozenset[str], *, budget: int | None = None) -> Search:
        if budget is None and "rupees" not in allowed:
            budget = self.inv.rupees
        key = allowed, budget
        if key not in self.searches:
            supplies = {event for name in allowed if name in self.refills for event in self.refills[name]["events"]}
            events = [
                event
                for event in self.world.events
                if (event.name not in self.events or event.name in supplies)
                and (budget is None or id(event) not in self.purchases or self.purchases[id(event)]["price"] <= budget)
            ]
            world = replace(self.world, events=events) if events != self.world.events else self.world
            self.searches[key] = self.collector.search(world, search_items(self.inv, world), self.inv.unknown)
        return self.searches[key]

    def access(self, search: Search, location: Location, age: str, *, budget: int | None) -> bool:
        price = self.prices.get(location.name)
        return (price is None or budget is None or price["price"] <= budget) and search.can_access(
            location, None if age == "either" else age
        )

    def sources(self, allowed: frozenset[str]) -> _SourceLogic:
        if allowed not in self.source_logics:
            search = self.search(allowed)
            inv = replace(self.inv, rupees=None) if "rupees" in allowed else self.inv
            self.source_logics[allowed] = _SourceLogic(
                search.world, inv, search, self.purchases, self.collector, self.originals
            )
        return self.source_logics[allowed]

    def route(self, location: Location, age: str) -> frozenset[str]:
        key = location.name, age
        if key not in self.routes:
            needed = self.available
            for name in (*self.refills, "rupees"):
                if name in needed:
                    without = needed - {name}
                    budget = None if "rupees" in without else self.inv.rupees
                    if self.access(self.search(without), location, age, budget=budget):
                        needed = without
            self.routes[key] = needed
        return self.routes[key]

    def minimum_price(
        self, allowed: frozenset[str], location: Location, age: str, prices: list[int], *, held: bool = False
    ) -> int:
        low, high = 0, len(prices) - 1
        while low < high:
            mid = (low + high) // 2
            search = self.with_held(allowed, budget=prices[mid]) if held else self.search(allowed, budget=prices[mid])
            if self.access(search, location, age, budget=prices[mid]):
                high = mid
            else:
                low = mid + 1
        return prices[low]

    def explain(self, location: Location, age: str) -> list[dict[str, Any]]:
        key = location.name, age
        if key in self.explanations:
            return self.explanations[key]
        needed = self.route(location, age)
        result = []
        for name in (*self.refills, "rupees"):
            if name not in needed:
                continue
            if name == "rupees":
                prices = [price for price in self.thresholds if price > self.inv.rupees]
                result.append(
                    {
                        "item": "Rupees",
                        "held": self.inv.rupees,
                        "required": self.minimum_price(needed, location, age, prices),
                        "sources": [],
                        "note": "Earn rupees; the tracker has no modelled source.",
                    }
                )
                continue
            entry = self.refills[name]
            before = self.search(needed - {name})
            sources = []
            for event in self.world.events:
                if event.name not in entry["events"]:
                    continue
                if not before.can_access(event):
                    continue
                source = self.originals.get(id(event), event)
                ages = [a for a in (CHILD, ADULT) if before.can_access(source, a)]
                if ages:
                    detail = {"region": event.region, "ages": ages, "rule": event.rule.text}
                    if purchase := self.purchases.get(id(event)):
                        budget = None if "rupees" in needed else self.inv.rupees
                        if budget is not None and purchase["price"] > budget:
                            continue
                        detail["purchase"] = {
                            **purchase,
                            "budget": "wallet capacity" if budget is None else "saved rupees",
                        }
                    sources.append(detail)
            result.append(
                {
                    "item": entry["label"],
                    "held": self.inv.counts.get(entry["item"], 0),
                    "required": entry["count"],
                    "sources": sources,
                }
            )
        self.explanations[key] = result
        return result

    def with_held(self, allowed: frozenset[str], *, budget: int | None = None) -> Search:
        if budget is None:
            budget = self.inv.rupees if self.inv.rupees is None or "rupees" in allowed else 0
        key = allowed, budget
        if key not in self.held_searches:
            removed = {
                item
                for name, entry in self.refills.items()
                if name not in allowed
                for item in (entry["item"], *entry["events"])
            }
            counts = {item: count for item, count in self.inv.counts.items() if item not in removed}
            inv = replace(self.inv, counts=counts)
            world = self.search(frozenset(), budget=budget).world
            self.held_searches[key] = self.collector.search(world, search_items(inv, world), inv.unknown)
        return self.held_searches[key]

    def on_hand(self, location: Location, age: str) -> list[dict[str, Any]]:
        """One sufficient held-supply route; alternatives do not hide a dependency on consumables altogether."""
        needed = self.held
        for name in (*self.refills, "rupees"):
            if name not in needed:
                continue
            without = needed - {name}
            budget = self.inv.rupees if self.inv.rupees is None or "rupees" in without else 0
            if self.access(self.with_held(without), location, age, budget=budget):
                needed = without
        result = []
        for name in (*self.refills, "rupees"):
            if name not in needed:
                continue
            if name == "rupees":
                prices = [price for price in self.thresholds if 0 < price <= self.inv.rupees]
                result.append(
                    {
                        "item": "Rupees",
                        "held": self.inv.rupees,
                        "required": self.minimum_price(needed, location, age, prices, held=True),
                        "sources": [],
                    }
                )
            else:
                entry = self.refills[name]
                result.append(
                    {
                        "item": entry["label"],
                        "held": self.inv.counts[entry["item"]],
                        "required": entry["count"],
                        "sources": [],
                    }
                )
        return result


@cache
def _stock_releases() -> dict[str, dict[str, str]]:
    with shops.SHOPS_TOML.open("rb") as stream:
        return tomllib.load(stream)["availability"]


def _stock_rules(world: World) -> dict[str, tuple[Rule, str]]:
    """Compile the catalog's existing stock-release rules for guidance, never for the search."""
    releases = {
        name: row
        for name, row in _stock_releases().items()
        if row.get("after") and name in world.locations and world.locations[name].type == "Shop"
    }
    if not releases:
        return {}
    spec = world_spec()
    helpers = (load_spec() if spec is None else spec).get("helpers", {})
    compiler = Compiler(
        ItemFacts(
            frozenset(world.items),
            tuple(name for name, item in world.items.items() if item.bottle),
            tuple(name for name, item in world.items.items() if item.medallion),
            tuple(name for name, item in world.items.items() if item.stone),
        ),
        {name: value if isinstance(value, str) else value["rule"] for name, value in helpers.items()},
        world.settings,
    )
    result = {}
    for name, row in releases.items():
        try:
            rule = compiler.compile(row["rule"], world.locations[name].region, "tracker shelf release")
        except RuleError:
            # Guidance is optional: a handmade/partial world's unknown name must not prevent seed loading.
            continue
        result[name] = (rule, row["after"])
    return result


def _stock_hint(entry: Mapping[str, Any], search: Search, rule: Rule, after: str) -> dict[str, list[str]]:
    """Only an unmet release, for the viewed age; wallet/route failures must not invent a story blocker."""
    flags = entry.get("in_logic")
    if not flags:
        return {}
    unmet = {age: not rule(search.inventory(age), age, ALL_TIMES) for age in (CHILD, ADULT)}
    notes = {age: [after] for age in (CHILD, ADULT) if not flags[age] and unmet[age]}
    region = search.world.locations[entry["id"]].region
    reachable = [age for age in (CHILD, ADULT) if search.can_reach(region, age)]
    if not flags["either"] and reachable and all(unmet[age] for age in reachable):
        notes["either"] = [after]
    return notes


def _story_world(world: World, mapping: Mapping_) -> World:
    """Keep saved downstream gates separate from a reachable encounter's own rewards and exits."""
    gates = {name: step for name, step in mapping.story.items() if step.saved_only}
    projected = {
        event.name: f"Tracker reachable: {event.name}"
        for event in world.events
        if event.name in gates and event.region in gates[event.name].local_regions
    }
    local: dict[str, dict[str, str]] = {}
    for name, alias in projected.items():
        for region in gates[name].local_regions:
            local.setdefault(region, {})[name] = alias
    compiler = None

    class EncounterReferences(ast.NodeTransformer):
        def __init__(self, aliases: Mapping[str, str]) -> None:
            self.aliases = aliases
            self.changed = False

        def visit_Constant(self, node: ast.Constant) -> ast.expr:
            if isinstance(node.value, str) and node.value in self.aliases:
                self.changed = True
                # Saved completion still suffices if the player has since spent the fight's supplies.
                return ast.BoolOp(op=ast.Or(), values=[node, ast.Constant(self.aliases[node.value])])
            return node

    def encounter(rule: Rule, region: str) -> Rule:
        nonlocal compiler
        aliases = local.get(region)
        if not aliases or rule.reads is not None and not aliases.keys() & rule.reads:
            return rule
        references = EncounterReferences(aliases)
        tree = references.visit(ast.parse(rule.text, mode="eval"))
        if not references.changed:
            return rule
        if compiler is None:
            spec = world_spec()
            helpers = (load_spec() if spec is None else spec).get("helpers", {})
            compiler = Compiler(
                ItemFacts(
                    frozenset(world.items),
                    tuple(name for name, item in world.items.items() if item.bottle),
                    tuple(name for name, item in world.items.items() if item.medallion),
                    tuple(name for name, item in world.items.items() if item.stone),
                ),
                {name: value if isinstance(value, str) else value["rule"] for name, value in helpers.items()},
                world.settings,
            )
            # Preserve the existing here()/at() identities, as in the tracker's bean projection.
            for event in world.events:
                if event.source == "here()/at()":
                    compiler.compile(f"at({event.region!r}, {event.rule.text})", None, "tracker story registry")
            compiler.take_subrules()
        return compiler.compile(ast.unparse(tree), region, "tracker encounter")

    events = {}
    for event in world.events:
        if event.name in gates:
            if event.name in projected:
                events[id(event)] = replace(event, name=projected[event.name])
        else:
            rule = encounter(event.rule, event.region)
            events[id(event)] = event if rule is event.rule else replace(event, rule=rule)
    locations = world.locations
    for name, location in world.locations.items():
        rule = encounter(location.rule, location.region)
        if rule is not location.rule:
            if locations is world.locations:
                locations = dict(locations)
            locations[name] = replace(location, rule=rule)
    regions = world.regions
    for name, region in world.regions.items():
        if name not in local and not any(event.name in gates for event in region.events):
            continue
        exits = []
        for exit in region.exits:
            rule = encounter(exit.rule, name)
            exits.append(exit if rule is exit.rule else replace(exit, rule=rule))
        region_events = [events[id(event)] for event in region.events if id(event) in events]
        region_locations = [locations[location.name] for location in region.locations]
        if exits != region.exits or region_events != region.events or region_locations != region.locations:
            if regions is world.regions:
                regions = dict(regions)
            regions[name] = replace(region, exits=exits, events=region_events, locations=region_locations)
    return replace(world, events=list(events.values()), regions=regions, locations=locations)


def _collection_ages(world: World) -> dict[str, str]:
    """Which ages could collect each check, ignoring inventory shortages but not world or age restrictions.

    Saturate logical counters before the first expansion, including the separate pre-return child view.
    Derive events (including here/at) through the normal search: an adult prerequisite does not mean an
    adult can collect the check. No placements, save reads or changes to the live search.
    """
    full = Search(world)
    # Some event-typed names (e.g. Scarecrow Song) can also come directly from a save.
    names = load_mapping().logic_names()
    names.update(name for name, item in world.items.items() if item.type != "Event")
    full.counts.update((name, sys.maxsize) for name in names)
    if full._child_counts is not full.counts:
        full._child_counts.update(full.counts)
    result = {}
    for name, location in world.locations.items():
        child = full.can_access(location, CHILD)
        adult = full.can_access(location, ADULT)
        result[name] = "both" if child and adult else CHILD if child else ADULT if adult else "neither"
    return result


class SeedLogic:
    """One loaded seed's logic, kept by the tracker session for as long as the seed stays loaded. The search is
    rebuilt only when the inventory changes (3.5)."""

    def __init__(self, loaded: LogicWorld) -> None:
        self.loaded = loaded
        self._key: str | None = None
        self._search: Search | None = None
        self._vanilla: tuple[tuple[VanillaRow, _Reading], ...] | None = None
        self._restock: _RestockLogic | None = None
        self._bean_key: frozenset[str] | None = None
        self._bean_world: World | None = None
        world = loaded.world
        self._stock = _stock_rules(world) if world is not None else {}
        self._collection_ages = _collection_ages(world) if world is not None else {}
        mapping = load_mapping()
        self._puzzles = (
            silver.Collection(
                world,
                {name: (puzzle.count, puzzle.after) for name, puzzle in mapping.silver_rupees.items()},
                shuffled=loaded.settings is not None
                and any(
                    world.locations[name].type == "SilverRupee" for name in shuffled_locations(world, loaded.settings)
                ),
            )
            if world is not None
            else None
        )
        self._gates = {
            name: step.after or name
            for name, step in mapping.story.items()
            if step.saved_only and world is not None and any(event.name == name for event in world.events)
        }
        self._purchases: dict[int, dict[str, Any]] = {}
        self._prices: dict[str, dict[str, Any]] = {}
        gated_world = _story_world(world, mapping) if self._gates else world
        events = list(gated_world.events) if gated_world is not None else []
        if world is not None and loaded.settings is not None:
            # Use the same native copies and pricing function as world.shops; never inspect shuffled placements.
            slots: dict[str, shops.Slot] = {}
            for slot in shops.load():
                if slot.location not in slots or slot.price > slots[slot.location].price:
                    slots[slot.location] = slot
            reads = logic_reads(world)
            for name, slot in slots.items():
                location = world.locations.get(name)
                if location is None or location.n64_only or location.type != "Shop":
                    continue
                price = shop_price(
                    slot.shop,
                    slot.vanilla_item,
                    slot.price,
                    shuffled="Shop" in loaded.settings.shuffle and not location.keep_vanilla,
                    policy=loaded.settings.shop_prices,
                    cheap_shield=loaded.settings.cheap_deku_shield,
                )
                self._prices[name] = {"location": name, "shop": slot.shop, "price": price}
                if (
                    "Shop" in loaded.settings.shuffle
                    or location.vanilla not in world.items
                    or reads is not None
                    and location.vanilla not in reads
                ):
                    continue
                event = Event(location.vanilla, location.region, location.rule, location.source)
                events.append(event)
                # Identity joins local provenance only; the exposed location ID is still its stable world name.
                self._purchases[id(event)] = {"location": name, "shop": slot.shop, "price": price}
        self._world = replace(gated_world, events=events) if self._purchases else gated_world
        self._after_searches: dict[str, Search] | None = None

    def vanilla(self, seed: Seed) -> tuple[VanillaRow, ...]:
        """The seed's vanilla rows, built once per loaded seed (8.1); none while logic is unavailable."""
        return tuple(row for row, _ in self._vanilla_readings(seed))

    def _vanilla_readings(self, seed: Seed) -> tuple[tuple[VanillaRow, _Reading], ...]:
        """Each vanilla row with how the inventory shows its item, both built once per loaded seed: save polls only
        compare counts."""
        if not self.loaded.available:
            return ()
        if self._vanilla is None:
            world, mapping = self.loaded.world, load_mapping()
            known, sources = mapping.logic_names(), _unknown_sources(mapping)
            self._vanilla = tuple((row, _reading(row.item, world, known, sources)) for row in vanilla_rows(seed, world))
        return self._vanilla

    def search(self, inv: Inventory) -> Search:
        """The search for this inventory, fed as the generator feeds assumed items (D16)."""
        key = inv.as_json()
        if self._search is None or key != self._key:
            if inv.planted_beans != self._bean_key:
                spec = world_spec()
                self._bean_world = beans.held_world(
                    self._world, inv.planted_beans, None if spec is None else spec.get("helpers", {})
                )
                self._bean_key = inv.planted_beans
            self._restock = _RestockLogic(self._bean_world, inv, self._purchases, self._prices, self._puzzles)
            self._key, self._search = key, self._restock.search(frozenset())
            self._after_searches = None
        return self._search

    def _after_events(
        self, checks: list[dict[str, Any]], inv: Inventory, totals: Mapping[str, int]
    ) -> dict[str, list[str]]:
        """One read-but-undone saved event alone makes at least one otherwise closed check reachable."""
        if all(totals.values()):
            return {}
        open_checks = [
            self._search.world.locations[entry["id"]]
            for entry in checks
            if entry["collected"] is not True and not entry.get("marked") and not entry.get("skipped")
        ]
        if not open_checks:
            return {}
        if self._after_searches is None:
            world = self._search.world
            items = search_items(inv, world)
            unknown = set(inv.unknown)
            self._after_searches = {
                name: self._puzzles.search(world, [*items, name], inv.unknown)
                for name in self._gates
                if not inv.counts.get(name) and f"story: {name}" not in unknown
            }
        return {
            key: [
                self._gates[name]
                for name, search in self._after_searches.items()
                if not totals[key]
                and any(
                    self._restock.access(search, location, key, budget=inv.rupees)
                    and (key == "either" or self._restock.projection(search, key, extra=name).visible(location))
                    for location in open_checks
                )
            ]
            for key in AGE_KEYS
        }

    def annotate(
        self,
        state: dict[str, Any],
        seed: Seed,
        save: save_format.Save | None,
        marked: frozenset[str] = frozenset(),
        skipped: frozenset[str] = frozenset(),
    ) -> None:
        """Add ``state["logic"]`` and, while logic is available, each open check's ``in_logic`` and each area's
        ``in_logic`` counts. Open: not collected, not marked done (D5) and not skipped (round 21). Vanilla rows get
        ``markable``/``marked`` and ``skippable``/``skipped`` as the seed's own checks do."""
        logic: dict[str, Any] = {
            "available": self.loaded.available,
            "reason": self.loaded.reason,
            "unknown_items": [],
            "save_age": save_age(save),
        }
        state["logic"] = logic
        if not self.loaded.available:  # no vanilla rows either, and no other field added (1.3, 8.1)
            return
        world = self.loaded.world
        if self._puzzles.reason:
            logic["silver_rupees_reason"] = self._puzzles.reason
        if state.get("show_locations") and (entrances := entrance_metadata(world)) is not None:
            state["entrances"] = entrances
        inv = inventory(seed, save, world)
        logic["unknown_items"] = list(inv.unknown)
        search = self.search(inv)
        for area in state["areas"]:
            area["in_logic"], area["restock"] = _flag_open(area["checks"], self._restock)
        grouped: dict[str, list[dict[str, Any]]] = {}
        bracelet_owned = (_Reader(save).stock("Armor_Child_Gauntlet_Goron") or 0) > 0
        for row, reading in self._vanilla_readings(seed):
            collected, reason = _collected(row, inv, reading, save)
            empty = (
                row.location == "GC Darunias Joy"
                and row.item == "Goron Bracelet"
                and bracelet_owned
                and collected is not True
            )
            if empty:
                collected = True
            entry: dict[str, Any] = {
                "id": row.location,
                "label": row.label,
                "where": row.where,
                "kind": row.kind,
                "dungeon": row.dungeon,
                "collected": collected,
                "basis": (seeds.TRACK if row.track else "inventory") if collected is not None else None,
                "vanilla": True,
                "item": row.item,
                "item_label": row.item_label,
            }
            if empty:
                entry["empty"] = True
                entry["basis"] = "empty_bonus"
            if collected is None:
                entry["reason"] = reason
            if collected is None or (collected is False and any(not flag.accepted for flag in row.track)):
                entry["markable"] = True  # as for the seed's own `?` checks (tracker.state.markable)
                if row.location in marked:
                    entry["marked"] = True
            skip_fields(entry, skipped)
            grouped.setdefault(row.area, []).append(entry)
        state["vanilla_areas"] = []
        for name, checks in grouped.items():
            now, restock = _flag_open(checks, self._restock)
            state["vanilla_areas"].append(
                {
                    "name": name,
                    "collected": sum(c["collected"] is True for c in checks),
                    "total": len(checks),
                    "unknown": sum(c["collected"] is None for c in checks),
                    "marked": sum(c.get("marked", False) for c in checks),
                    "skipped": sum(c.get("skipped", False) for c in checks),
                    "in_logic": now,
                    "restock": restock,
                    "checks": checks,
                }
            )
        for area in (*state["areas"], *state["vanilla_areas"]):
            after = self._after_events(area["checks"], inv, area["in_logic"])
            if any(after.values()):
                area["after_events"] = after
            for entry in area["checks"]:
                if "in_logic" not in entry:
                    continue
                entry["collectible_as"] = self._collection_ages[entry["id"]]
                if entry["id"] in self._stock:
                    rule, after = self._stock[entry["id"]]
                    notes = _stock_hint(entry, search, rule, after)
                    if notes:
                        entry["stock_release"] = notes


def _flag_open(checks: list[dict[str, Any]], restock: _RestockLogic) -> tuple[dict[str, int], dict[str, int]]:
    """Use the same saved inventory for the current, restocked and age-restricted searches."""
    search = restock.search(frozenset())
    totals, conditional = dict.fromkeys(AGE_KEYS, 0), dict.fromkeys(AGE_KEYS, 0)
    potential = None
    for entry in checks:
        hidden = entry.get("marked") or entry.get("skipped")
        if entry["collected"] is True or (hidden and entry["collected"] is not False):
            continue
        if potential is None:
            potential = restock.search(restock.available) if restock.available else search
        location: Location = restock.world.locations[entry["id"]]
        now = {key: restock.access(search, location, key, budget=restock.inv.rupees) for key in AGE_KEYS}
        budget = None if "rupees" in restock.available else restock.inv.rupees
        middle = {key: not now[key] and restock.access(potential, location, key, budget=budget) for key in AGE_KEYS}
        flags = {key: now[key] or middle[key] for key in AGE_KEYS}
        views = {"either": restock}
        for age in (CHILD, ADULT):
            if not flags[age]:
                continue
            routes = restock.projection(potential, age)
            first = routes.first(location)
            if first:
                if not hidden:
                    entry.setdefault("after_steps", {}).setdefault(age, []).append(first)
                    entry["after_steps"].setdefault("either", []).append(first)
                if first["blocked"]:
                    now[age] = middle[age] = flags[age] = False
                    continue
            if not hidden:
                view = views[age] = restock.view(routes.proof(first))
                now[age] = view.access(view.search(frozenset()), location, age, budget=restock.inv.rupees)
                middle[age] = not now[age]
        if hidden:
            # Marks and skips only hide rows; they never feed inventory. Reuse the open-row test for review.
            entry["would_be_in_logic"] = flags
            continue
        entry["in_logic"], entry["reachable_now"], entry["restock"] = flags, now, middle
        assumed, adjusted, requirements, held, puzzles = {}, {}, {}, {}, {}
        for key in AGE_KEYS:
            if not flags[key]:
                continue
            view = views[key]
            allowed = view.route(location, key) if middle[key] else frozenset()
            sources = view.sources(allowed)
            assumed[key], puzzles[key] = sources.explain(location, key)
            adjusted[key] = sources.adjustments(location, key)
            for phrase, without in sources.without_steps.items():
                steps = entry.get("after_steps", {}).get(key, ())
                named = any(isinstance(s, dict) and s["step"] == phrase for s in steps)
                if not named and not without.can_access(location, None if key == "either" else key):
                    entry.setdefault("after_steps", {}).setdefault(key, []).append(phrase)
            if middle[key]:
                requirements[key] = view.explain(location, key)
            else:
                held[key] = view.on_hand(location, key)
        if any(assumed.values()):
            entry["assumed_sources"] = assumed
        if any(adjusted.values()):
            entry["tracker_adjustments"] = adjusted
        if any(puzzles.values()):
            entry["after_puzzles"] = puzzles
        if requirements:
            entry["restock_requirements"] = requirements
        if any(held.values()):
            entry["supplies_on_hand"] = held
        for key, value in flags.items():
            totals[key] += value
        for key in AGE_KEYS:
            conditional[key] += middle[key] or bool(assumed.get(key))
    return totals, conditional
