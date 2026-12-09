"""CLI/app/CS1, seed descriptions and tracker consume one effective fairy fee."""

import json
from dataclasses import replace

import pytest

from clawshot.__main__ import main
from clawshot.app import schema, validate
from clawshot.generate import Settings, generate, play_note, spoiler
from clawshot.tracker import load_seed
from clawshot.tracker import logic as tracker_logic
from clawshot.tracker.seeds import Place
from clawshot.world.fairy_prices import catalog


def spec():
    return {
        "start": "Root",
        "goal": "True",
        "settings": {"starting_age": "child"},
        "helpers": {"can_play(song)": "Ocarina and song"},
        "items": {
            "Ocarina": {},
            "Zeldas Lullaby": {},
            "Dins Fire": {},
            "Progressive Wallet": {},
            "Rupees (5)": {"class": "normal"},
        },
        "regions": [
            {
                "name": "Root",
                "locations": {
                    name: {"rule": site["vanilla_rule"], "type": "Chest", "vanilla": "Rupees (5)"}
                    for name, site in catalog()["fountain"].items()
                },
            }
        ],
    }


@pytest.mark.parametrize("price", [0, 10, 200, 201, 500, 501, 1000])
def test_public_fee_round_trips_through_cli_app_and_existing_cs1_codec(price, capsys):
    assert main(["--fairy-prices", "fixed", "--fairy-price", str(price), "--print-settings"]) == 0
    text = capsys.readouterr().out.strip()
    restored = Settings.from_string(text)
    assert (restored.fairy_prices, restored.fairy_price) == ("fixed", price)
    form = validate({"fairy_prices": "fixed", "fairy_price": price}, spec=spec())
    assert Settings.from_string(form.to_string()) == form
    rows = {row["key"]: row for row in schema()}
    assert rows["fairy_prices"]["default"] == "vanilla"
    assert [row["key"] for row in schema()].index("fairy_prices") == [row["key"] for row in schema()].index(
        "scrub_price"
    ) + 1
    assert form.shuffle == Settings().shuffle  # No Gift requirement, unlike fixed scrub sales.


@pytest.mark.parametrize("price", [0, 10, 1000])
def test_seed_note_and_tracker_replay_the_patched_fee_not_native_directions(tmp_path, monkeypatch, price):
    world_spec = spec()
    settings = Settings(fairy_prices="fixed", fairy_price=price)
    seed = generate(world_spec, 7, settings)
    log = spoiler(seed)
    assert Settings.from_string(log["settings_string"]) == seed.settings
    for name, description in log["locations"].items():
        assert description["price"] == price
        assert f"{price} Rupees" in description["where"]
        native = catalog()["fountain"][name]["price"]
        if native != price:
            assert f"{native} Rupees" not in description["where"]
    note = play_note(seed, log)
    assert f"{price} Rupees" in note
    output = tmp_path / "seed"
    output.mkdir()
    (output / "spoiler.json").write_text(json.dumps(log), encoding="utf-8")
    places = {name: Place("Root", None, "Chest", "Rupees (5)") for name in catalog()["fountain"]}
    loaded = load_seed(output, index=lambda: places)
    assert all(f"{price} Rupees" in check.where for check in loaded.checks)
    monkeypatch.setattr(tracker_logic, "world_spec", lambda: world_spec)
    rebuilt = tracker_logic.load_world(loaded)
    assert rebuilt.available, rebuilt.reason
    for name in catalog()["fountain"]:
        rule = rebuilt.world.locations[name].rule
        inventory = {"Ocarina": 1, "Zeldas Lullaby": 1, "Dins Fire": 1}
        assert rule(inventory, "child", 1) is (price <= 200)
        assert rule({**inventory, "Progressive Wallet": 2}, "child", 1)


def test_unshuffled_tracker_directions_use_the_same_fee_formatter(tmp_path, monkeypatch):
    world_spec = spec()
    for location in world_spec["regions"][0]["locations"].values():
        location.update(type="NPC", vanilla="Dins Fire")
    seed = generate(world_spec, 7, Settings(fairy_prices="fixed", fairy_price=10))
    log = spoiler(seed)
    output = tmp_path / "seed"
    output.mkdir()
    (output / "spoiler.json").write_text(json.dumps(log), encoding="utf-8")
    loaded = load_seed(output, index=lambda: {})
    monkeypatch.setattr(tracker_logic, "world_spec", lambda: world_spec)
    rebuilt = tracker_logic.load_world(loaded)
    assert rebuilt.available, rebuilt.reason
    rows = tracker_logic.vanilla_rows(loaded, rebuilt.world, "all")
    assert {row.location for row in rows} == catalog()["fountain"].keys()
    assert all("10 Rupees" in row.where for row in rows)


def test_vanilla_descriptions_and_settings_remain_exactly_native():
    seed = generate(spec(), 7, Settings())
    first = spoiler(seed)
    replay = spoiler(replace(seed, settings=Settings.from_string(seed.settings.to_string())))
    assert first == replay
    assert not {"fairy_prices", "fairy_price"} & first["settings"].keys()
    assert all("price" not in description for description in first["locations"].values())
