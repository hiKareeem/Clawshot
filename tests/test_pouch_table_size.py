"""Synthetic heap-shape and writer-error contracts for the measured pouch resource."""

import pytest

from clawshot.formats import byml, rstb
from clawshot.patch.plan import PatchError
from clawshot.patch.write import _entry_for


def test_dynamic_records_include_their_pointer_storage_and_raw_alignment():
    empty = rstb.pouch_table_size(32, {})
    assert rstb.pouch_table_size(33, {}) - empty == 32
    one = {"ItemArray": [{"Actor": [{"ActorShort": "SyntheticToken"}]}]}
    assert rstb.pouch_table_size(32, one) - empty == 264
    one["ItemArray"][0]["Actor"].append({"ActorShort": "OtherSyntheticToken"})
    assert rstb.pouch_table_size(32, one) - empty == 352
    one["ImportantDoF"] = [{"DoFType": 0, "ForcalDist": 1.0, "ForcalRange": 2.0}]
    assert rstb.pouch_table_size(32, one) - empty == 440


@pytest.mark.parametrize(
    "tree",
    [
        {"UnknownArray": []},
        {"UnknownStruct": {}},
        {"ItemArray": {}},
        {"ItemArray": [0]},
        {"ItemArray": [{"Actor": {}}]},
        {"ItemArray": [{"Actor": [{"ExtraArray": []}]}]},
        {"ItemArray": [{"Actor": [], "UnmeasuredCell": 1}]},
        {"ImportantDoF": [{"Unknown": 1.0}]},
        {"ImportantInOutPos": {"X": []}},
        {"ItemArray": [{"AssignableItemEnum": True}]},
    ],
)
def test_unmeasured_shapes_fail_before_a_writer_can_allocate_them(tree):
    with pytest.raises(rstb.RstbError, match="PouchTable"):
        rstb.pouch_table_size(32, tree)
    with pytest.raises(PatchError, match="PouchTable"):
        _entry_for(rstb.POUCH_TABLE, byml.write(tree))


def test_same_suffix_at_another_path_does_not_gain_an_unmeasured_formula():
    data = byml.write({"ItemArray": []})
    with pytest.raises(PatchError, match="no size formula"):
        _entry_for("Other/" + rstb.POUCH_TABLE, data)
