"""Synthetic Trail arrival: exercise actual switch targets, not just the new event names."""

import pytest

from clawshot.formats import byml, evfl
from clawshot.patch import keys, rolling_goron
from clawshot.patch.plan import PatchError

FLOW = "Dm_SY_BancChangeArrive"
INIT = "GoronCity_InitDemo_Arrive"
TRAIL = "Dm_SY_BancChangeArrive_GoronCity_01"
CARD = "Dm_Goron_0000"
SCENE = "SageOfFire_CityIn"
QUEST = "Get_StoneOfFire_ArriveCity"
CAMERA = "SubFlow_CustomMoveCamera"


def _native():
    transition = {"SpecialEventActionType": 1, "IsWaitEnd": True, "FadeInTypeEventEnd": 0}
    vectors = {
        f"{age}Add{what}Vector": evfl.FloatArray((1, 2, 3)) for age in ("Child", "Adult") for what in ("At", "Pos")
    }
    return evfl.Flowchart(
        FLOW,
        actors=[
            evfl.Actor("Player_Event", actions=["EventTriggerParticipateEvent"], queries=["EventQueryPlayerIsChild"]),
            evfl.Actor("EventSystemActor", actions=["EventTransition"]),
            evfl.Actor("GameDataActor", queries=["EventQueryIsGameDataBool"]),
        ],
        events=[
            evfl.ActionEvent("Event12", 0, 0, 1),
            evfl.ActionEvent("Event30", 1, 0, 2, {**transition, "EventName": CARD}),
            evfl.SubFlowEvent("Event34", "Get_StoneOfFire", QUEST),
            evfl.SwitchEvent("Event33", 0, 0, [(0, 6), (1, 4)]),
            evfl.SwitchEvent(
                "Event169", 2, 0, [(0, 6), (1, 5)], {"Index": -1, "GameDataName": f"HavePlayedEvent.{SCENE}"}
            ),
            evfl.ActionEvent("Event32", 1, 0, evfl.NONE, {**transition, "EventName": SCENE}),
            evfl.JoinEvent("Event42"),
            evfl.SubFlowEvent("Event110", "", CAMERA, params=vectors),
        ],
        entry_points=[
            evfl.EntryPoint(INIT, 0, [2]),
            evfl.EntryPoint(TRAIL, 7, [7]),
            evfl.EntryPoint("OtherArrival", 0, [2]),
            evfl.EntryPoint("GoronCity_Arrive_FromLostWood", 5),
            evfl.EntryPoint(CAMERA, 6),
        ],
    )


def _patch(chart):
    raw = evfl.write(evfl.EventFlowFile(FLOW, chart))
    return evfl.read(rolling_goron.changes()[keys.flow_path(FLOW)](raw)).flowchart


def route(chart, *, child, seen):
    """Follow the initial arrival until the engine takes over at a transition or local camera."""
    entry = chart.entry_point(INIT)
    at = entry.main_event
    trace = []
    for _ in chart.events:
        if at == evfl.NONE:
            return trace
        node = chart.events[at]
        if isinstance(node, evfl.SwitchEvent):
            actor = chart.actors[node.actor]
            query = (actor.name, actor.queries[node.query])
            if query == ("Player_Event", "EventQueryPlayerIsChild"):
                answer = child
            else:
                assert query == ("GameDataActor", "EventQueryIsGameDataBool")
                assert node.params == {"GameDataName": f"HavePlayedEvent.{SCENE}", "Index": -1}
                answer = seen
            at = dict(node.cases)[0 if answer else 1]
            continue
        if isinstance(node, evfl.SubFlowEvent):
            assert at in entry.sub_flow_events
            trace.append(node.entry_point)
        else:
            actor = chart.actors[node.actor]
            action = actor.actions[node.action]
            trace.append(node.params["EventName"] if action == "EventTransition" else action)
        at = node.next
    pytest.fail(f"arrival loop: {trace}")


def test_adult_first_repeat_and_child_after_adult():
    before = _native()
    after = _patch(before)
    start = "EventTriggerParticipateEvent"
    assert route(after, child=False, seen=False) == [start, SCENE]
    assert route(after, child=False, seen=True) == [start, CAMERA]
    assert route(after, child=True, seen=True) == [start, CARD, QUEST]
    assert route(after, child=True, seen=False) == route(before, child=True, seen=False) == [start, CARD, QUEST]
    assert after.events[: len(before.events)] == before.events
    assert after.entry_points[1:] == before.entry_points[1:]


@pytest.mark.parametrize(
    ("event", "field", "value"),
    [
        (0, "next", 2),
        (1, "next", evfl.NONE),
        (2, "entry_point", "OtherQuest"),
        (3, "cases", [(0, 4), (1, 6)]),
        (4, "params", {"Index": -1, "GameDataName": "OtherScene"}),
        (5, "next", 2),
        (7, "entry_point", "OtherLanding"),
    ],
)
def test_changed_native_boundaries_are_refused(event, field, value):
    chart = _native()
    setattr(chart.events[event], field, value)
    with pytest.raises(PatchError, match="Goron City"):
        _patch(chart)


def test_reject_wrong_actor_and_second_application():
    chart = _native()
    chart.actors[0].secondary_name = "DifferentPlayer"
    with pytest.raises(PatchError, match="Player_Event"):
        _patch(chart)
    with pytest.raises(PatchError, match="already patched"):
        _patch(_patch(_native()))


def test_analysis_keeps_child_quest_and_refuses_changed_dependencies():
    row = {"__RowId": INIT, "ChildEventList": [CARD], "SubFlowList": ["Get_StoneOfFire"]}
    peer = {"__RowId": "Peer", "ChildEventList": [SCENE]}
    transform = rolling_goron.changes()[keys.ANALYZED]
    assert byml.read(transform(byml.write([row, peer]))) == [{**row, "ChildEventList": [CARD, SCENE]}, peer]
    for invalid in (
        [],
        [peer],
        [row, row],
        [{**row, "ChildEventList": [SCENE]}],
        [row, {**peer, "ChildEventList": [INIT]}],
    ):
        with pytest.raises(PatchError, match="Goron City"):
            transform(byml.write(invalid))
