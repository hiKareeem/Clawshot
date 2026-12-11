"""Hints, spoilers, play notes and the tracker name one Gerudo Fortress, never a hideout; an older seed keeps the
names its own spoiler wrote (round 29)."""

import json

from test_hint_dungeon_names import shown
from test_hint_dungeon_names import synthetic_romfs as synthetic_romfs

from clawshot.census import hints as census
from clawshot.formats import msbt, sarc, zsdic
from clawshot.generate import Seed, Settings, hints, play_note, spoiler
from clawshot.generate.names import load as location_names
from clawshot.patch import hint_step, items, text
from clawshot.tracker import build_state, load_seed, seeds
from clawshot.world import build_world

KEY, RING = "Small Key (Thieves Hideout)", "Small Key Ring (Thieves Hideout)"
FORTRESS = "Gerudo Fortress"
FORTRESS_NAMES = {KEY: "Small Key (Gerudo Fortress)", RING: "Small Key Ring (Gerudo Fortress)"}
"""What a new seed calls the jail key and its ring; the logic keeps this table's keys.
The ring has no actor, so the game's own text never names it."""
# Two checks of the Fortress as the world and the location catalog name them: a chest on the grounds and the
# captain's pass in a jail cell. The synthetic Fortress keeps the ring in the chest and the jail key in the cell.
CHEST, CELL = "GF Chest", "Hideout Gerudo Membership Card"
PLACED = {CHEST: RING, CELL: KEY}
GROUNDS, CELLS = "GERUDO_FORTRESS", "THIEVES_HIDEOUT"
AREA_NAMES = {GROUNDS: "Gerudo's Fortress", CELLS: "inside Gerudo's Fortress"}
TRACKER_AREAS = {GROUNDS: "Gerudo's Fortress", CELLS: "Inside Gerudo's Fortress"}
"""Distinct outside/inside labels must not make a barren hint collide with a required-route hint."""
# A stone for every wording that names an area or one of the two items: (label, kind, area, location, item).
STONES = (
    ("Hint0", "item", GROUNDS, CHEST, RING),
    ("Hint1", "random", CELLS, CELL, KEY),
    ("Hint2", "woth", CELLS, CELL, KEY),
    ("Hint3", "barren", GROUNDS, None, None),
)
LABELS = tuple(stone[0] for stone in STONES)


def fortress_seed():
    """A synthetic world of the Fortress, its grounds and one jail cell, with one real check in each and the four
    stones of :data:`STONES`."""
    world = build_world(
        {
            "start": "Gerudo Fortress",
            "goal": "True",
            "items": {KEY: {"type": "HideoutSmallKey"}, RING: {"type": "HideoutSmallKeyRing"}},
            "locations": {name: {"type": "Chest", "vanilla": item} for name, item in PLACED.items()},
            "regions": [
                {"name": "Gerudo Fortress", "hint": GROUNDS, "locations": {CHEST: "True"}},
                {"name": "Jail cell", "hint": CELLS, "locations": {CELL: "True"}},
            ],
        }
    )
    stones = tuple(hints.Hint(f"Fortress stone {index}", *stone) for index, stone in enumerate(STONES))
    settings = Settings(shuffle=("Chest",), hints="mask")
    return Seed(world, 29, settings, PLACED, list(PLACED), [list(PLACED)], stones)


def spoken():
    """What the four stones say, in their order; the cell check goes by the location catalog's own name."""
    return [
        "They say Gerudo's Fortress hides the Small Key Ring (Gerudo Fortress).",
        f"They say {location_names()[CELL].name} holds the Small Key (Gerudo Fortress).",
        "They say inside Gerudo's Fortress holds something the hero cannot do without.",
        "They say searching Gerudo's Fortress would only waste the hero's time.",
    ]


def old_snapshot(log, seed):
    """``log`` as the generator wrote it before round 29.

    The jail key and its ring keep their logic names, each area its old name and every check its world name.
    """
    old_areas = {GROUNDS: "Gerudo's Fortress", CELLS: "the Thieves' Hideout"}
    saved = []
    for hint, stone in zip(log["hints"], seed.hints, strict=True):
        area = old_areas[stone.area]
        words = hint["text"].replace(FORTRESS_NAMES[RING], RING).replace(FORTRESS_NAMES[KEY], KEY)
        saved.append(hint | {"area": area, "text": words.replace(AREA_NAMES[stone.area], area)})
    own_names = {name: {"name": name, "where": "Gerudo Fortress", "oot_randomizer_name": ""} for name in PLACED}
    return log | {"item_names": {}, "hints": saved, "locations": own_names}


def write_seed(folder, log):
    """``log`` as a raw generator output: ``folder/spoiler.json`` alone, the file ``load_seed`` reads."""
    folder.mkdir(parents=True)
    (folder / "spoiler.json").write_text(json.dumps(log), encoding="utf-8")
    return folder


def test_the_grounds_and_cells_keep_distinct_fortress_labels_for_barren_and_required_hints():
    seed = fortress_seed()
    areas = [hints.hint_area(seed.world, region) for region in ("Gerudo Fortress", "Jail cell")]
    assert areas == [GROUNDS, CELLS]  # the logic keeps both keys, so what a hint selects does not change
    assert [hints.area_name(area) for area in areas] == list(AREA_NAMES.values())
    assert {hint["area"] for hint in spoiler(seed)["hints"]} == set(AREA_NAMES.values())


def test_new_seeds_name_the_fortress_in_the_spoiler_the_play_note_and_every_stone_archive(synthetic_romfs):
    seed = fortress_seed()
    log = spoiler(seed)
    assert log["item_names"] == FORTRESS_NAMES
    assert log["placements"] == PLACED and [hint["item"] for hint in log["hints"]] == [RING, KEY, KEY, None]
    note = play_note(seed, log)
    assert all(label in note for label in FORTRESS_NAMES.values())
    assert "Thieves Hideout" not in note
    # With the dump the stones take their item names from the game's own text; the spoiler reads the same.
    names, changes = hint_step(synthetic_romfs, seed, items.load())
    assert names == FORTRESS_NAMES
    assert spoiler(seed, names) == log
    assert set(changes) == {text.archive_path(language) for language in ("EUde", "USen")}
    dictionaries = zsdic.Dictionaries.from_romfs(synthetic_romfs)
    for path, transform in changes.items():
        source = dictionaries.decompress(path, (synthetic_romfs / path).read_bytes())
        messages = msbt.read(sarc.read(transform(source))[census.GOSSIP_MESSAGES]).messages
        assert [shown(messages[label]) for label in LABELS] == spoken(), path


def test_tracker_keeps_outside_and_inside_distinct_and_names_the_jail_key_and_ring(tmp_path):
    places = seeds.location_index()  # the generator's own world index
    assert [places[name].area for name in (CHEST, CELL)] == list(TRACKER_AREAS.values())
    loaded = load_seed(write_seed(tmp_path / "new", spoiler(fortress_seed())), index=lambda: places)
    areas = build_state(loaded, None, show_locations=True)["areas"]
    assert [area["name"] for area in areas] == list(TRACKER_AREAS.values())
    assert [(check["id"], check["item"], check["item_label"]) for area in areas for check in area["checks"]] == [
        (CHEST, RING, FORTRESS_NAMES[RING]),
        (CELL, KEY, FORTRESS_NAMES[KEY]),
    ]


def test_an_older_seed_keeps_its_own_names_and_marks_keep_their_location_ids(tmp_path):
    seed = fortress_seed()
    new = spoiler(seed)
    catalog = location_names()
    renamed = {CHEST: catalog[CHEST].name, CELL: catalog[CELL].name}
    places = seeds.location_index()
    for name, log, labels, item_labels in (
        ("old", old_snapshot(new, seed), {CHEST: CHEST, CELL: CELL}, {CHEST: RING, CELL: KEY}),
        ("new", new, renamed, {CHEST: FORTRESS_NAMES[RING], CELL: FORTRESS_NAMES[KEY]}),
    ):
        root = write_seed(tmp_path / name, log)
        original = (root / "spoiler.json").read_bytes()
        loaded = load_seed(root, index=lambda: places)
        assert [check.location for check in loaded.checks] == [CHEST, CELL]
        assert [check.label for check in loaded.checks] == [labels[CHEST], labels[CELL]]
        assert [check.item for check in loaded.checks] == [RING, KEY]
        assert [check.item_label for check in loaded.checks] == [item_labels[CHEST], item_labels[CELL]]
        # Current area labels may change; saved check/item labels and manual-mark identities do not.
        areas = build_state(loaded, None, marks=frozenset(PLACED))["areas"]
        assert [area["name"] for area in areas] == list(TRACKER_AREAS.values())
        rows = [row for area in areas for row in area["checks"]]
        assert [(row["id"], row["marked"]) for row in rows] == [(CHEST, True), (CELL, True)]
        assert (root / "spoiler.json").read_bytes() == original


def test_actorless_ring_preview_uses_the_approved_fortress_name_without_a_dump(tmp_path):
    assert text.item_names(tmp_path / "no-romfs", [RING], items.load()) == {RING: FORTRESS_NAMES[RING]}
