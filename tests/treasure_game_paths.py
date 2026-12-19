"""Argument-aware EVFL reachability unions, not engine execution or dominance proofs."""

from dataclasses import dataclass, field

from clawshot.formats import evfl

ADD = "EventTriggerAddOrRemovePouchContent"


@dataclass
class Call:
    flow: str
    entry: str
    params: dict


@dataclass
class Action:
    flow: str
    event: str
    actor: str
    operation: str
    params: dict


@dataclass
class Trace:
    calls: list[Call] = field(default_factory=list)
    actions: list[Action] = field(default_factory=list)


def read_paths(charts, name, entry, arguments, choose, *, opaque=()):
    """Expand calls and forks, binding only explicitly passed arguments.

    Unknown query results conservatively expand every listed branch. The returned
    actions are a reachability union: their visit order proves neither co-occurrence
    on one path nor grant-before-clear ordering, including across parallel arms.
    Listed external presentation/NPC interfaces are recorded, not simulated.
    A missing argument remains symbolic so a downstream payload assertion fails.
    """
    result = Trace()
    active = set()

    def visit(name, entry, arguments):
        key = (name, entry, tuple(sorted((k, repr(v)) for k, v in arguments.items())))
        assert key not in active, f"recursive graph slice: {key}"
        active.add(key)
        chart = charts[name]
        pending = [chart.entry_point(entry).main_event]
        seen = set()
        while pending:
            index = pending.pop()
            if index == evfl.NONE or index in seen:
                continue
            seen.add(index)
            event = chart.events[index]
            params = {
                k: arguments.get(str(v), v) if isinstance(v, evfl.Argument) else v
                for k, v in (getattr(event, "params", None) or {}).items()
            }
            if isinstance(event, (evfl.SubFlowEvent, evfl.SubFlowSwitchEvent)):
                target = event.flowchart or name
                result.calls.append(Call(target, event.entry_point, params))
                if target in charts:
                    visit(target, event.entry_point, params)
                else:
                    assert (target, event.entry_point) in opaque, (target, event.entry_point)
            if isinstance(event, evfl.ActionEvent):
                actor = chart.actors[event.actor]
                result.actions.append(Action(name, event.name, actor.name, actor.actions[event.action], params))
            if isinstance(event, evfl.SwitchEvent):
                actor = chart.actors[event.actor]
                choice = choose(actor.name, actor.queries[event.query], params)
                pending.extend(j for value, j in event.cases if choice is None or value == choice)
            elif isinstance(event, evfl.SubFlowSwitchEvent):
                pending.extend(j for _, j in event.cases)
            elif isinstance(event, evfl.ForkEvent):
                pending.extend([event.join, *event.forks])
            else:
                pending.append(event.next)
        active.remove(key)

    visit(name, entry, arguments)
    return result


def assert_receipt(trace, pouch, actor, *, minigame):
    """Check reachable wrapper/core/grant bindings, not joint paths or acquisition order."""
    wrappers = [c for c in trace.calls if c.flow == pouch and c.entry.startswith("GetPouchContentByActorNameFor")]
    expected = "GetPouchContentByActorNameFor" + ("TreasureBox" if minigame else "ShowPickUpWindow")
    assert [(c.entry, c.params.get("ActorName")) for c in wrappers] == [(expected, actor)], wrappers
    cores = [c for c in trace.calls if c.flow == pouch and c.entry == "GetPouchContent"]
    assert len(cores) == 1, cores
    assert cores[0].params == {
        "ActorName": actor,
        "IsShowNumDisplay": minigame,
        "IsTreasureBox": True,
        "IsGetInEvent": True,
    }, cores
    grants = [a for a in trace.actions if a.actor == "PouchSystemActor" and a.operation == ADD]
    assert len(grants) == 1, grants
    grant = grants[0]
    assert grant.flow == pouch and grant.params["Actor"] == actor, grant
    assert grant.params["Num"] == 1 and grant.params["IsGetEvent"] is True, grant
    return grant
