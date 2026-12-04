"""Saved presets live in presets.json beside paths.json: structural reads, atomic changes, originals kept."""

import json
from pathlib import Path

import pytest

from clawshot.app.paths import SOURCE_ROOT
from clawshot.app.preferences import Preferences
from clawshot.app.preset_store import PresetExists, PresetStore
from clawshot.app.preset_words import text


def record(version="0.3.5", **values):
    return {"generator_version": version, "values": values, "known_options": sorted(values)}


def entry(name, **changes):
    return {"name": name, "generator_version": "0.3.4", "values": {}, "known_options": []} | changes


def summary(item):
    return {"name": item["name"], "generator_version": item["generator_version"]}


def fail_replace(*args):
    raise OSError("synthetic replace failure")


def test_saved_presets_reload_identically_after_restart(tmp_path):
    config = tmp_path / "config/paths.json"
    preferences = Preferences(config)
    assert not config.parent.exists()  # constructing never writes
    source = {
        "generator_version": "0.3.5",
        "values": {
            "shuffle": ("Chest", "Shop"),
            "item_location_types": {"Bow": ("Chest", "Gift")},
            "logic": {"open_door_of_time": False},
            "dungeon_count": 0,
            "hearts": 3,
            "quick": True,
            "ratio": 0.25,
            "unset": None,
        },
        "known_options": ("shuffle", "logic.open_door_of_time"),
    }
    saved = preferences.presets.save("Alpha", source)
    preferences.presets.save("beta", record("0.3.4"))
    source["values"]["hearts"] = 99
    saved["values"]["hearts"] = 99

    restarted = Preferences(config).presets
    assert restarted.warning == ""
    assert restarted.entries() == [
        {"name": "Alpha", "generator_version": "0.3.5"},
        {"name": "beta", "generator_version": "0.3.4"},
    ]
    loaded = restarted.get("ALPHA")
    assert loaded == preferences.presets.get("alpha")
    values = loaded["values"]
    assert values["shuffle"] == ["Chest", "Shop"] and values["item_location_types"] == {"Bow": ["Chest", "Gift"]}
    assert loaded["known_options"] == ["shuffle", "logic.open_door_of_time"]
    assert values["logic"]["open_door_of_time"] is False and values["quick"] is True and values["unset"] is None
    assert type(values["dungeon_count"]) is int and values["hearts"] == 3 and values["ratio"] == 0.25
    values["hearts"] = 99
    assert restarted.get("Alpha")["values"]["hearts"] == 3


def test_crud_by_trimmed_case_insensitive_names_across_restarts(tmp_path):
    config = tmp_path / "config/paths.json"
    assert Preferences(config).presets.save("  Speed Run\t", record("0.3.4"))["name"] == "Speed Run"
    presets = Preferences(config).presets
    assert presets.get(" speed run ")["generator_version"] == "0.3.4"
    presets.save(" SPEED RUN ", record("0.3.5"), overwrite=True)
    longest = "x" * 80
    presets.save(f" {longest} ", record())

    presets = Preferences(config).presets
    assert presets.entries() == [
        {"name": "SPEED RUN", "generator_version": "0.3.5"},
        {"name": longest, "generator_version": "0.3.5"},
    ]
    presets.delete("speed run")
    presets = Preferences(config).presets
    assert presets.entries() == [{"name": longest, "generator_version": "0.3.5"}]
    with pytest.raises(ValueError) as error:
        presets.get("Speed Run")
    assert str(error.value) == text("missing")


def test_markup_and_path_like_names_are_stored_and_listed_literally(tmp_path):
    config = tmp_path / "config/paths.json"
    names = [
        '<img src=x onerror="alert(1)">',
        "&amp; &lt;b&gt; <b>bold</b>",
        "Ünïcødé ✓ ＦＵＬＬ",
        "../presets.json",
        'C:\\nul?*|"',
    ]
    presets = Preferences(config).presets
    for name in names:
        presets.save(name, record())

    restarted = Preferences(config).presets
    assert [item["name"] for item in restarted.entries()] == sorted(names, key=str.casefold)
    assert [restarted.get(name)["name"] for name in names] == names
    assert sorted(path.name for path in config.parent.iterdir()) == ["presets.json"]


@pytest.mark.parametrize(
    ("name", "message"),
    [
        ("", "name_error"),
        (" \t ", "name_error"),
        ("x" * 81, "name_error"),
        (None, "name_error"),
        (80, "name_error"),
        ("Defaults", "reserved"),
        (" recommended ", "reserved"),
        ("DEFAULTS", "reserved"),
    ],
)
def test_invalid_and_built_in_names_change_nothing(tmp_path, name, message):
    presets = Preferences(tmp_path / "config/paths.json").presets
    presets.save("Alpha", record())
    before = presets.path.read_bytes()
    with pytest.raises(ValueError) as error:
        presets.save(name, record())
    assert str(error.value) == text(message)
    assert presets.path.read_bytes() == before
    assert presets.entries() == [{"name": "Alpha", "generator_version": "0.3.5"}]


def test_case_insensitive_collision_needs_explicit_overwrite(tmp_path):
    config = tmp_path / "config/paths.json"
    presets = Preferences(config).presets
    presets.save("Straße", record("0.3.4"))
    before = presets.path.read_bytes()
    with pytest.raises(PresetExists) as error:
        presets.save("  STRASSE ", record("0.3.5"))
    assert isinstance(error.value, ValueError) and error.value.name == "Straße"
    assert presets.path.read_bytes() == before
    assert presets.save("  STRASSE ", record("0.3.5"), overwrite=True)["name"] == "STRASSE"
    assert Preferences(config).presets.entries() == [{"name": "STRASSE", "generator_version": "0.3.5"}]


def test_entry_removed_elsewhere_is_reported_missing_by_every_action(tmp_path):
    presets = Preferences(tmp_path / "config/paths.json").presets
    presets.save("Alpha", record())
    presets.delete("alpha")
    before = presets.path.read_bytes()
    actions = (
        lambda: presets.save("Alpha", record(), overwrite=True),
        lambda: presets.delete("Alpha"),
        lambda: presets.get("Alpha"),
    )
    for action in actions:
        with pytest.raises(ValueError) as error:
            action()
        assert str(error.value) == text("missing")
    assert presets.path.read_bytes() == before and presets.entries() == []


@pytest.mark.parametrize(
    "bad",
    [
        None,
        {"values": {}, "known_options": []},
        {"generator_version": 35, "values": {}, "known_options": []},
        {"generator_version": "0.3.5", "values": [], "known_options": []},
        {"generator_version": "0.3.5", "values": {}, "known_options": ["shuffle", 1]},
        {"generator_version": "0.3.5", "values": {"ratio": float("nan")}, "known_options": []},
        {"generator_version": "0.3.5", "values": {"ratio": float("inf")}, "known_options": []},
        {"generator_version": "0.3.5", "values": {"shuffle": {"Chest"}}, "known_options": []},
    ],
)
def test_records_a_restart_could_not_read_are_refused(tmp_path, bad):
    config = tmp_path / "config/paths.json"
    presets = Preferences(config).presets
    with pytest.raises(ValueError) as error:
        presets.save("Alpha", bad)
    assert str(error.value) == text("write_error")
    assert presets.entries() == [] and not config.parent.exists()


ALPHA = entry("Alpha", values={"shuffle": ["Chest"]}, known_options=["shuffle"])
BETA = entry(  # stale but well formed: kept loadable for the carry-over report
    "beta",
    generator_version="0.0.1-dev",
    values={"retired_option": "gone", "shuffle": ["NoLongerAKind"], "logic": {"old_trick": False}},
    known_options=["retired_option", "shuffle"],
)
CHARLIE = entry("Charlie", note={"written_by": "a later Clawshot"})
ISOLATED = [
    42,
    "Alpha",
    None,
    [entry("Nested")],
    {"name": "Missing values", "generator_version": "0.3.4", "known_options": []},
    entry("List values", values=[]),
    entry("Bad options", known_options=["shuffle", 3]),
    entry(5),
    entry(" Padded"),
    entry(""),
    entry("x" * 81),
    entry("Recommended"),
    entry("ALPHA"),  # a later spelling of a readable name
    entry("Number version", generator_version=34),
    entry("No options", known_options=None),
]


def test_unreadable_entries_are_isolated_and_kept_through_every_change(tmp_path):
    config = tmp_path / "config/paths.json"
    presets_file = config.with_name("presets.json")
    presets_file.parent.mkdir()
    original = {
        "format": 1,
        "automatic": {"kind": "a later version"},
        "written_by": "Clawshot 9.0.0",
        "entries": [ALPHA, *ISOLATED[:7], BETA, CHARLIE, *ISOLATED[7:]],
    }
    presets_file.write_text(json.dumps(original), encoding="utf-8")
    before = presets_file.read_bytes()
    preferences = Preferences(config)
    presets = preferences.presets
    assert presets_file.read_bytes() == before  # startup never rewrites
    assert preferences.warning == "" and presets.warning == text("read_error")
    assert presets.entries() == [summary(ALPHA), summary(BETA), summary(CHARLIE)]
    assert presets.get("BETA") == BETA and presets.get("charlie") == CHARLIE

    alpha = presets.save("alpha", record(), overwrite=True)
    presets.delete("Beta")
    gamma = presets.save("Gamma", record())
    stored = json.loads(presets_file.read_text(encoding="utf-8"))
    assert stored == original | {"entries": [alpha, *ISOLATED[:7], CHARLIE, *ISOLATED[7:], gamma]}
    restarted = Preferences(config).presets
    assert restarted.warning == text("read_error")
    assert restarted.entries() == [summary(alpha), summary(CHARLIE), summary(gamma)]


@pytest.mark.parametrize(
    "raw",
    [
        b"{not json",
        b"[]",
        b'{"format": 2, "entries": []}',
        b'{"format": true, "entries": []}',
        b'{"format": 1.0, "entries": []}',
        b'{"format": 1}',
        b'{"format": 1, "entries": {}}',
        b'{"format": 1, "entries": [], "automatic": NaN}',
        b'{"format": 1, "entries": [{"name": "Huge", "generator_version": "0.3.4", '
        b'"values": {"hearts": 1e400}, "known_options": []}]}',
        b"\xff\xfe{}",
    ],
)
def test_unreadable_preset_file_is_never_rewritten(tmp_path, raw):
    config = tmp_path / "config/paths.json"
    config.parent.mkdir()
    dump = str(tmp_path / "dump")
    config.write_text(json.dumps({"dump": dump}), encoding="utf-8")
    presets_file = config.with_name("presets.json")
    presets_file.write_bytes(raw)
    preferences = Preferences(config)
    presets = preferences.presets
    assert preferences.warning == "" and preferences.snapshot() == {"dump": dump}
    assert presets.warning == text("read_error") and presets.entries() == []
    with pytest.raises(OSError) as error:
        presets.save("Fresh", record())
    assert str(error.value) == text("write_error")
    with pytest.raises(ValueError) as missing:
        presets.delete("Huge")
    assert str(missing.value) == text("missing")
    assert presets_file.read_bytes() == raw
    assert sorted(path.name for path in config.parent.iterdir()) == ["paths.json", "presets.json"]


def test_preset_path_that_cannot_be_read_is_left_alone(tmp_path):
    config = tmp_path / "config/paths.json"
    config.with_name("presets.json").mkdir(parents=True)
    presets = Preferences(config).presets
    assert presets.warning == text("read_error") and presets.entries() == []
    with pytest.raises(OSError) as error:
        presets.save("Alpha", record())
    assert str(error.value) == text("write_error")
    assert config.with_name("presets.json").is_dir() and not any(config.with_name("presets.json").iterdir())
    assert sorted(path.name for path in config.parent.iterdir()) == ["presets.json"]


OPERATIONS = {
    "save": lambda presets: presets.save("Gamma", record("0.3.6")),
    "overwrite": lambda presets: presets.save("alpha", record("0.3.6"), overwrite=True),
    "delete": lambda presets: presets.delete("Beta"),
}


@pytest.mark.parametrize("operation", sorted(OPERATIONS))
def test_failed_write_leaves_saved_and_shown_presets_unchanged(tmp_path, monkeypatch, operation):
    config = tmp_path / "config/paths.json"
    presets = Preferences(config).presets
    presets.save("Alpha", record("0.3.4"))
    presets.save("Beta", record("0.3.4"))
    before = presets.path.read_bytes(), presets.entries(), presets.get("alpha")

    monkeypatch.setattr(Path, "replace", fail_replace)
    with pytest.raises(OSError) as error:
        OPERATIONS[operation](presets)
    assert str(error.value) == text("write_error")
    assert (presets.path.read_bytes(), presets.entries(), presets.get("alpha")) == before
    assert presets.warning == ""
    assert sorted(path.name for path in config.parent.iterdir()) == ["presets.json"]

    monkeypatch.undo()
    assert Preferences(config).presets.entries() == before[1]
    OPERATIONS[operation](presets)  # nothing was half-applied, so the same change succeeds now
    assert Preferences(config).presets.entries() == presets.entries() != before[1]


def test_preset_changes_never_touch_paths_json_or_its_legacy_rename(tmp_path):
    config = tmp_path / "config/paths.json"
    config.parent.mkdir()
    game, dump, other = str(tmp_path / "game"), str(tmp_path / "dump"), str(tmp_path / "other-dump")
    config.write_text(json.dumps({"hookshot": game, "dump": dump}), encoding="utf-8")
    preferences = Preferences(config)
    assert preferences.snapshot() == {"game": game, "dump": dump} and preferences.warning == ""
    before = config.read_bytes(), config.stat().st_mtime_ns

    preferences.presets.save("Alpha", record())
    preferences.presets.save("ALPHA", record("0.3.6"), overwrite=True)
    preferences.presets.save("Beta", record())
    preferences.presets.delete("beta")
    assert (config.read_bytes(), config.stat().st_mtime_ns) == before
    presets_file = config.with_name("presets.json")
    stored = presets_file.read_bytes()
    assert set(json.loads(stored)) == {"format", "entries"}  # no automatic/last-used metadata is written

    preferences.remember("dump", other)
    assert json.loads(config.read_text(encoding="utf-8")) == {"game": game, "dump": other}
    assert presets_file.read_bytes() == stored
    restarted = Preferences(config)
    assert restarted.snapshot() == {"game": game, "dump": other}
    assert restarted.presets.entries() == [{"name": "ALPHA", "generator_version": "0.3.6"}]


def test_unreadable_paths_json_keeps_presets_available(tmp_path):
    config = tmp_path / "config/paths.json"
    Preferences(config).presets.save("Alpha", record())
    config.write_text("{not json", encoding="utf-8")
    preferences = Preferences(config)
    assert preferences.warning == "Saved folders could not be read. Choose your folders again to remember them."
    assert preferences.presets.warning == ""
    assert preferences.presets.entries() == [{"name": "Alpha", "generator_version": "0.3.5"}]


def test_in_memory_presets_never_write_a_file(monkeypatch):
    monkeypatch.setattr(Path, "replace", fail_replace)
    presets = Preferences().presets
    assert presets.path is None
    presets.save("Alpha", record())
    presets.save("ALPHA", record("0.3.6"), overwrite=True)
    presets.save("Beta", record())
    presets.delete("beta")
    assert presets.entries() == [{"name": "ALPHA", "generator_version": "0.3.6"}] and presets.warning == ""


@pytest.mark.parametrize("parts", [("never-write-presets-test.json",), ("src", "..", "never-write-presets-test.json")])
def test_preset_store_never_uses_the_source_checkout(parts):
    target = SOURCE_ROOT / "never-write-presets-test.json"
    before = target.exists()
    with pytest.raises(ValueError):
        PresetStore(SOURCE_ROOT.joinpath(*parts))
    assert target.exists() == before
