"""Boss receipt histories, not the awarded item or heart, collect reward checks.

Invented spoiler metadata and code-built saves only; no seed generation, dump fixture or player files.
"""

import json
from types import SimpleNamespace

import pytest
from test_tracker_state import parse

from clawshot.generate import Settings
from clawshot.generate.rewards import catalog
from clawshot.patch.logic_world import logic_world
from clawshot.tracker import build_state, load_seed, seeds
from clawshot.tracker.logic import LogicWorld, SeedLogic, inventory
from clawshot.tracker.state import every_check

# Independently specified expected native event histories from the source audit, not copied from track metadata.
RECEIPTS = {
    "Queen Gohma": "Dm_Kokiri_0130",
    "King Dodongo": "Dm_DeathMtTrail_0025",
    "Barinade": "Dm_ZoraFountain_0030",
    "Phantom Ganon": "Dm_Awake_Forest_Get",
    "Volvagia": "Dm_Awake_Fire_Get",
    "Morpha": "Dm_Awake_Water_Get",
    "Bongo Bongo": "Dm_Awake_Shadow_Get",
    "Twinrova": "Dm_Awake_Spirit_Get",
    "ToT Reward from Rauru": "Dm_SageRoom_0005",
}
FIELDS = {name: "HavePlayedEvent." + flow for name, flow in RECEIPTS.items()}
HEART = "Deku Tree Queen Gohma Heart"
HEART_HASH = 424242  # An invented pickup identity, never taken from the game.
BASE = {field: False for field in FIELDS.values()} | {"Sequence_IsChildhood": True}
EMPTY_REWARDS = {f"PouchData.{slot['actor']}.StockNum": 0 for slot in catalog()["slots"].values()}
OWNED_REWARDS = {key: 1 for key in EMPTY_REWARDS}


def metadata(root, settings, *, generator=None):
    slots = catalog()["slots"]
    names = list(slots)
    items = [slots[name]["item"] for name in names]
    placements = {HEART: "Piece of Heart"}
    if settings.dungeon_rewards:
        placements.update({name: items[(i + 1) % len(items)] for i, name in enumerate(names)})
    folder = root / "seed"
    folder.mkdir(parents=True)
    (folder / "spoiler.json").write_text(
        json.dumps(
            {
                "generator": generator or f"clawshot {seeds.installed_version()}",
                "seed": 1,
                "settings_string": settings.to_string(),
                "settings": settings.as_dict(),
                "placements": placements,
                "locations": {HEART: {"name": "Synthetic heart", "ids": [str(HEART_HASH)]}},
            }
        ),
        encoding="utf-8",
    )
    return load_seed(folder)


@pytest.fixture(scope="module", params=[False, True], ids=["rewards-vanilla", "rewards-shuffled"])
def reward_source(request, tmp_path_factory):
    # The ordinary fixed-row policy only shows logic-relevant rewards. This existing bridge makes all nine relevant.
    settings, world = logic_world(
        Settings(
            shuffle=("Chest", "BossHeart"),
            dungeon_rewards=request.param,
            bridge="rewards",
            bridge_count=9,
        )
    )
    root = tmp_path_factory.mktemp("boss-receipts")
    seed = metadata(root, settings)
    return SimpleNamespace(
        seed=seed,
        settings=settings,
        world=world,
        logic=SeedLogic(LogicWorld(True, None, settings, world)),
    )


def snapshot(source, bools, stocks=None, *, marks=frozenset(), keys=()):
    return build_state(
        source.seed,
        parse(bools, EMPTY_REWARDS if stocks is None else stocks, keys=keys),
        logic=source.logic,
        marks=marks,
    )


def row(state, name):
    return next(check for check in every_check(state) if check["id"] == name)


@pytest.mark.parametrize("name", RECEIPTS)
def test_each_boss_and_rauru_read_only_their_own_receipt_with_rewards_off_or_on(reward_source, name):
    field = FIELDS[name]
    # All reward items owned and every OTHER receipt true still cannot collect this source.
    other_receipts = {key: True for key in FIELDS.values()} | {field: False, "Sequence_IsChildhood": True}
    before = snapshot(reward_source, other_receipts, OWNED_REWARDS, marks=frozenset({name}))
    check = row(before, name)
    assert (check["kind"], check["collected"], check["basis"]) == ("gift", False, seeds.TRACK)
    assert check["markable"] is True and check["marked"] is True
    if reward_source.settings.dungeon_rewards:
        assert "item" not in check and "item_label" not in check
    # Source completion is sufficient even with no reward item in the inventory at all.
    after = snapshot(reward_source, BASE | {field: True}, marks=frozenset({name}))
    check = row(after, name)
    assert check["collected"] is True and check["basis"] == seeds.TRACK
    assert "markable" not in check and "marked" not in check and "in_logic" not in check
    # A missing native Bool remains unknown, even with ownership and the other receipts present.
    missing = dict(other_receipts)
    del missing[field]
    check = row(snapshot(reward_source, missing, OWNED_REWARDS, marks=frozenset({name})), name)
    assert check["collected"] is None and check["basis"] is None
    assert field in check["reason"] and check["markable"] and check["marked"]


def test_gohma_death_heart_and_earlier_ending_scenes_do_not_collect_the_reward(reward_source):
    early = BASE | {
        "HavePlayedEvent.Dm_Deku_BossOut": True,
        "HavePlayedEvent.Dm_Kokiri_0090": True,
        "HavePlayedEvent.Dm_Kokiri_0095": True,
        "HavePlayedEvent.Dm_Kokiri_0140": False,
    }
    before = snapshot(reward_source, early, keys=[HEART_HASH])
    assert row(before, HEART)["collected"] is True
    assert row(before, "Queen Gohma")["collected"] is False
    after = snapshot(
        reward_source,
        early | {FIELDS["Queen Gohma"]: True, "HavePlayedEvent.Dm_Kokiri_0140": True},
        keys=[HEART_HASH],
    )
    assert row(after, HEART)["collected"] is True
    assert row(after, "Queen Gohma")["collected"] is True
    assert row(after, "Queen Gohma")["basis"] == seeds.TRACK


def test_receipt_changes_do_not_grant_inventory_or_logic_events(reward_source):
    false = parse(BASE, EMPTY_REWARDS)
    true = parse(BASE | {field: True for field in FIELDS.values()}, EMPTY_REWARDS)
    assert inventory(reward_source.seed, false, reward_source.world) == inventory(
        reward_source.seed, true, reward_source.world
    )
    before = build_state(reward_source.seed, false, logic=reward_source.logic)
    after = build_state(reward_source.seed, true, logic=reward_source.logic)
    for group in ("items", "songs", "rewards", "hearts", "tokens"):
        assert before[group] == after[group], group


def test_unread_save_or_wrong_typed_receipt_does_not_invent_collection(reward_source):
    unread = build_state(reward_source.seed, None, logic=reward_source.logic)
    assert row(unread, "Queen Gohma")["collected"] is None
    flags = dict(BASE)
    del flags[FIELDS["Queen Gohma"]]
    wrong_type = parse(flags, EMPTY_REWARDS | {FIELDS["Queen Gohma"]: 1})
    state = build_state(reward_source.seed, wrong_type, logic=reward_source.logic)
    assert row(state, "Queen Gohma")["collected"] is None
    assert FIELDS["Queen Gohma"] in row(state, "Queen Gohma")["reason"]


def test_native_source_is_read_again_when_inventory_is_unchanged(reward_source):
    name = "Queen Gohma"
    for given in (False, True, False):
        current = snapshot(reward_source, BASE | {FIELDS[name]: given})
        assert row(current, name)["collected"] is given
        assert row(current, name)["basis"] == seeds.TRACK


def test_older_seed_keeps_the_existing_track_version_gate(reward_source, tmp_path):
    older = metadata(tmp_path / "older", reward_source.settings, generator="clawshot 0.0.1")
    if not reward_source.settings.dungeon_rewards:
        # As for every old seed, load_world refuses to project current-version vanilla rows/in-logic.
        from clawshot.tracker.logic import load_world

        assert load_world(older).available is False
        return
    state = build_state(older, parse(BASE | {field: True for field in FIELDS.values()}, EMPTY_REWARDS))
    for name in RECEIPTS:
        assert row(state, name)["collected"] is None and row(state, name)["basis"] is None
    assert any("need a seed made by" in warning for warning in state["warnings"])


def test_default_vanilla_gohma_row_collects_after_its_handoff_without_reward_ownership(tmp_path):
    settings, world = logic_world(Settings())
    seed = metadata(tmp_path, settings)
    source = SimpleNamespace(
        seed=seed,
        settings=settings,
        world=world,
        logic=SeedLogic(LogicWorld(True, None, settings, world)),
    )
    state = snapshot(source, BASE | {FIELDS["Queen Gohma"]: True})
    check = row(state, "Queen Gohma")
    assert check["collected"] is True and check["basis"] == seeds.TRACK
    assert "in_logic" not in check and "markable" not in check
