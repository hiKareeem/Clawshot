"""The excluded-locations picker: the bundled world's checks as choices, names left to the selected world."""

import pytest

from clawshot.app import schema, settings_payload, validate
from clawshot.census.definitions import non_check_names

KEY = "excluded_locations"
CHEST = "KF Kokiri Sword Chest"
SONG = "Song from Impa"  # Zelda's Lullaby, one of the twelve song checks


def picker() -> dict:
    return next(row for row in schema() if row["key"] == KEY)


@pytest.mark.parametrize("names", [[CHEST], (CHEST,)])
def test_list_or_tuple_of_names_validates_and_replays(names):
    settings = validate({KEY: names})
    assert settings.excluded_locations == (CHEST,)
    payload = settings_payload(settings)
    assert list(payload["values"][KEY]) == [CHEST]
    assert validate(text=payload["settings_string"]) == settings


@pytest.mark.parametrize("value", [CHEST, [1], None])
def test_names_must_be_a_list_of_strings(value):
    with pytest.raises(ValueError, match="Excluded locations must be a list of location names"):
        validate({KEY: value})


def test_unshuffled_progression_is_refused():
    with pytest.raises(ValueError, match="unshuffled progression"):
        validate({KEY: [SONG]})  # Chest only: the song check keeps Zelda's Lullaby


def test_gift_exclusions_check_expanded_gift_kinds_and_the_default_song_hold():
    values = {"shuffle": ["Chest", "Gift"], KEY: [SONG]}
    assert validate({**values, "songs": "anywhere"}).excluded_locations == (SONG,)
    with pytest.raises(ValueError, match="Excluded locations make this item pool impossible"):
        validate({**values, "songs": "song"})  # twelve songs held to twelve song checks, one now excluded


def test_realistic_gift_list_is_not_refused_for_gifts_that_stay_vanilla():
    # The bean seller is a "more" gift: it stays vanilla, so its shop-only bean needs no room on a shelf.
    frogs = [name for name in picker()["choices"] if name.startswith("ZR Frogs")]
    names = [*frogs, "Kak 100 Gold Skulltula Reward"]
    settings = validate({"shuffle": ["Chest", "Gift"], KEY: names})
    assert settings.excluded_locations == tuple(sorted(names))


@pytest.mark.parametrize("kinds", (["Chest"], ["Chest", "Gift"]))
def test_first_treasure_chest_game_prize_is_selectable_and_excludable_with_chest(kinds):
    prize = "Market Treasure Chest Game Reward"
    assert prize in picker()["choices"]
    assert validate({"shuffle": kinds, KEY: [prize]}).excluded_locations == (prize,)


def test_non_checks_are_not_offered_but_the_real_prizes_still_are():
    choices = set(picker()["choices"])
    assert choices.isdisjoint(non_check_names())
    assert {
        "DMC Deku Scrub",
        "LW Deku Scrub Near Bridge",
        "LW Deku Scrub Grotto Front",
        "Gerudo Valley Chest (TBox_Rupee_Red) [Adult]",
        "Kakariko Village Chest (TBox_Rupee_Purple) [Adult Alternative]",
        "Lost Wood Chest (TBox_Rupee_Purple)",
        "Market Treasure Chest Game Reward",
    } <= choices


def test_old_exclusion_can_still_round_trip_without_becoming_a_new_choice():
    name = "Goron City Chest (TBox_Rupee_Green)"
    assert name not in picker()["choices"]
    settings = validate({KEY: [name]})
    assert settings.excluded_locations == (name,)
    assert validate(text=settings_payload(settings)["settings_string"]) == settings


def test_permanently_held_progression_is_not_offered_but_native_junk_can_be_excluded():
    row = picker()
    held = "Kak Anju as Adult"
    assert held not in row["choices"]
    assert "Market Treasure Chest Game Room 1 Top" not in row["choices"]
    assert "Market Shooting Gallery Expert Reward" in row["choices"]
    with pytest.raises(ValueError, match="unshuffled progression.*Kak Anju as Adult"):
        validate({"shuffle": ["Chest", "Gift"], KEY: [held]})
