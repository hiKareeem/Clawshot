"""Observed Hammer floor access keeps King Dodongo's separate bomb-flower fight requirement."""

import pytest

from clawshot.world import ADULT, CHILD, load_world
from clawshot.world.rules import DAY


@pytest.fixture(scope="module")
def boss_world():
    return load_world({"shuffle_master_sword": True})


@pytest.mark.parametrize(
    "counts,age,expected",
    [
        ({"Megaton Hammer": 1, "Goron Bracelet": 1}, ADULT, True),
        ({"Megaton Hammer": 1, "Progressive Strength Upgrade": 2}, ADULT, True),
        ({"Megaton Hammer": 1}, ADULT, False),
        ({"Goron Bracelet": 1}, ADULT, False),
        ({"Progressive Strength Upgrade": 2}, ADULT, False),
        ({"Megaton Hammer": 1, "Goron Bracelet": 1}, CHILD, False),
        ({"Bomb Bag": 1, "Goron Bracelet": 1, "Progressive Strength Upgrade": 1, "Kokiri Sword": 1}, CHILD, True),
    ],
)
def test_floor_needs_no_trick_but_hammer_is_not_a_substitute_for_the_arena_bomb(counts, age, expected, boss_world):
    assert boss_world.settings["logic_dc_hammer_floor"] is False
    rule = next(event.rule for event in boss_world.events if event.name == "Defeat King Dodongo")
    assert rule(counts, age, DAY) is expected


def test_swordless_adult_hammer_and_arena_flower_lift_can_defeat_king_dodongo(boss_world):
    rule = next(event.rule for event in boss_world.events if event.name == "Defeat King Dodongo")
    counts = {"Megaton Hammer": 1, "Progressive Strength Upgrade": 2}
    assert "Master Sword" not in counts and "Biggoron Sword" not in counts and "Bomb Bag" not in counts
    assert rule(counts, ADULT, DAY)
    assert not rule({"Megaton Hammer": 1}, ADULT, DAY)
