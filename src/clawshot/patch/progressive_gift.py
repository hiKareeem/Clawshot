"""A progressive copy at a gift: the step's own grant gives the next tier (world-pickups plan task 15, W29).

A gift step names its item as a literal (``census.gifts``): the argument of the giving entry point it calls
(``NpcCommon:NpcCommon_HandOver_*``, ``GetPouchContent:GetPouchContentByActorName``, ``Dm_SY_GetInEvent:*``, ...) or
of its own pouch add. The gift writer (``patch.gifts``) puts the chain's first tier there. This module then makes
the step pick the tier in its own flow, as the game's own tiered prizes do (``MiniGame_BombchuBowling`` Event76,
``Dm_LostWood_0040`` Event83: a query, then one giving step per tier): the step stays the first tier's, each later
tier is a copy of it naming that tier, the chest's selector (``progressive.tier_selector``) stands before them and
every way into the step goes through it. All copies continue where the step does (the gift's once flag included), so
one tier is shown and given, once. No callee and no other caller is touched.

The selector asks ``GameDataActor``; a flow without one, or whose actor lacks the query, gets it (W29). Each shape
(:func:`shape`) is admitted only after its played row (``data/settings.toml`` ``[progressive_gifts]``).
"""

import copy
from collections.abc import Callable, Mapping, Sequence

from clawshot.census.gifts import DIRECT, GIVE_ACTION, GIVE_ACTOR, Gift
from clawshot.formats import evfl
from clawshot.patch import keys
from clawshot.patch.plan import PatchError
from clawshot.patch.progressive import tier_selector
from clawshot.progressive import CHAINS

PREFIX = "Clawshot_GiftProgressive_"
GAME_DATA_ACTOR = "GameDataActor"
READ_QUERY = "EventQueryIsGameDataBool"
MOAT = "HF Ocarina of Time Item"
MOAT_GRANT = "Dm_MelodyGet_Time/Event70"
MOAT_NOTES = "Dm_MelodyGet_Time/Event280"


def moat_flags(family: str) -> tuple[str, ...]:
    """EntryPoint0 adds the item. C03 runs later, after ownership has changed; never select again there."""
    return tuple(f"Clawshot.Moat.{tier.actor}" for tier in CHAINS[family][1:])


def remember_moat(chart: evfl.Flowchart, family: str, grants: list[int], append: Callable[[evfl.Event], int]) -> None:
    """The moat is a once-only grant. No later-tier flag set means the first tier."""
    actor, write = keys._operation(chart, GAME_DATA_ACTOR, "actions", "EventTriggerSetGameDataBool")
    for i, flag in enumerate(moat_flags(family), 1):
        params = {"GameDataName": flag, "Index": -1, "Value": True}
        grants[i] = append(evfl.ActionEvent("Remember", actor, write, grants[i], params))


def recall_moat(chart: evfl.Flowchart, family: str, targets: Sequence[int], append: Callable[[evfl.Event], int]) -> int:
    actor, query = keys._operation(chart, GAME_DATA_ACTOR, "queries", READ_QUERY)
    start = targets[0]
    for flag, target in zip(moat_flags(family), targets[1:], strict=True):
        params = {"GameDataName": flag, "Index": -1}
        start = append(evfl.SwitchEvent("Recall", actor, query, [(0, target), (1, start)], params))
    return start


def shape(step: Gift, chart: evfl.Flowchart) -> str:
    """What a played row of ``step`` proves for every step like it: what the step calls (``step.call``), and whether
    its flow ``chart`` has the selector's actor and query, lacked the query (``+query``) or the actor (``+actor``)."""
    actors = [actor for actor in chart.actors if actor.name == GAME_DATA_ACTOR and not actor.secondary_name]
    if not actors:
        return step.call + "+actor"
    return step.call if READ_QUERY in actors[0].queries else step.call + "+query"


def _prefix(event: str) -> str:
    return f"{PREFIX}{event}_"


def projected_family(chart: evfl.Flowchart, event: str, content: str) -> str | None:
    """A scene replacement must project the selector, not just the original, first-tier grant.

    Only an explicitly specialized step is progressive. A fixed reward with the same actor is not.
    """
    prefix = _prefix(event)
    if not any(node.name.startswith(prefix) for node in chart.events):
        return None
    for family, tiers in CHAINS.items():
        if tiers[0].actor == content:
            return family
    raise PatchError(f"{chart.name}/{event}: progressive source no longer names a first tier: {content!r}")


def _specialize(chart: evfl.Flowchart, step: Gift, family: str) -> None:
    if family not in CHAINS:
        raise PatchError(f"{step.id}: {family!r} is not a progressive chain")
    tiers = CHAINS[family]
    found = [index for index, event in enumerate(chart.events) if event.name == step.event]
    if len(found) != 1:
        raise PatchError(f"{step.id}: expected one such event, got {len(found)}")
    index = found[0]
    event = chart.events[index]
    if step.call == DIRECT:
        native = (
            isinstance(event, evfl.ActionEvent)
            and chart.actors[event.actor].name == GIVE_ACTOR
            and chart.actors[event.actor].actions[event.action] == GIVE_ACTION
        )
    else:
        native = (
            isinstance(event, evfl.SubFlowEvent | evfl.SubFlowSwitchEvent)
            and f"{event.flowchart or chart.name}:{event.entry_point}" == step.call
        )
    if not native:
        raise PatchError(f"{step.id}: not the {step.call} step the census saw: {event!r}")
    item = (event.params or {}).get(step.param)
    if isinstance(item, evfl.Argument) or item != tiers[0].actor:
        raise PatchError(f"{step.id}: {step.param} is {item!r}, not the chain's first tier {tiers[0].actor}")
    before = len(chart.events)
    prefix = _prefix(step.event)
    if any(other.name.startswith(prefix) for other in chart.events):
        raise PatchError(f"{step.id}: its tier selector is already there")
    if not any(actor.name == GAME_DATA_ACTOR and not actor.secondary_name for actor in chart.actors):
        chart.actors.append(evfl.Actor(GAME_DATA_ACTOR))

    def append(new) -> int:
        new.name = f"{prefix}{len(chart.events)}"
        chart.events.append(new)
        return len(chart.events) - 1

    grants = [index]
    for tier in tiers[1:]:
        later = copy.deepcopy(event)
        later.params[step.param] = tier.actor
        grants.append(append(later))
    if step.id == MOAT_GRANT:
        remember_moat(chart, family, grants, append)
    first = tier_selector(chart, family, grants, append)
    if len(chart.events) >= evfl.NONE:
        raise PatchError(f"{chart.name}: the tier selectors exceed the event-index limit")
    for other in chart.events[:before]:
        if getattr(other, "next", None) == index:
            other.next = first
        if isinstance(other, evfl.SwitchEvent | evfl.SubFlowSwitchEvent):
            other.cases = [(case, first if target == index else target) for case, target in other.cases]
        if isinstance(other, evfl.ForkEvent):
            other.forks = [first if target == index else target for target in other.forks]
    for point in chart.entry_points:
        if point.main_event == index:
            point.main_event = first
        if index in point.sub_flow_events:  # an entry point lists the calls made from it
            point.sub_flow_events.extend(grants[1:])


def patch(chart: evfl.Flowchart, flow: str, wanted: Mapping[Gift, str]) -> None:
    """Make each step of ``wanted`` (gift step -> its chain) that lies in ``chart``, the flowchart of ``flow``, pick
    its chain's next tier. The gift writer has already set the step's item to the chain's first tier."""
    for step, family in wanted.items():
        if step.flow == flow:
            _specialize(chart, step, family)
