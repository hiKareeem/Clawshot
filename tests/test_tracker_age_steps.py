"""Age-filter proofs on synthetic saves, real settings and a small graph with alternative routes."""

from dataclasses import replace
from itertools import combinations, product

import pytest
from test_r22_tracker_reports import BRACELET, DARUNIA, GATE_FLAG, heads, report, rows, tracker
from test_tracker_after_steps import ARRIVAL, SENDOFF
from test_tracker_logic_inventory import seed, stock
from test_tracker_state import parse

from clawshot import save
from clawshot.generate import Settings, entrances
from clawshot.patch import gifts
from clawshot.patch.logic_world import logic_world
from clawshot.tracker import age_steps, logic
from clawshot.world import Search, build_world, load_spec
from clawshot.world.rules import ADULT, CHILD

WALL = "GoronCity_LostWood_WallCrack_Broke"
CANDLES = "DodongoCavern_CandleStick"
SWITCH = "DodongoCavern_StepSwitch_01"
MALON = "HavePlayedEvent.Dm_MelodyGet_Epona"
STAIRS = ("Dodongos Cavern Compass Chest", "Dodongos Cavern Bomb Flower Platform Chest")
MAP = "Dodongos Cavern Map Chest"
CITY = "GC Shop Item 1"
GEAR = stock(BRACELET) | stock("Item_DekuStick", 10) | stock("Weapon_Sword_Master")
FLAGS = {ARRIVAL: True, SENDOFF: True, DARUNIA: True, GATE_FLAG: True, WALL: False}
SETTINGS = Settings(forest="open", door_of_time="open", logic={"free_time_travel": True})


@pytest.fixture(scope="module")
def remake():
    settings, world = logic_world(SETTINGS)
    return tracker(world, settings)


def steps(row, age="either"):
    return [step for step in row.get("after_steps", {}).get(age, []) if isinstance(step, dict)]


def test_no_orphaned_receipts_or_anonymous_expressions(remake):
    keys = {age_steps.key(event) for event in remake.loaded.world.events}
    mapping = logic.load_mapping().age_steps
    assert not mapping.keys() - keys
    crossing = mapping["Adult Kakariko Gate Crossing", None]
    assert len(set(crossing["before"])) == 4 and len(set(crossing["open"])) == 17
    assert set(crossing["before"]).isdisjoint(crossing["open"])
    for passage in logic.load_mapping().age_passages:
        region = remake.loaded.world.regions[passage["from"]]
        assert sum(edge.target == passage["to"] for edge in region.exits) == 1


def test_action_catalogue_covers_every_producer_and_has_no_stale_keys():
    mapping = logic.load_mapping()
    used = set()
    missing = set()
    for settings in (SETTINGS, Settings(shuffle=("Chest", *gifts.GIFT_TYPES), shuffle_trade_items="child")):
        settings, world = logic_world(settings)
        session = tracker(world, settings)
        inv = logic.inventory(seed(), parse(FLAGS, GEAR | {"Get_MagicBeans": 1}), world)
        session.search(inv)
        visits = set()
        for event in session._restock.world.events:
            region, expression = age_steps.key(event)
            if (region, expression) in mapping.age_steps or event.name == world.age_pull_event:
                continue
            if event.name in mapping.story and mapping.story[event.name].after:
                continue
            if expression and expression.startswith("can_plant_bean"):
                assert mapping.bean_spots[region]["after"].startswith("Plant a Magic Bean ")
                continue
            fact = expression or event.name
            local = f"{event.region} | {fact}"
            if age_steps.action(event, mapping.age_actions):
                used.add(local if local in mapping.age_actions else fact)
            elif expression in ("is_child", "is_adult"):
                visits.add((region, expression))
            else:
                missing.add(local)
        # Farore's Wind tests a visit by the collecting age itself. Never a cross-age action.
        assert len(visits) == 44 and all((r, "is_child") in visits and (r, "is_adult") in visits for r, _ in visits)
    assert not missing
    assert not mapping.age_actions.keys() - used


@pytest.mark.parametrize("beans", [0, 1])
def test_waterfall_leaf_uses_the_village_soil_not_the_bridge(remake, beans):
    world = remake.loaded.world
    ledges = [name for name in world.locations if name.startswith(("KF Waterfall Ledge Rupee", "KF Bean Platform "))]
    assert ledges
    gear = GEAR | stock("Item_MagicBean", beans) | {"Get_MagicBeans": 10}
    for planted in (True, False):
        flags = FLAGS | {3042626269: planted, 3887824687: not planted}
        found = rows(report(remake, {"Forest": ledges}, flags, gear))
        for name in ledges:
            assert found[name]["in_logic"] == {CHILD: False, ADULT: planted, "either": planted or bool(beans)}
        # Replay the previous tracker input on the same graph, changing only the disputed soil.
        old = logic.inventory(seed(), parse(flags | {3042626269: not planted}, gear), world)
        previous = remake.search(old)
        baseline = {n for n, loc in previous.world.locations.items() if previous.can_access(loc)}
        current = remake.search(logic.inventory(seed(), parse(flags, gear), world))
        actual = {n for n, loc in current.world.locations.items() if current.can_access(loc)}
        assert actual ^ baseline == (set() if beans else set(ledges))


FIGHT = 3684942831


@pytest.fixture(scope="module")
def shuffled_sword():
    settings, world = logic_world(replace(SETTINGS, shuffle_master_sword=True))
    return tracker(world, settings)


def staircase(session, fight, candles, switch, *, weapon=False, bow=False):
    gear = GEAR | stock("Weapon_Sword_Master", int(weapon))
    gear |= stock("Weapon_Range_Bow", int(bow)) | stock("Item_Quiver_Small", int(bow))
    evidence = {FIGHT: fight, CANDLES: candles, SWITCH: switch}
    flags = FLAGS | {k: v for k, v in evidence.items() if v is not None}
    return rows(report(session, {"Cavern": STAIRS}, flags, gear))[STAIRS[0]]


def test_unread_lower_does_not_require_a_second_fight(shuffled_sword):
    for cleared in (True, None, False, None):
        row = staircase(shuffled_sword, cleared, True, False)
        assert row["in_logic"][ADULT] is (cleared is not False), (cleared, row)
        if cleared is None:
            [first] = steps(row, ADULT)
            assert first["unknown"] and not first["blocked"] and "Lizalfos" in first["condition"]


def test_live_lower_and_an_unread_shutter_do_not_grant_the_unpressed_switch(shuffled_sword):
    for armed in (False, True):
        row = staircase(shuffled_sword, False, None, False, weapon=armed)
        assert row["in_logic"] == {CHILD: True, ADULT: armed, "either": True}, row
        [first] = steps(row, ADULT)
        assert first["blocked"] is not armed
        if armed:
            assert first["unknown"] and "candles" in first["condition"]


def test_arrival_is_a_visit_not_an_owl_conversation(remake):
    flags = FLAGS | {ARRIVAL: False}
    row = rows(report(remake, {"Village": ["Song from Windmill"]}, flags, stock("Item_Ocarina_Time")))
    [first] = steps(row["Song from Windmill"], ADULT)
    assert first["step"] == "Enter Hyrule Field"


@pytest.mark.parametrize(("weapon", "bow"), [(False, False), (True, False), (False, True)])
def test_every_lower_fight_shutter_switch_combination_and_bypasses(shuffled_sword, weapon, bow):
    for fight, candles, switch in product((True, False, None), repeat=3):
        row = staircase(shuffled_sword, fight, candles, switch, weapon=weapon, bow=bow)
        # A completed destination wins. Otherwise the walk AND the shutter must
        # both be passable. A sword clears only the fight, a bow handles both.
        direct = switch is True or bow or ((weapon or fight is True) and candles is True)
        possible = switch is not False or bow or ((weapon or fight is not False) and candles is not False)
        case = fight, candles, switch, row
        assert row["in_logic"] == {CHILD: True, ADULT: possible, "either": True}, case
        assert not steps(row, CHILD), case
        if direct:
            assert not steps(row), case
        else:
            [first] = steps(row, ADULT)
            assert first["blocked"] is not possible and first["unknown"] is possible, case
            if candles:
                assert first["step"].startswith("Press the switch"), case


def test_each_saved_event_and_every_pair_of_independent_receipts():
    # Use the tracker names but separate the actions, so each of the three
    # outcomes can be distinguished even when an unrelated alternate route is open.
    mapping = logic.load_mapping()
    fields = {
        name: entry["flag"]
        for (name, expression), entry in mapping.age_steps.items()
        if expression is None and "flag" in entry
    }
    fields.update(
        (name, step.flag) for name, step in mapping.story.items() if not step.saved_only and not step.vanilla_at
    )
    assert set(fields.values()) == {WALL, MALON, SENDOFF, ARRIVAL}
    [(crossing, step)] = [(name, data) for (name, _), data in mapping.age_steps.items() if "enum" in data]
    names = [*fields, crossing]
    requirements = {f"Check {i}": (name,) for i, name in enumerate(names)}
    requirements.update({f"Pair {i}": pair for i, pair in enumerate(combinations(names, 2))})
    world = build_world(
        {
            "start": "Root",
            "goal": "True",
            "regions": [
                {
                    "name": "Root",
                    "events": dict.fromkeys(names, "age == 'child'"),
                    "locations": {
                        name: {"type": "Chest", "rule": "age == 'adult' and " + " and ".join(map(repr, required))}
                        for name, required in requirements.items()
                    },
                }
            ],
        }
    )
    session = tracker(world)
    values = (True, False, None)
    for a, b in product(values, repeat=2):
        for changed in names:
            receipt = dict.fromkeys(names, a) | {changed: b}
            flags = {k: receipt[n] for n, k in fields.items() if receipt[n] is not None}
            gate = receipt[crossing]
            native = {} if gate is None else {step["enum"]: step["open" if gate else "before"][0]}
            game = parse(flags, {}, extra={save.ENUM: native})
            state = {"areas": [{"checks": [{"id": name, "collected": False} for name in requirements]}]}
            session.annotate(state, seed(), game)
            for name, row in rows(state).items():
                results = [receipt[fact] for fact in requirements[name]]
                assert row["in_logic"] == {CHILD: False, ADULT: False not in results, "either": True}, (receipt, row)
                if all(results):
                    assert not steps(row), row
                else:
                    [first] = steps(row, ADULT)
                    assert first["blocked"] is (False in results), row
                    if False not in results:
                        assert first["unknown"], row


def test_every_soil_respects_its_own_receipt_and_the_sale_history():
    plots = logic.load_mapping().bean_spots
    helpers = load_spec()["helpers"]
    seller = "ZR Magic Bean Salesman"
    world = build_world(
        {
            "start": "Root",
            "goal": "True",
            "settings": {"plant_beans": False},
            "helpers": {k: helpers[k] for k in ("is_child", "is_adult", "can_plant_bean")},
            "items": {"Magic Bean": {}, "Buy Magic Bean": {"alias": ["Magic Bean", 10]}},
            "regions": [
                {
                    "name": "Root",
                    "exits": dict.fromkeys(plots, "True"),
                    "locations": {seller: {"type": "NPC", "vanilla": "Buy Magic Bean", "rule": "is_child"}},
                },
                *[
                    {
                        "name": name,
                        "locations": {name: {"type": "Chest", "rule": "is_adult and here(can_plant_bean)"}},
                    }
                    for name in plots
                ],
            ],
        }
    )
    session = tracker(world)
    flags = sorted({plot["flag"] for plot in plots.values()})
    assert len(flags) == 10 and len(plots) == 11
    for sales, offset in product((0, 1), range(3)):
        inputs = {flag: (False, None, True)[(i + offset) % 3] for i, flag in enumerate(flags)}
        bools = {flag: value for flag, value in inputs.items() if value is not None}
        gear = stock("Item_MagicBean", 0) | {"Get_MagicBeans": sales, "PlayerStatus.CurrentRupee": 50}
        checks = rows(report(session, {"Plots": list(plots)}, bools, gear))
        for name, soil in plots.items():
            row = checks[name]
            planted = inputs[soil["flag"]]
            possible = planted is True or (planted is None and sales > 0)
            assert row["in_logic"] == {CHILD: False, ADULT: possible, "either": True}, (sales, name, row)
            if planted:
                assert not steps(row, ADULT)
            else:
                [first] = steps(row, ADULT)
                assert first["unknown"] is possible and first["blocked"] is not possible, row
                if possible:
                    assert first["condition"] == soil["after"], row


def test_an_open_staircase_needs_no_sticks_even_when_only_a_refill_can_replay_the_puzzle(remake):
    for sticks in (0, 1):
        gear = GEAR | stock("Item_DekuStick", sticks)
        flags = FLAGS | {CANDLES: True, SWITCH: True}
        row = rows(report(remake, {"Cavern": STAIRS}, flags, gear))[STAIRS[0]]
        assert row["reachable_now"][ADULT] and not row["restock"][ADULT], row
        for key in ("restock_requirements", "supplies_on_hand", "assumed_sources"):
            assert not row.get(key, {}).get(ADULT), row
        assert not steps(row, ADULT)


def test_first_pull_does_not_waive_the_sendoff_or_name_time_travel(remake):
    name = "Song from Windmill"
    gear = stock("Item_AlarmCucco") | stock("Item_Ocarina_Fairy") | stock("Item_Ocarina_Time", 0)
    for lesson in (False, None, True):
        flags = {ARRIVAL: True} if lesson is None else {ARRIVAL: True, SENDOFF: lesson}
        row = rows(report(remake, {"Village": [name]}, flags, gear))[name]
        assert row["in_logic"] == {CHILD: False, ADULT: lesson is not False, "either": True}, row
        if lesson:
            assert not steps(row), row
        else:
            [first] = steps(row, ADULT)
            assert first["age"] == CHILD and first["blocked"] is (lesson is False)
            assert first["step"] in (
                "Wake Talon with the chicken at Hyrule Castle",
                "Meet Zelda and finish Impa's lesson",
            )
            if lesson is None:
                assert first["unknown"]


def test_crater_planting_names_the_warp_pad_not_a_region_key(remake):
    name = "DMC Volcano Freestanding PoH"
    # The warp needs a safe way back for the child, independently of the bean.
    flags = FLAGS | {1445964662: False, "IsGet.Item_Melody_FireBolero": True, "IsGet.Item_Melody_LightPrelude": True}
    gear = GEAR | stock("Item_MagicBean") | stock("Item_Ocarina_Time") | stock("Item_Ocarina_Fairy", 0)
    row = rows(report(remake, {"Crater": [name]}, flags, gear))[name]
    assert row["in_logic"]["either"], row
    [first] = steps(row, ADULT)
    assert first["step"] == "Plant a Magic Bean by the warp pad in Death Mountain Crater"


def test_child_lights_the_candles_for_adult_collection_then_saves_and_rolls_back(remake):
    for flags, visible, uncertain in (
        ({CANDLES: False, SWITCH: False}, False, False),
        ({CANDLES: True, SWITCH: True}, True, False),
        ({CANDLES: True, SWITCH: False}, True, False),  # Master Sword gets adult to the unbarred switch
        ({CANDLES: False}, True, True),
        ({SWITCH: False}, True, True),
        ({SWITCH: True}, True, False),
        ({}, True, True),
        ({CANDLES: False, SWITCH: False}, False, False),
    ):
        state = report(remake, {"Cavern": STAIRS}, FLAGS | flags, GEAR)
        assert heads(state)["Cavern"]["in_logic"] == {CHILD: 2, ADULT: 2 if visible else 0, "either": 2}
        for row in rows(state).values():
            assert row["in_logic"] == {CHILD: True, ADULT: visible, "either": True}, row
            assert not steps(row, CHILD)
            if not visible or uncertain:
                [first] = steps(row)
                assert steps(row, ADULT) == [first] and first["age"] == CHILD
                assert "candles" in first["step"] and first["unknown"] is uncertain
            else:
                assert not steps(row)


def test_bow_is_a_real_adult_bypass_and_does_not_need_the_child(remake):
    gear = GEAR | stock("Weapon_Range_Bow") | stock("Item_Quiver_Small")
    state = report(remake, {"Cavern": STAIRS}, FLAGS | {CANDLES: False, SWITCH: False}, gear)
    for row in rows(state).values():
        assert row["in_logic"][ADULT] and not steps(row), row


@pytest.mark.parametrize("value", [1471695344, 1295163081, 492718849, 4032595776, 580975620, 1275749364, 42, None])
def test_adult_opens_a_route_before_child_city_and_cavern_checks_without_signing_the_letter(remake, value):
    before = value in (1471695344, 1295163081)
    unread = value in (None, 42)
    for wall in (False, True, None, False):
        flags = FLAGS | {GATE_FLAG: False}
        if wall is None:
            del flags[WALL]
        else:
            flags[WALL] = wall
        saved = parse(flags, GEAR, extra={save.ENUM: {} if value is None else {268612710: value}})
        mask = "Market Mask Shop Item 6"
        state = {"areas": [{"checks": [{"id": n, "collected": False} for n in (CITY, MAP, mask)]}]}
        remake.annotate(state, seed(), saved)
        checks = rows(state)
        assert not checks[mask]["in_logic"]["either"]
        for name in (CITY, MAP):
            row = checks[name]
            assert row["in_logic"]["either"] and row["in_logic"][CHILD] != (before and wall is False), row
            if wall or not (before or unread):
                assert not steps(row, CHILD)
            else:
                [first] = steps(row, CHILD)
                assert first["age"] == ADULT and first["unknown"] == (unread or wall is None)
                assert "shortcut" in first["step"] or "Kakariko gate" in first["step"]


@pytest.mark.parametrize("hidden", ["marked", "skipped"])
def test_review_and_open_counts_follow_the_same_age_limit(remake, hidden):
    state = {"areas": [{"checks": [{"id": STAIRS[0], "collected": False, hidden: True}]}]}
    remake.annotate(state, seed(), parse(FLAGS | {CANDLES: False, SWITCH: False}, GEAR))
    [area] = state["areas"]
    [entry] = area["checks"]
    assert entry["would_be_in_logic"] == {CHILD: True, ADULT: False, "either": True}
    assert not any(area["in_logic"].values()) and not any(area["restock"].values())
    assert "in_logic" not in entry and "after_steps" not in entry


def test_unmapped_crossing_keeps_the_check_visible_even_with_a_known_closed_alternative():
    world = build_world(
        {
            "start": "Root",
            "goal": "True",
            "regions": [
                {
                    "name": "Root",
                    "events": {"New crossing": "age == 'adult'", "GC Woods Warp Open": "age == 'adult'"},
                    "locations": {
                        "City": {
                            "type": "Chest",
                            "rule": "age == 'child' and ('New crossing' or 'GC Woods Warp Open')",
                        }
                    },
                }
            ],
        }
    )
    row = rows(report(tracker(world), {"Hill": ["City"]}, {WALL: False}))["City"]
    [first] = steps(row)
    assert row["in_logic"][CHILD] and first["unknown"] and not first["step"]


@pytest.mark.parametrize(
    "settings",
    [Settings(), SETTINGS, replace(SETTINGS, dungeon_entrances="paired", shuffle=("Chest", "Shop", "Gift"))],
)
def test_age_removals_require_another_age_and_either_matches_the_unrestricted_search(settings):
    number = next(n for n in range(64) if dict(entrances.connections(n))["forest"] == "fire")
    settings, world = logic_world(settings, seed=number)
    session = tracker(world, settings)
    checks = world.locations
    actions = logic.load_mapping().age_actions
    for sticks, bow, hammer, wall, switch in product((False, True), repeat=5):
        gear = GEAR | stock("Item_DekuStick", int(sticks)) | stock("Item_Hammer", int(hammer))
        gear |= stock("Weapon_Range_Bow", int(bow)) | stock("Item_Quiver_Small", int(bow))
        flags = FLAGS | {GATE_FLAG: False, WALL: wall, CANDLES: switch, SWITCH: switch}
        saved_game = parse(flags, gear, extra={save.ENUM: {268612710: 1295163081}})
        inv = logic.inventory(seed(), saved_game, world)
        session.search(inv)
        supply = session._restock
        full = supply.search(supply.available)
        # The original tracker uses the no-age call with all allowed restocks. These saves
        # have no projected silver groups or saved rupee budget. Don't use the new projections as oracle.
        items = logic.search_items(inv, full.world)
        original = Search(full.world, items)
        entries = [{"id": name, "collected": False} for name in checks]
        totals, _ = logic._flag_open(entries, supply)
        assert totals["either"] == sum(original.can_access(full.world.locations[name]) for name in checks)
        for age in (CHILD, ADULT):
            saved = [name for name, (done, _) in inv.receipts.items() if done and original.inventory(age).get(name)]
            prefix = [*items, *sorted(set(saved).difference(items))]
            if age == CHILD:
                solo = Search.child_only(full.world, prefix)
            else:
                # Keep child collection off even in free-travel worlds. Only compare adult checks
                # which the original search can reach, so the pull has already been proved.
                locked = full.world.settings | {"free_time_travel": False, "age_return_event": "Never"}
                solo = Search.adult_after_pull(replace(full.world, settings=locked), prefix)
            # Freeze the collector's closure, then permit only movement by the other age.
            # Each suggested action must be possible here, not merely after another trip.
            obtained = sorted({event.name for event in full.world.events if solo.holds(event.name)})
            visits = Search(replace(full.world, events=[]), [*prefix, *obtained])
            doable = {}
            replays = {}
            other = CHILD if age == ADULT else ADULT
            for event in full.world.events:
                if visits.can_access(event, other) and not solo.inventory(age).get(event.name):
                    phrase = inv.receipts.get(event.name, (None, ""))[1] or age_steps.action(event, actions)
                    if phrase:
                        doable.setdefault(phrase, event.name)
            for row in entries:
                place = full.world.locations[row["id"]]
                assert row["in_logic"]["either"] == original.can_access(place), row
                if not original.can_access(place, age):
                    assert not row["in_logic"][age] and not steps(row, age)
                elif solo.can_access(place, age):
                    assert row["in_logic"][age] and not steps(row, age), row
                else:
                    [step] = steps(row, age)
                    assert step["blocked"] != row["in_logic"][age] and step["age"] != age, row
                    assert step in steps(row)
                    assert step["step"] in doable, (settings, gear, row, doable)
                    # Replay the suggested fact, then ask for the next action on the real
                    # graph until the collector can finish alone. Cache shared prefixes.
                    earned = ()
                    name = doable[step["step"]]
                    while True:
                        assert name not in earned, (row, earned)
                        earned = (*earned, name)
                        if earned not in replays:
                            updated = replace(full.world, start_items=(*full.world.start_items, *earned))
                            replays[earned] = supply.projection(Search(updated, items), age)
                        trial = replays[earned]
                        after = trial.search(trial.names)
                        if after.can_access(place, age):
                            break
                        step = trial.first(place)
                        assert step and step["age"] == other
                        name = next(
                            event.name
                            for event in full.world.events
                            if after.can_access(event, other)
                            and (inv.receipts.get(event.name, (None, ""))[1] or age_steps.action(event, actions))
                            == step["step"]
                        )


def test_every_first_action_opens_the_check_or_the_next_action_across_inventories():
    # Reverse declaration order, alternative adult actions, and a two-action chain.
    world = build_world(
        {
            "start": "Root",
            "goal": "True",
            "items": {"Boomerang": {}, "Kokiri Sword": {}},
            "regions": [
                {
                    "name": "Root",
                    "events": {
                        "GC Woods Warp Open": "age == 'adult' and ('Malon Song Source Cleared' or Boomerang)",
                        "Malon Song Source Cleared": "age == 'adult'",
                    },
                    "locations": {
                        "Prize": {
                            "type": "Chest",
                            "rule": "age == 'child' and ('GC Woods Warp Open' or Kokiri_Sword)",
                        },
                        "Ordinary": {"type": "Chest", "rule": "age == 'adult'"},
                    },
                }
            ],
        }
    )
    session = tracker(world)
    for sword, boomerang, wall, lesson in product((False, True), repeat=4):
        gear = stock("Weapon_Sword_Kokiri", int(sword)) | stock("Item_Boomerang", int(boomerang))
        flags = {WALL: wall, MALON: lesson}
        earned = ["Malon Song Source Cleared"] if lesson else []
        for _ in range(3):
            checks = rows(report(session, {"Test": ["Prize", "Ordinary"]}, flags, gear))
            assert not steps(checks["Ordinary"])
            prize = checks["Prize"]
            assert prize["in_logic"]["either"]
            if prize["in_logic"][CHILD]:
                assert not steps(prize) and (sword or flags[WALL])
                break
            [first] = steps(prize)
            inv = logic.inventory(seed(), parse(flags, gear), world)
            [name] = [n for n, (_, phrase) in inv.receipts.items() if phrase == first["step"]]
            event = next(e for e in world.events if e.name == name)
            before = Search(world, [*logic.search_items(inv, world), *earned])
            assert first["age"] == ADULT and name not in before.counts
            assert event.rule(before.counts, first["age"], world.start_tod)
            earned.append(name)
            flags[logic.load_mapping().age_steps[age_steps.key(event)]["flag"]] = True
        else:
            pytest.fail(f"Unfinished route: {flags}, {gear}, {earned}")
