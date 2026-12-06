"""Silver rupees from the save (round 22): a puzzle's own saved clear Bool counts as its whole group in the logic
inventory (``data/tracker_logic.toml`` ``[silver_rupees]``). Synthetic saves only; the evidence for each flag is in
its ``source`` and in the round's receipt (read-only dump).

Round 27 (cs27b): ``SeedLogic.search`` also projects a mapped, unsolved group whose five fixed vanilla SilverRupee
locations the search can reach, to a fixed point (``clawshot.tracker.silver``). The raw inventory above never
changes, open checks behind such a puzzle name them in ``after_puzzles``, and a seed that shuffles silver sources
projects nothing and says why (``state["logic"]["silver_rupees_reason"]``)."""

from collections import Counter
from functools import cache

import pytest
from test_tracker_state import parse

from clawshot import save as save_format
from clawshot.generate import Settings
from clawshot.patch.logic_world import logic_world
from clawshot.tracker import build_state, seeds
from clawshot.tracker import logic as tracker_logic
from clawshot.tracker import state as tracker_state
from clawshot.tracker.logic import LogicWorld, SeedLogic
from clawshot.tracker.seeds import SOURCE_SAVE_VERSION
from clawshot.world import ADULT, Search, build_world, load_spec

# World group -> saved completion Bool (17 puzzles; the two slopes sets share one group/clear).
AUDITED = {
    "Silver Rupee (Bottom of the Well Basement)": "BottomOfTheWell_Level_Room_09_A_SilverRupee_GetAll",
    "Silver Rupee (Ice Cavern Spinning Scythe)": "IceCavern_Room05_Unlocked",
    "Silver Rupee (Ice Cavern Push Block)": "IceCavern_Room06_Unlocked",
    "Silver Rupee (Gerudo Training Ground Slopes)": "GerudoTrainingGround_Dungeon_Room02_SilverRupee",
    "Silver Rupee (Gerudo Training Ground Water)": "GerudoTrainingGround_Dungeon_Room09_SilverRupee",
    "Silver Rupee (Gerudo Training Ground Lava)": "HavePlayedEvent.GerudoTrainingGround_06_SilverToken_Unlock",
    "Silver Rupee (Ganons Castle Forest Trial)": "InsideGanonCastle_Dungeon_Room03_SilverRupee",
    "Silver Rupee (Ganons Castle Fire Trial)": "InsideGanonCastle_Dungeon_Room10_SilverRupee",
    "Silver Rupee (Ganons Castle Light Trial)": "InsideGanonCastle_Dungeon_Room14_SilverRupee",
    "Silver Rupee (Ganons Castle Spirit Trial)": "InsideGanonCastle_Dungeon_Room16_SilverRupee",
    "Silver Rupee (Shadow Temple Scythe Shortcut)": "ShadowTemple_RoomB2FC_Cleared",
    "Silver Rupee (Shadow Temple Huge Pit)": "ShadowTemple_Level_Room_09_Clear_B",
    "Silver Rupee (Shadow Temple Invisible Spikes)": "ShadowTemple_RoomB3FB4FE_Cleared_01",
    "Silver Rupee (Spirit Temple Child Early Torches)": "SpiritTemple_Room05_BoardNet_On",
    "Silver Rupee (Spirit Temple Sun Block)": "SpiritTemple_Room10_Candle_On",
    "Silver Rupee (Spirit Temple Adult Boulders)": "SpiritTemple_Room16_Unlocked",
}
FOREST = "Silver Rupee (Ganons Castle Forest Trial)"
FIRE = "Silver Rupee (Ganons Castle Fire Trial)"
ENDING = "Ganons Castle Forest Trial Ending"


@pytest.fixture(scope="module")
def mapping():
    return tracker_logic.load_mapping()


@pytest.fixture(scope="module")
def castle():
    """A seed's logic world (the tracker's own builder) entered at the castle's trial hub, as
    tests/test_world_remake_adult_ganons_castle.py does, so that only the trial's own rules decide."""
    spec = load_spec()
    spec["start"] = "Ganons Castle Main"
    return logic_world(Settings(), spec)[1]


def seed():
    folder = seeds.Path("seed")
    return seeds.Seed(folder, folder, folder / "spoiler.json", None, "raw", {}, ())


def stock(actor, count=1):
    return {f"PouchData.{actor}.StockNum": count}


def inv(world, bools=None, ints=None):
    return tracker_logic.inventory(seed(), parse(bools or {}, ints or {}), world)


def test_each_count_is_the_world_group(castle, mapping):
    groups = Counter(loc.vanilla for loc in castle.locations.values() if loc.vanilla in castle.items)
    for name, puzzle in mapping.silver_rupees.items():
        assert castle.items[name].type == "SilverRupee"
        assert puzzle.count == groups[name] == 5, name
    # Every live world group is mapped; a group no world location holds is never counted.
    silver = {name for name, item in castle.items.items() if item.type == "SilverRupee" and groups[name]}
    assert silver == set(mapping.silver_rupees)
    assert all(name in mapping.unmapped for name in castle.items if name.startswith("Silver Rupee Pouch"))


@pytest.mark.parametrize("name", sorted(AUDITED))
def test_a_saved_clear_counts_the_whole_group_and_nothing_else_does(castle, name):
    flag = AUDITED[name]
    cleared = inv(castle, {flag: True})
    assert cleared.counts[name] == 5 and name not in cleared.unknown
    assert not [other for other in cleared.counts if other.startswith("Silver Rupee") and other != name]
    # Not cleared: the save says so, nothing counts and nothing is unknown.
    open_ = inv(castle, {flag: False})
    assert name not in open_.counts and name not in open_.unknown
    # Unread: conservative (D4), and listed.
    unread = inv(castle)
    assert name not in unread.counts and name in unread.unknown


def test_lava_encounter_history_does_not_count_as_finishing_the_puzzle(castle):
    result = inv(castle, {"HavePlayedEvent.GerudoTrainingGround_06_SilverToken_Appear": True})
    name = "Silver Rupee (Gerudo Training Ground Lava)"
    assert name not in result.counts and name in result.unknown


# The Forest trial's own rules (remake/adult_ganons_castle.toml): its wind room needs Din's Fire with a Hookshot,
# its ending five silver rupees, the Song of Time, Hover Boots and a Hookshot.
GEAR_BOOLS = {"IsGet.Item_Melody_TimeSong": True}
GEAR_INTS = (
    stock("Item_Hookshot")
    | stock("Item_Ocarina_Time")
    | stock("Armor_Adult_HoverBoot")
    | stock("Item_DinFire")
    | {"PlayerStatus.MPMax": 240}
)


def ending(world, bools, ints=GEAR_INTS):
    result = inv(world, GEAR_BOOLS | bools, ints)
    return result, Search(world, tracker_logic.search_items(result, world)).can_reach(ENDING, ADULT)


def test_the_forest_trial_ending_is_in_logic_only_with_the_rooms_saved_clear(castle):
    result, reached = ending(castle, {AUDITED[FOREST]: True})
    assert result.counts[FOREST] == 5 and reached
    # Not cleared, or only another trial's room cleared: the floor's rupees are not the tracker's to count.
    assert not ending(castle, {AUDITED[FOREST]: False})[1]
    other, reached = ending(castle, {AUDITED[FOREST]: False, AUDITED[FIRE]: True})
    assert other.counts[FIRE] == 5 and FOREST not in other.counts and not reached
    # The flag missing from the save: unknown, and conservatively out of logic.
    missing, reached = ending(castle, {})
    assert FOREST in missing.unknown and not reached


@pytest.mark.parametrize(
    ("bools", "ints"),
    [
        ({"IsGet.Item_Melody_TimeSong": False}, GEAR_INTS),
        ({}, GEAR_INTS | stock("Armor_Adult_HoverBoot", 0)),
        ({}, GEAR_INTS | stock("Item_Hookshot", 0)),
    ],
    ids=["no Song of Time", "no Hover Boots", "no Hookshot"],
)
def test_the_saved_clear_does_not_stand_in_for_the_trials_gear(castle, bools, ints):
    result, reached = ending(castle, {AUDITED[FOREST]: True} | bools, ints)
    assert result.counts[FOREST] == 5 and not reached


# --- Round 27 (cs27b): SeedLogic's reachable-group projection. The tests above pin the raw inventory and the raw
# generator Search (``ending``); these pin what the tracker's own searches and states do with reachable groups.

SCYTHE = "Silver Rupee (Ice Cavern Spinning Scythe)"
PUSH = "Silver Rupee (Ice Cavern Push Block)"
SCYTHE_AFTER = "the silver rupees in the Ice Cavern's scythe room"
PUSH_AFTER = "the silver rupees in the Ice Cavern's push-block room"

# The remake's Ice Cavern (world/ice_cavern.toml, remake/{child_ice_cavern,extra_ice_cavern,master_sword,
# song_lessons}.toml): four chests, Sheik's lesson and three Gold Skulltulas. The Room 8 ledge chest is the one
# behind can_play(Song_of_Time); the three Skulltulas all need a Hookshot or Boomerang.
ICE_CHEST_FLAGS = {
    "Ice Cavern Map Chest": "IsTreasureBoxOpen.18158510943924463412",
    "Ice Cavern Compass Chest": "IsTreasureBoxOpen.18158510943924463413",
    "Ice Cavern Room 8 Chest (TBox_Rupee_Red)": "IsTreasureBoxOpen.4128092231168513176",
    "Ice Cavern Iron Boots Chest": "IsTreasureBoxOpen.18158510943924463414",
}
ICE_CHEST_ITEMS = {
    "Ice Cavern Map Chest": "Map (Ice Cavern)",
    "Ice Cavern Compass Chest": "Compass (Ice Cavern)",
    "Ice Cavern Room 8 Chest (TBox_Rupee_Red)": "Rupees (20)",
    "Ice Cavern Iron Boots Chest": "Iron Boots",
}
ICE_GS_SOURCES = {
    "Ice Cavern GS Spinning Scythe Room": 6402284057240816123,
    "Ice Cavern GS Heart Piece Room": 6402284057240816147,
    "Ice Cavern GS Push Block Room": 8847291356024831157,
}
ICE_EIGHT = (
    *ICE_CHEST_FLAGS,
    "Sheik in Ice Cavern",
    *ICE_GS_SOURCES,
)
# Independent expected set: the four chests and Sheik; the three tokens still need their tool.
ICE_IN_LOGIC = frozenset(
    {
        "Ice Cavern Map Chest",
        "Ice Cavern Compass Chest",
        "Ice Cavern Room 8 Chest (TBox_Rupee_Red)",
        "Ice Cavern Iron Boots Chest",
        "Sheik in Ice Cavern",
    }
)
LEDGE = "Ice Cavern Room 8 Chest (TBox_Rupee_Red)"


def _ice_checks():
    """The eight checks as shuffled checks of a fake seed: every field is built here, nothing is read from disk."""
    chests = [
        seeds.Check(
            location=name,
            label=name,
            where="Ice Cavern",
            area="Ice Cavern",
            dungeon="Ice Cavern",
            kind="chest",
            item=ICE_CHEST_ITEMS[name],
            item_label=ICE_CHEST_ITEMS[name],
            method=seeds.NAMED_BOOL,
            flags=(flag,),
        )
        for name, flag in ICE_CHEST_FLAGS.items()
    ]
    sheik = seeds.Check(
        location="Sheik in Ice Cavern",
        label="Sheik in Ice Cavern",
        where="Ice Cavern",
        area="Ice Cavern",
        dungeon="Ice Cavern",
        kind="gift",
        item="Serenade of Water",
        item_label="Serenade of Water",
        method=seeds.NO_RECORD,
        reason="Sheik's lesson keeps no audited save record",
    )
    tokens = [
        seeds.Check(
            location=name,
            label=name,
            where="Ice Cavern",
            area="Ice Cavern",
            dungeon="Ice Cavern",
            kind="token",
            item="Gold Skulltula Token",
            item_label="Gold Skulltula Token",
            method=seeds.SOURCE_PAIR,
            hashes=(source,),
        )
        for name, source in ICE_GS_SOURCES.items()
    ]
    return (*chests, sheik, *tokens)


def ice_seed(extra=()):
    """A fake tracker Seed over fake paths (as ``seed`` above): a dataclass only, never a seed or save folder read."""
    folder = seeds.Path("seed")
    return seeds.Seed(folder, folder, folder / "spoiler.json", None, "raw", {}, (*_ice_checks(), *extra))


def ice_save(*, first=False, second=False, time_song=True, bottles=True, chest_flags=None):
    """A synthetic adult save in the Ice Cavern: adult sword, one bottle, the Ocarina of Time, Zelda's Lullaby and
    the Song of Time as asked, the two puzzles' saved clears as given, every chest record read and uncollected, the
    audited Skulltula layout with no source collected."""
    slots = tracker_state.BOTTLE_SLOTS
    empty = save_format.murmur3_32(b"Empty")
    bools = {
        tracker_logic.CHILDHOOD: False,
        "IsGet.Item_Melody_ZeldaLullaby": True,
        AUDITED[SCYTHE]: first,
        AUDITED[PUSH]: second,
        **{flag: False for flag in ICE_CHEST_FLAGS.values()},
    }
    if time_song:
        bools["IsGet.Item_Melody_TimeSong"] = True
    ints = {"PouchData.Weapon_Sword_Master.StockNum": 1, "PouchData.Item_Ocarina_Time.StockNum": 1}
    owned = {valid: bottles and n == 0 for n, (_slot, valid, _content) in enumerate(slots)}
    enums = {content: empty for _slot, _valid, content in slots}
    return parse(
        bools | (chest_flags or {}) | owned, ints, extra={save_format.ENUM: enums}, version=SOURCE_SAVE_VERSION
    )


@cache
def _ice_logic():
    """The tracker's logic for a free-time-travel seed entered at the Ice Cavern's first room (D15's own builder)."""
    spec = load_spec()
    spec["start"] = "Ice Cavern Beginning"
    settings, world = logic_world(Settings(logic={"free_time_travel": True}), spec)
    return SeedLogic(LogicWorld(True, None, settings, world))


def ice_fixture(first=False, second=False, time_song=True, *, bottles=True, chest_flags=None, extra_checks=()):
    """(SeedLogic, fake tracker Seed, synthetic Save, the eight check ids) for one saved stage of the Ice Cavern.

    Plain, not a pytest fixture, so the UI work can import it and drive a synthetic browser step.
    """
    seed = ice_seed(extra_checks)
    save = ice_save(first=first, second=second, time_song=time_song, bottles=bottles, chest_flags=chest_flags)
    return _ice_logic(), seed, save, list(ICE_EIGHT)


def _rows(state):
    return {
        check["id"]: check
        for group in ("areas", "vanilla_areas")
        for area in state.get(group, ())
        for check in area["checks"]
    }


def _same_collection(rows, other):
    """Every field the save owns is exactly what a logic-less build reads: the projection never collects."""
    for name, row in rows.items():
        if name not in other:
            continue
        for field in ("collected", "basis", "markable", "marked", "skipped"):
            assert row.get(field) == other[name].get(field), (name, field)


@pytest.mark.parametrize(
    ("first", "second"),
    [(False, False), (True, False), (True, True)],
    ids=["neither cleared", "scythe cleared", "both cleared"],
)
def test_ice_search_projects_the_reachable_unsolved_groups(first, second):
    logic, tracker_seed, save, _ = ice_fixture(first, second)
    world = logic.loaded.world
    read = tracker_logic.inventory(tracker_seed, save, world)
    # The raw inventory counts only saved clears (round 22 above): none, the first, then both.
    assert read.counts.get(SCYTHE, 0) == (5 if first else 0)
    assert read.counts.get(PUSH, 0) == (5 if second else 0)
    assert SCYTHE not in read.unknown and PUSH not in read.unknown
    search = logic.search(read)
    # Whatever the save kept, the search holds both groups' five once their rupees are all reachable: the scythe
    # room's five open the map room, its Blue Fire event (one bottle) the push-block room's five, and those the end.
    held = search.inventory(ADULT)
    assert (held.get(SCYTHE, 0), held.get(PUSH, 0)) == (5, 5)
    assert search.can_reach("Ice Cavern End", ADULT)
    for name in ICE_IN_LOGIC:
        assert search.can_access(world.locations[name], ADULT), name
    for name in ICE_GS_SOURCES:
        assert not search.can_access(world.locations[name], ADULT), name


@pytest.mark.parametrize(
    ("first", "second"),
    [(False, False), (True, False), (True, True)],
    ids=["neither cleared", "scythe cleared", "both cleared"],
)
def test_ice_open_checks_in_logic_with_collection_unchanged(first, second):
    logic, tracker_seed, save, _ = ice_fixture(first, second)
    state = build_state(tracker_seed, save, logic=logic)
    rows = _rows(state)
    assert all(name in rows for name in ICE_EIGHT)
    in_logic = {name: rows[name]["in_logic"] for name in ICE_EIGHT}
    assert {name for name, flags in in_logic.items() if flags["adult"]} == set(ICE_IN_LOGIC)
    assert {name for name, flags in in_logic.items() if flags["either"]} == set(ICE_IN_LOGIC)
    for name in ICE_IN_LOGIC:
        assert rows[name]["reachable_now"]["adult"] is True, name
    # The two facts the gear alone cannot change: the map room's door is the dungeon's only adult-only one, and
    # no age here holds what the three Skulltulas ask for (a usable Hookshot or Boomerang).
    assert in_logic["Ice Cavern Map Chest"] == {"child": False, "adult": True, "either": True}
    for name in ICE_GS_SOURCES:
        assert in_logic[name] == {"child": False, "adult": False, "either": False}, name
    area = state["areas"][0]["in_logic"]
    assert (area["adult"], area["either"]) == (5, 5)
    assert "silver_rupees_reason" not in state["logic"]
    assert SCYTHE not in state["logic"]["unknown_items"] and PUSH not in state["logic"]["unknown_items"]
    _same_collection(rows, _rows(build_state(tracker_seed, save)))
    again = tracker_logic.inventory(tracker_seed, save, logic.loaded.world)
    assert (again.counts.get(SCYTHE, 0), again.counts.get(PUSH, 0)) == (5 if first else 0, 5 if second else 0)


@pytest.mark.parametrize(
    ("first", "second", "expected"),
    [
        (False, False, {SCYTHE_AFTER, PUSH_AFTER}),
        (True, False, {PUSH_AFTER}),
        (True, True, None),
    ],
    ids=["both phrases", "push-block only", "no phrase"],
)
def test_ice_after_phrases_shrink_on_the_end_chest(first, second, expected):
    logic, tracker_seed, save, _ = ice_fixture(first, second)
    rows = _rows(build_state(tracker_seed, save, logic=logic))
    end = rows["Ice Cavern Iron Boots Chest"]
    assert end["in_logic"]["adult"] is True
    if expected is None:
        assert "after_puzzles" not in end
    else:
        for age in ("adult", "either"):
            assert set(end["after_puzzles"][age]) == expected, age
    if expected is not None and SCYTHE_AFTER in expected:
        # The map chest's own route needs only the scythe room's rupees, never the push-block room's.
        map_chest = rows["Ice Cavern Map Chest"]["after_puzzles"]
        assert set(map_chest["adult"]) == {SCYTHE_AFTER}
        assert set(map_chest["either"]) == {SCYTHE_AFTER}
    for name in ICE_GS_SOURCES:
        assert "after_puzzles" not in rows[name], name


def test_ice_ledge_chest_needs_the_song_of_time():
    logic, tracker_seed, save, _ = ice_fixture(time_song=False)
    read = tracker_logic.inventory(tracker_seed, save, logic.loaded.world)
    assert read.counts.get("Song of Time", 0) == 0
    rows = _rows(build_state(tracker_seed, save, logic=logic))
    ledge = rows[LEDGE]
    assert ledge["in_logic"] == {"child": False, "adult": False, "either": False}
    assert "after_puzzles" not in ledge  # a missing song is item ownership, not an unsolved puzzle
    assert {name for name in ICE_EIGHT if rows[name]["in_logic"]["adult"]} == set(ICE_IN_LOGIC) - {LEDGE}


def test_collected_marked_and_skipped_rows_have_no_after_puzzles():
    flags = {ICE_CHEST_FLAGS["Ice Cavern Map Chest"]: True}
    logic, tracker_seed, save, _ = ice_fixture(chest_flags=flags)
    marks, skips = {"Sheik in Ice Cavern"}, {"Ice Cavern GS Spinning Scythe Room"}
    state = build_state(tracker_seed, save, logic=logic, marks=marks, skips=skips)
    rows = _rows(state)
    done = rows["Ice Cavern Map Chest"]
    assert done["collected"] is True and "in_logic" not in done and "after_puzzles" not in done
    marked = rows["Sheik in Ice Cavern"]
    assert marked["marked"] is True and "in_logic" not in marked and "after_puzzles" not in marked
    skipped = rows["Ice Cavern GS Spinning Scythe Room"]
    assert skipped["skipped"] is True and "in_logic" not in skipped and "after_puzzles" not in skipped
    counts = state["areas"][0]["in_logic"]
    assert (counts["adult"], counts["either"]) == (3, 3)


@cache
def _castle_logic():
    spec = load_spec()
    spec["start"] = "Ganons Castle Main"
    return SeedLogic(LogicWorld(True, None, *logic_world(Settings(), spec)))


def test_the_castle_forest_group_projects_what_the_generator_search_collects():
    logic = _castle_logic()
    world = logic.loaded.world
    five = sorted(name for name, loc in world.locations.items() if loc.vanilla == FOREST)
    assert len(five) == 5
    held = tracker_logic.inventory(seed(), parse(GEAR_BOOLS | {AUDITED[FOREST]: False}, GEAR_INTS), world)
    assert FOREST not in held.counts and FOREST not in held.unknown
    # The tracker's own search reaches the ending through the projected group alone.
    assert logic.search(held).can_reach(ENDING, ADULT)
    assert logic.search(held).inventory(ADULT)[FOREST] == 5
    # The generator's own machinery agrees when it collects exactly the five vanilla silver locations, never any
    # other reward: all five are reachable with the trial's gear, and they alone open the ending.
    generator = Search(world, tracker_logic.search_items(held, world))
    assert all(generator.can_access(world.locations[name], ADULT) for name in five)
    assert not generator.can_reach(ENDING, ADULT)
    placements = {name: FOREST for name in five}
    generator.collect_spheres(placements)
    assert set(five) <= generator.collected
    assert generator.can_reach(ENDING, ADULT)


# --- An invented five-source group (the real scythe mapping on a hand-built world): the projection's edges.

INVENTED = "Invented Prize Chest"
INVENTED_RULE = "(Silver_Rupee_Ice_Cavern_Spinning_Scythe, 5)"


def tiny_world(fifth_rule, *, drop_rule=None):
    """A five-source stand-in for one mapped puzzle: four free rupees, the fifth gated as given, and one check
    behind the group's five. The group reuses the real scythe mapping, so the projection and its phrase apply."""
    rupees = {f"Invented Silver Rupee {n}": "True" if n < 5 else fifth_rule for n in range(1, 6)}
    cave = {
        "name": "Cave",
        "locations": {**rupees, "Invented Hookshot Chest": "True", INVENTED: INVENTED_RULE},
    }
    if drop_rule is not None:
        cave["events"] = {"Deku Stick Drop": drop_rule}
    return build_world(
        {
            "start": "Root",
            "goal": "True",
            "items": {
                SCYTHE: {"type": "SilverRupee"},
                "Progressive Hookshot": {},
                "Master Sword": {},
                "Buy Deku Stick (1)": {},
            },
            "helpers": {"is_child": "age == 'child'", "is_adult": "age == 'adult'"},
            "settings": {"starting_age": "adult"},
            "regions": [{"name": "Root", "exits": {"Cave": "True"}}, cave],
            "locations": {name: {"type": "SilverRupee", "vanilla": SCYTHE} for name in rupees}
            | {
                "Invented Hookshot Chest": {"type": "Chest", "vanilla": "Progressive Hookshot"},
                INVENTED: {"type": "Chest"},
            },
        }
    )


def tiny_save(*, flag=None, hookshot=None, sword=1, sticks=None):
    """A synthetic save for the invented world; ``flag`` left out means the save cannot say (D4)."""
    bools = {tracker_logic.CHILDHOOD: False, "IsTreasureBoxOpen.5": False}
    if flag is not None:
        bools[AUDITED[SCYTHE]] = flag
    ints = {"PouchData.Weapon_Sword_Master.StockNum": sword}
    if hookshot is not None:
        ints["PouchData.Item_Hookshot.StockNum"] = hookshot
    if sticks is not None:
        ints["PouchData.Item_DekuStick.StockNum"] = sticks
    return parse(bools, ints)


def tiny_case(world, save):
    """(SeedLogic, fake Seed, Inventory, annotated state) for the invented world's one check."""
    folder = seeds.Path("seed")
    check = seeds.Check(
        location=INVENTED,
        label=INVENTED,
        where="Cave",
        area="Cave",
        dungeon=None,
        kind="chest",
        item="Rupees (5)",
        item_label="Rupees (5)",
        method=seeds.NAMED_BOOL,
        flags=("IsTreasureBoxOpen.5",),
    )
    tracker_seed = seeds.Seed(folder, folder, folder / "spoiler.json", None, "raw", {}, (check,))
    logic = SeedLogic(LogicWorld(True, None, Settings(), world))
    read = tracker_logic.inventory(tracker_seed, save, world)
    return logic, tracker_seed, read, build_state(tracker_seed, save, logic=logic)


def test_a_hookshot_gated_fifth_rupee_decides_the_whole_group():
    world = tiny_world("Progressive_Hookshot")
    shut = {"child": False, "adult": False, "either": False}
    # Without the Hookshot the fifth rupee is out of reach: nothing is derived and the check is out of logic.
    logic, _seed, read, state = tiny_case(world, tiny_save(flag=False, hookshot=0))
    assert read.counts.get(SCYTHE, 0) == 0 and SCYTHE not in read.unknown
    assert logic.search(read).inventory(ADULT).get(SCYTHE, 0) == 0
    assert not logic.search(read).can_access(world.locations[INVENTED], ADULT)
    # A reachable ordinary chest is not an owned Hookshot: only fixed silver sources may be collected virtually.
    assert logic.search(read).can_access(world.locations["Invented Hookshot Chest"], ADULT)
    row = _rows(state)[INVENTED]
    assert row["in_logic"] == shut and "after_puzzles" not in row
    # With it, all five rupees are reachable: the group projects, the check opens, the puzzle stays unsolved.
    logic, _seed, read, state = tiny_case(world, tiny_save(flag=False, hookshot=1))
    assert read.counts.get(SCYTHE, 0) == 0
    search = logic.search(read)
    assert search.inventory(ADULT)[SCYTHE] == 5
    assert search.can_access(world.locations["Invented Silver Rupee 5"], ADULT)
    assert search.can_access(world.locations[INVENTED], ADULT)
    row = _rows(state)[INVENTED]
    assert row["in_logic"] == {"child": True, "adult": True, "either": True}
    assert set(row["after_puzzles"]["adult"]) == {SCYTHE_AFTER}
    # A flag the save cannot read stays unknown and is never derived (D4), even with the gear to reach every rupee.
    logic, _seed, read, state = tiny_case(world, tiny_save(flag=None, hookshot=1))
    assert SCYTHE in read.unknown and SCYTHE in state["logic"]["unknown_items"]
    assert logic.search(read).inventory(ADULT).get(SCYTHE, 0) == 0
    row = _rows(state)[INVENTED]
    assert row["in_logic"] == shut and "after_puzzles" not in row
    # A saved clear stands even while the fifth is unreachable: the save, not the route, owns that count.
    logic, _seed, read, state = tiny_case(world, tiny_save(flag=True, hookshot=0))
    assert read.counts[SCYTHE] == 5
    assert logic.search(read).can_access(world.locations[INVENTED], ADULT)
    row = _rows(state)[INVENTED]
    assert row["in_logic"] == {"child": True, "adult": True, "either": True}
    assert "after_puzzles" not in row


def test_a_puzzle_cannot_bootstrap_its_own_last_rupee():
    world = tiny_world(INVENTED_RULE)
    logic, _seed, read, state = tiny_case(world, tiny_save(flag=False))
    assert logic.search(read).inventory(ADULT).get(SCYTHE, 0) == 0
    row = _rows(state)[INVENTED]
    assert row["in_logic"] == {"child": False, "adult": False, "either": False}
    assert "after_puzzles" not in row


def test_a_stick_gated_fifth_projects_through_the_restock_counterfactual():
    world = tiny_world("Buy_Deku_Stick_1 or Deku_Stick_Drop", drop_rule="Master_Sword")
    # Sword in hand, no stick in hand: the reachable sword-based drop restocks the fifth, and the group projects
    # with it -- a check behind it is in logic as a restock route, still naming the unsolved puzzle.
    _logic, _seed, _read, state = tiny_case(world, tiny_save(flag=False, sword=1, sticks=0))
    row = _rows(state)[INVENTED]
    assert row["in_logic"] == {"child": True, "adult": True, "either": True}
    assert row["reachable_now"] == {"child": False, "adult": False, "either": False}
    assert row["restock"] == {"child": True, "adult": True, "either": True}
    assert set(row["after_puzzles"]["adult"]) == {SCYTHE_AFTER}
    assert [entry["item"] for entry in row["restock_requirements"]["adult"]] == ["Deku Sticks"]
    sources = row["restock_requirements"]["adult"][0]["sources"]
    assert sources and all(source["rule"] == "Master_Sword" for source in sources)
    # Without the sword the drop source itself is unreachable: the fifth stays out and nothing projects.
    _logic, _seed, _read, state = tiny_case(world, tiny_save(flag=False, sword=0, sticks=0))
    row = _rows(state)[INVENTED]
    assert row["in_logic"] == {"child": False, "adult": False, "either": False}
    assert "after_puzzles" not in row and "restock_requirements" not in row


def test_shuffled_silver_sources_disable_the_projection_with_a_reason():
    spec = load_spec()
    spec["start"] = "Ice Cavern Beginning"
    settings, world = logic_world(Settings(shuffle=("SilverRupee",), logic={"free_time_travel": True}), spec)
    logic = SeedLogic(LogicWorld(True, None, settings, world))
    ledge_rupee = "Ice Cavern Spinning Scythe Silver Rupee Ledge"
    silver = seeds.Check(
        location=ledge_rupee,
        label=ledge_rupee,
        where="Ice Cavern",
        area="Ice Cavern",
        dungeon="Ice Cavern",
        kind="other",
        item="Rupees (5)",
        item_label="Rupees (5)",
        method=seeds.NO_RECORD,
        reason="silver rupee pick-ups keep no audited save record",
    )
    tracker_seed = ice_seed((silver,))
    save = ice_save()
    read = tracker_logic.inventory(tracker_seed, save, world)
    assert logic.search(read).inventory(ADULT).get(SCYTHE, 0) == 0
    assert not logic.search(read).can_reach("Ice Cavern Map Room", ADULT)
    assert not logic.search(read).can_reach("Ice Cavern End", ADULT)
    state = build_state(tracker_seed, save, logic=logic)
    reason = state["logic"]["silver_rupees_reason"]
    assert reason and "silver" in reason.lower()
    rows = _rows(state)
    assert all(not any(rows[name]["in_logic"].values()) for name in ICE_EIGHT)
    # Shuffled rewards are never auto-collected: the silver check stays unread and the save's reading stands.
    assert rows[ledge_rupee]["collected"] is None
    _same_collection(rows, _rows(build_state(tracker_seed, save)))
    # Even with projection disabled, a saved clear keeps exactly the old saved-count route.
    solved = ice_save(first=True, second=True)
    held = tracker_logic.inventory(tracker_seed, solved, world)
    assert held.counts[SCYTHE] == held.counts[PUSH] == 5
    assert logic.search(held).can_reach("Ice Cavern End", ADULT)
    saved_rows = _rows(build_state(tracker_seed, solved, logic=logic))
    assert "after_puzzles" not in saved_rows["Ice Cavern Iron Boots Chest"]
    _same_collection(saved_rows, _rows(build_state(tracker_seed, solved)))


def test_ordinary_rupee_shuffle_does_not_disable_fixed_silver_puzzles():
    spec = load_spec()
    spec["start"] = "Ice Cavern Beginning"
    settings, world = logic_world(Settings(shuffle=("Rupee",), logic={"free_time_travel": True}), spec)
    logic = SeedLogic(LogicWorld(True, None, settings, world))
    tracker_seed, saved = ice_seed(), ice_save()
    raw = tracker_logic.inventory(tracker_seed, saved, world)
    assert raw.counts.get(SCYTHE, 0) == raw.counts.get(PUSH, 0) == 0
    held = logic.search(raw).inventory(ADULT)
    assert held[SCYTHE] == held[PUSH] == 5
    state = build_state(tracker_seed, saved, logic=logic)
    assert "silver_rupees_reason" not in state["logic"]
    rows = _rows(state)
    assert {name for name in ICE_EIGHT if rows[name]["in_logic"]["adult"]} == set(ICE_IN_LOGIC)


def _snapshot(save):
    return save.version, {section: dict(values) for section, values in save.entries.items()}, sorted(save.set_keys)


def test_same_session_flag_and_gear_reversibility_changes_nothing_raw():
    logic, tracker_seed, neither, _ = ice_fixture()
    world = logic.loaded.world
    saves = {"neither": neither, "both": ice_save(first=True, second=True), "no bottle": ice_save(bottles=False)}
    worlds = (tuple(world.regions), len(world.events), tuple(world.locations), tuple(world.start_items))
    snapshots = {name: _snapshot(save) for name, save in saves.items()}
    reads = {name: tracker_logic.inventory(tracker_seed, save, world) for name, save in saves.items()}
    keys = {name: read.as_json() for name, read in reads.items()}

    def end(read):
        return logic.search(read).can_reach("Ice Cavern End", ADULT)

    assert end(reads["neither"])
    # No bottle: no Blue Fire, so the push-block room's rupees and the end stay shut in every search.
    assert not end(reads["no bottle"])
    assert end(reads["both"])
    assert end(reads["neither"])  # the same session flips back
    assert {name: read.as_json() for name, read in reads.items()} == keys
    assert (tuple(world.regions), len(world.events), tuple(world.locations), tuple(world.start_items)) == worlds
    assert {name: _snapshot(save) for name, save in saves.items()} == snapshots
    first = _rows(build_state(tracker_seed, saves["neither"], logic=logic))
    _same_collection(first, _rows(build_state(tracker_seed, saves["neither"], logic=logic)))
    _same_collection(first, _rows(build_state(tracker_seed, saves["neither"])))
    assert tracker_logic.inventory(tracker_seed, saves["neither"], world).counts.get(SCYTHE, 0) == 0
