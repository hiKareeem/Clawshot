"""One invented source, serialized public writers, no native data or game execution."""

import copy
import json
from dataclasses import replace
from itertools import combinations

import pytest
import tcg_progressive_support as support
from tcg_progressive_support import BODY, CLEANUP, FLOW, LOSS, ROOM, Run, compile_source, content, sources
from tcg_receipt_prefix import assert_bag_prefix
from test_progressive_models import CREATE, DELETE, GET_TEXT, GRANT, IGNITE, ModelRun, decoded
from test_tcg_progressives_dump import selection_choices
from test_treasure_game import OTHER, OTHER_HASH, definition, source, spec

from clawshot import treasure_game as tcg
from clawshot.census.scan import CHEST
from clawshot.formats import evfl
from clawshot.generate import Seed, Settings, prepare
from clawshot.generate.fill import allowed
from clawshot.patch import SeedOutput, events, keys, progressive_models
from clawshot.patch.items import load as load_items
from clawshot.patch.plan import PatchError, link, make_plan
from clawshot.patch.progressive_carriers import CARRIER
from clawshot.progressive import CHAINS, next_tier
from clawshot.world import load_spec

REQUESTS = tuple((tcg.EVENT, family) for family in CHAINS)
CONTROL = (keys.SMALL, "Progressive Hookshot")


@pytest.mark.parametrize(
    "actor,stocks,expected",
    [
        ("Armor_Child_GlassTruth", {}, 0),
        ("Armor_Child_GlassTruth", {"Item_BulletBag_Large": 1}, 0),
        ("Item_Quiver_Small", {}, 1),
        ("Item_Quiver_Large", {"Item_Quiver_Large": 1}, 0),
        ("InventedUnmodeledStock", {"InventedUnmodeledStock": 1}, None),
    ],
)
def test_native_choice_override_keeps_lens_owned_and_only_models_companion_bags(actor, stocks, expected):
    choose = selection_choices(set(), 240, "Item_Range_SlingShot", stocks)
    assert choose("PouchSystemActor", "EventQueryIsExistInPouch", {"Actor": actor, "Num": 1}) == expected


@pytest.fixture(scope="module")
def prepared_world():
    return prepare(load_spec(), Settings())


@pytest.mark.parametrize("family", CHAINS)
def test_source_palette_does_not_add_a_hold_beyond_existing_fill_staging_and_pool_rules(prepared_world, family):
    settings, world = prepared_world
    assert family not in world.locations[tcg.FIRST_PRIZE].excluded_items
    assert allowed(world, settings, tcg.FIRST_PRIZE, family)
    # allowed() is the destination palette, not the later adult-return placement stage.


@pytest.fixture(scope="module", params=[False, True], ids=["public", "private-model-pass"])
def output(request):
    return request.param, compile_source((*REQUESTS, CONTROL), models=request.param)


def check_receipt(run, selected, *, models):
    assert run.windows == [selected]
    assert run.pouch[-1] == selected
    assert run.messages == GET_TEXT
    assert not run.pickups  # The native minigame uses the TreasureBox receipt, not the ordinary popup arm.
    assert run.state[tcg.COLLECTED] and run.state[CLEANUP]
    assert run.writes.count((tcg.COLLECTED, True)) == 1
    assert run.state[f"IsGet.{next(t.owned for ts in CHAINS.values() for t in ts if t.actor == selected)}"]
    assert run.models == ([(op, selected) for op in (CREATE, IGNITE, DELETE)] if models else [])
    assert not run.shown and not run.pending
    death = [
        i
        for i, row in enumerate(run.log)
        if row[:3] == ("action", "PouchContentGuestPerformer", "EventTriggerRequestDeath")
    ]
    stop = [i for i, row in enumerate(run.log) if row[:3] == ("action", "EventEffectEmitter", "EventEffectStopGetItem")]
    assert len(death) == len(stop) == 1
    assert run.log[death[0]][3] == {"DeathReason": 4}
    assert death[0] < stop[0]
    receipt_flow = progressive_models.MODEL_FLOW if models else keys.POUCH
    assert_bag_prefix(run.documents[receipt_flow].flowchart, selected, run.initial_stock)
    grant = next(
        i
        for i, row in enumerate(run.log)
        if row[:3] == ("action", "PouchSystemActor", GRANT) and row[3]["Actor"] == selected
    )
    clear = next(
        i
        for i, row in enumerate(run.log)
        if row[:3] == ("action", "GameDataActor", "EventTriggerSetGameDataBool")
        and row[3]["GameDataName"] == tcg.COLLECTED
    )
    assert grant < clear  # Actual executed branch, not the unordered native reachability union.
    assert grant < death[0] < stop[0] < clear
    body = next(i for i, row in enumerate(run.log) if row[0] == "action" and row[3].get("GameDataName") == BODY)
    assert not [
        row
        for row in run.log[body:]
        if row[:3] == ("query", FLOW, "EventQueryIsGameDataBool") and row[3]["GameDataName"].startswith("IsGet.")
    ]


@pytest.mark.parametrize("family", ("Boomerang", *CHAINS))
def test_serialized_spoiler_describes_fixed_and_bound_first_prizes_without_the_old_hold(output, family):
    _, compiled = output
    settings, world = prepare(spec(), Settings())
    seed = Seed(world, 31, settings, {tcg.FIRST_PRIZE: family, OTHER: "Boomerang"}, [tcg.FIRST_PRIZE, OTHER], [])
    first = source()
    other = source(id=OTHER_HASH, kind=CHEST, actor="Obj_TBox_A_02", event=None, vanilla_item="Item_Boomerang")
    links = link(world, seed.shuffled, [definition(first), definition(other, OTHER)], [first, other])
    plan = make_plan(seed, links, load_items(), events.load())
    if family in CHAINS:
        plan = replace(
            plan,
            changes=[
                replace(change, key_event=compiled.bindings[tcg.EVENT, family].event, new_actor=content(family))
                if change.id == tcg.FIRST_HASH
                else change
                for change in plan.changes
            ],
        )
    serialized = json.loads(SeedOutput(seed, links, plan).spoiler_json())
    prize = next(row for row in serialized["patch"]["changes"] if row["id"] == str(tcg.FIRST_HASH))
    assert prize["story_state"] == (
        "Fixed prizes keep GetEventName; only the first-prize Banc contents field changes. "
        "Progressive prizes also bind GetEventName to an entry-time tier selector, "
        "preserving the native first-win lifecycle. "
        "MiniGame_ChoiceTreasure_IsClear records the first win. "
        "Lens preview, owner dialogue, room keys and repeat payout stay native. "
        "Dungeon-target grants remain excluded."
    )
    assert prize["kept_event"] == tcg.EVENT
    if family in CHAINS:
        assert prize["key_event"] == compiled.bindings[tcg.EVENT, family].event != tcg.EVENT
    else:
        assert "key_event" not in prize


def test_unknown_guest_cleanup_still_fails_closed(monkeypatch):
    documents, rows, analyzed = sources()
    guest = next(actor for actor in documents[FLOW].flowchart.actors if actor.name == "PouchContentGuestPerformer")
    guest.actions[0] = "InventedUnknownLifecycle"
    monkeypatch.setattr(support, "sources", lambda: (documents, rows, analyzed))
    with pytest.raises(PatchError, match="guest lifecycle changed"):
        compile_source(((tcg.EVENT, "Progressive Wallet"),), models=True)


@pytest.mark.parametrize("weapon", ("Item_Range_Bow", "Item_Range_SlingShot"))
def test_missing_bag_companion_cannot_pass_the_native_prefix_contract(weapon):
    chart = evfl.Flowchart(
        keys.POUCH,
        [evfl.Actor("PouchSystemActor", actions=[GRANT])],
        [evfl.ActionEvent("BareWeapon", 0, 0, params={"Actor": weapon, "Num": 1, "IsGetEvent": True})],
        [evfl.EntryPoint("GetPouchContent", 0)],
    )
    with pytest.raises(AssertionError):
        assert_bag_prefix(chart, weapon, {})


@pytest.mark.parametrize("family", CHAINS)
def test_each_ownership_subset_reaches_its_frozen_grant_then_native_win_and_cleanup(output, family):
    models, compiled = output
    tiers = CHAINS[family]
    event = compiled.bindings[tcg.EVENT, family].event
    for size in range(len(tiers) + 1):
        for held in combinations(tiers, size):
            selected = next_tier(family, {tier.owned for tier in held}).actor
            run = Run(compiled, family, held)
            run.event(event)
            check_receipt(run, selected, models=models)
            assert all(run.state[f"IsGet.{tier.owned}"] for tier in held), (family, held)
            assert CARRIER not in run.pouch


@pytest.mark.parametrize(
    "mp,expected", [(0, "Item_FairyBless_MP"), (240, "Item_FairyBless_MPDouble"), (480, "Item_FairyBless_MPDouble")]
)
def test_capacity_first_magic_does_not_require_a_meter_ownership_flag(output, mp, expected):
    models, compiled = output
    run = Run(compiled, "Progressive Magic", mp=mp)
    run.event(compiled.bindings[tcg.EVENT, "Progressive Magic"].event)
    check_receipt(run, expected, models=models)


def test_neutral_bomb_content_does_not_supply_base_ownership_before_the_snapshot(output):
    models, compiled = output
    run = Run(compiled, "Progressive Bomb Bag")
    assert run.content == CARRIER
    run.event(compiled.bindings[tcg.EVENT, "Progressive Bomb Bag"].event)
    check_receipt(run, "Item_BombBag_Small", models=models)
    assert not run.state.get("IsGet.Item_BombBag_Medium", False)
    assert not run.state.get("IsGet.Item_BombBag_Large", False)


@pytest.mark.parametrize(
    "family,companion", [("Progressive Quiver", "Item_Quiver_Small"), ("Progressive Slingshot", "Item_BulletBag_Small")]
)
@pytest.mark.parametrize("higher", [None, 1, 2], ids=["no-capacity", "medium-capacity", "large-capacity"])
def test_first_weapon_precedes_a_higher_bag_and_bag_guards_never_downgrade_capacity(output, family, companion, higher):
    models, compiled = output
    tiers = CHAINS[family]
    held = () if higher is None else (tiers[higher],)
    run = Run(compiled, family, held)
    run.event(compiled.bindings[tcg.EVENT, family].event)
    check_receipt(run, tiers[0].actor, models=models)
    assert run.pouch == ([companion, tiers[0].actor] if higher is None else [tiers[0].actor])
    assert run.stock[companion if higher is None else tiers[higher].actor] == 1
    if higher is not None:
        assert companion not in run.stock


def test_child_bracelet_remains_distinct_from_adult_gauntlet_ownership(output):
    models, compiled = output
    family = "Progressive Strength"
    run = Run(compiled, family, (CHAINS[family][1],))
    run.event(compiled.bindings[tcg.EVENT, family].event)
    check_receipt(run, CHAINS[family][0].actor, models=models)
    assert run.state["IsGet.Armor_Adult_Gauntlet_Silver"]
    assert run.state["IsGet.Armor_Child_Gauntlet_Goron"]


def test_a_real_late_pouch_grant_cannot_reselect_the_frozen_bomb_tier(output):
    models, compiled = output
    path = keys.flow_path(keys.POUCH)
    pouch = copy.deepcopy(compiled.flows[keys.POUCH])
    chart = pouch.flowchart
    actor, add = keys._operation(chart, "PouchSystemActor", "actions", GRANT)
    chart.entry_points.append(evfl.EntryPoint("InventedIndependentGrant", len(chart.events)))
    chart.events.append(evfl.ActionEvent("Independent", actor, add, params={"Actor": "Item_BombBag_Medium", "Num": 1}))
    compiled = decoded(compiled.bindings, compiled.data | {path: evfl.write(pouch)})

    class ConcurrentRun(Run):
        def perform(self, operation, actor, params):
            super().perform(operation, actor, params)
            if params.get("GameDataName") == BODY:
                self.entry(keys.POUCH, "InventedIndependentGrant", {})

    run = ConcurrentRun(compiled, "Progressive Bomb Bag", (CHAINS["Progressive Bomb Bag"][0],))
    run.event(compiled.bindings[tcg.EVENT, "Progressive Bomb Bag"].event)
    assert run.pouch == ["Item_BombBag_Medium", "Item_BombBag_Medium"]
    assert run.windows == ["Item_BombBag_Medium"]
    assert run.state[tcg.COLLECTED] and run.state[CLEANUP]
    assert not run.state.get("IsGet.Item_BombBag_Large", False)
    assert run.models == ([(op, "Item_BombBag_Medium") for op in (CREATE, IGNITE, DELETE)] if models else [])


def test_native_repeat_and_room_loss_handlers_are_not_rebound(output):
    _, compiled = output
    native, rows, _ = sources()
    before, after = native[FLOW].flowchart, compiled.flows[FLOW].flowchart
    assert after.events[: len(before.events)] == before.events
    assert after.entry_points[: len(before.entry_points)] == before.entry_points
    assert next(r for r in compiled.rows if r["__RowId"] == tcg.EVENT) == next(
        r for r in rows if r["__RowId"] == tcg.EVENT
    )
    for entry, flag in (("Room", ROOM), ("Loss", LOSS)):
        run = Run(compiled, "Progressive Hookshot")
        run.entry(FLOW, entry, {})
        assert run.state[flag] and not run.state[tcg.COLLECTED] and not run.pouch
    repeat = Run(compiled, "Progressive Hookshot")
    repeat.content = "Obj_Rupee_Red"
    repeat.event(tcg.EVENT)
    assert repeat.pouch == ["Obj_Rupee_Red"]
    assert repeat.models == []
    assert not [r for r in repeat.log if r[:3] == ("query", FLOW, "EventQueryIsGameDataBool")]


def test_request_order_and_unrequested_source_bytes_are_stable(output):
    models, compiled = output
    assert compile_source(tuple(reversed((*REQUESTS, CONTROL))), models=models).data == compiled.data
    ordinary_only = compile_source((CONTROL,), models=models)
    native, rows, _ = sources()
    assert ordinary_only.data[keys.flow_path(FLOW)] == evfl.write(native[FLOW])
    assert next(r for r in ordinary_only.rows if r["__RowId"] == tcg.EVENT) == next(
        r for r in rows if r["__RowId"] == tcg.EVENT
    )
    before = ModelRun(ordinary_only, content("Progressive Hookshot"))
    after = ModelRun(compiled, content("Progressive Hookshot"))
    for run in (before, after):
        run.event(compiled.bindings[CONTROL].event)
    assert before.observed() == after.observed()
