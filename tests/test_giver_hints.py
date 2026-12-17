"""Seed-derived static dialogue: starting tools, slices, bounded pages and explicit missing-label refusal."""

from dataclasses import replace

import pytest

from clawshot.formats import msbt, sarc
from clawshot.generate import Seed, Settings, prepare
from clawshot.patch import items, text
from clawshot.patch.plan import PatchError
from clawshot.world.load import load_spec


@pytest.fixture(scope="module")
def world():
    return prepare(load_spec(), Settings())[1]


def archive():
    files = {}
    for file, labels in (
        (text.DIARY_MESSAGES, text.DIARY_LABELS),
        (text.MALON_MESSAGES, text.MALON_LABELS),
        (text.FROG_MESSAGES, (text.FROG_LABEL, "Talk_19")),
        (text.ALTAR_MESSAGES, (text.ALTAR_LABEL,)),
    ):
        messages = {label: [msbt.Tag(1, 2), msbt.Tag(0, 0, b"synthetic ruby"), "Native fixture"] for label in labels}
        messages["Unrelated"] = ["Unchanged fixture"]
        files[file] = msbt.write(msbt.Msbt(messages, buckets=3))
    files["Unrelated.bin"] = b"unchanged"
    return sarc.write(files)


def transform(tmp_path, world, placements, *, start=(), shuffled=(), settings=None, custom_names=None, spheres=None):
    (tmp_path / "Mals").mkdir(exist_ok=True)
    (tmp_path / text.archive_path("Synthetic")).touch()
    seed = Seed(
        replace(world, start_items=tuple(start)),
        25050001,
        settings or Settings(),
        placements,
        list(shuffled),
        [list(placements)] if spheres is None else spheres,
    )
    return text.giver_hint_changes(tmp_path, seed, items.load(), custom_names=custom_names)[
        text.archive_path("Synthetic")
    ]


def shown(files, file, label):
    return " ".join(part.replace("\n", " ") for part in msbt.read(files[file]).messages[label] if isinstance(part, str))


@pytest.mark.parametrize("tool", ["Hookshot", "Longshot", "Progressive Hookshot"])
def test_starting_tool_is_not_redirected_to_a_remaining_copy(tmp_path, world, tool):
    patch = transform(tmp_path, world, {"KF Kokiri Sword Chest": "Progressive Hookshot"}, start=(tool,))
    files = sarc.read(patch(archive()))
    for label in text.DIARY_LABELS:
        assert "begin this seed with a Hookshot upgrade" in shown(files, text.DIARY_MESSAGES, label)
        assert "Kokiri" not in shown(files, text.DIARY_MESSAGES, label)


def test_diary_without_a_tool_source_never_preserves_a_vanilla_grave_claim(tmp_path, world):
    files = sarc.read(transform(tmp_path, world, {})(archive()))
    for label in text.DIARY_LABELS:
        assert "No Hookshot upgrade is placed" in shown(files, text.DIARY_MESSAGES, label)


def test_diary_without_a_tool_source_only_describes_the_shuffled_areas_in_a_slice(tmp_path):
    settings, world = prepare(
        load_spec(),
        Settings(areas=("KokiriForest", "LostWood", "InsideTheDekuTree"), goal="'Defeat Queen Gohma'"),
    )
    files = sarc.read(transform(tmp_path, world, {}, settings=settings)(archive()))
    for label in text.DIARY_LABELS:
        assert shown(files, text.DIARY_MESSAGES, label) == "No Hookshot upgrade is placed in the shuffled areas."


def test_unshuffled_previews_and_already_covered_altar_stay_native(tmp_path, world):
    before = sarc.read(archive())
    settings = Settings(dungeon_rewards=True, door_of_time="open", logic={"free_time_travel": True})
    patch = transform(tmp_path, world, {}, settings=settings)
    after = sarc.read(patch(archive()))
    for file in (text.MALON_MESSAGES, text.FROG_MESSAGES, text.ALTAR_MESSAGES):
        assert after[file] == before[file]


@pytest.mark.parametrize("owned", [False, True])
def test_count_bridge_altar_names_the_instrument_for_its_closed_door(tmp_path, world, owned):
    (tmp_path / "Mals").mkdir()
    path = text.archive_path("Synthetic")
    (tmp_path / path).touch()
    seed = Seed(world, 1, Settings(bridge="stones", bridge_count=3, dungeon_rewards=owned), {}, [], [])
    files = sarc.read(text.static_hint_changes(tmp_path, seed, items.load())[path](archive()))
    message = shown(files, text.ALTAR_MESSAGES, text.ALTAR_LABEL)
    assert ("either ocarina" in message) is not owned
    assert ("the Ocarina of Time" in message) is owned
    assert ("visit the moat" in message) is not owned
    assert "Song of Time" in message and "Rainbow Bridge: own 3 Spiritual Stones." in message
    if not owned:
        assert not text.static_hint_changes(tmp_path, replace(seed, settings=Settings()), items.load())


def test_diary_selection_is_stable_and_names_an_area_not_a_tier_or_check(tmp_path, world):
    # The later Graveyard copy sorts first; the stored logic spheres decide the clue.
    placements = {"KF Kokiri Sword Chest": "Progressive Hookshot", "Graveyard Dampe Race Hookshot Chest": "Hookshot"}
    spheres = [["KF Kokiri Sword Chest"], ["Graveyard Dampe Race Hookshot Chest"]]
    forward = transform(tmp_path, world, placements, spheres=spheres)(archive())
    backward = transform(tmp_path, world, dict(reversed(list(placements.items()))), spheres=spheres)(archive())
    assert forward == backward
    files = sarc.read(forward)
    for label in text.DIARY_LABELS:
        clue = shown(files, text.DIARY_MESSAGES, label)
        assert "Kokiri" in clue and "Graveyard" not in clue
        assert "Chest" not in clue and "Longshot" not in clue


@pytest.mark.parametrize(
    "file,label",
    [
        (text.DIARY_MESSAGES, "Talk_02"),
        (text.MALON_MESSAGES, "Talk_06"),
        (text.FROG_MESSAGES, "Talk_23"),
        (text.ALTAR_MESSAGES, text.ALTAR_LABEL),
    ],
)
def test_a_missing_selected_label_refuses_instead_of_leaving_a_native_claim(tmp_path, world, file, label):
    selected = {"Song from Malon": "Synthetic prize", "ZR Frogs Ocarina Game": "Synthetic prize"}
    patch = transform(
        tmp_path,
        world,
        selected,
        shuffled=tuple(selected),
        settings=Settings(door_of_time="open", logic={"free_time_travel": True}),
    )
    files = sarc.read(archive())
    document = msbt.read(files[file])
    del document.messages[label]
    files[file] = msbt.write(document)
    with pytest.raises(PatchError, match=label):
        patch(sarc.write(files))


def test_custom_giver_previews_name_the_location_not_a_global_foreign_item(tmp_path, world):
    placements = {"Song from Malon": "Archipelago Item", "ZR Frogs Ocarina Game": "Archipelago Item"}
    patch = transform(
        tmp_path,
        world,
        placements,
        shuffled=tuple(placements),
        custom_names={"Song from Malon": "Alice's Morph Ball", "ZR Frogs Ocarina Game": "Bob's Power Beam"},
    )
    files = sarc.read(patch(archive()))
    for label in text.MALON_LABELS:
        line = shown(files, text.MALON_MESSAGES, label)
        assert "Alice's Morph Ball" in line and "Bob's Power Beam" not in line
    line = shown(files, text.FROG_MESSAGES, text.FROG_LABEL)
    assert "Bob's Power Beam" in line and "Alice's Morph Ball" not in line
