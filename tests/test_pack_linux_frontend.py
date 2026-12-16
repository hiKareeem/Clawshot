"""The reported Linux Launcher 2 layout, recreated from synthetic metadata and stand-in files."""

from types import SimpleNamespace

import pytest
from test_pack_longshot4 import files, put, write_json
from test_pack_longshot4 import seed as seed

from clawshot.app.paths import detect_game
from clawshot.pack import PackError, hookshot, runtime


def reported_layout(tmp_path, monkeypatch, *, platform="linux", frontend=None, nested=False):
    monkeypatch.setattr(hookshot.sys, "platform", platform)
    launcher = tmp_path / "home/.local/share/longshot/launcher"
    data = launcher if nested else launcher.parent
    version_id = "65a63bc74f65ded7"
    version = data / "versions" / version_id
    build = version / "builds/default"
    suffix = ".exe" if platform == "win32" else ""
    frontend = version / (frontend or ("Longshot.exe" if suffix else "Longshot.x86_64"))
    put(frontend, b"synthetic frontend, not executable code")
    frontend.chmod(0o755)
    game = put(build / ("longshot-game" + suffix), b"synthetic game, not executable code")
    game.chmod(0o755)
    put(build / "longshot_version.txt", b"version=v4.1.0\n")
    for folder in ("cache", "config", "data", "diagnostics"):
        (build / folder).mkdir()
    for name in (".launcher-fetch.lock", ".longshot-launcher-owner"):
        put(version / name, b"")
    for name in (".longshot-builder.lock", "libSDL2-2.0.so.0", "longshot_vk.so"):
        put(build / name, b"")
    write_json(version / "longshot_release.json", {})
    write_json(version / "version.json", {"name": "v4.1.0"})
    write_json(build / "longshot_build.json", {})
    write_json(launcher / "library.json", {"format": 1, "default": version_id})
    write_json(launcher / "launcher-settings.json", {"currentProfile": "default"})
    write_json(
        data / "profiles/default/profile.json",
        {"v": 1, "name": "Linux player", "version": version_id, "game": str(tmp_path / "synthetic.nup")},
    )
    return SimpleNamespace(data=data, version=version, build=build, frontend=frontend, game=game)


def test_reported_linux_x86_64_layout_is_built_and_plan_uses_that_frontend(tmp_path, monkeypatch, seed):
    home = reported_layout(tmp_path, monkeypatch)
    before = files(tmp_path)
    info = hookshot.detect(home.data)
    assert info.supports_mods and not info.reason, info
    assert info.version == "v4.1.0" and info.exe == home.frontend
    plan = runtime.launch_plan(seed, home.data)
    assert plan["version"] == "v4.1.0"
    assert plan["command"] == [str(home.frontend), "play", "--profile", str(seed / "profile"), "--output", "user"]
    assert detect_game(str(home.data))["exe"] == str(home.frontend)
    assert files(tmp_path) == before


@pytest.mark.parametrize(
    "nested,settings",
    [
        (True, None),
        (True, {"currentProfile": "chosen"}),
        (True, {"dataFolder": "."}),
        (False, {"currentProfile": "chosen"}),
    ],
)
def test_linux_data_root_is_shared_by_detection_and_play(tmp_path, monkeypatch, seed, nested, settings):
    home = reported_layout(tmp_path, monkeypatch, nested=nested)
    user = tmp_path / "home"
    share = user / ".local/share/longshot"
    launcher = share / "launcher"
    config = launcher / "launcher-settings.json"
    if settings is None:
        config.unlink()
    else:
        write_json(config, settings)
    profile = home.data / "profiles" / (settings or {}).get("currentProfile", "default")
    # Use the library default rather than a version override in the profile.
    write_json(profile / "profile.json", {"v": 1, "game": str(tmp_path / "synthetic.nup")})
    before = files(tmp_path)
    for pick in (user, share, launcher):
        info = hookshot.detect(pick)
        assert info.supports_mods and not info.reason, (pick, info)
        assert (info.launcher, info.exe, info.player_profile) == (home.data, home.frontend, profile)
        assert hookshot.game_folders(pick) == info.folders
        assert detect_game(str(pick))["exe"] == str(home.frontend)
        plan = runtime.launch_plan(seed, pick)
        assert plan["command"] == [str(home.frontend), "play", "--profile", str(seed / "profile"), "--output", "user"]
        assert plan["info_command"][0] == str(home.frontend)
        assert (plan["cwd"], plan["player_profile"]) == (str(home.version), str(profile))
    assert files(tmp_path) == before


@pytest.mark.parametrize("marker", ["versions", "profiles"])
def test_partial_documented_data_is_not_replaced_by_a_built_nested_copy(tmp_path, monkeypatch, marker):
    home = reported_layout(tmp_path, monkeypatch, nested=True)
    share = home.data.parent
    (share / marker).mkdir()
    info = hookshot.detect(home.data)
    assert info.launcher == share and not info.supports_mods
    assert info.player_profile == share / "profiles/default"
    assert info.folder == share / "versions" / home.version.name


@pytest.mark.parametrize("key", ["dataFolder", "portableHome"])
def test_empty_explicit_data_home_does_not_fall_back_to_nested_copy(tmp_path, monkeypatch, key):
    home = reported_layout(tmp_path, monkeypatch, nested=True)
    redirected = tmp_path / "empty"
    redirected.mkdir()
    write_json(home.data / "launcher-settings.json", {key: str(redirected)})
    info = hookshot.detect(home.data)
    assert info.launcher == redirected and not info.supports_mods
    assert info.player_profile == redirected / "profiles/default"


def test_linux_x86_64_frontend_passes_native_start_preflight():
    assert runtime.play_refusal("/synthetic/versions/65a63bc74f65ded7/Longshot.x86_64", "linux") == ""


@pytest.mark.parametrize(
    "platform,name,expected",
    [
        ("linux", "Longshot", ""),
        ("linux", "Longshot.exe", runtime.OTHER_SYSTEM),
        ("linux", "Longshot.exe.x86_64", runtime.OTHER_SYSTEM),
        ("win32", "Longshot.exe", ""),
        ("win32", "Longshot.x86_64", runtime.OTHER_SYSTEM),
        ("win32", "Longshot", runtime.OTHER_SYSTEM),
        ("darwin", "Longshot.x86_64", runtime.NO_PLAY),
    ],
)
def test_frontend_platform_preflight_does_not_admit_foreign_or_unsupported_names(platform, name, expected):
    assert runtime.play_refusal(name, platform) == expected


@pytest.mark.parametrize("platform", ["linux", "win32"])
@pytest.mark.parametrize("case", ["full", "no-build", "other-name", "no-verfile"])
def test_reported_layout_case_matrix_keeps_plain_build_requirement(tmp_path, monkeypatch, seed, platform, case):
    home = reported_layout(tmp_path, monkeypatch, platform=platform)
    if case == "no-build":
        home.game.unlink()
    elif case == "other-name":
        custom = home.version / "builds/custom"
        custom.mkdir()
        home.game.rename(custom / home.game.name)
        (home.build / "longshot_version.txt").rename(custom / "longshot_version.txt")
    elif case == "no-verfile":
        (home.build / "longshot_version.txt").unlink()
    before = files(tmp_path)
    info = hookshot.detect(home.data)
    assert info.exe == home.frontend and info.version == "v4.1.0"
    assert info.supports_mods is (case == "full"), info
    if case == "full":
        assert not info.reason
        assert runtime.launch_plan(seed, home.data)["command"][0] == str(home.frontend)
    else:
        assert "not built yet" in info.reason and str(home.build) in info.reason
        if case == "other-name":
            assert "plain copy" in info.reason
        with pytest.raises(PackError, match="not built yet"):
            runtime.launch_plan(seed, home.data)
    assert files(tmp_path) == before


@pytest.mark.parametrize("platform,expected", [("linux", "Longshot"), ("win32", "Longshot.exe")])
def test_frontend_preference_keeps_windows_order_and_prefers_linux_native_names(
    tmp_path, monkeypatch, platform, expected
):
    home = reported_layout(tmp_path, monkeypatch, platform=platform)
    for name in ("Longshot", "Longshot.exe", "Longshot.x86_64"):
        put(home.version / name)
    before = files(tmp_path)
    info = hookshot.detect(home.data)
    assert info.supports_mods and info.exe.name == expected, info
    assert files(tmp_path) == before
    if platform == "linux":
        (home.version / "Longshot").unlink()
        before = files(tmp_path)
        assert hookshot.detect(home.data).exe.name == "Longshot.x86_64"
        assert files(tmp_path) == before


def test_linux_requires_unsuffixed_game_even_when_frontend_is_x86_64(tmp_path, monkeypatch):
    home = reported_layout(tmp_path, monkeypatch)
    home.game.rename(home.build / "longshot-game.x86_64")
    before = files(tmp_path)
    info = hookshot.detect(home.data)
    assert info.exe == home.frontend and not info.supports_mods
    assert "not built yet" in info.reason
    assert files(tmp_path) == before


@pytest.mark.parametrize(
    "platform,frontend",
    [("linux", "Longshot"), ("linux", "Longshot.x86_64"), ("win32", "Longshot"), ("win32", "Longshot.exe")],
)
def test_game_binary_suffix_depends_on_platform_not_frontend(tmp_path, monkeypatch, seed, platform, frontend):
    home = reported_layout(tmp_path, monkeypatch, platform=platform, frontend=frontend)
    before = files(tmp_path)
    info = hookshot.detect(home.data)
    assert info.exe == home.frontend and info.supports_mods, info
    assert runtime.launch_plan(seed, home.data)["command"][0] == str(home.frontend)
    assert files(tmp_path) == before
