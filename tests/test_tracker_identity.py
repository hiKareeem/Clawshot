"""The save layout is independent of which checks the installed tracker can mark automatically."""

import json

import pytest
from test_tracker_state import FAIRY_FLAG, parse

from clawshot.patch import receive_event, trade_claim, trade_handins
from clawshot.tracker import build_state, load_seed
from clawshot.tracker.seeds import NAMED_BOOL, NATIVE_SAVED_BOOLS, Place, installed_version

CHILD = (
    "Clawshot.Trade.CheckDone.Goto_HyruleCastle.Event35",
    "Clawshot.Trade.CheckDone.Dm_HrlCastle_0050.Event59",
)
CARRIER = ("HavePlayedGetEvent.Item_Clawshot_ProgressiveBombBag", "IsGet.Item_Clawshot_ProgressiveBombBag")
FAIRY = "DMT Great Fairy Reward"
MERCHANT = "Clawshot.Gift.Npc_Goron_Medigoron_Adult.Event11"
EXPERT = "Clawshot.Gift.MiniGame_HitTarget.Event202"


def read_seed(root, placements, *, version=None, trade="off", patch=None, shuffle=()):
    spoiler = {
        "generator": f"clawshot {version or installed_version()}",
        "seed": 1,
        "placements": placements,
        "settings": {"shuffle_trade_items": trade, "shuffle": list(shuffle)},
        "patch": patch,
    }
    (root / "spoiler.json").write_text(json.dumps(spoiler), encoding="utf-8")
    vanilla = {
        FAIRY: "Dins Fire",
        "GC Medigoron": "Giants Knife",
        "Market Shooting Gallery Expert Reward": "Rupees (20)",
    }
    places = {name: Place("Test", None, "NPC", vanilla.get(name)) for name in placements}
    return load_seed(root, index=lambda: places)


def state(seed, flags):
    return build_state(seed, parse(dict.fromkeys(flags, False), bool_total=NATIVE_SAVED_BOOLS + len(flags)))


def assert_layout(seed, flags):
    matching = state(seed, flags)
    assert matching["identity"]["status"] == "consistent", matching["identity"]
    assert not any("belong" in w for w in matching["warnings"])
    for wrong in (flags[:-1], (*flags, "Extra"), (*flags[:-1], "Wrong")):
        other = state(seed, wrong)
        assert other["identity"]["status"] == "mismatch", other["identity"]
        assert any("may not belong" in w for w in other["warnings"])
        assert not any(flags[-1] in w for w in other["warnings"])  # no internal actor or reward names


@pytest.mark.parametrize("version", ["0.3.15", None])
def test_one_child_source_installs_both_flags_even_across_versions(tmp_path, version):
    seed = read_seed(tmp_path, {"HC Zeldas Letter": "Bow", FAIRY: "Hookshot"}, trade="both", version=version)
    assert_layout(seed, (FAIRY_FLAG, *CHILD))
    assert (seed.checks[0].method == NAMED_BOOL) == (version is None or version == installed_version())


def test_first_trade_release_installed_requested_families_even_without_a_source(tmp_path):
    seed = read_seed(tmp_path, {FAIRY: "Bow"}, trade="child", version="0.3.13")
    assert_layout(seed, (FAIRY_FLAG, *CHILD))


def test_one_adult_source_installs_all_handins_and_the_claim_wait(tmp_path):
    seed = read_seed(tmp_path, {"LW Trade Cojiro": "Bow"}, trade="adult")
    checks, _ = trade_handins.load()
    handins = tuple(check.flag for check in checks.values())
    assert_layout(seed, (*handins, trade_claim.STARTED))
    assert state(seed, (*handins[:-1], trade_claim.STARTED))["identity"]["status"] == "mismatch"


def test_unmoved_fairy_needs_no_flag_but_sales_and_expert_prizes_still_do(tmp_path):
    placements = {
        FAIRY: "Dins Fire",
        "GC Medigoron": "Giants Knife",
        "Market Shooting Gallery Expert Reward": "Rupees (20)",
    }
    assert_layout(read_seed(tmp_path, placements), (MERCHANT, EXPERT))


def test_multiple_chests_install_one_carrier_and_missing_names_do_not_spoil_the_item(tmp_path):
    placements = {"First": "Progressive Bomb Bag", "Second": "Progressive Bomb Bag"}
    changes = [
        {"location": name, "id": str(i), "item": item, "drop_actor": ["Old", "Item_Clawshot_ProgressiveBombBag"]}
        for i, (name, item) in enumerate(placements.items(), 1)
    ]
    seed = read_seed(tmp_path, placements, patch={"changes": changes})
    assert_layout(seed, CARRIER)
    assert "BombBag" not in state(seed, ())["identity"]["detail"]


@pytest.mark.parametrize(
    "patch",
    [
        None,
        {"changes": [{"location": "Chest", "id": "1"}]},
        {"changes": [{"location": "Chest", "id": "1", "item": "Progressive Bomb Bag"}]},
        {"changes": [{"location": "Chest", "id": "1", "drop_actor": ["Old", "Native"]}]},
    ],
)
def test_pre_carrier_release_never_needs_a_carrier_even_with_incomplete_rows(tmp_path, patch):
    placements = {FAIRY: "Bow", "Chest": "Progressive Bomb Bag"}
    seed = read_seed(tmp_path, placements, version="0.3.12", patch=patch)
    assert_layout(seed, (FAIRY_FLAG,))
    assert state(seed, (FAIRY_FLAG, *CARRIER))["identity"]["status"] == "mismatch"


@pytest.mark.parametrize("patch", [None, {"changes": [{"location": "Chest", "id": "1"}]}])
@pytest.mark.parametrize("event", [(), (receive_event.FLAG,)])
def test_inconclusive_chest_can_explain_only_a_complete_carrier_pair(tmp_path, patch, event):
    seed = read_seed(tmp_path, {FAIRY: "Bow", "Chest": "Progressive Bomb Bag"}, patch=patch)
    required = (FAIRY_FLAG, *event)
    assert state(seed, required)["identity"]["status"] == ("unverifiable" if event else "consistent")
    for single in CARRIER:
        assert state(seed, (*required, single))["identity"]["status"] == "mismatch"
    assert state(seed, (*required, *CARRIER))["identity"]["status"] == "unverifiable"


def test_nothing_shares_one_actor_foreign_items_each_have_their_own(tmp_path):
    placements = {"A": "Nothing", "B": "Archipelago Item", "C": "Nothing", "D": "Archipelago Item"}
    seed = read_seed(tmp_path, placements)
    actors = ("Item_Clawshot_Nothing", "Item_Clawshot_AP_000", "Item_Clawshot_AP_001")
    flags = tuple(f"{kind}.{actor}" for actor in actors for kind in ("HavePlayedGetEvent", "IsGet"))
    assert_layout(seed, flags)
    assert state(seed, (*flags, receive_event.FLAG))["identity"]["status"] == "unverifiable"


def test_receive_event_is_not_in_the_spoiler_and_cannot_excuse_another_difference(tmp_path):
    seed = read_seed(tmp_path, {FAIRY: "Bow"})
    event = state(seed, (FAIRY_FLAG, receive_event.FLAG))
    assert event["identity"]["status"] == "unverifiable"
    assert not any("may not belong" in w for w in event["warnings"])
    assert state(seed, (receive_event.FLAG,))["identity"]["status"] == "mismatch"
    assert state(seed, (FAIRY_FLAG, receive_event.FLAG, "Other"))["identity"]["status"] == "mismatch"


def test_partial_gift_shuffle_does_not_prove_unlisted_sale_or_expert_admission(tmp_path):
    seed = read_seed(tmp_path, {"Song from Windmill": "Bow"}, shuffle=("Song",))
    assert state(seed, (MERCHANT, EXPERT))["identity"]["status"] == "unverifiable"
    assert state(seed, (MERCHANT, "Other"))["identity"]["status"] == "mismatch"
