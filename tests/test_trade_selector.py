"""Synthetic native-shaped pouch tables; actor IDs only, no game-derived fixture."""

from copy import deepcopy

import pytest

from clawshot.formats import byml
from clawshot.patch import trade_selector as selector
from clawshot.patch.plan import PatchError


def table_fixture():
    rows = [
        {"Actor": [{"ActorShort": f"SyntheticActor{i}", "IsUsableChild": True}], "BtnName": f"SyntheticPane{i}"}
        for i in range(22)
    ]
    adults = [
        {"ActorShort": actor, "PouchActorShort": f"PouchSynthetic{i}", "IsUsableAdult": True}
        for i, actor in enumerate(reversed(selector.ADULT_ACTORS))
    ]
    children = [{"ActorShort": actor, "IsUsableChild": True} for actor in sorted(selector.CHILD_ACTORS)]
    rows.extend(
        [
            {"Actor": [*adults, *children], "BtnName": "Pa_ItemIcon_23", "SpecialDeal": "SwordBigGoronChallenge"},
            {
                "Actor": [{"ActorShort": "SyntheticAmiibo", "IsUsableAdult": True, "IsUsableChild": True}],
                "BtnName": "Pa_ItemIcon_24",
            },
        ]
    )
    return {
        "ItemArray": rows,
        "EquipmentArray": [{"Sentinel": "equipment"}],
        "CollectArray": [{"Sentinel": "masks"}],
        "OtherScalar": byml.F32(3.25),
    }


def test_all_native_slots_and_masks_survive_while_every_adult_has_one_binding():
    original = table_fixture()
    data = byml.write(original)
    out = byml.read(selector.table_transform(data))
    expected_actors = {a["ActorShort"]: a for a in original["ItemArray"][22]["Actor"]}
    assert out["ItemArray"][:22] == original["ItemArray"][:22]
    assert out["ItemArray"][23] == original["ItemArray"][23]
    assert out["ItemArray"][22] == {
        **original["ItemArray"][22],
        "Actor": [a for a in original["ItemArray"][22]["Actor"] if a["ActorShort"] in selector.CHILD_ACTORS],
    }
    assert {k: v for k, v in out.items() if k != "ItemArray"} == {k: v for k, v in original.items() if k != "ItemArray"}
    rows = out["ItemArray"][24:]
    assert [row["BtnName"] for row in rows] == list(selector.PANES)
    assert [row["Actor"] for row in rows] == [[expected_actors[name]] for name in selector.ADULT_ACTORS]
    assert all("SpecialDeal" not in row and not row["Actor"][0].get("IsUsableChild", False) for row in rows)
    assert len({row["BtnName"] for row in out["ItemArray"]}) == len(out["ItemArray"])
    assert byml.read(data) == original


@pytest.mark.parametrize("damage", ["duplicate_actor", "missing_actor", "wrong_pane", "extra_cell"])
def test_an_unqualified_native_binding_fails_instead_of_hiding_a_slot(damage):
    table = deepcopy(table_fixture())
    if damage == "duplicate_actor":
        table["ItemArray"][22]["Actor"].append(deepcopy(table["ItemArray"][22]["Actor"][0]))
    elif damage == "missing_actor":
        table["ItemArray"][22]["Actor"].pop()
    elif damage == "wrong_pane":
        table["ItemArray"][23]["BtnName"] = "WrongPane"
    else:
        table["ItemArray"].append({"Actor": [], "BtnName": "Extra"})
    with pytest.raises(PatchError):
        selector.table_transform(byml.write(table))
