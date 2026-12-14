"""Test-only semantic snapshots: stable identities, not serialization offsets or appended list indices."""

from collections.abc import Mapping
from dataclasses import dataclass

from clawshot.formats import byml, evfl


@dataclass(frozen=True)
class Target:
    name: str | None


def flatten(value, path=()):
    if isinstance(value, Mapping):
        return {key: leaf for name, child in value.items() for key, leaf in flatten(child, (*path, name)).items()}
    if isinstance(value, list):
        identity = next(
            (
                field
                for field in ("__RowId", "Hash", "name")
                if value and all(isinstance(row, dict) and field in row for row in value)
            ),
            None,
        )
        keys = [row[identity] for row in value] if identity else range(len(value))
        if identity:
            assert len(set(keys)) == len(value), (path, "duplicate stable identity")
        return {
            key: leaf
            for name, child in zip(keys, value, strict=True)
            for key, leaf in flatten(child, (*path, name)).items()
        }
    # Numeric wrapper types are part of BYML's contract (I32 != U32 != F32 even at equal values).
    return {path: (type(value), value)}


def flow_snapshot(data):
    document = evfl.read(data)
    graph = {}
    result = {}
    for kind, chart in (("flowchart", document.flowchart), ("timeline", document.timeline)):
        if chart is None:
            continue
        for index, actor in enumerate(chart.actors):
            row = dict(vars(actor))
            # Operations are addressed by name below; appending an operation must not renumber a snapshot.
            row["actions"] = dict.fromkeys(actor.actions, True)
            row["queries"] = dict.fromkeys(actor.queries, True)
            result.update(flatten(row, (kind, "actors", index)))
        if kind == "timeline":
            for name in ("clips", "triggers", "cuts", "subtimelines", "params"):
                value = getattr(chart, name)
                if name in ("clips", "triggers", "cuts"):
                    value = [dict(vars(row)) for row in value]
                result.update(flatten(value, (kind, name)))
            continue

        def target(index, events=chart.events):
            return Target(None if index == evfl.NONE else events[index].name)

        for event in chart.events:
            row = dict(vars(event))
            row["type"] = type(event).__name__
            if hasattr(event, "actor"):
                actor = chart.actors[event.actor]
                # Keep the actor index: prop renames are a separate actor-table edit, not edits of all its callers.
                if hasattr(event, "action"):
                    row["action"] = actor.actions[event.action]
                if hasattr(event, "query"):
                    row["query"] = actor.queries[event.query]
            successors = []
            if hasattr(event, "next"):
                row["next"] = target(event.next)
                successors.append(row["next"].name)
            if hasattr(event, "cases"):
                row["cases"] = {case: target(index) for case, index in event.cases}
                successors.extend(value.name for value in row["cases"].values())
            if isinstance(event, evfl.ForkEvent):
                row["join"] = target(event.join)
                row["forks"] = [target(index) for index in event.forks]
                successors.extend(value.name for value in row["forks"])
            graph[event.name] = successors
            result.update(flatten(row, (kind, "events", event.name)))
        for entry in chart.entry_points:
            row = dict(vars(entry))
            row["main_event"] = target(entry.main_event)
            row["sub_flow_events"] = dict.fromkeys((chart.events[index].name for index in entry.sub_flow_events), True)
            result.update(flatten(row, (kind, "entries", entry.name)))
    return result, graph


def snapshot(path, data):
    if path.endswith(".bfevfl.zs"):
        return flow_snapshot(data)
    return flatten(byml.read(data)), {}


def reaches(graph, start, target):
    pending, seen = [start], set()
    while pending:
        name = pending.pop()
        if name == target:
            return True
        if name in seen:
            continue
        seen.add(name)
        pending.extend(graph.get(name, ()))
    return False


def assert_handin_order(graph, accepted, grant, debit, done):
    """Require reward-before-debit-before-commit on every accepted path, not arbitrary reverse reachability."""

    def reachable_without(blocked):
        pending, seen = [accepted], set()
        while pending:
            name = pending.pop()
            if name == blocked or name in seen:
                continue
            seen.add(name)
            pending.extend(graph.get(name, ()))
        return seen

    live = reachable_without(None)
    assert {grant, debit, done} <= live, ("accepted hand-in lost a required effect", live)
    assert debit not in reachable_without(grant), "debit bypasses grant"
    assert done not in reachable_without(debit), "completion bypasses debit"


def preserve_edits(path, before, after, graph, owners, owner):
    """Reject an earlier edit disappearing. Permit serial inserted guards, not arbitrary last-writer wins."""
    missing = object()
    for key in before.keys() | after.keys():
        old, new = before.get(key, missing), after.get(key, missing)
        if old == new:
            continue
        if key in owners:
            serial = (
                old is not missing
                and new is not missing
                and isinstance(old[1], Target)
                and isinstance(new[1], Target)
                and reaches(graph, new[1].name, old[1].name)
            )
            metadata = (
                path == "GameData/GameDataList.Product.110.byml.zs"
                and "MetaData" in key
                and any(
                    field in key
                    for field in ("SaveDataOffsetPos", "SaveDataSize", "AllDataSaveOffset", "AllDataSaveSize")
                )
                and old is not missing
                and new is not missing
                and isinstance(old[1], int)
                and type(old[1]) is type(new[1])
                and new[1] > old[1]
            )
            assert serial or metadata, (path, key, "earlier writer", owners[key], "later writer", owner, old, new)
        owners[key] = owner
