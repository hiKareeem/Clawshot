"""Project complete, reachable vanilla silver groups into searches, never saved collection status."""

from collections.abc import Container, Iterable, Mapping

from clawshot.world.model import World
from clawshot.world.search import Search


class Collection:
    """An immutable index of the mapped five-source puzzles in one seed's world.

    Only a complete reachable group is offered to the generator's sphere collector. That collector keeps its
    normal age/return semantics; no reward from a shuffled check, chest, gift or other fixed item is collected.
    """

    def __init__(self, world: World, puzzles: Mapping[str, tuple[int, str]], *, shuffled: bool = False) -> None:
        self.reason = (
            "This seed shuffles silver rupees. Reachable puzzle clears are not projected; only saved clears count."
            if shuffled
            else None
        )
        self.groups: dict[str, tuple[str, ...]] = {}
        self.after: dict[str, str] = {}
        if shuffled:
            return
        sources: dict[str, list[str]] = {}
        for name, location in world.locations.items():
            if location.type == "SilverRupee" and location.n64_only is None and location.vanilla in puzzles:
                sources.setdefault(location.vanilla, []).append(name)
        for group, names in sources.items():
            count, phrase = puzzles[group]
            if len(names) == count:
                self.groups[group] = tuple(names)
                self.after[group] = phrase

    def search(
        self,
        world: World,
        items: Iterable[str],
        unknown: Container[str],
        *,
        excluded: Container[str] = frozenset(),
    ) -> Search:
        """A fresh fixed point; unknown flags and already-saved groups are never derived or counted twice."""
        search = Search(world, items)
        pending = {
            group: names
            for group, names in self.groups.items()
            if group not in unknown and group not in excluded and search.counts.get(group, 0) < len(names)
        }
        fixed: dict[str, str] = {}
        while pending:
            ready = [
                group
                for group, names in pending.items()
                if all(search.can_access(world.locations[name]) for name in names)
            ]
            if not ready:
                break
            for group in ready:
                fixed.update((name, group) for name in pending.pop(group))
            search.collect_spheres(fixed)
        return search

    def derived(self, search: Search) -> tuple[str, ...]:
        """Complete virtual groups only, not a save receipt or a UI collected mark."""
        return tuple(group for group, names in self.groups.items() if all(name in search.collected for name in names))
