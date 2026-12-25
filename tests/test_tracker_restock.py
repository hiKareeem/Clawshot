"""Reachable now versus reachable once you restock (round 27 cs27b): synthetic worlds and saves, production helpers.

Only consumer-visible fields are read: ``in_logic`` (now or once restocked), ``reachable_now``, ``restock``, the named
shortages of ``restock_requirements`` and the held supplies of ``supplies_on_hand``."""

from types import SimpleNamespace

import pytest
from test_tracker_logic_inventory import seed
from test_tracker_state import parse

from clawshot.generate import Settings
from clawshot.tracker import logic as tracker_logic
from clawshot.tracker.logic import LogicWorld, SeedLogic
from clawshot.world import build_world, load_spec

AGES = ("child", "adult", "either")
NOW, RESTOCK, BLOCKED = "now", "restock", "blocked"
STICKS, NUTS, RUPEES = "Deku Sticks", "Deku Nuts", "Rupees"
STICK, NUT, SWORD, BOOMERANG = "Item_DekuStick", "Item_DekuNut", "Weapon_Sword_Kokiri", "Item_Boomerang"
SMALL = {"Item_Wallet_Small": 1}  # the starting 200-rupee wallet: no Progressive Wallet
MEDIUM = {**SMALL, "Item_Wallet_Medium": 1}  # one Progressive Wallet: 500 rupees
# Every stock these worlds read is known (0) unless a test holds it, so no shortage comes from an unread cell.
BASE = dict.fromkeys(
    (STICK, NUT, SWORD, BOOMERANG, "Item_Hammer", "Item_Wallet_Small", "Item_Wallet_Medium", "Item_Wallet_Large"), 0
)


@pytest.fixture(scope="module")
def helpers():
    return load_spec()["helpers"]


@pytest.fixture(scope="module")
def supply_world(helpers):
    return build_world(
        {
            "start": "Root",
            "goal": "True",
            "items": {
                "Kokiri Sword": {},
                "Boomerang": {},
                "Megaton Hammer": {},
                "Buy Deku Stick (1)": {"type": "Shop"},
                "Buy Deku Nut (5)": {"type": "Shop"},
                "Buy Deku Nut (10)": {"type": "Shop"},
                "Deku Stick Drop": {"type": "Drop"},
                "Deku Nut Drop": {"type": "Drop"},
            },
            # The production helpers: held stock reaches the logic as the Buy names Sticks and Nuts read.
            "helpers": {name: helpers[name] for name in ("is_child", "is_adult", "Sticks", "Nuts")},
            "regions": [
                {
                    "name": "Root",
                    "events": {"Deku Stick Drop": "is_child and Kokiri_Sword", "Deku Nut Drop": "Boomerang"},
                    "exits": {"Stick Den": "Sticks"},
                    "locations": {
                        "Stick chest": {"type": "Chest", "rule": "Sticks"},
                        "Child stick chest": {"type": "Chest", "rule": "is_child and Sticks"},
                        "Adult stick chest": {"type": "Chest", "rule": "is_adult and Sticks"},
                        "Nut chest": {"type": "Chest", "rule": "Nuts"},
                        "Both chest": {"type": "Chest", "rule": "Sticks and Nuts"},
                        "Hammer chest": {"type": "Chest", "rule": "Sticks and Nuts and Megaton_Hammer"},
                        "Free chest": {"type": "Chest", "rule": "True"},
                    },
                },
                # This drop sits behind its own stick gate: it cannot supply the first stick.
                {
                    "name": "Stick Den",
                    "events": {"Deku Stick Drop": "True"},
                    "locations": {"Den chest": {"type": "Chest", "rule": "True"}},
                },
            ],
        }
    )


SHOP = "Test Shop"  # not the cheap-shield shop: with vanilla prices a shelf keeps its native price
SLOTS = (
    # Two physical copies of one shelf: the logic prices the shelf at its dearer copy (60), never the cheaper one.
    SimpleNamespace(location="Fire shelf", shop=SHOP, vanilla_item="Shop_Test_Fire", price=40),
    SimpleNamespace(location="Fire shelf", shop=SHOP, vanilla_item="Shop_Test_Fire", price=60),
    SimpleNamespace(location="Dear fire shelf", shop=SHOP, vanilla_item="Shop_Test_Fire", price=150),
    SimpleNamespace(location="Bundle shelf", shop=SHOP, vanilla_item="Shop_Test_Bundle", price=300),
    SimpleNamespace(location="Stick shelf", shop=SHOP, vanilla_item="Shop_Test_Stick", price=10),
)
UNSHUFFLED = Settings(shuffle=("Chest",), shop_prices="vanilla")
SHUFFLED = Settings(shuffle=("Chest", "Shop"), shop_prices="vanilla")
CHESTS = ("Fire chest", "Bundle chest", "Stick chest")  # an unshuffled-shop seed's open checks: shelves are not


@pytest.fixture(scope="module")
def shop_world(helpers):
    return build_world(
        {
            "start": "Root",
            "goal": "True",
            "items": {
                "Progressive Wallet": {},
                "Buy Blue Fire": {"type": "Shop"},
                "Buy Big Bundle": {"type": "Shop"},
                "Buy Deku Stick (1)": {"type": "Shop"},
                "Deku Stick Drop": {"type": "Drop"},
            },
            "helpers": {"Sticks": helpers["Sticks"]},
            "regions": [
                {
                    "name": "Root",
                    "locations": {
                        # Each shelf rule carries the wallet clause world.shops gives its price (200 starting wallet).
                        "Fire shelf": {"type": "Shop", "vanilla": "Buy Blue Fire", "rule": "True"},
                        "Dear fire shelf": {"type": "Shop", "vanilla": "Buy Blue Fire", "rule": "True"},
                        "Bundle shelf": {"type": "Shop", "vanilla": "Buy Big Bundle", "rule": "Progressive_Wallet"},
                        "Stick shelf": {"type": "Shop", "vanilla": "Buy Deku Stick (1)", "rule": "True"},
                        "Fire chest": {"type": "Chest", "rule": "Buy_Blue_Fire"},
                        "Bundle chest": {"type": "Chest", "rule": "Buy_Big_Bundle"},
                        "Stick chest": {"type": "Chest", "rule": "Sticks"},
                    },
                }
            ],
        }
    )


@pytest.fixture
def shelves(monkeypatch):
    monkeypatch.setattr(tracker_logic.shops, "load", lambda: SLOTS)


def tracker(world, settings=None):
    return SeedLogic(LogicWorld(True, None, settings or Settings(), world))


def saved(held=None, *, rupees=None, unread=()):
    """Saved Ints: the :data:`BASE` stocks overridden by ``held``, without ``unread``; rupees only when given."""
    stocks = {**BASE, **(held or {})}
    ints = {f"PouchData.{actor}.StockNum": n for actor, n in stocks.items() if actor not in unread}
    if rupees is not None:
        ints["PlayerStatus.CurrentRupee"] = rupees
    return ints


def annotate_entries(logic, entries, ints):
    state = {"areas": [{"checks": entries}]}
    logic.annotate(state, seed(), parse({}, ints))
    return state


def annotate(logic, ints, names=None):
    entries = [{"id": name, "collected": False} for name in names or logic.loaded.world.locations]
    annotate_entries(logic, entries, ints)
    return {entry["id"]: entry for entry in entries}


def verdict(row):
    """Each age as one of the three displays, once the row's fields are checked to agree with each other."""
    now, later, shown = row["reachable_now"], row["restock"], row["in_logic"]
    assert set(now) == set(later) == set(shown) == set(AGES), row["id"]
    for age in AGES:
        assert not (now[age] and later[age]), (row["id"], age)  # restock only when not reachable now
        assert shown[age] == (now[age] or later[age]), (row["id"], age)
    # Shortages are named exactly for the restock-only ages.
    assert set(row.get("restock_requirements", {})) == {age for age in AGES if later[age]}, row["id"]
    return {age: NOW if now[age] else RESTOCK if later[age] else BLOCKED for age in AGES}


def everywhere(display):
    return dict.fromkeys(AGES, display)


def child_restock():
    return {"child": RESTOCK, "adult": BLOCKED, "either": RESTOCK}


def shortages(row, age):
    """(player label, held, required) for each shortage named for a restock-only age."""
    return {(need["item"], need["held"], need["required"]) for need in row["restock_requirements"][age]}


def on_hand(row, age):
    """The player labels of the held supplies this age's reachable-now route relies on: using one up closes that
    route, even where a reachable source would leave the check reachable once restocked."""
    entries = row.get("supplies_on_hand", {}).get(age, [])
    for entry in entries:
        assert entry["held"] >= entry["required"] > 0, (row["id"], age, entry)
    return {entry["item"] for entry in entries}


SUPPLIES = [
    pytest.param("Stick chest", STICK, STICKS, SWORD, id="sticks"),
    pytest.param("Nut chest", NUT, NUTS, BOOMERANG, id="nuts"),
]


@pytest.mark.parametrize(("check", "actor", "label", "source"), SUPPLIES)
def test_known_empty_supply_with_a_reachable_source_is_reachable_once_you_restock(
    supply_world, check, actor, label, source
):
    row = annotate(tracker(supply_world), saved({source: 1}))[check]
    expected = child_restock() if actor == STICK else everywhere(RESTOCK)
    assert verdict(row) == expected
    for age in row["restock_requirements"]:
        # The other supply is also empty but not needed here, so it is not named.
        [need] = row["restock_requirements"][age]
        assert (need["item"], need["held"], need["required"]) == (label, 0, 1)
        assert [place["region"] for place in need["sources"]] == ["Root"]


@pytest.mark.parametrize("reachable_source", [False, True], ids=["no-source", "source"])
@pytest.mark.parametrize(("check", "actor", "label", "source"), SUPPLIES)
def test_held_supply_is_reachable_now_and_named_on_hand(supply_world, check, actor, label, source, reachable_source):
    held = {actor: 3, **({source: 1} if reachable_source else {})}
    row = annotate(tracker(supply_world), saved(held))[check]
    assert verdict(row) == everywhere(NOW)
    for age in AGES:
        assert on_hand(row, age) == {label}


@pytest.mark.parametrize(("check", "actor", "label", "source"), SUPPLIES)
def test_known_empty_supply_without_a_reachable_source_is_not_reachable(supply_world, check, actor, label, source):
    row = annotate(tracker(supply_world), saved())[check]
    assert verdict(row) == everywhere(BLOCKED)


@pytest.mark.parametrize(("check", "actor", "label", "source"), SUPPLIES)
def test_each_save_is_judged_on_its_own_stock_with_nothing_latched(supply_world, check, actor, label, source):
    logic = tracker(supply_world)
    sequence = [
        ({source: 1}, RESTOCK),
        ({source: 1, actor: 3}, NOW),
        ({source: 1}, RESTOCK),  # the last one used again: not kept as reachable now
        ({}, BLOCKED),  # and the source gone too: not kept as restock
        ({actor: 2}, NOW),
    ]
    for held, display in sequence:
        expected = child_restock() if actor == STICK and display == RESTOCK else everywhere(display)
        assert verdict(annotate(logic, saved(held))[check]) == expected, held


@pytest.mark.parametrize(("check", "actor", "label", "source"), SUPPLIES)
def test_unread_stock_is_not_a_known_shortage(supply_world, check, actor, label, source):
    entries = [{"id": check, "collected": False}]
    state = annotate_entries(tracker(supply_world), entries, saved({source: 1}, unread=(actor,)))
    assert label in state["logic"]["unknown_items"]
    [row] = entries
    assert RESTOCK not in verdict(row).values()
    # A readable reachable source still supplies the route; unknown stock is never replaced with zero.
    assert row["in_logic"] == {"child": True, "adult": True, "either": True}
    assert row["reachable_now"] == {"child": True, "adult": True, "either": True}
    assert row["assumed_sources"]["child"][0]["item"] == (
        "Deku Stick Drop" if check == "Stick chest" else "Deku Nut Drop"
    )


def test_held_supplies_on_hand_are_only_those_the_route_relies_on(supply_world):
    rows = annotate(tracker(supply_world), saved({STICK: 1, NUT: 1}))
    for age in AGES:
        assert on_hand(rows["Both chest"], age) == {STICKS, NUTS}
        assert on_hand(rows["Stick chest"], age) == {STICKS}
        assert on_hand(rows["Den chest"], age) == {STICKS}  # the stick opens the way in
        assert on_hand(rows["Nut chest"], age) == {NUTS}
        assert not on_hand(rows["Free chest"], age)
    assert verdict(rows["Free chest"]) == everywhere(NOW)


def test_source_ages_and_check_ages_stay_separate(supply_world):
    rows = annotate(tracker(supply_world), saved({SWORD: 1}))
    child, adult = rows["Child stick chest"], rows["Adult stick chest"]
    assert verdict(child) == {"child": RESTOCK, "adult": BLOCKED, "either": RESTOCK}
    assert verdict(adult) == {"child": BLOCKED, "adult": BLOCKED, "either": RESTOCK}
    # Only child can gather the sticks; Either still includes the adult collection after that trip.
    for row, age in ((child, "child"), (adult, "either")):
        [need] = row["restock_requirements"][age]
        assert need["item"] == STICKS
        assert [(source["region"], source["ages"]) for source in need["sources"]] == [("Root", ["child"])]


def test_a_check_needing_both_supplies_names_each_one_missing(supply_world):
    logic = tracker(supply_world)
    sources = {SWORD: 1, BOOMERANG: 1}
    both = annotate(logic, saved(sources))["Both chest"]
    assert verdict(both) == child_restock()
    assert shortages(both, "either") == {(STICKS, 0, 1), (NUTS, 0, 1)}
    one = annotate(logic, saved({**sources, STICK: 1}))["Both chest"]
    assert verdict(one) == everywhere(RESTOCK)
    assert shortages(one, "either") == {(NUTS, 0, 1)}
    assert verdict(annotate(logic, saved({**sources, STICK: 1, NUT: 1}))["Both chest"]) == everywhere(NOW)
    # Nuts have no reachable source: restocking sticks alone is not enough.
    assert verdict(annotate(logic, saved({SWORD: 1}))["Both chest"]) == everywhere(BLOCKED)


def test_a_missing_permanent_item_is_not_reachable_even_with_every_supply(supply_world):
    logic = tracker(supply_world)
    sources = {SWORD: 1, BOOMERANG: 1}
    for held in (sources, {**sources, STICK: 3, NUT: 3}):
        row = annotate(logic, saved(held))["Hammer chest"]
        assert verdict(row) == everywhere(BLOCKED), held  # no shortage is invented for the Hammer


def test_a_source_behind_its_own_supply_cannot_provide_the_first_one(supply_world):
    logic = tracker(supply_world)
    assert verdict(annotate(logic, saved())["Den chest"]) == everywhere(BLOCKED)
    # The drop outside gives the first stick; then the Den opens.
    den = annotate(logic, saved({SWORD: 1}))["Den chest"]
    assert verdict(den) == child_restock()
    assert shortages(den, "either") == {(STICKS, 0, 1)}


@pytest.mark.parametrize(("held", "display"), [({SWORD: 1}, RESTOCK), ({STICK: 1}, NOW)])
@pytest.mark.parametrize(
    "finished",
    [{"collected": True}, {"collected": None, "marked": True}, {"collected": False, "skipped": True}],
    ids=["collected", "marked", "skipped"],
)
def test_finished_checks_carry_no_reachability(supply_world, held, display, finished):
    entries = [{"id": "Stick chest", **finished}, {"id": "Stick chest", "collected": False}]
    annotate_entries(tracker(supply_world), entries, saved(held))
    done, still_open = entries
    assert not {"in_logic", "reachable_now", "restock", "restock_requirements", "supplies_on_hand"} & set(done)
    assert verdict(still_open) == (child_restock() if display == RESTOCK else everywhere(display))


@pytest.mark.parametrize("hidden", ["marked", "skipped"])
@pytest.mark.parametrize("held", [{}, {SWORD: 1}, {STICK: 1}], ids=["blocked", "restock", "held"])
def test_review_matches_removing_just_one_mark_or_skip_but_leaves_totals_alone(supply_world, hidden, held):
    logic = tracker(supply_world)
    ints = saved(held)
    target = {"id": "Stick chest", "collected": False}
    other = {"id": "Both chest", "collected": False}
    baseline = annotate_entries(logic, [other.copy()], ints)["areas"][0]
    tucked = target | {hidden: True}
    area = annotate_entries(logic, [tucked, other.copy()], ints)["areas"][0]
    annotate_entries(logic, [target, other.copy()], ints)
    assert tucked["would_be_in_logic"] == target["in_logic"]
    assert set(tucked) == {"id", "collected", hidden, "would_be_in_logic"}
    assert area["in_logic"] == baseline["in_logic"] and area["restock"] == baseline["restock"]
    assert area["checks"][1] == baseline["checks"][0]


@pytest.mark.parametrize(("rupees", "display"), [(0, RESTOCK), (59, RESTOCK), (60, NOW), (200, NOW)])
def test_saved_rupees_below_the_cheapest_sufficient_price_are_a_restock_shortfall(shop_world, shelves, rupees, display):
    row = annotate(tracker(shop_world, UNSHUFFLED), saved(SMALL, rupees=rupees), CHESTS)["Fire chest"]
    assert verdict(row) == everywhere(display)
    if display == RESTOCK:
        for age in AGES:
            # The cheapest shelf that suffices, at its dearer copy: not 40, not the second shelf's 150.
            assert shortages(row, age) == {(RUPEES, rupees, 60)}
            [need] = row["restock_requirements"][age]
            assert need["sources"] == []
            assert need["note"] == "Earn rupees; the tracker has no modelled source."


def test_the_wallet_still_caps_a_purchase_whatever_the_saved_rupees(shop_world, shelves):
    logic = tracker(shop_world, UNSHUFFLED)
    # The starting wallet cannot hold the 300-rupee price, so no saved count opens it, now or once restocked.
    for rupees in (20, 999):
        row = annotate(logic, saved(SMALL, rupees=rupees), CHESTS)["Bundle chest"]
        assert verdict(row) == everywhere(BLOCKED), rupees
    bigger = annotate(logic, saved(MEDIUM, rupees=20), CHESTS)["Bundle chest"]
    assert verdict(bigger) == everywhere(RESTOCK)
    assert shortages(bigger, "either") == {(RUPEES, 20, 300)}
    assert verdict(annotate(logic, saved(MEDIUM, rupees=300), CHESTS)["Bundle chest"]) == everywhere(NOW)


def test_unread_rupees_keep_the_wallet_capacity_budget_not_zero(shop_world, shelves):
    rows = annotate(tracker(shop_world, UNSHUFFLED), saved(SMALL), CHESTS)
    assert verdict(rows["Fire chest"]) == everywhere(NOW)
    assert verdict(rows["Bundle chest"]) == everywhere(BLOCKED)


def test_a_bought_stick_names_its_shelf_and_any_rupee_shortfall(shop_world, shelves):
    logic = tracker(shop_world, UNSHUFFLED)
    funded = annotate(logic, saved(SMALL, rupees=50), CHESTS)["Stick chest"]
    assert verdict(funded) == everywhere(RESTOCK)
    [need] = funded["restock_requirements"]["either"]
    assert (need["item"], need["held"], need["required"]) == (STICKS, 0, 1)
    [source] = need["sources"]
    assert (source["purchase"]["shop"], source["purchase"]["price"]) == (SHOP, 10)
    short = annotate(logic, saved(SMALL, rupees=5), CHESTS)["Stick chest"]
    assert verdict(short) == everywhere(RESTOCK)
    assert shortages(short, "either") == {(STICKS, 0, 1), (RUPEES, 5, 10)}
    # A held stick needs no money.
    held = annotate(logic, saved({**SMALL, STICK: 1}, rupees=0), CHESTS)["Stick chest"]
    assert verdict(held) == everywhere(NOW)


def test_a_shuffled_shelf_check_needs_its_price_in_saved_rupees(shop_world, shelves):
    logic = tracker(shop_world, SHUFFLED)
    names = ("Fire shelf", "Bundle shelf")
    low = annotate(logic, saved(SMALL, rupees=20), names)
    assert verdict(low["Fire shelf"]) == everywhere(RESTOCK)
    assert shortages(low["Fire shelf"], "either") == {(RUPEES, 20, 60)}
    assert verdict(low["Bundle shelf"]) == everywhere(BLOCKED)
    assert verdict(annotate(logic, saved(SMALL, rupees=60), names)["Fire shelf"]) == everywhere(NOW)
    assert verdict(annotate(logic, saved(SMALL), names)["Fire shelf"]) == everywhere(NOW)  # unread: not zero
