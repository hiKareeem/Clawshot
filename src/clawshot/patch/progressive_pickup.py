"""A progressive copy at a world pickup: the tier is picked inside the game's two shared get flows (world-pickups
plan task 15; spec 4.1, 4.2; decision W26, mechanism W1 of ``plans/world-pickups.md``, "Progressive tiers outside
chests").

A floor pickup and a Gold Skulltula's drop do not name their get event: the engine runs ``Dm_SY_Get`` (or
``Dm_SY_Get_WithoutPlayer``) for every one of them, and the grant there is the pickup's own pouch identity
(``PouchContentGuestPerformer.EventTriggerAddOwnToPouch``, no parameter). The get window's text is read from the
message target the flow latches just before (``EventTriggerSetOwnNameToMessage``). So the last point where a step can
still choose both the text and the grant is right after that latch.

:func:`patch_dispatch` puts the choice there, a few frames on: the latched name cannot be read back at once (read
right after the latch, the target still held the name of the pickup taken before: run wp39a, 2026-12-21), so a short
wait (:data:`SETTLE_FRAMES`) comes first. A progressive copy's pickup is its chain's first tier, so after the
latch and the wait a switch on the message target sends each dispatched chain's first tier to the selector the
chest's opening uses (``progressive.tier_selector``), then to ``GetPouchContent``'s named grant with the picked tier
(window, then add), then to a copy of what the flow itself runs from its own add to its pick-up window (in
``Dm_SY_Get`` the check that opens the magic meter), that window naming the picked tier, and on to the flow's own
continuation. The pickup's own add is not on that path: one grant per collection. Every other pickup takes the
flow's own path, of which one node changes (the latch's ``next``). Each entry point lists the calls now made from it
(a call an entry point does not list fails in the game: ``data/fast_start.toml``, the Round 13 note).

Not run for a chain pickup: the flow's own get window (the named grant opens the tier's), its special-item check
before the add, and the guest's ``EventTriggerGetFirstExpansionMaxNumActor`` (it reads the pickup's own first-tier
pouch; what it feeds is not known from the files; the capacity chains showed and granted the right tier without it).

Played by BBender on Longshot 4.1.0, 2026-12-21 and 2026-12-22, at rupee spots, heart pieces, boss hearts and
Skulltulas (``plans/world-pickups.md``, "Played: runs wp39a and wp39b" and "Played: phase 5"). A location type holds
progressive copies only with its rows (``data/world/world.toml`` ``[native_progressive] destinations``).
"""

import copy
from collections.abc import Iterable, Mapping, Sequence
from pathlib import Path

from clawshot.formats import evfl, zsdic
from clawshot.patch import bags, keys, pickup_table
from clawshot.patch.plan import PatchError
from clawshot.patch.progressive import tier_selector
from clawshot.patch.write import FileChanges
from clawshot.progressive import CHAINS

FLOWS = ("Dm_SY_Get", "Dm_SY_Get_WithoutPlayer")
PREFIX = "ClawshotWorldProgressive_"
GRANT_ENTRY = "GetPouchContentByActorNameForTreasureBox"
"""``GetPouchContent``'s entry the chest's progressive opening calls too: the get window, then the add, by name."""
_GUEST = "PouchContentGuestPerformer"
_LATCH = (_GUEST, "EventTriggerSetOwnNameToMessage")
_OWN_ADD = (_GUEST, "EventTriggerAddOwnToPouch")
_WINDOW = ("UISystemActor", "EventTriggerRequestOpenPickUpWindow")


def _one(chart: evfl.Flowchart, operation: tuple[str, str]) -> evfl.ActionEvent:
    found = [
        event
        for event in chart.events
        if isinstance(event, evfl.ActionEvent)
        and (chart.actors[event.actor].name, chart.actors[event.actor].actions[event.action]) == operation
    ]
    if len(found) != 1:
        raise PatchError(f"{chart.name}: expected one {operation[1]}, found {len(found)}")
    return found[0]


def ordered(families: Iterable[str]) -> tuple[str, ...]:
    """``families`` once each in the catalog's order; :class:`PatchError` for one that is no native chain."""
    wanted = set(families)
    if unknown := sorted(wanted - set(CHAINS)):
        raise PatchError(f"{unknown}: not a native progressive chain ({list(CHAINS)})")
    return tuple(family for family in CHAINS if family in wanted)


SETTLE_FRAMES = 3
"""Frames between the name latch and the first read of the name (Claude, 2026-12-21): the flows' own short waits are
1 and 3 frames. With 3 every played row read the right name and no pause was noticed (run wp39b and after); fewer
were not tried."""


def _wait(chart: evfl.Flowchart) -> tuple[int, int]:
    """The flow's unscoped ``EventSystemActor`` and its ``EventWait``: the pair a native wait of the flow uses, or a
    new actor in a flow that has none."""
    for event in chart.events:
        if isinstance(event, evfl.ActionEvent):
            actor = chart.actors[event.actor]
            if (actor.name, actor.actions[event.action]) == ("EventSystemActor", "EventWait"):
                if actor.entry_point != evfl.NONE:
                    continue
                return event.actor, event.action
    if any(actor.name == "EventSystemActor" for actor in chart.actors):
        raise PatchError(f"{chart.name}: an EventSystemActor without a wait to follow")
    chart.actors.append(evfl.Actor("EventSystemActor", actions=["EventWait"]))
    return len(chart.actors) - 1, 0


TOKEN = "Token"
"""The Gold Skulltula's drop runs the same two get flows (W20); not a table location type until phase 6."""


def placed(placements: Mapping[str, str], kinds: Mapping[str, str]) -> tuple[str, ...]:
    """The chains a seed dispatches: those with a copy at a location (``placements``: location -> item) whose type
    (``kinds``: location -> type) has a world pickup: a table location type collected by button or touch, or a Gold
    Skulltula. In the catalog's order; a seed with none changes neither flow (spec 2.7)."""
    table = pickup_table.table().location_types
    world = {name for name, kind in table.items() if kind.contract.pickup} | {TOKEN}
    return ordered(item for name, item in placements.items() if item in CHAINS and kinds.get(name) in world)


def patch_dispatch(chart: evfl.Flowchart, families: Iterable[str]) -> None:
    """Dispatch the first-tier pickup of each of ``families`` to its next tier (module docstring). Refuses a flow
    without exactly one name latch, one own add and one pick-up window, and one already dispatched."""
    families = ordered(families)
    if not families:
        raise PatchError(f"{chart.name}: no progressive chain to dispatch")
    if any(event.name.startswith(PREFIX) for event in chart.events):
        raise PatchError(f"{chart.name}: progressive pickups already dispatched")
    latch, window = _one(chart, _LATCH), _one(chart, _WINDOW)
    own_add = _one(chart, _OWN_ADD)  # left in place for every other pickup
    # What the flow runs from its own add to its pick-up window, the window included: copied for each tier.
    shown = next(index for index, event in enumerate(chart.events) if event is window)
    tail = sorted(keys._reachable(chart, own_add.next) - keys._reachable(chart, window.next))
    if shown not in tail or own_add.next not in tail:
        raise PatchError(f"{chart.name}: the pick-up window does not follow the own add once: {tail}")
    calls = evfl.SubFlowEvent | evfl.SubFlowSwitchEvent
    listed = [keys._reachable(chart, entry.main_event) for entry in chart.entry_points]
    if not any(actor.name == "GameDataActor" for actor in chart.actors):
        chart.actors.append(evfl.Actor("GameDataActor"))  # the no-player flow has none of its own
    game, is_string = keys._operation(chart, "GameDataActor", "queries", "EventQueryIsGameDataString64")

    def append(event: evfl.Event) -> int:
        event.name = f"{PREFIX}{len(chart.events)}"
        chart.events.append(event)
        return len(chart.events) - 1

    test = latch.next
    for family in reversed(families):
        tiers = CHAINS[family]
        grants = []
        for tier in tiers:
            copies = {index: append(copy.deepcopy(chart.events[index])) for index in tail}
            for index, new in copies.items():
                event = chart.events[new]
                if hasattr(event, "next"):
                    event.next = copies.get(event.next, event.next)
                if hasattr(event, "cases"):
                    event.cases = [(case, copies.get(target, target)) for case, target in event.cases]
                if isinstance(event, evfl.ForkEvent):
                    event.forks = [copies.get(target, target) for target in event.forks]
                    event.join = copies.get(event.join, event.join)
                if index == shown:  # the pick-up window names the granted tier
                    event.params = {**(event.params or {}), "ActorName": tier.actor}
            after = copies[own_add.next]
            grants.append(append(evfl.SubFlowEvent("", keys.POUCH, GRANT_ENTRY, after, {"ActorName": tier.actor})))
        selector = tier_selector(chart, family, grants, append)
        # The latched name is the pickup's pouch identity: the first tier's item, or the actor it is named for.
        for value in dict.fromkeys((tiers[0].owned, tiers[0].actor)):
            test = append(
                evfl.SwitchEvent(
                    "",
                    game,
                    is_string,
                    [(0, selector), (1, test)],
                    {"GameDataName": bags.MESSAGE_TARGET, "Index": -1, "Value": value},
                )
            )
    # The latch's name is not stored yet when the latch returns: read right away, the switches saw the pickup taken
    # before (run wp39a, BBender 2026-12-21). A short wait first, as the flows themselves wait.
    system, wait = _wait(chart)
    latch.next = append(evfl.ActionEvent("", system, wait, test, {"Frames": SETTLE_FRAMES, "IsWaitEnd": True}))
    if len(chart.events) >= evfl.NONE:
        raise PatchError(f"{chart.name}: the progressive dispatch exceeds the event-index limit")
    for entry, before in zip(chart.entry_points, listed, strict=True):
        entry.sub_flow_events.extend(
            index
            for index in sorted(keys._reachable(chart, entry.main_event) - before)
            if isinstance(chart.events[index], calls) and index not in entry.sub_flow_events
        )


def changes(romfs: str | Path, families: Iterable[str], *, prior_changes: Sequence[FileChanges] = ()) -> FileChanges:
    """Both get flows with ``families`` dispatched, on top of ``prior_changes`` (the ocarina receipt patches the same
    flows at the own add; compose this after it and before ``ocarina.changes``). No family: no file."""
    families = ordered(families)
    if not families:
        return {}
    romfs = Path(romfs)
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    out: FileChanges = {}
    for name in FLOWS:
        path = keys.flow_path(name)
        if not (romfs / path).is_file():
            raise PatchError(f"the dump has no {path}, which the progressive pickups patch")
        data = dictionaries.decompress(path, (romfs / path).read_bytes())
        for step in prior_changes:
            if transform := step.get(path):
                data = transform(data)
        original = evfl.read(data)
        if original.flowchart is None:
            raise PatchError(f"{path}: not a flowchart")
        changed = copy.deepcopy(original)
        patch_dispatch(changed.flowchart, families)
        encoded = evfl.write(changed)
        if evfl.read(encoded) != changed:
            raise PatchError(f"{path}: the progressive dispatch does not read back")

        def transform(data: bytes, *, expected=original, replacement=encoded, source=path) -> bytes:
            if evfl.read(data) != expected:
                raise PatchError(f"{source}: the progressive dispatch source changed after binding")
            return replacement

        out[path] = transform
    return out
