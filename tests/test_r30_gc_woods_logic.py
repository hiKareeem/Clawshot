"""Age-safe Goron shortcut decisions, using the production seed/tracker world and synthetic inventory."""

import pytest
from test_tracker_logic_inventory import seed, stock
from test_tracker_state import parse

from clawshot.generate import Settings
from clawshot.patch.logic_world import logic_world
from clawshot.tracker.logic import LogicWorld, SeedLogic, inventory
from clawshot.world import CHILD, Search, load_spec


@pytest.fixture(scope="module", params=[False, True], ids=["native-bombs", "no-lift-bombs"])
def shortcut(request):
    spec = load_spec()
    spec["start"] = "Root"
    # Isolate this physical wall from the ordinary route through Field/Kokiri and the Woods-side entrance.
    for region in spec["regions"]:
        if region["name"] == "Root":
            region["exits"] = {"Goron City": region["exits"]["Root Exits"]}
        elif region["name"] == "Goron City":
            region["exits"] = {
                name: rule for name, rule in region["exits"].items() if name in ("GC Woods Warp", "GC Darunias Chamber")
            }
    return logic_world(Settings(logic={"bombs_without_bracelet": request.param}), spec)


@pytest.mark.parametrize(
    ("items", "native_open", "no_lift_open"),
    [
        ([], False, False),
        (["Goron Bracelet"], False, False),
        (["Progressive Strength"], False, False),
        (["Progressive Bomb Bag"], False, True),
        (["Progressive Bomb Bag", "Goron Bracelet"], True, True),
        (["Progressive Bomb Bag", "Progressive Strength"], False, True),
        (["Dins Fire"], False, False),
        (["Dins Fire", "Progressive Magic"], True, True),
        (["Megaton Hammer"], False, False),
    ],
)
def test_copies_only_child_needs_a_usable_opener(shortcut, items, native_open, no_lift_open):
    settings, world = shortcut
    search = Search.child_only(world, items)
    expected = no_lift_open if settings.logic["bombs_without_bracelet"] else native_open
    assert search.holds("GC Woods Warp Open") is expected
    assert search.can_reach("GC Woods Warp", CHILD) is expected


def test_inherited_child_torch_fire_is_separate_from_strength(shortcut):
    _, world = shortcut
    search = Search.child_only(world, ["Fairy Ocarina", "Zeldas Lullaby", "Buy Deku Stick (1)"])
    assert search.holds("Goron City Child Fire")
    assert search.holds("GC Woods Warp Open")
    assert search.can_reach("GC Woods Warp", CHILD)


def test_adult_inherited_fire_alternative_stays_available(shortcut):
    _, world = shortcut
    assert Search.adult_after_pull(world, ["Goron City Child Fire"]).holds("GC Woods Warp Open")


@pytest.mark.parametrize("bag", [False, True], ids=["bracelet-only", "bracelet-and-bag"])
def test_tracker_held_bracelet_uses_the_same_shortcut_gate(shortcut, bag):
    settings, world = shortcut
    ints = stock("Armor_Child_Gauntlet_Goron")
    ints.update(
        {
            f"PouchData.Item_BombBag_{size}.StockNum": int(bag and size == "Small")
            for size in ("Small", "Medium", "Large")
        }
    )
    ints.update(stock("Item_Bomb", 5 if bag else 0))
    saved = parse({"Sequence_IsChildhood": True, "HavePlayedEvent.Dm_Goron_0030": False}, ints)
    held = inventory(seed(), saved, world)
    search = SeedLogic(LogicWorld(True, None, settings, world)).search(held)
    assert search.holds("GC Woods Warp Open") is bag
    assert search.can_reach("GC Woods Warp", CHILD) is bag
