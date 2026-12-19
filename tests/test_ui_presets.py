"""Named choices survive an app restart without weakening exact shared-seed replay."""

import json
from dataclasses import asdict
from pathlib import Path

import pytest
from test_app import app_source as app_source
from test_app import synthetic_run, wait_job
from test_app import synthetic_spec as minimal_spec
from test_app_carryover import encoded
from test_ui import request, running_server

from clawshot.app import Jobs, validate
from clawshot.app.preferences import Preferences
from clawshot.app.preset_words import WORDS, text
from clawshot.app.sharing import share_settings
from clawshot.ui.server import Application


def synthetic_spec():
    return minimal_spec() | {"settings": {"free_time_travel": False, "age_return_guarantee": True}}


def application(path):
    return Application(Jobs(synthetic_run), spec=synthetic_spec(), preferences=Preferences(path))


def files(root):
    return {path.relative_to(root).as_posix(): path.read_bytes() for path in Path(root).rglob("*") if path.is_file()}


def test_named_settings_restart_and_startup_recommended_are_independent(tmp_path):
    config = tmp_path / "preferences/paths.json"
    app = application(config)
    app.preferences.remember("dump", "remembered synthetic folder")
    paths_before = config.read_bytes()
    values = {"shop_slots": 3, "scrub_price": 77, "fast_start": [], "logic": {"free_time_travel": False}}
    with running_server(app) as server:
        initial = request(server, "schema")[2]
        assert initial["saved_presets"] == [] and initial["preset_words"] == WORDS
        saved = request(server, "save-preset", {"name": "  My choices  ", "values": values})
        assert saved[0] == 200 and saved[2]["message"] == text("saved", name="My choices")
        assert saved[2]["saved_presets"][0]["name"] == "My choices"
    assert config.read_bytes() == paths_before
    persisted = json.loads(config.with_name("presets.json").read_text(encoding="utf-8"))
    assert persisted["entries"][0]["values"]["fast_start"] == []
    assert persisted["entries"][0]["values"]["logic"] == {"free_time_travel": False}
    assert not {"seed", "settings_string", "share_string", "output", "dump"} & persisted["entries"][0].keys()
    second = application(config)
    with running_server(second) as server:
        restarted = request(server, "schema")[2]
        assert restarted["settings_string"] == initial["settings_string"]  # still Recommended
        loaded = request(server, "load-preset", {"name": "my CHOICES"})
        assert loaded[0] == 200 and loaded[2]["valid"], loaded
        assert loaded[2]["settings_string"] == validate(values, spec=synthetic_spec()).to_string()
        assert loaded[2]["message"] == text("loaded", name="My choices")
        assert loaded[2]["report"] == {
            "lost": [],
            "renamed": [],
            "added": [],
            "missing": [],
            "notice": "",
            "details": [],
        }
        assert request(server, "job")[2]["status"] == "idle"
    assert config.read_bytes() == paths_before


def test_current_preset_loads_free_time_travel_without_a_carry_report(tmp_path):
    app = application(tmp_path / "paths.json")
    app.call("POST", "save-preset", {"name": "Travel", "values": {"free_time_travel": True}})
    loaded = app.call("POST", "load-preset", {"name": "Travel"})
    assert loaded["valid"] and loaded["values"]["free_time_travel"] is True
    assert loaded["message"] == text("loaded", name="Travel")
    assert not any(loaded["report"].values())


def test_older_preset_keeps_its_report_without_repeating_the_switch(tmp_path):
    app = application(tmp_path / "paths.json")
    app.call("POST", "save-preset", {"name": "Travel", "values": {"free_time_travel": True}})
    record = app.preferences.presets.get("Travel")
    record["generator_version"] = "0.3.14"
    app.preferences.presets.save("Earlier", record)
    loaded = app.call("POST", "load-preset", {"name": "Earlier"})
    assert loaded["valid"] and loaded["values"]["free_time_travel"] is True
    assert loaded["report"]["notice"] == text("clean")
    assert loaded["report"]["details"] == []


def test_current_preset_only_reports_advanced_choices_when_settings_changed(tmp_path):
    app = application(tmp_path / "paths.json")
    values = {"logic": {"age_return_guarantee": False}}
    app.call("POST", "save-preset", {"name": "Advanced", "values": values})
    loaded = app.call("POST", "load-preset", {"name": "Advanced"})
    assert loaded["valid"] and loaded["values"]["logic"] == values["logic"]
    assert not any(loaded["report"].values())

    record = app.preferences.presets.get("Advanced")
    record["values"]["removed_option"] = True
    app.preferences.presets.save("Changed", record)
    report = app.call("POST", "load-preset", {"name": "Changed"})["report"]
    assert report["lost"] == [text("removed", setting="removed_option")]
    assert report["details"] == ["Logic overrides: age_return_guarantee: Off."]


def test_explicit_collision_overwrite_delete_and_missing_status(tmp_path):
    app = application(tmp_path / "paths.json")
    with running_server(app) as server:
        assert request(server, "save-preset", {"name": "Mine", "values": {"shop_slots": 2}})[0] == 200
        collision = request(server, "save-preset", {"name": "mine", "values": {"shop_slots": 4}})
        assert collision[0] == 200 and collision[2] == {"exists": "Mine"}
        assert request(server, "load-preset", {"name": "Mine"})[2]["values"]["shop_slots"] == 2
        overwritten = request(server, "save-preset", {"name": "Mine", "values": {"shop_slots": 4}, "overwrite": True})
        assert overwritten[0] == 200 and overwritten[2]["message"] == text("updated", name="Mine")
        assert request(server, "load-preset", {"name": "Mine"})[2]["values"]["shop_slots"] == 4
        deleted = request(server, "delete-preset", {"name": "Mine"})
        assert deleted[0] == 200 and deleted[2]["saved_presets"] == []
        assert deleted[2]["message"] == text("deleted", name="Mine")
        for route in ("load-preset", "delete-preset"):
            missing = request(server, route, {"name": "Mine"})
            assert missing[0] == 400 and missing[2]["error"] == text("missing")


def test_stale_saved_entry_reports_losses_added_defaults_and_preserves_original(tmp_path):
    app = application(tmp_path / "paths.json")
    record = {
        "generator_version": "0.1.1",
        "values": {"shop_slots": 2, "removed_key": True, "shuffle": ["Chest", "Expired"]},
        "known_options": ["shop_slots", "shuffle"],
    }
    app.preferences.presets.save("Old", record)
    before = app.preferences.presets.path.read_bytes()
    with running_server(app) as server:
        assert request(server, "schema")[0] == 200  # stale entries cannot block startup
        loaded = request(server, "load-preset", {"name": "Old"})
        assert loaded[0] == 200 and loaded[2]["valid"], loaded
        assert loaded[2]["values"]["shop_slots"] == 2 and loaded[2]["values"]["shuffle"] == ["Chest"]
        assert len(loaded[2]["report"]["lost"]) == 2 and loaded[2]["report"]["added"]
    assert app.preferences.presets.path.read_bytes() == before


def test_private_trade_preset_and_settings_cannot_be_applied_saved_or_generated(tmp_path):
    app = application(tmp_path / "paths.json")
    values = {"shuffle": ["Chest", "Gift"], "shuffle_trade_items": "both"}
    record = {"generator_version": "0.3.12", "values": values, "known_options": list(values)}
    app.preferences.presets.save("Private", record)
    before = app.preferences.presets.path.read_bytes()
    cs1 = encoded(values).partition(":")[2]
    shared = share_settings(cs1)
    with running_server(app) as server:
        for route, body in (
            ("settings", {"values": values}),
            ("import-settings", {"settings_string": shared}),
            ("shared-seed", {"settings_string": shared, "seed": 42}),
            ("carry-settings", {"settings_string": encoded(values, "0.3.11")}),
            ("save-preset", {"name": "New", "values": values}),
            ("load-preset", {"name": "Private"}),
            ("generate", {"settings": cs1, "seed": 42, "dump": str(tmp_path), "output": str(tmp_path / "out")}),
        ):
            status, _, result = request(server, route, body)
            assert status == 400, (route, result)
            assert (
                "Adult trade shuffle is unavailable. Choose Off or Child. "
                "Getting the Claim Check may not start the wait." in result["error"]
            ), (route, result)
        assert request(server, "job")[2]["status"] == "idle"
    assert app.preferences.presets.path.read_bytes() == before


def test_conflicting_saved_choices_load_for_correction_but_cannot_be_saved_again(tmp_path):
    app = application(tmp_path / "paths.json")
    app.preferences.presets.save(
        "Conflict",
        {
            "generator_version": "0.3.3",
            "values": {"shuffle": ["Shop"], "dungeon_items": "anywhere"},
            "known_options": [],
        },
    )
    with running_server(app) as server:
        loaded = request(server, "load-preset", {"name": "Conflict"})
        assert loaded[0] == 200 and not loaded[2]["valid"]
        assert loaded[2]["values"]["shuffle"] == ["Shop"] and loaded[2]["values"]["dungeon_items"] == "anywhere"
        assert loaded[2]["settings_string"] == loaded[2]["share_string"] == ""
        assert "Chests" in loaded[2]["error"]
        refused = request(server, "save-preset", {"name": "Invalid", "values": loaded[2]["values"]})
        assert refused[0] == 400 and "Chests" in refused[2]["error"]
        assert [entry["name"] for entry in request(server, "schema")[2]["saved_presets"]] == ["Conflict"]
        assert request(server, "job")[2]["status"] == "idle"


def test_old_string_import_is_explicit_and_cannot_reproduce_or_start_a_shared_seed(tmp_path):
    app = application(tmp_path / "paths.json")
    with running_server(app) as server:
        old = "Clawshot-0.0.1:CS1"
        for route, body in (
            ("import-settings", {"settings_string": old}),
            ("shared-seed", {"settings_string": old, "seed": 42}),
        ):
            refused = request(server, route, body)
            assert refused[0] == 400
            assert (
                refused[2]["error"]
                == "This string needs Clawshot-0.0.1. Open that version of Clawshot to make the same seed."
            )
        imported = request(server, "carry-settings", {"settings_string": old})
        assert imported[0] == 200 and imported[2]["valid"], imported
        assert imported[2]["report"]["notice"] == text("unknown_defaults", version="0.0.1")
        assert imported[2]["share_string"] == share_settings("CS1")
        assert "seed" not in imported[2]
        assert request(server, "job")[2]["status"] == "idle"
        assert request(server, "schema")[2]["saved_presets"] == []  # import is not implicit save


@pytest.mark.parametrize("route", ["save-preset", "delete-preset", "load-preset", "carry-settings"])
def test_new_mutations_require_token_and_refuse_while_generation_is_busy(tmp_path, monkeypatch, route):
    app = application(tmp_path / "paths.json")
    body = {"name": "Mine", "values": {}, "settings_string": "Clawshot-0.0.1:CS1"}
    with running_server(app) as server:
        assert request(server, route, body, token=False)[0] == 403
        with monkeypatch.context() as patch:
            patch.setattr(app.jobs, "snapshot", lambda: {"status": "running"})
            busy = request(server, route, body)
            assert busy[0] == 400 and "Wait for the current seed" in busy[2]["error"]
        assert request(server, "schema")[2]["saved_presets"] == []


def test_failed_preset_write_is_an_error_and_does_not_touch_saved_folders(tmp_path, monkeypatch):
    app = application(tmp_path / "paths.json")
    app.preferences.remember("game", "synthetic runtime folder")
    before = app.preferences.path.read_bytes()

    def refuse(source, target):
        raise PermissionError("synthetic permission refusal")

    with running_server(app) as server:
        with monkeypatch.context() as patch:
            patch.setattr(Path, "replace", refuse)
            result = request(server, "save-preset", {"name": "Mine", "values": {}})
            assert result[0] == 400 and result[2]["error"] == text("write_error")
        assert request(server, "schema")[2]["saved_presets"] == []
    assert app.preferences.path.read_bytes() == before


def test_preset_and_explicit_compatibility_requests_write_identical_synthetic_seed_bytes(app_source, tmp_path):
    app = application(tmp_path / "preferences/paths.json")
    choices = {"shop_slots": 3, "scrub_price": 75, "fast_start": [], "cheap_deku_shield": False}
    direct = validate(choices, spec=synthetic_spec()).to_string()
    with running_server(app) as server:
        assert request(server, "save-preset", {"name": "Bytes", "values": choices})[0] == 200
    app = application(tmp_path / "preferences/paths.json")
    old_values = asdict(validate(choices, spec=synthetic_spec()))
    old_values.pop("shuffle_trade_items")  # Released presets never contained the private field.
    app.preferences.presets.save("Old bytes", {"generator_version": "0.3.3", "values": old_values, "known_options": []})
    with running_server(app) as server:
        loaded = request(server, "load-preset", {"name": "Bytes"})[2]
        carried = request(server, "load-preset", {"name": "Old bytes"})[2]
        assert loaded["settings_string"] == carried["settings_string"] == direct
        results = []
        for name, settings in (
            ("direct", direct),
            ("saved", loaded["settings_string"]),
            ("carried", carried["settings_string"]),
        ):
            started = request(
                server,
                "generate",
                {"dump": str(app_source), "output": str(tmp_path / name), "seed": 42, "settings": settings},
            )
            assert started[0] == 200, started
            state = wait_job(app.jobs)
            assert state["status"] == "succeeded", state
            results.append(request(server, "job")[2]["result"])
        assert len({result["output_sha256"] for result in results}) == 1
        assert files(results[0]["output"]) == files(results[1]["output"]) == files(results[2]["output"])
        assert results[0]["share_string"] == results[1]["share_string"] == results[2]["share_string"]
