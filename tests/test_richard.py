"""Invented GameData/Challenge trees and narrow string-input records, never native game bytes.

The binary fixture is not a complete AINB document. It proves only exact-slot rebinding and preservation;
activation of the native owner schedule and the dog's runtime behavior still require a game run.
"""

import hashlib
import struct
from copy import deepcopy
from dataclasses import replace

import pytest

from clawshot.formats import byml
from clawshot.patch import gifts, richard
from clawshot.patch.plan import PatchError
from clawshot.save import key
from clawshot.world import ADULT, CHILD, build_world
from clawshot.world.load import load_spec
from clawshot.world.rules import DAY, NIGHT


def flag(name, value=False):
    return {
        "Hash": byml.U32(key(name)),
        "DefaultValue": value,
        "ResetTypeValue": byml.I32(0),
        "SaveFileIndex": byml.I32(0),
    }


def game_data():
    return {
        "Data": {"Bool": [flag(richard.MOUNTAIN_GATE), flag("IsGet.Item_ZeldaLetter")], "S32": []},
        "MetaData": {
            "SaveDataOffsetPos": [byml.I32(64)],
            "SaveDataSize": [byml.I32(128)],
            "AllDataSaveOffset": byml.I32(192),
            "AllDataSaveSize": byml.I32(256),
        },
    }


def native_shaped_quest():
    return {
        "__RowId": richard.CHALLENGE,
        "DependFlagName": richard.MOUNTAIN_GATE,
        "Steps": [
            {"Step": "Ready", "Participants": ["RichardReadyOwnerSchedule", "RichardReadyDogSchedule"]},
            {"Step": "Step01", "Participants": ["RichardStep01OwnerSchedule", "RichardStep01DogSchedule"]},
        ],
        "Reward": "SyntheticReward",
        "Repeat": True,
    }


def module_fixture(native):
    pool = 0x80
    prefix = b"Unrelated\0"
    old = richard.MOUNTAIN_GATE.encode() + b"\0"
    data = bytearray(pool)
    data[:4] = b"TEST"
    struct.pack_into("<I", data, richard.POOL_POINTER, pool)
    references = (0x30, 0x40)[: len(native.references)]
    for offset in references:
        struct.pack_into("<I", data, offset, len(prefix))
    data.extend(prefix + old + b"NightSchedule\0RevivalAndRandomSelection\0")
    content = bytes(data)
    contract = replace(native, sha256=hashlib.sha256(content).hexdigest(), references=references)
    return contract, content, pool + len(prefix), len(old)


def read_reference(content, offset):
    pool = struct.unpack_from("<I", content, richard.POOL_POINTER)[0]
    start = pool + struct.unpack_from("<I", content, offset)[0]
    return content[start : content.index(b"\0", start)].decode()


def test_ready_flag_is_true_and_unsaved_without_changing_mountain_letter_or_per_file_layout():
    before = game_data()
    after = byml.read(richard.ready_flag(byml.write(before)))
    expected = deepcopy(before)
    expected["Data"]["Bool"].append(
        {
            "DefaultValue": True,
            "Hash": byml.U32(key(richard.READY)),
            "ResetTypeValue": byml.I32(0),
            "SaveFileIndex": byml.I32(-1),
        }
    )
    # Unsaved Bools still have an entry in AllData; no named save-file table grows.
    for name in ("AllDataSaveOffset", "AllDataSaveSize"):
        expected["MetaData"][name] = byml.I32(int(before["MetaData"][name]) + gifts.ENTRY_SIZE)
    assert byml.same(after, expected)


def test_duplicate_hash_is_rejected_in_another_typed_table():
    tree = game_data()
    tree["Data"]["S32"].append({"Hash": byml.U32(key(richard.READY)), "DefaultValue": byml.I32(0)})
    with pytest.raises(PatchError, match="duplicate or hash collision"):
        richard.ready_flag(byml.write(tree))


def test_quest_uses_its_own_true_dependency_and_retains_native_participants_steps_rewards_and_repeats():
    rows = [native_shaped_quest(), {"__RowId": "UnrelatedChallenge", "DependFlagName": richard.MOUNTAIN_GATE}]
    actual = byml.read(richard.quest_dependency(byml.write(rows)))
    expected = deepcopy(rows)
    expected[0]["DependFlagName"] = richard.READY
    assert byml.same(actual, expected)
    flags = byml.read(richard.ready_flag(byml.write(game_data())))["Data"]["Bool"]
    defaults = {int(row["Hash"]): row["DefaultValue"] for row in flags}
    assert defaults[key(actual[0]["DependFlagName"])] is True
    assert defaults[key(actual[1]["DependFlagName"])] is False


@pytest.mark.parametrize("shape", ["missing", "duplicate", "different_dependency"])
def test_changed_quest_shape_is_not_silently_unlocked(shape):
    rows = [native_shaped_quest()]
    if shape == "missing":
        rows = []
    elif shape == "duplicate":
        rows.append(deepcopy(rows[0]))
    else:
        rows[0]["DependFlagName"] = "DifferentQuest"
    with pytest.raises(PatchError, match="changed native challenge dependency"):
        richard.quest_dependency(byml.write(rows))


@pytest.mark.parametrize("native", richard.MODULES, ids=[module.path for module in richard.MODULES])
def test_all_three_population_reads_resolve_ready_not_mountain_and_other_bytes_are_untouched(native):
    contract, before, start, length = module_fixture(native)
    after = richard.population(before, module=contract)
    assert len(after) == len(before)
    assert after[:start] == before[:start]
    assert after[start + length :] == before[start + length :]
    for offset in contract.references:
        assert read_reference(before, offset) == richard.MOUNTAIN_GATE
        assert read_reference(after, offset) == richard.READY
    flags = byml.read(richard.ready_flag(byml.write(game_data())))["Data"]["Bool"]
    defaults = {int(row["Hash"]): row["DefaultValue"] for row in flags}
    assert not defaults[key(richard.MOUNTAIN_GATE)] and not defaults[key("IsGet.Item_ZeldaLetter")]
    assert all(defaults[key(read_reference(after, offset))] for offset in contract.references)


def test_changed_module_bytes_fail_with_the_observed_fingerprint():
    contract, content, _, _ = module_fixture(richard.MODULES[0])
    changed = bytes([content[0] ^ 1]) + content[1:]
    digest = hashlib.sha256(changed).hexdigest()
    with pytest.raises(PatchError, match=f"native fingerprint changed .*{digest}"):
        richard.population(changed, module=contract)


def test_a_reference_to_another_string_is_not_rebound():
    contract, content, _, _ = module_fixture(richard.MODULES[1])
    changed = bytearray(content)
    struct.pack_into("<I", changed, contract.references[1], 0)
    contract = replace(contract, sha256=hashlib.sha256(changed).hexdigest())
    with pytest.raises(PatchError, match="changed flag-name references"):
        richard.population(bytes(changed), module=contract)


def test_duplicate_string_slot_is_not_replaced_globally():
    contract, content, _, _ = module_fixture(richard.MODULES[0])
    changed = content + richard.MOUNTAIN_GATE.encode() + b"\0"
    contract = replace(contract, sha256=hashlib.sha256(changed).hexdigest())
    with pytest.raises(PatchError, match="expected one mountain-gate string slot"):
        richard.population(changed, module=contract)


@pytest.fixture(scope="module")
def world():
    # Exercise exact day/night masks rather than the default wait-until-night policy.
    return build_world(load_spec(), {"ensure_tod_access": True})


def test_richard_logic_needs_child_night_and_running_clock_but_no_letter_or_mountain_gate(world):
    rule = world.locations["Market Lost Dog"].rule
    assert rule({"Time Flows": 1}, CHILD, NIGHT)
    assert not rule({"Time Flows": 1}, CHILD, DAY)
    assert not rule({"Time Flows": 1}, ADULT, NIGHT)
    assert not rule({}, CHILD, NIGHT)
