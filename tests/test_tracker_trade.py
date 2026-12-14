"""Trade source completion is independent of acquired tokens and native quest order."""

import json

import pytest
from test_tracker_state import checks, parse

from clawshot.patch import trade
from clawshot.tracker import build_state, load_seed
from clawshot.tracker.seeds import NAMED_BOOL, NATIVE_SAVED_BOOLS, Place, installed_version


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
    fields = {flag: False for flag in flags.values()}
    fields.update(
        {"IsGet.Item_ClaimCheck": True, "IsGet.Item_ZeldaLetter": True, "HavePlayedEvent.Dm_HrlCastle_0050": True}
    )
    before = checks(build_state(seed, parse(fields, bool_total=NATIVE_SAVED_BOOLS + len(flags))))
    assert all(before[name]["collected"] is False for name in names)
    fields[flags[names[-1]]] = True
    after = checks(build_state(seed, parse(fields, bool_total=NATIVE_SAVED_BOOLS + len(flags))))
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
