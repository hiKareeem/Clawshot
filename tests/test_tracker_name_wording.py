"""Remake Skulltula landmarks reach new output and old key-only Checks without changing identity."""

import hashlib
import json

from test_hint_dungeon_names import shown
from test_hint_dungeon_names import synthetic_romfs as synthetic_romfs
from test_tracker_tokens import pair, token_save

from clawshot.census import hints as census
from clawshot.census.definitions import load as load_definitions
from clawshot.formats import msbt, sarc, zsdic
from clawshot.generate import Seed, Settings, hints, play_note, spoiler
from clawshot.generate.names import item_names
from clawshot.generate.names import load as location_names
from clawshot.generate.tokens import REWARDS
from clawshot.patch import hint_step, items, text
from clawshot.tracker import build_state, load_seed
from clawshot.tracker.marks import seed_identity
from clawshot.tracker.seeds import Place
from clawshot.world import build_world

LOCATION = "ZR GS Ladder"
LABEL = "Zora's River: Waterfall Ivy Skulltula"
SOURCE_HASH = 8695975724114049706


def named_seed(location=LOCATION):
    world = build_world(
        {
            "start": "Zora River",
            "goal": "True",
            "items": {"Bow": {"type": "Item"}},
            "regions": [
                {
                    "name": "Zora River",
                    "area": "ZoraRiver",
                    "locations": {location: {"type": "Token", "rule": "True", "vanilla": "Bow"}},
                }
            ],
        }
    )
    selected = (hints.Hint("Stone", "Hint0", "random", "Zora River", location, "Bow"),)
    return Seed(
        world,
        29,
        Settings(shuffle=("Chest", "Token"), hints="mask"),
        {location: "Bow"},
        [location],
        [[location]],
        selected,
    )


def test_every_skulltula_and_admitted_reward_fit_one_gossip_page():
    catalog = location_names()
    display = item_names()
    for source in load_definitions():
        if source.kind != "gold_skulltula":
            continue
        key = source.oot_randomizer_name or source.name
        description = catalog[key]
        assert len(text._rows(description.where, 60)) <= 2, key
        for item in REWARDS:
            hint = hints.Hint("Stone", "Hint0", "random", None, key, item)
            line = hints.text(hint, lambda name: display.get(name, name), lambda name: catalog[name].name, marked=True)
            parts = text.stone_line([], line)
            rows = "".join(part for part in parts if isinstance(part, str)).splitlines()
            assert text.PAGE_BREAK not in parts and len(rows) <= 2 and max(map(len, rows)) <= 60, (key, item, rows)
            assert description.name in shown(parts), (key, item)


def test_waterfall_directions_keep_the_source_hash_and_world_identity():
    description = location_names()[LOCATION]
    assert description.name == LABEL
    assert description.oot_randomizer_name == LOCATION
    assert description.ids == (str(SOURCE_HASH),)
    assert "wall" in description.where and "ivy" in description.where and "waterfall" in description.where


def test_new_spoiler_play_note_and_both_language_hint_archives_use_the_same_landmark(synthetic_romfs, tmp_path):
    location = "DMC GS Crate"
    label = "Death Mountain Crater: Summit Entrance Crates Skulltula"
    seed = named_seed(location)
    names, changes = hint_step(synthetic_romfs, seed, items.load())
    log = spoiler(seed, names)
    description = log["locations"][location]
    assert description["name"] == label
    note = play_note(seed, log)
    assert label in note and description["where"] in note
    assert label in log["hints"][0]["text"]
    assert log["placements"] == {location: "Bow"}
    assert log["hints"][0]["location"] == location
    (tmp_path / "spoiler.json").write_text(json.dumps(log), encoding="utf-8")
    [check] = load_seed(tmp_path).checks
    assert (check.location, check.label, check.where) == (location, label, description["where"])
    assert check.hashes == (18219295034534354574,)
    dictionaries = zsdic.Dictionaries.from_romfs(synthetic_romfs)
    assert len(changes) == 2
    for path, transform in changes.items():
        original = dictionaries.decompress(path, (synthetic_romfs / path).read_bytes())
        messages = msbt.read(sarc.read(transform(original))[census.GOSSIP_MESSAGES])
        assert shown(messages.messages["Hint0"]) == log["hints"][0]["text"], path


def test_old_seed_updates_only_key_fallbacks_in_memory_and_preserves_marks_and_save_ids(tmp_path):
    log = spoiler(named_seed())
    places = {LOCATION: Place("Zora's River", None, "Token")}
    current = log["locations"][LOCATION]
    authored = {"name": "Zora River: Waterfall Ivy Skulltula", "where": "Behind the rock."}
    for name, description, expected in (
        ("old", {"name": LOCATION, "where": "Zora River", "oot_randomizer_name": ""}, current),
        ("authored", authored, authored),
        ("new", current, current),
    ):
        folder = tmp_path / name
        folder.mkdir()
        source = folder / "spoiler.json"
        saved_hints = [
            hint | {"text": hint["text"].replace(LABEL, LOCATION) if name == "old" else hint["text"]}
            for hint in log["hints"]
        ]
        saved_log = log | {"locations": {LOCATION: description}, "hints": saved_hints}
        source.write_text(json.dumps(saved_log), encoding="utf-8")
        original = source.read_bytes()
        loaded = load_seed(folder, index=lambda: places)
        [check] = loaded.checks
        assert check.location == LOCATION and check.hashes == (SOURCE_HASH,)
        assert (check.label, check.where) == (expected["name"], expected["where"])
        assert seed_identity(loaded) == hashlib.sha256(original).hexdigest()
        state = build_state(loaded, None, marks=frozenset({LOCATION}))
        [row] = state["areas"][0]["checks"]
        assert row["id"] == LOCATION and row["marked"] is True
        assert row["label"] == check.label
        [saved] = build_state(loaded, token_save(pair(SOURCE_HASH)))["areas"][0]["checks"]
        assert saved["id"] == LOCATION and saved["collected"] is True
        assert list(folder.iterdir()) == [source] and source.read_bytes() == original


def test_lake_shore_tunnel_label_reaches_new_outputs_and_keeps_the_skulltula_identity(tmp_path):
    location = "LH GS Small Island"
    label = "Lake Hylia: Southwest Shore Tunnel Skulltula"
    description = location_names()[location]
    assert description.name == label
    assert description.oot_randomizer_name == location
    assert description.ids == ("8655370827943125875",)
    assert "west shore" in description.where and "south" in description.where
    assert "crawl" in description.where and "tunnel at its end" in description.where
    seed = named_seed(location)
    log = spoiler(seed)
    assert log["placements"] == {location: "Bow"}
    assert log["locations"][location]["name"] == label
    assert label in play_note(seed, log) and label in log["hints"][0]["text"]
    source = tmp_path / "spoiler.json"
    source.write_text(json.dumps(log), encoding="utf-8")
    loaded = load_seed(tmp_path, index=lambda: {location: Place("Lake Hylia", None, "Token")})
    [check] = loaded.checks
    assert check.location == location and check.hashes == (8655370827943125875,)
    assert check.label == label and check.where == description.where
