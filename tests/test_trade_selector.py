"""Synthetic native-shaped pouch tables; actor IDs only, no game-derived fixture."""

import hashlib
import struct
from copy import deepcopy

import pytest
from test_bffh import layout_fixture

from clawshot.formats import bffh, byml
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


@pytest.mark.parametrize("mode", ("child", "adult", "both"))
def test_enabled_families_have_unique_strip_rows_without_borrowing_native_cells(mode):
    original = table_fixture()
    output = byml.read(selector.table_transform(byml.write(original), mode=mode))
    chosen = tuple(actor for actor in selector.selected_actors(mode) if mode != "both" or actor != "Item_WeirdEgg")
    native = original["ItemArray"]
    assert output["ItemArray"][:22] == native[:22]
    assert output["ItemArray"][23] == native[23]
    assert output["ItemArray"][22] == {
        **native[22],
        "Actor": [row for row in native[22]["Actor"] if row["ActorShort"] not in chosen],
    }
    independent = output["ItemArray"][24:]
    assert [row["BtnName"] for row in independent] == list(selector.panes(mode))
    assert [row["Actor"][0]["ActorShort"] for row in independent] == list(chosen)
    rows = {row["ActorShort"]: row for row in native[22]["Actor"]}
    assert [row["Actor"] for row in independent] == [[rows[name]] for name in chosen]
    observed = [
        actor["ActorShort"] for cell in output["ItemArray"] for actor in cell["Actor"] if actor["ActorShort"] in rows
    ]
    assert sorted(observed) == sorted(rows)
    if mode == "both":
        assert [row["ActorShort"] for row in output["ItemArray"][22]["Actor"]] == ["Item_WeirdEgg"]
        assert [row["BtnName"] for row in independent] == [
            *(f"Pa_ItemIcon_{index:02d}" for index in range(25, 36)),
            "Pa_ItemIcon_37",
            "Pa_ItemIcon_38",
        ]
    assert {key: value for key, value in output.items() if key != "ItemArray"} == {
        key: value for key, value in original.items() if key != "ItemArray"
    }


@pytest.mark.parametrize("mode", ("child", "adult", "both"))
def test_every_pouch_cell_retains_an_actor_for_native_screen_initialization(mode):
    output = byml.read(selector.table_transform(byml.write(table_fixture()), mode=mode))
    for rows in output.values():
        if isinstance(rows, list):
            for row in rows:
                if "Actor" in row:
                    assert row["Actor"], (mode, row["BtnName"])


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


def test_disabled_selector_needs_no_sources_and_preserves_opaque_layout():
    raw = b"opaque disabled UI"
    assert selector.layout_transform(raw, expected_sha256="absent") is raw
    result = selector.build()
    assert result.changes == {} and result.files == ()
    assert result.member_size == result.new_member_size == 0


def test_hidden_trade_widgets_preserve_native_geometry_flags_and_bindings():
    raw, offsets, _, _ = layout_fixture("Pa_ItemIcon_23")
    source = bytearray(raw)
    struct.pack_into("<I", source, offsets[1] + 56, 0x02555313)
    raw = bytes(source)
    old = bffh.Layout(raw)
    output = selector.layout_transform(raw, expected_sha256=hashlib.sha256(raw).hexdigest(), enabled=True)
    new = bffh.Layout(output)
    # The sole native record change is its ancestor's required subtree end.
    assert output[offsets[0] : offsets[0] + 52] == raw[offsets[0] : offsets[0] + 52]
    assert new.panes[0].end == len(new.panes)
    assert output[offsets[0] + 56 : offsets[0] + 68] == raw[offsets[0] + 56 : offsets[0] + 68]
    assert output[offsets[1] : offsets[1] + 68] == raw[offsets[1] : offsets[1] + 68]
    template = old.panes[1]
    parts = new.name_map(new.root + 0xC0)
    assert [pane.name for pane in new.panes[2:]] == list(selector.PANES)
    for pane in new.panes[2:]:
        assert (pane.parent, pane.x, pane.y, pane.scale_x, pane.scale_y, pane.width, pane.height) == (
            template.parent,
            template.x,
            template.y,
            template.scale_x,
            template.scale_y,
            template.width,
            template.height,
        )
        assert new.u32(pane.offset + 56) == 0x02555312
        assert parts.names[pane.parts_index] == pane.name
        assert new.u32(parts.values[pane.parts_index] + 64) == new.panes.index(pane)


@pytest.mark.parametrize("mode", ("child", "both"))
def test_child_strip_parts_are_hidden_and_leave_native_focus_geometry_intact(mode):
    raw, _, _, _ = layout_fixture("Pa_ItemIcon_23")
    original = bffh.Layout(raw)
    output = selector.layout_transform(raw, expected_sha256=hashlib.sha256(raw).hexdigest(), enabled=True, mode=mode)
    changed = bffh.Layout(output)
    for before, after in zip(original.panes, changed.panes[: len(original.panes)], strict=True):
        assert (after.name, after.parent, after.x, after.y, after.scale_x, after.scale_y) == (
            before.name,
            before.parent,
            before.x,
            before.y,
            before.scale_x,
            before.scale_y,
        )
    added = changed.panes[len(original.panes) :]
    assert [pane.name for pane in added] == list(selector.panes(mode))
    assert all(changed.u32(pane.offset + 56) & 1 == 0 for pane in added)


def test_changed_layout_source_is_refused_before_using_opaque_offsets():
    raw, *_ = layout_fixture("Pa_ItemIcon_23")
    with pytest.raises(PatchError, match="unqualified layout input"):
        selector.layout_transform(raw, expected_sha256="different", enabled=True)
