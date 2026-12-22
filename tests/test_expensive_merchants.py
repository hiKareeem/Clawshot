"""Independent first-sale selection across settings, generation, checks and the save reader."""

import json
from dataclasses import replace

import pytest
from test_app import synthetic_run, synthetic_spec
from test_gifts_fill import granny_world
from test_settings_house100 import cs1
from test_tracker_track import checks, game_save
from test_ui import request, running_server

from clawshot.__main__ import main
from clawshot.app import Jobs, schema, validate
from clawshot.app.carryover import carry_string, preset_record
from clawshot.census.scan import CHEST, Location
from clawshot.generate import Settings, from_placements, generate, prepare, spoiler
from clawshot.generate.fill import FillError, shuffled_locations
from clawshot.patch import gifts, items, logic_world
from clawshot.patch.plan import Links, PatchError, make_plan
from clawshot.tracker import build_state, load_seed
from clawshot.ui.server import Application
from clawshot.world import load_spec, merchants


def test_merchant_choices_preserve_existing_positional_settings():
    assert Settings(("Chest",), "anywhere") == Settings(shuffle=("Chest",), dungeon_items="anywhere")


def test_merchant_help_explains_independent_first_purchases():
    row = next(info for info in schema() if info["key"] == "expensive_merchants")
    assert "Shuffle first purchase" in row["help"] and "even with Gifts and songs off" in row["help"]


@pytest.mark.parametrize("gift", [False, True])
@pytest.mark.parametrize("mode", ["follow_gifts", "vanilla", "shuffle"])
def test_only_merchant_sources_change_and_tracker_prepares_the_same_pool(gift, mode):
    kinds = ("Chest", *gifts.GIFT_TYPES) if gift else ("Chest",)
    original = Settings(shuffle=kinds)
    choices = replace(original, expensive_merchants=mode)
    spec = load_spec()
    _, before = logic_world.logic_world(original, spec)
    _, after = prepare(gifts.logic_spec(spec, choices), choices)
    _, tracker = logic_world.logic_world(choices, spec)
    active = gift if mode == "follow_gifts" else mode == "shuffle"
    selected = set(shuffled_locations(after, choices))
    assert selected - merchants.PRICES.keys() == set(shuffled_locations(before, original)) - merchants.PRICES.keys()
    assert selected.intersection(merchants.PRICES) == (set(merchants.PRICES) if active else set())
    assert set(shuffled_locations(tracker, choices)) == selected
    assert (gifts.SHOPKEEPER_CHECK in selected) == gift
    for world in (after, tracker):
        assert world.locations[merchants.GRANNY].vanilla == ("Rupees (5)" if active else "Blue Potion")
        assert world.locations["GC Medigoron"].vanilla == "Giants Knife"
        assert world.locations["Wasteland Bombchu Salesman"].vanilla == "Bombchus (10)"


@pytest.mark.parametrize("mode", ["follow_gifts", "vanilla", "shuffle"])
@pytest.mark.parametrize("kind", [None, "Gift", "NPC", "Song"])
def test_carpet_pack_chest_exception_cannot_escape_its_mode_or_bag_gate(mode, kind):
    # Even a supplied placement with a replayed chest permission must pass both the mode guard and D25.
    pack = "Bombchus (10)"
    spec = {
        "start": "Start",
        "goal": "Bomb_Bag",
        "items": {"Bomb Bag": {}, pack: {}, "Hammer": {}, "Rupees (5)": {"class": "normal"}},
        "regions": [
            {
                "name": "Start",
                "locations": {
                    "Open": {"rule": "True", "type": "Chest", "vanilla": "Bomb Bag"},
                    "Bypass": {"rule": "Bomb_Bag or Hammer", "type": "Chest", "vanilla": "Hammer"},
                    "Behind bag": {"rule": "Bomb_Bag", "type": "Chest", "vanilla": "Rupees (5)"},
                    merchants.CARPET: {"rule": "True", "type": "NPC", "vanilla": pack},
                },
            }
        ],
    }
    settings = Settings(
        shuffle=("Chest", kind) if kind else ("Chest",),
        expensive_merchants=mode,
        item_location_types={pack: ("NPC", "Chest")},
    )
    placements = {"Open": "Bomb Bag", "Bypass": "Hammer", "Behind bag": pack}
    _, world = prepare(spec, settings)
    if merchants.CARPET in shuffled_locations(world, settings):
        placements[merchants.CARPET] = "Rupees (5)"
    seed = from_placements(spec, 7, settings, placements)
    chest = Location(1, CHEST, "A", None, ("a",), "both", (0, 0, 0), "Obj_TBox_A_01", "TBox_Rupee_Blue", None, True)
    links = Links({"Behind bag": [chest]}, {1: "Box"}, [])
    if mode == "shuffle" and kind in (None, "Song"):
        [change] = make_plan(seed, links, items.load(), {}).changes
        assert change.new_actor == "Item_BombchuBundle_Medium"
    else:
        with pytest.raises(PatchError, match="separate merchant shuffle"):
            make_plan(seed, links, items.load(), {})
    for target in ("Open", "Bypass"):
        bad = {**placements, target: pack, "Behind bag": placements[target]}
        with pytest.raises(FillError, match=f"{target}: may not hold"):
            from_placements(spec, 7, settings, bad)


def test_normal_sales_cannot_silently_keep_excluded_progression():
    values = {"shuffle": ["Chest", "Gift"], "expensive_merchants": "vanilla", "excluded_locations": [merchants.CARPET]}
    with pytest.raises(ValueError, match="unshuffled progression.*Wasteland Bombchu Salesman"):
        validate(values)


def test_merchant_override_never_releases_a_pinned_refill():
    settings = Settings(expensive_merchants="shuffle", merchant_prices="affordable")
    seed = generate(granny_world(pinned=True), 1, settings)
    assert merchants.GRANNY not in seed.shuffled
    assert seed.placements[merchants.GRANNY] == "Blue Potion"
    assert "Rupees (5)" not in [seed.placements[name] for name in seed.shuffled]


@pytest.mark.parametrize("mode", ["shuffle", "vanilla"])
def test_tracker_describes_the_discount_and_follows_only_the_purchase_flag(tmp_path, mode):
    settings = Settings(expensive_merchants=mode, merchant_prices="affordable")
    seed = generate(granny_world(), 7, settings)
    record = spoiler(seed)
    (tmp_path / "spoiler.json").write_text(json.dumps(record), encoding="utf-8")
    loaded = load_seed(tmp_path, resolve_saves=False)
    name = merchants.GRANNY
    if mode == "vanilla":
        assert name not in record["placements"] and name not in record["locations"]
        assert not loaded.added_flags
        return
    assert record["locations"][name]["price"] == 50
    [row] = [check for check in loaded.checks if check.location == name]
    assert "50 Rupees" in row.where and "100 Rupees" not in row.where
    flag = "Clawshot.Gift.Npc_Hylia_053_Adult.Event12"
    assert loaded.added_flags == ((flag,),)
    for bought in (False, True):
        state = build_state(loaded, game_save({flag: bought}))
        assert checks(state)[name]["collected"] is bought


@pytest.mark.parametrize("key", ["expensive_merchants", "merchant_prices"])
def test_bad_settings_are_rejected_by_string_and_app(key):
    with pytest.raises(ValueError, match=key):
        Settings.from_string(cs1({key: "unknown"}))
    with pytest.raises(ValueError):
        validate({key: "unknown"}, spec=synthetic_spec())


def test_cli_app_and_presets_keep_the_overrides_when_gifts_change(capsys):
    assert main(["--expensive-merchants", "shuffle", "--merchant-prices", "affordable", "--print-settings"]) == 0
    encoded = capsys.readouterr().out.strip()
    settings = validate(text=encoded, spec=synthetic_spec())
    assert settings == Settings(expensive_merchants="shuffle", merchant_prices="affordable")
    preset = preset_record(settings.as_dict(), spec=synthetic_spec())
    values = preset["values"] | {"shuffle": ["Chest", "Gift"]}
    assert validate(values, spec=synthetic_spec()) == replace(settings, shuffle=("Chest", "Gift"))
    reset = ["--expensive-merchants", "follow_gifts", "--merchant-prices", "vanilla"]
    assert main(["--settings", encoded, *reset, "--print-settings"]) == 0
    assert capsys.readouterr().out.strip() == "CS1"


def test_existing_strings_preserve_their_bytes_and_release_choices():
    for text in ("CS1", cs1({"shuffle": ["Chest", "Gift"]}), cs1({"shuffle": ["Chest", "Song"]})):
        settings = Settings.from_string(text)
        assert settings.to_string() == text
        assert not {"expensive_merchants", "merchant_prices"}.intersection(settings.as_dict())
    old = carry_string("Clawshot-0.3.15:CS1", spec=synthetic_spec())
    assert old["valid"] and old["settings_string"] == "CS1"
    assert old["values"]["expensive_merchants"] == "follow_gifts" and old["values"]["merchant_prices"] == "vanilla"


def test_http_import_keeps_both_choices_without_gifts():
    schema()  # warm the real catalog outside the HTTP deadline
    with running_server(Application(Jobs(synthetic_run), spec=synthetic_spec())) as server:
        choices = {"shuffle": ["Chest"], "expensive_merchants": "shuffle", "merchant_prices": "affordable"}
        status, _, chosen = request(server, "settings", {"values": choices})
        assert status == 200, chosen
        status, _, loaded = request(server, "settings", {"settings_string": chosen["settings_string"]})
        assert status == 200 and choices.items() <= loaded["values"].items()
