"""The Checks tab's in-logic display, age control, list controls, manual marks and side panel: the shipped tracker.js
under Node."""

import re
from collections import Counter

import pytest
from test_tracker_logic_inventory import seed, stock
from test_tracker_options import NODE, render_tracker
from test_tracker_state import parse

from clawshot.generate.names import load as location_names
from clawshot.tracker.logic import LogicWorld, SeedLogic
from clawshot.tracker.seeds import location_catalog, location_index
from clawshot.ui import obs
from clawshot.ui.server import ASSETS, STATIC
from clawshot.ui.tracker import _label_rupees
from clawshot.world import build_world, load_spec

pytestmark = pytest.mark.skipif(NODE is None, reason="Node is needed only for frontend rendering tests")


def check(check_id, collected, in_logic=None, *, marked=False, markable=None):
    entry = {"id": check_id, "label": check_id, "where": "", "kind": "chest", "dungeon": None, "collected": collected}
    if collected is None if markable is None else markable:
        entry["markable"] = True  # as tracker.state sets it: every unknown check, or a provisional "not collected"
    if in_logic is not None:
        entry["in_logic"] = dict(zip(("child", "adult", "either"), in_logic, strict=True))
    if marked:
        entry["marked"] = True
    return entry


def snapshot(*, available=True, reason=None, save_age="child", unknown_items=()):
    """Two areas: Field (child-only, adult-only, collected, marked) and Lake (one open check in logic for neither)."""
    field = [
        check("Child Chest", False, (True, False, True)),
        check("Adult Chest", None, (False, True, True)),
        check("Done Chest", True),
        check("Shop Item", None, marked=True),
    ]
    lake = [check("Far Chest", False, (False, False, False))]
    areas = [
        {"name": "Field", "collected": 1, "total": 4, "unknown": 2, "marked": 1, "checks": field},
        {"name": "Lake", "collected": 0, "total": 1, "unknown": 0, "marked": 0, "checks": lake},
    ]
    if not available:
        for area in areas:
            for entry in area["checks"]:
                entry.pop("in_logic", None)
    else:
        for area in areas:
            area["in_logic"] = {
                age: sum(bool(c.get("in_logic", {}).get(age)) for c in area["checks"])
                for age in ("child", "adult", "either")
            }
    state = {
        "seed": {"seed": 1},
        "dungeons": [],
        "items": [{"id": "hookshot", "group": "upgrades", "label": "Hookshot", "held": None, "max_tier": 2}],
        "songs": [],
        "rewards": [],
        "hearts": {},
        "tokens": None,
        "skulltula_checks": {"collected": 0, "total": 0, "unknown": 0},
        "areas": areas,
        "show_locations": False,
        "warnings": [],
        "logic": {"available": available, "reason": reason, "unknown_items": list(unknown_items), "save_age": save_age},
    }
    return {"status": "ok", "state": state, "slots": [], "selected_slot": "slot_00", "revision": 1, "warnings": []}


def tab(tmp_path, snap=None, **page):
    return render_tracker(tmp_path, snap or snapshot(), obs=False, **page)


def classes(rendered):
    return {entry["id"]: entry for entry in rendered["checks"]}


def styled(rendered, name):
    entry = classes(rendered)[name]["className"].split()
    if "tracker-check-in-logic" in entry:
        return "in"
    if "tracker-check-out-of-logic" in entry:
        return "out"
    if "tracker-check-collected" in entry:
        return "collected"
    if "tracker-check-marked" in entry:
        return "marked"
    return "plain"


# 10.2 (5.1)
def test_age_control_defaults_to_either(tmp_path):
    rendered = tab(tmp_path)
    assert (rendered["controls"]["age"]["value"], rendered["controls"]["age"]["disabled"]) == ("either", False)
    assert styled(rendered, "Child Chest") == "in" and styled(rendered, "Adult Chest") == "in"
    assert styled(rendered, "Far Chest") == "out"


# 10.3 (5.2)
def test_follow_save_uses_the_saves_age_or_either_with_a_note(tmp_path):
    follow = [{"id": "tracker-age", "value": "save", "event": "change"}]
    rendered = tab(tmp_path, snapshot(save_age="adult"), actions=follow)
    assert styled(rendered, "Child Chest") == "out" and styled(rendered, "Adult Chest") == "in"
    assert not any("Follow save" in note for note in rendered["notes"])
    unreadable = tab(tmp_path, snapshot(save_age=None), actions=follow)
    assert styled(unreadable, "Child Chest") == "in" and styled(unreadable, "Adult Chest") == "in"
    assert [note for note in unreadable["notes"] if "Follow save" in note] and len(unreadable["notes"]) == 1


# 10.4 (5.3)
def test_a_non_default_age_survives_without_browser_storage(tmp_path):
    chosen = tab(tmp_path, storage=None, actions=[{"id": "tracker-age", "value": "adult", "event": "change"}])
    restored = tab(tmp_path, preferences=chosen["saved"][-1])
    assert restored["controls"]["age"]["value"] == "adult"
    assert styled(restored, "Child Chest") == "out"
    back = tab(
        tmp_path, preferences=chosen["saved"][-1], actions=[{"id": "tracker-age", "value": "either", "event": "change"}]
    )
    assert back["saved"][-1]["age"] == "either"


# 10.5 (5.4), 11.1 (6.1), 11.2 (6.2)
@pytest.mark.parametrize(
    ("age", "child_chest", "adult_chest", "counts"),
    [("child", "in", "out", (1, 0)), ("adult", "out", "in", (1, 0)), ("either", "in", "in", (2, 0))],
)
def test_styles_and_area_counts_follow_the_age(tmp_path, age, child_chest, adult_chest, counts):
    rendered = tab(tmp_path, actions=[{"id": "tracker-age", "value": age, "event": "change"}])
    assert (styled(rendered, "Child Chest"), styled(rendered, "Adult Chest")) == (child_chest, adult_chest)
    assert styled(rendered, "Done Chest") == "collected"
    assert styled(rendered, "Shop Item") == "marked"
    heads = [head["text"] for head in rendered["areaHeads"]]
    assert [f"{n} in logic" in head for head, n in zip(heads, counts, strict=True)] == [True, True]


# 11.3 (6.3)
def test_show_only_in_logic_hides_the_rest_and_collapses_empty_areas(tmp_path):
    rendered = tab(
        tmp_path,
        actions=[
            {"id": "tracker-age", "value": "child", "event": "change"},
            {"id": "tracker-show", "value": "logic", "event": "change"},
        ],
    )
    shown = {name for name, entry in classes(rendered).items() if entry["shown"]}
    assert shown == {"Child Chest"}
    assert [head["shown"] for head in rendered["areaHeads"]] == [True, False]


# 11.4 (6.4)
def test_unavailable_logic_disables_the_controls_and_says_why(tmp_path):
    rendered = tab(tmp_path, snapshot(available=False, reason="This seed was made by clawshot 0.0.1"))
    assert rendered["controls"]["age"]["disabled"]
    assert {"value": "logic", "text": "Open and in logic", "disabled": True} in rendered["showOptions"]
    assert [note for note in rendered["notes"] if "clawshot 0.0.1" in note]
    assert {styled(rendered, name) for name in ("Child Chest", "Adult Chest", "Far Chest")} == {"plain"}
    assert not any("in logic" in head["text"] for head in rendered["areaHeads"])


# 11.5 (6.5); round 21: the unread items are named in the side panel's In logic row, not above the list.
def test_unknown_items_say_in_logic_may_be_conservative(tmp_path):
    point = [{"check": "Child Chest", "event": "pointermove"}]
    rendered = tab(tmp_path, snapshot(unknown_items=["hookshot", "Forest Temple small keys"]), actions=point)
    assert not [note for note in rendered["notes"] if "conservative" in note]
    body = rendered["details"]["body"]
    assert "May be conservative" in body and "Hookshot" in body and "Forest Temple small keys" in body
    assert "conservative" not in tab(tmp_path, actions=point)["details"]["body"]


# 11.6 (4.1, 4.2, 4.8); round 21: the row itself is the toggle, no Mark done button.
def test_clicking_a_check_the_save_cannot_read_marks_it(tmp_path):
    rendered = tab(tmp_path, actions=[{"check": "Adult Chest", "event": "click"}])
    actionable = {name for name, entry in classes(rendered).items() if not entry["disabled"]}
    assert actionable == {"Adult Chest", "Shop Item"}  # only checks the save cannot read
    assert rendered["posts"] == [{"route": "tracker-mark", "body": {"check": "Adult Chest", "marked": True}}]
    unmark = tab(tmp_path, actions=[{"check": "Shop Item", "event": "click"}])
    assert unmark["posts"] == [{"route": "tracker-mark", "body": {"check": "Shop Item", "marked": False}}]
    for read in ("Child Chest", "Done Chest", "Far Chest"):  # read by the save: clicking only selects
        assert tab(tmp_path, actions=[{"check": read, "event": "click"}])["posts"] == []


def test_a_markable_not_collected_check_has_the_toggle_and_keeps_in_logic_styling(tmp_path):
    """A provisional false read keeps the same mark toggle and finished status, with a distinct badge."""
    snap = snapshot()
    lake = snap["state"]["areas"][1]["checks"]
    lake.append(check("Maybe Gift", False, (True, True, True), markable=True))
    lake.append(check("Kept Gift", False, markable=True, marked=True))
    rendered = tab(tmp_path, snap, actions=[{"check": "Maybe Gift", "event": "click"}])
    found = classes(rendered)
    assert not found["Maybe Gift"]["disabled"] and styled(rendered, "Maybe Gift") == "in"
    assert not found["Kept Gift"]["disabled"] and styled(rendered, "Kept Gift") == "marked"
    assert "Unconfirmed" in found["Kept Gift"]["text"] and "Unconfirmed" not in found["Shop Item"]["text"]
    assert found["Far Chest"]["disabled"]  # not collected without markable: no toggle
    assert rendered["posts"] == [{"route": "tracker-mark", "body": {"check": "Maybe Gift", "marked": True}}]
    unmark = tab(tmp_path, snap, actions=[{"check": "Kept Gift", "event": "click"}])
    assert unmark["posts"] == [{"route": "tracker-mark", "body": {"check": "Kept Gift", "marked": False}}]


def test_clear_marks_asks_first(tmp_path):
    clear = [{"id": "tracker-clear-marks", "event": "click"}]
    assert tab(tmp_path, actions=clear, confirm=False)["posts"] == []
    assert tab(tmp_path, actions=clear, confirm=True)["posts"] == [
        {"route": "tracker-clear-marks", "body": {"confirmed": True}}
    ]


def test_check_names_without_spoilers_show_no_items(tmp_path):
    rendered = tab(tmp_path)
    assert all(":" not in entry["text"] for entry in rendered["checks"])


def test_obs_shows_no_checks_or_controls(tmp_path):
    rendered = render_tracker(tmp_path, snapshot(), obs=True)
    assert rendered["checks"] == [] and rendered["notes"] == []
    assert set(rendered["controls"].values()) == {None} and rendered["legend"] == [] and rendered["details"] is None


# --- Task 16: vanilla pick-ups (D19, 8.6).
VANILLA_KEY = "clawshot.tracker.vanilla"


def with_vanilla(**options):
    """The snapshot plus a vanilla row in Field (open, in logic for child) and a vanilla-only Fountain area."""
    snap = snapshot(**options)
    row = check("Letter Pickup", False, (True, False, True)) | {"vanilla": True, "item": "Rutos Letter"}
    row["item_label"] = "Ruto's Letter"
    far = check("Fountain Pickup", False, (False, False, False)) | {"vanilla": True, "item": "Silver Scale"}
    snap["state"]["vanilla_areas"] = [
        {
            "name": "Field",
            "collected": 0,
            "total": 1,
            "unknown": 0,
            "marked": 0,
            "checks": [row],
            "in_logic": {"child": 1, "adult": 0, "either": 1},
        },
        {
            "name": "Fountain",
            "collected": 0,
            "total": 1,
            "unknown": 0,
            "marked": 0,
            "checks": [far],
            "in_logic": {"child": 0, "adult": 0, "either": 0},
        },
    ]
    return snap


def test_vanilla_rows_show_in_their_area_by_default_with_a_tag(tmp_path):
    rendered = tab(tmp_path, with_vanilla())
    assert rendered["controls"]["vanilla"] == {"checked": True, "disabled": False}
    letter = classes(rendered)["Letter Pickup"]
    assert "tracker-check-vanilla" in letter["className"] and "vanilla" in letter["text"]
    assert "Ruto's Letter" in letter["text"] and styled(rendered, "Letter Pickup") == "in"
    assert styled(rendered, "Fountain Pickup") == "out"
    heads = [head["text"] for head in rendered["areaHeads"]]
    assert heads == ["2 / 5 done · 3 in logic", "0 / 1 done · 0 in logic", "0 / 1 done · 0 in logic"]


def test_the_vanilla_toggle_hides_them_and_is_remembered(tmp_path):
    hide = [{"id": "tracker-vanilla", "checked": False, "event": "change"}]
    rendered = tab(tmp_path, with_vanilla(), actions=hide)
    assert "Letter Pickup" not in classes(rendered) and len(rendered["areaHeads"]) == 2
    assert rendered["storage"] == {VANILLA_KEY: "hidden"}
    restored = tab(tmp_path, with_vanilla(), storage={VANILLA_KEY: "hidden"})
    assert restored["controls"]["vanilla"]["checked"] is False
    back = tab(
        tmp_path,
        with_vanilla(),
        storage={VANILLA_KEY: "hidden"},
        actions=[{"id": "tracker-vanilla", "checked": True, "event": "change"}],
    )
    assert back["storage"] == {} and "Letter Pickup" in classes(back)
    private = tab(tmp_path, with_vanilla(), storage=None, actions=hide)
    assert "Letter Pickup" not in classes(private)


def test_show_only_in_logic_applies_to_vanilla_rows(tmp_path):
    only = [{"id": "tracker-show", "value": "logic", "event": "change"}]
    rendered = classes(tab(tmp_path, with_vanilla(), actions=only))
    assert rendered["Letter Pickup"]["shown"] is True
    assert rendered["Fountain Pickup"]["shown"] is False


def test_vanilla_toggle_is_disabled_without_logic(tmp_path):
    rendered = tab(tmp_path, with_vanilla(available=False, reason="old seed"))
    assert rendered["controls"]["vanilla"]["disabled"] is True
    assert "Letter Pickup" not in classes(rendered)


# --- Round 21: the Checks tab's states, legend, list controls, no-save state and side panel.


def test_rows_have_no_prefix_symbols_and_the_legend_names_each_state(tmp_path):
    rendered = tab(tmp_path)
    assert not [entry["text"] for entry in rendered["checks"] if entry["text"][:1] in "?—✓☑"]
    [legend] = rendered["legend"]
    words = ("Collected", "Marked", "In logic", "Out of logic", "Needs supplies", "Supplies on hand", "Mark by hand")
    assert all(word in legend["text"] for word in words)
    assert "Skipped" not in legend["text"] and legend["shown"]  # no check offers a skip


def marked(snap, name, key="marked"):
    for area in snap["state"]["areas"]:
        for entry in area["checks"]:
            if entry["id"] == name:
                entry[key] = True
                entry.pop("in_logic", None)
    return snap


def test_open_checks_hides_finished_rows_and_all_checks_brings_back_a_misclick(tmp_path):
    rendered = tab(
        tmp_path,
        after=marked(snapshot(), "Adult Chest"),
        actions=[
            {"id": "tracker-show", "value": "open", "event": "change"},
            {"check": "Adult Chest", "event": "click"},  # marked by mistake
        ],
    )
    assert {name for name, entry in classes(rendered).items() if entry["shown"]} == {"Child Chest", "Far Chest"}
    assert rendered["saved"][-1]["show"] == "open"
    undo = tab(
        tmp_path,
        marked(snapshot(), "Adult Chest"),
        preferences=rendered["saved"][-1],
        actions=[
            {"id": "tracker-show", "value": "all", "event": "change"},
            {"check": "Adult Chest", "event": "click"},
        ],
    )
    assert classes(undo)["Adult Chest"]["shown"] and styled(undo, "Adult Chest") == "marked"
    assert undo["posts"] == [{"route": "tracker-mark", "body": {"check": "Adult Chest", "marked": False}}]
    assert undo["saved"][-1]["show"] == "all"


def test_a_check_the_save_reads_can_be_skipped_when_the_backend_offers_it(tmp_path):
    snap = snapshot()
    snap["state"]["areas"][0]["checks"][0]["skippable"] = True  # Child Chest: read by the save, not collected
    rendered = tab(tmp_path, snap, actions=[{"check": "Child Chest", "event": "click"}])
    assert rendered["posts"] == [
        {"route": "tracker-mark", "body": {"check": "Child Chest", "marked": True, "kind": "skip"}}
    ]
    assert "Skipped" in rendered["legend"][0]["text"]
    skipped = marked(snapshot(), "Child Chest", "skipped")
    undo = tab(tmp_path, skipped, actions=[{"check": "Child Chest", "event": "click"}])
    assert "tracker-check-skipped" in classes(undo)["Child Chest"]["className"]
    assert undo["posts"] == [
        {"route": "tracker-mark", "body": {"check": "Child Chest", "marked": False, "kind": "skip"}}
    ]
    assert "1 in logic" in undo["areaHeads"][0]["text"]  # a skipped check leaves the in-logic count


def test_areas_collapse_and_remember_it_and_finished_areas_can_hide(tmp_path):
    fold = tab(tmp_path, actions=[{"class": "tracker-area-head", "index": 0, "event": "click"}])
    assert [entry["shown"] for entry in fold["checks"]] == [False] * 4 + [True]
    assert fold["saved"][-1]["collapsed"] == ["Field"]
    restored = tab(tmp_path, preferences={"collapsed": ["Field", "Gone"]})
    assert [entry["shown"] for entry in restored["checks"]] == [False] * 4 + [True]
    expand = tab(tmp_path, preferences=fold["saved"][-1], actions=[{"id": "tracker-expand-all", "event": "click"}])
    assert all(entry["shown"] for entry in expand["checks"]) and expand["saved"][-1]["collapsed"] == []
    folded = tab(tmp_path, actions=[{"id": "tracker-collapse-all", "event": "click"}])
    assert folded["saved"][-1]["collapsed"] == ["Field", "Lake"]
    done = snapshot()
    done["state"]["areas"][1]["checks"][0] |= {"collected": True}
    done["state"]["areas"][1]["checks"][0].pop("in_logic")
    hidden = tab(tmp_path, done, actions=[{"id": "tracker-hide-finished", "checked": True, "event": "change"}])
    assert [head["shown"] for head in hidden["areaHeads"]] == [True, False]
    assert hidden["saved"][-1]["hide_finished"] is True


def unsaved(snap):
    snap["status"] = "waiting"
    snap["selected_slot"] = None
    snap["warnings"] = ["No save in this folder yet: save in the game to start tracking."]
    return snap


def waiting(**options):
    return unsaved(snapshot(**options))


def test_before_any_save_the_tabs_say_so_instead_of_unknown_rows(tmp_path):
    rendered = tab(
        tmp_path,
        waiting(unknown_items=["hookshot"]),
        actions=[{"check": "Adult Chest", "event": "click"}],
    )
    assert rendered["noSave"] and "No save loaded yet" in rendered["noSave"][0]
    assert rendered["cells"] == [] and rendered["counts"] == []  # no wall of unknown items
    assert "No save loaded yet" in rendered["checksStatus"][0]
    assert all(entry["disabled"] for entry in rendered["checks"]) and rendered["posts"] == []
    assert {styled(rendered, name) for name in ("Child Chest", "Adult Chest", "Far Chest")} == {"plain"}
    assert rendered["notes"] == [] and not rendered["legend"][0]["shown"]
    assert all(rendered["controls"][name]["disabled"] for name in ("age", "show", "finished", "clear"))
    assert [head["text"] for head in rendered["areaHeads"]] == ["4 checks", "1 checks"]


def test_the_side_panel_shows_the_pointed_checks_directions_save_and_logic(tmp_path):
    snap = snapshot(unknown_items=["hookshot"])
    adult = snap["state"]["areas"][0]["checks"][1]
    adult |= {"where": "Field, behind the big tree", "reason": "shop slots restock and keep no sold record"}
    adult["collectible_as"] = "both"
    idle = tab(tmp_path, snap)
    assert idle["details"]["title"] == "Checks" and idle["details"]["shown"]
    rendered = tab(tmp_path, snap, actions=[{"check": "Adult Chest", "event": "pointermove"}])
    details = rendered["details"]
    assert (details["title"], details["text"]) == ("Adult Chest", "Field, behind the big tree")
    assert "In logic as adult; child can't reach it yet" in details["body"]
    assert "May be conservative" in details["body"]
    assert "Your save can't show this check (shop slots restock and keep no sold record)" in details["body"]
    assert "Area" in details["body"] and "Field" in details["body"] and "marks it done" in details["body"]
    assert rendered["posts"] == []  # pointing only selects
    done = tab(tmp_path, snap, actions=[{"check": "Done Chest", "event": "pointermove"}])["details"]
    assert "Collected (your save)" in done["body"] and "records this chest once it is opened" in done["body"]


@pytest.mark.parametrize(
    ("region", "name", "age"),
    [
        ("Goron City", "GC Rolling Goron as Adult", "adult"),
        ("Hyrule Field", "Hyrule Field Chest (Obj_Heart_Piece)", "child"),
    ],
)
def test_collection_age_is_not_the_age_of_the_prerequisite_or_selected_view(tmp_path, region, name, age):
    spec = load_spec()
    spec["start"] = region
    world = build_world(spec, {"free_time_travel": True})
    entry = check(name, False)
    area = area_with(region, entry)
    logic = SeedLogic(LogicWorld(True, world=world))
    logic.annotate({"areas": [area]}, seed(), parse({}, stock("Armor_Child_Gauntlet_Goron")))
    assert entry["in_logic"] == {"child": age == "child", "adult": age == "adult", "either": True}
    other = "adult" if age == "child" else "child"
    rendered = tab(tmp_path, listing([area]), actions=at_age(other, {"check": name, "event": "pointermove"}))
    assert rendered["details"]["rows"]["In logic"] == f"In logic as {age}. {age.title()} only."
    assert styled(rendered, name) == "out"


@pytest.mark.parametrize("age", ["child", "adult"])
def test_blocked_age_locked_check_names_the_only_collector(tmp_path, age):
    entry = check("Ledge", False, (False, False, False)) | {"collectible_as": age}
    snap = listing([area_with("Field", entry)])
    rendered = tab(tmp_path, snap, actions=[{"check": "Ledge", "event": "pointermove"}])
    words = rendered["details"]["rows"]["In logic"]
    assert words.startswith(f"{age.title()} only. Out of logic") and "yet" not in words


def test_rows_drop_their_areas_prefix_and_the_panel_keeps_the_full_name(tmp_path):
    snap = snapshot()
    names = {
        "Lake Hylia": [
            "LH GS Bean Patch",
            "Lake Hylia: Island Chest",
            "Lake Hylia Underwater Rupee 1",
            "Zora Shop Item",
        ],
        "Land outside Ganon's Castle": ["OGC GS"],
        "Jabu-Jabu's Belly": ["Jabu Jabus Belly GS Near Boss", "KF Odd Row"],
    }
    snap["state"]["areas"] = [
        {"name": area, "checks": [check(name, False) for name in rows]} for area, rows in names.items()
    ]
    rendered = tab(tmp_path, snap, actions=[{"check": "LH GS Bean Patch", "event": "pointermove"}])
    assert [entry["text"] for entry in rendered["checks"]] == [
        "Skulltula: Bean Patch",
        "Island Chest",
        "Underwater Rupee 1",
        "Zora Shop Item",
        "Skulltula",
        "Skulltula: Near Boss",
        "KF Odd Row",  # another area's code stays
    ]
    assert rendered["details"]["title"] == "LH GS Bean Patch"


def test_every_numeric_catalog_suffix_has_a_unique_checks_label(tmp_path):
    # Exercise the real snapshot and renderer, not a second list of the groups we already know about.
    suffix = re.compile(r"\s*\(\d+\)$")
    names = {key: entry.name for key, entry in location_names().items() if suffix.search(entry.name)}
    checks = [check(key, None) | {"label": name} for key, name in names.items()]
    snap = listing([area_with("Test", *reversed(checks))])
    snap["status"] = "waiting"
    _label_rupees(snap["state"])
    rows = tab(tmp_path, snap)["checks"]
    assert names and {row["id"] for row in rows} == names.keys()
    counts = Counter(suffix.sub("", name) for name in names.values())
    seen = Counter()
    for row in rows:
        base = suffix.sub("", names[row["id"]])
        seen[base] += 1
        expected = base if counts[base] == 1 else f"{base} {seen[base]}"
        assert row["text"] == expected, row["id"]
        assert row["label"].startswith(expected + ":"), row["id"]


def test_rupee_landmarks_and_floor_suffixes_are_not_stripped(tmp_path):
    landmark = "DMC Lava Gully Green Rupee (Middle)"
    other = "Chest (2F)"
    snap = listing([area_with("Test", check(landmark, False), check(other, False))])
    _label_rupees(snap["state"])
    unchanged = tab(tmp_path, snap)
    assert [row["text"] for row in unchanged["checks"]] == [landmark, other]


def test_rupee_numbers_survive_filtering_priority_and_marks(tmp_path):
    west = "ZR Middle South Channel Green Rupee (1391937830947703725)"
    second = "ZR Middle South Channel Green Rupee (1308828964686406569)"
    east = "ZR Middle South Channel Green Rupee (9119591811446675392)"
    river = area_with(
        "Zora's River",
        check(second, None),
        check("ZR Open Grotto Chest", False),
        check(east, False, (True, True, True)) | {"skippable": True},
        check(west, True) | {"item": "Bow"},
    )
    snap = listing([river])
    _label_rupees(snap["state"])
    result = tab(tmp_path, snap, actions=[{"check": second, "event": "click"}])
    assert [row["text"] for row in result["checks"]] == [
        "Middle South Channel Green Rupee 5",
        "Open Grotto Chest",
        "Middle South Channel Green Rupee 2",
        "Middle South Channel Green Rupee 1: Bow",
    ]
    assert result["posts"] == [{"route": "tracker-mark", "body": {"check": second, "marked": True}}]
    filtered = tab(
        tmp_path,
        snap,
        actions=[
            {"id": "tracker-show", "value": "logic", "event": "change"},
            {"check": east, "event": "click"},
            {"check": east, "event": "pointermove"},
        ],
    )
    assert [row["text"] for row in filtered["checks"] if row["shown"]] == ["Middle South Channel Green Rupee 5"]
    assert filtered["details"]["title"] == "ZR Middle South Channel Green Rupee 5"
    assert filtered["posts"] == [{"route": "tracker-mark", "body": {"check": east, "marked": True, "kind": "skip"}}]


def test_all_skulltula_rows_drop_exactly_the_heading_and_keep_distinct_landmarks(tmp_path):
    snap = snapshot()
    catalog = location_catalog()
    areas = {}
    expected = {}
    for key, place in location_index().items():
        if place.type != "GS Token" or place.n64_only:
            continue
        label = catalog[key].name
        prefix = f"{place.area}: "
        assert label.startswith(prefix), key
        expected[key] = label.removeprefix(prefix)
        areas.setdefault(place.area, []).append(check(key, False) | {"label": label, "kind": "token"})
    assert len(expected) == len(set(expected.values())) == 100
    snap["state"]["areas"] = [{"name": area, "checks": rows} for area, rows in areas.items()]
    rendered = tab(tmp_path, snap, actions=[{"check": "ZR GS Ladder", "event": "pointermove"}])
    assert {row["id"]: row["text"] for row in rendered["checks"]} == expected
    assert rendered["details"]["title"] == "Zora's River: Waterfall Ivy Skulltula"


def test_obs_never_shows_warnings(tmp_path):
    snap = snapshot()
    snap["warnings"] = ["Cannot confirm this save belongs to this seed: neither adds saved flags."]
    snap["state"]["warnings"] = ["The save has none of this seed's chest records."]
    assert render_tracker(tmp_path, snap, obs=True)["warnings"] == [""]
    assert "Cannot confirm" in tab(tmp_path, snap)["warnings"][0]


def source_snapshot():
    snap = snapshot()
    # The adult has a direct route; only the child route borrows an adult-supplied resource.
    snap["state"]["areas"][0]["checks"][0]["in_logic"]["adult"] = True
    snap["state"]["areas"][0]["checks"][0]["assumed_sources"] = {
        "child": [
            {
                "item": "Deku Nut Drop",
                "sources": [
                    {
                        "region": "KF Outside Deku Tree",
                        "ages": ["adult"],
                        "rule": "can_use(Bow)",
                    }
                ],
            }
        ],
        "adult": [],
        "either": [],
    }
    return snap


def test_source_marker_follows_the_selected_age_and_names_the_derived_source_not_a_reward(tmp_path):
    actions = [
        {"id": "tracker-age", "value": "child", "event": "change"},
        {"check": "Child Chest", "event": "pointermove"},
    ]
    rendered = tab(tmp_path, source_snapshot(), actions=actions)
    row = classes(rendered)["Child Chest"]
    assert "tracker-check-needs-supplies" in row["className"] and "tracker-check-on-hand" not in row["className"]
    assert "Deku Nuts" not in row["text"]  # details, not the check's hidden reward
    body = rendered["details"]["body"]
    assert "Needs supplies" in body and "Need Deku Nuts." in body
    assert "collect in Kokiri Forest, outside the Deku Tree, as adult" in body
    assert "Not saved stock" in body and "One sufficient route" in body
    either = tab(
        tmp_path, source_snapshot(), actions=actions + [{"id": "tracker-age", "value": "either", "event": "change"}]
    )
    assert "tracker-check-needs-supplies" not in classes(either)["Child Chest"]["className"]
    assert "Needs supplies" not in either["details"]["rows"]
    assert "Needs supplies" in rendered["legend"][0]["text"]


@pytest.mark.parametrize("done", ["collected", "marked", "skipped"])
def test_finished_checks_never_show_a_stale_source_marker(tmp_path, done):
    snap = source_snapshot()
    snap["state"]["areas"][0]["checks"][0][done] = True
    rendered = tab(tmp_path, snap, preferences={"age": "child"})
    assert "tracker-check-needs-supplies" not in classes(rendered)["Child Chest"]["className"]


# --- Round 22 (tracker-2): open-first rows, area readiness and after-event notes, Darunia's empty bonus, purchases.
def area_with(name, *checks, **extra):
    return {"name": name, "checks": list(checks), **extra}


def pickup(check_id, collected, in_logic=None, **extra):
    """A vanilla row as tracker.logic sends it: read from the inventory and tagged with its usual item."""
    return check(check_id, collected, in_logic) | {"kind": "other", "vanilla": True, "item": "Heart", **extra}


def listing(areas, vanilla=(), **options):
    """The snapshot with these seed ``areas`` and ``vanilla`` areas in place of Field and Lake."""
    snap = snapshot(**options)
    snap["state"]["areas"] = list(areas)
    snap["state"]["vanilla_areas"] = list(vanilla)
    if not options.get("available", True):  # tracker.logic then adds no logic field at all
        for group in (*snap["state"]["areas"], *snap["state"]["vanilla_areas"]):
            for entry in group["checks"]:
                for key in ("in_logic", "restock", "restock_requirements", "supplies_on_hand", "assumed_sources"):
                    entry.pop(key, None)
    return snap


AGE_ORDER = ("child", "adult", "either")


def at_age(age, *more):
    return [{"id": "tracker-age", "value": age, "event": "change"}, *more]


def notes_by_area(rendered, kind):
    """Area name -> its heading's ``kind`` ("ready" or "after") note texts, for each area that shows one."""
    return {head["name"]: head[kind] for head in rendered["areaHeads"] if head[kind]}


REVIEW = {"id": "tracker-review-marks", "event": "click"}


def review_snapshot(**options):
    def gift(name, ages):
        return check(name, False, marked=True, markable=True) | {
            "basis": "track",
            "kind": "gift",
            "would_be_in_logic": dict(zip(AGE_ORDER, ages, strict=True)),
        }

    return listing(
        [
            area_with(
                "Market",
                gift("Bowling Prize", (True, False, True)),
                gift("Gallery Prize", (False, True, True)),
                gift("Locked Gift", (False, False, False)),
                check("Shop Slot", None, marked=True),
            ),
            area_with("Field", check("Open Chest", False, (True,) * 3)),
        ],
        [
            area_with(
                "Lake",
                pickup("Skipped Pickup", False, skipped=True, would_be_in_logic=dict.fromkeys(AGE_ORDER, True)),
            )
        ],
        **options,
    )


def test_review_leaves_normal_counts_and_filters_alone_and_opens_only_matches_through_folds(tmp_path):
    snap = review_snapshot()
    prefs = {"show": "logic", "hide_finished": True, "collapsed": ["Market", "Lake"]}
    normal = tab(tmp_path, snap, preferences=prefs)
    assert normal["review"] == [
        "2 checks you marked would be in logic and are not confirmed by your save.",
        "1 skipped check would be in logic.",
        "Review marks and skips",
    ]
    assert [row["id"] for row in normal["checks"] if row["shown"]] == ["Open Chest"]
    assert [head["text"] for head in normal["areaHeads"]] == [
        "4 / 4 done · 0 in logic",
        "0 / 1 done · 1 in logic",
        "1 / 1 done · 0 in logic",
    ]
    point = {"check": "Bowling Prize", "event": "focus"}
    review = tab(tmp_path, snap, preferences=prefs, actions=[REVIEW, point])
    shown = [row["id"] for row in review["checks"] if row["shown"]]
    assert shown == ["Bowling Prize", "Gallery Prize", "Skipped Pickup"]
    assert review["posts"] == review["saved"] == []
    assert [head["text"] for head in review["areaHeads"]] == [head["text"] for head in normal["areaHeads"]]
    rows = classes(review)
    words = "Marked by you. Your save does not confirm it."
    assert words in rows["Bowling Prize"]["label"] and "Unconfirmed" in rows["Bowling Prize"]["text"]
    assert "Unconfirmed" not in rows["Skipped Pickup"]["text"] and "confirm" not in rows["Shop Slot"]["label"]
    detail = review["details"]["rows"]
    assert detail["State"] == words and "Would be in logic" in detail["In logic"] and "Item" not in detail
    back = tab(
        tmp_path, snap, preferences=prefs, actions=[REVIEW, {"id": "tracker-collapse-all", "event": "click"}, REVIEW]
    )
    assert back["checks"] == normal["checks"] and back["saved"] == []


@pytest.mark.parametrize(
    ("age", "gift"), [("child", "Bowling Prize"), ("adult", "Gallery Prize"), ("save", "Gallery Prize")]
)
def test_review_tracks_age_and_vanilla_visibility_and_undo_only_changes_one_mark(tmp_path, age, gift):
    snap = review_snapshot(save_age="adult")
    prefs = {VANILLA_KEY: "hidden"}
    review = tab(tmp_path, snap, storage=prefs, actions=at_age(age, REVIEW))
    warning = "1 check you marked would be in logic and is not confirmed by your save."
    assert review["review"] == [warning, "Back to checks"]
    assert [row["id"] for row in review["checks"] if row["shown"]] == [gift]
    after = review_snapshot(save_age="adult")
    row = next(c for c in after["state"]["areas"][0]["checks"] if c["id"] == gift)
    del row["marked"]
    row["in_logic"] = row.pop("would_be_in_logic")
    actions = at_age(age, REVIEW, {"check": gift, "event": "click"})
    undo = tab(tmp_path, snap, storage=prefs, actions=actions, after=after)
    assert undo["posts"] == [{"route": "tracker-mark", "body": {"check": gift, "marked": False}}]
    assert undo["review"] == [] and classes(undo)["Open Chest"]["shown"] and styled(undo, gift) == "in"


def test_skips_alone_are_informational_and_unavailable_logic_never_claims_a_route(tmp_path):
    snap = review_snapshot()
    snap["state"]["areas"] = []
    info = tab(tmp_path, snap, actions=[REVIEW])
    assert info["review"] == ["1 skipped check would be in logic.", "Back to checks"]
    assert classes(info)["Skipped Pickup"]["shown"]
    for data in (snapshot(), unsaved(review_snapshot()), review_snapshot(available=False, reason="old seed")):
        assert tab(tmp_path, data)["review"] == []
    assert render_tracker(tmp_path, review_snapshot(), obs=True)["review"] == []


def ordering():
    return listing(
        [
            area_with(
                "Field",
                check("Got Chest", True),
                check("Adult Chest", False, (False, True, True)),
                check("Mine", None, marked=True),
                check("Child Chest", False, (True, False, True)),
                check("Skipped Chest", False) | {"skipped": True},
                check("Far Chest", False, (False, False, False)),
                check("Odd Row", False),  # no logic data: open, not in logic
                check("Both Gift", None, (True, True, True)),  # the save can't show it: open, in logic
            ),
            area_with("Lake", check("Lake Got", True), check("Lake Chest", False, (True, True, True))),
        ],
        [area_with("Field", pickup("Letter Pickup", False, (True, False, True)))],
    )


@pytest.mark.parametrize(
    ("age", "field_open"),
    [
        ("child", ["Child Chest", "Both Gift", "Letter Pickup", "Adult Chest", "Far Chest", "Odd Row"]),
        ("adult", ["Adult Chest", "Both Gift", "Child Chest", "Far Chest", "Odd Row", "Letter Pickup"]),
        ("either", ["Adult Chest", "Child Chest", "Both Gift", "Letter Pickup", "Far Chest", "Odd Row"]),
    ],
)
def test_each_area_lists_open_in_logic_rows_then_other_open_rows_then_finished_ones(tmp_path, age, field_open):
    """Per area and stable: the seed's order holds within each group, vanilla rows included; areas keep theirs."""
    rendered = tab(tmp_path, ordering(), actions=at_age(age))
    finished = ["Got Chest", "Mine", "Skipped Chest"]
    assert [row["id"] for row in rendered["checks"]] == [*field_open, *finished, "Lake Chest", "Lake Got"]


def test_before_any_save_rows_keep_the_seeds_order(tmp_path):
    rendered = tab(tmp_path, unsaved(ordering()))
    assert [row["id"] for row in rendered["checks"]] == [
        *("Got Chest", "Adult Chest", "Mine", "Child Chest", "Skipped Chest", "Far Chest", "Odd Row", "Both Gift"),
        *("Lake Got", "Lake Chest"),
    ]


def readiness(**options):
    return listing(
        [
            area_with("Forest", check("Kid Chest", False, (True, False, True)), check("Forest Got", True)),
            area_with("Peak", check("Grown Chest", False, (False, True, True)), check("Peak Mark", None, marked=True)),
            area_with("River", check("Trip Chest", False, (False, False, True))),
            area_with("Lake", check("Lake Chest", False, (True, True, True)), check("Lake Far", False, (False,) * 3)),
            area_with("Shrine", check("Shrine Chest", False, (True, True, True)), check("Shrine Odd", False)),
            area_with("Done", check("Done Got", True), check("Done Skip", False) | {"skipped": True}),
        ],
        **options,
    )


@pytest.mark.parametrize(
    ("age", "ready"),
    [("child", ["Forest"]), ("adult", ["Peak"]), ("either", ["Forest", "Peak", "River"]), ("save", ["Peak"])],
)
def test_an_area_whose_every_remaining_check_is_in_logic_for_the_age_says_so(tmp_path, age, ready):
    """Finished rows leave the area; a remaining row out of logic or without logic data, or none remaining (Done),
    keeps the note off."""
    rendered = tab(tmp_path, readiness(save_age="adult"), actions=at_age(age))
    assert notes_by_area(rendered, "ready") == dict.fromkeys(ready, ["All in logic"])


def test_vanilla_rows_count_toward_an_areas_readiness(tmp_path):
    snap = listing(
        [
            area_with("Field", check("Field Got", True)),
            area_with("Lake", check("Lake Chest", False, (True, True, True))),
        ],
        [
            area_with("Field", pickup("Field Pickup", False, (True, False, True))),
            area_with("Lake", pickup("Lake Pickup", False, (False, False, False))),
            area_with("Fountain", pickup("Fountain Pickup", None, (True, True, True))),
        ],
    )
    ready = {age: list(notes_by_area(tab(tmp_path, snap, actions=at_age(age)), "ready")) for age in AGE_ORDER}
    assert ready == {"child": ["Field", "Fountain"], "adult": ["Fountain"], "either": ["Field", "Fountain"]}


def test_readiness_judges_the_whole_area_not_the_rows_a_filter_or_fold_leaves_shown(tmp_path):
    expected = dict.fromkeys(["Forest", "Peak", "River"], ["All in logic"])
    shows = {
        show: tab(tmp_path, readiness(), actions=[{"id": "tracker-show", "value": show, "event": "change"}])
        for show in ("open", "logic")
    }
    assert {show: notes_by_area(rendered, "ready") for show, rendered in shows.items()} == {
        "open": expected,
        "logic": expected,
    }
    shown = {name for name, row in classes(shows["logic"]).items() if row["shown"]}
    assert {"Lake Chest", "Shrine Chest"} <= shown and not {"Lake Far", "Shrine Odd"} & shown
    folded = tab(tmp_path, readiness(), preferences={"collapsed": ["Forest"]})
    assert notes_by_area(folded, "ready") == expected and not classes(folded)["Kid Chest"]["shown"]


GOHMA, GUARD = "Defeat Queen Gohma", "Show Zelda's Letter to the Kakariko guard"


def gated(**options):
    """Areas closed until a saved event; per age, tracker.logic names the undone events that would open a check."""
    return listing(
        [
            area_with(
                "Forest",
                check("Forest Far", False, (False, False, False)),
                check("Forest Got", True),
                after_events={"child": [GOHMA], "adult": [], "either": [GOHMA]},
            ),
            area_with(
                "Kakariko",
                check("Kak Grown", False, (False, True, True)),
                after_events={"child": [GUARD], "adult": [], "either": []},
            ),
            area_with(
                "Lake",
                check("Lake Far", False, (False, False, False)),
                after_events={"child": [GOHMA], "adult": [], "either": [GOHMA]},
            ),
            area_with("Field", check("Field Chest", False, (True, True, True))),
        ],
        [
            area_with(
                "Forest",
                pickup("Forest Pickup", False, (False, False, False)),
                after_events={"child": [GOHMA, GUARD], "adult": [], "either": []},
            ),
            area_with("Lake", pickup("Lake Pickup", False, (True, False, True))),  # in logic: Lake needs no event
            area_with(
                "Market",
                pickup("Market Pickup", False, (False, False, False)),
                after_events={"child": [GUARD], "adult": [], "either": [GUARD]},
            ),
        ],
        **options,
    )


def test_an_area_with_nothing_in_logic_names_the_saved_event_that_would_open_it(tmp_path):
    renders = {age: tab(tmp_path, gated(), actions=at_age(age)) for age in AGE_ORDER}
    after = {age: notes_by_area(rendered, "after") for age, rendered in renders.items()}
    [forest] = after["child"].pop("Forest")  # seed and vanilla rows' events, each named once
    assert forest.startswith("After: ") and forest.count(GOHMA) == 1 and GUARD in forest
    assert after == {
        "child": {"Kakariko": ["After: " + GUARD], "Market": ["After: " + GUARD]},
        "adult": {},
        "either": {"Forest": ["After: " + GOHMA], "Market": ["After: " + GUARD]},
    }
    assert notes_by_area(renders["child"], "ready") == {"Field": ["All in logic"]}  # never both on one area


def test_without_a_save_or_logic_no_area_says_ready_or_after(tmp_path):
    child = {"age": "child"}
    shown = tab(tmp_path, gated(), preferences=child)
    assert notes_by_area(shown, "ready") and notes_by_area(shown, "after")
    for snap in (unsaved(gated()), gated(available=False, reason="old seed")):
        rendered = tab(tmp_path, snap, preferences=child)
        assert (notes_by_area(rendered, "ready"), notes_by_area(rendered, "after")) == ({}, {})


def goron_city(*, empty=True):
    """Goron City with Darunia's vanilla bonus: empty while the save owns the child's Bracelet (as tracker.logic sends
    it), else an open vanilla row in logic for the child."""
    bonus = {"item": "Goron Bracelet", "item_label": "Goron's Bracelet", "kind": "gift"}
    if empty:
        darunia = pickup("GC Darunias Joy", True, basis="empty_bonus", empty=True, **bonus)
    else:
        darunia = pickup("GC Darunias Joy", False, (True, False, True), basis="inventory", **bonus)
    return listing(
        [area_with("Goron City", check("GC Pot", None, (True, True, True)), check("GC Maze", False, (True,) * 3))],
        [area_with("Goron City", darunia, pickup("GC Rock Pickup", False, (True, True, True)))],
    )


def test_darunias_empty_vanilla_bonus_is_its_own_inferred_state_not_a_collected_check(tmp_path):
    child = {"age": "child"}
    rendered = tab(tmp_path, goron_city(), preferences=child, actions=[{"check": "GC Darunias Joy", "event": "click"}])
    row = classes(rendered)["GC Darunias Joy"]
    assert "tracker-check-empty" in row["className"] and "tracker-check-collected" not in row["className"]
    assert row["disabled"] and rendered["posts"] == rendered["saved"] == []  # no action, nothing kept
    details = rendered["details"]
    assert details["rows"]["State"] == "Empty vanilla bonus" and "Click" not in details["rows"]
    assert "Collected" not in details["body"]
    assert "Inferred" in details["rows"]["Save"] and "not a permanent mark" in details["rows"]["Save"]
    assert details["rows"]["Kind"] == "Gift"
    assert "Empty bonus" in rendered["legend"][0]["text"]
    # Finished: after the open rows, off the remaining count, hidden by Open checks.
    assert [entry["id"] for entry in rendered["checks"]] == ["GC Pot", "GC Maze", "GC Rock Pickup", "GC Darunias Joy"]
    assert rendered["areaHeads"][0]["text"] == "1 / 4 done · 3 in logic"
    assert notes_by_area(rendered, "ready") == {"Goron City": ["All in logic"]}
    show_open = [{"id": "tracker-show", "value": "open", "event": "change"}]
    open_only = tab(tmp_path, goron_city(), preferences=child, actions=show_open)
    assert not classes(open_only)["GC Darunias Joy"]["shown"]
    # Reversible: the next snapshot without the Bracelet (here, the answer to a mark) shows the bonus open again.
    unread = tab(
        tmp_path,
        goron_city(),
        after=marked(goron_city(empty=False), "GC Pot"),
        preferences=child,
        actions=[{"check": "GC Pot", "event": "click"}],
    )
    assert unread["posts"] == [{"route": "tracker-mark", "body": {"check": "GC Pot", "marked": True}}]
    assert styled(unread, "GC Darunias Joy") == "in"
    assert "tracker-check-empty" not in classes(unread)["GC Darunias Joy"]["className"]
    assert "Empty bonus" not in unread["legend"][0]["text"]


@pytest.mark.parametrize("budget", ["saved rupees", "wallet capacity"])
@pytest.mark.parametrize("rule", ["True", "is_child"])
def test_a_purchase_source_names_the_shop_price_and_budget_and_no_reward(tmp_path, budget, rule):
    snap = snapshot()
    purchase = {"location": "KF Shop Item 7", "shop": "KF Shop", "price": 40, "budget": budget}
    source = {"region": "KF Kokiri Shop", "ages": ["child"], "rule": rule, "purchase": purchase}
    needs = [{"item": "Buy Deku Shield", "sources": [source]}]
    snap["state"]["areas"][0]["checks"][0]["assumed_sources"] = {"child": needs, "adult": [], "either": needs}
    rendered = tab(
        tmp_path, snap, preferences={"age": "child"}, actions=[{"check": "Child Chest", "event": "pointermove"}]
    )
    row = classes(rendered)["Child Chest"]
    assert "tracker-check-needs-supplies" in row["className"] and row["text"] == "Child Chest"
    rows = rendered["details"]["rows"]
    words = rows["Needs supplies"]
    assert "the Kokiri Shop" in words and "40 rupees" in words and budget in words and "Deku Babas" not in words
    assert ", as child" in words and "(True)" not in words and "is_child" not in words
    assert not {"Item", "Usual item"} & set(rows)  # the check's own reward stays hidden


def test_held_bracelet_adjustment_explains_the_seed_difference_only_for_the_affected_age(tmp_path):
    snap = snapshot()
    child = snap["state"]["areas"][0]["checks"][0]
    child["in_logic"] = {"child": True, "adult": True, "either": True}
    child["tracker_adjustments"] = {"child": ["Goron Bracelet"], "adult": [], "either": []}
    point = {"check": "Child Chest", "event": "pointermove"}
    shown = tab(tmp_path, snap, preferences={"age": "child"}, actions=[point])
    diamonds = {"tracker-check-needs-supplies", "tracker-check-on-hand"}
    assert not diamonds & set(classes(shown)["Child Chest"]["className"].split())
    words = shown["details"]["rows"]["Tracker adjustment"]
    assert "your save holds" in words.lower() and "wherever you found it" in words
    assert "seed's own logic" in words and "Darunia's gift" in words and "early chest copy" in words
    assert not {"Item", "Usual item"} & set(shown["details"]["rows"])
    for age in ("adult", "either"):
        other = tab(tmp_path, snap, preferences={"age": age}, actions=[point])
        assert "Tracker adjustment" not in other["details"]["rows"]
    child["collected"] = True
    done = tab(tmp_path, snap, preferences={"age": "child"}, actions=[point])
    assert "Tracker adjustment" not in done["details"]["rows"]


# --- Round 27 (cs27b): one amber diamond family beside the in-logic ring. In logic is a route the save can take now or
# once supplies are fetched. A hollow diamond ("Needs supplies") marks a route that must fetch some
# first: a Deku Stick, Deku Nut or rupee shortfall (``restock``) or a source the logic assumes (``assumed_sources``).
# A filled one ("Supplies on hand") marks a route using consumables the save holds enough of.
STICKS = {
    "item": "Deku Sticks",
    "held": 0,
    "required": 1,
    "sources": [{"region": "KF Outside Deku Tree", "ages": ["child"], "rule": "can_use(Kokiri_Sword)"}],
}
RUPEES = {
    "item": "Rupees",
    "held": 15,
    "required": 40,
    "sources": [],
    "note": "Earn rupees; the tracker has no modelled source.",
}
NUTS_HELD = {"item": "Deku Nuts", "held": 3, "required": 1, "sources": []}


def supplied(check_id, in_logic, *, short=(), needs=(), on_hand=()):
    """An open check as tracker.logic sends it: ``in_logic`` per age, ``restock`` true with ``needs`` for the ``short``
    ages, and the ``on_hand`` supplies its route uses for every age in logic (short ones included)."""
    entry = check(check_id, False, in_logic)
    entry["restock"] = {age: age in short for age in AGE_ORDER}
    entry["restock_requirements"] = {age: list(needs) for age in short}
    if on_hand:
        entry["supplies_on_hand"] = {age: list(on_hand) for age, now in zip(AGE_ORDER, in_logic, strict=True) if now}
    return entry


def mixed():
    """Child must restock Deku Sticks; adult's route uses Deku Nuts the save holds; either age follows the adult."""
    far = check("Far Chest", False, (False,) * 3) | {"restock": dict.fromkeys(AGE_ORDER, False)}
    stick = supplied("Stick Chest", (True,) * 3, short=("child",), needs=[STICKS], on_hand=[NUTS_HELD])
    return listing([area_with("Field", stick, far)])


@pytest.mark.parametrize(
    ("age", "diamond", "state", "counted"),
    [
        ("child", "needs-supplies", "Open, in logic; needs supplies", "(Deku Sticks 0/1)"),
        ("adult", "on-hand", "Open, in logic; supplies on hand", "(Deku Nuts 3/1)"),
        ("either", "on-hand", "Open, in logic; supplies on hand", "(Deku Nuts 3/1)"),
    ],
)
def test_the_diamond_follows_the_age_and_a_missing_supply_outranks_one_on_hand(tmp_path, age, diamond, state, counted):
    rendered = tab(tmp_path, mixed(), actions=at_age(age, {"check": "Stick Chest", "event": "pointermove"}))
    row = classes(rendered)["Stick Chest"]
    assert styled(rendered, "Stick Chest") == "in" and row["text"] == "Stick Chest"  # the ring stays; no reward
    assert row["markers"] == [
        "tracker-state tracker-state-in-logic",
        f"tracker-state tracker-state-{diamond} tracker-diamond",
    ]
    assert row["label"] == f"Stick Chest: {state} {counted}"
    rows = rendered["details"]["rows"]
    assert rows["State"] == state
    assert rows["In logic"] == "In logic for child and adult. As child it needs supplies first."
    assert ("Needs supplies" in rows, "Supplies on hand" in rows) == (diamond == "needs-supplies", diamond == "on-hand")
    if diamond == "on-hand":
        assert rows["Supplies on hand"].startswith("Deku Nuts: you hold 3, the route needs 1\n")
        assert "short" not in rows["Supplies on hand"] and "Using it up closes this route" in rows["Supplies on hand"]
    assert classes(rendered)["Far Chest"]["markers"] == ["tracker-state tracker-state-out-of-logic"]


def test_needs_supplies_names_each_shortfall_its_restock_source_and_any_assumed_source(tmp_path):
    noted = STICKS | {"note": "A synthetic caveat."}
    entry = supplied("Stick Chest", (True, False, True), short=("child",), needs=[noted, RUPEES])
    nut_source = {"region": "KF Outside Deku Tree", "ages": ["adult"], "rule": "True"}
    entry["assumed_sources"] = {"child": [{"item": "Deku Nut Drop", "sources": [nut_source]}]}
    point = [{"check": "Stick Chest", "event": "pointermove"}]
    rendered = tab(tmp_path, listing([area_with("Field", entry)]), preferences={"age": "child"}, actions=point)
    rows = rendered["details"]["rows"]
    words = rows["Needs supplies"]
    sticks = (
        "Deku Sticks: you hold 0, the route needs 1 (1 short): "
        "collect in Kokiri Forest, outside the Deku Tree, as child"
    )
    rupees = "Rupees: you hold 15, the route needs 40 (25 short)"
    assert sticks in words and "\nA synthetic caveat.\n" in words and rupees in words
    assert "Earn rupees; the tracker has no modelled source." in words
    assert "a restock counts once your save shows it" in words
    assert "Need Deku Nuts.\nSupply: collect in Kokiri Forest, outside the Deku Tree, as adult." in words
    assert "Not saved stock" in words
    assert not {"Supplies on hand", "Item", "Usual item"} & set(rows)  # no reward shown


def test_a_bean_spot_names_the_one_bean_it_needs_the_sellers_next_price_and_any_rupee_shortfall(tmp_path):
    seller = {"location": "ZR Magic Bean Salesman", "shop": "Magic Bean seller", "price": 60, "budget": "saved rupees"}
    stall = [{"region": "ZR Front", "ages": ["child"], "rule": "is_child", "purchase": seller}]
    beans = {"item": "Magic Beans", "held": 0, "required": 1, "sources": stall}
    cash = {
        "item": "Rupees",
        "held": 15,
        "required": 60,
        "sources": [],
        "note": "Earn rupees; the tracker has no modelled source.",
    }
    entry = supplied("Bean Spot Chest", (True, False, True), short=("child", "either"), needs=[beans, cash])
    point = [{"check": "Bean Spot Chest", "event": "pointermove"}]
    rendered = tab(tmp_path, listing([area_with("River", entry)]), preferences={"age": "child"}, actions=point)
    words = rendered["details"]["rows"]["Needs supplies"]
    stall_words = "buy at the Magic Bean seller at Zora's River · 60 rupees (saved rupees), as child"
    assert "Magic Beans: you hold 0, the route needs 1 (1 short): " + stall_words in words
    assert "Rupees: you hold 15, the route needs 60 (45 short)" in words
    assert "Earn rupees; the tracker has no modelled source." in words
    assert classes(rendered)["Bean Spot Chest"]["label"].endswith("; needs supplies (Magic Beans 0/1, Rupees 15/60)")


def test_hollow_rows_sort_after_ready_ones_but_count_in_logic_and_the_heading_counts_them(tmp_path):
    bugs = [{"item": "Bugs", "sources": [{"region": "Field", "ages": ["child"], "rule": "True"}]}]
    legacy = check("Bug Chest", False, (True,) * 3) | {"assumed_sources": dict.fromkeys(AGE_ORDER, bugs)}
    field = area_with(
        "Field",
        check("Got Chest", True),
        check("Far Chest", False, (False,) * 3),
        supplied("Stick Chest", (True,) * 3, short=AGE_ORDER, needs=[STICKS]),
        legacy,  # a source the logic assumes, even where it could be derived now: hollow too
        supplied("Nut Chest", (True,) * 3, on_hand=[NUTS_HELD]),
        check("Plain Chest", False, (True,) * 3),
    )
    snap = listing([field, area_with("Lake", supplied("Lake Chest", (True,) * 3, short=AGE_ORDER, needs=[RUPEES]))])
    rendered = tab(tmp_path, snap)
    assert [row["id"] for row in rendered["checks"]] == [
        *("Nut Chest", "Plain Chest", "Stick Chest", "Bug Chest", "Far Chest", "Got Chest"),
        "Lake Chest",
    ]
    assert {head["name"]: head["text"] for head in rendered["areaHeads"]} == {
        "Field": "1 / 6 done · 4 in logic · 2 need supplies",
        "Lake": "0 / 1 done · 1 in logic · 1 needs supplies",
    }
    # All in logic counts hollow rows, as the details say: it is not a claim that every supply is on hand.
    assert notes_by_area(rendered, "ready") == {"Lake": ["All in logic"]}
    lake = tab(tmp_path, snap, actions=[{"check": "Lake Chest", "event": "pointermove"}])["details"]["rows"]
    assert lake["In logic"].endswith("As child and adult it needs supplies first.") and "Needs supplies" in lake
    only = tab(tmp_path, snap, actions=[{"id": "tracker-show", "value": "logic", "event": "change"}])
    shown = {name for name, row in classes(only).items() if row["shown"]}
    assert shown == {"Nut Chest", "Plain Chest", "Stick Chest", "Bug Chest", "Lake Chest"}


@pytest.mark.parametrize("done", ["collected", "marked", "skipped"])
def test_finished_checks_never_show_a_stale_supply_diamond(tmp_path, done):
    stale = supplied("Stick Chest", (True,) * 3, short=AGE_ORDER, needs=[STICKS], on_hand=[NUTS_HELD]) | {done: True}
    snap = listing([area_with("Field", stale, check("Plain Chest", False, (True,) * 3))])
    rendered = tab(tmp_path, snap, actions=[{"check": "Stick Chest", "event": "pointermove"}])
    assert classes(rendered)["Stick Chest"]["markers"] == [f"tracker-state tracker-state-{done}"]
    assert not {"Needs supplies", "Supplies on hand"} & set(rendered["details"]["rows"])
    assert rendered["areaHeads"][0]["text"] == "1 / 2 done · 1 in logic"


def test_a_shop_check_short_of_rupees_keeps_its_hand_mark_square_and_a_hollow_diamond(tmp_path):
    shelf = supplied("Shop Shelf", (True,) * 3, short=AGE_ORDER, needs=[RUPEES])
    shelf |= {"collected": None, "markable": True, "kind": "shop"}
    rendered = tab(tmp_path, listing([area_with("Market", shelf)]), actions=[{"check": "Shop Shelf", "event": "click"}])
    row = classes(rendered)["Shop Shelf"]
    assert "tracker-check-manual" in row["className"] and not row["disabled"]
    assert row["markers"] == [
        "tracker-state tracker-state-in-logic",
        "tracker-state tracker-state-needs-supplies tracker-diamond",  # the diamond is never squared off
    ]
    assert rendered["posts"] == [{"route": "tracker-mark", "body": {"check": "Shop Shelf", "marked": True}}]
    assert rendered["details"]["rows"]["State"] == "Open, in logic; needs supplies; your save can't show it"


def test_held_bracelet_note_can_explain_a_route_that_also_needs_supplies(tmp_path):
    entry = supplied("Lift Chest", (True, False, True), short=("child", "either"), needs=[STICKS])
    entry["tracker_adjustments"] = {"child": ["Goron Bracelet"], "either": ["Goron Bracelet"]}
    snap = listing([area_with("Goron City", entry)])
    point = [{"check": "Lift Chest", "event": "pointermove"}]
    child = tab(tmp_path, snap, preferences={"age": "child"}, actions=point)["details"]["rows"]
    assert {"Tracker adjustment", "Needs supplies"} <= set(child)
    assert "Bracelet" not in child["Needs supplies"]  # held stock is never a supply still to fetch
    adult = tab(tmp_path, snap, preferences={"age": "adult"}, actions=point)["details"]["rows"]
    assert not {"Tracker adjustment", "Needs supplies"} & set(adult)


def test_supply_data_changes_nothing_without_a_save_or_logic_and_never_reaches_obs(tmp_path):
    def snap(**options):
        stick = supplied("Stick Chest", (True,) * 3, short=AGE_ORDER, needs=[STICKS])
        nut = supplied("Nut Chest", (True,) * 3, on_hand=[NUTS_HELD])
        return listing([area_with("Field", stick, nut)], **options)

    for rendered in (tab(tmp_path, unsaved(snap())), tab(tmp_path, snap(available=False, reason="old seed"))):
        assert [len(row["markers"]) for row in rendered["checks"]] == [1, 1]  # no diamond
        assert not any("supplies" in head["text"] for head in rendered["areaHeads"])
    unread = tab(tmp_path, snap(unknown_items=["hookshot"]), actions=[{"check": "Stick Chest", "event": "pointermove"}])
    words = unread["details"]["rows"]["In logic"]
    assert "it needs supplies first" in words and "May be conservative: the save could not read Hookshot" in words
    obs = render_tracker(tmp_path, snap(), obs=True)
    assert obs["checks"] == [] and obs["legend"] == [] and obs["details"] is None


# --- Round 27 (cs27b, tracker-silver): an in-logic check can ride on silver-rupee puzzles the save shows unsolved.
# The side panel's After row names them for the selected age; nothing else changes: no new glyph, no collected or
# empty claim, and finished, out-of-logic, no-save or unavailable rows stay silent.
SCYTHE = "the silver rupees in the Ice Cavern's scythe room"
BLOCKS = "the silver rupees in the Ice Cavern's push-block room"
PUZZLES = {"child": [SCYTHE, BLOCKS], "adult": [SCYTHE], "either": [BLOCKS]}
AFTER = ". Reachable puzzles, not recorded as solved."
LESSON = "Meet Zelda and finish Impa's lesson"


def ice(**options):
    """One open Ice Cavern chest, in logic for every age, with the unsolved puzzle phrases tracker.logic sends."""
    return listing(
        [area_with("Ice Cavern", check("Ice Chest", False, (True,) * 3) | {"after_puzzles": PUZZLES})], **options
    )


def solved_ice(**options):
    """The same save a stage later: the puzzles read solved, so tracker.logic sends no after_puzzles at all."""
    return listing([area_with("Ice Cavern", check("Ice Chest", False, (True,) * 3))], **options)


@pytest.mark.parametrize(
    ("age", "phrases"),
    [("child", SCYTHE + " and " + BLOCKS), ("adult", SCYTHE), ("either", BLOCKS)],
)
def test_an_in_logic_check_says_which_reachable_silver_puzzles_it_comes_after(tmp_path, age, phrases):
    rendered = tab(tmp_path, ice(), actions=at_age(age, {"check": "Ice Chest", "event": "pointermove"}))
    assert rendered["details"]["rows"]["After"] == phrases + AFTER
    assert rendered["details"]["rows"]["State"] == "Open, in logic"


@pytest.mark.parametrize("uncertain", [False, True])
def test_first_step_follows_age_counts_filters_and_details(tmp_path, uncertain):
    first = {
        "age": "adult",
        "for": "child",
        "step": "Open the shortcut",
        "unknown": uncertain,
        "blocked": not uncertain,
    }
    entry = check("City", False, (uncertain, True, True)) | {
        "after_steps": {"child": [first], "either": [first]},
        "collectible_as": "both",
    }
    snap = listing([area_with("Mountain", entry)], save_age="child")

    def show(age, mode):
        actions = at_age(age, {"id": "tracker-show", "value": mode, "event": "change"})
        if mode != "logic":
            actions.append({"check": "City", "event": "pointermove"})
        return tab(tmp_path, snap, actions=actions)

    either = show("either", "logic")
    assert classes(either)["City"]["text"] == "City"
    assert "One route to collect it as child" in show("either", "open")["details"]["rows"]["Age route"]
    assert "Age route" not in show("adult", "all")["details"]["rows"]
    for age in ("save", "child"):
        assert classes(show(age, "logic"))["City"]["shown"] is uncertain
        for mode in ("open", "all"):
            page = show(age, mode)
            city = classes(page)["City"]
            assert city["shown"] and city["text"] == "City"
            assert ("Your save can't tell" in city["title"]) is uncertain
            assert f"{int(uncertain)} in logic" in page["areaHeads"][0]["text"]
            text = page["details"]["rows"]["Age route"]
            assert "First, as adult: open the shortcut" in text
            assert ("save can't tell" in text) is uncertain


@pytest.mark.parametrize(
    "plot",
    ["by the warp pad in Death Mountain Crater", "in the Lost Woods past Mido"],
)
def test_bean_routes_use_player_landmarks_and_make_unread_planting_conditional(tmp_path, plot):
    plant = "Plant a Magic Bean " + plot
    first = {"age": "child", "for": "adult", "step": plant, "unknown": False, "blocked": True}
    row = check("Platform", False, (False, False, True)) | {"after_steps": {"adult": [first], "either": [first]}}
    snap = listing([area_with("Mountain", row)])
    actions = at_age("either", {"check": "Platform", "event": "pointermove"})
    before = tab(tmp_path, snap, actions=actions)
    action = f"First, as child: plant a Magic Bean {plot}."
    assert classes(before)["Platform"]["text"] == "Platform" + action
    assert before["details"]["rows"]["Age route"] == "One route to collect it as adult — " + action
    first.update(unknown=True, blocked=False, condition=plant, step="Buy a Magic Bean at Zora's River")
    row["in_logic"]["adult"] = True
    row["reachable_now"] = {"adult": True, "either": False}
    row["restock"] = {"either": True}
    unread = tab(tmp_path, snap, actions=actions)
    details = unread["details"]["rows"]
    assert details["Age route"] == (
        f"One route to collect it as adult — Your save can't tell whether this is done: {plant}. "
        "If needed: First, as child: buy a Magic Bean at Zora's River."
    )
    assert "Needs supplies" not in details and details["State"] == "Open, in logic"
    assert "Your save can't tell" in classes(unread)["Platform"]["text"]
    for age in ("adult", "save"):
        snap["state"]["logic"]["save_age"] = "adult"
        view = tab(tmp_path, snap, actions=at_age(age, {"check": "Platform", "event": "pointermove"}))
        line = classes(view)["Platform"]
        assert line["text"] == "Platform" and "Your save can't tell" in line["title"]
        assert "Your save can't tell" in view["details"]["rows"]["Age route"]
    snap["state"]["logic"]["save_age"] = None
    fallback = tab(tmp_path, snap, actions=at_age("save"))
    assert classes(fallback)["Platform"]["text"] == classes(unread)["Platform"]["text"]


def test_either_row_names_only_the_first_action_when_neither_age_can_collect_directly(tmp_path):
    step = {
        "age": "child",
        "for": "adult",
        "step": "Light the candles in Dodongo's Cavern and press the switch to open the staircase room",
        "unknown": False,
        "blocked": True,
    }
    row = check("Chest", False, (False, False, True)) | {"after_steps": {"adult": [step], "either": [step]}}
    snap = listing([area_with("Cavern", row)])
    page = tab(tmp_path, snap, actions=at_age("either", {"check": "Chest", "event": "pointermove"}))
    action = "First, as child: light the candles in Dodongo's Cavern and press the switch to open the staircase room."
    assert classes(page)["Chest"]["text"] == "Chest" + action
    assert page["details"]["rows"]["Age route"] == "One route to collect it as adult — " + action


def test_story_step_follows_the_view_without_changing_open_logic_rows_or_hiding_puzzles(tmp_path):
    entry = check("Ice Chest", False, (True,) * 3)
    snap = listing([area_with("Ice Cavern", entry, check("Other Chest", False, (True,) * 3))])

    def show(age):
        return tab(
            tmp_path,
            snap,
            actions=at_age(
                age,
                {"id": "tracker-show", "value": "logic", "event": "change"},
                {"check": "Ice Chest", "event": "pointermove"},
            ),
        )

    before = show("child")
    entry["after_steps"] = {"child": [LESSON]}
    child = show("child")
    assert child["details"]["rows"]["After"] == LESSON
    assert child["checks"] == before["checks"] and child["areaHeads"] == before["areaHeads"]
    assert classes(child)["Ice Chest"]["shown"]
    assert "After" not in show("either")["details"]["rows"]
    entry["after_puzzles"] = PUZZLES
    assert show("child")["details"]["rows"]["After"] == f"{LESSON}\n{SCYTHE} and {BLOCKS}{AFTER}"


def test_once_the_save_records_the_puzzles_solved_the_after_row_disappears(tmp_path):
    point = [{"check": "Ice Chest", "event": "pointermove"}]
    assert "After" in tab(tmp_path, ice(), actions=point)["details"]["rows"]
    assert "After" not in tab(tmp_path, solved_ice(), actions=point)["details"]["rows"]


def test_the_after_row_claims_no_collection_and_changes_no_marker_or_state(tmp_path):
    point = [{"check": "Ice Chest", "event": "pointermove"}]
    puzzled, plain = tab(tmp_path, ice(), actions=point), tab(tmp_path, solved_ice(), actions=point)
    assert classes(puzzled)["Ice Chest"] == classes(plain)["Ice Chest"]  # same classes, markers, label and text
    assert puzzled["details"]["rows"]["State"] == plain["details"]["rows"]["State"] == "Open, in logic"
    assert not {"Collected (your save)", "Empty vanilla bonus"} & set(puzzled["details"]["rows"].values())


def test_a_markable_check_behind_puzzles_still_marks_done_on_click(tmp_path):
    entry = check("Ice Shelf", None, (True,) * 3) | {"after_puzzles": PUZZLES}
    rendered = tab(
        tmp_path, listing([area_with("Ice Cavern", entry)]), actions=[{"check": "Ice Shelf", "event": "click"}]
    )
    assert rendered["posts"] == [{"route": "tracker-mark", "body": {"check": "Ice Shelf", "marked": True}}]
    assert "tracker-check-manual" in classes(rendered)["Ice Shelf"]["className"]


@pytest.mark.parametrize("done", ["collected", "marked", "skipped"])
def test_finished_rows_never_say_what_they_come_after(tmp_path, done):
    entry = check("Ice Chest", False, (True,) * 3) | {
        "after_steps": {"either": [LESSON]},
        "after_puzzles": PUZZLES,
        done: True,
    }
    snap = listing([area_with("Ice Cavern", entry)])
    rendered = tab(tmp_path, snap, actions=[{"check": "Ice Chest", "event": "pointermove"}])
    assert "After" not in rendered["details"]["rows"]


def test_an_age_that_cannot_reach_the_check_never_says_what_it_comes_after(tmp_path):
    entry = check("Ice Chest", False, (True, False, True)) | {"after_puzzles": PUZZLES, "collectible_as": "both"}
    snap = listing([area_with("Ice Cavern", entry)])
    point = {"check": "Ice Chest", "event": "pointermove"}
    child = tab(tmp_path, snap, actions=at_age("child", point))
    assert child["details"]["rows"]["After"] == SCYTHE + " and " + BLOCKS + AFTER
    adult = tab(tmp_path, snap, actions=at_age("adult", point))
    assert "After" not in adult["details"]["rows"]
    assert adult["details"]["rows"]["In logic"] == "In logic as child; adult can't reach it yet with what you hold."


def test_without_a_save_or_usable_logic_no_row_says_what_it_comes_after(tmp_path):
    point = [{"check": "Ice Chest", "event": "pointermove"}]
    old = tab(tmp_path, ice(available=False, reason="This seed was made by clawshot 0.0.1"), actions=point)
    for rendered in (tab(tmp_path, unsaved(ice()), actions=point), old):
        assert "After" not in rendered["details"]["rows"]
    assert old["details"]["rows"]["In logic"] == "Unavailable: This seed was made by clawshot 0.0.1"


def test_a_silver_rupee_reason_joins_the_logic_notes_verbatim(tmp_path):
    reason = "This seed shuffles silver rupees. Reachable puzzle clears are not projected; only saved clears count."
    assert tab(tmp_path, ice())["notes"] == []
    snap = ice()
    snap["state"]["logic"]["silver_rupees_reason"] = reason
    assert tab(tmp_path, snap)["notes"] == [reason]
    follow = ice(save_age=None)
    follow["state"]["logic"]["silver_rupees_reason"] = reason
    changed = tab(tmp_path, follow, actions=[{"id": "tracker-age", "value": "save", "event": "change"}])
    assert changed["notes"] == ["Follow save: the save's age could not be read, so either age is shown.", reason]


# 11.7 (P11.a): no new static file. Since the stable OBS link (round 27) the app serves the tracker's script and
# style, and the page itself is served only by the OBS listener; the three files on disk are still the whole set.
def test_no_new_static_files():
    tracker_files = ["tracker.css", "tracker.html", "tracker.js"]
    assert sorted(p.name for p in ASSETS.glob("tracker*")) == tracker_files
    assert sorted(name for name in STATIC if name.startswith("tracker")) == ["tracker.css", "tracker.js"]
    assert sorted(name for name in obs.STATIC if name.startswith("tracker")) == tracker_files
    assert obs.ASSETS == ASSETS
