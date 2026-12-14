"""Invented admission flow; this exercises conditions and retained operations, not the native minigame."""

import pytest

from clawshot.formats import evfl, msbt, sarc
from clawshot.patch import story_gates
from clawshot.world import CHILD, Search, build_world
from clawshot.world.load import load_spec
from clawshot.world.rules import ALL_TIMES


def fixture():
    return evfl.EventFlowFile(
        "SyntheticBowling",
        evfl.Flowchart(
            "MiniGame_BombchuBowling",
            [
                evfl.Actor("GameDataActor", queries=["EventQueryIsGameDataBoolExp"]),
                evfl.Actor(
                    "PouchSystemActor",
                    actions=["ChargeFee", "Loan", "Prize"],
                    queries=["EventQueryIsExistInPouch", "EventQueryHasRuppe"],
                ),
                evfl.Actor("Npc_EventStarter", actions=["EventTalk"]),
            ],
            [
                evfl.SwitchEvent("Event137", 0, 0, [(0, 1), (1, 6)], {"GameDataName": story_gates.FIRE_COMPLETE}),
                evfl.SwitchEvent("NativeFee", 1, 1, [(0, 2), (1, 7)], {"Value": 10}),
                evfl.ActionEvent("NativeCharge", 1, 0, 3, {"Num": 10}),
                evfl.ActionEvent("NativeLoan", 1, 1, 4, {"UsingItemMiniGame": 9, "ItemNum": 10}),
                evfl.ActionEvent("NativePrize", 1, 2, 5, {"Reward": "Synthetic prize"}),
                evfl.ReturnEvent("Played", 0),
                evfl.ActionEvent(
                    "Event182", 2, 0, 8, {"MessageId": "Synthetic:ClosedForDeliveries", "ChangeMstxtForActor": False}
                ),
                evfl.ReturnEvent("InsufficientMoney", 1),
                evfl.ActionEvent("OldDeliveryTail", 2, 0, evfl.NONE, {"MessageId": "Synthetic:GoronSupplies"}),
            ],
            [evfl.EntryPoint("Talk", 0)],
        ),
    )


def play(document, *, owned=None, rupees=10, fire=False):
    owned = owned or {}
    chart = document.flowchart
    at = chart.entry_point("Talk").main_event
    state = {"rupees": rupees, "loan": 0, "prizes": [], "messages": [], "result": None}
    for _ in range(30):
        if at == evfl.NONE:
            return state
        event = chart.events[at]
        if isinstance(event, evfl.ReturnEvent):
            state["result"] = event.name
            return state
        actor = chart.actors[event.actor]
        if isinstance(event, evfl.SwitchEvent):
            query = actor.queries[event.query]
            if query == "EventQueryIsGameDataBoolExp":
                yes = fire
            elif query == "EventQueryIsExistInPouch":
                yes = owned.get(event.params["Actor"], 0) >= event.params["Num"]
            elif query == "EventQueryHasRuppe":
                yes = state["rupees"] >= event.params["Value"]
            else:
                pytest.fail(f"unknown admission query {query}")
            at = dict(event.cases)[0 if yes else 1]
            continue
        operation = actor.actions[event.action]
        if operation == "EventTalk":
            state["messages"].append(event.params["MessageId"])
        elif operation == "ChargeFee":
            state["rupees"] -= event.params["Num"]
        elif operation == "Loan":
            state["loan"] = event.params["ItemNum"]
        elif operation == "Prize":
            state["prizes"].append(event.params["Reward"])
        else:
            pytest.fail(f"unknown fixture operation {operation}")
        at = event.next
    pytest.fail("Bowling admission did not finish")


@pytest.fixture
def patched():
    return evfl.read(story_gates.bowling(evfl.write(fixture())))


@pytest.mark.parametrize("bag", story_gates.BOMB_BAGS)
@pytest.mark.parametrize("fire", [False, True])
def test_bag_alone_admits_without_personal_bombchus_or_strength_and_retains_fee_loan_prize(patched, bag, fire):
    state = play(patched, owned={bag: 1}, fire=fire)
    assert state == {"rupees": 0, "loan": 10, "prizes": ["Synthetic prize"], "messages": [], "result": "Played"}


@pytest.mark.parametrize("fire", [False, True])
def test_story_or_loose_bombchus_do_not_replace_the_bag(patched, fire):
    state = play(patched, owned={"Item_Bombchu": 99}, fire=fire)
    assert state["rupees"] == 10 and state["loan"] == 0 and state["prizes"] == []
    assert state["messages"] == [story_gates.BOWLING_MESSAGE]


def test_zero_stock_of_a_bag_is_not_ownership(patched):
    state = play(patched, owned=dict.fromkeys(story_gates.BOMB_BAGS, 0), fire=True)
    assert state["messages"] == [story_gates.BOWLING_MESSAGE]
    assert state["rupees"] == 10 and state["loan"] == 0


def test_native_insufficient_funds_still_denies_the_game(patched):
    state = play(patched, owned={story_gates.BOMB_BAGS[0]: 1}, rupees=9)
    assert state == {"rupees": 9, "loan": 0, "prizes": [], "messages": [], "result": "InsufficientMoney"}


def test_no_payment_loan_prize_or_actor_binding_is_rewritten(patched):
    before = fixture().flowchart
    after = patched.flowchart
    assert before.actors == after.actors
    assert before.entry_points == after.entry_points
    for old, new in zip(before.events, after.events, strict=False):
        if old.name not in ("Event137", "Event182"):
            assert new == old


def test_refusal_resolves_to_bag_requirement_not_a_story_delivery_message(patched):
    original = msbt.Msbt({"Shop_03": ["Synthetic capacity."], "Shop_10": ["Synthetic old story."]}, 7)
    archive = sarc.write(
        {member: msbt.write(original) for member in (story_gates.MESSAGE_FILE, *story_gates.STOCK_MESSAGE_FILES)}
    )
    written = sarc.read(story_gates.refusal_text(archive))
    state = play(patched)
    member, label = state["messages"][0].split(":")
    message = msbt.plain(msbt.read(written[member + ".msbt"]).messages[label])
    assert message == "You need a Bomb Bag\nto play Bombchu Bowling."


@pytest.fixture(scope="module")
def world():
    return build_world(load_spec())


@pytest.mark.parametrize("bag", ["Bomb Bag", "Bomb Bag (30)", "Bomb Bag (40)"])
@pytest.mark.parametrize(
    "name",
    [
        "Market Bombchu Bowling First Prize",
        "Market Bombchu Bowling Second Prize",
        "Market Bombchu Bowling Bombchus",
        "Market Bombchu Bowling Bomb",
    ],
)
def test_all_four_logic_checks_use_the_bag_not_king_dodongo_or_explosive_ammunition(world, bag, name):
    search = Search(world)
    search.collect(bag)
    counts = search.counts
    assert world.locations[name].rule(counts, CHILD, ALL_TIMES)
    assert "Defeat King Dodongo" not in counts
    assert not world.locations[name].rule({"Defeat King Dodongo": 1, "Bombchus (10)": 1}, CHILD, ALL_TIMES)
