"""Provisional world-change readbacks, not Kareem's played acceptance."""

import math
import struct

import pytest

from clawshot.formats import byml, zsdic
from clawshot.patch import trade_presence as presence
from clawshot.patch.plan import Plan
from clawshot.patch.write import write

pytestmark = pytest.mark.dump


@pytest.fixture(scope="module")
def compiled(romfs):
    changes, built = presence.build_presence(romfs, enabled=True)
    return zsdic.Dictionaries.from_romfs(romfs), changes, built


def test_only_fado_and_her_stable_anchor_move_with_the_native_floor_offset_preserved(romfs, compiled):
    dictionaries, changes, _ = compiled
    before_data = dictionaries.decompress(presence.BANC, (romfs / presence.BANC).read_bytes())
    before = byml.read(before_data)
    after = byml.read(changes[presence.BANC](before_data))
    original = {int(actor["Hash"]): actor for actor in before["Actors"]}
    actual = {int(actor["Hash"]): actor for actor in after["Actors"]}
    assert actual.keys() == original.keys()
    assert {identity for identity in actual if actual[identity] != original[identity]} == {
        presence.FADO,
        presence.FADO_ANCHOR,
    }
    for identity in (presence.FADO, presence.FADO_ANCHOR):
        assert {name: value for name, value in actual[identity].items() if name != "Translate"} == {
            name: value for name, value in original[identity].items() if name != "Translate"
        }
    point = actual[presence.FADO]["Translate"]
    assert point == actual[presence.FADO_ANCHOR]["Translate"]
    grog = original[presence.GROG]["Translate"]
    assert math.hypot(point[0] - grog[0], point[2] - grog[2]) > 3.0
    collision = dictionaries.decompress(presence.COLLISION, (romfs / presence.COLLISION).read_bytes())
    origin = original[presence.FADO]["Translate"]
    old_floor, new_floor = presence._ground_heights(collision, ((origin[0], origin[2]), (point[0], point[2])))
    assert point[1] - new_floor == pytest.approx(origin[1] - old_floor, abs=1e-5)
    assert {name: value for name, value in after.items() if name != "Actors"} == {
        name: value for name, value in before.items() if name != "Actors"
    }


def test_creation_constants_change_only_two_npcs_and_the_colocated_hostile(romfs, compiled):
    _, _, built = compiled
    before = (romfs / presence.LOGIC).read_bytes()
    after = next(file.content for file in built if file.path == presence.LOGIC)
    mutable = set()
    for record, query, value in ((0x1640, 0x9A, 1), (0x16B0, 0x112, 0), (0x1720, 0x18A, 1)):
        assert struct.unpack_from("<3I", after, record + 4) == (0xFFFF, 0x1800000, value)
        assert struct.unpack_from("<H", after, query)[0] == 0
        mutable.update(range(record + 4, record + 16))
        mutable.update(range(query, query + 2))
    assert len(after) == len(before)
    assert all(old == new for index, (old, new) in enumerate(zip(before, after, strict=True)) if index not in mutable)


@pytest.mark.parametrize("enabled", (False, True))
def test_isolated_folder_keeps_native_lost_woods_bytes_when_disabled(romfs, compiled, tmp_path, enabled):
    dictionaries, prepared, prebuilt = compiled
    changes, built = (prepared, prebuilt) if enabled else presence.build_presence(romfs, enabled=False)
    write(Plan([], [], []), romfs, tmp_path, extra_changes=(changes,), fast_start_files=built)
    for path in (presence.BANC, presence.LOGIC):
        original = (romfs / path).read_bytes()
        output = tmp_path / "romfs" / path
        actual = output.read_bytes() if output.exists() else original
        if not enabled:
            assert actual == original
        else:
            source = dictionaries.decompress(path, original) if path.endswith(".zs") else original
            written = dictionaries.decompress(path, actual) if path.endswith(".zs") else actual
            expected = (
                changes[path](source) if path in changes else next(file.content for file in built if file.path == path)
            )
            assert written == expected
