"""Synthetic conversation outcomes, independent of later trade items or route stages."""

import pytest

from clawshot.formats import evfl
from clawshot.patch.plan import PatchError
from clawshot.patch.trade_availability import route_transform
from clawshot.patch.trade_handins import Check


def fixture():
    actor = evfl.Actor("GameDataActor", queries=["EventQueryIsGameDataBoolExp"])
    events = [
        evfl.SwitchEvent("Gate", 0, 0, [(0, 1), (1, 2)], {"GameDataName": "LegacyMushroomStage"}),
        evfl.SwitchEvent("LaterGate", 0, 0, [(0, 3), (1, 4)], {"GameDataName": "LegacyFadoStage"}),
        evfl.SubFlowEvent("Before", "SyntheticDialogue", "BeforeMushroom", evfl.NONE),
        evfl.SubFlowEvent("Sale", "SyntheticShop", "BuyBluePotion", evfl.NONE),
        evfl.SubFlowEvent("DeliverLater", "SyntheticDialogue", "DeliverToFado", evfl.NONE),
    ]
    chart = evfl.Flowchart("SyntheticGranny", [actor], events, [evfl.EntryPoint("Talk", 0)])
    check = Check("Mushroom", chart.name, "Source", "ActorName", "SyntheticReward", "Wrapper", "Give", ())
    routes = {
        "Gate": {"native": "LegacyMushroomStage", "check": check.name, "true_target": "Sale", "false_target": "Before"}
    }
    return evfl.EventFlowFile(chart.name, flowchart=chart), check, routes


def outcome(chart, flags):
    index = chart.entry_point("Talk").main_event
    for _ in range(10):
        node = chart.events[index]
        if isinstance(node, evfl.SubFlowEvent):
            return node.entry_point
        assert isinstance(node, evfl.SwitchEvent)
        actor = chart.actors[node.actor]
        query = actor.queries[node.query]
        if query == "EventQueryIsGameDataBool":
            assert node.params["Index"] == -1
            value = flags.get(node.params["GameDataName"], False)
        elif query == "EventQueryIsGameDataBoolExp":
            # A Bool field is not a native expression in this fixture.
            assert node.params["GameDataName"] in {"LegacyMushroomStage", "LegacyFadoStage"}
            value = flags.get(node.params["GameDataName"], False)
        else:
            raise AssertionError(f"unsupported native query {query}")
        index = dict(node.cases)[0 if value else 1]
    raise AssertionError("dialogue did not finish")


@pytest.mark.parametrize(
    "done,legacy,later,expected",
    [
        (True, False, False, "BuyBluePotion"),
        (False, True, True, "BeforeMushroom"),
        (False, False, False, "BeforeMushroom"),
    ],
)
def test_mushroom_check_alone_controls_sale_without_requiring_fado(done, legacy, later, expected):
    document, check, routes = fixture()
    encoded = route_transform(document.flowchart.name, routes, {check.name: check})(evfl.write(document))
    chart = evfl.read(encoded).flowchart
    assert (
        outcome(
            chart,
            {check.flag: done, "LegacyMushroomStage": legacy, "LegacyFadoStage": later, "IsGet.LaterTradeToken": True},
        )
        == expected
    )


def test_changed_native_conversation_gate_is_not_silently_rebound():
    document, check, routes = fixture()
    document.flowchart.events[0].params["GameDataName"] = "UnrelatedStory"
    with pytest.raises(PatchError, match="native conversation gate differs"):
        route_transform(document.flowchart.name, routes, {check.name: check})(evfl.write(document))
