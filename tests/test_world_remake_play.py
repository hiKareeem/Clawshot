"""Kareem's play findings, with prerequisites kept around each newly verified route."""

import pytest

from clawshot.generate import Settings, prepare
from clawshot.world import ADULT, CHILD, Search, build_world, load_spec


def starting_at(region, age=CHILD, **logic):
    spec = load_spec()
    spec["settings"]["starting_age"] = age
    spec["start"] = "Playtest Start"
    spec["regions"].append({"name": "Playtest Start", "exits": {region: "is_starting_age"}})
    return build_world(spec, logic)


@pytest.mark.parametrize("weapon", ["Slingshot", "Boomerang"])
def test_child_can_drop_the_slingshot_room_exit_with_either_weapon(weapon):
    world = starting_at("Deku Tree Slingshot Room")
    search = Search(world)
    assert not search.can_reach("Deku Tree Lobby", CHILD)
    search.collect(weapon)
    assert search.can_reach("Deku Tree Lobby", CHILD)
    assert not search.can_reach("Deku Tree Lobby", ADULT)


def test_bow_exit_alternative_is_retained_for_adult_only():
    world = starting_at("Deku Tree Slingshot Room", ADULT)
    search = Search(world, ["Bow"])
    assert search.can_reach("Deku Tree Lobby", ADULT)
    assert not search.can_reach("Deku Tree Lobby", CHILD)


def test_boomerang_opens_basement_eye_but_does_not_burn_the_web():
    world = starting_at("Deku Tree Basement")
    search = Search(world, ["Boomerang", "Deku Shield"])
    assert not search.can_reach("Deku Tree Basement Back Room", CHILD)
    search.collect("Deku Stick (1)")
    assert search.can_reach("Deku Tree Basement Back Room", CHILD)
    assert search.can_reach("Queen Gohma Boss Room", CHILD)


def test_back_room_token_needs_fire_but_not_explosives():
    world = starting_at("Deku Tree Basement Back Room")
    token = world.locations["Deku Tree GS Basement Back Room"]
    assert not Search(world, ["Boomerang", "Slingshot"]).can_access(token, CHILD)
    # Sticks supply both the candle route and damage against the ordinary Skulltula.
    assert Search(world, ["Boomerang", "Deku Stick (1)"]).can_access(token, CHILD)


def test_back_room_slingshot_can_kill_but_cannot_fetch_the_token():
    world = starting_at("Deku Tree Basement")
    token = world.locations["Deku Tree GS Basement Back Room"]
    search = Search(world, ["Deku Stick (1)", "Slingshot", "Hookshot"])
    assert search.can_reach("Deku Tree Basement Back Room", CHILD)
    assert not search.can_access(token, CHILD)
    search.collect("Boomerang")
    assert search.can_access(token, CHILD)


def test_back_room_adult_bow_can_clear_the_blocker_but_needs_the_hookshot():
    # Local route only: the ordinary Deku Tree entrance is still child-only.
    world = starting_at("Deku Tree Basement", ADULT, shuffle_master_sword=True)
    token = world.locations["Deku Tree GS Basement Back Room"]
    search = Search(world, ["Bow", "Boomerang"])
    assert search.can_reach("Deku Tree Basement Back Room", ADULT)
    assert not search.can_access(token, ADULT)
    search.collect("Hookshot")
    assert search.can_access(token, ADULT)


def test_bow_and_hookshot_do_not_open_the_deku_tree_to_adults():
    world = starting_at("KF Outside Deku Tree", ADULT)
    assert not Search(world, ["Bow", "Hookshot"]).can_reach("Deku Tree Lobby", ADULT)


@pytest.mark.parametrize("stun", ["Slingshot", "Boomerang", "Deku Nuts (5)"])
def test_gohma_stun_still_needs_a_damaging_weapon(stun):
    world = starting_at("Queen Gohma Boss Room")
    search = Search(world, [stun])
    assert not search.holds("Defeat Queen Gohma")
    search.collect("Kokiri Sword")
    assert search.holds("Defeat Queen Gohma")


def test_sword_alone_does_not_stun_gohma():
    world = starting_at("Queen Gohma Boss Room")
    assert not Search(world, ["Kokiri Sword"]).holds("Defeat Queen Gohma")


@pytest.mark.parametrize(
    "items",
    [[], ["Kokiri Sword"], ["Hylian Shield"], ["Kokiri Sword", "Boomerang"]],
)
def test_free_shield_cannot_bootstrap_kept_mido(items):
    world = build_world(load_spec())
    search = Search(world, items)
    assert not search.holds("Deku Shield")
    assert not search.can_reach("KF Outside Deku Tree", CHILD)
    assert not search.can_reach("Deku Tree Slingshot Room", CHILD)


def test_post_mido_free_shield_opens_the_scrub_without_buying_a_deku_shield():
    world = build_world(load_spec())
    search = Search(world, ["Kokiri Sword", "Hylian Shield"])
    assert search.can_reach("KF Outside Deku Tree", CHILD)
    assert search.holds("Deku Shield")
    assert not search.holds("Buy Deku Shield")
    assert not search.can_reach("Deku Tree Slingshot Room", CHILD)
    assert not search.holds("Defeat Queen Gohma")
    assert not search.can_reach("LW Bridge From Forest", CHILD)
    search.collect("Boomerang")
    assert search.can_reach("Deku Tree Slingshot Room", CHILD)


@pytest.mark.parametrize("forest", ["closed", "closed_deku", "open"])
def test_free_shield_follows_the_merged_forest_mode_without_bootstrapping_mido(forest):
    _, world = prepare(load_spec(), Settings(forest=forest))
    search = Search(world)
    assert search.holds("Deku Shield") is (forest == "open")
    assert not search.holds("Kokiri Sword")
    assert not search.can_reach("Deku Tree Slingshot Room", CHILD)
    assert search.can_reach("LW Bridge From Forest", CHILD) is (forest != "closed")
    search.collect("Boomerang")
    assert search.can_reach("Deku Tree Slingshot Room", CHILD) is (forest == "open")


def test_adult_cannot_claim_the_child_shopkeepers_free_shield():
    world = starting_at("KF Kokiri Shop", ADULT)
    search = Search(world, ["Kokiri Sword", "Hylian Shield"])
    assert not search.holds("Deku Shield")


@pytest.mark.parametrize("weapon", ["Slingshot", "Boomerang"])
def test_jabu_tonsil_switch_needs_a_projectile_not_bombs(weapon):
    world = starting_at("Jabu Jabus Belly Beginning")
    search = Search(world, ["Bomb Bag", "Goron Bracelet"])
    assert not search.can_reach("Jabu Jabus Belly Main", CHILD)
    search.collect(weapon)
    assert search.can_reach("Jabu Jabus Belly Main", CHILD)


def test_jabu_boomerang_opens_the_route_but_cannot_clear_the_room_9_stingers():
    world = starting_at("Jabu Jabus Belly Beginning")
    search = Search(world, ["Boomerang"])
    chest = world.locations["Jabu Jabus Belly Boomerang Chest"]
    assert search.can_access(world.locations["Jabu Jabus Belly Compass Chest"], CHILD)
    assert not search.can_access(chest, CHILD)
    search.collect("Slingshot")
    assert search.can_access(chest, CHILD)


def test_child_heart_piece_grave_needs_night_access_but_no_song_bombs_or_weapon():
    world = starting_at("Graveyard")
    chest = world.locations["Graveyard Heart Piece Grave Chest"]
    search = Search(world)
    assert not search.can_access(chest, CHILD)
    search.collect("Time Flows")
    assert search.can_access(chest, CHILD)


def test_adult_heart_piece_grave_needs_no_child_time_event_or_song():
    world = starting_at("Graveyard", ADULT)
    search = Search(world)
    assert search.can_access(world.locations["Graveyard Heart Piece Grave Chest"], ADULT)
    assert not search.holds("Time Flows")


def graveyard_starting_at(region, age=CHILD):
    world = starting_at(region, age)
    # Keep the real grave rules but exclude unrelated overworld fairy sources.
    world.regions["Graveyard"].exits = [
        exit_ for exit_ in world.regions["Graveyard"].exits if exit_.target.endswith("Grave")
    ]
    return world


@pytest.mark.parametrize("explosives", ["Bomb Bag", "Bombchus (5)"])
def test_fairy_only_grave_needs_explosives_and_a_bottle_not_a_redead_weapon(explosives):
    world = graveyard_starting_at("Graveyard Fairy Grave")
    search = Search(world, [explosives])
    assert not search.holds("Fairy")
    search.collect("Bottle")
    if explosives == "Bomb Bag":
        assert not search.holds("Fairy")
        search.collect("Goron Bracelet")
    else:
        # Kareem, 2026-11-24 (Longshot 3.2.0 / Clawshot 0.2.6):
        # Bought Bombchus were unusable without the Bomb Bag, even with Goron's Bracelet.
        assert not search.holds("Fairy")
        search.collect("Bomb Bag")
    assert search.holds("Fairy")


def test_hammer_opens_the_fairy_grave_wall_but_the_fairies_still_need_a_bottle():
    # Round 21 (plans/rounds/r21-hammer.md, class cracked wall): the WallCrack takes Hammer 100, like bombs.
    world = graveyard_starting_at("Graveyard Fairy Grave", ADULT)
    search = Search(world, ["Megaton Hammer"])
    assert not search.holds("Fairy")
    search.collect("Bottle")
    assert search.holds("Fairy")


def test_shield_grave_does_not_contain_the_fairy_pool():
    world = graveyard_starting_at("Graveyard Shield Grave")
    search = Search(world, ["Bottle", "Bomb Bag"])
    assert not search.holds("Fairy")
    assert not search.can_reach("Graveyard Fairy Grave", CHILD)
    search.collect("Time Flows")
    assert search.can_reach("Graveyard Fairy Grave", CHILD)
    assert not search.holds("Fairy")
    search.collect("Goron Bracelet")
    assert search.holds("Fairy")


def test_child_can_open_shield_grave_chest_without_a_weapon():
    world = graveyard_starting_at("Graveyard")
    search = Search.child_only(world)
    chest = world.locations["Graveyard Shield Grave Chest"]
    assert not search.can_access(chest, CHILD)
    search.collect("Time Flows")
    assert search.can_access(chest, CHILD)
