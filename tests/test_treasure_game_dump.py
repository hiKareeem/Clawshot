"""Native first-prize contract and receipt parity; no game data is stored as fixtures."""

import copy
from pathlib import Path

import pytest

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


def test_minigame_reaches_same_pouch_grant_and_magic_birth_is_zero_only(romfs):
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    settings = read_romfs_byml(romfs, dictionaries, keys.SETTINGS)
    row = next(r for r in settings if r["__RowId"] == tcg.EVENT)
    source = flow(romfs, dictionaries, Path(row["FlowchartFileName"]).stem)
    assert events.load()[tcg.EVENT].flow == f"{source.name}:{row['EntryPointName']}"
    calls = [source.events[i] for i in keys._reachable(source, source.entry_point(row["EntryPointName"]).main_event)]
    clear_calls = [
        e for e in calls if isinstance(e, evfl.SubFlowEvent) and e.entry_point.endswith("OpenTreasureBoxClear")
    ]
    assert len(clear_calls) == 1
    clear_nodes = [
        source.events[i] for i in keys._reachable(source, source.entry_point(clear_calls[0].entry_point).main_event)
    ]
    assert any(
        isinstance(e, evfl.SubFlowEvent) and e.flowchart == keys.BIG and e.entry_point == "SuccessForMiniGame"
        for e in clear_nodes
    )
    big = flow(romfs, dictionaries, keys.BIG)
    normal = big.events[big.entry_point("Success").main_event]
    game = big.events[big.entry_point("SuccessForMiniGame").main_event]
    assert isinstance(normal, evfl.SubFlowEvent) and isinstance(game, evfl.SubFlowEvent)
    assert normal.entry_point == game.entry_point == "Success_"
    assert normal.params == {"ContentName": evfl.Argument("ContentName"), "IsMiniGame": False}
    assert game.params == {"ContentName": evfl.Argument("ContentName"), "IsMiniGame": True}
    pouch = flow(romfs, dictionaries, keys.POUCH)
    entries = [
        pouch.events[pouch.entry_point(name).main_event]
        for name in (
            "GetPouchContentByActorNameForTreasureBox",
            "GetPouchContentByActorNameForShowPickUpWindow",
        )
    ]
    for call in entries:
        assert isinstance(call, evfl.SubFlowEvent) and call.entry_point == "GetPouchContent"
        assert call.params["IsTreasureBox"] is True and call.params["IsGetInEvent"] is True
    assert {key: value for key, value in entries[0].params.items() if key != "IsShowNumDisplay"} == {
        key: value for key, value in entries[1].params.items() if key != "IsShowNumDisplay"
    }
    get = flow(romfs, dictionaries, "Dm_SY_Get")
    gate = get.events[get.entry_point("MPOpen").main_event]
    assert isinstance(gate, evfl.SwitchEvent)
    assert get.actors[gate.actor].queries[gate.query] == "EventQueryIsGameDataInt"
    assert gate.params == {"GameDataName": "PlayerStatus.MPMax", "Index": -1, "Value": 0}
    assert set(dict(gate.cases)) == {0, 1}  # Positive capacity returns without a born-gauge action.
    for index in keys._reachable(get, gate.cases[0][1]):
        event = get.events[index]
        if isinstance(event, evfl.ActionEvent):
            actor = get.actors[event.actor]
            assert actor.name != "GameDataActor"  # This UI helper grants no capacity.
