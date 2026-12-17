"""A single adult-Fairy rollback must change the response, not ownership, the melody, or other sites."""

import pytest

from clawshot.world import ADULT, CHILD, NIGHT, build_world, load_spec
from clawshot.world.rules import ALL_TIMES

KINDS = ("clock", "warp", "mido", "time_block", "lullaby", "scarecrow", "storms", "epona", "gossip")


def responses(world, tier, age):
    def edge(region, target):
        return next(e.rule for e in world.regions[region].exits if e.target == target)

    def event(region, name):
        return next(e.rule for e in world.regions[region].events if e.name == name)

    def play(rule, song, extra=None, time=ALL_TIMES):
        return rule({"Ocarina": tier, song: 1, **(extra or {})}, age, time)

    stone = event("ToT Entrance", "Fairy")
    oasis = event("Desert Colossus", "Fairy")
    bottle = {"Bottle": 1}
    return {
        ("clock", "recognize a warp melody without travelling"): play(
            world.locations["Free play"].rule, "Minuet of Forest"
        ),
        ("clock", "daytime shop at night"): play(edge("Kakariko Village", "Kak Bazaar"), "Suns Song", time=NIGHT),
        ("warp", "dispatch"): play(edge("Root Exits", "Minuet of Forest Warp"), "Minuet of Forest"),
        ("warp", "one-way landing with Prelude as the only escape"): play(
            edge("Requiem of Spirit Warp", "Desert Colossus"), "Prelude of Light"
        ),
        ("mido", "blocker"): play(edge("Lost Woods", "LW Beyond Mido"), "Sarias Song"),
        ("time_block", "Ice Cavern block"): play(
            world.locations["Ice Cavern Room 8 Chest (TBox_Rupee_Red)"].rule, "Song of Time"
        ),
        ("lullaby", "waterfall"): play(edge("Zora River", "ZR Behind Waterfall"), "Zeldas Lullaby"),
        ("scarecrow", "Pierre"): play(
            edge("DMC Central Local", "DMC Pierre Platform"), "Scarecrow Song", {"Progressive Hookshot": 2}
        ),
        ("storms", "grotto cover"): play(edge("GV Fortress Side", "GV Storms Grotto"), "Song of Storms"),
        ("storms", "oasis"): play(oasis, "Song of Storms", bottle),
        ("epona", "ranch"): play(event("Lon Lon Ranch", "Epona"), "Eponas Song", {"Malon Song Source Cleared": 1}),
        ("epona", "valley crossing"): play(edge("Gerudo Valley", "GV Fortress Side"), "Eponas Song", {"Epona": 1}),
        ("gossip", "same event as oasis, different trigger"): play(oasis, "Zeldas Lullaby", bottle),
        ("gossip", "adult Sun at Temple entrance"): play(stone, "Suns Song", bottle),
        ("gossip", "Time song at Temple entrance"): play(stone, "Song of Time", bottle),
        ("gossip", "Epona song at Temple entrance"): play(stone, "Eponas Song", bottle),
    }


@pytest.fixture(scope="module")
def enabled():
    spec = load_spec()
    # Exercise both policies even after a maintainer tightens the shipped data.
    spec["helpers"].update({f"adult_fairy_{kind}": "True" for kind in KINDS})
    # There is no location reward for recognizing notes. Use the instrument-only predicate for this control.
    practice = {"type": "Chest", "rule": "can_play_ocarina(Minuet_of_Forest)"}
    spec["regions"].append({"name": "Practice", "locations": {"Free play": practice}})
    options = {"ensure_tod_access": True}
    world = build_world(spec, options)
    fairy = responses(world, 1, ADULT)
    assert all(fairy.values()), [site for site, admitted in fairy.items() if not admitted]
    return spec, options, fairy, responses(world, 1, CHILD)


@pytest.mark.parametrize("off", KINDS)
def test_one_response_requires_time_without_disabling_other_uses_of_the_same_song(enabled, off):
    spec, options, adult, child = enabled
    world = build_world({**spec, "helpers": {**spec["helpers"], f"adult_fairy_{off}": "False"}}, options)
    assert responses(world, 1, ADULT) == {site: site[0] != off for site in adult}
    assert responses(world, 2, ADULT) == adult
    assert responses(world, 1, CHILD) == child


@pytest.mark.parametrize("mode", ["song_only", "closed"])
def test_time_block_rollback_does_not_change_door_traversal(mode):
    spec = load_spec()
    spec["helpers"]["adult_fairy_time_block"] = "False"
    world = build_world(spec, {"door_of_time": mode})
    altar = next(e.rule for e in world.regions["Temple of Time"].exits if e.target == "Beyond Door of Time")
    fairy = {"Ocarina": 1, "Song of Time": 1, "Met Child Zelda": 1, "Field Owl Arrival": 1}
    assert not world.locations["Ice Cavern Room 8 Chest (TBox_Rupee_Red)"].rule(fairy, ADULT, ALL_TIMES)
    if mode == "closed":
        fairy.update({"Kokiri Emerald": 1, "Goron Ruby": 1, "Zora Sapphire": 1})
    for age in (CHILD, ADULT):
        assert altar(fairy, age, ALL_TIMES)
        assert altar(fairy | {"Ocarina": 2}, age, ALL_TIMES)
