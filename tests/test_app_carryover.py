"""Compatibility is an explicit form operation, not a weaker seed or CS1 contract."""

import base64
import json
import zlib
from dataclasses import asdict

import pytest
from test_app import synthetic_spec as minimal_spec

from clawshot.app import carryover, schema, validate
from clawshot.app.carryover import Rename, carry_string, carry_values, check_renames, preset_record
from clawshot.app.preset_words import text
from clawshot.app.sharing import import_settings, share_settings
from clawshot.generate import Settings
from clawshot.world import load_spec

ADDED_SINCE_0311 = [
    "Expensive merchants: Follow Gifts and songs (default).",
    "Trade items anywhere (experimental): Off (native trade rewards) (default).",
    "Shorten the Great Deku Tree's story after Gohma (experimental): Off (default).",
    "Skip Zelda and Impa sequence (experimental): Off (default).",
    "Short first Master Sword pull (experimental): Off (default).",
    "Merchant prices: Usual prices (default).",
]
ADDED_SINCE_038 = [
    *ADDED_SINCE_0311,
    "Great Fairy prices: Vanilla prices (default).",
    "Fixed Great Fairy fee: 10 (default).",
]
FISHING_ADDITION = "Fishing prizes from any fish: Off (default)."


def synthetic_spec():
    """The same tiny world, declaring the logic switches exercised by these cases."""
    return minimal_spec() | {
        "settings": {"free_time_travel": False, "bombs_without_bracelet": False, "age_return_guarantee": True}
    }


def encoded(values, source="0.0.1"):
    raw = zlib.compress(json.dumps(values).encode())
    return f"Clawshot-{source}:CS1." + base64.urlsafe_b64encode(raw).decode().rstrip("=")


def carry(values, **kwargs):
    result = carry_values(
        values,
        source_version=kwargs.pop("source_version", "0.3.3"),
        known_options=kwargs.pop("known_options", [row["key"] for row in schema()]),
        spec=synthetic_spec(),
        **kwargs,
    )
    return json.loads(json.dumps(result))  # the form's JSON-native transport values


def test_one_stale_option_or_scalar_does_not_lose_supported_choices():
    result = carry({"removed_option": True, "shop_slots": 3, "songs": "removed_mode"})
    assert result["valid"], result
    assert result["values"]["shop_slots"] == 3 and result["values"]["songs"] == "song"
    assert result["report"]["lost"] == [
        text("removed", setting="removed_option"),
        text("invalid", setting="Song placement", old_value="removed_mode", default="Song checks only"),
    ]
    assert validate(text=result["settings_string"], spec=synthetic_spec()).shop_slots == 3


@pytest.mark.parametrize(
    "key,value,default",
    [
        ("shop_slots", True, 8),
        ("shop_slots", -1, 8),
        ("shop_slots", "3", 8),
        ("big_poe_count", 10, 5),
        ("starting_hearts", 18, 0),
        ("cheap_deku_shield", 1, True),
        ("goal", 42, None),
        ("logic", [], {}),
        ("areas", "OldArea", []),
        ("shuffle", "Chest", ["Chest"]),
        ("dungeon_entrances", "unpaired", "off"),
    ],
)
def test_invalid_leaf_defaults_without_erasing_siblings(key, value, default):
    result = carry({key: value, "scrub_price": 75})
    assert result["valid"], result
    assert result["values"][key] == default
    assert result["values"]["scrub_price"] == 75
    assert len(result["report"]["lost"]) == 1


def test_partial_multi_selection_keeps_surviving_members():
    result = carry({"shuffle": ["Chest", "Expired"], "fast_start": ["intro", "missing_scene"]})
    assert result["valid"], result
    assert result["values"]["shuffle"] == ["Chest"]
    assert result["values"]["fast_start"] == ["intro"]
    assert len(result["report"]["lost"]) == 2


def test_old_expanded_gift_kinds_keep_existing_strict_normalization():
    from clawshot.patch.gifts import GIFT_TYPES

    original = Settings(shuffle=("Chest", *GIFT_TYPES))
    result = carry(asdict(original))
    assert result["valid"], result
    assert result["values"]["shuffle"] == ["Chest", "Gift"]
    assert result["settings_string"] == validate(text=original.to_string(), spec=synthetic_spec()).to_string()
    assert not result["report"]["lost"]


def test_nested_logic_drops_only_the_unsupported_override_and_keeps_explicit_false():
    values = {"logic": {"age_return_guarantee": False, "free_time_travel": False, "invented_trick": True}}
    result = carry(values)
    assert result["valid"], result
    assert result["values"]["logic"] == {"age_return_guarantee": False, "free_time_travel": False}
    assert result["values"]["free_time_travel"] is False
    assert result["settings_string"] == Settings(logic=result["values"]["logic"]).to_string()
    assert len(result["report"]["lost"]) == 1 and "invented_trick" in result["report"]["lost"][0]


@pytest.mark.parametrize("logic", [None, [], "old"])
def test_bad_logic_container_does_not_crash_projected_switch_loading(logic):
    result = carry({"logic": logic, "free_time_travel": True})
    assert result["valid"], result
    assert result["values"]["logic"] == {"free_time_travel": True}


def test_explicit_canonical_override_wins_over_a_projected_switch():
    result = carry({"free_time_travel": True, "logic": {"free_time_travel": False}})
    assert result["valid"] and result["values"]["free_time_travel"] is False
    assert result["values"]["logic"] == {"free_time_travel": False}


@pytest.mark.parametrize("source", ["0.3.8", "0.3.10", "0.3.11", "0.3.12"])
def test_private_trade_requests_are_not_filtered_out_of_older_strings(monkeypatch, source):
    monkeypatch.setattr(carryover, "version", lambda _: "0.3.13")
    monkeypatch.setattr("clawshot.app.sharing.version", lambda _: "0.3.13")
    # Released versions omitted the field. An explicit mode can come from a private build or hand-edited string.
    for mode in ("adult", "both"):
        value = encoded({"shuffle": ["Chest", "Gift"], "shuffle_trade_items": mode}, source)
        with pytest.raises(ValueError, match="Adult trade shuffle is unavailable"):
            carry_string(value, spec=synthetic_spec())
    child = carry_string(
        encoded({"shuffle": ["Chest", "Gift"], "shuffle_trade_items": "child", "skip_zelda_courtyard": True}, source),
        spec=load_spec(),
    )
    assert child["valid"] and child["values"]["shuffle_trade_items"] == "child", child
    assert child["values"]["skip_zelda_courtyard"] is True
    assert "Child trade items" in child["inactive"]["skip_zelda_courtyard"]
    original = carry_string(f"Clawshot-{source}:CS1", spec=synthetic_spec())
    explicit = carry_string(encoded({"shuffle_trade_items": "off"}, source), spec=synthetic_spec())
    for result in (original, explicit):
        assert result["valid"] and result["settings_string"] == "CS1"
        assert result["values"]["shuffle_trade_items"] == "off"


def test_retired_on_value_is_reported_but_old_off_value_is_harmless():
    enabled = carry({"skippable_story": True, "shop_slots": 4})
    disabled = carry({"skippable_story": False, "shop_slots": 4})
    assert enabled["valid"] and disabled["valid"]
    assert enabled["settings_string"] == disabled["settings_string"]
    assert "skippable_story" not in enabled["values"]
    assert len(enabled["report"]["lost"]) == 1 and not disabled["report"]["lost"]


def test_added_control_gets_defaults_not_the_recommended_or_previous_form():
    keys = [row["key"] for row in schema() if row["key"] != "starting_full_wallet"]
    result = carry({"shop_slots": 2}, known_options=keys)
    assert result["valid"] and result["values"]["starting_full_wallet"] is False
    assert result["values"]["shuffle"] == ["Chest"]
    assert result["report"]["added"] == [text("added", setting="Start with a full wallet", default="Off")]


def test_preexisting_logic_choice_is_not_falsely_reported_as_a_new_default():
    keys = [row["key"] for row in schema() if row["key"] != "free_time_travel"]
    result = carry({"logic": {"free_time_travel": True}}, known_options=keys)
    assert result["valid"] and result["values"]["free_time_travel"] is True
    assert not result["report"]["added"]


def test_mutually_conflicting_supported_choices_remain_editable_without_a_share_string():
    choices = {"shuffle": ["Shop"], "dungeon_items": "anywhere", "scrub_price": 77}
    first, second = carry(choices), carry(dict(reversed(list(choices.items()))))
    for result in (first, second):
        assert not result["valid"] and "Chests" in result["error"]
        assert result["values"]["shuffle"] == ["Shop"]
        assert result["values"]["dungeon_items"] == "anywhere"
        assert result["values"]["scrub_price"] == 77
        assert result["settings_string"] == result["share_string"] == ""
    assert first["values"] == second["values"]
    repaired = first["values"] | {"shuffle": ["Chest", "Shop"]}
    assert validate(repaired, spec=synthetic_spec()).dungeon_items == "anywhere"


def test_removed_exclusion_does_not_clear_a_still_known_selection():
    result = carry({"excluded_locations": ["Second", "Removed Check"]})
    assert result["valid"], result
    assert result["values"]["excluded_locations"] == ["Second"]
    assert len(result["report"]["lost"]) == 1


def test_capture_contains_full_defaults_and_no_form_switch_or_seed():
    record = preset_record({"shop_slots": 3, "logic": {"free_time_travel": False}}, spec=synthetic_spec())
    assert record["values"] == asdict(Settings(shop_slots=3, logic={"free_time_travel": False}))
    assert record["known_options"] == [row["key"] for row in schema()]
    assert not {"seed", "settings_string", "share_string", "dump", "output"} & record.keys()
    assert record["logic_defaults"]["free_time_travel"] is False
    assert "free_time_travel" not in record["values"]


def test_version_scoped_rename_value_translation_and_destination_collision():
    rules = (Rename("old_shelves", "shop_slots", "0.1", "0.3.3", (("three", 3),)),)
    original = {"old_shelves": "three", "scrub_price": 70}
    result = carry(original, rules=rules)
    assert result["valid"] and result["values"]["shop_slots"] == 3
    assert len(result["report"]["renamed"]) == 2
    assert original == {"old_shelves": "three", "scrub_price": 70}
    collision = carry(original | {"shop_slots": 2}, rules=rules)
    assert collision["values"]["shop_slots"] == 2
    assert len(collision["report"]["lost"]) == 1 and not collision["report"]["renamed"]
    newer = carry(original, source_version="0.3.4", rules=rules)
    assert newer["values"]["shop_slots"] == 8 and not newer["report"]["renamed"]


def test_nested_rename_and_boolean_integer_translation_are_not_conflated():
    rules = (Rename("logic.old_travel", "logic.free_time_travel", "0.1", "0.3.3", ((1, True),)),)
    result = carry({"logic": {"old_travel": False}}, rules=rules)
    assert result["valid"] and result["values"]["logic"] == {"free_time_travel": False}
    assert len(result["report"]["renamed"]) == 1


@pytest.mark.parametrize(
    "rules",
    [
        (Rename("a", "a", "0.1", "0.3"),),
        (Rename("a", "b", "0.3", "0.1"),),
        (Rename("a", "b", "0.1", "0.3"), Rename("b", "a", "0.1", "0.3")),
        (Rename("a", "b", "0.1", "0.3"), Rename("a", "c", "0.1", "0.3")),
        (Rename("a", "b", "0.1", "0.3", ((1, 1), (1, 2))),),
    ],
)
def test_ambiguous_or_cyclic_migration_declarations_are_rejected(rules):
    with pytest.raises(ValueError):
        check_renames(rules)


def test_unknown_development_source_warns_instead_of_inventing_old_defaults(monkeypatch):
    monkeypatch.setattr(carryover, "release_snapshots", lambda: {"versions": {}, "snapshots": {}})
    result = carry_string(encoded({"shop_slots": 2}), spec=synthetic_spec())
    assert result["valid"] and result["values"]["shop_slots"] == 2
    assert result["report"]["notice"] == text("unknown_defaults", version="0.0.1")
    assert result["report"]["missing"] and not result["report"]["added"]


def test_sparse_string_uses_source_defaults_not_current_defaults(monkeypatch):
    values = asdict(Settings(shop_slots=2))
    options = [row["key"] for row in schema()]
    monkeypatch.setattr(
        carryover,
        "release_snapshots",
        lambda: {
            "versions": {"0.0.1": {"snapshot": "old"}},
            "snapshots": {"old": {"values": values, "known_options": options}},
        },
    )
    result = carry_string("Clawshot-0.0.1:CS1", spec=synthetic_spec())
    assert result["valid"] and result["values"]["shop_slots"] == 2
    assert not any(result["report"].values())


@pytest.mark.parametrize(
    "value",
    [
        None,
        "",
        "CS1",
        "Clawshot-nope:CS1",
        "Clawshot-0.0.1:CS2",
        "Clawshot-0.0.1:CS1.!",
        encoded([]),
        encoded({"logic": {"x": float("nan")}}),
    ],
)
def test_bad_compatibility_envelopes_are_refused(value):
    with pytest.raises(ValueError, match="These settings could not be read"):
        carry_string(value, spec=synthetic_spec())


def test_truncated_or_trailing_compressed_stream_is_not_accepted():
    compressed = zlib.compress(b"{}")
    for payload in (compressed[:-1], compressed + b"trailing"):
        value = "Clawshot-0.0.1:CS1." + base64.urlsafe_b64encode(payload).decode().rstrip("=")
        with pytest.raises(ValueError, match="These settings could not be read"):
            carry_string(value, spec=synthetic_spec())


@pytest.mark.parametrize("value", ["x" * (carryover.MAX_TEXT + 1), encoded({"x": "a" * carryover.MAX_DECODED})])
def test_text_and_decompression_limits_are_enforced(value):
    with pytest.raises(ValueError, match="too large"):
        carry_string(value, spec=synthetic_spec())


def test_same_version_compatibility_route_cannot_bypass_strict_validation():
    with pytest.raises(ValueError, match=r"^unknown settings: \['retired_argument_mode'\]$"):
        carry_string(
            encoded({"retired_argument_mode": True}, source=carryover.version("clawshot")), spec=synthetic_spec()
        )
    odd = {"retired_argument_mode": True, "not a setting": 1, "x" * 41: 2}
    with pytest.raises(ValueError, match=r"^unknown settings: \['retired_argument_mode'\] and 2 more$"):
        carry_string(encoded(odd, source=carryover.version("clawshot")), spec=synthetic_spec())
    with pytest.raises(ValueError, match="This string needs Clawshot-99"):
        carry_string("Clawshot-99:CS1", spec=synthetic_spec())
    with pytest.raises(ValueError, match="This string needs"):
        import_settings("Clawshot-0.0.1:CS1", spec=synthetic_spec())
    assert import_settings(share_settings("CS1"), spec=synthetic_spec()) == Settings()


def test_strict_schema_still_refuses_unknown_keys_and_retired_enabled_choices():
    with pytest.raises(ValueError, match="unknown settings"):
        validate({"removed_option": True}, spec=synthetic_spec())
    with pytest.raises(ValueError, match="isn't available yet"):
        validate({"skippable_story": True}, spec=synthetic_spec())


def test_published_release_catalog_recovers_every_supported_omitted_default():
    releases = (
        "0.1.1",
        "0.1.2",
        "0.2.0",
        "0.2.1",
        "0.2.2",
        "0.2.3",
        "0.2.4",
        "0.2.5",
        "0.2.6",
        "0.2.7",
        "0.2.8",
        "0.2.9",
        "0.3.0",
        "0.3.1",
        "0.3.2",
        "0.3.3",
        "0.3.4",
        "0.3.5",
        "0.3.6",
        "0.3.7",
        "0.3.8",
        "0.3.9",
        "0.3.10",
        "0.3.11",
        "0.3.12",
        "0.3.13",
        "0.3.14",
        "0.3.15",
        "0.3.16",
    )
    catalog = carryover.release_snapshots()
    assert set(catalog["versions"]) == set(releases)
    assert catalog["versions"]["0.3.5"] == {
        "tag": "v0.3.5",
        "commit": "d85784eaf0a31cd17dda4b9e7eae2c2b4c6bfca3",
        "snapshot": "f78c8d8a1b194076",
    }
    assert catalog["versions"]["0.3.6"] == {
        "tag": "v0.3.6",
        "commit": "dffe1a586b866a946925d9350c2484305cfa3730",
        "snapshot": catalog["versions"]["0.3.5"]["snapshot"],
    }
    assert catalog["versions"]["0.3.7"] == {
        "tag": "v0.3.7",
        "commit": "4e3247703455ebdb81ab60e6a690c28ac7ce5024",
        "snapshot": catalog["versions"]["0.3.6"]["snapshot"],
    }
    assert catalog["versions"]["0.3.8"] == {
        "tag": "v0.3.8",
        "commit": "4daf2e3a9c0645858b1890bb39dd6e1f7fe5eff5",
        "snapshot": catalog["versions"]["0.3.7"]["snapshot"],
    }
    assert catalog["versions"]["0.3.9"] == {
        "tag": "v0.3.9",
        "commit": "9de2b5369671becdec721d45c04f0f7c1747e8a7",
        "snapshot": catalog["versions"]["0.3.8"]["snapshot"],
    }
    assert catalog["versions"]["0.3.10"] == {
        "tag": "v0.3.10",
        "commit": "2ec89d706cf576b112d69eda84e27d5690e5b6cb",
        "snapshot": "8b4e8cb2824a09b2",
    }
    assert catalog["versions"]["0.3.11"] == {
        "tag": "v0.3.11",
        "commit": "4175ec0da4c4dca88186395c410c97e45a9fdb51",
        "snapshot": "8b4e8cb2824a09b2",
    }
    assert catalog["versions"]["0.3.12"] == {
        "tag": "v0.3.12",
        "commit": "3ec3399719f449c9cc909363462aef02b92db51e",
        "snapshot": "8b4e8cb2824a09b2",
    }
    assert catalog["versions"]["0.3.13"] == {
        "tag": "v0.3.13",
        "commit": "cb4ab846426924ccf366d4ba75ab7207b671dd1d",
        "snapshot": "b6c4ace830f9fdcc",
    }
    assert catalog["versions"]["0.3.14"] == {
        "tag": "v0.3.14",
        "commit": "fc692853aa5506f795b1aef9550237b2a7a98c1d",
        "snapshot": "a8e1f344b5ac6bc4",
    }
    assert catalog["versions"]["0.3.15"] == {
        "tag": "v0.3.15",
        "commit": "e2984595d0e7ad79a2a03cd1d9acd1f58c9ee60d",
        "snapshot": "a8e1f344b5ac6bc4",
    }
    assert catalog["versions"]["0.3.16"] == {
        "tag": "v0.3.16",
        "commit": "54a0dbefb320c69c19708655492889e7f30885dd",
        "snapshot": "a8e1f344b5ac6bc4",
    }
    for source in releases:
        loaded = carry_string(f"Clawshot-{source}:CS1", spec=synthetic_spec())
        assert loaded["valid"], (source, loaded)
        assert not loaded["report"]["notice"], (source, loaded["report"])


def test_036_omitted_choices_use_published_defaults_on_a_newer_build(monkeypatch):
    monkeypatch.setattr(carryover, "version", lambda _: "0.3.7")
    monkeypatch.setattr("clawshot.app.sharing.version", lambda _: "0.3.7")
    future_defaults = Settings(shop_slots=1, starting_full_wallet=True)
    monkeypatch.setattr(carryover, "Settings", lambda: future_defaults)
    loaded = carry_string("Clawshot-0.3.6:CS1", spec=synthetic_spec())
    assert loaded["valid"], loaded
    assert loaded["values"]["shop_slots"] == 8
    assert loaded["values"]["starting_full_wallet"] is False
    assert loaded["share_string"].startswith("Clawshot-0.3.7:")
    assert loaded["report"]["notice"] == ""
    assert loaded["report"]["missing"] == []


def test_037_omitted_choices_use_published_defaults_on_a_newer_build(monkeypatch):
    monkeypatch.setattr(carryover, "version", lambda _: "0.3.8")
    monkeypatch.setattr("clawshot.app.sharing.version", lambda _: "0.3.8")
    future_defaults = Settings(shop_slots=1, starting_full_wallet=True)
    monkeypatch.setattr(carryover, "Settings", lambda: future_defaults)
    loaded = carry_string("Clawshot-0.3.7:CS1", spec=synthetic_spec())
    assert loaded["valid"], loaded
    assert loaded["values"]["shop_slots"] == 8
    assert loaded["values"]["starting_full_wallet"] is False
    assert loaded["share_string"].startswith("Clawshot-0.3.8:")
    assert loaded["report"]["notice"] == ""
    assert loaded["report"]["missing"] == []


def test_038_omitted_choices_use_published_defaults_on_a_newer_build(monkeypatch):
    monkeypatch.setattr(carryover, "version", lambda _: "0.3.9")
    monkeypatch.setattr("clawshot.app.sharing.version", lambda _: "0.3.9")
    future_defaults = Settings(shop_slots=1, starting_full_wallet=True)
    monkeypatch.setattr(carryover, "Settings", lambda: future_defaults)
    loaded = carry_string("Clawshot-0.3.8:CS1", spec=synthetic_spec())
    assert loaded["valid"], loaded
    assert loaded["values"]["shop_slots"] == 8
    assert loaded["values"]["starting_full_wallet"] is False
    assert loaded["share_string"].startswith("Clawshot-0.3.9:")
    assert loaded["report"]["notice"] == ""
    assert loaded["report"]["missing"] == []
    assert loaded["report"]["added"] == [*ADDED_SINCE_038, FISHING_ADDITION]


def test_published_038_default_recipe_reports_new_controls_and_survives_restart(monkeypatch, tmp_path):
    from clawshot.app.preferences import Preferences

    monkeypatch.setattr(carryover, "version", lambda _: "0.3.10")
    monkeypatch.setattr("clawshot.app.sharing.version", lambda _: "0.3.10")
    # The published 0.3.8 default recipe; do not relabel an unshipped fairy recipe as a release fixture.
    source = "Clawshot-0.3.8:CS1"
    with pytest.raises(ValueError, match="This string needs Clawshot-0.3.8"):
        import_settings(source)
    loaded = carry_string(source, spec=synthetic_spec())
    assert loaded["valid"], loaded
    assert loaded["settings_string"] == "CS1"
    assert loaded["share_string"] == "Clawshot-0.3.10:CS1"
    assert loaded["values"]["fairy_prices"] == "vanilla"
    assert loaded["values"]["fairy_price"] == 10
    assert loaded["values"]["fishing_prize_any_size"] is False
    assert loaded["report"] == {
        "lost": [],
        "renamed": [],
        "added": [*ADDED_SINCE_038, FISHING_ADDITION],
        "missing": [],
        "notice": "",
        "details": [],
    }
    path = tmp_path / "preferences/paths.json"
    Preferences(path).presets.save("Published 0.3.8 defaults", preset_record(asdict(Settings.from_string("CS1"))))
    record = Preferences(path).presets.get("Published 0.3.8 defaults")
    restarted = carry_values(
        record["values"],
        source_version=record["generator_version"],
        known_options=record["known_options"],
        logic_defaults=record["logic_defaults"],
        spec=synthetic_spec(),
    )
    assert restarted["valid"], restarted
    assert restarted["share_string"] == loaded["share_string"]
    assert restarted["report"]["added"] == []


def test_039_omitted_choices_use_published_defaults_on_a_newer_build(monkeypatch):
    monkeypatch.setattr(carryover, "version", lambda _: "0.3.10")
    monkeypatch.setattr("clawshot.app.sharing.version", lambda _: "0.3.10")
    future_defaults = Settings(shop_slots=1, starting_full_wallet=True)
    monkeypatch.setattr(carryover, "Settings", lambda: future_defaults)
    loaded = carry_string("Clawshot-0.3.9:CS1", spec=synthetic_spec())
    assert loaded["valid"], loaded
    assert loaded["values"]["shop_slots"] == 8
    assert loaded["values"]["starting_full_wallet"] is False
    assert loaded["share_string"].startswith("Clawshot-0.3.10:")
    assert loaded["report"]["notice"] == ""
    assert loaded["report"]["missing"] == []


def test_0310_omitted_choices_use_published_defaults_on_a_newer_build(monkeypatch):
    monkeypatch.setattr(carryover, "version", lambda _: "0.3.11")
    monkeypatch.setattr("clawshot.app.sharing.version", lambda _: "0.3.11")
    future_defaults = Settings(shop_slots=1, starting_full_wallet=True, fairy_prices="fixed", fairy_price=50)
    monkeypatch.setattr(carryover, "Settings", lambda: future_defaults)
    loaded = carry_string("Clawshot-0.3.10:CS1", spec=synthetic_spec())
    assert loaded["valid"], loaded
    assert loaded["values"]["shop_slots"] == 8
    assert loaded["values"]["starting_full_wallet"] is False
    assert loaded["values"]["fairy_prices"] == "vanilla"
    assert loaded["values"]["fairy_price"] == 10
    assert loaded["share_string"].startswith("Clawshot-0.3.11:")
    assert loaded["report"]["notice"] == ""
    assert loaded["report"]["missing"] == []
    assert loaded["report"]["added"] == [*ADDED_SINCE_0311, FISHING_ADDITION]


def test_0311_omitted_choices_use_published_defaults_on_a_newer_build(monkeypatch):
    monkeypatch.setattr(carryover, "version", lambda _: "0.3.12")
    monkeypatch.setattr("clawshot.app.sharing.version", lambda _: "0.3.12")
    future_defaults = Settings(shop_slots=1, starting_full_wallet=True, fairy_prices="fixed", fairy_price=50)
    monkeypatch.setattr(carryover, "Settings", lambda: future_defaults)
    loaded = carry_string("Clawshot-0.3.11:CS1", spec=synthetic_spec())
    assert loaded["valid"], loaded
    assert loaded["values"]["shop_slots"] == 8
    assert loaded["values"]["starting_full_wallet"] is False
    assert loaded["values"]["fairy_prices"] == "vanilla"
    assert loaded["values"]["fairy_price"] == 10
    assert loaded["share_string"].startswith("Clawshot-0.3.12:")
    assert loaded["report"]["notice"] == ""
    assert loaded["report"]["missing"] == []
    assert loaded["report"]["added"] == [*ADDED_SINCE_0311, FISHING_ADDITION]


def test_previous_patch_release_has_bundled_defaults():
    release, *_ = carryover.parse_version(carryover.version("clawshot"))
    major, minor, patch = (*release, 0, 0)[:3]
    if patch == 0:
        pytest.skip("Major/minor bumps require the explicit published-release list pin.")
    previous = f"{major}.{minor}.{patch - 1}"
    assert previous in carryover.release_snapshots()["versions"], (
        f"Before bumping the version, bundle the published {previous} settings record."
    )


def test_0312_omitted_choices_use_published_defaults_on_a_newer_build(monkeypatch):
    monkeypatch.setattr(carryover, "version", lambda _: "0.3.13")
    monkeypatch.setattr("clawshot.app.sharing.version", lambda _: "0.3.13")
    future_defaults = Settings(shop_slots=1, starting_full_wallet=True, fairy_prices="fixed", fairy_price=50)
    monkeypatch.setattr(carryover, "Settings", lambda: future_defaults)
    loaded = carry_string("Clawshot-0.3.12:CS1", spec=synthetic_spec())
    assert loaded["valid"], loaded
    assert loaded["values"]["shop_slots"] == 8
    assert loaded["values"]["starting_full_wallet"] is False
    assert loaded["values"]["fairy_prices"] == "vanilla"
    assert loaded["values"]["fairy_price"] == 10
    assert loaded["share_string"].startswith("Clawshot-0.3.13:")
    assert loaded["report"]["notice"] == ""
    assert loaded["report"]["missing"] == []


def test_0313_omitted_choices_use_published_defaults_on_a_newer_build(monkeypatch):
    monkeypatch.setattr(carryover, "version", lambda _: "0.3.14")
    monkeypatch.setattr("clawshot.app.sharing.version", lambda _: "0.3.14")
    future_defaults = Settings(shop_slots=1, starting_full_wallet=True, fairy_prices="fixed", fairy_price=50)
    monkeypatch.setattr(carryover, "Settings", lambda: future_defaults)
    loaded = carry_string("Clawshot-0.3.13:CS1", spec=synthetic_spec())
    assert loaded["valid"], loaded
    assert loaded["values"]["shop_slots"] == 8
    assert loaded["values"]["starting_full_wallet"] is False
    assert loaded["values"]["fairy_prices"] == "vanilla"
    assert loaded["values"]["fairy_price"] == 10
    assert loaded["share_string"].startswith("Clawshot-0.3.14:")
    assert loaded["report"]["notice"] == ""
    assert loaded["report"]["missing"] == []


def test_0314_omitted_choices_use_published_defaults_on_a_newer_build(monkeypatch):
    monkeypatch.setattr(carryover, "version", lambda _: "0.3.15")
    monkeypatch.setattr("clawshot.app.sharing.version", lambda _: "0.3.15")
    future_defaults = Settings(shop_slots=1, starting_full_wallet=True, fairy_prices="fixed", fairy_price=50)
    monkeypatch.setattr(carryover, "Settings", lambda: future_defaults)
    loaded = carry_string("Clawshot-0.3.14:CS1", spec=synthetic_spec())
    assert loaded["valid"], loaded
    assert loaded["values"]["shop_slots"] == 8
    assert loaded["values"]["starting_full_wallet"] is False
    assert loaded["values"]["fairy_prices"] == "vanilla"
    assert loaded["values"]["fairy_price"] == 10
    assert loaded["share_string"].startswith("Clawshot-0.3.15:")
    assert loaded["report"]["notice"] == ""
    assert loaded["report"]["missing"] == []


def test_0315_omitted_choices_use_published_defaults_on_a_newer_build(monkeypatch):
    monkeypatch.setattr(carryover, "version", lambda _: "0.3.16")
    monkeypatch.setattr("clawshot.app.sharing.version", lambda _: "0.3.16")
    future_defaults = Settings(shop_slots=1, starting_full_wallet=True, fairy_prices="fixed", fairy_price=50)
    monkeypatch.setattr(carryover, "Settings", lambda: future_defaults)
    loaded = carry_string("Clawshot-0.3.15:CS1", spec=synthetic_spec())
    assert loaded["valid"], loaded
    assert loaded["values"]["shop_slots"] == 8
    assert loaded["values"]["starting_full_wallet"] is False
    assert loaded["values"]["fairy_prices"] == "vanilla"
    assert loaded["values"]["fairy_price"] == 10
    assert loaded["share_string"].startswith("Clawshot-0.3.16:")
    assert loaded["report"]["notice"] == ""
    assert loaded["report"]["missing"] == []


def test_real_earlier_release_string_and_omitted_defaults_use_the_tagged_oracle():
    from pathlib import Path

    fixture = json.loads(Path(__file__).with_name("settings_carry_release.json").read_text(encoding="utf-8"))
    provenance = carryover.release_snapshots()["versions"]["0.3.3"]
    assert (fixture["tag"], fixture["commit"]) == (provenance["tag"], provenance["commit"])
    loaded = carry_string(fixture["share_string"], spec=synthetic_spec())
    assert loaded["valid"], loaded
    assert loaded["values"]["shop_slots"] == 3
    assert loaded["values"]["cheap_deku_shield"] is False
    assert list(loaded["values"]["fast_start"]) == []
    assert loaded["report"]["added"] == [*ADDED_SINCE_038, FISHING_ADDITION]
    assert not any(value for key, value in loaded["report"].items() if key != "added")
    oldest = carry_string("Clawshot-0.1.1:CS1", spec=synthetic_spec())
    assert oldest["valid"], oldest
    assert oldest["values"]["starting_full_wallet"] is False
    assert text("added", setting="Start with a full wallet", default="Off") in oldest["report"]["added"]
    assert not oldest["report"]["notice"] and not oldest["report"]["missing"]


SUPPLIED_STRING = (
    "Clawshot-0.3.4:CS1.eNpNkDFPxDAMhf-L5y6sHUECZmBDJ8ttnDZqG1dOcuV0uv-OU3Q9JjvP8XuffIUuDLgKYy8lZmifGnAiiuIx"
    "h4WhBVk5gqklDiwRQ-YlmUzzjBQv28jK_8bKG6mzD1kLN-ApZUyZ1Ky_wfFUMCvXhRCzitWJeBUl6xJpIDjZkiin_IieZQg9t"
    "FfwtrpjmQmdef5Ludlqr6XDVUPPlc2HH3bVcZT1oZI3Y0fdzPuoeG-dUT1LSu9cERt4GWtyA6-WZNjRhTjY8y34qn6UdWf_rHG1"
    "mr-VL5mM83SY4hgcS8k48eW4xH222EVYMW3GcswkDjvh_Z63X5mjjzM"
)


def test_supplied_release_settings_remain_strict_and_survive_preset_restart(tmp_path):
    from clawshot.app.preferences import Preferences

    # Settings identify no seed; pin the visible carry-over report, not seed contents.
    canonical = SUPPLIED_STRING.partition(":")[2]
    restored = Settings.from_string(canonical)
    assert restored.to_string() == canonical
    with pytest.raises(ValueError, match="This string needs Clawshot-0.3.4"):
        import_settings(SUPPLIED_STRING)
    current_share = share_settings(canonical)
    assert import_settings(current_share).to_string() == canonical
    payload = carry_string(SUPPLIED_STRING)
    assert payload["valid"] and payload["share_string"] == current_share
    report = payload["report"]
    for key in ("lost", "renamed", "missing"):
        assert report[key] == []
    assert report["added"] == [*ADDED_SINCE_038, FISHING_ADDITION]
    assert report["notice"] == ""
    assert payload["values"]["free_time_travel"] is True
    assert report["details"] == []
    path = tmp_path / "preferences/paths.json"
    Preferences(path).presets.save("Release choices", preset_record(asdict(restored)))
    record = Preferences(path).presets.get("Release choices")
    loaded = carry_values(
        record["values"],
        source_version=record["generator_version"],
        known_options=record["known_options"],
        logic_defaults=record["logic_defaults"],
    )
    assert loaded["valid"] and loaded["share_string"] == current_share


def test_changed_projected_switch_default_preserves_old_choice_without_rewriting_same_version_strings():
    unchanged = carry({}, logic_defaults={"free_time_travel": False})
    assert unchanged["settings_string"] == "CS1"
    changed = carry({}, logic_defaults={"free_time_travel": True})
    assert changed["valid"] and changed["values"]["free_time_travel"] is True
    assert changed["values"]["logic"] == {"free_time_travel": True}
    explicit = carry({"logic": {"free_time_travel": False}}, logic_defaults={"free_time_travel": True})
    assert explicit["values"]["logic"] == {"free_time_travel": False}


@pytest.mark.parametrize("source,expected", [("0.0.9", 8), ("0.1", 3), ("0.3.3", 3), ("0.3.4", 8)])
def test_rename_source_version_boundaries(source, expected):
    rules = (Rename("old_shelves", "shop_slots", "0.1", "0.3.3"),)
    result = carry({"old_shelves": 3}, source_version=source, rules=rules)
    assert result["valid"] and result["values"]["shop_slots"] == expected


def test_invalid_utf8_json_is_a_read_error_not_a_dropped_connection():
    raw = b'{"unknown":"\xff"}'
    value = "Clawshot-0.0.1:CS1." + base64.urlsafe_b64encode(zlib.compress(raw)).decode().rstrip("=")
    with pytest.raises(ValueError, match="These settings could not be read"):
        carry_string(value, spec=synthetic_spec())


def test_report_defaults_use_control_labels_switch_words_and_none():
    keys = [
        row["key"]
        for row in schema()
        if row["key"] not in {"shuffle_hideout_keys", "excluded_locations", "bridge", "cheap_deku_shield"}
    ]
    result = carry({}, known_options=keys)
    assert result["valid"], result
    assert set(result["report"]["added"]) == {
        "Fortress jail keys (experimental): Off (default).",
        "Excluded locations: None (default).",
        "Ganon's Castle bridge (experimental): Vanilla story (default).",
        "Affordable Deku Shield: On (default).",
    }


def test_report_preserves_control_option_labels_for_a_nondefault_selection():
    keys = [row["key"] for row in schema() if row["key"] != "shuffle"]
    result = carry({"shuffle": ["Shop", "Chest"]}, known_options=keys)
    assert result["valid"], result
    assert result["report"]["added"] == ["What to shuffle: Chests, Shop shelves."]


def test_report_lists_starting_item_names_not_array_notation():
    result = carry_values(
        {"starting_items": ["Kokiri Sword", "Boomerang"]},
        source_version="0.3.3",
        known_options=[row["key"] for row in schema() if row["key"] != "starting_items"],
    )
    assert result["valid"], result
    assert result["report"]["added"] == ["Starting items (experimental): Boomerang, Kokiri Sword."]


def test_older_string_lists_only_logic_overrides_without_a_visible_switch():
    logic = {"free_time_travel": True, "bombs_without_bracelet": True, "age_return_guarantee": False}
    result = carry_string(encoded({"logic": logic}, "0.3.14"), spec=synthetic_spec())
    assert result["valid"], result
    assert result["values"]["logic"] == logic
    assert result["values"]["free_time_travel"] and result["values"]["bombs_without_bracelet"]
    assert result["report"]["details"] == ["Logic overrides: age_return_guarantee: Off."]


def test_default_internal_controls_are_absent_from_the_unknown_source_report():
    result = carry({}, known_options=None, source_version="0.0.1")
    assert result["valid"], result
    rows = result["report"]["missing"]
    assert "Excluded locations: None (default)." in rows
    assert result["report"]["details"] == []
    for label in (
        "Logic overrides",
        "Playtest areas",
        "Playtest goal",
        "Item destination restrictions",
        "Exclusive check types",
        "Pickup replacements",
    ):
        assert not any(row.startswith(label + ":") for row in rows)
    assert not any(raw in "\n".join(rows) for raw in ("false", "true", "[]", "{}", "null", "(JSON"))


@pytest.mark.parametrize(
    "key,value,expected",
    [
        ("areas", ["Test"], "Playtest areas: Test."),
        ("goal", "Sword", "Playtest goal: Sword."),
        ("item_location_types", {"Sword": ["Chest"]}, "Item destination restrictions: Sword: Chest."),
        ("exclusive_location_types", ["Chest"], "Exclusive check types: Chest."),
        ("location_type_items", {"Chest": ["Sword"]}, "Pickup replacements: Chest: Sword."),
    ],
)
def test_nondefault_internal_controls_use_plain_labels_and_human_values(key, value, expected):
    result = carry({key: value})
    assert result["report"]["details"] == [expected]
    assert not any(raw in expected for raw in ("false", "true", "[]", "{}", "null", "(JSON"))


def test_invalid_values_are_human_readable_without_changing_loss_messages():
    result = carry({"shop_slots": True, "cheap_deku_shield": "retired"})
    assert result["valid"], result
    assert result["report"]["lost"] == [
        "Shuffled shelves per shop: On is no longer allowed; using 8.",
        "Affordable Deku Shield: retired is no longer allowed; using On.",
    ]


def test_invalid_internal_control_keeps_its_plain_label_in_the_loss_report():
    result = carry({"logic": []})
    assert result["valid"], result
    assert result["report"]["lost"] == ["Logic overrides: None is no longer allowed; using None."]
    assert result["report"]["details"] == []
