"""Player entry refusals, external Egg injection and effective-source payload boundaries."""

import json
import random
from dataclasses import replace
from types import SimpleNamespace

import pytest
from held_trade import HeldTradeSettings
from test_app_carryover import encoded
from test_trade_child import execute as execute_child
from test_trade_handins import fixture as handin_fixture
from test_ui import request, running_server
from test_ui_presets import application

from clawshot.__main__ import main
from clawshot.app.carryover import carry_string
from clawshot.app.schema import validate
from clawshot.app.sharing import share_settings
from clawshot.formats import evfl, msbt, sarc
from clawshot.generate import (
    FillError,
    Seed,
    Settings,
    from_placements,
    generate,
    play_note,
    prepare,
    spoiler,
)
from clawshot.generate.fill import allowed, fill, shuffled_locations
from clawshot.generate.hints import Hint
from clawshot.generate.names import for_seed
from clawshot.patch import hint_step, text, trade, trade_child, trade_handins, trade_text
from clawshot.tracker import load_seed
from clawshot.tracker.seeds import Place, SeedError, installed_version
from clawshot.world import load_spec

ANJU = "Kak Anju as Adult"
ANJU_LABEL = "Cucco Lady's Adult Gift"
REFUSAL = "Adult trade shuffle is unavailable until Claim Check receipt is repaired and played"


@pytest.mark.parametrize("mode", ("adult", "both"))
@pytest.mark.parametrize("route", ("api", "cs1", "app", "cli", "cli-then-off", "cs1-then-off", "carry"))
def test_held_adult_families_cannot_be_admitted_or_silently_discarded(mode, route, capsys):
    values = {"shuffle": ["Chest", "Gift"], "shuffle_trade_items": mode}
    raw = encoded(values).partition(":")[2]
    calls = {
        "api": lambda: Settings(**values),
        "cs1": lambda: Settings.from_string(raw),
        "app": lambda: validate(values),
        "carry": lambda: carry_string(encoded(values, "0.3.11")),
    }
    if route in calls:
        with pytest.raises(ValueError, match=REFUSAL):
            calls[route]()
        return
    args = {
        "cli": ["--shuffle", "Chest", "Gift", "--shuffle-trade-items", mode],
        "cli-then-off": ["--shuffle-trade-items", mode, "--shuffle-trade-items", "off"],
        "cs1-then-off": ["--settings", raw, "--shuffle-trade-items", "off"],
    }[route]
    with pytest.raises(SystemExit) as refusal:
        main([*args, "--print-settings"])
    assert refusal.value.code == 2
    output = capsys.readouterr()
    assert not output.out and REFUSAL in output.err


def test_cli_explains_direct_child_cucco_and_the_adult_hold(capsys):
    with pytest.raises(SystemExit) as help_exit:
        main(["--help"])
    assert help_exit.value.code == 0
    help_text = " ".join(capsys.readouterr().out.split())
    assert "shuffle child Cucco/Letter without hatching" in help_text
    assert "adult/both are unavailable" in help_text
    assert "native hatch" not in help_text


@pytest.fixture(scope="module")
def spec():
    return load_spec()


@pytest.mark.parametrize(
    "mode,egg", (("child", "Weird Egg"), ("adult", "Pocket Egg"), ("both", "Weird Egg"), ("both", "Pocket Egg"))
)
@pytest.mark.parametrize("route", ("plando", "generator-pool", "plando-pool", "fill-pool"))
def test_selected_eggs_are_rejected_on_every_external_placement_and_pool_path(spec, mode, egg, route):
    cls = Settings if mode == "child" else HeldTradeSettings
    requested = cls(shuffle=("Chest", "NPC"), shuffle_trade_items=mode, forest="open")
    effective, world = prepare(spec, requested)
    shuffled = shuffled_locations(world, effective)
    target = next(name for name in shuffled if world.locations[name].type == "Chest")
    assignment = dict.fromkeys(shuffled, "Rupees (5)")
    if route == "plando":
        assignment[target] = egg
        with pytest.raises(FillError, match="may not hold"):
            from_placements(spec, 1, requested, assignment)
    elif route == "generator-pool":
        with pytest.raises(FillError, match="cannot contain Eggs.*pool overrides"):
            generate(spec, 1, requested, vanilla={target: egg})
    elif route == "plando-pool":
        with pytest.raises(FillError, match="cannot contain Eggs.*pool overrides"):
            from_placements(spec, 1, requested, assignment, vanilla={target: egg})
    else:
        with pytest.raises(FillError, match="cannot contain Eggs.*pool overrides"):
            fill(world, effective, random.Random(1), {target: egg})
    assert not allowed(world, effective, target, egg)
    off, native = prepare(spec, Settings(shuffle=("Chest", "NPC")))
    assert allowed(native, off, target, egg)


@pytest.mark.parametrize("mode", ("child", "adult", "both"))
def test_zero_trade_check_slice_writes_no_trade_files_or_fallbacks(spec, tmp_path, mode):
    cls = Settings if mode == "child" else HeldTradeSettings
    effective, world = prepare(
        spec, cls(shuffle=("Chest", "NPC"), shuffle_trade_items=mode, areas=("KokiriForest",), goal="True")
    )
    rewards = {name: "TBox_Rupee_Blue" for name in shuffled_locations(world, effective) if name in trade.flags(mode)}
    assert not rewards
    built = trade.build(tmp_path / "not-a-romfs", rewards, mode=mode)
    assert built.changes == built.receipts == built.files == () and built.new_files == {}
    placements = {name: loc.vanilla for name, loc in world.locations.items() if loc.vanilla is not None}
    seed = Seed(world, 1, effective, placements, shuffled_locations(world, effective), spheres=[])
    note = play_note(seed)
    assert "## Trade-slot order" in note
    assert "## Trade items anywhere (experimental)" not in note
    assert "shuffled directly" not in note and "RB quick-select strip" not in note


def isolate_native_inputs(monkeypatch):
    """Replace native loading only; text and source transaction rewrites still execute."""
    monkeypatch.setattr(trade.trade_selector, "build", lambda *args, **kwargs: SimpleNamespace(changes={}, files=()))
    monkeypatch.setattr(trade.trade_child, "build", lambda *args: SimpleNamespace(changes=(), new_files={}))
    monkeypatch.setattr(trade.trade_no_spoil, "build", lambda *args, **kwargs: {})
    monkeypatch.setattr(
        trade.trade_availability, "build_routes", lambda *args: {trade.trade_availability.ANJU_SCHEDULE: object()}
    )
    monkeypatch.setattr(trade.trade_availability, "build_schedule", lambda *args: object())
    monkeypatch.setattr(trade.trade_claim, "build", lambda *args, **kwargs: {})
    monkeypatch.setattr(trade.trade_presence, "build_presence", lambda *args, **kwargs: ({}, ()))
    monkeypatch.setattr(trade, "flow_path", lambda root, flow: f"Event/EventFlow/{flow}.bfevfl.zs")


@pytest.mark.parametrize("source", ("HC Zeldas Letter", "HC Malon Egg", "LW Trade Cojiro", ANJU))
def test_only_effectively_shuffled_cucco_sources_change_their_family_text(tmp_path, monkeypatch, source):
    isolate_native_inputs(monkeypatch)
    monkeypatch.setattr(trade.trade_handins, "build_transactions", lambda *args: {})
    member = "EventFlowMsg/SyntheticCucco.msbt"
    parts = [msbt.Tag(3, 0, b"voice"), "native receipt"]
    archive = sarc.write(
        {member: msbt.write(msbt.Msbt({"child": parts, "adult": parts}, buckets=2)), "Other.bin": b"untouched"}
    )
    marks = tmp_path / "marks.toml"
    marks.write_text(
        "\n".join(
            f'[[line]]\nfamily = "{family}"\nfile = "{member}"\nlabel = "{family}"\n'
            f'fingerprint = "{trade_text.fingerprint(parts)}"\n'
            f'replace = [{{at = [1, 0, 14], with = "{family} acquired"}}]\n'
            for family in ("child", "adult")
        ),
        encoding="utf-8",
    )
    monkeypatch.setattr(trade_text, "MARKS", marks)
    built = trade.build(tmp_path, {source: "TBox_Rupee_Blue"}, mode="both")
    active = "child" if source == "HC Malon Egg" else "adult" if source == ANJU else None
    for language in ("USen", "EUen", "EUfr", "JPja"):
        path = text.archive_path(language)
        actual = archive
        for changes in built.changes:
            if path in changes:
                actual = changes[path](actual)
        if active is None or language not in ("USen", "EUen"):
            assert actual == archive
        else:
            files = sarc.read(actual)
            messages = msbt.read(files[member]).messages
            assert messages[active] == [parts[0], f"{active} acquired"]
            other = "adult" if active == "child" else "child"
            assert msbt.encode_text(messages[other]) == msbt.encode_text(parts)
            assert files["Other.bin"] == b"untouched"


def test_unshuffled_anju_fallback_really_grants_the_native_egg_not_a_pocket_cucco(tmp_path, monkeypatch):
    isolate_native_inputs(monkeypatch)
    document, original, stages = handin_fixture()
    check = replace(original, name=ANJU, vanilla="Item_PocketEgg")
    document.flowchart.events[1].params[check.param] = check.vanilla
    monkeypatch.setattr(trade_handins, "load", lambda: ({ANJU: check}, {check.flow: stages}))
    path = "Event/EventFlow/SyntheticTrader.bfevfl.zs"
    monkeypatch.setattr(
        trade_handins,
        "build_transactions",
        lambda root, rewards: {path: trade_handins.caller_transform((check,), rewards, stages)},
    )
    built = trade.build(tmp_path, {"LW Trade Cojiro": "AssignedReward"}, mode="adult")
    actual = evfl.write(document)
    for changes in built.changes:
        if path in changes:
            actual = changes[path](actual)
    stock, flags, effects = execute_child(evfl.read(actual), entry="Direct", stock={"ActualInput": 1})
    assert stock["Item_PocketEgg"] == 1 and stock["Item_PocketCucco"] == 0
    assert flags[check.flag] and ("grant", "Item_PocketEgg") in effects


def test_letter_only_source_does_not_clone_or_rewrite_malons_native_egg_source(tmp_path, monkeypatch):
    monkeypatch.setattr(trade_child, "flow_path", lambda root, flow: f"Event/EventFlow/{flow}.bfevfl.zs")
    built = trade_child.build(tmp_path / "no-native-pack-needed", {"HC Zeldas Letter": "AssignedReward"})
    sources = built.changes[0]
    assert not built.new_files
    assert "Event/EventFlow/Goto_HyruleCastle.bfevfl.zs" not in sources
    assert trade_child.PLACEMENT not in sources and trade_child.SETTINGS not in sources
    assert "Event/EventFlow/Dm_HrlCastle_0050.bfevfl.zs" in sources


@pytest.mark.parametrize("mode", ("off", "child", "adult", "both"))
def test_anju_label_reaches_spoiler_play_note_game_hint_and_tracker_without_renaming_the_key(
    tmp_path, monkeypatch, mode
):
    # A synthetic named source, not a native event fixture or a new product admission.
    spec = {
        "start": "Root",
        "goal": "Coin",
        "items": {"Coin": {}},
        "locations": {ANJU: {"type": "Chest", "vanilla": "Coin"}},
        "regions": [{"name": "Root", "locations": {ANJU: "True"}}],
    }
    seed = generate(spec, 1, Settings(shuffle=("Chest",)))
    cls = HeldTradeSettings if mode in ("adult", "both") else Settings
    seed = replace(
        seed,
        settings=cls(shuffle=("Chest", "Gift"), shuffle_trade_items=mode, hints="mask"),
        hints=(Hint("Synthetic stone", "SYNTHETIC", "random", location=ANJU, item="Coin"),),
    )
    expected = ANJU_LABEL if mode in ("adult", "both") else "Cucco Lady's Pocket Egg"
    log = spoiler(seed)
    assert log["placements"] == {ANJU: "Coin"}
    assert log["locations"][ANJU]["name"] == expected
    assert expected in log["hints"][0]["text"] and expected in play_note(seed, log)
    assert for_seed(replace(seed, shuffled=[]))[ANJU].name == "Cucco Lady's Pocket Egg"
    monkeypatch.setattr(text, "item_names", lambda *args: {"Coin": "Coin"})
    monkeypatch.setattr(text, "languages", lambda *args: ("USen",))
    _, changes = hint_step(tmp_path, seed, trade.actor_table("off"))
    source = sarc.write(
        {"EventFlowMsg/GossipStone.msbt": msbt.write(msbt.Msbt({"SYNTHETIC": ["old clue"]}, buckets=1))}
    )
    actual = changes[text.archive_path("USen")](source)
    assert expected in msbt.plain(msbt.read(sarc.read(actual)["EventFlowMsg/GossipStone.msbt"]).messages["SYNTHETIC"])
    log["generator"] = f"clawshot {installed_version()}"
    (tmp_path / "spoiler.json").write_text(json.dumps(log), encoding="utf-8")
    tracked = load_seed(tmp_path, index=lambda: {ANJU: Place("Synthetic", None, "NPC")})
    assert tracked.checks[0].location == ANJU and tracked.checks[0].label == expected


@pytest.mark.parametrize(
    "mode,source,family,cucco",
    (
        ("child", "HC Zeldas Letter", "child", None),
        ("child", "HC Malon Egg", "child", "Cucco"),
        ("both", "HC Zeldas Letter", "child", None),
        ("both", ANJU, "adult", "Pocket Cucco"),
        ("adult", "LW Trade Cojiro", "adult", None),
    ),
)
def test_partial_trade_note_names_only_the_effective_family_and_actual_cucco_source(mode, source, family, cucco):
    spec = {
        "start": "Root",
        "goal": "Coin",
        "items": {"Coin": {}},
        "locations": {source: {"type": "Chest", "vanilla": "Coin"}},
        "regions": [{"name": "Root", "locations": {source: "True"}}],
    }
    seed = generate(spec, 1, Settings(shuffle=("Chest",)))
    cls = Settings if mode == "child" else HeldTradeSettings
    seed = replace(seed, settings=cls(shuffle=("Chest", "Gift"), shuffle_trade_items=mode))
    note = play_note(seed)
    assert f"Shuffled families in this seed: {family}." in note
    assert "RB quick-select strip" in note
    if cucco is None:
        assert "shuffled directly" not in note
    else:
        assert f"{cucco} is shuffled directly;" in note
    assert ("Claim Check still needs its native three-day wait." in note) is (family == "adult")


@pytest.mark.parametrize("mode", ("future", "child+adult", None, True, {"child": True}))
def test_unknown_tracker_trade_mode_is_a_clear_seed_error_not_a_generator_failure(tmp_path, mode):
    (tmp_path / "spoiler.json").write_text(
        json.dumps(
            {
                "generator": f"clawshot {installed_version()}",
                "seed": 1,
                "settings": {"shuffle_trade_items": mode},
                "placements": {},
            }
        ),
        encoding="utf-8",
    )
    with pytest.raises(SeedError, match="spoiler has an unknown trade item mode"):
        load_seed(tmp_path, index=dict)


@pytest.mark.parametrize("mode", ("adult", "both"))
def test_held_trade_cannot_be_loaded_saved_or_queued_through_app_presets_and_sharing(tmp_path, mode):
    app = application(tmp_path / "paths.json")
    values = {"shuffle": ["Chest", "Gift"], "shuffle_trade_items": mode}
    app.preferences.presets.save(
        "Private", {"generator_version": "0.3.12", "values": values, "known_options": list(values)}
    )
    before = app.preferences.presets.path.read_bytes()
    cs1 = encoded(values).partition(":")[2]
    shared = share_settings(cs1)
    with running_server(app) as server:
        for route, body in (
            ("settings", {"values": values}),
            ("import-settings", {"settings_string": shared}),
            ("shared-seed", {"settings_string": shared, "seed": 42}),
            ("carry-settings", {"settings_string": encoded(values, "0.3.11")}),
            ("save-preset", {"name": "New", "values": values}),
            ("load-preset", {"name": "Private"}),
            ("generate", {"settings": cs1, "seed": 42, "dump": str(tmp_path), "output": str(tmp_path / "out")}),
        ):
            status, _, response = request(server, route, body)
            assert status == 400 and REFUSAL in response["error"], (route, status, response)
        assert request(server, "job")[2]["status"] == "idle"
    assert app.preferences.presets.path.read_bytes() == before
