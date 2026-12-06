import base64
import json
import tomllib
import zlib
from collections import Counter

import pytest
from test_generate import dungeon_world

from clawshot.__main__ import main
from clawshot.app import schema, validate
from clawshot.app.schema import METADATA_PATH
from clawshot.generate import FillError, Settings, generate, prepare, spoiler_json
from clawshot.generate.fill import _SHUFFLE_KINDS, _fast_start_kinds, validate_generation_settings
from clawshot.patch import make_seed

# A world whose translated defaults differ from the physical ones: prepare() must replace them.
PHYSICAL_SPEC = {
    "start": "Root",
    "goal": "True",
    "items": {"Big Poe": {}},
    "settings": {"big_poe_count": 10, "gerudo_fortress": "normal"},
    "regions": [
        {
            "name": "Root",
            "locations": {
                "Collector": {"rule": "(Big_Poe, big_poe_count)", "type": "Chest", "vanilla": "Big Poe"},
                "Fast Jail": {"rule": "gerudo_fortress == 'fast'", "type": "Chest", "vanilla": "Big Poe"},
            },
        }
    ],
}


def settings_string(payload):
    return "CS1." + base64.urlsafe_b64encode(zlib.compress(json.dumps(payload).encode())).decode().rstrip("=")


def test_string_round_trip_preserves_complete_settings_and_seed_behavior():
    original = Settings(
        shuffle=("Chest", "NPC"),
        dungeon_items="anywhere",
        logic={"free_time_travel": True, "age_return_guarantee": False, "nested": {"b": [1, False], "a": "é"}},
        fast_start=("mido", "intro"),
        areas=("Village",),
        goal="Sword",
        item_location_types={"Sword": ("NPC", "Chest")},
        exclusive_location_types=("NPC",),
    )
    restored = Settings.from_string(original.to_string())
    assert restored == original
    assert restored.to_string() == original.to_string()
    # Exercise an actual fill, not just a serialization echo.
    first = Settings(dungeon_items="anywhere", fast_start=())
    second = Settings.from_string(first.to_string())
    assert spoiler_json(generate(dungeon_world(), 7, first)) == spoiler_json(generate(dungeon_world(), 7, second))


def test_semantically_unordered_inputs_have_one_string():
    a = Settings(shuffle=("Shop", "Chest", "Shop"), logic={"b": {"z": 0, "a": 1}, "a": False})
    b = Settings(shuffle=("Chest", "Shop"), logic={"a": False, "b": {"a": 1, "z": 0}})
    assert a.to_string() == b.to_string()


@pytest.mark.parametrize("text", ["", "CS2", "CS1.!", "CS1.e30"])
def test_bad_version_or_corrupt_string_is_refused(text):
    with pytest.raises(ValueError):
        Settings.from_string(text)


@pytest.mark.parametrize("payload", [[], {"unknown": True}, {"logic": []}, {"shuffle": "Chest"}, {"goal": 1}])
def test_invalid_decoded_contract_is_refused(payload):
    data = zlib.compress(json.dumps(payload).encode())
    text = "CS1." + base64.urlsafe_b64encode(data).decode().rstrip("=")
    with pytest.raises(ValueError):
        Settings.from_string(text)


def test_print_settings_needs_no_dump_and_explicit_options_override_string(capsys):
    start = Settings(shuffle=("Chest", "Gift"), logic={"free_time_travel": True}, fast_start=("intro", "saria"))
    assert (
        main(
            [
                "--settings",
                start.to_string(),
                "--skip",
                "--logic",
                "age_return_guarantee=false",
                "--dungeon-items",
                "anywhere",
                "--songs",
                "anywhere",
                "--shop-prices",
                "affordable",
                "--no-cheap-deku-shield",
                "--print-settings",
            ]
        )
        == 0
    )
    chosen = Settings.from_string(capsys.readouterr().out.strip())
    assert chosen.shuffle == ("Chest", "Gift")
    assert chosen.fast_start == ()
    assert chosen.dungeon_items == "anywhere"
    assert chosen.logic == {"free_time_travel": True, "age_return_guarantee": False}
    assert chosen.songs == "anywhere"
    assert chosen.shop_prices == "affordable"
    assert chosen.cheap_deku_shield is False


def test_withdrawn_story_skip_is_refused_before_generation(capsys):
    message = "Skippable story dialogue isn't available yet"
    with pytest.raises(ValueError, match=message):
        Settings(skippable_story=True)
    with pytest.raises(SystemExit) as error:
        main(["--skippable-story", "--print-settings"])
    assert error.value.code == 2
    assert message in capsys.readouterr().err


@pytest.mark.parametrize("enabled", [False, True])
def test_old_story_skip_strings_are_refused_only_when_enabled(enabled):
    payload = {"skippable_story": enabled, "fast_start": ["kaepora"]}
    text = "CS1." + base64.urlsafe_b64encode(zlib.compress(json.dumps(payload).encode())).decode().rstrip("=")
    if enabled:
        with pytest.raises(ValueError, match="Skippable story dialogue isn't available yet"):
            Settings.from_string(text)
    else:
        restored = Settings.from_string(text)
        assert restored.fast_start == ("kaepora",)
        assert restored.skippable_story is False


def test_big_poe_and_fortress_defaults_are_native_and_keep_existing_strings():
    default = Settings()
    assert (default.big_poe_count, default.gerudo_fortress) == (5, "normal")
    assert not {"big_poe_count", "gerudo_fortress"} & default.as_dict().keys()
    assert Settings(big_poe_count=5, gerudo_fortress="normal").to_string() == default.to_string() == "CS1"
    assert Settings.from_string("CS1") == default


@pytest.mark.parametrize("count", [1, 9])
@pytest.mark.parametrize("mode", ["normal", "fast"])
def test_big_poe_boundaries_and_fortress_modes_replay_through_cli_string_and_app(count, mode, capsys):
    assert main(["--big-poe-count", str(count), "--gerudo-fortress", mode, "--print-settings"]) == 0
    text = capsys.readouterr().out.strip()
    chosen = Settings.from_string(text)
    assert chosen == Settings(big_poe_count=count, gerudo_fortress=mode)
    assert chosen.to_string() == text
    assert validate({"big_poe_count": count, "gerudo_fortress": mode}).to_string() == text
    # Explicit options override a settings string's values.
    assert main(["--settings", text, "--big-poe-count", "5", "--gerudo-fortress", "normal", "--print-settings"]) == 0
    assert capsys.readouterr().out.strip() == "CS1"


@pytest.mark.parametrize("value", [0, 10, -1, True, False, "5", 5.0, None])
def test_unsupported_big_poe_count_is_refused(value):
    with pytest.raises(ValueError, match="big_poe_count must be an integer from 1 to 9"):
        Settings(big_poe_count=value)


@pytest.mark.parametrize("value", ["open", "Fast", "", None, True, ["fast"]])
def test_unsupported_fortress_mode_is_refused(value):
    with pytest.raises(ValueError, match="gerudo_fortress must be 'normal' or 'fast'"):
        Settings(gerudo_fortress=value)


@pytest.mark.parametrize(
    "payload",
    [
        {"big_poe_count": 0},
        {"big_poe_count": 10},
        {"big_poe_count": True},
        {"big_poe_count": 5.0},
        {"gerudo_fortress": "open"},
    ],
)
def test_unsupported_values_in_a_settings_string_are_refused(payload):
    with pytest.raises(ValueError, match=next(iter(payload))):
        Settings.from_string(settings_string(payload))


@pytest.mark.parametrize(
    "args, message",
    [
        (["--big-poe-count", "0"], "big_poe_count must be an integer from 1 to 9"),
        (["--big-poe-count", "10"], "big_poe_count must be an integer from 1 to 9"),
        (["--big-poe-count", "five"], "--big-poe-count"),
        (["--gerudo-fortress", "open"], "--gerudo-fortress"),
    ],
)
def test_cli_refuses_unsupported_values_before_generation(args, message, capsys):
    with pytest.raises(SystemExit) as error:
        main([*args, "--print-settings"])
    assert error.value.code == 2
    assert message in capsys.readouterr().err


@pytest.mark.parametrize("count", [1, 5, 9])
def test_world_reads_the_physical_big_poe_count_not_its_translated_default(count):
    effective, world = prepare(PHYSICAL_SPEC, Settings(big_poe_count=count))  # 5 is Settings()' own default
    rule = world.locations["Collector"].rule
    assert world.settings["big_poe_count"] == count
    assert not rule(Counter({"Big Poe": count - 1}), "adult", 1)
    assert rule(Counter({"Big Poe": count}), "adult", 1)
    assert "big_poe_count" not in effective.logic  # the effective string replays through the top-level field
    _, replay = prepare(PHYSICAL_SPEC, Settings.from_string(effective.to_string()))
    assert replay.settings["big_poe_count"] == count


@pytest.mark.parametrize("mode", ["normal", "fast"])
def test_world_reads_the_physical_fortress_mode(mode):
    effective, world = prepare(PHYSICAL_SPEC, Settings(gerudo_fortress=mode))
    assert world.settings["gerudo_fortress"] == mode
    assert world.locations["Fast Jail"].rule.always is (mode == "fast")
    assert "gerudo_fortress" not in effective.logic
    _, replay = prepare(PHYSICAL_SPEC, Settings.from_string(effective.to_string()))
    assert replay.settings["gerudo_fortress"] == mode


@pytest.mark.parametrize(
    "physical, logic",
    [
        ({}, {"big_poe_count": 10}),  # the translated N64 default is not a game the seed patches
        ({"big_poe_count": 3}, {"big_poe_count": 5}),
        ({"big_poe_count": 1}, {"big_poe_count": True}),
        ({}, {"big_poe_count": 5.0}),
        ({"gerudo_fortress": "fast"}, {"gerudo_fortress": "normal"}),
        ({}, {"gerudo_fortress": "fast"}),
    ],
)
def test_raw_logic_override_cannot_contradict_the_physical_setting(physical, logic):
    with pytest.raises(FillError, match=f"{next(iter(logic))} logic must agree"):
        prepare(PHYSICAL_SPEC, Settings(**physical, logic=logic))


def test_raw_logic_override_may_repeat_the_physical_setting():
    selected = Settings(big_poe_count=3, gerudo_fortress="fast", logic={"big_poe_count": 3, "gerudo_fortress": "fast"})
    _, world = prepare(PHYSICAL_SPEC, selected)
    assert (world.settings["big_poe_count"], world.settings["gerudo_fortress"]) == (3, "fast")


@pytest.mark.parametrize(
    "kind",
    [
        "SilverRupee",
        "DungeonReward",
        "GS Token",
        "Beehive",
        "Collectable",
        "Crate",
        "FlyingPot",
        "GrottoScrub",
        "HintStone",
        "MaskShop",
        "Pot",
        "RupeeTower",
        "SmallCrate",
        "Wonderitem",
        "Unknown",
        "",
    ],
)
def test_unsupported_shuffle_is_refused_when_making_a_native_seed(kind, tmp_path):
    # Reading an older or hand-written recipe must remain possible for the tracker.
    settings = Settings.from_string(settings_string({"shuffle": ["Chest", kind]}))
    with pytest.raises(FillError) as error:
        make_seed(tmp_path / "unread-romfs", 0, settings, spec={})
    message = str(error.value)
    assert repr(kind) in message
    assert "is not a supported option" in message


@pytest.mark.parametrize("names", [("unknown",), ("intro", "unknown"), ("mido", "unknown")])
def test_unknown_fast_start_is_refused_only_when_making_a_native_seed(names, tmp_path):
    settings = Settings.from_string(settings_string({"fast_start": list(names)}))
    with pytest.raises(FillError, match="'unknown' is not a supported option"):
        make_seed(tmp_path / "unread-romfs", 0, settings, spec={})


def test_native_refuses_silver_shuffle_before_patch_steps_or_source_reads(monkeypatch, tmp_path):
    def unexpected(*args, **kwargs):
        pytest.fail("unsupported shuffle reached a patch step or census read")

    monkeypatch.setattr("clawshot.patch.census_definitions.load", unexpected)
    settings = Settings(shuffle=("Chest", "SilverRupee"))
    with pytest.raises(FillError, match="shuffle value 'SilverRupee' is not a supported option"):
        make_seed(tmp_path / "unread-romfs", 0, settings, extra_steps=(unexpected,))


@pytest.mark.parametrize("field", ["shuffle", "fast_start"])
def test_public_app_choices_match_native_generation_policy(field):
    metadata = tomllib.loads(METADATA_PATH.read_text(encoding="utf-8"))
    offered = next(row["choices"] for row in schema() if row["key"] == field)
    assert set(metadata[field]["choices"]) == set(offered)
    if field == "shuffle":
        internal = {"NPC", "Song", "Cutscene", "Boss", "Missable"}
        admitted = _SHUFFLE_KINDS
    else:
        internal = {"mido", "forest_exit"}
        admitted = _fast_start_kinds()
    assert admitted - internal == set(offered)
    for choice in offered:
        selected = ("Chest", choice) if field == "shuffle" else (choice,)
        validate_generation_settings(Settings(**{field: selected}))
