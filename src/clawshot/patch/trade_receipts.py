"""Stock-transition captures around the compiled native pouch commit, without shared scratch state."""

from collections.abc import Callable
from dataclasses import replace

from clawshot.formats import evfl
from clawshot.patch import trade_handins
from clawshot.patch.plan import PatchError

COMMITS = {
    "GetPouchContent": ("Event0",),
    "Dm_SY_GetInEvent": ("Event124", "Event442", "Event430"),
}


def global_actor(chart: evfl.Flowchart, name: str) -> int:
    """Bind a service like a native global actor, retaining its non-null creation metadata."""
    found = [i for i, actor in enumerate(chart.actors) if actor.name == name and not actor.secondary_name]
    if found:
        return trade_handins._actor(chart, name)
    donor = next(
        (
            actor
            for service in ("GameDataActor", "EventSystemActor", "PouchSystemActor", "ChallengeSystemActor")
            for actor in chart.actors
            if actor.name == service
            and not actor.secondary_name
            and not actor.argument_name
            and actor.entry_point == evfl.NONE
            and actor.params is not None
            and actor.params.get("EventMemberCreateMethod") == 0
        ),
        None,
    )
    if donor is None:
        raise PatchError(f"{chart.name}: no native global binding donor for {name}")
    chart.actors.append(replace(donor, name=name, actions=[], queries=[], params=dict(donor.params)))
    return len(chart.actors) - 1


def grant_sites(chart: evfl.Flowchart, commits: tuple[str, ...], item: str) -> list[int]:
    """Validate all original commits; select dynamic or matching literal positive grants."""
    canonical = set(commits)
    seen = set()
    sites = []
    for index, event in enumerate(chart.events):
        if not isinstance(event, evfl.ActionEvent):
            continue
        actor = chart.actors[event.actor]
        if actor.name != "PouchSystemActor" or actor.actions[event.action] != "EventTriggerAddOrRemovePouchContent":
            continue
        params = event.params or {}
        if event.name in canonical:
            if params.get("Num") != 1 or params.get("Actor") != evfl.Argument("ActorName"):
                raise PatchError(f"{chart.name}/{event.name}: unsupported native pouch commit: {event}")
            seen.add(event.name)
        elif not event.name.startswith("Clawshot"):
            raise PatchError(f"{chart.name}/{event.name}: unexpected native pouch commit: {event}")
        content, amount = params.get("Actor"), params.get("Num")
        if content != item and not isinstance(content, evfl.Argument):
            continue
        if isinstance(amount, int) and amount <= 0:
            continue
        if not isinstance(amount, (int, evfl.Argument)):
            raise PatchError(f"{chart.name}/{event.name}: unsupported compiled grant quantity: {amount!r}")
        sites.append(index)
    if seen != canonical:
        raise PatchError(f"{chart.name}: native receipt commit sites differ: {sorted(seen)}")
    return sites


def capture(
    chart: evfl.Flowchart,
    index: int,
    item: str,
    initialize: Callable[[int], int],
    *,
    prefix: str,
) -> None:
    """Run initialization only for a 0→1 stock transition inside this sole-mutator window."""
    event = chart.events[index]
    if not isinstance(event, evfl.ActionEvent):
        raise PatchError(f"{chart.name}/{event.name}: receipt site is not an action")
    before = len(chart.events)
    acquired = trade_handins._stock(chart, item, initialize(event.next), event.next)
    clone = len(chart.events)
    chart.events.append(replace(event, name=f"{prefix}{clone}", next=acquired))
    capture_root = trade_handins._stock(chart, item, index, clone)
    # Earlier captures can reach this commit. The new capture's success edge must
    # still reach the original action, rather than becoming a cycle back to itself.
    trade_handins._redirect(chart, index, capture_root, limit=before)
