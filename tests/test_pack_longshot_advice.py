"""Plain-build recovery advice: synthetic trees only; no game or launcher is executed."""

import json

import pytest
from test_pack_longshot4 import files, put, write_json
from test_pack_longshot4 import home4 as home4
from test_pack_longshot4 import seed as seed

from clawshot.pack import PackError, runtime
from clawshot.pack.hookshot import detect

INSTRUCTION = (
    "In the Longshot Launcher, make a profile with no mods, choose this Longshot version for it, "
    "press Play once, close the game, keep that profile selected, then check again."
)


def remove_plain(home, mods):
    (home.build / ("longshot-game" + home.exe.suffix)).unlink()
    (home.build / "longshot_version.txt").unlink()
    home.build.rmdir()
    record = json.loads((home.player / "profile.json").read_text())
    record["mods"] = mods
    write_json(home.player / "profile.json", record)
    write_json(home.version / "version.json", {"name": "v4.1.0", "build": {"Windows": list(b"0123456789abcdef")}})


def stamp(home, version_folder=None):
    folder = (version_folder or home.version) / "builds/0123456789abcdef"
    put(folder / ("longshot-game" + home.exe.suffix))
    put(folder / "longshot_version.txt", b"version=v4.1.0\n")
    return folder


@pytest.mark.parametrize("mods", [[], [{"id": "local/test-code", "on": True}]])
def test_stamp_only_version_needs_plain_profile_not_launcher_mod_build(home4, seed, mods):
    remove_plain(home4, mods)
    stamp(home4)
    before = files(home4.launcher)
    info = detect(home4.launcher)
    assert not info.supports_mods and info.version == "v4.1.0", info
    assert "separate copy for profiles with code mods" in info.reason
    assert "v4.1.0" in info.reason and INSTRUCTION in info.reason
    assert str(home4.version / "builds/default") in info.reason
    with pytest.raises(PackError, match="make a profile with no mods"):
        runtime.launch_plan(seed, home4.launcher)
    assert not (seed / "profile").exists()
    assert files(home4.launcher) == before


def test_profile_mods_without_stamp_still_get_plain_profile_advice_and_record_label(home4):
    remove_plain(home4, [{"id": "local/test-code", "on": False}])
    before = files(home4.launcher)
    info = detect(home4.launcher)
    assert not info.supports_mods and info.version == "v4.1.0", info
    assert "v4.1.0" in info.reason and INSTRUCTION in info.reason
    assert files(home4.launcher) == before


def test_default_and_stamp_remain_playable_using_default_without_inheriting_extra_mods(home4, seed):
    put(home4.build / "longshot_version.txt", b"version=v4.1.0\n")
    stamp(home4)
    before = files(home4.launcher)
    info = detect(home4.launcher)
    assert info.supports_mods and not info.reason and info.version == "v4.1.0", info
    plan = runtime.launch_plan(seed, home4.launcher)
    assert plan["log"] == str(home4.build / "diagnostics/logs/longshot_log.txt")
    assert plan["command"][0] == str(home4.exe)
    runtime.prepare_profile(plan)
    copied = json.loads((seed / "profile/profile.json").read_text())
    assert "local/ordinary" not in {entry["id"] for entry in copied["mods"]}
    assert files(home4.launcher) == before


@pytest.mark.parametrize("mods", [[], [{"id": "system/menu"}]])
def test_plain_unbuilt_version_retains_ordinary_build_advice(home4, mods):
    remove_plain(home4, mods)
    before = files(home4.launcher)
    info = detect(home4.launcher)
    assert not info.supports_mods and "not built yet" in info.reason, info
    assert "Build the game in the Longshot Launcher" in info.reason
    assert INSTRUCTION not in info.reason
    assert files(home4.launcher) == before


@pytest.mark.parametrize("with_plain_alternative", [False, True])
def test_built_game_pointer_ignores_stamps_and_only_offers_plain_build(home4, with_plain_alternative):
    remove_plain(home4, [{"id": "local/test-code"}])
    other = home4.data / "versions/01-stamp-only"
    put(other / home4.exe.name)
    stamp(home4, other)
    plain = home4.data / "versions/02-plain"
    if with_plain_alternative:
        put(plain / home4.exe.name)
        put(plain / "builds/default" / ("longshot-game" + home4.exe.suffix))
        put(plain / "builds/default/longshot_version.txt", b"version=v4.0.0\n")
    before = files(home4.launcher)
    info = detect(home4.launcher)
    assert not info.supports_mods and INSTRUCTION in info.reason, info
    assert ("A built game was found in " in info.reason) == with_plain_alternative
    assert str(other) not in info.reason
    if with_plain_alternative:
        assert "A built game was found in " + str(plain) in info.reason
        assert "v4.0.0" in info.reason
    assert files(home4.launcher) == before


@pytest.mark.parametrize("release", ["v4.1.0", "v4.1.0-rc.1"])
@pytest.mark.parametrize("copy_suffix", ["", " #2"])
def test_built_game_pointer_prefers_same_release_before_an_older_plain_game(home4, release, copy_suffix):
    remove_plain(home4, [{"id": "local/test-code"}])
    write_json(home4.version / "version.json", {"name": release + copy_suffix})
    old = home4.data / "versions/01-older-plain"
    same_stamp = home4.data / "versions/02-same-stamp-only"
    same_plain = home4.data / "versions/03-same-plain"
    for folder, label in ((old, "v4.0.0"), (same_plain, release)):
        put(folder / home4.exe.name)
        put(folder / "builds/default" / ("longshot-game" + home4.exe.suffix))
        put(folder / "builds/default/longshot_version.txt", f"version={label}\n".encode())
    put(same_stamp / home4.exe.name)
    stamp(home4, same_stamp)
    before = files(home4.launcher)
    info = detect(home4.launcher)
    assert not info.supports_mods and info.folder == home4.version, info
    assert "A built game was found in " + str(same_plain) in info.reason
    assert str(old) not in info.reason and str(same_stamp) not in info.reason
    assert files(home4.launcher) == before


def test_built_game_pointer_does_not_treat_a_prerelease_as_the_same_final_release(home4):
    remove_plain(home4, [])
    for folder_name, label in (("01-older-plain", "v4.0.0"), ("02-prerelease", "v4.1.0-rc.1")):
        folder = home4.data / "versions" / folder_name
        put(folder / home4.exe.name)
        put(folder / "builds/default" / ("longshot-game" + home4.exe.suffix))
        put(folder / "builds/default/longshot_version.txt", f"version={label}\n".encode())
    info = detect(home4.launcher)
    assert "A built game was found in " + str(home4.data / "versions/01-older-plain") in info.reason
    assert str(home4.data / "versions/02-prerelease") not in info.reason
