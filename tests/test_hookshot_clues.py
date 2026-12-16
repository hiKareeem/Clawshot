"""The diary and both adult Sheik surfaces direct players to the same reachable copy."""

from dataclasses import replace

import pytest
from test_giver_hints import archive as giver_archive
from test_giver_hints import shown
from test_giver_hints import world as world
from test_sheik_text import archive as sheik_archive

from clawshot import patch
from clawshot.formats import msbt, sarc
from clawshot.generate import Seed, Settings
from clawshot.generate.names import load as location_names
from clawshot.patch import items, text

EARLY = "KF Kokiri Sword Chest"
LATE = "Graveyard Dampe Race Hookshot Chest"


def clue_seed(world, placements, spheres, *, start=()):
    return Seed(replace(world, start_items=tuple(start)), 29, Settings(), placements, list(placements), spheres)


def both_clues(tmp_path, seed):
    (tmp_path / "Mals").mkdir(exist_ok=True)
    path = text.archive_path("Synthetic")
    (tmp_path / path).touch()
    original = sarc.write({**sarc.read(giver_archive()), **sarc.read(sheik_archive())})
    diary = text.giver_hint_changes(tmp_path, seed, items.load())[path]
    sheik = patch.hookshot_hint_step(tmp_path, seed)[path]
    files = sarc.read(sheik(diary(original)))
    diary_lines = [shown(files, text.DIARY_MESSAGES, label) for label in text.DIARY_LABELS]
    repeats = msbt.read(files[text.SHEIK_MESSAGES]).messages
    arrival = msbt.read(files[text.SHEIK_ARRIVAL_MESSAGES]).messages
    sheik_lines = [msbt.plain(repeats[label]) for label in text.SHEIK_TOOL_LABELS]
    sheik_lines.append(msbt.plain(arrival["Dm_TimeTemple_0055_0025"]))
    return diary_lines, [" ".join(line.split()) for line in sheik_lines]


@pytest.mark.parametrize(
    "first,second",
    [("Hookshot", "Hookshot"), ("Progressive Hookshot", "Progressive Hookshot"), ("Progressive Hookshot", "Hookshot")],
)
def test_both_clues_use_earliest_sphere_not_alphabetical_check_or_display(tmp_path, world, first, second):
    seed = clue_seed(world, {LATE: second, EARLY: first}, [[EARLY], [LATE]])
    before = dict(seed.placements)
    diary, sheik = both_clues(tmp_path, seed)
    expected = location_names()[EARLY].name
    assert all("Kokiri" in line and "Graveyard" not in line for line in diary), diary
    assert all(expected in line and "Graveyard" not in line for line in sheik), sheik
    assert seed.placements == before


def test_direct_tool_directions_use_the_checks_number_but_the_diary_keeps_the_region(tmp_path, world):
    # A synthetic external placement, not an extension of the rupee palette.
    source = "ZF Lakebed Ring Green Rupee (5767588505352617062)"
    diary, sheik = both_clues(tmp_path, clue_seed(world, {source: "Hookshot"}, [[source]]))
    assert all("Fountain" in line and "Rupee" not in line for line in diary), diary
    assert all(line == "Seek the Hookshot at ZF Lakebed Ring Green Rupee 6." for line in sheik), sheik


def test_same_sphere_tie_uses_internal_location_id_under_reversed_input_order(tmp_path, world):
    placements = {EARLY: "Hookshot", LATE: "Progressive Hookshot"}
    first = both_clues(tmp_path, clue_seed(world, placements, [[EARLY, LATE]]))
    second = both_clues(tmp_path, clue_seed(world, dict(reversed(list(placements.items()))), [[LATE, EARLY]]))
    assert first == second
    diary, sheik = first
    expected = location_names()[LATE].name
    assert all("Graveyard" in line for line in diary), diary
    assert all(expected in line for line in sheik), sheik


@pytest.mark.parametrize("spheres", [[], [[EARLY]]])
def test_unranked_or_unreachable_copies_get_neutral_directions_not_false_absence(tmp_path, world, spheres):
    seed = clue_seed(world, {EARLY: "Bow", LATE: "Progressive Hookshot"}, spheres)
    diary, sheik = both_clues(tmp_path, seed)
    for line in [*diary, *sheik]:
        assert "Choose your next destination with care" in line
        assert "No Hookshot" not in line and "Graveyard" not in line


def test_a_lone_placed_longshot_is_not_a_hookshot_clue_target(tmp_path, world):
    diary, sheik = both_clues(tmp_path, clue_seed(world, {LATE: "Longshot"}, [[LATE]]))
    assert all("No Hookshot upgrade is placed" in line for line in diary), diary
    assert all("Graveyard" not in line and "Hookshot" not in line for line in sheik), sheik


@pytest.mark.parametrize("tool", ["Hookshot", "Longshot", "Progressive Hookshot"])
def test_starting_tool_keeps_existing_notice_and_neutral_sheik_directions(tmp_path, world, tool):
    seed = clue_seed(world, {LATE: "Progressive Hookshot"}, [[LATE]], start=(tool,))
    diary, sheik = both_clues(tmp_path, seed)
    assert all("begin this seed with a Hookshot upgrade" in line for line in diary), diary
    assert all("Choose your next destination with care" in line and "Graveyard" not in line for line in sheik), sheik
