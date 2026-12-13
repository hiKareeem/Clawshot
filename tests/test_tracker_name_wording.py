"""The one remake landmark name reaches new output; older seed names and stable tracker ids survive."""

import json

from test_hint_dungeon_names import shown
from test_hint_dungeon_names import synthetic_romfs as synthetic_romfs

from clawshot.census import hints as census
from clawshot.formats import msbt, sarc, zsdic
from clawshot.generate import Seed, Settings, hints, play_note, spoiler
from clawshot.generate.names import load as location_names
from clawshot.patch import hint_step, items
from clawshot.tracker import build_state, load_seed
from clawshot.tracker.seeds import Place
from clawshot.world import build_world

LOCATION = "ZR GS Ladder"
LABEL = "Zora River: Waterfall Ivy Skulltula"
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


def test_waterfall_directions_keep_the_source_hash_and_world_identity():
    description = location_names()[LOCATION]
    assert description.name == LABEL
    assert description.oot_randomizer_name == LOCATION
    assert description.ids == (str(SOURCE_HASH),)
    assert "wall" in description.where and "ivy" in description.where and "waterfall" in description.where


def test_new_spoiler_play_note_and_both_language_hint_archives_use_the_same_landmark(synthetic_romfs):
    seed = named_seed()
    log = spoiler(seed)
    assert log["locations"][LOCATION]["name"] == LABEL
    assert LABEL in play_note(seed, log)
    assert LABEL in log["hints"][0]["text"]
    assert log["placements"] == {LOCATION: "Bow"}
    assert log["hints"][0]["location"] == LOCATION
    _, changes = hint_step(synthetic_romfs, seed, items.load())
    dictionaries = zsdic.Dictionaries.from_romfs(synthetic_romfs)
    assert len(changes) == 2
    for path, transform in changes.items():
        original = dictionaries.decompress(path, (synthetic_romfs / path).read_bytes())
        messages = msbt.read(sarc.read(transform(original))[census.GOSSIP_MESSAGES])
        assert LABEL in shown(messages.messages["Hint0"]), path
        assert LOCATION not in shown(messages.messages["Hint0"]), path


def test_old_seed_keeps_its_generated_label_and_marks_use_the_same_stable_id(tmp_path):
    log = spoiler(named_seed())
    places = {LOCATION: Place("Zora's River", None, "Token")}
    for name, description in (
        ("old", {"name": LOCATION, "where": "Zora River", "oot_randomizer_name": ""}),
        ("new", log["locations"][LOCATION]),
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
        assert check.label == (LOCATION if name == "old" else LABEL)
        state = build_state(loaded, None, marks=frozenset({LOCATION}))
        [row] = state["areas"][0]["checks"]
        assert row["id"] == LOCATION and row["marked"] is True
        assert row["label"] == check.label
        assert source.read_bytes() == original


def test_lake_shore_tunnel_label_reaches_new_outputs_and_keeps_the_skulltula_identity(tmp_path):
    location = "LH GS Small Island"
    label = "Lake Hylia Southwest Shore Tunnel Skulltula"
    description = location_names()[location]
    assert description.name == label
    assert description.oot_randomizer_name == location
    assert description.ids == ("8655370827943125875",)
    assert "western shore" in description.where and "southwest" in description.where
    assert "Crawl" in description.where and "at its end" in description.where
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
