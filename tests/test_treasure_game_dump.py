"""Native first-prize contract and receipt parity; no game data is stored as fixtures."""

import copy
from pathlib import Path

import pytest
from treasure_game_paths import assert_receipt, read_paths

from clawshot import treasure_game as tcg
from clawshot.census.definitions import load as load_definitions
from clawshot.census.scan import GAME_DATA_LIST, read_romfs_byml, save_flags, scan_trees
from clawshot.formats import byml, evfl, zsdic
from clawshot.generate import Seed, Settings, prepare
from clawshot.patch import events, keys
from clawshot.patch.items import load as load_items
from clawshot.patch.plan import link, make_plan
from clawshot.patch.write import patch_tree
from clawshot.save import key as save_key
from clawshot.world import load_spec

pytestmark = pytest.mark.dump


def flow(romfs, dictionaries, name):
    path = keys.flow_path(name)
    return evfl.read(dictionaries.decompress(path, (Path(romfs) / path).read_bytes())).flowchart


def test_first_prize_native_roundtrip_changes_one_field_and_nothing_in_room_or_repeat(romfs):
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    raw = dictionaries.decompress(tcg.FILE, (romfs / tcg.FILE).read_bytes())
    document = byml.load(raw)
    original = copy.deepcopy(document.root)
    game_data = read_romfs_byml(romfs, dictionaries, GAME_DATA_LIST)
    flags = save_flags(game_data)
    wins = [row for row in game_data["Data"]["Bool"] if row["Hash"] == save_key(tcg.COLLECTED)]
    assert len(wins) == 1 and wins[0]["SaveFileIndex"] == 0 and wins[0]["ResetTypeValue"] == 8
    prize_actors = [a for a in original["Actors"] if a["Hash"] in (tcg.FIRST_HASH, 6781536951709667179)]
    assert len(prize_actors) == 2
    census = scan_trees({tcg.FILE: {"Actors": prize_actors}}, flags)
    settings, world = prepare(load_spec(), Settings())
    links = link(world, [tcg.FIRST_PRIZE], load_definitions(), census)
    assert [c.id for c in links.chests[tcg.FIRST_PRIZE]] == [tcg.FIRST_HASH]
    seed = Seed(world, 21, settings, {tcg.FIRST_PRIZE: "Boomerang"}, [tcg.FIRST_PRIZE], [[tcg.FIRST_PRIZE]])
    plan = make_plan(seed, links, load_items(), events.load())
    patch_tree(document.root, tcg.FILE, plan)
    result = byml.read(byml.dump(document))
    prize = next(a for a in result["Actors"] if a["Hash"] == tcg.FIRST_HASH)
    assert prize["Dynamic"]["Drop__DropActor"] == "Item_Boomerang"
    assert prize["Dynamic"]["DropViewActor"] == "Obj_Heart_Piece_MiniGame"
    assert prize["Dynamic"]["GetEventName"] == tcg.EVENT
    prize["Dynamic"]["Drop__DropActor"] = "Obj_Heart_Piece"
    assert byml.same(result, original)


MINIGAME = "MiniGame_SequentialChoiceTreasure"
OPAQUE = {
    ("ActionGuide", "ActionGuide"),
    ("ActionGuide", "OpenActionGuideSceen"),
    ("Dm_SY_TreasureboxSmall", "SuccessForMiniGame"),
    ("InitTalk", "InitTalk_OnEvent"),
    ("NaviEventCommon", "NaviWarp_PlayerHomePos_Choice"),
    ("NpcCommon", "NpcCommon_HandOver_NpcToPlayer_DisplayGet_NoDisplay"),
    ("NpcCommon", "NpcCommon_Receive_PlayerToNpc"),
}


@pytest.fixture(scope="module")
def native_paths(romfs):
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    settings = read_romfs_byml(romfs, dictionaries, keys.SETTINGS)
    row = next(r for r in settings if r["__RowId"] == tcg.EVENT)
    assert Path(row["FlowchartFileName"]).stem == MINIGAME
    assert events.load()[tcg.EVENT].flow == f"{MINIGAME}:{row['EntryPointName']}"
    return {name: flow(romfs, dictionaries, name) for name in (MINIGAME, keys.BIG, keys.POUCH, "Dm_SY_Get")}, row


def choices(mp):
    def choose(actor, query, params):
        if (actor, query) == ("GameDataActor", "EventQueryIsBool") and isinstance(params["BoolValue"], bool):
            return 0 if params["BoolValue"] else 1
        if query == "EventQueryExistEventStarter":
            return 0  # A chest actor started this opening.
        if query == "EventQueryTreasureBoxIsDungeonCommonItemInside":
            return 4  # The supplied Boomerang is not a native standing-dungeon item.
        if query == "EventQueryCanAddToPorch":
            return 0  # An unowned prize fits.
        if query == "EventQueryIsExistInPouch" and params.get("Actor") == "Armor_Child_GlassTruth":
            return 0  # The admitted route owns the Lens.
        if query == "EventQueryIsGameDataInt" and params.get("GameDataName") == "PlayerStatus.MPMax":
            target = params["Value"]
            return 0 if mp < target else 1 if mp == target else 2
        return None  # Conservatively read all other listed branches, including presentation forks.

    return choose


@pytest.mark.parametrize("minigame", (False, True))
def test_connected_opening_preserves_content_through_dispatch_and_the_actual_positive_grant(native_paths, minigame):
    charts, row = native_paths
    name, entry = (MINIGAME, row["EntryPointName"]) if minigame else (keys.BIG, "Success")
    trace = read_paths(charts, name, entry, {"ContentName": "Item_Boomerang"}, choices(240), opaque=OPAQUE)
    dispatches = [c for c in trace.calls if c.flow == keys.BIG and c.entry == "Success_AddContent"]
    assert [(c.params["ContentName"], c.params["IsMiniGame"]) for c in dispatches] == [("Item_Boomerang", minigame)]
    assert_receipt(trace, keys.POUCH, "Item_Boomerang", minigame=minigame)


@pytest.mark.parametrize("mp", (-1, 0, 240))
def test_both_nonpositive_magic_birth_arms_and_positive_return_do_not_grant_capacity(native_paths, mp):
    charts, _ = native_paths
    trace = read_paths(charts, "Dm_SY_Get", "MPOpen", {}, choices(mp), opaque=OPAQUE)
    operations = [(a.actor, a.operation) for a in trace.actions]
    for operation in ("EventTriggerReserveBornMPGauge", "EventBornMPGauge"):
        assert operations.count(("UISystemActor", operation)) == int(mp <= 0), operations
    assert all(a.actor != "GameDataActor" for a in trace.actions), trace.actions
    if mp > 0:
        assert not trace.actions  # Positive capacity returns at the query, before gauge birth.


@pytest.mark.parametrize(
    "suffix,win",
    (("Clear", True), ("Miss", False), ("Hit", False), ("LastHit", False)),
)
def test_only_the_prize_win_reaches_the_saved_clear_writer_not_room_or_loss_paths(native_paths, suffix, win):
    charts, row = native_paths
    entry = f"{MINIGAME}_Open{suffix}TreasureBox"
    if win:
        assert entry == row["EntryPointName"]
    trace = read_paths(charts, MINIGAME, entry, {"ContentName": "Item_Boomerang"}, choices(240), opaque=OPAQUE)
    writes = [
        a
        for a in trace.actions
        if a.actor == "GameDataActor"
        and a.operation == "EventTriggerSetGameDataBool"
        and a.params.get("GameDataName") == tcg.COLLECTED
    ]
    if win:
        assert_receipt(trace, keys.POUCH, "Item_Boomerang", minigame=True)
        assert len(writes) == 1 and writes[0].params["Value"] is True, writes
        # Reachability only: DFS visit order cannot prove that grant dominates clear.
    else:
        assert not writes, (entry, writes)
