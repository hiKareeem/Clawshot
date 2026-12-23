"""Generator Defaults stay byte-compatible; only fresh Recommended selects any-size fishing."""

from dataclasses import fields, replace

import pytest

from clawshot.__main__ import main
from clawshot.app.schema import presets, settings_payload, validate
from clawshot.generate import Settings, generate, prepare
from clawshot.settings import DEFAULTS
from clawshot.world.load import load_spec
from clawshot.world.search import reachable

FIELD = "fishing_prize_any_size"


def test_defaults_old_strings_and_spoiler_settings_keep_their_bytes(capsys):
    assert DEFAULTS[FIELD] is False and Settings().fishing_prize_any_size is False
    assert Settings().to_string() == "CS1"
    assert FIELD not in Settings().as_dict()
    assert Settings.from_string("CS1") == Settings()
    assert main(["--no-fishing-prize-any-size", "--print-settings"]) == 0
    assert capsys.readouterr().out.strip() == "CS1"


def test_cli_setting_round_trips_and_explicit_off_overrides_an_on_string(capsys):
    assert main(["--fishing-prize-any-size", "--print-settings"]) == 0
    text = capsys.readouterr().out.strip()
    enabled = Settings.from_string(text)
    assert enabled == Settings(fishing_prize_any_size=True)
    assert enabled.as_dict()[FIELD] is True and enabled.to_string() == text
    assert main(["--settings", text, "--no-fishing-prize-any-size", "--print-settings"]) == 0
    assert capsys.readouterr().out.strip() == "CS1"


def test_options_added_after_0_3_16_do_not_shift_positional_settings():
    names = [f.name for f in fields(Settings) if not f.kw_only]
    assert names[names.index("big_poe_count") + 1] == "hints"
    assert not {FIELD, "expensive_merchants", "merchant_prices"} & set(names)


@pytest.mark.parametrize("value", [0, 1, None, "false", [], {}])
def test_nonboolean_values_are_refused_by_api_app_and_shared_settings(value):
    from test_master_sword_settings import _encode

    with pytest.raises(ValueError, match=FIELD):
        Settings(fishing_prize_any_size=value)
    with pytest.raises(ValueError, match="must be a boolean"):
        validate({FIELD: value})
    with pytest.raises(ValueError, match=FIELD):
        Settings.from_string(_encode({FIELD: value}))


def test_recommended_opts_in_but_defaults_and_defaults_based_recipes_do_not():
    available = {preset["id"]: preset for preset in presets()}
    assert available["recommended"]["values"][FIELD] is True
    assert available["defaults"]["values"][FIELD] is False
    for settings in (
        Settings(shuffle=("Chest", "Shop", "Gift", "Scrub", "BossHeart", "Token", "Freestanding")),
        Settings(big_poe_count=1, gerudo_fortress="fast", shop_prices="affordable", scrub_prices="fixed"),
    ):
        assert settings.fishing_prize_any_size is False
        assert Settings.from_string(settings.to_string()) == settings
        assert FIELD not in settings.as_dict()


def test_app_boolean_replays_without_requiring_gift_shuffle_or_changing_logic():
    enabled = validate({FIELD: True, "shuffle": ["Chest"]})
    payload = settings_payload(enabled)
    assert payload["values"][FIELD] is True
    assert validate(payload["values"]) == enabled
    assert validate(text=payload["settings_string"]) == enabled
    spec = load_spec()
    before_settings, before = prepare(spec, Settings())
    after_settings, after = prepare(spec, replace(before_settings, fishing_prize_any_size=True))
    assert after_settings.fishing_prize_any_size is True
    assert before.settings == after.settings
    for inventory in ((), ("Ocarina of Time", "Zeldas Lullaby"), tuple(before.items) * 4):
        original = reachable(before, inventory)
        changed = reachable(after, inventory)
        assert changed.reached == original.reached
        assert changed.locations() == original.locations()
        assert changed.counts == original.counts


def test_the_setting_changes_neither_placements_hints_nor_spheres():
    spec = load_spec()
    settings = Settings(
        areas=("KokiriForest", "LostWood", "InsideTheDekuTree"),
        goal="'Defeat Queen Gohma'",
    )
    original = generate(spec, 7, settings)
    enabled = generate(spec, 7, replace(settings, fishing_prize_any_size=True))
    assert enabled.placements == original.placements
    assert enabled.shuffled == original.shuffled
    assert enabled.spheres == original.spheres
    assert enabled.hints == original.hints
