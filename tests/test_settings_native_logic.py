"""Public native seeds cannot claim unimplemented access modes."""

import json

import pytest

from clawshot.__main__ import main
from clawshot.app.schema import validate
from clawshot.generate import Settings, prepare
from clawshot.patch import make_seed
from clawshot.settings import validate_logic_overrides
from clawshot.world import load_spec

SPEC = load_spec()
DEFAULT_LOGIC = {**SPEC.get("settings", {}), **SPEC.get("tricks", {}), **SPEC.get("flags", {})}
SUPPORTED_BOOLEAN_KEYS = {"free_time_travel", "age_return_guarantee", "keysanity", "skip_mido"}
SUPPORTED_BOOLEAN_KEYS.add("bombs_without_bracelet")
UNPAIRED = [
    (name, not value)
    for name, value in sorted(DEFAULT_LOGIC.items())
    if type(value) is bool and name not in SUPPORTED_BOOLEAN_KEYS
] + [
    ("open_kakariko", "open"),
    ("gerudo_fortress", "open"),
    ("gerudo_fortress", "fast"),
    ("scarecrow_behavior", "free"),
    ("starting_age", "adult"),
    ("starting_tod", "midnight"),
    ("open_door_of_time", "open"),
    ("future_oot_access_mode", True),
]


@pytest.mark.parametrize("name,value", UNPAIRED)
@pytest.mark.parametrize("entrypoint", ["cli", "settings_string", "app", "native_seed"])
def test_unpaired_access_override_is_refused_at_every_native_boundary(name, value, entrypoint, capsys, tmp_path):
    logic = {name: value}
    if entrypoint in ("cli", "settings_string"):
        args = (
            ["--logic", f"{name}={json.dumps(value)}"]
            if entrypoint == "cli"
            else ["--settings", Settings(logic=logic).to_string()]
        )
        with pytest.raises(SystemExit) as error:
            main([*args, "--print-settings"])
        assert error.value.code == 2
        message = capsys.readouterr().err
    else:
        with pytest.raises(ValueError) as error:
            if entrypoint == "app":
                validate({"logic": logic})
            else:
                # Refusal must precede opening a dump or attempting generation.
                make_seed(tmp_path / "not-a-dump", 1, Settings(logic=logic))
        message = str(error.value)
    assert name in message
    assert "isn't supported in the remake yet" in message
    assert "no game change" in message


@pytest.mark.parametrize(
    "values,name,expected",
    [
        ({"logic": {"free_time_travel": True}}, "free_time_travel", True),
        ({"logic": {"age_return_guarantee": False}}, "age_return_guarantee", False),
        ({"dungeon_items": "anywhere", "logic": {"keysanity": True}}, "keysanity", True),
        ({"dungeon_items": "all_anywhere"}, "keysanity", True),
        ({"forest": "closed_deku", "logic": {"open_forest": "closed_deku"}}, "open_forest", "closed_deku"),
        ({"forest": "open", "logic": {"open_forest": "open"}}, "open_forest", "open"),
        ({"forest": "open", "logic": {"skip_mido": True}}, "skip_mido", True),
        (
            {"door_of_time": "song_only", "logic": {"door_of_time": "song_only", "free_time_travel": True}},
            "door_of_time",
            "song_only",
        ),
        (
            {"door_of_time": "open", "logic": {"door_of_time": "open", "free_time_travel": True}},
            "door_of_time",
            "open",
        ),
    ],
)
def test_supported_access_modes_still_compile_to_the_selected_world(values, name, expected):
    selected = validate(values)
    _, world = prepare(load_spec(), selected)
    assert world.settings[name] == expected


@pytest.mark.parametrize("mode", ["closed", "song_only", "open"])
def test_effective_door_recipe_rebuilds_the_current_worlds_return_kit(mode):
    effective, _ = prepare(load_spec(), Settings(door_of_time=mode, logic={"free_time_travel": True}))
    current = load_spec()
    table = current["settings"]
    inventory = dict(table["age_return_door_inventory"].get(mode, table["age_return_fill_inventory"]))
    inventory["Bomb Bag"] = 1  # a newer world version requires an additional mandatory item
    families = [*table["age_return_door_families"].get(mode, table["age_return_fill_families"]), "Bomb Bag"]
    if mode == "closed":
        table["age_return_fill_inventory"] = inventory
        table["age_return_fill_families"] = families
    else:
        table["age_return_door_inventory"][mode] = inventory
        table["age_return_door_families"][mode] = families
    selected = validate(text=effective.to_string(), spec=current)
    _, replay = prepare(current, selected)
    assert replay.settings["age_return_fill_inventory"] == inventory
    assert replay.settings["age_return_fill_families"] == families


@pytest.mark.parametrize("owned,stale,expected", [(False, 2, 1), (True, 1, 2)])
def test_closed_door_rebuilds_instrument_minimum_from_reward_mode(owned, stale, expected):
    old = Settings(dungeon_rewards=owned, logic={"age_return_fill_inventory": {"Ocarina": stale}})
    selected = validate(text=old.to_string(), spec=SPEC)
    effective, world = prepare(SPEC, selected)
    assert effective.logic["age_return_fill_inventory"]["Ocarina"] == expected
    assert world.settings["age_return_fill_inventory"]["Ocarina"] == expected


def test_new_imported_oot_key_is_not_implicitly_supported():
    spec = load_spec()
    spec["settings"]["future_oot_access_mode"] = False
    with pytest.raises(ValueError, match="future_oot_access_mode"):
        validate({"logic": {"future_oot_access_mode": True}}, spec=spec)


@pytest.mark.parametrize("logic", [{"free_time_travel": 1}, {"keysanity": 1}, {"skip_mido": 0}])
def test_integer_values_do_not_impersonate_supported_booleans(logic):
    with pytest.raises(ValueError, match="isn't supported"):
        validate_logic_overrides(load_spec(), logic)


def test_mode_tables_cannot_be_overridden_through_a_replay_field():
    with pytest.raises(ValueError, match="age_return_door_inventory"):
        validate({"logic": {"age_return_door_inventory": {"open": {"Kokiri Sword": 99}}}})


def test_kit_override_is_checked_when_the_compiler_cannot_regenerate_it():
    spec = load_spec()
    del spec["settings"]["age_return_door_inventory"]
    with pytest.raises(ValueError, match="age_return_fill_inventory"):
        validate({"logic": {"age_return_fill_inventory": {"Kokiri Sword": 99}}}, spec=spec)
