"""Supply directions use player words; marker/search inputs remain the backend's unchanged annotations."""

from functools import cache

import pytest
from test_tracker_logic_ui import AGE_KEY, check, classes, snapshot, tab
from test_tracker_options import NODE, parse_sections

from clawshot import save
from clawshot.generate.names import load as location_names
from clawshot.patch import shops
from clawshot.world import build_world, load_spec

pytestmark = pytest.mark.skipif(NODE is None, reason="Node is needed for tracker rendering tests")


@cache
def source_world():
    return build_world(load_spec())


def supply_snapshot(contents=("Empty",), *, item="Blue Fire", letter=True):
    """Real check/source identities and rules, with synthetic saved holdings and reachability annotations."""
    from test_tracker_logic_inventory import bottles
    from test_tracker_state import parse

    from clawshot.tracker.state import items

    region = {"Blue Fire": "Ice Cavern Map Room", "Bugs": "Zora River"}[item]
    name = "Ice Cavern Map Chest" if item == "Blue Fire" else "ZR GS Tree"
    event = next(event for event in source_world().events if event.name == item and event.region == region)
    age = "adult" if item == "Blue Fire" else "child"
    entry = check(name, False, (age == "child", age == "adult", True))
    entry["kind"] = "chest" if item == "Blue Fire" else "token"
    description = location_names().get(name)
    if description:
        entry.update(label=description.name, where=description.where)
    sources = [{"item": item, "sources": [{"region": region, "ages": [age], "rule": event.rule.text}]}]
    if letter:
        sources.insert(
            0,
            {
                "item": "Deliver Letter",
                "sources": [{"region": "Deliver Rutos Letter Region", "ages": ["child"], "rule": "True"}],
            },
        )
    entry["assumed_sources"] = {age: sources, "either": sources}
    bools, enums = bottles(*(save.murmur3_32(content.encode()) for content in contents))
    saved = parse(bools, {"PouchData.Weapon_Sword_Kokiri.StockNum": 1}, extra={save.ENUM: enums})
    snap = snapshot(save_age=age)
    snap["state"]["items"] = items(saved)
    snap["state"]["areas"] = [{"name": "Ice Cavern" if item == "Blue Fire" else "Zora's River", "checks": [entry]}]
    return snap, name


@pytest.mark.parametrize("contents", [("Empty",), ("Fairy",), ("Letter", "Empty")])
def test_blue_fire_names_the_bottle_and_local_source_without_unneeded_letter_route(tmp_path, contents):
    snap, name = supply_snapshot(contents)
    rendered = tab(tmp_path, snap, storage={AGE_KEY: "adult"}, actions=[{"check": name, "event": "pointerover"}])
    words = rendered["details"]["rows"]["Needs supplies"]
    assert "Need Blue Fire carried in a bottle. Bottle available: yes (empty it first if needed)." in words
    assert "Supply: collect in the Ice Cavern's map room, as adult." in words
    assert not any(internal in words for internal in ("Deliver Letter", "Rutos", "Region", "has bottle", "King Zora"))
    assert classes(rendered)[name]["markers"] == [
        "tracker-state tracker-state-in-logic",
        "tracker-state tracker-state-needs-supplies tracker-diamond",
    ]
    assert "Item" not in rendered["details"]["rows"]


def test_letter_only_bottle_explains_how_to_free_it_without_claiming_usable_stock(tmp_path):
    snap, name = supply_snapshot(("Letter",))
    rendered = tab(tmp_path, snap, actions=[{"check": name, "event": "pointerover"}])
    words = rendered["details"]["rows"]["Needs supplies"]
    assert "Need Blue Fire carried in a bottle. Bottle available: no." in words
    assert "Deliver Ruto's Letter to King Zora to free its bottle (Zora's Domain, as child)." in words
    assert "collect in the Ice Cavern's map room, as adult" in words
    assert not any(internal in words for internal in ("Deliver Letter", "Rutos", "Region", "has bottle"))
    assert "tracker-check-needs-supplies" in classes(rendered)[name]["className"]


def test_no_bottle_keeps_an_unreachable_check_out_of_logic(tmp_path):
    snap, name = supply_snapshot((), letter=False)
    entry = snap["state"]["areas"][0]["checks"][0]
    entry["in_logic"] = dict.fromkeys(("child", "adult", "either"), False)
    entry.pop("assumed_sources")
    rendered = tab(tmp_path, snap, actions=[{"check": name, "event": "pointerover"}])
    assert "Needs supplies" not in rendered["details"]["rows"]
    assert classes(rendered)[name]["markers"] == ["tracker-state tracker-state-out-of-logic"]


def test_unread_bottle_slots_are_unknown_not_a_claim_that_a_bottle_is_owned(tmp_path):
    snap, name = supply_snapshot()
    cell = next(cell for cell in snap["state"]["items"] if cell["id"] == "bottles")
    cell.update(held=None, contents=None, count=None, tier=None)
    rendered = tab(tmp_path, snap, actions=[{"check": name, "event": "pointerover"}])
    assert "Bottle available: unknown in this save" in rendered["details"]["body"]


def test_bugs_name_the_container_and_player_facing_source(tmp_path):
    snap, name = supply_snapshot(item="Bugs", letter=False)
    rendered = tab(tmp_path, snap, actions=[{"check": name, "event": "pointerover"}])
    words = rendered["details"]["rows"]["Needs supplies"]
    assert "Need Bugs carried in a bottle. Bottle available: yes" in words
    assert "Supply: collect in Zora's River, as child." in words
    assert "can cut shrubs" not in words and "has bottle" not in words


def test_every_printable_resource_event_and_shop_has_player_facing_source_data(tmp_path):
    world = source_world()
    regions = {
        event.region for event in world.events if event.name in world.items and world.items[event.name].type != "Event"
    }
    names = sorted(regions | {slot.shop for slot in shops.load()} | {"Magic Bean seller"})
    labels = parse_sections(tmp_path, names, parser="supplySourcePlace")
    assert not [name for name, label in zip(names, labels, strict=True) if not label]
    assert all("Region" not in label for label in labels)


def test_each_source_renders_without_raw_region_or_rule_names(tmp_path):
    world = source_world()
    resources = [
        event for event in world.events if event.name in world.items and world.items[event.name].type != "Event"
    ]
    places = parse_sections(tmp_path, [event.region for event in resources], parser="supplySourcePlace")
    snap, name = supply_snapshot()
    snap["state"]["areas"][0]["checks"][0]["assumed_sources"] = {
        "either": [
            {"item": event.name, "sources": [{"region": event.region, "ages": ["adult"], "rule": event.rule.text}]}
            for event in resources
        ]
    }
    rendered = tab(tmp_path, snap, actions=[{"check": name, "event": "pointerover"}])
    words = rendered["details"]["rows"]["Needs supplies"]
    for event, place in zip(resources, places, strict=True):
        if event.name not in ("Deliver Letter", "Sell Big Poe"):
            assert f"collect in {place}, as adult" in words, event
    assert not any(
        internal in words for internal in ("Region", "has bottle", "can_use(", "Deku Nut Drop", "Deku Stick Drop")
    )


def test_bought_blue_fire_uses_the_same_bottle_wording_and_keeps_price_and_budget(tmp_path):
    snap, name = supply_snapshot(letter=False)
    source = {
        "region": "ZD Shop",
        "ages": ["adult"],
        "rule": "has_bottle",
        "purchase": {"shop": "ZD Shop", "price": 300, "budget": "wallet capacity"},
    }
    snap["state"]["areas"][0]["checks"][0]["assumed_sources"] = {
        "either": [{"item": "Buy Blue Fire", "sources": [source]}]
    }
    rendered = tab(tmp_path, snap, actions=[{"check": name, "event": "pointerover"}])
    words = rendered["details"]["rows"]["Needs supplies"]
    assert "Need Blue Fire carried in a bottle. Bottle available: yes" in words
    assert "buy at the Zora Shop · 300 rupees (wallet capacity), as adult" in words
    assert "ZD Shop" not in words and "Buy Blue Fire" not in words and "has bottle" not in words


def test_an_unread_owned_bottle_content_is_not_claimed_to_be_refillable(tmp_path):
    snap, name = supply_snapshot()
    cell = next(cell for cell in snap["state"]["items"] if cell["id"] == "bottles")
    cell["contents"][0]["content"] = None
    rendered = tab(tmp_path, snap, actions=[{"check": name, "event": "pointerover"}])
    assert "Bottle available: unknown in this save" in rendered["details"]["body"]
