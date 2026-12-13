"""Launcher 2 profiles: synthetic files and injected runners only, never real programs."""

import json
import os
import subprocess
from pathlib import Path
from types import SimpleNamespace

import pytest

from clawshot.app.paths import detect_game, output_path
from clawshot.pack import PackError, runtime, tree_digest
from clawshot.pack.hookshot import detect, game_folders, native_suffix
from clawshot.tracker.marks import SKIPS, MarkStore


def put(path, content=b"synthetic"):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content)
    return path


def write_json(path, record):
    put(path, (json.dumps(record) + "\n").encode())


def files(root):
    return {
        p.relative_to(root).as_posix(): (p.read_bytes(), p.stat().st_mtime_ns) for p in root.rglob("*") if p.is_file()
    }


def launcher4(tmp_path, *, layout="observed", suffix=None):
    suffix = native_suffix() if suffix is None else suffix
    launcher = tmp_path / "LongshotLauncher"
    data = launcher / ("LongshotLauncher-data" if layout == "observed" else "Longshot/data")
    if layout == "installed":
        launcher = tmp_path / "Local/Programs/LongshotLauncher"
        data = tmp_path / "Local/Longshot/data"
    elif layout == "linux":
        launcher = data = tmp_path / "home/.local/share/longshot"
    put(launcher / "LongshotLauncher.exe", b"not an executable")
    write_json(data / "library.json", {"format": 1, "default": "stable4"})
    write_json(data / "launcher-settings.json", {"format": 2, "currentProfile": "chosen"})
    version = data / "versions/stable4"
    exe = put(version / ("Longshot" + suffix), b"no legacy mod marker needed")
    build = version / "builds/default"
    put(build / ("longshot-game" + suffix), b"not the frontend and no HOS_MODS")
    put(build / "longshot_version.txt", b"version=v4.0.0\nmods_api=0.1\n")
    player = data / "profiles/chosen"
    write_json(
        player / "profile.json",
        {
            "v": 1,
            "name": "Player",
            "color": "#123456",
            "game": str(tmp_path / "own-game.nup"),
            "version": "stable4",
            "language": "en-US",
            "licenses": {"nvidia": "synthetic-receipt"},
            "upscalers": ["dlss"],
            "streamline": True,
            "prepare_shaders": False,
            "start_slot": "slot_03",
            "last_played": "not copied",
            "unknown_player_key": 17,
            "mods_recorded": 1,
            "mods": [
                {"id": "system/discord", "on": False},
                {"id": "system/menu"},
                {"id": "local/ordinary", "path": "mods/ordinary", "on": True},
            ],
        },
    )
    put(player / "settings/settings.toml", b'["system/controls"]\ninvert_jump = true\n')
    put(player / "longshot_env.txt", b"HOS_HEADLESS=1\n")
    for name in ("option.sav", "account.sav", "slot_03/progress.sav"):
        put(player / "saves/save/account" / name, b"ordinary " + name.encode())
    return SimpleNamespace(launcher=launcher, data=data, version=version, exe=exe, build=build, player=player)


@pytest.fixture
def home4(tmp_path, monkeypatch):
    monkeypatch.setattr("clawshot.app.preferences.user_preferences_path", lambda: tmp_path / "prefs/paths.json")
    return launcher4(tmp_path)


@pytest.fixture
def seed(tmp_path):
    root = tmp_path / "seed-output"
    put(root / "seed/romfs/Banc/Invented.byml.zs", b"invented placement")
    put(root / "seed/play-note.md", b"synthetic note")
    write_json(root / "pack.json", {"format": 1, "seed": 7, "output_sha256": tree_digest(root / "seed")})
    return root


@pytest.mark.parametrize("layout", ["observed", "portable", "installed", "linux"])
@pytest.mark.parametrize("suffix", [".exe", ""])
def test_launcher2_detects_program_or_data_read_only_without_hos_mods(tmp_path, monkeypatch, layout, suffix):
    monkeypatch.setattr("clawshot.pack.hookshot.sys.platform", "win32" if suffix else "linux")
    home = launcher4(tmp_path, layout=layout, suffix=suffix)
    before = files(tmp_path)
    for chosen in (home.launcher, home.data):
        info = detect(chosen)
        assert not info.reason, info
        assert info.supports_mods and info.start_form == "profile"
        assert (info.exe, info.folder, info.launcher, info.player_profile, info.version) == (
            home.exe,
            home.version,
            home.data,
            home.player,
            "v4.0.0",
        )
        assert info.folders == game_folders(chosen)
        projection = detect_game(str(chosen))
        assert projection["player_profile"] == str(home.player)
        assert projection["start_form"] == "profile"
        json.dumps(projection)
    assert files(tmp_path) == before


def test_launcher2_custom_data_folder_and_current_profile(tmp_path):
    home = launcher4(tmp_path)
    selected = tmp_path / "custom-launcher"
    write_json(selected / "launcher-settings.json", {"dataFolder": str(home.data), "currentProfile": "chosen"})
    assert detect(selected).exe == home.exe
    assert home.data in game_folders(selected)


@pytest.mark.parametrize("default_built,profile_built", [(True, True), (False, True), (True, False), (False, False)])
def test_profile_version_wins_without_silently_using_another_built_game(home4, seed, default_built, profile_built):
    other = home4.data / "versions/profile-choice"
    exe = put(other / home4.exe.name)
    if profile_built:
        put(other / "builds/default" / ("longshot-game" + exe.suffix))
        put(other / "builds/default/longshot_version.txt", b"version=v4.0.1\n")
    if not default_built:
        (home4.build / ("longshot-game" + exe.suffix)).unlink()
        (home4.build / "longshot_version.txt").unlink()
    player = json.loads((home4.player / "profile.json").read_text())
    player["version"] = other.name
    write_json(home4.player / "profile.json", player)
    before = files(home4.launcher)
    info = detect(home4.launcher)
    assert info.folder == other and info.exe == exe
    assert info.supports_mods == profile_built
    assert files(home4.launcher) == before
    if profile_built:
        plan = runtime.launch_plan(seed, home4.launcher)
        assert plan["command"][0] == str(exe) and plan["cwd"] == str(other)
        assert plan["version_id"] == other.name
        runtime.prepare_profile(plan)
        assert json.loads((seed / "profile/profile.json").read_text())["version"] == other.name
        assert plan["user"] == str(seed / "profile/saves")
    else:
        assert str(other) in info.reason
        assert ("A built game was found" in info.reason) == default_built
        if default_built:
            assert str(home4.version) in info.reason and "current profile" in info.reason
        with pytest.raises(PackError, match="not built yet"):
            runtime.launch_plan(seed, home4.launcher)
        assert not (seed / "profile").exists()
    assert files(home4.launcher) == before


@pytest.mark.parametrize("selection", ["missing", None])
def test_profile_without_version_uses_default_for_both_frontend_and_seed(home4, seed, selection):
    player = json.loads((home4.player / "profile.json").read_text())
    if selection == "missing":
        del player["version"]
    else:
        player["version"] = selection
    write_json(home4.player / "profile.json", player)
    info = detect(home4.launcher)
    assert info.supports_mods and info.folder == home4.version
    plan = runtime.launch_plan(seed, home4.launcher)
    runtime.prepare_profile(plan)
    assert plan["command"][0] == str(home4.exe)
    assert json.loads((seed / "profile/profile.json").read_text())["version"] == home4.version.name


@pytest.mark.parametrize("key,nested", [("dataFolder", False), ("portableHome", False), ("portableHome", True)])
def test_settings_directed_library_and_profile_win_over_stale_candidates(tmp_path, key, nested):
    stale = launcher4(tmp_path / "stale")
    live = launcher4(tmp_path / "live", layout="portable")
    (live.data / "launcher-settings.json").unlink()
    target = live.data.parent if nested else live.data
    write_json(stale.launcher / "launcher-settings.json", {key: str(target), "currentProfile": "chosen"})
    before = files(tmp_path)
    info = detect(stale.launcher)
    assert info.supports_mods and not info.reason
    assert (info.launcher, info.exe, info.player_profile) == (live.data, live.exe, live.player)
    assert live.data in game_folders(stale.launcher)
    assert files(tmp_path) == before


def test_explicit_profile_version_does_not_require_a_usable_library_default(home4):
    write_json(home4.data / "library.json", {"format": 1, "default": "../unused"})
    info = detect(home4.launcher)
    assert info.supports_mods and info.version_id == "stable4" and info.folder == home4.version


@pytest.mark.parametrize("layout", ["installed", "linux"])
@pytest.mark.parametrize("libraries", ["modern-only", "legacy-only", "both-built", "old-unbuilt"])
def test_settings_root_library_precedes_legacy_data_library_without_a_named_home(tmp_path, layout, libraries):
    home = launcher4(tmp_path, layout=layout)
    settings = tmp_path / "Local/LongshotLauncher" if layout == "installed" else home.data / "launcher"
    settings.mkdir(parents=True, exist_ok=True)
    (home.data / "launcher-settings.json").rename(settings / "launcher-settings.json")
    player = json.loads((home.player / "profile.json").read_text())
    del player["version"]  # These cases must use the authoritative library's default.
    write_json(home.player / "profile.json", player)
    old = home.data / "versions/old-choice"
    put(old / home.exe.name)
    if libraries != "old-unbuilt":
        put(old / "builds/default" / ("longshot-game" + home.exe.suffix))
        put(old / "builds/default/longshot_version.txt", b"version=v4.0.2\n")
    if libraries != "legacy-only":
        write_json(settings / "library.json", {"format": 1, "default": "stable4"})
    if libraries == "modern-only":
        (home.data / "library.json").unlink()
    else:
        write_json(home.data / "library.json", {"format": 1, "default": old.name})
    expected = old if libraries == "legacy-only" else home.version
    before = files(tmp_path)
    for chosen in (home.launcher, home.data, settings):
        info = detect(chosen)
        assert not info.reason and info.supports_mods, info
        assert (info.folder, info.version_id, info.player_profile, info.launcher) == (
            expected,
            expected.name,
            home.player,
            home.data,
        )
    assert files(tmp_path) == before


@pytest.mark.parametrize("key,nested", [("dataFolder", False), ("portableHome", True)])
def test_settings_root_library_resolves_versions_and_profiles_in_named_data_home(tmp_path, key, nested):
    stale = launcher4(tmp_path / "stale", layout="installed")
    live = launcher4(tmp_path / "live", layout="portable")
    settings = tmp_path / "stale/Local/LongshotLauncher"
    target = live.data.parent if nested else live.data
    write_json(settings / "launcher-settings.json", {key: str(target), "currentProfile": "chosen"})
    write_json(settings / "library.json", {"format": 1, "default": "stable4"})
    (live.data / "library.json").unlink()  # The data home no longer needs its own registry.
    (live.data / "launcher-settings.json").unlink()
    before = files(tmp_path)
    for chosen in (stale.launcher, settings):
        info = detect(chosen)
        assert info.supports_mods and not info.reason, info
        assert (info.folder, info.launcher, info.player_profile) == (live.version, live.data, live.player)
    assert files(tmp_path) == before


@pytest.mark.parametrize("bad", ["../escape", r"..\escape", "C:escape", "/absolute", ".", "..", "", 17])
def test_profile_version_refuses_unusable_ids_without_printing_profile_contents(home4, bad):
    player = json.loads((home4.player / "profile.json").read_text())
    player["version"] = bad
    write_json(home4.player / "profile.json", player)
    before = files(home4.launcher)
    info = detect(home4.launcher)
    assert not info.supports_mods and "no usable profile version" in info.reason
    assert "synthetic-receipt" not in info.reason and "own-game.nup" not in info.reason
    assert files(home4.launcher) == before


def test_profile_read_error_refuses_without_replacing_or_disclosing_it(home4, monkeypatch):
    path = home4.player / "profile.json"
    read_text = Path.read_text

    def unreadable(self, *args, **kwargs):
        if self == path:
            raise PermissionError("synthetic access denial")
        return read_text(self, *args, **kwargs)

    before = files(home4.launcher)
    monkeypatch.setattr(Path, "read_text", unreadable)
    info = detect(home4.launcher)
    assert not info.supports_mods and str(path) in info.reason and "backup" in info.reason
    assert "synthetic-receipt" not in info.reason and "own-game.nup" not in info.reason
    assert files(home4.launcher) == before


def test_installed_data_and_settings_folder_use_current_profile_from_launcher_settings(tmp_path):
    home = launcher4(tmp_path, layout="installed")
    settings = tmp_path / "Local/LongshotLauncher"
    settings.mkdir()
    (home.data / "launcher-settings.json").rename(settings / "launcher-settings.json")
    for chosen in (home.launcher, home.data, settings):
        info = detect(chosen)
        assert not info.reason, info
        assert info.exe == home.exe and info.player_profile == home.player


def test_profile_source_alias_is_read_only_and_its_real_folder_is_protected(home4, tmp_path):
    alias = home4.player
    external = tmp_path / "external-player-profile"
    alias.rename(external)
    alias.symlink_to(external, target_is_directory=True)
    info = detect(home4.launcher)
    assert info.player_profile == external
    with pytest.raises(ValueError, match="protected"):
        output_path(str(external / "bad-output"), tmp_path / "dump", home4.launcher)
    with pytest.raises(PackError, match="outside"):
        runtime.launch_plan(external, home4.launcher)


@pytest.mark.parametrize("missing", ["frontend", "game", "version", "profile", "library-default"])
def test_launcher2_missing_build_or_profile_is_actionable_not_legacy_fallback(home4, missing):
    paths = {
        "frontend": home4.exe,
        "game": home4.build / ("longshot-game" + home4.exe.suffix),
        "version": home4.build / "longshot_version.txt",
        "profile": home4.player / "profile.json",
    }
    # An old default remains present: a fetched-but-unbuilt new default must not silently play the old one.
    put(home4.data / "builds/v3/bin/longshot.exe", b"HOS_MODS\0")
    if missing == "library-default":
        write_json(home4.data / "library.json", {"format": 1, "default": "../escape"})
        player = json.loads((home4.player / "profile.json").read_text())
        del player["version"]  # Exercise the default only when this profile actually uses it.
        write_json(home4.player / "profile.json", player)
    else:
        paths[missing].unlink()
    result = detect(home4.launcher)
    assert not result.supports_mods and result.reason
    if missing == "frontend":
        assert "Build the game in the Longshot Launcher" in result.reason
    elif missing in ("game", "version"):
        assert "make a profile with no mods" in result.reason
    elif missing == "profile":
        assert "current profile" in result.reason
    else:
        assert "default version" in result.reason


@pytest.mark.parametrize("bad", [[], {"v": 2, "game": "copy.nup"}, {"v": 1}])
def test_launcher2_unreadable_current_profile_refuses(home4, bad):
    write_json(home4.player / "profile.json", bad)
    assert detect(home4.launcher).reason


def test_mixed_home_prefers_four_but_explicit_three_build_stays_pinned(home4):
    old = home4.data / "builds/v3"
    exe = put(old / "bin/longshot.exe", b"HOS_MODS\0")
    put(old / "longshot_version.txt", b"version=v3.2.0\n")
    write_json(home4.data / "builds.json", {"builds": [{"folder": str(old), "default": True}]})
    assert detect(home4.launcher).exe == home4.exe
    assert detect(old).exe == exe
    assert detect(old).start_form == "legacy"


def test_profile_plan_dry_run_and_boundaries(home4, seed, tmp_path, monkeypatch, capsys):
    write_json(seed / "folders.json", {"romfs": str(tmp_path / "dump"), "game": str(home4.launcher)})
    monkeypatch.setattr(runtime, "check_version", lambda _: None)
    before = files(tmp_path)
    assert runtime.main(["play", "--root", str(seed), "--dry-run"]) == 0
    plan = json.loads(capsys.readouterr().out)
    assert plan["command"] == [str(home4.exe), "play", "--profile", str(seed / "profile"), "--output", "user"]
    assert plan["cwd"] == str(home4.version)
    assert plan["user"] == str(seed / "profile/saves")
    assert plan["log"] == str(home4.build / "diagnostics/logs/longshot_log.txt")
    assert "HOS_MODS" not in plan["environment"]
    assert plan["info_command"] == [str(home4.exe), "info", "--profile", str(seed / "profile"), "--output", "json"]
    assert files(tmp_path) == before
    for protected in (home4.launcher, home4.data, home4.version):
        with pytest.raises(ValueError, match="protected"):
            output_path(str(protected / "new-seed"), tmp_path / "dump", home4.launcher)
    with pytest.raises(PackError, match="outside"):
        runtime.launch_plan(home4.version, home4.launcher)


def test_profile_creates_one_seed_with_system_switches_and_no_ordinary_progress(home4, seed):
    before = files(home4.launcher)
    plan = runtime.launch_plan(seed, home4.launcher)
    result = runtime.prepare_profile(plan)
    profile = seed / "profile"
    record = json.loads((profile / "profile.json").read_text())
    player = json.loads((home4.player / "profile.json").read_text())
    created_keys = (
        "v",
        "color",
        "game",
        "language",
        "licenses",
        "upscalers",
        "version",
        "streamline",
        "prepare_shaders",
    )
    assert {key: record[key] for key in created_keys} == {key: player[key] for key in created_keys}
    assert record["mods"] == [
        {"id": "system/discord", "on": False},
        {"id": "system/menu", "on": True},
        {"id": "local/seed", "path": "mods/seed", "on": True},
    ]
    assert record["mods_recorded"] == 1
    assert not ({"start_slot", "last_played", "unknown_player_key"} & record.keys())
    assert (profile / "longshot_env.txt").read_bytes() == b""
    assert tree_digest(profile / "mods/seed/romfs") == tree_digest(seed / "seed/romfs")
    assert not list((profile / "saves").rglob("slot_*"))
    assert (profile / "saves/save/account/account.sav").read_bytes() == b"ordinary account.sav"
    assert (profile / "settings/settings.toml").read_bytes() == (home4.player / "settings/settings.toml").read_bytes()
    assert result["copied"] == ["option.sav", "account.sav", "settings"]
    assert files(home4.launcher) == before
    assert runtime.launch_plan(seed, home4.launcher)["command"] == plan["command"]


def test_profile_repeated_play_refreshes_only_build_keys_and_preserves_seed_state(home4, seed):
    plan = runtime.launch_plan(seed, home4.launcher)
    runtime.prepare_profile(plan)
    profile = seed / "profile"
    record = json.loads((profile / "profile.json").read_text())
    record.update(
        {"custom": {"retained": True}, "color": "#654321", "start_slot": "slot_12", "last_played": "game owns this"}
    )
    record["mods"][0]["on"] = True
    write_json(profile / "profile.json", record)
    put(profile / "saves/save/account/slot_12/progress.sav", b"seed progress")
    put(profile / "settings/settings.toml", b"seed settings")
    player = json.loads((home4.player / "profile.json").read_text())
    player.update({"game": "relative.nup", "language": "fr", "color": "#abcdef", "version": "changed"})
    del player["streamline"]
    del player["v"]
    del player["prepare_shaders"]
    write_json(home4.player / "profile.json", player)
    put(home4.player / "settings/settings.toml", b"must not recopy")
    put(home4.player / "saves/save/account/account.sav", b"must not recopy account")
    before = files(profile)
    assert runtime.prepare_profile(plan)["copied"] == []
    refreshed = json.loads((profile / "profile.json").read_text())
    assert refreshed["game"] == str(home4.player / "relative.nup")
    assert refreshed["language"] == "fr" and refreshed["version"] == plan["version_id"]
    assert "streamline" not in refreshed and "prepare_shaders" not in refreshed
    build_keys = {"game", "language", "licenses", "upscalers", "version", "streamline", "prepare_shaders"}
    assert refreshed["color"] == "#654321"
    assert {k: v for k, v in refreshed.items() if k not in build_keys} == {
        k: v for k, v in record.items() if k not in build_keys
    }
    assert {k: v for k, v in files(profile).items() if k != "profile.json"} == {
        k: v for k, v in before.items() if k != "profile.json"
    }
    unchanged = files(profile)
    runtime.prepare_profile(plan)
    assert files(profile) == unchanged


def test_profile_migrates_only_own_legacy_seed_saves_once(home4, seed):
    put(seed / "user/save/seed-id/slot_03/progress.sav", b"own earlier seed save")
    put(seed / "user/save/seed-id/slot_03/caption.sav", b"own caption")
    put(seed / "user/save/seed-id/account.sav", b"own account")
    put(seed / "user/save-work/seed-id/slot_04/progress.sav", b"unfinished, do not copy")
    before = files(seed / "user")
    plan = runtime.launch_plan(seed, home4.launcher)
    assert "seed saves" in runtime.prepare_profile(plan)["copied"]
    assert files(seed / "user") == before
    assert (seed / "profile/saves/save/seed-id/slot_03/progress.sav").read_bytes() == b"own earlier seed save"
    assert not (seed / "profile/saves/save-work").exists()
    assert not (seed / "profile/saves/save/account").exists()
    put(seed / "user/save/seed-id/slot_03/progress.sav", b"later legacy edit not migrated")
    runtime.prepare_profile(plan)
    assert (seed / "profile/saves/save/seed-id/slot_03/progress.sav").read_bytes() == b"own earlier seed save"


def test_profile_account_alone_stops_empty_profile_and_option_is_optional(home4, seed):
    (home4.player / "saves/save/account/option.sav").unlink()
    result = runtime.prepare_profile(runtime.launch_plan(seed, home4.launcher))
    assert result["missing"] == ["option.sav"]
    assert result["copied"] == ["account.sav", "settings"]
    assert (seed / "profile/saves/save/account/account.sav").is_file()
    assert not list((seed / "profile/saves").rglob("progress.sav"))


@pytest.mark.parametrize("missing", [("account.sav",), ("account.sav", "option.sav")])
def test_profile_without_account_still_creates_save_directory_without_ordinary_progress(home4, seed, missing):
    for name in missing:
        (home4.player / "saves/save/account" / name).unlink()
    before = files(home4.launcher)
    result = runtime.prepare_profile(runtime.launch_plan(seed, home4.launcher))
    assert set(result["missing"]) == set(missing)
    assert (seed / "profile/saves/save").is_dir()
    assert not list((seed / "profile/saves").rglob("progress.sav"))
    assert not list(seed.glob(".profile-*"))
    assert files(home4.launcher) == before


@pytest.mark.parametrize(
    "damage",
    [
        "content",
        "extra-file",
        "missing-file",
        "disabled",
        "wrong-path",
        "other-mod",
        "duplicate",
        "unreadable",
        "incomplete",
        "manifest",
        "exefs",
    ],
)
def test_profile_damage_refuses_every_play_without_repair(home4, seed, damage):
    plan = runtime.launch_plan(seed, home4.launcher)
    runtime.prepare_profile(plan)
    profile = seed / "profile"
    record = json.loads((profile / "profile.json").read_text())
    resource = profile / "mods/seed/romfs/Banc/Invented.byml.zs"
    if damage == "content":
        resource.write_bytes(b"tampered")
    elif damage == "extra-file":
        put(resource.parent / "extra", b"extra")
    elif damage == "missing-file":
        resource.unlink()
    elif damage == "manifest":
        put(profile / "mods/seed/mod.toml", b'id = "local/other"\n')
    elif damage == "exefs":
        put(profile / "mods/seed/exefs/fake.ips", b"not an actual patch")
    elif damage == "disabled":
        record["mods"][-1]["on"] = False
    elif damage == "wrong-path":
        record["mods"][-1]["path"] = "mods/not-seed"
    elif damage == "other-mod":
        record["mods"].append({"id": "local/other", "on": True})
    elif damage == "duplicate":
        record["mods"].append(record["mods"][-1].copy())
    elif damage == "unreadable":
        record["mods"] = "not a list"
    if damage == "incomplete":
        (profile / "profile.json").unlink()
    else:
        write_json(profile / "profile.json", record)
    before = files(seed)
    with pytest.raises(PackError):
        runtime.launch_plan(seed, home4.launcher)
    with pytest.raises(PackError):
        runtime.prepare_profile(plan)
    assert files(seed) == before


@pytest.mark.parametrize("link", ["profile", "romfs", "settings", "save"])
def test_profile_links_cannot_write_player_files(home4, seed, tmp_path, link):
    plan = runtime.launch_plan(seed, home4.launcher)
    if link == "profile":
        (seed / "profile").symlink_to(home4.player, target_is_directory=True)
    elif link == "romfs":
        original = seed / "seed/romfs"
        original.rename(tmp_path / "original-romfs")
        original.symlink_to(tmp_path / "original-romfs", target_is_directory=True)
    elif link == "settings":
        (home4.player / "settings/settings.toml").rename(tmp_path / "settings.toml")
        (home4.player / "settings/settings.toml").symlink_to(tmp_path / "settings.toml")
    else:
        put(seed / "user/save/seed-id/slot_03/progress.sav", b"own")
        (seed / "user/save/seed-id/elsewhere").symlink_to(home4.player, target_is_directory=True)
    before = files(home4.launcher)
    with pytest.raises(PackError, match="link"):
        runtime.prepare_profile(plan)
    assert files(home4.launcher) == before


def test_seed_changed_between_plan_and_prepare_is_refused(home4, seed):
    plan = runtime.launch_plan(seed, home4.launcher)
    (seed / "seed/play-note.md").write_bytes(b"changed")
    with pytest.raises(PackError, match="changed after"):
        runtime.prepare_profile(plan)
    assert not (seed / "profile").exists()


def info_result(up_to_date=True, code=0, *, nested=True):
    body = {"build": {"up_to_date": up_to_date}}
    return SimpleNamespace(returncode=code, stdout=json.dumps({"info": body} if nested else body), stderr="")


@pytest.mark.parametrize("up_to_date,code", [(False, 0), (None, 0), ("true", 0), (1, 0), (True, 1)])
def test_preflight_refuses_stale_missing_or_failed_builds_without_start(home4, seed, monkeypatch, up_to_date, code):
    plan = runtime.launch_plan(seed, home4.launcher)
    monkeypatch.setattr(runtime.subprocess, "Popen", lambda *a, **k: pytest.fail("must not start"))
    with pytest.raises(PackError, match="make a profile with no mods") as refusal:
        runtime.start_game(plan, process_lister=lambda: [], runner=lambda *a, **k: info_result(up_to_date, code))
    assert not Path(plan["log"]).exists()
    assert "press Play once, close the game" in str(refusal.value)
    assert "keep that profile selected, then check again" in str(refusal.value)


@pytest.mark.parametrize("output", ["", "not-json", "[]", '{"info":null}', '{"build":{}}'])
def test_preflight_without_valid_true_result_refuses(home4, seed, monkeypatch, output):
    plan = runtime.launch_plan(seed, home4.launcher)
    monkeypatch.setattr(runtime.subprocess, "Popen", lambda *a, **k: pytest.fail("must not start"))
    with pytest.raises(PackError, match="make a profile with no mods"):
        runtime.start_game(
            plan, process_lister=lambda: [], runner=lambda *a, **k: SimpleNamespace(returncode=0, stdout=output)
        )


@pytest.mark.parametrize("error", [OSError("cannot execute"), subprocess.TimeoutExpired("synthetic", 30)])
def test_preflight_execution_failure_is_actionable(home4, seed, monkeypatch, error):
    def failed(*a, **k):
        raise error

    monkeypatch.setattr(runtime.subprocess, "Popen", lambda *a, **k: pytest.fail("must not start"))
    with pytest.raises(PackError, match="Could not check the Longshot build"):
        runtime.start_game(runtime.launch_plan(seed, home4.launcher), process_lister=lambda: [], runner=failed)


@pytest.mark.parametrize("nested", [True, False])
def test_checked_start_preserves_sandbox_and_player_environment_but_removes_named_overrides(
    home4, seed, monkeypatch, nested
):
    plan = runtime.launch_plan(seed, home4.launcher)
    log = put(Path(plan["log"]), b"existing shared log, never truncate")
    # Independent routing contract, not the implementation's removal constant.
    blocked = {
        "HOS_FS_OVERLAY",
        "HOS_ENV_FILE",
        "HOS_MODS",
        "HOS_HEADLESS",
        "LONGSHOT_PROFILE",
        "LONGSHOT_PROFILE_DIR",
        "LONGSHOT_DEV_MODS",
        "LONGSHOT_SAFE_START",
        "LONGSHOT_GAME_MODULE",
        "LONGSHOT_MOD_STORE",
        "LONGSHOT_BUILDER_CHANNEL",
        "LONGSHOT_BUILDS_DIR",
        "LONGSHOT_BUILDER_EXE",
        "LONGSHOT_ROOT",
    }
    for name in blocked:
        monkeypatch.setenv(name, "inherited routing override")
    preserved = {
        "HOS_SANDBOX": "1",
        "SDL_GAMECONTROLLERCONFIG": "player controller mapping",
        "HOS_AUDIO": "1",
        "HOS_FULLSCREEN": "0",
        "HOS_MOUSE_INVERT_X": "1",
        "LONGSHOT_JOBS": "2",
        "LONGSHOT_CACHE": "player cache",
        "LONGSHOT_SET": "system/graphics:fullscreen=false",
        "RX_VK_FSR4_STANDIN": "0",
        "RX_VK_MENU_SCRIPT": "player override not in the routing contract",
        "HOS_FUTURE_PLAYER_OPTION": "kept",
        "LONGSHOT_FUTURE_PLAYER_OPTION": "kept",
    }
    for name, value in preserved.items():
        monkeypatch.setenv(name, value)
    parent = dict(os.environ)
    checked, started, events = [], [], []

    def runner(command, **kwargs):
        events.append("info")
        checked.append((command, kwargs))
        return info_result(nested=nested)

    def popen(command, **kwargs):
        events.append("start")
        started.append((command, kwargs))
        return "synthetic frontend"

    def processes():
        events.append("processes")
        return []

    monkeypatch.setattr(runtime.subprocess, "Popen", popen)
    process, _ = runtime.start_game(plan, process_lister=processes, runner=runner)
    assert process == "synthetic frontend"
    assert checked[0][0] == plan["info_command"] and started[0][0] == plan["command"]
    assert len(checked) == len(started) == 1
    assert events == ["processes", "processes", "info", "start"]
    expected = {key: value for key, value in parent.items() if key.upper() not in blocked}
    for _, kwargs in (*checked, *started):
        assert kwargs["cwd"] == str(home4.version)
        assert kwargs["env"] == expected
        assert not {key.upper() for key in kwargs["env"]} & blocked
        assert all(kwargs["env"][key] == value for key, value in preserved.items())
    assert "stderr" not in started[0][1]
    assert log.read_bytes() == b"existing shared log, never truncate"
    assert dict(os.environ) == parent


@pytest.mark.parametrize("running", ["longshot-game.exe", "Longshot.exe", "Longshot", "longshot-game"])
def test_profile_running_game_or_frontend_refuses_before_writes(home4, seed, monkeypatch, running):
    plan = runtime.launch_plan(seed, home4.launcher)
    before = files(seed)
    monkeypatch.setattr(runtime.subprocess, "Popen", lambda *a, **k: pytest.fail("must not start"))
    with pytest.raises(PackError, match="already running"):
        runtime.start_game(plan, process_lister=lambda: [running], runner=lambda *a, **k: pytest.fail("no info"))
    assert files(seed) == before


def test_open_launcher_window_does_not_block_play(home4, seed, monkeypatch):
    monkeypatch.setattr(runtime.subprocess, "Popen", lambda *a, **k: "synthetic frontend")
    process, _ = runtime.start_game(
        runtime.launch_plan(seed, home4.launcher),
        process_lister=lambda: ["LongshotLauncher.exe"],
        runner=lambda *a, **k: info_result(),
    )
    assert process == "synthetic frontend"


def test_profile_upgrade_refuses_legacy_start_without_deleting_either_save_tree(home4, seed, tmp_path):
    put(seed / "user/save/seed-id/slot_03/progress.sav", b"earlier seed save")
    runtime.prepare_profile(runtime.launch_plan(seed, home4.launcher))
    old = tmp_path / "legacy"
    put(old / "bin/longshot.exe", b"HOS_MODS\0")
    before = files(seed)
    with pytest.raises(PackError, match="moved to Longshot 4.*delete.*profile.*earlier saves in user are unchanged"):
        runtime.launch_plan(seed, old)
    assert files(seed) == before


def test_game_appearing_during_profile_preparation_refuses_before_info(home4, seed, monkeypatch):
    calls = iter([[], ["longshot-game.exe"]])
    monkeypatch.setattr(runtime.subprocess, "Popen", lambda *a, **k: pytest.fail("must not start"))
    with pytest.raises(PackError, match="already running"):
        runtime.start_game(
            runtime.launch_plan(seed, home4.launcher),
            process_lister=lambda: next(calls),
            runner=lambda *a, **k: pytest.fail("running-game refusal must precede info"),
        )


@pytest.mark.parametrize("game,program", [("Hookshot", "hookshot"), ("Longshot", "longshot")])
def test_legacy_full_plan_matches_037_contract_without_profile_changes(tmp_path, seed, game, program):
    folder = tmp_path / "legacy"
    exe = put(folder / f"bin/{program}.exe", b"HOS_MODS\0")
    put(folder / f"{program}_version.txt", b"version=v3.2.0\n")
    expected = {
        "game": game,
        "version": "v3.2.0",
        "command": [str(exe), "--user", str(seed / "user")],
        "cwd": str(folder),
        "environment": {f"{program.upper()}_NO_UPDATE_CHECK": "1", "HOS_MODS": str(seed)},
        "unset_environment": ["HOS_FS_OVERLAY"],
        "mod": str(seed / "seed"),
        "user": str(seed / "user"),
        "player_user": str(folder / "user"),
        "player_options": str(folder / "longshot_options.ini") if program == "longshot" else None,
        "log": str(seed / f"{program}_log.txt"),
    }
    plan = runtime.launch_plan(seed, folder)
    # Display metadata is additive; the legacy executable, environment and save contract remains exact.
    assert {key: plan[key] for key in expected} == expected
    assert not (seed / "profile").exists()


@pytest.mark.parametrize(
    "status,words",
    [(123, "already playing or building"), (121, "could not build or start"), (120, "has no game copy"), (9, "exit 9")],
)
def test_frontend_status_message_mapping(status, words):
    assert words in runtime.profile_exit_refusal(status)
    assert runtime.profile_exit_refusal(None) is None
    assert runtime.profile_exit_refusal(0) is None


def test_failed_running_program_check_refuses_before_profile_writes(home4, seed):
    plan = runtime.launch_plan(seed, home4.launcher)
    before = files(seed)

    def failed():
        raise PackError(runtime.NOT_CHECKED)

    with pytest.raises(PackError, match="could not check running programs"):
        runtime.start_game(plan, process_lister=failed, runner=lambda *a, **k: pytest.fail("no frontend"))
    assert files(seed) == before


def test_refresh_ignores_abandoned_temporary_files(home4, seed):
    plan = runtime.launch_plan(seed, home4.launcher)
    runtime.prepare_profile(plan)
    profile = seed / "profile"
    old_fixed = put(profile / "profile.json.new", b"{unfinished old refresh")
    old_unique = put(profile / ".clawshot-profile-interrupted.tmp", b"{unfinished new refresh")
    player = json.loads((home4.player / "profile.json").read_text())
    player["language"] = "fr"
    write_json(home4.player / "profile.json", player)
    runtime.prepare_profile(plan)
    assert json.loads((profile / "profile.json").read_text())["language"] == "fr"
    assert old_fixed.read_bytes() == b"{unfinished old refresh"
    assert old_unique.read_bytes() == b"{unfinished new refresh"
    assert sorted(p.name for p in profile.glob(".clawshot-profile-*.tmp")) == [old_unique.name]


@pytest.mark.parametrize("failure", ["write", "replace"])
def test_failed_refresh_keeps_live_profile_and_cleans_its_own_temporary_file(home4, seed, monkeypatch, failure):
    plan = runtime.launch_plan(seed, home4.launcher)
    runtime.prepare_profile(plan)
    profile = seed / "profile"
    player = json.loads((home4.player / "profile.json").read_text())
    player["language"] = "fr"
    write_json(home4.player / "profile.json", player)
    before = files(profile)

    def write_failed(record, stream, **kwargs):
        stream.write("{partial")
        raise OSError("synthetic disk full")

    def replace_failed(*args, **kwargs):
        raise OSError("synthetic replace failure")

    with monkeypatch.context() as failed:
        if failure == "write":
            failed.setattr(runtime.json, "dump", write_failed)
        else:
            failed.setattr(runtime.os, "replace", replace_failed)
        with pytest.raises(OSError, match="synthetic"):
            runtime.prepare_profile(plan)
    assert files(profile) == before
    assert not list(profile.glob(".clawshot-profile-*.tmp"))
    runtime.prepare_profile(plan)
    assert json.loads((profile / "profile.json").read_text())["language"] == "fr"


@pytest.mark.parametrize("where", ["source", "seed"])
@pytest.mark.parametrize("broken", [b"{bad JSON", b"\xff"])
def test_malformed_profile_json_names_file_and_recovery_without_overwriting(home4, seed, where, broken):
    plan = runtime.launch_plan(seed, home4.launcher)
    if where == "seed":
        runtime.prepare_profile(plan)
    path = (home4.player if where == "source" else seed / "profile") / "profile.json"
    path.write_bytes(broken)
    before = files(seed), files(home4.launcher)
    with pytest.raises(PackError) as error:
        runtime.launch_plan(seed, home4.launcher)
    assert str(path) in str(error.value) and "backup" in str(error.value)
    assert "Expecting" not in str(error.value)
    with pytest.raises(PackError) as prepared:
        runtime.prepare_profile(plan)
    assert str(path) in str(prepared.value) and "backup" in str(prepared.value)
    assert (files(seed), files(home4.launcher)) == before


def test_simulated_linux_frontend_uses_native_binary_and_no_windows_creation_flags(tmp_path, seed, monkeypatch):
    monkeypatch.setattr(runtime.sys, "platform", "linux")
    home = launcher4(tmp_path)
    assert home.exe.name == "Longshot" and home.exe.suffix == ""
    plan = runtime.launch_plan(seed, home.launcher)
    calls = []

    def start(command, **kwargs):
        calls.append((command, kwargs))
        return "linux frontend"

    monkeypatch.setattr(runtime.subprocess, "Popen", start)
    process, _ = runtime.start_game(plan, process_lister=lambda: [], runner=lambda *a, **k: info_result())
    assert process == "linux frontend"
    assert calls[0][0] == [str(home.exe), "play", "--profile", str(seed / "profile"), "--output", "user"]
    assert calls[0][1]["creationflags"] == 0


def test_migrated_marks_and_skips_are_copied_once_without_sharing_the_legacy_namespace(home4, seed, tmp_path):
    put(seed / "user/save/seed-id/slot_03/progress.sav", b"own earlier seed save")
    plan = runtime.launch_plan(seed, home4.launcher)
    identity = plan["seed_sha256"]
    store = MarkStore(tmp_path / "prefs/tracker-marks.json")
    source, target = seed / "user/save/seed-id", seed / "profile/saves/save/seed-id"
    store.set(identity, str(source), "Shop", True)
    store.set(identity, str(source), "Chest", True, table=SKIPS)
    before_source = files(seed / "user")
    result = runtime.prepare_profile(plan, marks_store=store)
    assert "manual marks and skips" in result["copied"]
    assert store.marks(identity, str(target)) == {"Shop"}
    assert store.marks(identity, str(target), table=SKIPS) == {"Chest"}
    store.set(identity, str(target), "Shop", False)
    store.set(identity, str(target), "Chest", False, table=SKIPS)
    runtime.prepare_profile(plan, marks_store=store)
    again = MarkStore(store.path)
    assert again.marks(identity, str(source)) == {"Shop"}
    assert again.marks(identity, str(source), table=SKIPS) == {"Chest"}
    assert again.marks(identity, str(target)) == again.marks(identity, str(target), table=SKIPS) == set()
    assert files(seed / "user") == before_source


def test_failed_marks_copy_does_not_publish_profile_or_change_legacy_state(home4, seed, tmp_path, monkeypatch):
    put(seed / "user/save/seed-id/slot_03/progress.sav", b"own earlier seed save")
    plan = runtime.launch_plan(seed, home4.launcher)
    store = MarkStore(tmp_path / "prefs/tracker-marks.json")
    store.set(plan["seed_sha256"], str(seed / "user/save/seed-id"), "Shop", True)
    before = store.path.read_bytes(), files(seed / "user")

    def failed(*args):
        raise OSError("synthetic preference write failure")

    monkeypatch.setattr(store, "_write", failed)
    with pytest.raises(PackError, match="Cannot copy this seed's manual tracker marks"):
        runtime.prepare_profile(plan, marks_store=store)
    assert not (seed / "profile").exists()
    assert not list(seed.glob(".profile-*"))
    assert (store.path.read_bytes(), files(seed / "user")) == before


@pytest.mark.parametrize("filename", ["library.json", "launcher-settings.json"])
@pytest.mark.parametrize("broken", [b"{bad JSON", b"\xff"])
def test_malformed_launcher_records_name_file_and_recovery_without_changes(home4, seed, filename, broken):
    path = home4.data / filename
    path.write_bytes(broken)
    before = files(home4.launcher), files(seed)
    info = detect(home4.launcher)
    with pytest.raises(PackError, match="backup"):
        runtime.launch_plan(seed, home4.launcher)
    assert str(path) in info.reason and "backup" in info.reason
    assert (files(home4.launcher), files(seed)) == before
