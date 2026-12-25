"""Magic bean soil in the tracker (round 27 cs27b): planted soil stays planted, an unplanted spot needs one bean in
hand, and with none the finite seller's next price is the restock shortage. Synthetic world, saves and invented soil
flags; the production ``can_plant_bean`` helper, whose generator logic still asks for ten beans."""

from dataclasses import replace

import pytest
from test_tracker_logic_inventory import seed
from test_tracker_restock import BLOCKED, NOW, RESTOCK, RUPEES, SMALL, SWORD, on_hand, shortages, tracker, verdict
from test_tracker_state import parse

from clawshot.tracker import logic as tracker_logic
from clawshot.world import Search, build_world, load_spec

BEANS, BEAN = "Magic Beans", "Item_MagicBean"
SELLER = "ZR Magic Bean Salesman"
SALES = "Get_MagicBeans"  # the seller's saved Int: beans sold so far; the next costs (1 + sold) * 10, none after 10
# Invented flag names: the real per-soil Bools live only in the mapping.
FLAGS = {"Plot A": "TestPlantedA", "Plot B": "TestPlantedB"}
CHECKS = ("Plot A platform", "Plot B platform", "Plot B sprout", "Plot B bugs")


@pytest.fixture(autouse=True)
def soil_spots(monkeypatch):
    # A configured spot whose region this world lacks is never read as planted.
    spots = {**{plot: {"flag": flag} for plot, flag in FLAGS.items()}, "Elsewhere": {"flag": "TestPlantedElsewhere"}}
    mapping = replace(tracker_logic.load_mapping(), bean_spots=spots)
    monkeypatch.setattr(tracker_logic, "load_mapping", lambda: mapping)


def bean_world(seller_behind_soil=False):
    """Two soil plots, adult platforms above each and a child sprout check at Plot B, plus the seller. A child
    reaches Plot A only with the Kokiri Sword, an adult always. ``seller_behind_soil``: the seller's river is reached
    only by planting at Plot B, instead of straight from Root."""
    helpers = load_spec()["helpers"]
    river = {"River": "can_plant_bean"} if seller_behind_soil else {}
    platform = {"type": "Chest", "rule": "is_adult and here(can_plant_bean)"}
    return build_world(
        {
            "start": "Root",
            "goal": "True",
            "settings": {"plant_beans": False},
            "items": {"Kokiri Sword": {}, "Magic Bean": {}, "Buy Magic Bean": {"alias": ["Magic Bean", 10]}},
            "helpers": {name: helpers[name] for name in ("is_child", "is_adult", "can_plant_bean")},
            "regions": [
                {
                    "name": "Root",
                    "exits": {"Plot A": "is_adult or Kokiri_Sword", "Plot B": "True"}
                    | ({} if seller_behind_soil else {"River": "True"}),
                },
                {
                    "name": "River",
                    "locations": {SELLER: {"type": "NPC", "vanilla": "Buy Magic Bean", "rule": "is_child"}},
                },
                {"name": "Plot A", "locations": {"Plot A platform": platform}},
                {
                    "name": "Plot B",
                    "exits": river,
                    "locations": {
                        "Plot B platform": platform,
                        "Plot B sprout": {"type": "Chest", "rule": "is_child and can_plant_bean"},
                        "Plot B bugs": {"type": "Chest", "rule": "is_child"},  # at the soil, but no bean needed
                    },
                },
            ],
        }
    )


@pytest.fixture(scope="module")
def world():
    return bean_world()


def saved(beans=0, *, sales=0, soil=None, rupees=None, sword=1):
    """A synthetic save; ``None`` leaves that field out (unread). ``soil``: plot -> planted True/False/None, the other
    plots unplanted. Rupees are unread unless given."""
    planted = {**dict.fromkeys(FLAGS, False), **(soil or {})}
    bools = {FLAGS[plot]: value for plot, value in planted.items() if value is not None}
    stocks = {BEAN: beans, SWORD: sword, **SMALL, "Item_Wallet_Medium": 0, "Item_Wallet_Large": 0}
    ints = {f"PouchData.{actor}.StockNum": n for actor, n in stocks.items() if n is not None}
    ints |= {name: n for name, n in ((SALES, sales), ("PlayerStatus.CurrentRupee", rupees)) if n is not None}
    return parse(bools, ints)


def annotate_state(logic, save):
    entries = [{"id": name, "collected": False} for name in CHECKS]
    state = {"areas": [{"checks": entries}]}
    logic.annotate(state, seed(), save)
    return state, {entry["id"]: entry for entry in entries}


def annotate(logic, save):
    return annotate_state(logic, save)[1]


def ages(child=BLOCKED, adult=BLOCKED):
    either = next((display for display in (NOW, RESTOCK) if display in (child, adult)), BLOCKED)
    return {"child": child, "adult": adult, "either": either}


def adult_only(display):  # a platform: only adult rides it
    return ages(adult=display)


def after_planting(display):
    return {"child": BLOCKED, "adult": BLOCKED, "either": display}


def child_only(display):  # only a child plants
    return ages(child=display)


def bean_shortage(row, age):
    """The single shortage named for ``age``: beans (held, required) and the seller's (region, ages, price)."""
    [need] = row["restock_requirements"][age]
    assert need["item"] == BEANS
    [source] = need["sources"]
    return (need["held"], need["required"]), (source["region"], source["ages"], source["purchase"]["price"])


@pytest.mark.parametrize("beans", [1, 5])
def test_one_bean_in_hand_opens_every_reachable_unplanted_spot(world, beans):
    # The seller is sold out: the bean in hand is enough on its own.
    rows = annotate(tracker(world), saved(beans, sales=10))
    assert verdict(rows["Plot A platform"]) == verdict(rows["Plot B platform"]) == after_planting(NOW)
    assert verdict(rows["Plot B sprout"]) == child_only(NOW)
    assert on_hand(rows["Plot A platform"], "either") == on_hand(rows["Plot B sprout"], "child") == {BEANS}


def test_planted_soil_does_not_rely_on_the_bean_in_hand(world):
    rows = annotate(tracker(world), saved(1, sales=10, soil={"Plot A": True}))
    assert verdict(rows["Plot A platform"]) == adult_only(NOW)
    assert verdict(rows["Plot B platform"]) == after_planting(NOW)
    assert not on_hand(rows["Plot A platform"], "adult")
    assert on_hand(rows["Plot B platform"], "either") == {BEANS}


@pytest.mark.parametrize(("sales", "price"), [(0, 10), (9, 100)])
def test_no_bean_with_the_seller_reachable_is_restock_at_its_next_price(world, sales, price):
    # Rupees unread: the wallet's capacity is the budget, not an empty purse, so no rupee shortfall is named.
    rows = annotate(tracker(world), saved(0, sales=sales))
    assert verdict(rows["Plot A platform"]) == verdict(rows["Plot B platform"]) == after_planting(RESTOCK)
    assert verdict(rows["Plot B sprout"]) == child_only(RESTOCK)
    seller = ((0, 1), ("River", ["child"], price))
    assert bean_shortage(rows["Plot B sprout"], "child") == bean_shortage(rows["Plot A platform"], "either") == seller


def test_a_sold_out_seller_and_no_bean_leave_unplanted_spots_unreachable(world):
    rows = annotate(tracker(world), saved(0, sales=10))
    for name in ("Plot A platform", "Plot B platform", "Plot B sprout"):
        assert verdict(rows[name]) == ages(), name


def test_planted_soil_counts_for_good_but_each_save_is_read_afresh(world):
    logic = tracker(world)
    for planted, display in ((True, NOW), (False, BLOCKED), (True, NOW)):
        rows = annotate(logic, saved(0, sales=10, soil={"Plot A": planted}))
        assert verdict(rows["Plot A platform"]) == adult_only(display), planted
        assert verdict(rows["Plot B platform"]) == verdict(rows["Plot B sprout"]) == ages(), planted


def test_planted_soil_needs_no_child_visit(world):
    logic = tracker(world)
    # Without the sword a child cannot reach Plot A; its sprout, planted before, still carries adult up.
    planted = annotate(logic, saved(0, sales=10, sword=0, soil={"Plot A": True}))
    assert verdict(planted["Plot A platform"]) == adult_only(NOW)
    unplanted = annotate(logic, saved(1, sales=10, sword=0))
    assert verdict(unplanted["Plot A platform"]) == ages()  # the bean in hand cannot reach that soil
    assert verdict(unplanted["Plot B platform"]) == after_planting(NOW)


def test_unread_seller_count_is_not_assumed_to_have_beans_left(world):
    logic = tracker(world)
    rows = annotate(logic, saved(0, sales=None))
    for name in ("Plot A platform", "Plot B platform", "Plot B sprout"):
        assert verdict(rows[name]) == ages(), name
    assert verdict(annotate(logic, saved(1, sales=None))["Plot B sprout"]) == child_only(NOW)


def test_unread_bean_stock_is_not_a_known_shortage(world):
    state, rows = annotate_state(tracker(world), saved(None, sales=0))
    assert "magic_beans" in state["logic"]["unknown_items"]
    for name in ("Plot A platform", "Plot B platform", "Plot B sprout"):
        assert RESTOCK not in verdict(rows[name]).values(), name


def test_unread_soil_is_not_planted_but_a_bean_in_hand_still_works(world):
    logic = tracker(world)
    unread = {"Plot A": None}
    assert verdict(annotate(logic, saved(0, sales=10, soil=unread))["Plot A platform"]) == ages()
    assert verdict(annotate(logic, saved(1, sales=10, soil=unread))["Plot A platform"]) == adult_only(NOW)


@pytest.mark.parametrize("soil", [False, True, None])
def test_empty_stock_does_not_prove_a_permanent_platform_is_missing(world, soil):
    save = saved(0, sales=1, rupees=50, soil={"Plot A": soil})
    row = annotate(tracker(world), save)["Plot A platform"]
    assert row["in_logic"] == {"child": False, "adult": soil is not False, "either": True}, row
    if soil is not False:
        assert not row["restock"]["adult"] and not row.get("restock_requirements", {}).get("adult")
    if soil is None:
        [first] = row["after_steps"]["adult"]
        assert first["unknown"] and not first["blocked"] and "Plant" in first["condition"]


def test_zero_sales_disprove_an_unread_planting_only_when_the_seller_is_the_only_source(world):
    session = tracker(world)
    for sales in (1, 0, 1):
        row = annotate(session, saved(0, sales=sales, rupees=50, soil={"Plot A": None}))["Plot A platform"]
        assert row["in_logic"] == {"child": False, "adult": bool(sales), "either": True}, row
        [first] = row["after_steps"]["adult"]
        assert first["unknown"] is bool(sales) and first["blocked"] is not bool(sales), first


@pytest.mark.parametrize("other", ["held", "start", "alias", "other location", "event"])
def test_zero_sales_are_not_conclusive_with_another_possible_bean_source(world, other):
    if other in ("start", "alias"):
        world = replace(world, start_items=("Magic Bean" if other == "start" else "Buy Magic Bean",))
    elif other == "other location":
        gift = replace(world.locations[SELLER], name="Bean gift", vanilla="Magic Bean", type="Chest")
        world = replace(world, locations=world.locations | {gift.name: gift})
    elif other == "event":
        gift = replace(world.events[0], name="Magic Bean", rule=world.locations[SELLER].rule)
        world = replace(world, events=[*world.events, gift])
    sv = saved(int(other == "held"), sales=0, rupees=50, soil={"Plot A": None})
    row = annotate(tracker(world), sv)["Plot A platform"]
    assert row["in_logic"]["adult"] and row["in_logic"]["either"], row
    [first] = row["after_steps"]["adult"]
    assert first["unknown"] and not first["blocked"], first


def test_a_seller_price_beyond_saved_rupees_names_the_rupee_shortfall(world):
    logic = tracker(world)
    short = annotate(logic, saved(0, sales=9, rupees=99))
    assert verdict(short["Plot B sprout"]) == child_only(RESTOCK)
    assert shortages(short["Plot B sprout"], "child") == {(BEANS, 0, 1), (RUPEES, 99, 100)}
    assert shortages(short["Plot A platform"], "either") == {(BEANS, 0, 1), (RUPEES, 99, 100)}
    enough = annotate(logic, saved(0, sales=9, rupees=100))
    assert verdict(enough["Plot B sprout"]) == child_only(RESTOCK)
    assert shortages(enough["Plot B sprout"], "child") == {(BEANS, 0, 1)}


def test_the_seller_cannot_supply_the_bean_that_reaches_it():
    logic = tracker(bean_world(seller_behind_soil=True))
    rows = annotate(logic, saved(0, sales=0))
    for name in ("Plot A platform", "Plot B platform", "Plot B sprout"):
        assert verdict(rows[name]) == ages(), name
    # Plot B planted before opens the way to the seller, who can then sell the bean for Plot A.
    planted = annotate(logic, saved(0, sales=0, soil={"Plot B": True}))
    assert verdict(planted["Plot B sprout"]) == child_only(NOW)
    assert verdict(planted["Plot B platform"]) == adult_only(NOW)
    assert verdict(planted["Plot A platform"]) == after_planting(RESTOCK)
    assert bean_shortage(planted["Plot A platform"], "either") == ((0, 1), ("River", ["child"], 10))


def test_bugs_at_the_soil_need_no_bean(world):
    logic = tracker(world)
    saves = (
        saved(0, sales=10),
        saved(0, sales=0),
        saved(None, sales=None, soil={"Plot B": None}),
        saved(1, sales=10, soil={"Plot B": True}),
    )
    for save in saves:
        row = annotate(logic, save)["Plot B bugs"]
        assert verdict(row) == child_only(NOW)
        assert not on_hand(row, "child")


def test_the_generators_world_still_needs_ten_beans_after_tracking():
    world = bean_world()
    rows = annotate(tracker(world), saved(1, sales=10, soil={"Plot A": True}))
    assert verdict(rows["Plot A platform"]) == adult_only(NOW)
    assert verdict(rows["Plot B sprout"]) == child_only(NOW)
    sprout, platform = world.locations["Plot B sprout"], world.locations["Plot A platform"]
    assert not Search(world, ["Magic Bean"]).can_access(sprout, "child")
    assert Search(world, ["Buy Magic Bean"]).can_access(sprout, "child")
    assert not Search(world, []).can_access(platform, "adult")  # a planted flag is not a generator item
    assert not Search(world, ["Kokiri Sword", *["Magic Bean"] * 9]).can_access(platform, "adult")
    assert Search(world, ["Kokiri Sword", *["Magic Bean"] * 10]).can_access(platform, "adult")


def test_inventory_reads_the_worlds_own_soil_and_the_sellers_count(world):
    bools = {"TestPlantedA": True, "TestPlantedB": False, "TestPlantedElsewhere": True}
    read = tracker_logic.inventory(seed(), parse(bools, {SALES: 9}), world)
    assert read.planted_beans == frozenset({"Plot A"})
    assert read.bean_sales == 9
    unread = tracker_logic.inventory(seed(), parse({}, {}), world)
    assert unread.planted_beans == frozenset()
    assert unread.bean_sales is None
