"""Reconcile the remake census with imported locations, including permanent non-checks.

Scope (reviewer, round 2; whole world since round 3): the location types the census covers are checked one by one,
Gold Skulltulas included; types the census does not cover are skipped, by type. Unlinked candidates outside the
N64-only and non-check lists are *pending*: the test prints them, and fails if there are more than
``MAX_PENDING``, so a link lost is noticed and each link made lowers the bound.
"""

import tomllib
from collections import defaultdict

import pytest

from clawshot import treasure_game
from clawshot.census import definitions as census
from clawshot.patch import scrubs
from clawshot.world import load_world

# OoT Randomizer location type -> the census kinds that can be the same check.
COVERED = {
    "Chest": {"chest", "treasure_game_box", "treasure_game_reward"},
    "BossHeart": {"heart_container"},
    "Scrub": {"scrub"},
    "GrottoScrub": {"scrub"},
    "Shop": {"shop_slot"},
    "MaskShop": {"shop_slot"},
    "GS Token": {"gold_skulltula"},
    "Collectable": {"freestanding"},  # heart pieces and small keys
    "Rupee": {"rupee"},  # native freestanding rupees, separate from the untranslated N64 Freestanding checks
    # Event gifts (clawshot.census.gifts): a gift's kind follows its flow, not OoT Randomizer's type.
    "NPC": {"npc_gift", "event_gift"},
    "Song": {"song"},
    "Cutscene": {"event_gift"},
    "Boss": {"event_gift"},  # spiritual stones and medallions
}
# Not in the census: untranslated N64 freestanding pickups, pots, crates, beehives, wonder items, rupee towers,
# silver rupees (N64 shuffles the census has no kind for).
SKIPPED = {
    "Freestanding",
    "Pot",
    "FlyingPot",
    "Crate",
    "SmallCrate",
    "Beehive",
    "Wonderitem",
    "RupeeTower",
    "SilverRupee",
}
# From 237, retire exactly six alternate/failure/repeat chests, the session key and the room 7 vendor.
MAX_PENDING = 229


@pytest.fixture(scope="module")
def world():
    return load_world({"progressive_items": True})  # OoT Randomizer's vanilla items, as LocationList has them


@pytest.fixture(scope="module")
def definitions():
    return census.load()


def _linked(definitions) -> dict[str, list]:
    linked: dict[str, list] = defaultdict(list)
    for d in definitions:
        if d.oot_randomizer_name:
            linked[d.oot_randomizer_name].append(d)
    return linked


def test_every_location_type_is_classified(world):
    unknown = sorted({loc.type for loc in world.locations.values()} - set(COVERED) - SKIPPED)
    assert not unknown, f"classify these OoT Randomizer location types in this test: {unknown}"


def test_links_match_kind_and_area(world, definitions):
    both, wrong = [], []
    for name, defs in _linked(definitions).items():
        location = world.locations[name]
        if location.n64_only is not None:
            both.append(name)
        kinds = COVERED.get(location.type, set())
        for d in defs:
            # A gift's area is empty where the placements name no single area that starts its flow.
            if d.kind not in kinds or (d.area or location.area) != location.area:
                wrong.append(f"{name}: census {d.id} is {d.kind} in {d.area}, expected {kinds} in {location.area}")
    assert not both, f"linked from the census and marked n64_only: {both}"
    assert not wrong, "\n".join(wrong)


def test_census_links_name_world_locations(world, definitions):
    assert sorted(set(_linked(definitions)) - set(world.locations)) == []


def test_non_checks_distinguish_one_time_rewards_from_repeats(world, definitions):
    with census.NON_CHECKS_TOML.open("rb") as stream:
        data = tomllib.load(stream)
    retired = census.non_check_names()
    assert retired <= world.locations.keys()
    unlinked = retired.difference(_linked(definitions))
    fixed_boxes = {
        n for n, loc in world.locations.items() if loc.type == "Chest" and loc.keep_vanilla and loc.rule.test is False
    }
    assert {n for n in unlinked if not world.locations[n].n64_only} == fixed_boxes | {
        "Market Treasure Chest Game Salesman",
        "Dodongos Cavern Deku Scrub Side Room Near Dodongos",
    }
    assert retired.isdisjoint(scrubs.SALES)
    assert treasure_game.FIRST_PRIZE not in retired
    once = {actor for sale in scrubs.SALES.values() for actor in sale.ids}
    repeats = {int(actor) for actor in data["repeat_scrubs"]}
    assert repeats.isdisjoint(once)
    for d in definitions:
        if d.id in repeats and d.oot_randomizer_name:
            assert data["repeat_scrubs"][str(d.id)] == d.oot_randomizer_name
    assert repeats | once == {d.id for d in definitions if d.kind == "scrub"}
    assert {treasure_game.FIRST_HASH, int(data["repeat_prize"])} == {
        d.id for d in definitions if d.kind == "treasure_game_reward"
    }
    assert {d.oot_randomizer_name for d in definitions if d.kind == "treasure_game_box"} == {
        n for n, reason in data["world"].items() if reason == "session" and world.locations[n].type == "Chest"
    }
    assert {n for n, loc in world.locations.items() if loc.type == "MaskShop"} == {
        n for n, reason in data["world"].items() if reason == "loan"
    }
    assert {n for n, reason in data["world"].items() if reason == "trap"} == {
        n for n, loc in world.locations.items() if loc.n64_only and "trap chest" in loc.n64_only
    }


def test_covered_locations_are_accounted_for(world, definitions):
    linked = _linked(definitions)
    retired = census.non_check_names()
    pending: dict[str, list[str]] = defaultdict(list)
    for name, location in world.locations.items():
        if location.type in COVERED and name not in linked and location.n64_only is None and name not in retired:
            pending[location.area or "?"].append(f"{name} ({location.type})")
    count = sum(len(names) for names in pending.values())
    report = [f"{count} pending (no census link, excluding N64-only and permanent non-checks):"]
    for area in sorted(pending):
        report.append(f"  {area} ({len(pending[area])}): " + "; ".join(pending[area]))
    print("\n".join(report))
    assert count <= MAX_PENDING, "\n".join(report)
