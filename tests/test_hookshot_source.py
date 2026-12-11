"""The one choice of Hookshot location that Sheik's and the diary's clue share: the copy the search reaches first."""

from dataclasses import replace

import pytest

from clawshot.generate import Seed, Settings, hints
from clawshot.generate.fill import check_beatable
from clawshot.generate.names import load as location_names
from clawshot.world import build_world

ITEMS = {"Progressive Hookshot": {}, "Hookshot": {}, "Longshot": {"class": "normal"}, "Bow": {}}
# Two of the world's real checks whose player-facing names sort the other way round from their ids.
FIRST_ID, LAST_ID = "Deku Tree Map Chest", "Deku Tree Queen Gohma Heart"


def seed_of(chests: dict[str, tuple[str, str]], *, start: tuple[str, ...] = ()) -> Seed:
    """A seed whose chests all stand at the start: ``chests`` maps each chest's id to its rule and its item, in
    world order, with the spheres the beatability search gives them."""
    locations = {name: {"type": "Chest", "rule": rule} for name, (rule, _) in chests.items()}
    spec = {
        "start": "Root",
        "goal": "True",
        "items": ITEMS,
        "regions": [{"name": "Root", "locations": locations}],
    }
    world = replace(build_world(spec), start_items=start)
    placements = {name: item for name, (_, item) in chests.items()}
    return Seed(world, 29, Settings(), placements, list(placements), check_beatable(world, placements))


def test_the_first_reachable_copy_is_named_not_an_earlier_id_that_needs_it():
    # The loft opens only with the free chest's copy: a player sent there looks for a second copy, late.
    seed = seed_of({"A Loft": ("Progressive_Hookshot", "Hookshot"), "Z Free": ("True", "Progressive Hookshot")})
    assert seed.spheres == [["Z Free"], ["A Loft"]]
    assert hints.hookshot_location(seed) == "Z Free"


def test_the_first_reachable_copy_is_named_not_an_earlier_player_facing_name():
    # Sorting every copy by the name the player sees picks the later chest: "Deku Tree: Queen Gohma Boss Pickup"
    # sorts before the free chest's "Deku Tree: Vine Wall Chest".
    seed = seed_of({FIRST_ID: ("True", "Progressive Hookshot"), LAST_ID: ("Progressive_Hookshot", "Hookshot")})
    names = location_names()
    assert names[LAST_ID].name < names[FIRST_ID].name
    assert seed.spheres == [[FIRST_ID], [LAST_ID]]
    assert hints.hookshot_location(seed) == FIRST_ID


def test_a_tie_in_one_sphere_goes_to_the_earlier_id_whatever_the_order():
    # Both are free, so one sphere holds them, and their player-facing names sort the other way round.
    chests = {FIRST_ID: ("True", "Progressive Hookshot"), LAST_ID: ("True", "Hookshot")}
    forward = seed_of(chests)
    backward = seed_of(dict(reversed(list(chests.items()))))  # the other world, placements and sphere order
    assert forward.spheres == [[FIRST_ID, LAST_ID]]
    assert backward.spheres == [[LAST_ID, FIRST_ID]]
    assert hints.hookshot_location(forward) == FIRST_ID
    assert hints.hookshot_location(backward) == FIRST_ID


def test_selecting_leaves_the_placements_and_the_spheres_as_they_were():
    seed = seed_of({FIRST_ID: ("True", "Hookshot"), LAST_ID: ("True", "Progressive Hookshot")})
    seed = replace(seed, spheres=[list(reversed(seed.spheres[0]))])
    before = list(seed.placements.items()), [list(sphere) for sphere in seed.spheres]
    assert before == ([(FIRST_ID, "Hookshot"), (LAST_ID, "Progressive Hookshot")], [[LAST_ID, FIRST_ID]])
    assert hints.hookshot_location(seed) == FIRST_ID
    assert (list(seed.placements.items()), seed.spheres) == before


@pytest.mark.parametrize("item", ["Hookshot", "Progressive Hookshot"])
def test_both_hookshot_items_are_sources(item):
    assert hints.hookshot_location(seed_of({"A Free": ("True", item)})) == "A Free"


def test_a_lone_longshot_names_no_source():
    seed = seed_of({"A Free": ("True", "Longshot")})
    assert seed.spheres == [["A Free"]]
    assert hints.hookshot_location(seed) is None


def test_a_placed_longshot_is_never_the_source():
    # One Longshot is reached before the Hookshot and one beside it, each with the earlier id.
    seed = seed_of(
        {
            "A Free Longshot": ("True", "Longshot"),
            "B Free Bow": ("True", "Bow"),
            "Y Locked Longshot": ("Bow", "Longshot"),
            "Z Locked Hookshot": ("Bow", "Progressive Hookshot"),
        }
    )
    free, locked = seed.spheres
    assert free == ["A Free Longshot", "B Free Bow"]
    assert locked == ["Y Locked Longshot", "Z Locked Hookshot"]
    assert hints.hookshot_location(seed) == "Z Locked Hookshot"


@pytest.mark.parametrize("tool", ["Hookshot", "Longshot", "Progressive Hookshot"])
def test_a_starting_tool_leaves_no_source_to_name(tool):
    seed = seed_of({"A Free": ("True", "Progressive Hookshot")}, start=(tool,))
    assert seed.spheres == [["A Free"]]
    assert hints.hookshot_location(seed) is None


def test_a_seed_without_spheres_names_no_source():
    # A multiworld's seed carries placements chosen elsewhere and no beatability spheres.
    seed = replace(seed_of({"A Free": ("True", "Progressive Hookshot")}), spheres=[])
    assert hints.hookshot_location(seed) is None


def test_copies_out_of_reach_name_no_source():
    seed = seed_of({"A Locked": ("Bow", "Progressive Hookshot"), "B Locked": ("Bow", "Hookshot")})
    assert seed.spheres == []
    assert hints.hookshot_location(seed) is None


def test_a_copy_out_of_reach_does_not_replace_the_reachable_one():
    seed = seed_of(
        {
            "A Locked": ("Bow", "Progressive Hookshot"),
            "M Free": ("True", "Hookshot"),
            "Z Locked": ("Bow", "Progressive Hookshot"),
        }
    )
    assert seed.spheres == [["M Free"]]
    assert hints.hookshot_location(seed) == "M Free"
