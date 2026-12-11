import copy
from collections import Counter

import pytest

from clawshot.generate import Settings, generate
from clawshot.patch import scrubs
from clawshot.world.load import load_spec


def test_only_four_once_families_join_pool_and_repeat_vendors_stay_vanilla():
    spec = load_spec()
    before = copy.deepcopy(spec)
    prepared, settings, _ = scrubs.seed_setup(spec, Settings(shuffle=("Chest", "Scrub")))
    assert spec == before
    changed_types = {
        name
        for name, info in prepared["locations"].items()
        if info.get("type") == "Scrub" and not info.get("keep_vanilla") and not info.get("n64_only")
    }
    assert changed_types == set(scrubs.SALES)
    for name, info in prepared["locations"].items():
        if info.get("type") in ("Scrub", "GrottoScrub") and name not in scrubs.SALES:
            assert info.get("keep_vanilla")


def test_fixed_capacity_pool_keeps_repeat_vendors_vanilla_and_admits_played_chests():
    vanilla = dict(zip(scrubs.SALES, ["Piece of Heart", "Piece of Heart", *scrubs.CAPACITIES], strict=True))
    vanilla.update({"Chest": "Boomerang", "Repeat": "Rupees (5)"})
    locations = {name: {"type": "GrottoScrub", "vanilla": item} for name, item in vanilla.items()}
    locations["Chest"]["type"] = "Chest"
    spec = {
        "start": "Root",
        "goal": "Boomerang",
        "settings": {"starting_age": "child"},
        "items": {name: {"class": "normal"} for name in set(vanilla.values())},
        "regions": [{"name": "Root", "locations": {name: "True" for name in vanilla}}],
        "locations": locations,
    }
    prepared, settings, _ = scrubs.seed_setup(spec, Settings(shuffle=("Chest", "Scrub")))
    expected = Counter(item for name, item in vanilla.items() if name != "Repeat")
    for n in range(20):
        seed = generate(prepared, n, settings)
        assert seed.placements["Repeat"] == "Rupees (5)"
        assert set(seed.shuffled) == {*scrubs.SALES, "Chest"}
        assert Counter(seed.placements[name] for name in seed.shuffled) == expected
        for name, item in seed.placements.items():
            if item in scrubs.CAPACITIES:
                assert name in (*scrubs.SALES, "Chest")


@pytest.mark.parametrize("item", scrubs.CAPACITIES)
@pytest.mark.parametrize("prior", [None, ("Token",), ("Chest", "Scrub")])
@pytest.mark.parametrize("verified", [False, True])
def test_capacity_destinations_follow_played_actor_and_preserve_prior_restrictions(item, prior, verified, monkeypatch):
    from clawshot.generate import prepare
    from clawshot.generate.fill import allowed
    from clawshot.patch.items import load

    actor = load().actor(item)
    if verified:
        monkeypatch.setitem(scrubs.CATALOG["chest_verified"], actor, {"source": "synthetic chest-pass fixture"})
    else:
        monkeypatch.delitem(scrubs.CATALOG["chest_verified"], actor, raising=False)
    holds = {} if prior is None else {item: prior}
    spec, settings, _ = scrubs.seed_setup(
        load_spec(), Settings(shuffle=("Chest", "Scrub", "Token"), item_location_types=holds)
    )
    _, world = prepare(spec, settings)
    destinations = ("Chest", "Scrub", "Token") if verified else ("Scrub", "Token")
    expected = destinations if prior is None else tuple(t for t in prior if t in destinations)
    assert settings.item_location_types[item] == expected
    for name in ("LW Deku Scrub Near Bridge", "HF GS Lone Tree", "KF Midos Top Left Chest", "Kak Anju as Child"):
        assert allowed(world, settings, name, item) is (world.locations[name].type in expected)


@pytest.mark.parametrize("item", scrubs.CAPACITIES)
def test_capacity_floor_destinations_follow_the_world_pickups_table(item, monkeypatch):
    """Plan task 12: a floor type joins the capacity hold only where the table admits the capacity and the seed shuffles
    it; the shipped table admits the capacities at all three floor types (plan 12.6, runs WP31), a synthetic one at
    fewer narrows the hold with it."""
    from dataclasses import replace

    from clawshot.patch import pickup_table

    floors = ("Chest", "Scrub", "Token", "BossHeart", "Freestanding", "Rupee")
    _, settings, _ = scrubs.seed_setup(load_spec(), Settings(shuffle=floors))
    assert {"BossHeart", "Freestanding", "Rupee"} <= set(settings.item_location_types[item])
    _, settings, _ = scrubs.seed_setup(load_spec(), Settings(shuffle=("Chest", "Scrub")))
    assert not set(settings.item_location_types[item]) & {"BossHeart", "Freestanding", "Rupee"}  # none shuffled
    table = pickup_table.table()
    entry = table.items[item]
    admitted = replace(entry, admitted={"Freestanding": "synthetic", "Rupee": "synthetic"})
    monkeypatch.setattr(pickup_table, "table", lambda: replace(table, items={**table.items, item: admitted}))
    _, settings, _ = scrubs.seed_setup(load_spec(), Settings(shuffle=floors))
    assert {"Freestanding", "Rupee"} <= set(settings.item_location_types[item])
    assert "BossHeart" not in settings.item_location_types[item]  # not admitted there
    _, settings, _ = scrubs.seed_setup(load_spec(), Settings(shuffle=("Chest", "Scrub", "Rupee")))
    assert "Freestanding" not in settings.item_location_types[item]
    assert "Rupee" in settings.item_location_types[item]
