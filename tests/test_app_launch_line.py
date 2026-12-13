"""Launch labels follow the authoritative resolver; all profiles/executables are synthetic."""

import json
from importlib import import_module
from types import SimpleNamespace

import pytest
from test_pack_linux_frontend import reported_layout
from test_pack_longshot4 import files, launcher4, put, write_json
from test_pack_longshot4 import seed as seed
from test_ui import request, running_server

from clawshot.app.paths import detect_game
from clawshot.app.preferences import Preferences
from clawshot.pack import runtime
from clawshot.pack.hookshot import detect
from clawshot.ui.server import Application


def launch_profiles(tmp_path):
    home = launcher4(tmp_path)
    record = json.loads((home.player / "profile.json").read_text())
    record["name"] = "Default"
    write_json(home.player / "profile.json", record)
    newer = home.data / "versions/stable41"
    put(newer / home.exe.name)
    put(newer / "builds/default" / ("longshot-game" + home.exe.suffix))
    put(newer / "builds/default/longshot_version.txt", b"version=v4.1.0\n")
    write_json(home.data / "profiles/clawshot/profile.json", {**record, "name": "Clawshot", "version": "stable41"})
    return home


@pytest.mark.parametrize(
    "selected,default_version,expected",
    [
        ("chosen", False, "Launches: Default, Longshot v4.0.0"),
        ("clawshot", False, "Launches: Clawshot, Longshot v4.1.0"),
        ("clawshot", True, "Launches: Clawshot, Longshot v4.0.0"),
    ],
)
def test_launch_line_and_plan_follow_current_profile_and_its_default(
    tmp_path, seed, selected, default_version, expected
):
    home = launch_profiles(tmp_path)
    write_json(home.data / "launcher-settings.json", {"currentProfile": selected})
    if default_version:
        path = home.data / "profiles/clawshot/profile.json"
        record = json.loads(path.read_text())
        del record["version"]
        write_json(path, record)
    before = files(home.launcher)
    info = detect_game(str(home.launcher))
    plan = runtime.launch_plan(seed, home.launcher)
    assert info["launch_target"] == plan["launch_target"] == expected
    assert plan["version"] in expected
    assert files(home.launcher) == before


@pytest.mark.parametrize("metadata", [False, True])
def test_unbuilt_profile_line_never_names_the_available_alternative(tmp_path, metadata):
    home = launch_profiles(tmp_path)
    (home.build / ("longshot-game" + home.exe.suffix)).unlink()
    (home.build / "longshot_version.txt").unlink()
    if metadata:
        write_json(home.version / "version.json", {"name": "v4.0.0"})
    before = files(home.launcher)
    info = detect_game(str(home.launcher))
    assert not info["supports_mods"] and "A built game was found" in info["reason"]
    version = "v4.0.0" if metadata else "version unknown"
    assert info["launch_target"] == f"Launches: Default, Longshot {version} — not ready; Detect on Game."
    assert "4.1.0" not in info["launch_target"] and "Clawshot," not in info["launch_target"]
    assert files(home.launcher) == before


@pytest.mark.parametrize("name", [None, "", "   ", 7])
def test_unknown_profile_display_name_uses_the_resolved_folder_identity(tmp_path, name):
    home = launch_profiles(tmp_path)
    record = json.loads((home.player / "profile.json").read_text())
    record["name"] = name
    write_json(home.player / "profile.json", record)
    before = files(home.launcher)
    assert detect(home.launcher).launch_target == "Launches: chosen, Longshot v4.0.0"
    assert files(home.launcher) == before


def test_read_only_preview_does_not_remember_a_folder_or_create_a_profile(tmp_path):
    home = launch_profiles(tmp_path)
    preferences = Preferences(tmp_path / "prefs/paths.json")
    app = Application(preferences=preferences)
    before = files(tmp_path)
    with running_server(app) as server:
        status, _, info = request(server, "launch-target", {"game": str(home.launcher)})
        assert status == 200 and info["launch_target"] == "Launches: Default, Longshot v4.0.0"
        assert request(server, "launch-target", {"game": str(tmp_path / "missing")})[0] == 400
        assert request(server, "launch-target", {"game": ""})[0] == 400
    assert "game" not in preferences.snapshot()
    assert files(tmp_path) == before


def test_started_snapshot_names_the_plan_not_an_earlier_preview(tmp_path, seed, monkeypatch):
    play = import_module("clawshot.app.play")
    home = launch_profiles(tmp_path)
    assert detect_game(str(home.launcher))["launch_target"] == "Launches: Default, Longshot v4.0.0"
    write_json(home.data / "launcher-settings.json", {"currentProfile": "clawshot"})
    before = files(home.launcher)
    monkeypatch.setattr(play, "play_plan", lambda result, game: runtime.launch_plan(seed, game))
    plans = []

    def injected_start(plan):
        plans.append(plan)
        return SimpleNamespace(poll=lambda: None), {}

    monkeypatch.setattr(play, "start_game", injected_start)
    monkeypatch.setattr(play, "play_refusal", lambda: None)
    state = play.Player().start({"output": str(seed)}, str(home.launcher))
    assert state["running"] and state["launch_target"] == "Launches: Clawshot, Longshot v4.1.0"
    assert plans[0]["version"] == "v4.1.0" and plans[0]["launch_target"] == state["launch_target"]
    assert files(home.launcher) == before


def test_linux_frontend_and_launch_line_share_the_resolved_installation(tmp_path, monkeypatch, seed):
    home = reported_layout(tmp_path, monkeypatch)
    before = files(tmp_path)
    info = detect_game(str(home.data))
    plan = runtime.launch_plan(seed, home.data)
    assert info["exe"] == plan["command"][0] == str(home.frontend)
    assert info["launch_target"] == plan["launch_target"] == "Launches: Linux player, Longshot v4.1.0"
    assert files(tmp_path) == before
