"""Protect child King Zora's schedule from late diving, River owl and Domain intro writes.

The Lake shortcut can bypass both first visits. Keep their demos and the diving prize;
only skip the early Water writes. See plans/rounds/r30-king-zora.md.
"""

from functools import partial

from clawshot.formats import evfl
from clawshot.patch.plan import PatchError
from clawshot.patch.write import FileChanges

_FLOW = "Get_StoneOfWater"
_ARRIVE = "Dm_SY_BancChangeArrive"
_ENTRY = "StoneOfWater_ClearDivingGame"
_PROTECTED = "Get_StoneOfWater_IsAfter_Step05_01_Exp"
_QUERY = "EventQueryIsGameDataBoolExp"


def _check_writer(chart: evfl.Flowchart, at: int, name: str, step: str, tail: int) -> None:
    writer = chart.events[at]
    if (
        not isinstance(writer, evfl.ActionEvent)
        or writer.name != name
        or chart.actors[writer.actor].name != "ChallengeSystemActor"
        or chart.actors[writer.actor].secondary_name
        or chart.actors[writer.actor].actions[writer.action] != "EventExecuteProgressChallengeStep"
        or writer.next != tail
        or writer.params
        != {
            "ChallengeName": _FLOW,
            "StepName": step,
            "IsWaitEnd": True,
            "IsIgnoreCompletedChallenge": step != "Step02",
            "IsIgnoreChallengeProgressUI": False,
        }
    ):
        raise PatchError(f"King Zora: changed {chart.name} writer {name}: {writer!r}")


def _guard_diving(chart: evfl.Flowchart) -> None:
    entries = [entry.main_event for entry in chart.entry_points if entry.name == _ENTRY]
    if len(entries) != 1 or entries[0] == evfl.NONE:
        raise PatchError(f"King Zora: expected one {_ENTRY} start, got {entries}")
    at = entries[0]
    for name, step in (("Event293", "Step03"), ("Event471", "Step03_Impa")):
        gate = chart.events[at]
        if (
            not isinstance(gate, evfl.SwitchEvent)
            or gate.name != name
            or chart.actors[gate.actor].name != "GameDataActor"
            or chart.actors[gate.actor].secondary_name
            or chart.actors[gate.actor].queries[gate.query] != _QUERY
            or gate.params != {"GameDataName": f"{_FLOW}_IsAfter_{step}_Exp"}
            or len(gate.cases) != 1
            or gate.cases[0][0] != 0
            or gate.cases[0][1] == evfl.NONE
        ):
            raise PatchError(f"King Zora: changed diving gate {name}: {gate!r}")
        at = gate.cases[0][1]
    _check_writer(chart, at, "Event45", "Step05", evfl.NONE)

    # After Step03_Impa already implies after Step03. Reuse the redundant first test as
    # an upper bound: false (case 1) continues; Step06 and later return to MiniGame_Diving.
    first = chart.events[entries[0]]
    first.params = {"GameDataName": _PROTECTED}
    first.cases = [(1, first.cases[0][1])]


def _guard_visit(chart: evfl.Flowchart) -> None:
    # Each movie feeds a MeetImpa switch. The owl writes only on true; the intro has
    # two writers with a common graphics continuation. Never skip that continuation.
    owl = chart.name == _FLOW
    if owl:
        movie, demo, selector = "Event81", "Dm_ZoraRiver_0000", "Event218"
        writes = [(0, "Event80", "Step02")]
    else:
        movie, demo, selector = "Event48", "Dm_Zora_0000", "Event46"
        writes = [(0, "Event45", "Step03_Impa"), (1, "Event44", "Step03")]
    named = {event.name: i for i, event in enumerate(chart.events)}
    try:
        transition = chart.events[named[movie]]
        branch = chart.events[named[selector]]
        cases = [(case, named[name]) for case, name, _ in writes]
        tail = evfl.NONE if owl else named["Event551"]
    except KeyError as error:
        raise PatchError(f"King Zora: {chart.name} missing {error}") from None
    if (
        not isinstance(transition, evfl.ActionEvent)
        or chart.actors[transition.actor].name != "EventSystemActor"
        or chart.actors[transition.actor].actions[transition.action] != "EventTransition"
        or (transition.params or {}).get("EventName") != demo
        or transition.next != named[selector]
        or not isinstance(branch, evfl.SwitchEvent)
        or chart.actors[branch.actor].name != "GameDataActor"
        or chart.actors[branch.actor].secondary_name
        or chart.actors[branch.actor].queries[branch.query] != "EventQueryIsGameDataBool"
        or branch.params != {"GameDataName": "Get_StoneOfWater_MeetImpa", "Index": -1}
        or branch.cases != cases
        or _QUERY not in chart.actors[branch.actor].queries
    ):
        raise PatchError(f"King Zora: changed {demo} transition or selector: {transition!r}, {branch!r}")
    for _, name, step in writes:
        _check_writer(chart, named[name], name, step, tail)

    query = chart.actors[branch.actor].queries.index(_QUERY)
    onward = [(1, transition.next)] if owl else [(0, tail), (1, transition.next)]
    transition.next = len(chart.events)
    guard = evfl.SwitchEvent("ClawshotWaterVisit", branch.actor, query, onward, {"GameDataName": _PROTECTED})
    chart.events.append(guard)


def _guard(flow: str, data: bytes) -> bytes:
    document = evfl.read(data)
    chart = document.flowchart
    if chart is None or chart.name != flow:
        raise PatchError(f"King Zora: expected {flow} flowchart")
    if flow == _FLOW:
        _guard_diving(chart)
    _guard_visit(chart)
    result = evfl.write(document)
    if evfl.read(result) != document:
        raise PatchError(f"King Zora: {flow} guard failed read-back")
    return result


def changes() -> FileChanges:
    return {f"Event/EventFlow/{flow}.bfevfl.zs": partial(_guard, flow) for flow in (_FLOW, _ARRIVE)}
