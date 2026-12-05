"""Paired front mouths: topology, age safety, replay and spoiler boundaries."""

from copy import deepcopy
from dataclasses import replace

import pytest

from clawshot.generate import Seed, Settings, entrances, play_note, prepare, spoiler
from clawshot.generate.fill import FillError, return_guarantee_conflict
from clawshot.tracker.logic import Inventory, SeedLogic, load_world
from clawshot.tracker.seeds import Seed as TrackedSeed
from clawshot.tracker.seeds import installed_version
from clawshot.tracker.state import build_state
from clawshot.world.load import load_spec
from clawshot.world.rules import ADULT, CHILD
from clawshot.world.search import Search
from clawshot.world.softlocks import reachable_traps


@pytest.fixture(scope="module")
def swapped():
    # Exercise the nonidentity Forest/Fire map, without depending on a particular seed.
    number = next(number for number in range(64) if dict(entrances.connections(number))["forest"] == "fire")
    settings, world = prepare(load_spec(), Settings(dungeon_entrances="paired"), seed=number)
    return number, settings, world


def targets(world, region):
    return {exit.target for exit in world.regions[region].exits}


def tracked(tmp_path, number, settings, world):
    return TrackedSeed(
        root=tmp_path,
        seed_dir=tmp_path,
        spoiler_path=tmp_path / "spoiler.json",
        user_path=None,
        layout="raw",
        metadata={
            "seed": number,
            "generator": f"clawshot {installed_version()}",
            "settings_string": settings.to_string(),
        },
        checks=(),
        entrances=entrances.metadata(world),
    )


def test_default_strings_and_graph_stay_native():
    settings = Settings()
    assert settings.dungeon_entrances == "off"
    assert settings.to_string() == "CS1"
    assert "dungeon_entrances" not in settings.as_dict()
    spec = load_spec()
    spec["start"] = "Phantom Ganon Blue Warp"
    original = deepcopy(spec)
    _, world = prepare(spec, settings, seed=3)
    assert spec == original
    assert not world.entrances
    search = Search(world)
    search.update()
    assert search.can_reach("Kokiri Forest", ADULT)
    assert not search.can_reach("Sacred Forest Meadow", ADULT)
    assert "Forest Temple Lobby" in targets(world, "SFM Forest Temple Entrance Ledge")


def test_paired_map_rewires_front_returns_and_keeps_native_side_exits(swapped):
    number, _, world = swapped
    assert dict(world.entrances) == {
        "deku": "deku",
        "dodongo": "dodongo",
        "forest": "fire",
        "fire": "forest",
    }
    for mouth in entrances.mouths():
        destination = next(
            candidate for candidate in entrances.mouths() if candidate.id == dict(world.entrances)[mouth.id]
        )
        assert destination.lobby in targets(world, mouth.outer_region)
        assert mouth.return_region in targets(world, destination.lobby)
        if mouth.id != destination.id:
            assert mouth.lobby not in targets(world, mouth.outer_region)
            assert destination.return_region not in targets(world, destination.lobby)
        assert targets(world, destination.blue_warp) == {destination.blue_warp_target}
    spec = load_spec()
    compiled, _ = entrances.prepare_spec(spec, Settings(dungeon_entrances="paired"), number)
    native = {region["name"]: region for region in spec["regions"]}
    current = {region["name"]: region for region in compiled["regions"]}
    for region in (
        "Graveyard Warp Pad Region",
        "Shadow Temple Entryway",
        "Desert Colossus",
        "Spirit Temple Lobby",
        "Spirit Temple Central Chamber",
        "Child Spirit Temple Climb",
        "Bongo Bongo Blue Warp",
        "Twinrova Blue Warp",
    ):
        assert current[region] == native[region], region
    assert world.locations["Forest Temple First Room Chest"].region == "Forest Temple Lobby"
    assert world.items["Small Key (Forest Temple)"].dungeon == "Forest Temple"


def test_paired_never_introduces_child_adult_dungeon_access(swapped):
    _, _, world = swapped
    inventory = [name for name in world.items for _ in range(20)]
    search = Search.child_only(world, inventory)
    search.update()
    for region in ("Forest Temple Lobby", "Fire Temple Lower"):
        assert not search.can_reach(region, CHILD)
    assert world.settings["ensure_tod_access"] is True
    assert world.settings["shuffle_dungeon_entrances"] is False
    assert world.settings["entrance_shuffle"] is False


@pytest.mark.parametrize("field", ["ensure_tod_access", "shuffle_dungeon_entrances", "entrance_shuffle"])
def test_paired_refuses_inherited_shortcut_overrides(field):
    with pytest.raises(FillError, match=field):
        prepare(load_spec(), Settings(dungeon_entrances="paired", logic={field: True}))


def test_map_cannot_cross_age_classes_or_duplicate_a_destination():
    pairs = list(entrances.connections(3))
    pairs[0] = ("deku", "dodongo")
    pairs[1] = ("dodongo", "deku")
    with pytest.raises(ValueError, match="incompatible"):
        entrances.validate(tuple(pairs))
    pairs = list(entrances.connections(3))
    pairs[0] = ("deku", "forest")
    with pytest.raises(ValueError, match="bijection"):
        entrances.validate(tuple(pairs))


def test_settings_replay_and_partial_world_refusal():
    settings = Settings(dungeon_entrances="paired")
    assert Settings.from_string(settings.to_string()) == settings
    for value in (True, "all", "decoupled", None):
        with pytest.raises(ValueError, match="dungeon_entrances"):
            Settings(dungeon_entrances=value)
    with pytest.raises(ValueError, match="complete world"):
        Settings(dungeon_entrances="paired", areas=("KokiriForest",))
    with pytest.raises(FillError, match="complete world regions"):
        prepare({"regions": [], "items": {}, "settings": {}}, settings)


def test_spoiler_and_play_note_name_same_pairs_without_moving_items(swapped):
    number, settings, world = swapped
    seed = Seed(world, number, settings, {}, [], [])
    log = spoiler(seed)
    assert log["entrances"] == entrances.metadata(world)
    note = play_note(seed, log)
    assert "| Forest Temple | Fire Temple |" in note
    assert "| Fire Temple | Forest Temple |" in note
    native = Seed(prepare(load_spec(), Settings())[1], number, Settings(), {}, [], [])
    assert "entrances" not in spoiler(native)


def test_tracker_rebuilds_same_map_but_does_not_reveal_it_by_default(tmp_path, swapped):
    number, settings, world = swapped
    seed = tracked(tmp_path, number, settings, world)
    loaded = load_world(seed)
    assert loaded.available, loaded.reason
    assert loaded.world.entrances == world.entrances
    logic = SeedLogic(loaded)
    hidden = build_state(seed, None, logic=logic)
    assert "entrances" not in hidden
    assert "entrances" not in hidden["seed"]
    revealed = build_state(seed, None, logic=logic, show_locations=True)
    assert revealed["entrances"] == entrances.metadata(world)


@pytest.mark.parametrize("bad", [None, {"version": True}, {"version": 1, "connections": []}])
def test_bad_tracker_map_disables_logic_not_inventory(tmp_path, swapped, bad):
    number, settings, world = swapped
    seed = replace(tracked(tmp_path, number, settings, world), entrances=bad)
    loaded = load_world(seed)
    assert not loaded.available
    state = build_state(seed, None, logic=SeedLogic(loaded), show_locations=True)
    assert state["logic"]["available"] is False
    assert any(item["id"] == "ocarina" for item in state["items"])
    assert "entrances" not in state


def test_tracker_never_falls_back_to_seed_zero_for_paired_map(tmp_path, swapped):
    number, settings, world = swapped
    seed = tracked(tmp_path, number, settings, world)
    seed = replace(seed, metadata={**seed.metadata, "seed": None})
    assert not load_world(seed).available


@pytest.mark.parametrize("number", [25008022, 25008061], ids=["identity", "swapped"])
@pytest.mark.parametrize(
    "extra,beans",
    [((), False), (("Requiem of Spirit",), False), (("Farores Wind",), False), (("Hover Boots",), False), ((), True)],
)
def test_bolero_cannot_reach_crater_or_its_own_escape_reward_without_a_return(number, extra, beans):
    spec = load_spec()
    spec["start"] = "Bolero of Fire Warp"
    original = deepcopy(spec)
    logic = {"plant_beans": True} if beans else {}
    _, world = prepare(spec, Settings(dungeon_entrances="paired", logic=logic), seed=number)
    assert world.settings["plant_beans"] is beans
    assert spec == original
    search = Search(world, ["Ocarina of Time", "Bolero of Fire", *extra])
    search.collect_spheres({"Sheik in Crater": "Minuet of Forest"})
    assert not search.can_reach("DMC Central Local", ADULT), search.inventory(ADULT)
    assert "Sheik in Crater" not in search.collected
    # Native and paired seeds now share the same verified-return arrival rule.
    _, native = prepare(spec, Settings(logic=logic), seed=number)
    assert not Search(native, ["Ocarina of Time", "Bolero of Fire", *extra]).can_reach("DMC Central Local", ADULT)


@pytest.mark.parametrize("number", [25008022, 25008061], ids=["identity", "swapped"])
@pytest.mark.parametrize(
    "escape",
    [
        "Progressive Hookshot",
        "Minuet of Forest",
        "Serenade of Water",
        "Nocturne of Shadow",
        "Prelude of Light",
    ],
)
def test_bolero_retains_held_walking_and_song_returns_for_both_maps(number, escape):
    spec = load_spec()
    # Retain native song dispatch/return anchors but remove abstract free spawns.
    regions = {region["name"]: region for region in spec["regions"]}
    regions["Root"]["exits"] = {"Root Exits": "True"}
    regions["Root Exits"]["exits"] = {
        target: rule for target, rule in regions["Root Exits"]["exits"].items() if target.endswith(" Warp")
    }
    _, world = prepare(spec, Settings(dungeon_entrances="paired", forest="open"), seed=number)
    search = Search(world, ["Ocarina of Time", "Bolero of Fire", escape])
    assert search.can_reach("DMC Central Local", ADULT), search.inventory(ADULT)
    assert search.can_reach("Temple of Time", ADULT), search.regions(ADULT)
    assert not [
        trap
        for trap in reachable_traps(
            search,
            regions=(
                "DMC Central Local",
                "DMC Fire Temple Entrance",
                "Fire Temple Lower",
                "Forest Temple Lobby",
            ),
        )
        if trap.age == ADULT
    ]


@pytest.mark.parametrize("mode", ["off", "paired"])
def test_tracker_does_not_open_crater_or_fire_checks_from_bolero_alone(tmp_path, mode):
    number = 6
    settings, world = prepare(load_spec(), Settings(dungeon_entrances=mode, forest="open"), seed=number)
    loaded = load_world(tracked(tmp_path, number, settings, world))
    assert loaded.available, loaded.reason
    logic = SeedLogic(loaded)
    inventory = Inventory(
        {"Time Travel": 1, "Ocarina": 2, "Bolero of Fire": 1, "Goron Tunic": 1, "Sarias Song": 1},
        (),
    )
    checks = ("Sheik in Crater", "Fire Temple Near Boss Chest")
    before = logic.search(inventory)
    assert not before.can_reach("DMC Central Local", ADULT)
    for name in checks:
        assert not before.can_access(loaded.world.locations[name], ADULT), (mode, name)
    after = logic.search(replace(inventory, counts={**inventory.counts, "Progressive Hookshot": 1}))
    assert after.can_reach("DMC Central Local", ADULT)
    for name in checks:
        assert after.can_access(loaded.world.locations[name], ADULT), (mode, name)


def test_settings_only_paired_preview_defers_seed_specific_return_conflict():
    from clawshot.app.schema import validate

    settings = Settings(door_of_time="open", dungeon_entrances="paired")
    assert validate(text=settings.to_string()) == settings


@pytest.mark.parametrize("number, refused", [(0, True), (6, False)])
def test_numbered_validation_and_tracker_use_the_actual_return_map(tmp_path, number, refused):
    from clawshot.app.schema import validate

    settings = Settings(door_of_time="open", dungeon_entrances="paired")
    effective, world = prepare(load_spec(), settings, seed=number)
    conflict = return_guarantee_conflict(world, effective)
    assert bool(conflict) is refused, (number, entrances.metadata(world), conflict)
    if refused:
        with pytest.raises(ValueError, match="age_return_guarantee"):
            validate(text=settings.to_string(), seed=number)
    else:
        assert validate(text=settings.to_string(), seed=number) == settings
    loaded = load_world(tracked(tmp_path, number, effective, world))
    assert loaded.available is not refused, (number, loaded.reason)
    if not refused:
        assert entrances.metadata(loaded.world) == entrances.metadata(world)


@pytest.mark.parametrize("number", [0, 6], ids=["identity", "swapped"])
def test_paired_forest_warp_keeps_native_landing_rule_and_spoiler_tracker_region(tmp_path, number):
    spec = load_spec()
    native = next(row for row in spec["regions"] if row["name"] == "Phantom Ganon Blue Warp")
    settings, world = prepare(spec, Settings(dungeon_entrances="paired"), seed=number)
    warp = world.regions["Phantom Ganon Blue Warp"]
    assert {edge.target for edge in warp.exits} == {"Kokiri Forest"}
    compiled, _ = entrances.prepare_spec(spec, settings, number)
    paired = next(row for row in compiled["regions"] if row["name"] == native["name"])
    assert paired["exits"]["Kokiri Forest"] == native["exits"]["Kokiri Forest"]
    seed = Seed(world, number, settings, {}, [], [])
    forest = next(row for row in spoiler(seed)["entrances"]["connections"] if row["dungeon_id"] == "forest")
    assert forest["native_blue_warp"] == "Kokiri Forest"
    loaded = load_world(tracked(tmp_path, number, settings, world))
    assert loaded.available, loaded.reason
    assert targets(loaded.world, "Phantom Ganon Blue Warp") == {"Kokiri Forest"}


def test_changed_native_warp_target_is_refused_not_silently_replaced():
    spec = load_spec()
    warp = next(row for row in spec["regions"] if row["name"] == "Phantom Ganon Blue Warp")
    warp["exits"]["Fire Temple Lower"] = warp["exits"].pop("Kokiri Forest")
    with pytest.raises(FillError, match="unsupported native blue-warp graph"):
        prepare(spec, Settings(dungeon_entrances="paired"), seed=6)
