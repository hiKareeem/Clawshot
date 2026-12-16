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


def test_default_seed_removes_the_opening_movie_without_story_flags(romfs, tmp_path):
    output = make_seed(romfs, 7, Settings(areas=SLICE, goal="'Defeat Queen Gohma'"))
    target = tmp_path / "default"
    write_seed(output, romfs, target)
    dicts = zsdic.Dictionaries.from_romfs(romfs)
    native = dicts.decompress(OPENING_FLOW, (romfs / OPENING_FLOW).read_bytes())
    written = dicts.decompress(OPENING_FLOW, (target / "romfs" / OPENING_FLOW).read_bytes())
    assert written == opening_without_movie(native)
    expected = byml.read(dicts.decompress(GAME_DATA_LIST, (romfs / GAME_DATA_LIST).read_bytes()))
    _, navi = _find(expected, "ActionGuide_IsEnd.Navi")
    navi["DefaultValue"] = True
    actual = byml.read(dicts.decompress(GAME_DATA_LIST, (target / "romfs" / GAME_DATA_LIST).read_bytes()))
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
