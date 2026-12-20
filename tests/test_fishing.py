"""Invented flow fixtures: real ABI and event boundaries, no extracted game content."""

from copy import deepcopy
from itertools import product

import pytest

from clawshot.formats import evfl
from clawshot.patch import fishing
from clawshot.patch.plan import PatchError

KEEP = "MiniGame_Fishing_KeepFish"
LOACH = "MiniGame_Fishing_KeepLoach"
SIZE = "MiniGame_Fishing_KeepFishSize"


def source_document():
    names = (
        "Event83",
        "Event226",
        "Event346",
        "Event581",
        "Event415",
        "Event489",
        "Event131",
        "Event112",
        "Event134",
        "Event208",
        "Event585",
        "Event575",
        "Event580",
        "Event573",
        "Event579",
        "Event572",
        "Event578",
        "Event384",
        "Event385",
        "Record",
        "Event93",
        "NoFish",
        "SinkRefused",
    )
    indices = {name: index for index, name in enumerate(names)}
    actors = [
        evfl.Actor(
            "GameDataActor",
            actions=["EventTriggerSetGameDataBool"],
            queries=["EventQueryIsGameDataBool", "EventQueryIsGameDataInt"],
        ),
        evfl.Actor("Player_Event", queries=["EventQueryPlayerIsChild"]),
        evfl.Actor("Invented", actions=["Continue", "UpdateRecord"]),
    ]

    def switch(name, query, variable, cases, value=None):
        params = {"GameDataName": variable, "Index": -1}
        if value is not None:
            params["Value"] = value
        return evfl.SwitchEvent(name, 0, query, [(case, indices[target]) for case, target in cases], params)

    def reward(name, item):
        return evfl.SubFlowEvent(name, "Invented", "Give", indices["Record"], {"ReveiveItem": item})

    events = {
        "Event83": evfl.ActionEvent("Event83", 2, 0, indices["Event226"]),
        "Event226": switch("Event226", 0, LOACH, [(0, "Event346"), (1, "Event581")]),
        "Event346": reward("Event346", "Invented loach payment"),
        "Event581": switch("Event581", 1, SIZE, [(0, "Event415"), (1, "Event489"), (2, "Event489")], 40),
        "Event415": reward("Event415", "Invented small-fish rupee"),
        "Event489": switch("Event489", 1, SIZE, [(0, "Event131"), (1, "Event112"), (2, "Event112")], 50),
        "Event131": reward("Event131", "Invented medium-fish rupee"),
        "Event112": evfl.SwitchEvent("Event112", 1, 0, [(0, indices["Event134"]), (1, indices["Event208"])]),
        "Event134": switch("Event134", 0, fishing.SINKING_LURE, [(0, "SinkRefused"), (1, "Event575")]),
        "Event208": switch("Event208", 0, fishing.SINKING_LURE, [(0, "SinkRefused"), (1, "Event585")]),
        "Event585": switch("Event585", 1, SIZE, [(0, "Event385"), (1, "Event580"), (2, "Event580")], 60),
        "Event575": switch("Event575", 0, fishing.CHILD_PRIZE, [(0, "Event384"), (1, "Event573")]),
        "Event580": switch("Event580", 0, fishing.ADULT_PRIZE, [(0, "Event385"), (1, "Event579")]),
        "Event573": evfl.SubFlowEvent(
            "Event573", "Invented", "Give", indices["Event572"], {"ReveiveItem": "Invented child prize"}
        ),
        "Event579": evfl.SubFlowEvent(
            "Event579", "Invented", "Give", indices["Event578"], {"ReveiveItem": "Invented adult prize"}
        ),
        "Event572": evfl.ActionEvent(
            "Event572", 0, 0, indices["Record"], {"GameDataName": fishing.CHILD_PRIZE, "Index": -1, "Value": True}
        ),
        "Event578": evfl.ActionEvent(
            "Event578", 0, 0, indices["Record"], {"GameDataName": fishing.ADULT_PRIZE, "Index": -1, "Value": True}
        ),
        "Event384": reward("Event384", "Invented child repeat rupee"),
        "Event385": reward("Event385", "Invented adult rupee"),
        "Record": evfl.ActionEvent("Record", 2, 1),
        "Event93": switch("Event93", 0, KEEP, [(0, "Event83"), (1, "NoFish")]),
        "NoFish": evfl.ActionEvent("NoFish", 2, 0),
        "SinkRefused": evfl.ActionEvent("SinkRefused", 2, 0),
    }
    chart = evfl.Flowchart(
        "MiniGame_Fishing",
        actors,
        [events[name] for name in names],
        [evfl.EntryPoint("GiveReward", indices["Event83"]), evfl.EntryPoint("EndFishing", indices["Event93"])],
    )
    return evfl.EventFlowFile("MiniGame_Fishing", flowchart=chart)


def run(document, *, child=True, size=10, prize=False, sinking=False, loach=False, kept=True):
    chart = document.flowchart
    flag = fishing.CHILD_PRIZE if child else fishing.ADULT_PRIZE
    other = fishing.ADULT_PRIZE if child else fishing.CHILD_PRIZE
    state = {KEEP: kept, LOACH: loach, SIZE: size, fishing.SINKING_LURE: sinking, flag: prize, other: False}
    record = 40 if child else 45
    received, trace = [], []
    index = chart.entry_point("EndFishing").main_event
    for _ in range(50):
        if index == evfl.NONE:
            return state, record, received, trace
        event = chart.events[index]
        trace.append(event.name)
        if isinstance(event, evfl.SwitchEvent):
            operation = chart.actors[event.actor].queries[event.query]
            if operation == "EventQueryPlayerIsChild":
                result = 0 if child else 1
            elif operation == "EventQueryIsGameDataBool":
                result = 0 if state[event.params["GameDataName"]] else 1
            else:
                assert operation == "EventQueryIsGameDataInt", (event, operation)
                value, threshold = state[event.params["GameDataName"]], event.params["Value"]
                result = 0 if value < threshold else 1 if value == threshold else 2
            index = dict(event.cases)[result]
        elif isinstance(event, evfl.SubFlowEvent):
            received.append(event.params["ReveiveItem"])
            index = event.next
        else:
            assert isinstance(event, evfl.ActionEvent), event
            operation = chart.actors[event.actor].actions[event.action]
            if operation == "EventTriggerSetGameDataBool":
                state[event.params["GameDataName"]] = event.params["Value"]
            elif operation == "UpdateRecord":
                record = max(record, size)
            else:
                assert operation == "Continue", (event, operation)
            index = event.next
    pytest.fail(f"Invented fishing flow did not finish: {trace}")


@pytest.fixture(scope="module")
def compiled():
    return evfl.read(fishing.patch(evfl.write(source_document())))


@pytest.mark.parametrize("child,size", tuple(product((False, True), (1, 26, 39, 40, 49, 50, 59, 60, 99))))
def test_any_normal_lure_size_gives_the_age_prize_once_without_touching_the_other_age(compiled, child, size):
    state, record, received, trace = run(compiled, child=child, size=size)
    assert received == ["Invented child prize" if child else "Invented adult prize"]
    assert state[fishing.CHILD_PRIZE if child else fishing.ADULT_PRIZE] is True
    assert state[fishing.ADULT_PRIZE if child else fishing.CHILD_PRIZE] is False
    assert record == max(40 if child else 45, size)
    assert trace.index("Event573" if child else "Event579") < trace.index("Event572" if child else "Event578")
    repeated = run(compiled, child=child, size=size, prize=True)
    original = run(source_document(), child=child, size=size, prize=True)
    assert repeated[:3] == original[:3]
    assert "Invented child prize" not in repeated[2] and "Invented adult prize" not in repeated[2]


@pytest.mark.parametrize(
    "child,prize,sinking,loach,size",
    [
        (child, prize, sinking, loach, size)
        for child, prize, sinking, loach, size in product(
            (False, True), (False, True), (False, True), (False, True), (10, 40, 50, 60, 99)
        )
        if prize or sinking or loach
    ],
)
def test_native_repeat_lure_and_loach_outcomes_remain_native(compiled, child, prize, sinking, loach, size):
    before = run(source_document(), child=child, prize=prize, sinking=sinking, loach=loach, size=size)
    after = run(compiled, child=child, prize=prize, sinking=sinking, loach=loach, size=size)
    assert after[:3] == before[:3]
    assert [name for name in after[3] if not name.startswith(fishing.PREFIX)] == before[3]


def test_no_kept_fish_cannot_reach_a_reward_or_change_the_record(compiled):
    state, record, received, trace = run(compiled, kept=False)
    assert received == [] and record == 40
    assert not state[fishing.CHILD_PRIZE] and not state[fishing.ADULT_PRIZE]
    assert trace == ["Event93", "NoFish"]


def test_only_one_original_edge_changes_and_exactly_four_queries_are_added(compiled):
    original = source_document()
    before, after = original.flowchart, compiled.flowchart
    expected = deepcopy(before.events)
    gate = next(event for event in expected if event.name == "Event226")
    gate.cases[1] = (1, len(before.events))
    assert after.events[: len(before.events)] == expected
    assert len(after.events) == len(before.events) + 4
    assert after.actors == before.actors and after.entry_points == before.entry_points
    assert all(isinstance(event, evfl.SwitchEvent) for event in after.events[len(before.events) :])


@pytest.mark.parametrize("event_name", ["Event226", "Event581", "Event489", "Event585", "Event575", "Event580"])
def test_changed_native_boundaries_refuse_instead_of_guessing(event_name):
    original = source_document()
    event = next(event for event in original.flowchart.events if event.name == event_name)
    event.params["Unexpected"] = 1
    with pytest.raises(PatchError, match="native boundary differs"):
        fishing.patch(evfl.write(original))


def test_duplicate_installation_refuses(compiled):
    with pytest.raises(PatchError, match="already installed"):
        fishing.patch(evfl.write(compiled))


@pytest.mark.parametrize("child,size", tuple(product((False, True), (10, 39, 50, 60, 99))))
def test_sinking_lure_never_gains_an_unearned_first_prize(compiled, child, size):
    state, _, received, trace = run(compiled, child=child, size=size, sinking=True)
    assert not state[fishing.CHILD_PRIZE] and not state[fishing.ADULT_PRIZE]
    assert "Invented child prize" not in received and "Invented adult prize" not in received
    assert "Event581" in trace


def test_existing_grant_followup_still_runs_before_the_original_once_flag():
    original = source_document()
    chart = original.flowchart
    grant = next(event for event in chart.events if event.name == "Event573")
    tail = grant.next
    grant.next = len(chart.events)
    chart.events.append(
        evfl.ActionEvent(
            "InventedBagFollowup",
            0,
            0,
            tail,
            {"GameDataName": "InventedBagOwned", "Index": -1, "Value": True},
        )
    )
    compiled = evfl.read(fishing.patch(evfl.write(original)))
    state, _, received, trace = run(compiled)
    assert received == ["Invented child prize"] and state["InventedBagOwned"] is True
    assert trace.index("Event573") < trace.index("InventedBagFollowup") < trace.index("Event572")
    assert state[fishing.CHILD_PRIZE] is True
