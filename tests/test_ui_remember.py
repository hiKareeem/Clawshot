"""Independent app starts over one private profile, with invented seeds and saves only."""

import json
import os
from contextlib import contextmanager

import pytest
from test_tracker_http import check_entry, save_bytes
from test_tracker_http import tracker_seed as tracker_seed
from test_tracker_state import build_save
from test_ui import request, running_server

from clawshot.app.library import write_manifest
from clawshot.app.preferences import Preferences
from clawshot.generate import Settings
from clawshot.pack import tree_digest
from clawshot.tracker import marks
from clawshot.ui.server import Application

CHECKS = {"age": "save", "show": "logic", "hide_finished": True, "collapsed": ["Test", "Elsewhere"]}


@contextmanager
def launch(folder):
    app = Application(preferences=Preferences(folder / "paths.json"))
    try:
        yield app
    finally:
        app.close()


def test_checks_survive_without_remembering_seed_or_changing_folders(tmp_path, tracker_seed):
    root, _ = tracker_seed
    paths = tmp_path / "paths.json"
    paths.write_text(json.dumps({"game": "my game", "seed_roots": [str(root)]}), encoding="utf-8")
    before = paths.read_bytes()
    with running_server(Application(preferences=Preferences(paths))) as server:
        route = "tracker-preferences"
        assert request(server, route, {"reopen": True}, token=False)[0] == 403
        assert request(server, route, {"checks": CHECKS})[0] == 200
        assert request(server, "tracker-configure", {"seed": str(root)})[2]["status"] == "ok"
        for bad in ({"reopen": 1}, {"last": {}}, {"checks": CHECKS | {"age": "bad"}}, {"checks": CHECKS | {"show": 1}}):
            assert request(server, route, bad)[0] == 400
    with launch(tmp_path) as app:
        prefs = app.call("GET", "schema", {})["tracker_preferences"]
        assert prefs["checks"] == CHECKS and not prefs["reopen"] and prefs["selection"] is None
        assert app.tracker.snapshot()["status"] == app.tracker.obs_snapshot()["status"] == "unconfigured"
    assert paths.read_bytes() == before
    assert json.loads((tmp_path / "tracker.json").read_text())["last"] is None


@pytest.mark.parametrize("slot", [None, "slot_01"])
def test_reopen_follows_the_requested_slot_not_the_last_poll(tmp_path, tracker_seed, slot):
    root, first = tracker_seed
    folder = first.parent.parent
    selection = {"seed": str(root), "save_folder": str(folder), "slot": slot}
    with launch(tmp_path) as app:
        app.call("POST", "tracker-configure", selection | {"show_locations": True, "confirmed": True})
        app.call("POST", "tracker-preferences", {"reopen": True})
        app.call("POST", "tracker-preferences", {"checks": CHECKS})
    second = folder / "slot_02/progress.sav"
    second.parent.mkdir()
    second.write_bytes(save_bytes(opened=True))
    os.utime(second, (first.stat().st_mtime + 60,) * 2)
    with launch(tmp_path) as app:
        result = app.tracker.snapshot()
        assert result["selected_slot"] == (slot or "slot_02") and not result["show_locations"]
        assert app.tracker.choices()["selection"] == selection
        obs = app.tracker.obs_snapshot()
        assert obs["state"]["areas"][0]["collected"] == (0 if slot else 1)
        assert not obs["warnings"] and str(folder) not in json.dumps(obs) and "Synthetic secret" not in json.dumps(obs)
        assert app.job_view()["status"] == "idle"
        schema = app.call("GET", "schema", {})
        assert schema["settings_string"] == next(
            p["settings_string"] for p in schema["presets"] if p["id"] == "recommended"
        )
        app.call("POST", "tracker-preferences", {"reopen": False})
        assert app.tracker.snapshot()["status"] == "ok"
    with launch(tmp_path) as app:
        assert app.tracker.snapshot()["status"] == "unconfigured" and app.tracker.choices()["checks"] == CHECKS
    assert json.loads((tmp_path / "tracker.json").read_text())["last"] is None


def test_reopen_tracks_last_success_not_generate_or_a_failed_attempt(tmp_path, tracker_seed):
    root, _ = tracker_seed
    other = tmp_path / "raw"
    other.mkdir()
    (other / "spoiler.json").write_text(json.dumps({"seed": 82, "placements": {}}))
    with launch(tmp_path) as app:
        app.call("POST", "tracker-preferences", {"reopen": True})
        app.call("POST", "tracker-configure", {"seed": str(other)})
        app.selected = {"output": str(root)}
        app.call("POST", "tracker-configure", {"seed": None})
        app.selected = {"output": str(other)}
        bad = app.call("POST", "tracker-configure", {"seed": str(tmp_path / "missing")})
        assert bad["status"] == "error"
    with launch(tmp_path) as app:
        assert app.tracker.choices()["selection"] == {"seed": str(root), "save_folder": None, "slot": None}
        assert app.tracker.snapshot()["selected_slot"] == "slot_01"
        assert app.tracker.obs_snapshot()["state"]["seed"] == {"seed": 73}


@pytest.mark.parametrize("damage", ["moved", "broken", "replaced", "files", "save"])
def test_reopen_failure_warns_once_and_leaves_obs_idle(tmp_path, tracker_seed, damage):
    root, first = tracker_seed
    spoiler = root / "seed/spoiler.json"
    (root / "seed/romfs").mkdir()
    record = {
        "seed": 73,
        "settings_string": Settings().to_string(),
        "output_sha256": tree_digest(root / "seed"),
        "shuffled": 2,
        "resources": 0,
        "spheres": 1,
    }
    write_manifest(root, record)
    with launch(tmp_path) as app:
        app.call("POST", "tracker-preferences", {"reopen": True})
        app.call("POST", "tracker-configure", {"seed": str(root), "save_folder": str(first.parent)})
    with launch(tmp_path) as app:
        assert app.tracker.snapshot()["status"] == "ok"
    if damage == "moved":
        root.rename(tmp_path / "moved")
    elif damage == "broken":
        spoiler.write_bytes(b"invalid")
    elif damage == "replaced":
        spoiler.write_text(json.dumps(json.loads(spoiler.read_text()) | {"seed": 74}))
        write_manifest(root, record | {"seed": 74, "output_sha256": tree_digest(root / "seed")})
    elif damage == "files":
        (root / "seed/romfs/changed").write_bytes(b"changed")
    else:
        first.parent.rename(first.parent.with_name("moved"))
    with launch(tmp_path) as app:
        assert app.tracker.choices()["reopen_warning"] and app.tracker.choices()["selection"] is None
        assert app.tracker.snapshot()["status"] == "unconfigured"
        obs = app.tracker.obs_snapshot()
        assert obs["status"] == "unconfigured" and obs["state"] is None and not obs["warnings"]
    with launch(tmp_path) as app:
        assert app.tracker.choices()["reopen"] and not app.tracker.choices()["reopen_warning"]


@pytest.mark.parametrize("layout", ["raw", "pack"])
def test_changed_placement_with_same_seed_and_recipe_is_not_reopened(tmp_path, tracker_seed, layout):
    root, slot = tracker_seed
    spoiler = root / "seed/spoiler.json"
    if layout == "pack":
        (root / "pack.json").write_text(json.dumps({"seed": 73, "output_sha256": "ab" * 32}))
    else:
        root = root / "seed"
    with launch(tmp_path) as app:
        app.call("POST", "tracker-preferences", {"reopen": True})
        result = app.call("POST", "tracker-configure", {"seed": str(root), "save_folder": str(slot.parent)})
        assert result["state"]["seed"]["layout"] == layout
    record = json.loads(spoiler.read_bytes())
    record["placements"]["Test Chest"] = "Replacement reward"
    spoiler.write_text(json.dumps(record))
    with launch(tmp_path) as app:
        prefs = app.tracker.choices()
        assert prefs["reopen_warning"] == "Clawshot couldn't open your last seed, so choose a seed to track."
        assert prefs["selection"] is None
        assert app.tracker.snapshot()["status"] == "unconfigured"
        obs = app.tracker.obs_snapshot()
        assert obs["state"] is None and not obs["warnings"]


def test_intact_restart_keeps_notes_and_rejected_replacement_cannot_retire_them(tmp_path, tracker_seed, monkeypatch):
    root, slot = tracker_seed
    notes = tmp_path / "tracker-marks.json"
    monkeypatch.setattr(marks, "marks_path", lambda: notes)
    spoiler = root / "seed/spoiler.json"
    original = spoiler.read_bytes()
    slot.write_bytes(build_save({"IsTreasureBoxOpen.124": False}))
    with launch(tmp_path) as app:
        app.call("POST", "tracker-preferences", {"reopen": True})
        app.call("POST", "tracker-preferences", {"checks": CHECKS})
        app.call("POST", "tracker-configure", {"seed": str(root)})
        app.call("POST", "tracker-mark", {"check": "Test Chest", "marked": True})
        app.call("POST", "tracker-mark", {"check": "Test Key", "kind": "skip", "marked": True})
    before = notes.read_bytes()
    with launch(tmp_path) as app:
        restored = app.tracker.snapshot()
        assert check_entry(restored, "Test Chest")["marked"]
        assert check_entry(restored, "Test Key")["skipped"]
        assert notes.read_bytes() == before

        # Remember a different seed at this path, then put the marked seed back while the app is closed.
        spoiler.write_text(json.dumps(json.loads(original) | {"seed": 74}))
        other = app.call("POST", "tracker-configure", {"seed": str(root)})
        assert other["state"]["seed"]["seed"] == 74
    prefs = tmp_path / "tracker.json"
    remembered = json.loads(prefs.read_bytes())
    assert remembered["last"] and notes.read_bytes() == before
    spoiler.write_bytes(original)
    # A poll of the replacement would now drop its hand mark as save-confirmed.
    save = save_bytes(opened=True)
    slot.write_bytes(save)
    with launch(tmp_path) as app:
        assert app.tracker.choices()["reopen_warning"]
        assert app.tracker.snapshot()["status"] == app.tracker.obs_snapshot()["status"] == "unconfigured"
    assert notes.read_bytes() == before and slot.read_bytes() == save
    assert json.loads(prefs.read_bytes()) == remembered | {"last": None}
    with launch(tmp_path) as app:
        assert not app.tracker.choices()["reopen_warning"]
        assert notes.read_bytes() == before
        # Only an explicit Track seed may now retire the mark. The skip still applies.
        chosen = app.call("POST", "tracker-configure", {"seed": str(root)})
        assert check_entry(chosen, "Test Chest")["collected"] and not json.loads(notes.read_bytes())["marks"]
        assert check_entry(chosen, "Test Key")["skipped"]


@pytest.mark.parametrize("bad", [b"\xff", b"{", b'{"reopen": true}', b"[]"])
def test_unreadable_preferences_use_defaults_without_overwriting(tmp_path, bad):
    path = tmp_path / "tracker.json"
    path.write_bytes(bad)
    with launch(tmp_path) as app:
        prefs = app.tracker.choices()
        assert prefs["warning"] and not prefs["reopen"] and prefs["checks"]["age"] == "either"
        assert app.call("POST", "tracker-preferences", {"checks": CHECKS})["warning"]
        assert app.tracker.choices()["checks"] == CHECKS
    assert path.read_bytes() == bad
