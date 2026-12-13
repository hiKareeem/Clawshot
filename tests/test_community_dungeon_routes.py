"""Approved conservative water/metal-wall gates; in-game qualification remains pending."""

from dataclasses import replace

import pytest

from clawshot.generate import Seed, Settings, spoiler
from clawshot.world import ADULT, CHILD, Search, build_world, load_spec
from clawshot.world.load import WorldError
from clawshot.world.rules import DAY

KEY = "Bottom of the Well Freestanding Key"
LOBBY = "Spirit Temple Lobby"
BRIDGES = "Child Spirit Temple Beyond Metal Bridges"
BRIDGE_CHEST = "Spirit Temple Child Bridge Chest"
STICK = ("Deku Stick (1)",)
LULLABY = ("Fairy Ocarina", "Zeldas Lullaby")
DIAMONDS = ("Silver Rupee (Spirit Temple Child Early Torches)",) * 5


@pytest.fixture(scope="module")
def world():
    return build_world(load_spec(), {"free_bombchu_drops": True, "shuffle_master_sword": True})


@pytest.mark.parametrize(
    "inventory,expected",
    [
        (STICK, False),
        (("Dins Fire", "Magic Meter"), False),
        (STICK + ("Silver Scale",), False),
        (STICK + ("Golden Scale",), False),
        (STICK + ("Zeldas Lullaby",), False),
        (LULLABY, False),
        (LULLABY + STICK, True),
        (LULLABY + ("Magic Meter",), False),
        (LULLABY + ("Dins Fire",), True),
        (LULLABY + ("Dins Fire", "Magic Meter"), True),
    ],
)
def test_west_well_key_keeps_fire_and_requires_playable_lullaby(world, inventory, expected):
    counts = Search(world, inventory).counts
    assert world.locations[KEY].rule(counts, CHILD, DAY) is expected


@pytest.mark.parametrize(
    "inventory,expected",
    [
        (STICK + ("Slingshot",), False),
        (STICK + ("Boomerang",), True),
        (("Boomerang", "Slingshot"), True),
        (("Boomerang", "Kokiri Sword"), True),
        (("Boomerang",), False),
        (STICK + DIAMONDS, True),
        (STICK + DIAMONDS[:-1], False),
        (("Bomb Bag", "Goron Bracelet"), False),
        (STICK + ("Bomb Bag", "Bombchus (5)"), False),
        (("Deku Nuts (5)", "Slingshot"), False),
    ],
)
def test_child_bridge_removes_only_the_remote_slingshot_alternative(world, inventory, expected):
    rule = next(edge.rule for edge in world.regions[LOBBY].exits if edge.target == BRIDGES)
    counts = Search(world, inventory).counts
    assert rule(counts, CHILD, DAY) is expected
    assert not rule(counts, ADULT, DAY)


def test_existing_unverified_bombchu_bridge_trick_stays_off():
    with pytest.raises(WorldError, match="logic_spirit_child_bombchu stays off until it is verified"):
        build_world(load_spec(), {"free_bombchu_drops": True, "logic_spirit_child_bombchu": True})


def test_slingshot_still_opens_the_independent_higher_child_climb(world):
    local = replace(world, start=LOBBY)
    search = Search(local, ["Slingshot", *(["Small Key (Spirit Temple)"] * 5)])
    search.update()
    assert not search.can_reach(BRIDGES, CHILD)
    assert search.can_reach("Child Spirit Before Locked Door", CHILD)
    assert search.can_access(local.locations["Spirit Temple Child Climb North Chest"], CHILD)


@pytest.mark.parametrize(
    "target,reward,inventory",
    [(KEY, "Zeldas Lullaby", LULLABY[:1] + STICK), (BRIDGE_CHEST, "Boomerang", STICK)],
)
def test_spoiler_defers_affected_reward_until_its_missing_route_item(target, reward, inventory):
    spec = load_spec()
    source = next(
        region
        for region in spec["regions"]
        if (target == KEY and target in region.get("locations", {}))
        or (target == BRIDGE_CHEST and region["name"] == LOBBY)
    )
    incoming = "Synthetic Route Item"
    source["locations"][incoming] = "True"
    spec["locations"][incoming] = {
        "type": "Song" if target == KEY else "Chest",
        "vanilla": reward,
        "source": "synthetic",
    }
    spec["start"] = source["name"]
    world = build_world(spec)
    world = replace(world, start_items=(*world.start_items, *inventory))
    placements = {incoming: reward, target: "Kokiri Sword"}
    search = Search(world)
    search.update()
    assert not search.can_access(world.locations[target], CHILD)
    spheres = search.collect_spheres(placements)
    assert spheres == [[incoming], [target]]
    seed = Seed(world, 30, Settings(), placements, list(placements), spheres)
    assert spoiler(seed)["spheres"] == [{incoming: reward}, {target: "Kokiri Sword"}]
