"""Reachability: which regions, locations and events a player holding some items can get to, for each age.

Child and adult share collected items only after the world's return gate opens. Before then the child view
contains only starting items and checks/events reachable without adult finds: an exhaustive pre-pull prefix,
not a second simultaneous player. Adult can use that prefix plus adult finds. Once the completion event holds
and adult reaches the return pedestal, both views share inventory again. Worlds without a return gate retain
OoT Randomizer's unrestricted two-age search. Time of day spreads through region exits as before.
"""

from collections.abc import Callable, Iterable, Mapping
from typing import NamedTuple

from clawshot.world.model import Event, Exit, Location, Region, World
from clawshot.world.rules import ADULT, AGES, ALL_TIMES, CHILD, DAY, NIGHT, Rule


class Search:
    """The search over a growing item set. Collecting only ever adds, so each update resumes where the last
    stopped: nothing reached is visited again, and an exit or event that failed is tried again only once a count
    its rule reads (``Rule.reads``) has grown, or, for an event, once its region is reached at a new age or time."""

    def __init__(self, world: World, items: Iterable[str] = ()) -> None:
        self.world = world
        self.counts: dict[str, int] = {}
        self._count_caps: dict[str, int] = {}
        self.reached: dict[str, dict[str, int]] = {CHILD: {}, ADULT: {}}
        self._return_gate = world.age_return
        self._return_open = self._return_gate is None
        self._child_counts: dict[str, int] = self.counts if self._return_open else {}
        # Progressive items with fixed tiers (Item.tier): per inventory view, [genuine copies + other additions,
        # highest fixed tier held]. The item's count is the larger of the two.
        self._tiered = frozenset(item.alias[0] for item in world.items.values() if item.tier and item.alias)
        self._copy_only_counters = (
            frozenset(world.progressive.values()).difference(world.progressive)
            if world.progressive_copies_only
            else frozenset()
        )
        self._levels: dict[str, list[int]] = {}
        self._child_levels: dict[str, list[int]] = self._levels if self._return_open else {}
        self._child_collected: set[str] = set()
        self._starting_child = world.settings.get("starting_age", CHILD) == CHILD
        self._adult_enabled = True
        self._placements: Mapping[str, str] | None = None
        self.collected: set[str] = set()
        """Locations whose item has been collected (by :meth:`collect_spheres`)."""
        self._pending: dict[str, list[tuple[Exit, int]]] = {age: [] for age in AGES}
        self._held: set[str] = set()
        self._events_todo: list[Event] = list(world.events)  # events to try, in world order
        # Failed exits, events and (in collect_spheres) locations wait ("park") for a count their rule reads (an item
        # or event name) to grow, events and locations also for their region to be reached at a new age or time. A
        # parked entry is listed under each of those names with the token it was parked with; waking it by one name
        # makes the other listings stale. Keys are ids of the world's exits, events and locations.
        self._by_count: dict[str, list[tuple[int, tuple, object]]] = {}
        self._by_region: dict[str, list[tuple[int, tuple, object]]] = {}
        self._parked: dict[tuple, int] = {}  # key -> token of its current parking
        self._token = 0
        self._call = 0  # collect_spheres calls so far
        self._spots_todo: list[_Spot] = []
        self._dirty = True
        start = world.regions[world.start]
        for age in AGES:
            self._reach(age, start, ALL_TIMES if start.time_passes else world.start_tod)
        for item in (*world.start_items, *items):
            self.collect(item)
        self._initial_counts = dict(self.counts)

    @classmethod
    def child_only(cls, world: World, items: Iterable[str] = ()) -> "Search":
        """A child-only collection proof: adult regions, events and finds cannot supply prerequisites."""
        search = cls(world, items)
        search._starting_child = True
        search._adult_enabled = False
        return search

    @classmethod
    def adult_after_pull(cls, world: World, items: Iterable[str] = ()) -> "Search":
        """An actual adult phase: no further child collection until return, with the pull already performed."""
        search = cls(world, items)
        search._starting_child = False
        search.collect(world.age_pull_event)
        return search

    def collect(self, name: str) -> None:
        """Add an externally supplied/assumed item to both inventory views."""
        self._collect_item(name, child=True, global_item=True)

    def _collect_item(self, name: str, *, child: bool, global_item: bool) -> None:
        # A few fixed base items share their name with the logical counter
        # (Bow, Slingshot, Bomb Bag). In copy-only worlds that name is reserved
        # for additions from raw-copy aliases, not native bonus acquisitions.
        if name in self._copy_only_counters:
            return
        item = self.world.items.get(name)
        views = []
        if global_item:
            views.append((self.counts, self._levels, self._add))
        if child and self._child_counts is not self.counts:
            views.append((self._child_counts, self._child_levels, self._add_child))
        for counts, levels, add in views:
            self._grant(counts, levels, add, name, 1)
            if item is None or item.alias is None:
                continue
            key, count = item.alias
            if item.tier:
                level = self._level(counts, levels, key)
                level[1] = max(level[1], count)
                self._raise_level(counts, add, key, level)
            else:
                self._grant(counts, levels, add, key, count)
        self._dirty = True

    def _grant(
        self,
        counts: dict[str, int],
        levels: dict[str, list[int]],
        add: Callable[[str, int], None],
        name: str,
        count: int,
    ) -> None:
        """Add ``count`` of ``name``; for a progressive item with fixed tiers, to its additive part only."""
        if name in self._tiered:
            level = self._level(counts, levels, name)
            level[0] += count
            self._raise_level(counts, add, name, level)
        else:
            add(name, count)

    @staticmethod
    def _level(counts: Mapping[str, int], levels: dict[str, list[int]], name: str) -> list[int]:
        # Raw counts set directly (an inventory search's mandatory minima) are the additive part.
        return levels.setdefault(name, [counts.get(name, 0), 0])

    @staticmethod
    def _raise_level(counts: Mapping[str, int], add: Callable[[str, int], None], name: str, level: list[int]) -> None:
        missing = max(level) - counts.get(name, 0)
        if missing > 0:
            add(name, missing)

    # the search

    def _add(self, name: str, count: int) -> None:
        value = self.counts.get(name, 0) + count
        if name in self._count_caps:
            value = min(value, self._count_caps[name])
        if value == self.counts.get(name, 0):
            return
        self.counts[name] = value
        self._wake(self._by_count.pop(name, ()))

    def _add_child(self, name: str, count: int) -> None:
        value = self._child_counts.get(name, 0) + count
        if name in self._count_caps:
            value = min(value, self._count_caps[name])
        if value == self._child_counts.get(name, 0):
            return
        self._child_counts[name] = value
        self._wake(self._by_count.pop(name, ()))

    def _child_active(self) -> bool:
        return self._starting_child or self._return_open

    def _open_return(self) -> bool:
        if self._return_open:
            return False
        event, region = self._return_gate
        if not self.counts.get(event, 0) or region not in self.reached[ADULT]:
            return False
        previous = self._child_counts
        self._child_counts = self.counts
        self._child_levels = self._levels
        self._return_open = True
        for name, count in self.counts.items():
            if count > previous.get(name, 0):
                self._wake(self._by_count.pop(name, ()))
        return True

    def _park(self, key: tuple, entry: object, counts: Iterable[str], region: str | None = None) -> None:
        """Park ``entry`` under ``key`` (stable for the search: ids of the world's exits and events)."""
        self._token += 1
        token = self._parked[key] = self._token
        for name in counts:
            self._by_count.setdefault(name, []).append((token, key, entry))
        if region is not None:
            self._by_region.setdefault(region, []).append((token, key, entry))

    def _wake(self, listed: Iterable[tuple[int, tuple, object]]) -> None:
        for token, key, entry in listed:
            if self._parked.get(key) != token:
                continue  # stale: woken already by another name
            del self._parked[key]
            if isinstance(entry, _Spot):
                if entry.call == self._call:
                    self._spots_todo.append(entry)
            elif isinstance(entry, Event):
                self._events_todo.append(entry)
            else:
                exit, tod = entry  # type: ignore[misc]
                self._pending[key[0]].append((exit, tod))

    def _reach(self, age: str, region: Region, tods: int) -> None:
        reached = self.reached[age]
        known = reached.get(region.name, 0)
        new = tods & ~known
        if not new:
            return
        reached[region.name] = known | new
        pending = self._pending[age]
        for bit in (DAY, NIGHT):
            if new & bit:
                pending.extend((exit, bit) for exit in region.exits)
        self._wake(self._by_region.pop(region.name, ()))

    def _expand(self, age: str) -> None:
        if age == CHILD and not self._child_active() or age == ADULT and not self._adult_enabled:
            return
        queue = self._pending[age]  # _reach and _add append to this same list while we walk it
        reached = self.reached[age]
        failed: list[tuple[Exit, int]] = []
        while queue:
            exit, tod = queue.pop()
            target = self.world.regions.get(exit.target)
            if target is None:
                continue
            tods = ALL_TIMES if target.time_passes else (target.provides_time or tod)
            if not tods & ~reached.get(target.name, 0):
                continue
            counts = self._child_counts if age == CHILD else self.counts
            if exit.rule.fn(counts, age, tod):
                self._reach(age, target, tods)
            elif exit.rule.reads is None:
                failed.append((exit, tod))  # what it reads is not known: try again at every update
            else:
                self._park((age, id(exit), tod), (exit, tod), exit.rule.reads)
        queue.extend(failed)

    def _passes(self, region: str, rule: Rule) -> bool:
        return any(self._passes_age(region, rule, age) for age in AGES)

    def _passes_age(self, region: str, rule: Rule, age: str) -> bool:
        if age == CHILD and not self._child_active() or age == ADULT and not self._adult_enabled:
            return False
        counts = self._child_counts if age == CHILD else self.counts
        known = self.reached[age].get(region, 0)
        return bool(known & DAY and rule.fn(counts, age, DAY) or known & NIGHT and rule.fn(counts, age, NIGHT))

    def _collect_events(self) -> bool:
        todo, self._events_todo = self._events_todo, []
        new = False
        for event in todo:
            if event.name in self._held and (self._return_open or self._child_counts.get(event.name, 0)):
                continue
            child = self._passes_age(event.region, event.rule, CHILD)
            adult = self._passes_age(event.region, event.rule, ADULT)
            if child or adult:
                self._held.add(event.name)
                if self.counts.get(event.name, 0) < 1:
                    self._add(event.name, 1)
                    new = True
                if child and self._child_counts is not self.counts and not self._child_counts.get(event.name, 0):
                    self._add_child(event.name, 1)
                    new = True
                if not self._return_open and not child:
                    self._park((id(event),), event, event.rule.reads or (), event.region)
            elif event.rule.reads is None:
                self._events_todo.append(event)  # not known what it reads: try again at every update
            elif any(event.region in self.reached[age] for age in AGES):
                self._park((id(event),), event, event.rule.reads, event.region)
            else:
                self._park((id(event),), event, (), event.region)  # nothing to test until its region is reached
        return new

    def update(self) -> None:
        """Reach every region and do every event the current items allow."""
        if not self._dirty:
            return
        while True:
            for age in AGES:
                self._expand(age)
            new_events = self._collect_events()
            if not self._open_return() and not new_events:
                break
        self._dirty = False

    # questions
    def inventory(self, age: str) -> Mapping[str, int]:
        """Logical item/event counts usable by this age, including the independent child prefix."""
        self.update()
        return self._child_counts if age == CHILD else self.counts

    def can_reach(self, region: str, age: str | None = None) -> bool:
        self.update()
        return any(region in self.reached[a] for a in ((age,) if age else AGES))

    def regions(self, age: str) -> list[str]:
        """Regions reachable as ``age``, in world order."""
        self.update()
        return [name for name in self.world.regions if name in self.reached[age]]

    def holds(self, event: str) -> bool:
        self.update()
        return event in self._held

    def can_access(self, location: Location, age: str | None = None) -> bool:
        self.update()
        if age is None:
            return self._passes(location.region, location.rule)
        return self._passes_age(location.region, location.rule, age)

    def locations(self, age: str | None = None) -> list[str]:
        """Locations reachable (as ``age``, or as either), in world order."""
        return [name for name, loc in self.world.locations.items() if self.can_access(loc, age)]

    def won(self) -> bool:
        self.update()
        if not self.world.goal(self.counts, None, self.world.start_tod):
            return False
        return self._placements is None or self.return_safe(self._placements)

    def return_safe(self, placements: Mapping[str, str]) -> bool:
        """Prove the earliest pull can return, without assuming optional child loot.

        Start inventory is always available. Other counts are granted only when capping that count prevents
        the actual seed's child-only search from reaching the pull. The minima account for prerequisites
        of items on the route, not just the final door predicate.
        """
        if self._return_gate is None or not self.world.settings.get("age_return_guarantee", False):
            return True
        event = self.world.age_pull_event
        self.update()
        if not self.counts.get(event, 0):
            return True  # a partial/child-only goal that never reaches a first pull
        mandatory = self.mandatory_pull_inventory(placements)
        mandatory[event] = 1
        proof = self._inventory_search(mandatory, child=False)
        proof.collect_spheres(placements)
        return proof._return_open

    def _inventory_search(self, counts: Mapping[str, int], *, child: bool) -> "Search":
        # Raw logical counts already include aliases: do not collect them a second time.
        search = Search(self.world)
        search.counts = dict(counts)
        search._child_counts = dict(counts)
        search._levels, search._child_levels = {}, {}
        search._starting_child = child
        search._adult_enabled = not child
        return search

    def mandatory_pull_inventory(self, placements: Mapping[str, str]) -> dict[str, int]:
        """A conservative mandatory-count intersection, accounting for the actual seed's child routes.

        Cap each acquired item and declared event count in a child-only search of the actual placements.
        The least cap that still reaches the pull is necessary on every route; never assume optional history.
        Alternative requirements may have no individually mandatory item; rejecting such a proof is conservative.
        """
        event = self.world.age_pull_event
        prefix = self._inventory_search(self._initial_counts, child=True)
        prefix.collect_spheres(placements)
        inventory = {
            name: prefix.counts[name]
            for name, item in self.world.items.items()
            if prefix.counts.get(name, 0) and item.type not in ("Event", "Drop")
        }
        # Compulsory story history survives the pull even when its child source cannot be revisited as adult.
        # The same cap proof excludes optional events; the pull itself is granted separately by return_safe.
        inventory.update(
            (source.name, prefix.counts[source.name])
            for source in self.world.events
            if source.name != event and prefix.counts.get(source.name, 0)
        )
        mandatory = dict(self._initial_counts)
        for name, count in inventory.items():
            low, high = self._initial_counts.get(name, 0), count
            while low < high:
                middle = (low + high) // 2
                trial = self._inventory_search(self._initial_counts, child=True)
                trial._count_caps = {name: middle}
                trial.collect_spheres(placements)
                if trial.counts.get(event, 0):
                    high = middle
                else:
                    low = middle + 1
            if low:
                mandatory[name] = low
        return mandatory

    def _spot_rule(self, location: Location, item: str) -> Rule:
        base = location.rule
        purchase = self.world.shop_item_rules.get(item) if location.type == "Shop" else None
        if purchase is None or base.never:
            return base
        if base.always:
            return purchase
        reads = None if base.reads is None or purchase.reads is None else base.reads | purchase.reads
        return Rule(
            f"({base.text}) and ({purchase.text})",
            lambda counts, age, tod: base.fn(counts, age, tod) and purchase.fn(counts, age, tod),
            reads,
        )

    def collect_spheres(
        self,
        placements: Mapping[str, str],
        *,
        observe: Callable[["Search", int], None] | None = None,
    ) -> list[list[str]]:
        """Collect placed items sphere by sphere until nothing new is reachable, in world order.

        A failed location waits for its region or rule inputs to change. A globally collected check may later
        join the child prefix without granting its item twice or appearing twice in the returned spheres.
        """
        self._placements = placements
        self._call += 1
        order = {name: i for i, name in enumerate(self.world.locations)}
        self._spots_todo = [
            _Spot(self._call, name, location, self._spot_rule(location, placements[name]))
            for name, location in self.world.locations.items()
            if name in placements
            and (name not in self.collected or not self._return_open and name not in self._child_collected)
        ]
        spheres: list[list[str]] = []
        while True:
            self.update()
            if observe is not None:
                observe(self, len(spheres))
            todo, self._spots_todo = self._spots_todo, []
            found: list[tuple[_Spot, bool, bool]] = []
            for spot in todo:
                if spot.name in self.collected and (self._return_open or spot.name in self._child_collected):
                    continue
                location = spot.location
                rule = spot.rule
                region = location.region
                child = self._passes_age(region, rule, CHILD)
                adult = self._passes_age(region, rule, ADULT)
                global_item = spot.name not in self.collected and (child or adult)
                child_item = child and spot.name not in self._child_collected
                if global_item or child_item:
                    found.append((spot, child_item, global_item))
                else:
                    if rule.reads is None:
                        self._spots_todo.append(spot)
                    elif region in self.reached[CHILD] or region in self.reached[ADULT]:
                        self._park((id(location),), spot, rule.reads, region)
                    else:
                        self._park((id(location),), spot, (), region)
            if not found:
                return spheres
            found.sort(key=lambda entry: order[entry[0].name])
            sphere = []
            for spot, child, global_item in found:
                if global_item:
                    self.collected.add(spot.name)
                    sphere.append(spot.name)
                if child:
                    self._child_collected.add(spot.name)
                self._collect_item(placements[spot.name], child=child, global_item=global_item)
                if not self._return_open and not child:
                    self._park((id(spot.location),), spot, spot.rule.reads or (), spot.location.region)
            if sphere:
                spheres.append(sphere)


class _Spot(NamedTuple):
    """A placed location waiting in :meth:`Search.collect_spheres` (``call`` tells one call's from another's)."""

    call: int
    name: str
    location: Location
    rule: Rule


def reachable(world: World, items: Iterable[str] = ()) -> Search:
    """A search from the start state holding ``items``, brought up to date."""
    search = Search(world, items)
    search.update()
    return search
