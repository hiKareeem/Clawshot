"""Stock release guidance reads existing gates; it never changes the search or the catalog."""

import copy

import pytest

from clawshot.generate import Settings
from clawshot.patch.logic_world import logic_world
from clawshot.tracker import logic
from clawshot.tracker.silver import Collection
from clawshot.world import Search, build_world, load_spec
from clawshot.world import load as world_load
from clawshot.world.rules import ADULT, CHILD


def closed_world(*, adult=False):
    spec = load_spec()
    spec["start"] = "Stock Audit Start"
    spec["regions"].append({"name": "Stock Audit Start", "exits": {"KF Kokiri Shop": "is_starting_age"}})
    spec["settings"]["starting_age"] = ADULT if adult else CHILD
    # A stock-only comparison: inventory/event derivation and native shelf rules are real.
    return build_world(spec)


def hinted(world, items=(), name="KF Shop Item 1"):
    search = Search(world, items)
    entry = {"id": name, "in_logic": {age: search.can_access(world.locations[name], age) for age in (CHILD, ADULT)}}
    entry["in_logic"]["either"] = search.can_access(world.locations[name])
    rule, after = logic._stock_rules(world)[name]
    before = {age: search.locations(age) for age in (CHILD, ADULT)}
    notes = logic._stock_hint(entry, search, rule, after)
    assert {age: search.locations(age) for age in (CHILD, ADULT)} == before
    return notes


def test_five_child_kokiri_shelves_explain_mido_without_claiming_adult_is_closed():
    world = closed_world()
    for number in (1, 2, 4, 5, 6):
        notes = hinted(world, name=f"KF Shop Item {number}")
        assert notes == {CHILD: ["Opens after Mido lets you past."], "either": ["Opens after Mido lets you past."]}
    assert not {f"KF Shop Item {number}" for number in (3, 7, 8)} & logic._stock_rules(world).keys()
    assert hinted(closed_world(adult=True)) == {CHILD: ["Opens after Mido lets you past."]}


def test_satisfied_mido_release_does_not_blame_the_story_for_another_failure():
    world = closed_world()
    # A shelf can still be unavailable for an age/route or price reason; the release itself is satisfied.
    assert hinted(world, ["Kokiri Sword", "Deku Shield"]) == {}
    rule, after = logic._stock_rules(world)["KF Shop Item 1"]
    search = Search(world, ["Kokiri Sword", "Deku Shield"])
    entry = {"id": "KF Shop Item 1", "in_logic": dict.fromkeys((CHILD, ADULT, "either"), False)}
    assert logic._stock_hint(entry, search, rule, after) == {}


def test_bazaar_bombs_have_no_fire_quest_stock_release():
    assert "Market Bazaar Item 5" not in logic._stock_rules(closed_world())


@pytest.mark.parametrize(
    "name,items,phrase",
    [
        ("Market Bombchu Shop Item 1", ["Defeat King Dodongo"], "defeating King Dodongo"),
        ("Market Potion Shop Item 5", ["Blue Fire", "Bottle"], "acquiring Blue Fire"),
        ("Kak Potion Shop Item 5", ["Blue Fire", "Bottle"], "acquiring Blue Fire"),
    ],
)
def test_other_native_releases_name_only_the_unmet_requirement(name, items, phrase):
    world = closed_world()
    notes = hinted(world, name=name)
    assert phrase in notes[CHILD][0]
    assert hinted(world, items, name=name) == {}


def test_guidance_strings_leave_world_rules_prices_availability_and_search_unchanged(monkeypatch):
    with_words = load_spec()
    read = world_load._read

    def without_words(path):
        data = read(path)
        if path.name == "shops.toml":
            data = copy.deepcopy(data)
            for row in data["availability"].values():
                row.pop("after", None)
        return data

    monkeypatch.setattr(world_load, "_read", without_words)
    without_words_spec = load_spec()
    # This includes the whole stock rules and shop_price_rules, not only the displayed explanation.
    assert with_words == without_words_spec
    for spec in (with_words, without_words_spec):
        _, world = logic_world(Settings(forest="closed"), spec)
        inventory = logic.Inventory({"Kokiri Sword": 1, "Deku Shield": 1}, ())
        restock = logic._RestockLogic(world, inventory, {}, {}, Collection(world, {}))
        search = restock.search(frozenset())
        entry = {"id": "KF Shop Item 1", "collected": None}
        logic._flag_open([entry], restock)
        assert entry["in_logic"][CHILD]
        if spec is with_words:
            expected = entry, {age: search.locations(age) for age in (CHILD, ADULT)}
        else:
            assert (entry, {age: search.locations(age) for age in (CHILD, ADULT)}) == expected


def test_handmade_seed_without_a_stock_helper_loads_and_keeps_other_shelf_guidance(tmp_path, monkeypatch):
    from test_tracker_logic import entries, write_seed
    from test_tracker_state import parse

    from clawshot.tracker import TrackerSession, build_state, load_seed, seeds
    from clawshot.tracker.seeds import Place

    names = ("Market Bombchu Shop Item 1", "KF Shop Item 1")
    spec = {
        "start": "Root",
        "goal": "True",
        "settings": {"starting_age": CHILD},
        "helpers": {"is_starting_age": "age == starting_age"},
        "items": {"Rupees (5)": {"class": "normal"}},
        "regions": [
            {
                "name": "Root",
                "exits": {"Shop": "is_starting_age"},
                "events": {"Defeat King Dodongo": "False"},
            },
            {
                "name": "Shop",
                "locations": {
                    names[0]: {
                        "type": "Shop",
                        "rule": "'Defeat King Dodongo'",
                        "vanilla": "Rupees (5)",
                    },
                    names[1]: {"type": "Shop", "rule": "False", "vanilla": "Rupees (5)"},
                },
            },
        ],
    }
    monkeypatch.setattr(logic, "world_spec", lambda: spec)
    monkeypatch.setattr(seeds, "location_index", lambda: {name: Place("Shop", None, "Shop") for name in names})
    root = write_seed(
        tmp_path,
        placements=dict.fromkeys(names, "Rupees (5)"),
        settings_string=Settings(shuffle=("Chest",)).to_string(),
    )
    session = TrackerSession()
    session.configure(root)
    assert session.snapshot()["state"]["logic"]["available"]
    seed = load_seed(root)
    loaded = logic.load_world(seed)
    assert loaded.available and all(event.name != "Showed Mido Sword & Shield" for event in loaded.world.events)
    view = build_state(seed, parse({"Sequence_IsChildhood": True}), logic=logic.SeedLogic(loaded))
    rows = entries(view)
    assert rows[names[0]]["stock_release"][CHILD] == ["Opens after defeating King Dodongo."]
    assert "stock_release" not in rows[names[1]]
