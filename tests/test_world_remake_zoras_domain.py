"""The Domain's remake cover and age-specific King Zora passage."""

import pytest

from clawshot.generate import Settings, prepare
from clawshot.world import ADULT, CHILD, Search, build_world, load_spec


@pytest.fixture(scope="module")
def world():
    spec = load_spec()
    spec["start"] = "Zoras Domain"
    return prepare(spec, Settings())[1]


@pytest.mark.parametrize(
    ("age", "items", "opened"),
    [
        (CHILD, [], False),
        (ADULT, [], False),
        (CHILD, ["Fairy Ocarina", "Song of Storms"], False),
        (ADULT, ["Ocarina of Time", "Song of Storms"], False),
        (CHILD, ["Megaton Hammer"], False),
        (ADULT, ["Megaton Hammer"], True),
        (CHILD, ["Progressive Bomb Bag", "Goron Bracelet"], True),
        (ADULT, ["Progressive Bomb Bag", "Progressive Strength"], True),
        (ADULT, ["Progressive Bomb Bag"], False),
        (ADULT, ["Progressive Bomb Bag", "Bombchus (20)"], True),
        (ADULT, ["Dins Fire", "Progressive Magic"], False),
    ],
)
def test_domain_hole_uses_a_usable_blast_or_hammer_not_storms(world, age, items, opened):
    search = Search.child_only(world, items) if age == CHILD else Search.adult_after_pull(world, items)
    assert search.can_reach("ZD Storms Grotto", age) is opened


@pytest.fixture(scope="module", params=["closed", "adult", "open"])
def king_passage_worlds(request):
    worlds = {}
    for start in ("Zoras Domain", "Zoras Fountain"):
        spec = load_spec()
        spec["start"] = start
        spec["settings"]["zora_fountain"] = request.param
        worlds[start] = build_world(spec)
    return request.param, worlds


@pytest.mark.parametrize(
    ("start", "target"),
    [("Zoras Domain", "Zoras Fountain"), ("Zoras Fountain", "Zoras Domain")],
)
def test_adult_passes_king_both_ways_without_letter(king_passage_worlds, start, target):
    _, worlds = king_passage_worlds
    search = Search.adult_after_pull(worlds[start])
    assert search.can_reach(target, ADULT)
    assert search.inventory(ADULT).get("Deliver Letter", 0) == 0


@pytest.mark.parametrize(
    ("start", "target"),
    [("Zoras Domain", "Zoras Fountain"), ("Zoras Fountain", "Zoras Domain")],
)
@pytest.mark.parametrize("delivered", [False, True])
def test_child_passage_keeps_letter_and_fountain_settings(king_passage_worlds, start, target, delivered):
    mode, worlds = king_passage_worlds
    search = Search.child_only(worlds[start], ["Deliver Letter"] if delivered else [])
    assert search.can_reach(target, CHILD) is (delivered or mode == "open")


def test_child_can_still_deliver_rutos_letter(king_passage_worlds):
    mode, worlds = king_passage_worlds
    search = Search.child_only(worlds["Zoras Domain"], ["Rutos Letter"])
    assert search.can_reach("Zoras Fountain", CHILD)
    if mode != "open":
        assert search.holds("Deliver Letter")


def test_adult_passage_does_not_supply_thaw_or_diving_equipment(king_passage_worlds):
    _, worlds = king_passage_worlds
    world = worlds["Zoras Domain"]
    search = Search.adult_after_pull(world)
    assert search.can_reach("Zoras Fountain", ADULT)
    assert not search.can_reach("ZF Underwater", ADULT)
    assert not search.can_access(world.locations["ZD King Zora Thawed"], ADULT)
