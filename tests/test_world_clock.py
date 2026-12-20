"""The native story clock in logic: it runs only with Impa's send-off AND the Hyrule Field arrival.

Native predicate: work/r16-time/clock-full-predicate-findings.md. 'Met Child Zelda' models the send-off history,
'Field Owl Arrival' the saved arrival flag (the owl, or its restore at the send-off, which lands in the field).
'Time Flows' and both early Doors read the pair; closed's Door keeps its native item gate.
"""

from dataclasses import replace

import pytest

from clawshot.generate import Settings, prepare
from clawshot.generate.fill import return_guarantee_conflict
from clawshot.patch import gifts
from clawshot.world import ADULT, CHILD, DAY, NIGHT, Search, build_world, load_spec
from clawshot.world.rules import ALL_TIMES

ARRIVAL = "Field Owl Arrival"
SENDOFF = "Met Child Zelda"
HISTORIES = [
    pytest.param({}, id="neither"),
    pytest.param({ARRIVAL: 1}, id="arrival-only"),
    pytest.param({SENDOFF: 1}, id="sendoff-only"),
    pytest.param({ARRIVAL: 1, SENDOFF: 1}, id="both"),
]
# An early door under the adult-return guarantee needs movable gifts and songs (fill.return_guarantee_conflict).
GIFTS = ("Chest", *gifts.GIFT_TYPES)


@pytest.fixture(scope="module")
def worlds():
    spec = load_spec()
    # Hyrule Field: the child field route; Temple of Time: the child Prelude landing, off the field route.
    return {start: build_world({**spec, "start": start}) for start in ("Hyrule Field", "Temple of Time")}


@pytest.fixture(scope="module", params=[False, True], ids=["relaxed", "strict"])
def market_world(request):
    return build_world(load_spec(), {"ensure_tod_access": request.param})


@pytest.mark.parametrize("age", [CHILD, ADULT])
@pytest.mark.parametrize("time", [DAY, NIGHT])
def test_market_bridge_has_no_opening_hours(market_world, age, time):
    # Test the crossings directly: waiting at the castle or arriving via the woods can mask a closed exit.
    for source, target in (("Market Entrance", "Hyrule Field"), ("Hyrule Field", "Market Entrance")):
        (crossing,) = (edge for edge in market_world.regions[source].exits if edge.target == target)
        assert crossing.rule({}, age, time), (source, target, age, time)


@pytest.mark.parametrize("time", [DAY, NIGHT])
def test_castle_crossings_have_no_opening_hours(market_world, time):
    # Check the edges before a visit to Ganon's grounds can supply night and mask a time restriction.
    def crossing(source, target):
        (edge,) = (edge for edge in market_world.regions[source].exits if edge.target == target)
        return edge.rule

    back = crossing("Castle Grounds", "Market")
    assert back({}, CHILD, time)
    assert back({}, ADULT, time)
    assert crossing("Ganons Castle Ledge", "Ganons Castle Lobby")({}, ADULT, time)
    rock = crossing("Ganons Castle Grounds", "OGC Great Fairy Fountain")
    assert not rock({"Progressive Strength Upgrade": 2}, ADULT, time)
    assert rock({"Progressive Strength Upgrade": 3}, ADULT, time)
    assert not rock({"Progressive Strength Upgrade": 3}, CHILD, time)


def test_castle_approach_still_supplies_night_without_opening_the_bridge(market_world):
    search = Search(replace(market_world, start="Castle Grounds", start_tod=DAY))
    search.update()
    assert search.reached[ADULT]["Ganons Castle Grounds"] == NIGHT
    assert not search.can_reach("Ganons Castle Grounds", CHILD)
    assert not search.can_reach("Ganons Castle Ledge", ADULT)


@pytest.mark.parametrize("age", [CHILD, ADULT])
@pytest.mark.parametrize("history", HISTORIES)
def test_time_flows_needs_both_saved_clock_flags(worlds, history, age):
    world = worlds["Hyrule Field"]
    time_flows = next(event for event in world.regions["HC Garden"].events if event.name == "Time Flows")
    expected = age == CHILD and bool(history.get(ARRIVAL)) and bool(history.get(SENDOFF))
    assert time_flows.rule(history, age, ALL_TIMES) is expected, {"counts": history, "age": age}


def test_field_arrival_comes_before_zelda_without_items_and_night_waits_for_the_sendoff(worlds):
    world = worlds["Hyrule Field"]
    # Isolate clock access with a fixed night pickup rather than an NPC's schedule.
    night = world.locations["Market Night Balcony Wonderitem 1"]
    search = Search(world)
    assert search.holds(ARRIVAL)  # the child field route alone: no Forest completion, no optional item
    assert not search.holds(SENDOFF)
    assert not search.holds("Time Flows")
    assert not search.can_access(night, CHILD)
    search.collect("Weird Egg")
    assert not search.holds(SENDOFF)  # Impa's send-off follows her lesson, which needs Link's own Ocarina
    search.collect("Fairy Ocarina")
    assert search.holds(SENDOFF) and search.holds("Time Flows")
    assert search.can_access(night, CHILD)


def test_a_child_meeting_zelda_off_the_field_route_still_gets_the_arrival(worlds):
    """The send-off itself lands child Link in Hyrule Field, so no route holds the send-off without the arrival."""
    search = Search(worlds["Temple of Time"], ["Weird Egg", "Fairy Ocarina"])
    assert search.holds(SENDOFF)
    assert search.holds(ARRIVAL)
    assert search.holds("Time Flows")


@pytest.mark.parametrize("mode", ["open", "song_only"])
def test_an_early_pull_before_the_field_arrival_cannot_be_returned_from(mode):
    """The arrival is child-only history: adult Link cannot earn it after the pull, so the generator's early first
    pull must already hold it, as the physical Door does."""
    settings, world = prepare(load_spec(), Settings(shuffle=GIFTS, door_of_time=mode))
    everything = [name for name, item in world.items.items() if item.type not in ("Event", "Drop")]
    adult = Search.adult_after_pull(world, everything)
    assert adult.can_reach("Hyrule Field", ADULT)  # adult Link stands in the field, yet cannot earn the arrival
    assert not adult.holds(ARRIVAL)
    kit = world.settings["age_return_fill_inventory"]
    before_arrival = {name: count for name, count in kit.items() if name != ARRIVAL}
    pre_arrival = replace(world, settings={**world.settings, "age_return_fill_inventory": before_arrival})
    assert return_guarantee_conflict(pre_arrival, settings), {"mode": mode, "kit": before_arrival}


def _door_rule(world, source, target):
    (edge,) = (edge for edge in world.regions[source].exits if edge.target == target)
    return edge.rule


@pytest.mark.parametrize("time", [DAY, NIGHT])
def test_backyard_fence_is_not_the_second_cucco_glide(market_world, time):
    backyard = _door_rule(market_world, "Kakariko Village", "Kak Backyard")
    assert backyard({}, CHILD, time)
    assert backyard({}, ADULT, time)
    roof = _door_rule(market_world, "Kakariko Village", "Kak Odd Medicine Rooftop")
    assert roof({}, CHILD, time) is (time == DAY or not market_world.settings["ensure_tod_access"])


@pytest.mark.parametrize("time", [DAY, NIGHT])
def test_market_alley_houses_open_without_waiting_for_the_clock(market_world, time):
    for house in ("Market Man in Green House", "Market Dog Lady House"):
        door = _door_rule(market_world, "Market Back Alley", house)
        assert door({}, CHILD, time), house
        assert door({"Time Flows": 1}, CHILD, time), house
    assert not market_world.locations["Market Lost Dog"].rule({}, CHILD, time)


@pytest.mark.parametrize("time", [DAY, NIGHT])
def test_potion_shops_keep_their_own_ages_and_daytime_hours(market_world, time):
    daytime = time == DAY or not market_world.settings["ensure_tod_access"]
    front = _door_rule(market_world, "Kakariko Village", "Kak Potion Shop Front")
    assert not front({}, CHILD, time)
    assert front({}, ADULT, time) is daytime
    market = _door_rule(market_world, "Market", "Market Potion Shop")
    assert market({}, CHILD, time) is daytime
    assert not market({}, ADULT, time)


@pytest.mark.parametrize("time", [DAY, NIGHT])
@pytest.mark.parametrize("item", ["Weird Egg", "Chicken"])
def test_talons_door_needs_the_castle_route_but_only_his_game_needs_day(market_world, time, item):
    door = _door_rule(market_world, "Lon Lon Ranch", "LLR Talons House")
    assert door({}, ADULT, time)
    assert not door({item: 1}, CHILD, time)  # No castle access.
    world = replace(market_world, start="Hyrule Castle Grounds")
    search = Search.child_only(world)
    assert not door(search.inventory(CHILD), CHILD, time)
    search.collect(item)
    counts = search.inventory(CHILD)
    assert door(counts, CHILD, time)
    game = world.locations["LLR Talons Chickens"].rule
    assert game(counts, CHILD, time) is (time == DAY or not world.settings["ensure_tod_access"])
    assert not game(counts, ADULT, time)


def test_child_trade_opens_talons_door_at_night_but_not_his_game():
    settings = Settings(shuffle=GIFTS, shuffle_trade_items="child", forest="open", logic={"ensure_tod_access": True})
    _, world = prepare(load_spec(), settings)
    door = _door_rule(world, "Lon Lon Ranch", "LLR Talons House")
    game = world.locations["LLR Talons Chickens"].rule
    for item in ("Chicken", "Weird Egg", "Zeldas Letter"):
        search = Search.child_only(world, [item])
        assert search.can_reach("Hyrule Castle Grounds", CHILD)
        counts = search.inventory(CHILD)
        assert not counts.get("Suns Song")
        assert door(counts, CHILD, NIGHT) is (item == "Chicken"), item
        assert not game(counts, CHILD, NIGHT), item
        assert door(counts, CHILD, DAY) is (item == "Chicken"), item
        assert game(counts, CHILD, DAY) is (item == "Chicken"), item


@pytest.fixture(scope="module")
def song_clock():
    spec = load_spec()
    return build_world(
        {
            **spec,
            "start": "Clock",
            "goal": "True",
            "locations": {},
            "regions": [
                {
                    "name": "Clock",
                    "locations": {
                        name: {"rule": name, "type": "Chest"} for name in ("at_day", "at_night", "at_dampe_time")
                    },
                }
            ],
        },
        {"ensure_tod_access": True},
    )


@pytest.mark.parametrize("age", [CHILD, ADULT])
@pytest.mark.parametrize(
    "name, matching, opposite",
    [
        ("at_day", DAY, NIGHT),
        ("at_night", NIGHT, DAY),
        ("at_dampe_time", NIGHT, DAY),
    ],
)
def test_clock_shortcuts_obey_native_age_playable_song_policy(song_clock, age, name, matching, opposite):
    rule = song_clock.locations[name].rule
    assert rule({}, age, matching)
    assert not rule({}, age, opposite)
    fairy = {"Ocarina": 1, "Suns Song": 1}
    time = {"Ocarina": 2, "Suns Song": 1}
    assert rule(fairy, age, opposite) is (name != "at_dampe_time"), (age, name, fairy)
    assert rule(time, age, opposite) is (name != "at_dampe_time"), (age, name, time)
    assert not rule({"Ocarina": 2}, age, opposite)
    assert not rule({"Suns Song": 1}, age, opposite)
