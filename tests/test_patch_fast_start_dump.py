"""The default closed-forest seed removes the opening movie through the public path, without story flags."""

import pytest

from clawshot.formats import byml, zsdic
from clawshot.generate import Settings
from clawshot.patch import lacs_guard, make_seed, richard, write_seed
from clawshot.patch.gamedata import GAME_DATA_LIST, OPENING_FLOW, _find, opening_without_movie
from clawshot.patch.mido_schedule import AFTER_CLEAR
from clawshot.save import key

pytestmark = pytest.mark.dump
SLICE = ("KokiriForest", "LostWood", "InsideTheDekuTree")
FIRE_CELLS = ("005", "001", "003", "007", "004", "002", "008", "009", "010")


def assert_default_game_data_changes(actual, expected):
    """Undo only checked default edits/additions, then compare the complete native tree and save layout."""
    _, navi = _find(expected, "ActionGuide_IsEnd.Navi")
    navi["DefaultValue"] = True
    # The kept-Mido guard adds an unsaved expression, never a story/save flag.
    expressions = actual["Data"]["BoolExp"]
    added = [row for row in expressions if row["Hash"] == key(AFTER_CLEAR)]
    assert len(added) == 1
    assert added[0]["SaveFileIndex"] == -1
    assert added[0]["ResetTypeValue"] == 0
    expressions.remove(added[0])
    # The LACS guard adds two unsaved comparison expressions, never a story/save flag.
    guards = {key(lacs_guard._expression(spec[5])) for spec in lacs_guard._WRITERS}
    guarded = [row for row in expressions if row["Hash"] in guards]
    assert len(guarded) == len(guards)
    assert all(row["SaveFileIndex"] == -1 and row["ResetTypeValue"] == 0 for row in guarded)
    for row in guarded:
        expressions.remove(row)
    # The nine Fire-cell unlocks are exactly own-rescue OR completion, unsaved and without extra fields.
    native_hashes = {row["Hash"] for row in expected["Data"]["BoolExp"]}
    for number in FIRE_CELLS:
        name = f"Clawshot.FireCell.{number}"
        fingerprint = key(name)
        assert fingerprint not in native_hashes, name
        matches = [row for row in expressions if row["Hash"] == fingerprint]
        assert len(matches) == 1, (name, matches)
        wanted = {
            "Hash": byml.U32(fingerprint),
            "ResetTypeValue": byml.I32(0),
            "SaveFileIndex": byml.I32(-1),
            "Values": [
                [byml.U64(0), byml.U64(key(f"Npc_Goron_{number}_Delete"))],
                [byml.U64(10), byml.U64(key("SageOfFire_IsCompleted_Exp"))],
                [byml.U64(4)],
            ],
        }
        assert byml.same(matches[0], wanted), (name, byml.difference(matches[0], wanted))
        expressions.remove(matches[0])
    # Richard adds only an unsaved readiness Bool and eight bytes outside the saved layouts.
    ready = [row for row in actual["Data"]["Bool"] if int(row["Hash"]) == key(richard.READY)]
    assert len(ready) == 1
    assert ready[0]["DefaultValue"] is True
    assert int(ready[0]["ResetTypeValue"]) == 0
    assert int(ready[0]["SaveFileIndex"]) == -1
    actual["Data"]["Bool"].remove(ready[0])
    for field in ("AllDataSaveOffset", "AllDataSaveSize"):
        assert int(actual["MetaData"][field]) == int(expected["MetaData"][field]) + 8
        actual["MetaData"][field] = expected["MetaData"][field]
    assert byml.difference(actual, expected) is None


def test_default_seed_removes_the_opening_movie_without_story_flags(romfs, tmp_path):
    output = make_seed(romfs, 7, Settings(areas=SLICE, goal="'Defeat Queen Gohma'"))
    target = tmp_path / "default"
    write_seed(output, romfs, target)
    dicts = zsdic.Dictionaries.from_romfs(romfs)
    native = dicts.decompress(OPENING_FLOW, (romfs / OPENING_FLOW).read_bytes())
    written = dicts.decompress(OPENING_FLOW, (target / "romfs" / OPENING_FLOW).read_bytes())
    assert written == opening_without_movie(native)
    expected = byml.read(dicts.decompress(GAME_DATA_LIST, (romfs / GAME_DATA_LIST).read_bytes()))
    actual = byml.read(dicts.decompress(GAME_DATA_LIST, (target / "romfs" / GAME_DATA_LIST).read_bytes()))
    assert_default_game_data_changes(actual, expected)
