"""Derived supply annotations use counterfactual searches, not extra inventory or placed rewards."""

from dataclasses import replace

import pytest
from test_tracker_logic_inventory import seed
from test_tracker_state import parse

from clawshot.generate import Settings
from clawshot.tracker.logic import LogicWorld, SeedLogic, inventory
from clawshot.world import Search, build_world, load_spec


def source_world():
    return build_world(
        {
            "start": "Root",
            "goal": "True",
            "items": {
                "Kokiri Sword": {},
                "Boomerang": {},
                "Buy Deku Stick (1)": {"type": "Shop"},
                "Buy Deku Nut (5)": {"type": "Shop"},
                "Deku Stick Drop": {"type": "Drop"},
                "Deku Nut Drop": {"type": "Drop"},
                "Story Open": {"type": "Event"},
            },
            "helpers": {
                "Sticks": "Buy_Deku_Stick_1 or Deku_Stick_Drop",
                "Nuts": "Buy_Deku_Nut_5 or Deku_Nut_Drop",
            },
            "regions": [
                {
                    "name": "Root",
                    "events": {
                        "Deku Stick Drop": "age == 'child' and Kokiri_Sword",
                        "Deku Nut Drop": "age == 'adult' and Boomerang",
                        "Story Open": "True",
                    },
                    "exits": {"Far": "Sticks", "Other Grove": "True"},
                    "locations": {
                        "Sticks": {"type": "Chest", "rule": "Sticks"},
                        "Either supply": {"type": "Chest", "rule": "Sticks or Nuts"},
                        "Both supplies": {"type": "Chest", "rule": "Sticks and Nuts"},
                        "Child nut check": {"type": "Chest", "rule": "age == 'child' and Nuts"},
                        "Story check": {"type": "Chest", "rule": "Story_Open"},
                    },
                },
                {
                    "name": "Far",
                    "locations": {"Past stick gate": {"type": "Chest", "rule": "True"}},
                },
                {"name": "Other Grove", "events": {"Deku Stick Drop": "age == 'child' and Kokiri_Sword"}},
            ],
        }
    )


def annotate(logic, ints=None, *, bools=None, **finished):
    entries = [{"id": name, "collected": finished.get(name, False)} for name in logic.loaded.world.locations]
    state = {"areas": [{"checks": entries}]}
    stocks = {"PouchData.Item_DekuStick.StockNum": 0, "PouchData.Item_DekuNut.StockNum": 0, **(ints or {})}
    logic.annotate(state, seed(), parse(bools or {}, stocks))
    return {entry["id"]: entry for entry in entries}


def tracker(world):
    return SeedLogic(LogicWorld(True, None, Settings(), world))


def stock(actor):
    return {f"PouchData.{actor}.StockNum": 1}


def test_derived_supply_names_reachable_regions_and_the_source_age_without_changing_logic():
    world = source_world()
    logic = tracker(world)
    rows = annotate(logic, stock("Item_Boomerang"))
    expected = Search(world, ["Boomerang"])
    current = Search(
        replace(world, events=[e for e in world.events if e.name not in ("Deku Stick Drop", "Deku Nut Drop")]),
        ["Boomerang"],
    )
    for name, row in rows.items():
        expected_flags = {
            age: expected.can_access(world.locations[name], None if age == "either" else age)
            for age in ("child", "adult", "either")
        }
        # The only nut supply is an adult action and saved stock is zero.
        expected_flags["child"] = Search.child_only(world, ["Boomerang"]).can_access(world.locations[name], "child")
        assert row["in_logic"] == expected_flags
        assert row["reachable_now"] == {
            age: current.can_access(world.locations[name], None if age == "either" else age)
            for age in ("child", "adult", "either")
        }
        assert row["restock"] == {age: value and not row["reachable_now"][age] for age, value in expected_flags.items()}
    [resource] = rows["Child nut check"]["assumed_sources"]["either"]
    assert resource == {
        "item": "Deku Nut Drop",
        "sources": [{"region": "Root", "ages": ["adult"], "rule": "age == 'adult' and Boomerang"}],
    }
    assert "assumed_sources" not in rows["Story check"]
    assert "assumed_sources" not in rows["Sticks"]  # inaccessible, not an assumed shopping route
    assert "Buy Deku Stick (1)" not in expected.inventory("child")


def test_supply_beyond_an_exit_is_explained_and_all_reachable_sources_are_named():
    rows = annotate(tracker(source_world()), stock("Weapon_Sword_Kokiri"))
    [resource] = rows["Past stick gate"]["assumed_sources"]["child"]
    assert resource["item"] == "Deku Stick Drop"
    assert [(source["region"], source["ages"]) for source in resource["sources"]] == [
        ("Root", ["child"]),
        ("Other Grove", ["child"]),
    ]


def test_alternatives_show_one_sufficient_route_while_conjunctions_keep_both_resources():
    rows = annotate(tracker(source_world()), stock("Weapon_Sword_Kokiri") | stock("Item_Boomerang"))
    either = rows["Either supply"]["assumed_sources"]["child"]
    both = rows["Both supplies"]["assumed_sources"]["either"]
    assert [entry["item"] for entry in either] == ["Deku Stick Drop"]
    assert {entry["item"] for entry in both} == {"Deku Stick Drop", "Deku Nut Drop"}


def test_held_stock_needs_no_source_and_a_new_save_invalidates_the_explanation():
    logic = tracker(source_world())
    sword = stock("Weapon_Sword_Kokiri")
    assert "assumed_sources" in annotate(logic, sword)["Past stick gate"]
    held = annotate(logic, sword | stock("Item_DekuStick"))
    assert held["Past stick gate"]["in_logic"]["child"]
    assert "assumed_sources" not in held["Past stick gate"]
    assert "assumed_sources" not in held["Sticks"]
    assert "assumed_sources" not in annotate(logic, sword, Sticks=True)["Sticks"]


def test_alternative_held_supplies_still_name_one_sufficient_consumable_route():
    rows = annotate(tracker(source_world()), stock("Item_DekuStick") | stock("Item_DekuNut"))
    held = rows["Either supply"]["supplies_on_hand"]["child"]
    assert [(entry["item"], entry["held"], entry["required"]) for entry in held] == [("Deku Nuts", 1, 1)]
    assert "assumed_sources" not in rows["Either supply"]


@pytest.fixture
def bracelet_world():
    # Invented checks, but the production strength helper: no second copy of its source restriction.
    helpers = load_spec()["helpers"]
    return build_world(
        {
            "start": "Root",
            "goal": "True",
            "items": {
                "Goron Bracelet": {},
                "Progressive Strength": {"alias": ["Progressive Strength Upgrade", 1]},
                "Progressive Strength Upgrade": {},
            },
            "native_progressive": {"chains": ["Progressive Strength"], "destinations": ["Chest"], "copies_only": True},
            "helpers": {name: helpers[name] for name in ("is_child", "Progressive_Strength_Upgrade")},
            "regions": [
                {
                    "name": "Root",
                    "events": {"Time Travel": "True"},
                    "locations": {
                        "Lift chest": {"type": "Chest", "rule": "is_child and Progressive_Strength_Upgrade"},
                        "Either route": {"type": "Chest", "rule": "age == 'adult' or Progressive_Strength_Upgrade"},
                        "Unrelated": {"type": "Chest", "rule": "True"},
                        "GC Darunias Joy": {"type": "NPC", "rule": "True", "vanilla": "Goron Bracelet"},
                    },
                }
            ],
        }
    )


@pytest.mark.parametrize(
    ("child", "adult", "gift", "reachable", "adjusted"),
    [
        (1, 0, False, True, True),
        (1, 0, True, True, False),
        (0, 2, False, False, False),
        (0, 3, False, False, False),
        (1, 3, False, True, True),
        (0, 0, False, False, False),
    ],
)
def test_saved_child_bracelet_opens_lift_checks_without_inventing_one_from_adult_gauntlets(
    bracelet_world, child, adult, gift, reachable, adjusted
):
    stocks = {
        "PouchData.Armor_Child_Gauntlet_Goron.StockNum": child,
        "PouchData.Armor_Adult_Gauntlet_Silver.StockNum": int(adult == 2),
        "PouchData.Armor_Adult_Gauntlet_Gold.StockNum": int(adult == 3),
    }
    rows = annotate(tracker(bracelet_world), stocks, bools={"HavePlayedEvent.Dm_Goron_0030": gift})
    lift = rows["Lift chest"]
    assert lift["in_logic"] == {"child": reachable, "adult": False, "either": reachable}
    assert ("tracker_adjustments" in lift) is adjusted
    if adjusted:
        assert lift["tracker_adjustments"] == {"child": ["Goron Bracelet"], "either": ["Goron Bracelet"]}
        assert "assumed_sources" not in lift  # actually held, not a resource the player still needs
        assert rows["Either route"]["tracker_adjustments"] == {"child": ["Goron Bracelet"], "adult": [], "either": []}
    assert "tracker_adjustments" not in rows["Unrelated"]
    # The unmodified seed helper still refuses child strength from progressive copies alone.
    assert not Search(bracelet_world, ["Progressive Strength"]).can_access(
        bracelet_world.locations["Lift chest"], "child"
    )


def test_gift_completion_invalidates_adjustments_even_when_item_counts_stay_the_same(bracelet_world):
    logic = tracker(bracelet_world)
    held = stock("Armor_Child_Gauntlet_Goron")
    before = annotate(logic, held, bools={"HavePlayedEvent.Dm_Goron_0030": False})
    assert before["Lift chest"]["tracker_adjustments"]["child"] == ["Goron Bracelet"]
    after = annotate(logic, held, bools={"HavePlayedEvent.Dm_Goron_0030": True})
    assert after["Lift chest"]["in_logic"]["child"]
    assert "tracker_adjustments" not in after["Lift chest"]


@pytest.mark.parametrize("gift", [False, True, None])
def test_held_copy_keeps_darunias_vanilla_bonus_empty_not_falsely_collected(bracelet_world, gift):
    logic = tracker(bracelet_world)
    snapshot = {"areas": []}
    saved = parse({} if gift is None else {"HavePlayedEvent.Dm_Goron_0030": gift}, stock("Armor_Child_Gauntlet_Goron"))
    logic.annotate(snapshot, seed(), saved)
    [row] = [c for a in snapshot["vanilla_areas"] for c in a["checks"] if c["id"] == "GC Darunias Joy"]
    assert row["collected"] is True
    assert row.get("empty", False) is (gift is not True)
    assert row["basis"] == ("inventory" if gift else "empty_bonus")


def mixed_puzzle_world():
    group = "Silver Rupee (Ice Cavern Spinning Scythe)"
    silver = "(Silver_Rupee_Ice_Cavern_Spinning_Scythe, 5)"
    return build_world(
        {
            "start": "Root",
            "goal": "True",
            "items": {
                "Master Sword": {},
                "Deku Stick Drop": {"type": "Drop"},
                group: {"type": "SilverRupee"},
            },
            "regions": [
                {
                    "name": "Root",
                    "events": {"Deku Stick Drop": "Master_Sword"},
                    "locations": {
                        **{
                            f"Toy silver rupee {n}": {"type": "SilverRupee", "vanilla": group, "rule": "True"}
                            for n in range(5)
                        },
                        "Alternative route": {"type": "Chest", "rule": f"Deku_Stick_Drop or {silver}"},
                        "Joint route": {"type": "Chest", "rule": f"Deku_Stick_Drop and {silver}"},
                    },
                }
            ],
        }
    )


@pytest.mark.parametrize(
    ("check", "sources"),
    [
        ("Alternative route", []),
        (
            "Joint route",
            [
                {
                    "item": "Deku Stick Drop",
                    "sources": [{"region": "Root", "ages": ["child", "adult"], "rule": "Master_Sword"}],
                }
            ],
        ),
    ],
)
def test_unread_sticks_and_unsolved_silvers_name_one_shared_sufficient_route(check, sources):
    world = mixed_puzzle_world()
    logic = tracker(world)
    saved = parse({"IceCavern_Room05_Unlocked": False}, stock("Weapon_Sword_Master"))
    # This is the review's legacy unread-stock case, not zero held sticks / the restock counterfactual.
    assert saved.int_value("PouchData.Item_DekuStick.StockNum") is None
    raw = inventory(seed(), saved, world)
    assert raw.counts.get("Silver Rupee (Ice Cavern Spinning Scythe)", 0) == 0
    state = {"areas": [{"checks": [{"id": check, "collected": False}]}]}
    logic.annotate(state, seed(), saved)
    [row] = state["areas"][0]["checks"]
    assert row["in_logic"] == {"child": True, "adult": True, "either": True}
    assert row["reachable_now"] == {"child": True, "adult": True, "either": True}
    assert row["restock"] == {"child": False, "adult": False, "either": False}
    for age in ("child", "adult", "either"):
        assert row.get("assumed_sources", {}).get(age, []) == sources
        assert row["after_puzzles"][age] == ["the silver rupees in the Ice Cavern's scythe room"]
    assert row["collected"] is False
    assert saved.flag("IceCavern_Room05_Unlocked") is False
    assert inventory(seed(), saved, world).as_json() == raw.as_json()
