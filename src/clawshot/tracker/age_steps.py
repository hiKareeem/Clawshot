"""Prove a collecting age needs help, and find a first action on one route.

Keep both ages' movement (including entrance and return rules). Restrict *production* of
facts, not their use or their consumers. Never feed these counterfactuals back to Either.
"""

from collections.abc import Mapping
from dataclasses import replace
from typing import Any

from clawshot.tracker import silver
from clawshot.world.model import Event, Location
from clawshot.world.rules import ADULT, CHILD, Rule
from clawshot.world.search import Search

# A receipt can be read false, true or unknown. Missing entries are also unknown.
type Receipts = Mapping[str, tuple[bool | None, str]]


def key(event: Event) -> tuple[str, str | None]:
    """Anonymous event numbers depend on compilation order, not on their meaning."""
    if event.source == "here()/at()":
        return event.region, event.rule.text
    return event.name, None


def _only(rule: Rule, age: str) -> Rule:
    return Rule(rule.text, lambda counts, who, tod: who == age and rule.fn(counts, who, tod), rule.reads)


class Routes:
    """One supply allowance and collection age. Share each restriction across all checks."""

    def __init__(
        self,
        full: Search,
        age: str,
        items: list[str],
        receipts: Receipts,
        puzzles: silver.Collection,
        unknown: tuple[str, ...],
        unbarred: frozenset[str],
    ) -> None:
        self.age = age
        self.other = CHILD if age == ADULT else ADULT
        self.puzzles, self.unknown = puzzles, unknown
        self.receipts = receipts
        world = full.world
        if unbarred:
            # A saved intermediate shutter removes the puzzle, not the walk to the remaining switch.
            passed = Rule("True", True, frozenset())
            events = [replace(e, rule=passed) if e.name in unbarred else e for e in world.events]
            world = replace(world, events=events)
        self.world = world
        counts = full.inventory(age)
        # Being able to take the pedestal is not itself a task to label on every adult check.
        # Only borrow the age transition if the *unrestricted* search proved it.
        travel = world.settings.get("age_pull_event", "Time Travel")
        saved = {name for name, (done, _) in receipts.items() if done and counts.get(name)}
        if counts.get(travel):
            saved.add(travel)
        self.items = [*items, *sorted(saved.difference(items, world.start_items))]
        self.events = {
            id(e): replace(e, rule=_only(e.rule, age))
            for e in world.events
            if e.name not in saved and full.holds(e.name) and full.can_access(e, self.other)
        }
        self.groups = frozenset(puzzles.derived(full))
        self.names = self.groups | {e.name for e in self.events.values()}
        self.unfinished = self.groups | {name for name in self.names if receipts.get(name, (None, ""))[0] is False}
        self.searches: dict[frozenset[str], Search] = {frozenset(): full}
        self.answers: dict[str, dict[str, Any] | None] = {}
        self.frontiers: dict[frozenset[str], dict[str, str]] = {}

    def search(self, blocked: frozenset[str]) -> Search:
        """Recompute even indirect effects: for example a switch may be needed to reach a silver group."""
        if blocked not in self.searches:
            events = [self.events.get(id(e), e) if e.name in blocked else e for e in self.world.events]
            locations = self.world.locations
            if self.groups & blocked:
                locations = dict(locations)
                for group in self.groups & blocked:
                    for name in self.puzzles.groups[group]:
                        spot = locations[name]
                        locations[name] = replace(spot, rule=_only(spot.rule, self.age))
            world = replace(self.world, events=events, locations=locations)
            self.searches[blocked] = self.puzzles.search(world, self.items, self.unknown)
        return self.searches[blocked]

    def visible(self, location: Location) -> bool:
        """No other-age action known to be unfinished is needed. Unknown is not a veto."""
        return self.search(self.unfinished).can_access(location, self.age)

    def _frontier(self, alone: Search, blocked: frozenset[str]) -> dict[str, str]:
        """Only actions the other age can take *before* doing anything else new for this route."""
        if blocked in self.frontiers:
            return self.frontiers[blocked]
        choices = {}
        for event in self.world.events:
            name = event.name
            if id(event) not in self.events or name in blocked or name in choices or alone.counts.get(name):
                continue
            if alone.can_access(event, self.other):
                if name in self.receipts:
                    choices[name] = self.receipts[name][1]
                elif event.source == "here()/at()":
                    choices[name] = f"Visit {event.region}"
                else:
                    choices[name] = name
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
        """A sufficient route's first cross-age step, not a claim that all routes use that step.

        If unknown actions alone suffice, keep the row and restrict the proof to those routes.
        Blocking every initially possible action leaves the solo fixed point. Restore a prefix
        of those actions, allowing later ones normally. The first successful prefix proves its
        last action participates in a real route and was already doable at the solo fixed point.
        """
        if location.name in self.answers:
            return self.answers[location.name]
        alone = self.search(self.names)
        if alone.can_access(location, self.age):
            self.answers[location.name] = None
            return None
        uncertain = self.visible(location)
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
        self.answers[location.name] = answer
        return answer
