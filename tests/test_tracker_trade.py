"""Trade source completion is independent of acquired tokens and native quest order."""

import json

import pytest
from test_tracker_state import checks, parse

from clawshot.patch import trade, trade_claim
from clawshot.tracker import build_state, load_seed
from clawshot.tracker.logic import inventory
from clawshot.tracker.seeds import NAMED_BOOL, NATIVE_SAVED_BOOLS, Place, installed_version
from clawshot.world import build_world


@pytest.mark.parametrize("mode", ("child", "adult", "both"))
def test_only_the_saved_source_flag_marks_its_trade_check_collected(tmp_path, mode):
    flags = trade.flags(mode)
    names = list(flags)
    root = tmp_path / "synthetic-trade-seed"
    root.mkdir()
    spoiler = {
        "generator": f"clawshot {installed_version()}",
        "seed": 1,
        "settings": {"shuffle_trade_items": mode},
        "placements": {name: "Rupees (5)" for name in names},
    }
    (root / "spoiler.json").write_text(json.dumps(spoiler), encoding="utf-8")
    seed = load_seed(root, index=lambda: {name: Place("Synthetic", None, "NPC") for name in names})
    assert all(check.method == NAMED_BOOL and check.flags == (flags[check.location],) for check in seed.checks)
    fields = dict.fromkeys(flags.values(), False)
    if mode in ("adult", "both"):
        fields[trade_claim.STARTED] = False
    total = NATIVE_SAVED_BOOLS + len(fields)
    fields.update(
        {"IsGet.Item_ClaimCheck": True, "IsGet.Item_ZeldaLetter": True, "HavePlayedEvent.Dm_HrlCastle_0050": True}
    )
    state = build_state(seed, parse(fields, bool_total=total))
    assert state["identity"]["status"] == "consistent"
    before = checks(state)
    assert all(before[name]["collected"] is False for name in names)
    fields[flags[names[-1]]] = True
    after = checks(build_state(seed, parse(fields, bool_total=total)))
    assert after[names[-1]]["collected"] is True
    assert all(after[name]["collected"] is False for name in names[:-1])


@pytest.mark.parametrize("mode", ("off", "child", "adult"))
def test_unselected_family_retains_its_legacy_tracker_method(tmp_path, mode):
    root = tmp_path / "synthetic-unselected"
    root.mkdir()
    name = "HC Malon Egg" if mode != "child" else "LW Trade Cojiro"
    (root / "spoiler.json").write_text(
        json.dumps(
            {
                "generator": f"clawshot {installed_version()}",
                "seed": 1,
                "settings": {"shuffle_trade_items": mode},
                "placements": {name: "Rupees (5)"},
            }
        ),
        encoding="utf-8",
    )
    seed = load_seed(root, index=lambda: {name: Place("Synthetic", None, "NPC")})
    assert seed.checks[0].method != NAMED_BOOL
    assert not seed.added_flags


def test_tracker_counts_both_direct_cuccos_and_letter_independently_without_egg_history(tmp_path):
    root = tmp_path / "direct-cuccos"
    root.mkdir()
    (root / "spoiler.json").write_text(
        json.dumps({"generator": f"clawshot {installed_version()}", "seed": 1, "placements": {}}), encoding="utf-8"
    )
    seed = load_seed(root, index=dict)
    world = build_world(
        {
            "start": "Root",
            "goal": "Chicken",
            "items": dict.fromkeys(("Chicken", "Pocket Cucco", "Weird Egg", "Pocket Egg", "Zeldas Letter"), {}),
            "regions": [{"name": "Root"}],
        }
    )
    actors = ("Item_AlarmCucco", "Item_PocketCucco", "Item_ZeldaLetter")
    fields = dict.fromkeys(("IsGet.Item_WeirdEgg", "IsGet.Item_PocketEgg", *(f"IsGet.{a}" for a in actors)), False)
    stock = {f"PouchData.{a}.StockNum": 1 for a in actors}
    stock.update({"PouchData.Item_WeirdEgg.StockNum": 0, "PouchData.Item_PocketEgg.StockNum": 0})
    counts = inventory(seed, parse(fields, stock), world).counts
    assert counts["Chicken"] == counts["Pocket Cucco"] == counts["Zeldas Letter"] == 1
    assert counts.get("Weird Egg", 0) == counts.get("Pocket Egg", 0) == 0
