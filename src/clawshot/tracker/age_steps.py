"""Prove a collecting age needs help, and find a first action on one route.

Keep both ages' movement (including entrance and return rules). Restrict *production* of
facts, not their use or their consumers. Never feed these counterfactuals back to Either.
"""

from collections.abc import Mapping
from dataclasses import replace
from typing import Any, NamedTuple

from clawshot.tracker import silver
from clawshot.world.model import Event, Location, World
from clawshot.world.rules import ADULT, CHILD, Rule
from clawshot.world.search import Search

type Receipts = Mapping[str, tuple[bool | None, str]]


def key(event: Event) -> tuple[str, str | None]:
    """Anonymous event numbers depend on compilation order, not on their meaning."""
    if event.source == "here()/at()":
        return event.region, event.rule.text
    return event.name, None


def action(event: Event, actions: Mapping[str, str]) -> str:
    """A location-specific producer (including a shop or drop), or a unique named action."""
    fact = event.rule.text if event.source == "here()/at()" else event.name
    return actions.get(f"{event.region} | {fact}") or actions.get(fact, "")


def _only(rule: Rule, age: str) -> Rule:
    return Rule(rule.text, lambda counts, who, tod: who == age and rule.fn(counts, who, tod), rule.reads)


class Passage(NamedTuple):
    """A local prerequisite, not completion of the action beyond it."""

    source: str
    target: str | None  # an exit destination, or None for the rule on a named event
    done: bool | None
    phrase: str

    @property
    def token(self) -> str:
        return f"Tracker passage: {self.source} -> {self.target}"

    def rule(self, original: Rule) -> Rule:
        if self.done:
            return Rule("True", True, frozenset())
        # An unread passage can open only in the provisional search, never as an item
        # or as credit for reaching the entrance. Retain the original way through too.
        token = self.token
        reads = None if original.reads is None else original.reads | {token}
        return Rule(original.text, lambda c, a, t: bool(c.get(token)) or original.fn(c, a, t), reads)


def _open_passages(world: World, passages: tuple[Passage, ...]) -> World:
    for passage in passages:
        if passage.done is False:
            continue
        if passage.target is None:
            events = [replace(e, rule=passage.rule(e.rule)) if e.name == passage.source else e for e in world.events]
            world = replace(world, events=events)
        else:
            region = world.regions[passage.source]
            exits = [
                replace(edge, rule=passage.rule(edge.rule)) if edge.target == passage.target else edge
                for edge in region.exits
            ]
            world = replace(world, regions=world.regions | {region.name: replace(region, exits=exits)})
    return world


class Routes:
    """One supply allowance and collecting age. Share each restriction across all checks."""

    def __init__(
        self,
        full: Search,
        age: str,
        items: list[str],
        receipts: Receipts,
        puzzles: silver.Collection,
        unknown: tuple[str, ...],
        passages: tuple[Passage, ...],
        actions: Mapping[str, str],
    ) -> None:
        self.age = age
        self.other = CHILD if age == ADULT else ADULT
        self.puzzles, self.unknown = puzzles, unknown
        self.receipts, self.actions = receipts, actions
        world = _open_passages(full.world, passages)
        counts = full.inventory(age)
        saved = {name for name, (done, _) in receipts.items() if done and counts.get(name)}
        # Keep proved receipts in the comparison world even when removing a supply would
        # prevent replaying their original action. They are never part of Either's world.
        grants = sorted(saved.difference(items, world.start_items))
        if grants:
            world = replace(world, start_items=(*world.start_items, *grants))
        self.world, self.items = world, items
        # Allow the pull itself, but only when its region and actual prerequisites are reachable.
        travel = world.settings.get("age_pull_event", "Time Travel")
        self.events = {
            id(e): replace(e, rule=_only(e.rule, age))
            for e in world.events
            if e.name != travel and e.name not in saved and full.holds(e.name) and full.can_access(e, self.other)
        }
        self.groups = frozenset(puzzles.derived(full))
        self.names = self.groups | {e.name for e in self.events.values()}
        self.unfinished = self.groups | {name for name in self.names if receipts.get(name, (None, ""))[0] is False}
        self.searches: dict[tuple[frozenset[str], tuple[str, ...]], Search] = {}
        if world is full.world:
            self.searches[frozenset(), ()] = full
        self.answers: dict[str, dict[str, Any] | None] = {}
        self.frontiers: dict[frozenset[str], dict[str, str]] = {}
        self.possible = {
            name: phrase
            for name, (done, phrase) in receipts.items()
            if done is None and name in self.names and counts.get(name) and phrase
        }
        self.possible.update((p.token, p.phrase) for p in passages if p.done is None)

    def _phrase(self, event: Event) -> str:
        _, phrase = self.receipts.get(event.name, (None, ""))
        return phrase or action(event, self.actions)

    def search(self, blocked: frozenset[str], assume: tuple[str, ...] = ()) -> Search:
        """Recompute the fixed point, including indirect effects on silver groups."""
        cache_key = blocked, assume
        if cache_key not in self.searches:
            events = [self.events.get(id(e), e) if e.name in blocked else e for e in self.world.events]
            locations = self.world.locations
            if self.groups & blocked:
                locations = dict(locations)
                for group in self.groups & blocked:
                    for name in self.puzzles.groups[group]:
                        spot = locations[name]
                        locations[name] = replace(spot, rule=_only(spot.rule, self.age))
            start = (*self.world.start_items, *assume) if assume else self.world.start_items
            world = replace(self.world, events=events, locations=locations, start_items=start)
            self.searches[cache_key] = self.puzzles.search(world, self.items, self.unknown)
        return self.searches[cache_key]

    def _provisional(self) -> tuple[str, ...]:
        # A missing persistent receipt is not proof of a missing platform. The buyer
        # may already have used the last bean. Never assume an item, purchase or drop.
        reachable = self.search(self.unfinished).inventory(self.age)
        return tuple(name for name in self.possible if not reachable.get(name))

    def visible(self, location: Location) -> bool:
        return self.search(self.unfinished).can_access(location, self.age) or self.search(
            self.unfinished, self._provisional()
        ).can_access(location, self.age)

    def proof(self, first: dict[str, Any] | None) -> Search:
        """Reuse the same evidence for current stock, sources and every minimisation trial."""
        if not first:
            return self.search(self.names)
        return self.search(self.unfinished, self._provisional() if "condition" in first else ())

    def _frontier(self, alone: Search, blocked: frozenset[str]) -> dict[str, str]:
        """Only actions the other age can take before doing anything else new for this route."""
        if blocked in self.frontiers:
            return self.frontiers[blocked]
        choices = {}
        for event in self.world.events:
            name = event.name
            if id(event) not in self.events or name in blocked or name in choices or alone.counts.get(name):
                continue
            if alone.can_access(event, self.other):
                choices[name] = self._phrase(event)
        for group, names in self.puzzles.groups.items():
            if (
                group in self.groups
                and group not in blocked
                and not alone.counts.get(group)
                and all(alone.can_access(self.world.locations[name]) for name in names)
            ):
                choices[group] = f"Collect {self.puzzles.after[group]}"
        self.frontiers[blocked] = choices
        return choices

    def first(self, location: Location) -> dict[str, Any] | None:
        """Restore an ordered prefix of the initially doable actions, allowing later ones normally.

        The first successful prefix proves its last action participates in one route, not
        that every route needs it. Prefer a route without known unfinished actions.
        """
        if location.name in self.answers:
            return self.answers[location.name]
        alone = self.search(self.names)
        if alone.can_access(location, self.age):
            self.answers[location.name] = None
            return None
        uncertain = self.search(self.unfinished).can_access(location, self.age)
        blocked = self.unfinished if uncertain else frozenset()
        choices = self._frontier(alone, blocked)
        names = sorted(choices, key=lambda name: name not in self.unfinished)
        low, high = 0, len(names) - 1
        while low < high:
            mid = (low + high) // 2
            without = blocked.union(names[mid + 1 :])
            if self.search(without).can_access(location, self.age):
                high = mid
            else:
                low = mid + 1
        name = names[low]
        answer = {
            "age": self.other,
            "for": self.age,
            "step": choices[name],
            "unknown": name not in self.unfinished,
            "blocked": not uncertain,
        }
        if not uncertain and self.visible(location):
            # Show what we cannot verify separately from the first action on a fresh route.
            possible = self._provisional()
            low, high = 0, len(possible) - 1
            while low < high:
                mid = (low + high) // 2
                if self.search(self.unfinished, possible[: mid + 1]).can_access(location, self.age):
                    high = mid
                else:
                    low = mid + 1
            answer.update(condition=self.possible[possible[low]], unknown=True, blocked=False)
        self.answers[location.name] = answer
        return answer
