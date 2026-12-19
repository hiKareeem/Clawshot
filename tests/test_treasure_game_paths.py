"""Invented flowcharts prove that the native reading oracle rejects lost deliveries."""

import pytest
from treasure_game_paths import ADD, assert_receipt, read_paths

from clawshot.formats import evfl

PAYLOAD = "Invented_Prize"


def charts():
    forward = {"ContentName": evfl.Argument("ContentName"), "IsMiniGame": evfl.Argument("IsMiniGame")}
    pouch = evfl.Flowchart(
        "Receiver",
        [evfl.Actor("PouchSystemActor", actions=[ADD])],
        [
            evfl.ActionEvent(
                "credit",
                0,
                0,
                evfl.NONE,
                {"Actor": evfl.Argument("ActorName"), "Num": 1, "IsGetEvent": evfl.Argument("IsGetInEvent")},
            ),
            *[
                evfl.SubFlowEvent(
                    "forward_" + str(minigame),
                    "",
                    "GetPouchContent",
                    evfl.NONE,
                    {
                        "ActorName": evfl.Argument("ActorName"),
                        "IsTreasureBox": True,
                        "IsGetInEvent": True,
                        "IsShowNumDisplay": minigame,
                    },
                )
                for minigame in (True, False)
            ],
        ],
        [
            evfl.EntryPoint("GetPouchContent", 0),
            evfl.EntryPoint("GetPouchContentByActorNameForTreasureBox", 1),
            evfl.EntryPoint("GetPouchContentByActorNameForShowPickUpWindow", 2),
        ],
    )
    opening = evfl.Flowchart(
        "Opening",
        [evfl.Actor("GameDataActor", queries=["EventQueryIsBool"])],
        [
            evfl.SubFlowEvent(
                "game", "", "shared", evfl.NONE, {"ContentName": evfl.Argument("ContentName"), "IsMiniGame": True}
            ),
            evfl.SubFlowEvent(
                "ordinary", "", "shared", evfl.NONE, {"ContentName": evfl.Argument("ContentName"), "IsMiniGame": False}
            ),
            evfl.SubFlowEvent("add", "", "dispatch", evfl.NONE, forward),
            evfl.SwitchEvent("route", 0, 0, [(0, 4), (1, 5)], {"BoolValue": evfl.Argument("IsMiniGame")}),
            evfl.SubFlowEvent(
                "game_receive",
                "Receiver",
                "GetPouchContentByActorNameForTreasureBox",
                evfl.NONE,
                {"ActorName": evfl.Argument("ContentName")},
            ),
            evfl.SubFlowEvent(
                "ordinary_receive",
                "Receiver",
                "GetPouchContentByActorNameForShowPickUpWindow",
                evfl.NONE,
                {"ActorName": evfl.Argument("ContentName")},
            ),
        ],
        [
            evfl.EntryPoint("game", 0),
            evfl.EntryPoint("ordinary", 1),
            evfl.EntryPoint("shared", 2),
            evfl.EntryPoint("dispatch", 3),
        ],
    )
    return {"Opening": opening, "Receiver": pouch}


def choose(actor, query, params):
    assert (actor, query) == ("GameDataActor", "EventQueryIsBool")
    return 0 if params["BoolValue"] else 1


@pytest.mark.parametrize("minigame", (False, True))
def test_bound_graph_reaches_the_expected_real_credit_once(minigame):
    trace = read_paths(charts(), "Opening", "game" if minigame else "ordinary", {"ContentName": PAYLOAD}, choose)
    grant = assert_receipt(trace, "Receiver", PAYLOAD, minigame=minigame)
    assert grant.event == "credit" and grant.params == {"Actor": PAYLOAD, "Num": 1, "IsGetEvent": True}


@pytest.mark.parametrize("minigame", (False, True))
@pytest.mark.parametrize(
    "fault", ("lost-content", "disconnected-dispatch", "bypassed-credit", "wrong-payload", "lost-history")
)
def test_bound_graph_rejects_broken_delivery_even_when_endpoints_still_exist(minigame, fault):
    docs = charts()
    if fault == "lost-content":
        del docs["Opening"].events[2].params["ContentName"]
    elif fault == "disconnected-dispatch":
        docs["Opening"].entry_point("shared").main_event = evfl.NONE
    elif fault == "bypassed-credit":
        docs["Receiver"].entry_point("GetPouchContent").main_event = evfl.NONE
    elif fault == "wrong-payload":
        docs["Opening"].events[2].params["ContentName"] = "Wrong_Prize"
    else:
        docs["Receiver"].events[1 if minigame else 2].params["IsGetInEvent"] = False
    trace = read_paths(docs, "Opening", "game" if minigame else "ordinary", {"ContentName": PAYLOAD}, choose)
    with pytest.raises(AssertionError):
        assert_receipt(trace, "Receiver", PAYLOAD, minigame=minigame)
