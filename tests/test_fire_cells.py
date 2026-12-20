"""Invented AINB and GameData inputs: no game resource bytes are fixtures."""

import hashlib
import itertools
import struct
import tomllib
from copy import deepcopy
from dataclasses import replace
from pathlib import Path

import pytest

from clawshot.formats import byml
from clawshot.patch import fire_cells
from clawshot.patch.gamedata import GAME_DATA_LIST
from clawshot.patch.plan import PatchError
from clawshot.save import key

EXPECTED = {
    "005": ("02", "3004", 5634724236470386190),
    "001": ("20", "7421", 3949488292768750868),
    "003": ("22", "e0c9", 1705064956286753527),
    "007": ("23", "efdf", 12567412825200613393),
    "004": ("10", "b3bc", 12945617941305968586),
    "002": ("04", "d826", 16785682308850448108),
    "008": ("05", "5b8f", 9634924691849556346),
    "009": ("11", "c20f", 10521366928524045067),
    "010": ("17", "a4ce", 14060099092170010696),
}


def game_data():
    rows = {
        "Bool": [
            {
                "Hash": byml.U32(key(f"Npc_Goron_{number}_Delete")),
                "DefaultValue": False,
                "ResetTypeValue": byml.I32(8),
                "SaveFileIndex": byml.I32(0),
            }
            for number in EXPECTED
        ],
        "BoolExp": [
            {
                "Hash": byml.U32(key("SageOfFire_IsCompleted_Exp")),
                "ResetTypeValue": byml.I32(0),
                "SaveFileIndex": byml.I32(-1),
                "Values": [[byml.U64(1), byml.U64(key("Step_SageOfFire"))], [byml.U64(2), byml.U64(key("Complete"))]],
            }
        ],
        "Enum": [
            {
                "Hash": byml.U32(key("Step_SageOfFire")),
                "DefaultValue": byml.U32(key("NotReady")),
                "ResetTypeValue": byml.I32(8),
                "SaveFileIndex": byml.I32(0),
                "RawValues": list(fire_cells.STEPS),
                "Values": [byml.U64(key(s)) for s in fire_cells.STEPS],
            }
        ],
    }
    return {"Data": rows, "MetaData": {"SyntheticSavedSize": byml.U32(128)}}


def evaluate(tree, number, rescued, step):
    """Independent postfix interpreter; also evaluates the nested native Enum expression."""
    expressions = {int(row["Hash"]): row["Values"] for row in tree["Data"]["BoolExp"]}

    def run(name):
        stack = []
        for op, *args in expressions[key(name)]:
            if op == 0:
                assert args == [key(f"Npc_Goron_{number}_Delete")]
                stack.append(rescued)
            elif op == 10:
                assert args == [key("SageOfFire_IsCompleted_Exp")]
                stack.append(run("SageOfFire_IsCompleted_Exp"))
            elif op == 1:
                assert args == [key("Step_SageOfFire")]
                stack.append(key(step))
            elif op == 2:
                stack.append(stack.pop() == args[0])
            elif op == 4:
                right, left = stack.pop(), stack.pop()
                stack.append(left or right)
            else:
                raise AssertionError((op, args))
        assert len(stack) == 1
        return stack[0]

    return run(f"Clawshot.FireCell.{number}")


def invented_module(cell):
    """A new artificial graph, with unrelated bytes and a final-cell sensor/AND sentinel."""
    raw = bytearray(0x780)
    raw[:8] = b"AIB \x08\x04\0\0"
    pool = len(raw)
    struct.pack_into("<I", raw, 0x24, pool)
    indices = []
    for word in ("HoldGameDataGetBoolSimple", "GameDataNameBool", cell.rescued):
        indices.append(len(raw) - pool)
        raw.extend(word.encode() + b"\0")
    struct.pack_into("<2I", raw, 0x74 + 0x3C * cell.node + 8, indices[0], key("HoldGameDataGetBoolSimple"))
    struct.pack_into("<IhhII", raw, cell.string_input, indices[1], -1, 0, 0x800000, indices[2])
    raw[0x350:0x370] = b"synthetic unrelated graph bytes".ljust(32, b"\0")
    # The normal Unlock source, or last Unlock -> AND.True; AND inputs -> Player.IsNotHit and rescue query.
    struct.pack_into("<hh", raw, 0x400, 4 if cell.goron == "010" else 2, 1 if cell.goron == "010" else 0)
    struct.pack_into("<4h", raw, 0x410, 3, 1, 1, 0)
    return bytes(raw)


def query(raw, cell):
    pool = struct.unpack_from("<I", raw, 0x24)[0]

    def text(index):
        return raw[pool + index : raw.index(b"\0", pool + index)].decode()

    name, digest = struct.unpack_from("<2I", raw, 0x74 + 0x3C * cell.node + 8)
    parameter, source, output, flags, default = struct.unpack_from("<IhhII", raw, cell.string_input)
    assert digest == key(text(name))
    assert (source, output, flags) == (-1, 0, 0x800000)
    return text(name), text(parameter), text(default)


def assert_only_query_changed(native, written, cell):
    restored = bytearray(written[: len(native)])
    for offset, size in ((0x74 + 0x3C * cell.node + 8, 8), (cell.string_input, 4), (cell.string_input + 12, 4)):
        restored[offset : offset + size] = native[offset : offset + size]
    assert bytes(restored) == native
    assert written[len(native) :] == (
        b"HoldGameDataGetBoolExpSimple\0GameDataNameBoolExp\0" + cell.expression.encode() + b"\0"
    )
    assert query(written, cell) == ("HoldGameDataGetBoolExpSimple", "GameDataNameBoolExp", cell.expression)


@pytest.mark.parametrize("cell", fire_cells.CELLS, ids=lambda c: c.goron)
def test_written_query_and_all_native_connections_are_preserved(cell):
    native = invented_module(cell)
    fixture = replace(cell, digest=hashlib.sha256(native).hexdigest())
    written = fire_cells.stage(fixture, native)
    assert_only_query_changed(native, written, cell)
    assert written[0x400:0x418] == native[0x400:0x418]


@pytest.mark.parametrize("number", EXPECTED)
def test_unlock_truth_table_preclear_defeat_exit_complete_and_last_player_sensor(number):
    tree = game_data()
    original = deepcopy(tree)
    fire_cells.add_expressions(tree)
    for rescued, step, player_inside in itertools.product((False, True), fire_cells.STEPS, (False, True)):
        unlock = evaluate(tree, number, rescued, step)
        if number == "010":
            unlock = unlock and not player_inside
        expected = (rescued or step == "Complete") and (number != "010" or not player_inside)
        assert unlock == expected, (number, rescued, step, player_inside)
    added = {key(f"Clawshot.FireCell.{n}") for n in EXPECTED}
    assert len([r for r in tree["Data"]["BoolExp"] if r["Hash"] in added]) == 9
    assert all(
        r["ResetTypeValue"] == 0 and r["SaveFileIndex"] == -1 for r in tree["Data"]["BoolExp"] if r["Hash"] in added
    )
    tree["Data"]["BoolExp"] = [r for r in tree["Data"]["BoolExp"] if r["Hash"] not in added]
    assert byml.same(tree, original), "No prisoner, switch, chest-open, saved-size or other row may change"


@pytest.mark.parametrize("damage", ("fingerprint", "class", "input", "wiring"))
def test_module_mismatch_is_refused(damage):
    cell = fire_cells.CELLS[0]
    raw = bytearray(invented_module(cell))
    fixture = replace(cell, digest=hashlib.sha256(raw).hexdigest())
    if damage == "fingerprint":
        raw[0x40] ^= 1
    else:
        at = {"class": 0x74 + 0x3C * cell.node + 12, "input": cell.string_input, "wiring": cell.string_input + 4}[
            damage
        ]
        raw[at] ^= 1
        fixture = replace(cell, digest=hashlib.sha256(raw).hexdigest())
    with pytest.raises(PatchError, match="Fire cells"):
        fire_cells.stage(fixture, bytes(raw))


@pytest.mark.parametrize("damage", ("rescue", "missing-rescue", "completion", "steps", "collision", "duplicate"))
def test_changed_game_data_or_second_application_is_refused(damage):
    tree = game_data()
    if damage == "rescue":
        tree["Data"]["Bool"][0]["ResetTypeValue"] = byml.I32(0)
    elif damage == "missing-rescue":
        tree["Data"]["Bool"].pop(0)
    elif damage == "completion":
        tree["Data"]["BoolExp"][0]["Values"][1][1] = byml.U64(key("DefeatBoss"))
    elif damage == "steps":
        tree["Data"]["Enum"][0]["RawValues"] = ["Ready", "Complete"]
    elif damage == "collision":
        tree["Data"]["Bool"].append({"Hash": byml.U32(key("Clawshot.FireCell.005"))})
    else:
        fire_cells.add_expressions(tree)
    with pytest.raises(PatchError, match="Fire cells"):
        fire_cells.add_expressions(tree)


def test_native_inputs_are_exactly_nine_chest_modules_in_the_nup_working_set():
    paths = {
        f"Logic/FireTemple_Level_Room_{room}_Prefab_{suffix}.logic.module.ainb" for room, suffix, _ in EXPECTED.values()
    }
    assert {(c.goron, c.room, c.suffix, c.chest_hash) for c in fire_cells.CELLS} == {
        (number, *facts) for number, facts in EXPECTED.items()
    }
    assert {c.path for c in fire_cells.CELLS} == paths
    root = Path(__file__).resolve().parents[1]
    resources = tomllib.loads((root / "src/clawshot/pack/resources.toml").read_text(encoding="utf-8"))
    assert paths <= set(resources["files"])
    assert set(fire_cells.changes()) == {GAME_DATA_LIST, *paths}


@pytest.mark.parametrize("number", EXPECTED)
def test_only_qualified_chest_modules_get_their_grown_allocation(number):
    from clawshot.formats import rstb

    room, suffix, _ = EXPECTED[number]
    path = f"Logic/FireTemple_Level_Room_{room}_Prefab_{suffix}.logic.module.ainb"
    original, expected_entry = (2501, 2968) if number == "010" else (1597, 2072)
    assert rstb.required_size(path, original + 71) == expected_entry
    assert expected_entry < 256 * 1024 * 1024


def test_unqualified_ainb_still_has_no_growth_formula():
    from clawshot.formats import rstb

    with pytest.raises(rstb.RstbError, match="no size formula"):
        rstb.required_size("Logic/Synthetic_Unqualified.logic.module.ainb", 1668)
