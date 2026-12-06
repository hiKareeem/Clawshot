"""Launcher 2 profiles: synthetic files and injected runners only, never real programs."""

import json
import os
import subprocess
from pathlib import Path
from types import SimpleNamespace

import pytest

from clawshot.app.paths import detect_game, output_path
from clawshot.pack import PackError, runtime, tree_digest
from clawshot.pack.hookshot import detect, game_folders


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


def launcher4(tmp_path, *, layout="observed", suffix=".exe"):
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
def home4(tmp_path):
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
def test_launcher2_detects_program_or_data_read_only_without_hos_mods(tmp_path, layout, suffix):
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
        "game": home4.build / "longshot-game.exe",
        "version": home4.build / "longshot_version.txt",
        "profile": home4.player / "profile.json",
    }
    # An old default remains present: a fetched-but-unbuilt new default must not silently play the old one.
    put(home4.data / "builds/v3/bin/longshot.exe", b"HOS_MODS\0")
    if missing == "library-default":
        write_json(home4.data / "library.json", {"format": 1, "default": "../escape"})
    else:
        paths[missing].unlink()
    result = detect(home4.launcher)
    assert not result.supports_mods and result.reason
    if missing in ("frontend", "game", "version"):
        assert "Build the game in the Longshot Launcher" in result.reason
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
    assert {key: record[key] for key in runtime.PROFILE_KEYS} == {key: player[key] for key in runtime.PROFILE_KEYS}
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
    record.update({"custom": {"retained": True}, "start_slot": "slot_12", "last_played": "game owns this"})
    record["mods"][0]["on"] = True
    write_json(profile / "profile.json", record)
    put(profile / "saves/save/account/slot_12/progress.sav", b"seed progress")
    put(profile / "settings/settings.toml", b"seed settings")
    player = json.loads((home4.player / "profile.json").read_text())
    player.update({"game": "relative.nup", "language": "fr", "color": "#abcdef", "version": "changed"})
    del player["streamline"]
    del player["prepare_shaders"]
    write_json(home4.player / "profile.json", player)
    put(home4.player / "settings/settings.toml", b"must not recopy")
    put(home4.player / "saves/save/account/account.sav", b"must not recopy account")
    before = files(profile)
    assert runtime.prepare_profile(plan)["copied"] == []
    refreshed = json.loads((profile / "profile.json").read_text())
    assert refreshed["game"] == str(home4.player / "relative.nup")
    assert refreshed["language"] == "fr" and refreshed["version"] == "changed"
    assert "streamline" not in refreshed and "prepare_shaders" not in refreshed
    assert {k: v for k, v in refreshed.items() if k not in runtime.PROFILE_KEYS} == {
        k: v for k, v in record.items() if k not in runtime.PROFILE_KEYS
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
    with pytest.raises(PackError, match="Open the Longshot Launcher and build"):
        runtime.start_game(plan, process_lister=lambda: [], runner=lambda *a, **k: info_result(up_to_date, code))
    assert not Path(plan["log"]).exists()


@pytest.mark.parametrize("output", ["", "not-json", "[]", '{"info":null}', '{"build":{}}'])
def test_preflight_without_valid_true_result_refuses(home4, seed, monkeypatch, output):
    plan = runtime.launch_plan(seed, home4.launcher)
    monkeypatch.setattr(runtime.subprocess, "Popen", lambda *a, **k: pytest.fail("must not start"))
    with pytest.raises(PackError, match="will not rebuild"):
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
def test_checked_start_scrubs_inherited_switches_preserves_shared_log_and_uses_frontend(
    home4, seed, monkeypatch, nested
):
    plan = runtime.launch_plan(seed, home4.launcher)
    log = put(Path(plan["log"]), b"existing shared log, never truncate")
    bad_names = [
        "HOS_FS_OVERLAY",
        "HOS_ENV_FILE",
        "LONGSHOT_PROFILE",
        "LONGSHOT_DEV_MODS",
        "HOS_HEADLESS",
        "HOS_MODS",
        "LONGSHOT_GAME_MODULE",
        "LONGSHOT_BUILDS_DIR",
        "RX_VK_MENU_SCRIPT",
        "hos_audio",
    ]
    for name in bad_names:
        monkeypatch.setenv(name, "inherited test override")
    monkeypatch.setenv("CLAWSHOT_SYNTHETIC_KEEP", "kept")
    monkeypatch.setenv("SDL_GAMECONTROLLERCONFIG", "player controller mapping")
    monkeypatch.setenv("RX_VK_FSR4_STANDIN", "0")
    checked, started = [], []

    def runner(command, **kwargs):
        checked.append((command, kwargs))
        return info_result(nested=nested)

    def popen(command, **kwargs):
        started.append((command, kwargs))
        return "synthetic frontend"

    monkeypatch.setattr(runtime.subprocess, "Popen", popen)
    process, _ = runtime.start_game(plan, process_lister=lambda: [], runner=runner)
    assert process == "synthetic frontend"
    assert checked[0][0] == plan["info_command"] and started[0][0] == plan["command"]
    assert len(checked) == len(started) == 1
    for _, kwargs in (*checked, *started):
        assert kwargs["cwd"] == str(home4.version)
        assert not set(bad_names) & kwargs["env"].keys()
        assert kwargs["env"]["CLAWSHOT_SYNTHETIC_KEEP"] == "kept"
        assert kwargs["env"]["SDL_GAMECONTROLLERCONFIG"] == "player controller mapping"
        assert kwargs["env"]["RX_VK_FSR4_STANDIN"] == "0"
    assert "stderr" not in started[0][1]
    assert log.read_bytes() == b"existing shared log, never truncate"
    assert all(os.environ[name] == "inherited test override" for name in bad_names)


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


def test_game_appearing_during_info_preflight_refuses_start(home4, seed, monkeypatch):
    calls = iter([[], ["longshot-game.exe"]])
    monkeypatch.setattr(runtime.subprocess, "Popen", lambda *a, **k: pytest.fail("must not start"))
    with pytest.raises(PackError, match="already running"):
        runtime.start_game(
            runtime.launch_plan(seed, home4.launcher),
            process_lister=lambda: next(calls),
            runner=lambda *a, **k: info_result(),
        )


@pytest.mark.parametrize("game,program", [("Hookshot", "hookshot"), ("Longshot", "longshot")])
def test_legacy_full_plan_matches_037_contract_without_profile_changes(tmp_path, seed, game, program):
    folder = tmp_path / "legacy"
    exe = put(folder / f"bin/{program}.exe", b"HOS_MODS\0")
    put(folder / f"{program}_version.txt", b"version=v3.2.0\n")
    assert runtime.launch_plan(seed, folder) == {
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


@pytest.mark.parametrize(
    "status,words",
    [(123, "already playing or building"), (121, "could not build or start"), (120, "has no game copy"), (9, "exit 9")],
)
def test_frontend_exit_status_words(status, words):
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
