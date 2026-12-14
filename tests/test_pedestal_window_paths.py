"""Exactly one waited receipt on the selected route, not a union of dead slots."""

import copy

import pytest
from test_pedestal_window import compiled, play
from test_pedestal_window import source as source

from clawshot.formats import evfl
from clawshot.generate.rewards import catalog
from clawshot.patch import keys
from clawshot.patch import pedestal_window as window
from clawshot.patch.plan import PatchError


@pytest.mark.parametrize("reward", [slot["actor"] for slot in catalog()["slots"].values()])
@pytest.mark.parametrize("other_stone_done", [False, True])
def test_native_style_selected_zero_seven_eight_and_both_history_tails_name_the_pedestal_once(
    source, reward, other_stone_done
):
    def moved(data):
        doc = evfl.read(data)
        window._event(doc.flowchart, "Event48").params["ActorName"] = reward
        return evfl.write(doc)

    _, charts, pedestal = compiled(source, ({keys.flow_path(window.SOURCE): moved},))
    current = {"Synthetic.OtherWater": other_stone_done, "Synthetic.OtherFire": other_stone_done}
    play(charts, "DoorOfTime", "SageRoom_MeetGanondorf", current)
    play(charts, "DoorOfTime", current.pop("reserved"), current)
    assert current["grants"] == [pedestal, reward]
    assert current["messages"].count((window.MESSAGE, reward)) == 1
    assert current["stock"][pedestal] == 1 and current["stock"][reward] == 1
    assert current["HavePlayedEvent." + window.SOURCE]


@pytest.mark.parametrize("reward,node", [("Item_Stone_Fire", "FireGet"), ("Item_Stone_Water", "WaterGet")])
@pytest.mark.parametrize("defect", ["no_get", "two_gets", "history_skips_get", "unwaited"])
def test_selected_stone_route_without_exactly_one_waited_message_is_refused(source, reward, node, defect):
    def moved(data):
        doc = evfl.read(data)
        window._event(doc.flowchart, "Event48").params["ActorName"] = reward
        return evfl.write(doc)

    def broken(data):
        doc = evfl.read(data)
        chart = doc.flowchart
        call = window._event(chart, node)
        at = chart.events.index(call)
        if defect == "no_get":
            chart.entry_points.append(
                evfl.EntryPoint("CaptionOnly", chart.events.index(window._event(chart, "Caption")))
            )
            call.entry_point = "CaptionOnly"
        elif defect == "two_gets":
            chart.events.append(evfl.SubFlowEvent("SecondDefault", "", "DefaultGetMessage", call.next))
            call.next = len(chart.events) - 1
        elif defect == "history_skips_get":
            original = copy.deepcopy(call)
            original.name = "OnlyFreshGet"
            chart.events.append(original)
            owner = next(i for i, actor in enumerate(chart.actors) if actor.name == "GameDataActor")
            query = chart.actors[owner].queries.index("EventQueryIsGameDataBoolExp")
            chart.events[at] = evfl.SwitchEvent(
                node, owner, query, [(0, len(chart.events) - 1), (1, call.next)], {"GameDataName": "Synthetic.History"}
            )
        else:
            window._event(chart, "Message").params["IsWaitEnd"] = False
        return evfl.write(doc)

    with pytest.raises(PatchError, match="pedestal receipt"):
        compiled(source, ({keys.flow_path(window.SOURCE): moved, keys.flow_path(keys.POUCH): broken},))


def cut_fork(document, duplicate=False):
    chart = document.flowchart
    at = chart.events.index(window._event(chart, "Event48"))
    history = window._event(chart, "Event48").next
    window._event(chart, "Event48").next = evfl.NONE
    chart.events.append(evfl.JoinEvent("CutJoin", history))
    join = len(chart.events) - 1
    owner = len(chart.actors)
    chart.actors.append(evfl.Actor("GameSystemActor", actions=["EventPreloadBanc"]))
    chart.events.append(evfl.ActionEvent("OtherParallelWork", owner, 0))
    other = at if duplicate else len(chart.events) - 1
    chart.events.append(evfl.ForkEvent("AcquisitionCut", join, [at, other]))
    chart.entry_point("Shine_Get_C18").main_event = len(chart.events) - 1
    return document


def test_parallel_cut_requires_one_real_get_not_one_get_per_parallel_arm(source):
    def parallel(data):
        return evfl.write(cut_fork(evfl.read(data)))

    _, charts, _ = compiled(source, ({keys.flow_path(window.SOURCE): parallel},))
    current = {}
    play(charts, window.SOURCE, "Shine_Get_C18", current)
    assert current["grants"] == ["Item_Medal_Light"]
    assert current["messages"].count((window.MESSAGE, "Item_Medal_Light")) == 1
    assert current["HavePlayedEvent." + window.SOURCE]


@pytest.mark.parametrize("defect", ["orphan_get", "history_bypass", "double_fork"])
def test_rauru_cut_cannot_hide_zero_or_two_gets_behind_an_intact_event48(source, defect):
    def broken(data):
        document = evfl.read(data)
        chart = document.flowchart
        if defect == "double_fork":
            return evfl.write(cut_fork(document, duplicate=True))
        history = chart.events.index(window._event(chart, "History"))
        if defect == "orphan_get":
            chart.entry_point("Shine_Get_C18").main_event = history
        else:
            owner = next(i for i, actor in enumerate(chart.actors) if actor.name == "GameDataActor")
            chart.actors[owner].queries.append("EventQueryIsGameDataBoolExp")
            query = len(chart.actors[owner].queries) - 1
            chart.events.append(
                evfl.SwitchEvent(
                    "CutHistory",
                    owner,
                    query,
                    [(0, chart.events.index(window._event(chart, "Event48"))), (1, history)],
                    {"GameDataName": "Synthetic.RauruDone"},
                )
            )
            chart.entry_point("Shine_Get_C18").main_event = len(chart.events) - 1
        return evfl.write(document)

    with pytest.raises(PatchError, match="selected Rauru cut"):
        compiled(source, ({keys.flow_path(window.SOURCE): broken},))
