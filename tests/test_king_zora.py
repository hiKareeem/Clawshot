"""First diving win, River owl and Domain intro in and out of native Water order."""

import pytest

from clawshot.formats import evfl
from clawshot.patch import king_zora
from clawshot.patch.plan import PatchError

FLOW = "Get_StoneOfWater"
PATH = f"Event/EventFlow/{FLOW}.bfevfl.zs"
ENTRY = "StoneOfWater_ClearDivingGame"
OWL = "StoneOfWater_TalkKaepora_ZoraRiver"
INTRO = "Goto_ZoraDomain"
ARRIVE = "Dm_SY_BancChangeArrive"
MEET = "Get_StoneOfWater_MeetImpa"
STEPS = (
    "NotReady",
    "Ready",
    "Step01",
    "Step02",
    "Step03",
    "Step03_Impa",
    "Step04",
    "Step05",
    "Step05_01",
    "Step06",
    "Step07",
    "Step08",
    "Step09",
    "Step10",
    "Step11",
    "Step12",
    "Step13",
    "Step13_01",
    "Step14",
    "Complete",
)


def _progress(name, step, tail=evfl.NONE):
    return evfl.ActionEvent(
        name,
        0,
        0,
        tail,
        {
            "ChallengeName": FLOW,
            "StepName": step,
            "IsWaitEnd": True,
            "IsIgnoreCompletedChallenge": step != "Step02",
            "IsIgnoreChallengeProgressUI": False,
        },
    )


def _actors():
    return [
        evfl.Actor("ChallengeSystemActor", actions=["EventExecuteProgressChallengeStep"]),
        evfl.Actor("GameDataActor", queries=["EventQueryIsGameDataBoolExp", "EventQueryIsGameDataBool"]),
        evfl.Actor("EventSystemActor", actions=["EventTransition"]),
    ]


def _arrival():
    return evfl.Flowchart(
        ARRIVE,
        actors=[*_actors(), evfl.Actor("PostProcessingActor", actions=["Reset", "Shade"])],
        events=[
            evfl.ActionEvent("Event48", 2, 0, 1, {"EventName": "Dm_Zora_0000"}),
            evfl.SwitchEvent("Event46", 1, 1, [(0, 3), (1, 2)], {"GameDataName": MEET, "Index": -1}),
            _progress("Event44", "Step03", 4),
            _progress("Event45", "Step03_Impa", 4),
            evfl.ActionEvent("Event551", 3, 0, 5),
            evfl.ActionEvent("Event554", 3, 1),
            evfl.ActionEvent("Lake", 3, 0),
        ],
        entry_points=[evfl.EntryPoint(INTRO, 0), evfl.EntryPoint("FromLake", 6)],
    )


def _water():
    # Different event order from execution order. Another entry uses the same lower bound.
    return evfl.Flowchart(
        FLOW,
        actors=_actors(),
        events=[
            _progress("Event45", "Step05"),
            evfl.SwitchEvent("Event471", 1, 0, [(0, 0)], {"GameDataName": "Get_StoneOfWater_IsAfter_Step03_Impa_Exp"}),
            evfl.SwitchEvent("Event293", 1, 0, [(0, 1)], {"GameDataName": "Get_StoneOfWater_IsAfter_Step03_Exp"}),
            evfl.SwitchEvent("Other", 1, 0, [(0, 4)], {"GameDataName": "Get_StoneOfWater_IsAfter_Step03_Exp"}),
            evfl.ReturnEvent("End", 0),
            evfl.ActionEvent("Event81", 2, 0, 6, {"EventName": "Dm_ZoraRiver_0000"}),
            evfl.SwitchEvent("Event218", 1, 1, [(0, 7)], {"GameDataName": MEET, "Index": -1}),
            _progress("Event80", "Step02"),
        ],
        entry_points=[evfl.EntryPoint("OtherTalk", 3), evfl.EntryPoint(ENTRY, 2), evfl.EntryPoint(OWL, 5)],
    )


def _first_win(current, prize):
    diving = evfl.Flowchart(
        "MiniGame_Diving",
        actors=[evfl.Actor("GameDataActor", actions=["EventTriggerSetGameDataBool"])],
        events=[
            evfl.SubFlowEvent("Give", "Receipt", "Grant", 1, {"ActorName": prize}),
            evfl.SubFlowEvent("Story", FLOW, ENTRY, 2),
            evfl.ActionEvent("Clear", 0, 0, params={"GameDataName": "MiniGame_Diving_Cleared", "Value": True}),
        ],
        entry_points=[evfl.EntryPoint("FirstClear", 0, [0, 1])],
    )
    return _play(current, diving, "FirstClear", _water())


def _play(current, start, entry, *others, met_impa=False):
    charts = {}
    changes = king_zora.changes()
    for chart in (start, *others):
        path = f"Event/EventFlow/{chart.name}.bfevfl.zs"
        data = evfl.write(evfl.EventFlowFile(chart.name, chart))
        charts[chart.name] = evfl.read(changes[path](data) if path in changes else data).flowchart
    trace = []

    def run(chart, entry):
        nonlocal current
        at = chart.entry_point(entry).main_event
        for _ in chart.events:
            if at == evfl.NONE:
                return
            event = chart.events[at]
            if isinstance(event, evfl.SwitchEvent):
                expression = event.params["GameDataName"]
                query = chart.actors[event.actor].queries[event.query]
                if query == "EventQueryIsGameDataBool":
                    assert expression == MEET
                    answer = met_impa
                else:
                    assert query == "EventQueryIsGameDataBoolExp"
                    cutoff = expression.removeprefix("Get_StoneOfWater_IsAfter_").removesuffix("_Exp")
                    answer = STEPS.index(current) > STEPS.index(cutoff)
                at = dict(event.cases).get(0 if answer else 1, evfl.NONE)
                continue
            if isinstance(event, evfl.SubFlowEvent):
                if event.flowchart == "Receipt":
                    trace.append(event.params["ActorName"])
                else:
                    run(charts[event.flowchart], event.entry_point)
            elif chart.actors[event.actor].name == "EventSystemActor":
                trace.append(event.params["EventName"])
            elif chart.actors[event.actor].name == "PostProcessingActor":
                trace.append(chart.actors[event.actor].actions[event.action])
            elif chart.actors[event.actor].name == "ChallengeSystemActor":
                current = event.params["StepName"]
                trace.append(current)
            else:
                trace.append((event.params["GameDataName"], event.params["Value"]))
            at = event.next
        assert at == evfl.NONE, trace

    run(charts[start.name], entry)
    return current, trace


@pytest.mark.parametrize("current", STEPS)
@pytest.mark.parametrize("prize", ["Item_Scale_Silver", "ShuffledPrize"])
def test_first_dive_preserves_letter_and_later_progress_without_losing_the_win(current, prize):
    result, trace = _first_win(current, prize)
    writes = ["Step05"] if current in ("Step04", "Step05", "Step05_01") else []
    assert result == ("Step05" if writes else current)
    assert trace == [prize, *writes, ("MiniGame_Diving_Cleared", True)]


@pytest.mark.parametrize("current", STEPS)
@pytest.mark.parametrize("met_impa", [False, True])
def test_river_owl_keeps_movie_and_only_advances_early_impa_route(current, met_impa):
    result, trace = _play(current, _water(), OWL, met_impa=met_impa)
    writes = met_impa and STEPS.index(current) < STEPS.index("Step06")
    assert result == ("Step02" if writes else current)
    assert trace == ["Dm_ZoraRiver_0000"] + (["Step02"] if writes else [])


@pytest.mark.parametrize("current", STEPS)
@pytest.mark.parametrize("met_impa", [False, True])
def test_first_river_arrival_keeps_both_impa_routes_and_graphics_tail(current, met_impa):
    result, trace = _play(current, _arrival(), INTRO, met_impa=met_impa)
    writes = STEPS.index(current) < STEPS.index("Step06")
    step = "Step03_Impa" if met_impa else "Step03"
    assert result == (step if writes else current)
    assert trace == ["Dm_Zora_0000", *([step] if writes else []), "Reset", "Shade"]


def test_lake_first_leaves_intro_for_after_letter_and_first_owl():
    assert _play("Step01", _arrival(), "FromLake") == ("Step01", ["Reset"])
    # Show the Letter at the Lake-side destination. Only the child River visits remain.
    after_owl, owl = _play("Step07", _water(), OWL, met_impa=True)
    after_intro, intro = _play(after_owl, _arrival(), INTRO, met_impa=True)
    assert (after_owl, after_intro) == ("Step07", "Step07")
    assert owl + intro == ["Dm_ZoraRiver_0000", "Dm_Zora_0000", "Reset", "Shade"]


@pytest.mark.parametrize("build", [_water, _arrival])
def test_only_the_diving_gate_and_post_movie_edges_change(build):
    native = build()
    path = f"Event/EventFlow/{native.name}.bfevfl.zs"
    result = king_zora.changes()[path](evfl.write(evfl.EventFlowFile(native.name, native)))
    patched = evfl.read(result).flowchart
    if native.name == FLOW:
        start = native.entry_point(ENTRY).main_event
        patched.events[start] = native.events[start]
    movie = native.entry_point(OWL if native.name == FLOW else INTRO).main_event
    patched.events[movie].next = native.events[movie].next
    patched.events.pop()
    assert patched == native


@pytest.mark.parametrize("build", [_water, _arrival])
@pytest.mark.parametrize("change", ["movie", "branch", "step", "tail"])
def test_changed_visit_chain_is_rejected(build, change):
    chart = build()
    start = chart.entry_point(OWL if chart.name == FLOW else INTRO).main_event
    movie, branch, writer = chart.events[start : start + 3]
    if change == "movie":
        movie.params["EventName"] = "DifferentScene"
    elif change == "branch":
        branch.cases = [(1 - case, target) for case, target in branch.cases]
    elif change == "step":
        writer.params["StepName"] = "Step07"
    else:
        writer.next = start
    path = f"Event/EventFlow/{chart.name}.bfevfl.zs"
    with pytest.raises(PatchError, match="King Zora"):
        king_zora.changes()[path](evfl.write(evfl.EventFlowFile(chart.name, chart)))


@pytest.mark.parametrize("change", ["entry", "first", "second", "step", "tail"])
def test_changed_diving_chain_is_rejected(change):
    chart = _water()
    if change == "entry":
        chart.entry_point(ENTRY).main_event = 1
    elif change == "first":
        chart.events[2].cases = [(0, 0)]
    elif change == "second":
        chart.events[1].cases = [(1, 0)]
    elif change == "step":
        chart.events[0].params["StepName"] = "Step07"
    else:
        chart.events[0].next = 4
    with pytest.raises(PatchError, match="King Zora"):
        king_zora.changes()[PATH](evfl.write(evfl.EventFlowFile(FLOW, chart)))
