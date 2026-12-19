"""First prize only: invented placement trees/saves and the public logic data, never game fixtures."""

import copy
import json
import tomllib
from collections import Counter
from dataclasses import replace
from pathlib import Path

import pytest
from test_tracker_state import parse

from clawshot import treasure_game as tcg
from clawshot.census.definitions import Definition
from clawshot.census.definitions import load as load_definitions
from clawshot.census.scan import CHEST, TREASURE_GAME_BOX, TREASURE_GAME_REWARD, Location
from clawshot.formats import byml
from clawshot.generate import FillError, Seed, Settings, from_placements, generate, hints, prepare, spoiler
from clawshot.generate.fill import allowed, is_restricted, shuffled_locations
from clawshot.generate.names import load as load_names
from clawshot.patch import events, gifts
from clawshot.patch.items import load as load_items
from clawshot.patch.plan import PatchError, link, make_plan, remake_vanilla
from clawshot.patch.write import patch_tree
from clawshot.tracker import build_state, load_seed
from clawshot.tracker.state import every_check
from clawshot.world import ADULT, CHILD, Search, build_world, load_spec
from clawshot.world.rules import DAY, NIGHT

OTHER = "Invented ordinary chest"
OTHER_HASH = 404
REPEAT_HASH = 6781536951709667179
RELEASED = (
    "Boomerang",
    "Dins Fire",
    "Farores Wind",
    "Nayrus Love",
    "Lens of Truth",
    "Fire Arrows",
    "Ice Arrows",
    "Light Arrows",
    "Fairy Ocarina",
    "Ocarina of Time",
    "Magic Meter (Single)",
    "Magic Meter (Double)",
    "Sarias Song",
)
TARGETED = {
    "Small Key (Forest Temple)": "SmallKey",
    "Boss Key (Forest Temple)": "BossKey",
    "Boss Key (Ganons Castle)": "GanonBossKey",
    "Map (Forest Temple)": "Map",
    "Compass (Forest Temple)": "Compass",
    "Small Key (Thieves Hideout)": "HideoutSmallKey",
}
RAW = (
    "Progressive Hookshot",
    "Progressive Strength",
    "Progressive Scale",
    "Progressive Wallet",
    "Progressive Bomb Bag",
    "Progressive Quiver",
    "Progressive Slingshot",
    "Progressive Magic",
)
CATALOGUE = tomllib.loads(
    (Path(__file__).parents[1] / "src/clawshot/data/world/items.toml").read_text(encoding="utf-8")
)["items"]
RINGS = {name: row["type"] for name, row in CATALOGUE.items() if row["type"].endswith("KeyRing")}
# Closed classification: a newly introduced key type must receive an explicit source-policy review.
TYPE_POLICY = {
    "BossKey": "held",
    "Compass": "held",
    "Drop": "existing-policy",
    "DungeonReward": "existing-policy",
    "Event": "existing-policy",
    "GanonBossKey": "held",
    "HideoutSmallKey": "held",
    "HideoutSmallKeyRing": "held",
    "Item": "existing-policy",
    "Map": "held",
    "Refill": "existing-policy",
    "Shop": "existing-policy",
    "SilverRupee": "dungeon-restricted",
    "SmallKey": "held",
    "SmallKeyRing": "held",
    "Song": "existing-policy",
    "TCGSmallKey": "held",
    "TCGSmallKeyRing": "held",
    "Token": "existing-policy",
}


def spec():
    items = {name: {} for name in (*RELEASED, *RAW)}
    items.update({name: {"type": kind} for name, kind in TARGETED.items()})
    items.update({name: {"type": kind} for name, kind in RINGS.items()})
    items["Sarias Song"] = {"type": "Song"}
    items["Piece of Heart"] = {"class": "priority"}
    return {
        "start": "Market",
        "goal": "True",
        "items": items,
        "regions": [
            {
                "name": "Market",
                "area": "Market",
                "locations": {
                    tcg.FIRST_PRIZE: {"type": "Chest", "rule": "True", "vanilla": "Piece of Heart"},
                    OTHER: {"type": "Chest", "rule": "True", "vanilla": "Boomerang"},
                },
            }
        ],
    }


def source(**changes):
    value = Location(
        id=tcg.FIRST_HASH,
        kind=TREASURE_GAME_REWARD,
        area="Market",
        room=None,
        files=(tcg.FILE,),
        ages="child",
        position=(0.0, 0.0, 0.0),
        actor=tcg.ACTOR,
        vanilla_item="Obj_Heart_Piece",
        event=tcg.EVENT,
        has_save_flag=True,
    )
    return replace(value, **changes)


def definition(value, name=tcg.FIRST_PRIZE):
    return Definition(value.id, value.kind, value.area, name, value.vanilla_item, name)


def patched_log(seed):
    first = source()
    other = source(id=OTHER_HASH, kind=CHEST, actor="Obj_TBox_A_02", event=None, vanilla_item="Item_Boomerang")
    links = link(seed.world, seed.shuffled, [definition(first), definition(other, OTHER)], [first, other])
    result = spoiler(seed)
    result["patch"] = make_plan(seed, links, load_items(), events.load()).as_dict()
    return result


@pytest.fixture(scope="module")
def prepared():
    return prepare(load_spec(), Settings())


@pytest.fixture(scope="module")
def clocked():
    return prepare(load_spec(), Settings(logic={"ensure_tod_access": True}))[1]


def test_only_first_prize_joins_the_existing_chest_pool(prepared):
    settings, world = prepared
    held = copy.deepcopy(load_spec())
    held["locations"][tcg.FIRST_PRIZE]["keep_vanilla"] = "synthetic admission control"
    control_settings, control = prepare(held, Settings())
    old, new = shuffled_locations(control, control_settings), shuffled_locations(world, settings)
    assert set(new) - set(old) == {tcg.FIRST_PRIZE}
    assert set(old) - set(new) == set()
    assert Counter(world.locations[n].vanilla for n in new) - Counter(control.locations[n].vanilla for n in old) == {
        "Piece of Heart (Treasure Chest Game)": 1,
    }
    assert settings == control_settings
    for name, location in world.locations.items():
        if name != tcg.FIRST_PRIZE:
            old_location = control.locations[name]
            assert location.rule.text == old_location.rule.text
            assert location.rule.reads == old_location.rule.reads
            assert replace(location, rule=old_location.rule) == old_location
    game_defs = [d for d in load_definitions() if d.kind in (TREASURE_GAME_BOX, TREASURE_GAME_REWARD)]
    assert {d.id for d in game_defs if (d.oot_randomizer_name or d.name) in new} == {tcg.FIRST_HASH}
    assert not any(str(REPEAT_HASH) in description.ids for description in load_names().values())


@pytest.mark.parametrize(
    ("age", "time", "flowing", "expected"),
    [
        (CHILD, NIGHT, True, True),
        (CHILD, DAY, True, False),
        (CHILD, NIGHT, False, False),
        (ADULT, NIGHT, True, False),
    ],
)
def test_native_entry_keeps_child_night_and_time_flow(clocked, age, time, flowing, expected):
    gate = next(e.rule for e in clocked.regions["Market"].exits if e.target == "Market Treasure Chest Game")
    assert bool(gate({"Time Flows": int(flowing)}, age, time)) is expected


@pytest.mark.parametrize(
    ("inventory", "expected"),
    [
        ([], False),
        (["Progressive Magic"], False),
        (["Small Key (Treasure Chest Game)"] * 6, False),
        (["Lens of Truth"], False),
        (["Lens of Truth", "Magic Meter (Single)"], False),
        (["Lens of Truth", "Progressive Magic"], True),
    ],
)
def test_lens_and_logical_magic_prove_prize_without_persistent_keys(prepared, inventory, expected):
    _, world = prepared
    local = replace(world, start="Market Treasure Chest Game")
    search = Search.child_only(local, inventory)
    assert search.can_access(local.locations[tcg.FIRST_PRIZE], CHILD) is expected
    if expected:
        assert search.inventory(CHILD).get("Magic Meter", 0) >= 1
        assert search.inventory(CHILD).get("Progressive Wallet", 0) == 0  # 10 rupees fits the native wallet.


@pytest.mark.parametrize("item", TARGETED)
def test_targeted_rewards_are_refused_even_for_external_placements(item):
    settings = Settings(dungeon_items="all_anywhere", shuffle_hideout_keys=True, songs="anywhere")
    effective, world = prepare(spec(), settings)
    assert not allowed(world, effective, tcg.FIRST_PRIZE, item)
    assert allowed(world, effective, OTHER, item)  # The ceiling belongs to this source, not the item globally.
    with pytest.raises(FillError, match="Market Treasure Chest Game Reward: may not hold"):
        from_placements(spec(), 17, settings, {tcg.FIRST_PRIZE: item, OTHER: "Boomerang"})


@pytest.mark.parametrize("item", RAW)
def test_progressive_sets_can_use_the_first_prize_through_existing_chest_admission(item):
    settings = Settings()
    effective, world = prepare(spec(), settings)
    assert allowed(world, effective, tcg.FIRST_PRIZE, item)
    assert allowed(world, effective, OTHER, item)
    result = from_placements(spec(), 17, settings, {tcg.FIRST_PRIZE: item, OTHER: "Boomerang"})
    assert Counter(result.placements.values()) == {item: 1, "Boomerang": 1}


def test_every_catalogue_type_and_targeted_alias_has_an_explicit_delivery_policy():
    assert {row["type"] for row in CATALOGUE.values()} == set(TYPE_POLICY)
    assert {kind for kind, policy in TYPE_POLICY.items() if policy == "held"} == tcg.HELD_TYPES
    settings, world = prepare(load_spec(), Settings(dungeon_items="all_anywhere", shuffle_hideout_keys=True))
    first = world.locations[tcg.FIRST_PRIZE]
    for name, row in CATALOGUE.items():
        if TYPE_POLICY[row["type"]] == "held":
            assert name in first.excluded_items, (name, row["type"])
            assert not allowed(world, settings, tcg.FIRST_PRIZE, name), (name, row["type"])
        elif TYPE_POLICY[row["type"]] == "dungeon-restricted":
            assert is_restricted(world, settings, name), name
            assert not allowed(world, settings, tcg.FIRST_PRIZE, name), name


@pytest.mark.parametrize("item", RINGS)
def test_real_named_rings_cannot_be_forced_into_first_prize(item):
    settings = Settings(dungeon_items="all_anywhere", shuffle_hideout_keys=True)
    with pytest.raises(FillError, match="Market Treasure Chest Game Reward: may not hold"):
        from_placements(spec(), 17, settings, {tcg.FIRST_PRIZE: item, OTHER: "Boomerang"})


@pytest.mark.parametrize(
    "item",
    (
        "Small Key (Forest Temple)",
        "Small Key Ring (Thieves Hideout)",
        "Small Key Ring (Treasure Chest Game)",
    ),
)
def test_native_pool_override_cannot_force_an_unsafe_first_prize(item):
    settings = Settings(dungeon_items="all_anywhere")
    result = generate(spec(), 22, settings, attempts=1, vanilla={tcg.FIRST_PRIZE: item})
    assert result.placements[tcg.FIRST_PRIZE] == "Boomerang"
    assert result.placements[OTHER] == item
    assert Counter(result.placements.values()) == {item: 1, "Boomerang": 1}


@pytest.mark.parametrize("item", RELEASED)
def test_shared_payload_delivery_ceiling_does_not_claim_random_pool_or_route_eligibility(item):
    settings = Settings(songs="anywhere")
    effective, world = prepare(spec(), settings)
    assert allowed(world, effective, tcg.FIRST_PRIZE, item)
    assert allowed(world, effective, OTHER, item)
    result = from_placements(spec(), 18, settings, {tcg.FIRST_PRIZE: item, OTHER: "Piece of Heart"})
    assert result.placements[tcg.FIRST_PRIZE] == item


def test_player_examples_have_a_movable_source_and_no_first_prize_self_lock():
    settings = Settings(shuffle=("Chest", *gifts.GIFT_TYPES), songs="anywhere")
    original = gifts.logic_spec(load_spec(), settings)
    _, world = prepare(original, settings)
    original = gifts.restrict_spec(original, gifts.movable_checks(world, gifts.load()))
    settings, world = prepare(original, settings)
    moving = shuffled_locations(world, settings)
    examples = [
        "Boomerang",
        "Dins Fire",
        "Farores Wind",
        "Nayrus Love",
        "Ice Arrows",
        "Light Arrows",
        "Fairy Ocarina",
        "Ocarina of Time",
        *(name for name, row in CATALOGUE.items() if row["type"] == "Song"),
    ]
    for item in examples:
        assert any(world.locations[name].vanilla == item for name in moving), item
        assert allowed(world, settings, tcg.FIRST_PRIZE, item), item
        other_items = [name for name in world.items if name != item]
        other_items += [name for name in world.progressive if name != item]
        assert Search.child_only(world, other_items).can_access(world.locations[tcg.FIRST_PRIZE], CHILD), item
    assert not any(world.locations[name].vanilla == "Fire Arrows" for name in moving)
    without_lens = [name for name in world.items if name != "Lens of Truth"] + list(world.progressive)
    assert not Search.child_only(world, without_lens).can_access(world.locations[tcg.FIRST_PRIZE], CHILD)


@pytest.mark.parametrize("item", ("Dins Fire", "Sarias Song", "Ocarina of Time"))
def test_tcg_release_never_lifts_an_existing_item_destination_hold(item):
    settings = Settings(item_location_types={item: ("NPC",)})
    effective, world = prepare(spec(), settings)
    assert not allowed(world, effective, tcg.FIRST_PRIZE, item)
    assert not allowed(world, effective, OTHER, item)


def test_existing_reward_slot_only_mode_still_excludes_stones_and_medallions(prepared):
    settings, world = prepared
    settings = replace(settings, dungeon_rewards=True)
    for name, item in world.items.items():
        if item.stone or item.medallion:
            assert not allowed(world, settings, tcg.FIRST_PRIZE, name)


def test_source_ceiling_preserves_existing_check_exclusions():
    original = spec()
    original["regions"][0]["locations"][tcg.FIRST_PRIZE]["excluded_items"] = ["Boomerang"]
    effective, world = prepare(original, Settings())
    assert not allowed(world, effective, tcg.FIRST_PRIZE, "Boomerang")
    assert allowed(world, effective, OTHER, "Boomerang")


def test_sliced_world_without_prize_has_no_special_restrictions():
    cut = spec()
    del cut["regions"][0]["locations"][tcg.FIRST_PRIZE]
    settings, world = prepare(cut, Settings())
    assert allowed(world, settings, OTHER, "Progressive Hookshot")
    assert world.locations[OTHER].excluded_items == ()


@pytest.mark.parametrize(
    "changes",
    [
        {"files": ("Banc/Invented/Other_Static.bcett.byml.zs",)},
        {"actor": "Obj_TBox_A_02"},
        {"event": "InventedOpening"},
        {"kind": CHEST},
        {"area": "Invented"},
    ],
)
def test_only_the_played_file_actor_kind_and_opening_are_admitted(changes):
    original, changed = source(), source(**changes)
    with pytest.raises(PatchError, match="first-prize file, Hash, actor or opening differs"):
        link(build_world(spec()), [tcg.FIRST_PRIZE], [definition(original)], [changed])


@pytest.mark.parametrize(
    ("kind", "actor_hash"),
    [
        (TREASURE_GAME_REWARD, REPEAT_HASH),
        (TREASURE_GAME_BOX, 707),
    ],
)
def test_repeat_prize_and_room_box_cannot_be_admitted_as_chests(kind, actor_hash):
    value = source(kind=kind, id=actor_hash)
    altered = spec()
    altered["regions"][0]["locations"] = {
        "Not the first prize": {"rule": "True", "type": "Chest", "vanilla": "Boomerang"}
    }
    with pytest.raises(PatchError, match="seeds shuffle chests only"):
        link(build_world(altered), ["Not the first prize"], [definition(value, "Not the first prize")], [value])


def test_production_plan_and_writer_change_only_the_first_drop_and_keep_every_other_actor():
    value = source()
    world = build_world(spec())
    links = link(world, [tcg.FIRST_PRIZE], [definition(value)], [value])
    assert remake_vanilla(world, links, load_items()) == {tcg.FIRST_PRIZE: "Piece of Heart"}
    seed = Seed(world, 19, Settings(), {tcg.FIRST_PRIZE: "Boomerang"}, [tcg.FIRST_PRIZE], [[tcg.FIRST_PRIZE]])
    plan = make_plan(seed, links, load_items(), events.load())
    original = {
        "Actors": [
            {
                "Hash": byml.U64(tcg.FIRST_HASH),
                "Gyaml": tcg.ACTOR,
                "Dynamic": {
                    "Drop__DropActor": "Obj_Heart_Piece",
                    "DropViewActor": "InventedHeartPreview",
                    "GetEventName": tcg.EVENT,
                    "IsEnableRepeatOpen": True,
                },
            },
            {"Hash": byml.U64(REPEAT_HASH), "Gyaml": tcg.ACTOR, "Dynamic": {"Drop__DropActor": "TBox_Rupee_Red"}},
            *[
                {"Hash": byml.U64(700 + i), "Gyaml": "Obj_HrlCity_Shop_TBox_A_01", "Dynamic": {"invented": i}}
                for i in range(10)
            ],
        ]
    }
    changed = copy.deepcopy(original)
    patch_tree(changed, tcg.FILE, plan)
    assert changed["Actors"][0]["Dynamic"]["Drop__DropActor"] == "Item_Boomerang"
    assert plan.changes[0].kept_event.name == tcg.EVENT
    assert plan.changes[0].key_event is None
    changed["Actors"][0]["Dynamic"]["Drop__DropActor"] = "Obj_Heart_Piece"
    assert byml.read(byml.write(changed)) == original


def test_hint_and_tracker_name_assigned_reward_not_native_heart_piece(tmp_path):
    seed = from_placements(spec(), 20, Settings(), {tcg.FIRST_PRIZE: "Boomerang", OTHER: "Piece of Heart"})
    seed = replace(
        seed, hints=(hints.Hint("Invented Stone", "Hint0", "always", "Market", tcg.FIRST_PRIZE, "Boomerang"),)
    )
    log = patched_log(seed)
    assert log["locations"][tcg.FIRST_PRIZE]["name"] == "Treasure Chest Game: first prize"
    assert "Treasure Chest Game: first prize" in log["hints"][0]["text"]
    assert "Boomerang" in log["hints"][0]["text"] and "Heart" not in log["hints"][0]["text"]
    (tmp_path / "spoiler.json").write_text(json.dumps(log), encoding="utf-8")
    loaded = load_seed(tmp_path)
    check = next(c for c in loaded.checks if c.location == tcg.FIRST_PRIZE)
    assert (check.label, check.item, check.flags, check.hashes) == (
        "Treasure Chest Game: first prize",
        "Boomerang",
        ("MiniGame_ChoiceTreasure_IsClear",),
        (tcg.FIRST_HASH,),
    )
    assert all(REPEAT_HASH not in c.hashes for c in loaded.checks)


@pytest.mark.parametrize("reward", ("Boomerang", "Piece of Heart", *RAW))
@pytest.mark.parametrize(
    ("won", "owned", "opened", "expected"),
    [
        (False, 1, True, False),
        (True, 0, False, True),
        (None, 1, True, None),
    ],
)
def test_tracker_first_win_is_independent_of_item_and_chest_open_flag(tmp_path, won, owned, opened, expected, reward):
    other = "Piece of Heart" if reward == "Boomerang" else "Boomerang"
    seed = from_placements(spec(), 21, Settings(), {tcg.FIRST_PRIZE: reward, OTHER: other})
    (tmp_path / "spoiler.json").write_text(json.dumps(patched_log(seed)), encoding="utf-8")
    loaded = load_seed(tmp_path)
    actor = load_items().actor(reward)
    flags = {f"IsGet.{actor}": bool(owned), f"IsTreasureBoxOpen.{tcg.FIRST_HASH}": opened}
    if won is not None:
        flags["MiniGame_ChoiceTreasure_IsClear"] = won
    state = build_state(loaded, parse(flags, {f"PouchData.{actor}.StockNum": owned}, keys=(tcg.FIRST_HASH,)))
    row = next(c for c in every_check(state) if c["id"] == tcg.FIRST_PRIZE)
    assert row["collected"] is expected
