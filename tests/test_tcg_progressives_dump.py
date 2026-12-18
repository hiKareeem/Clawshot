"""Maintainer-run native proofs; no seeds/game runs and no copied native fixtures."""

import copy
from dataclasses import replace
from itertools import combinations

import pytest
from tcg_receipt_prefix import assert_bag_prefix
from test_treasure_game_dump import MINIGAME, OPAQUE, choices
from treasure_game_paths import read_paths

from clawshot import treasure_game as tcg
from clawshot.census.definitions import load as definitions
from clawshot.census.scan import scan
from clawshot.formats import byml, evfl, zsdic
from clawshot.generate import Seed, Settings, prepare
from clawshot.patch import (
    bags,
    events,
    gifts,
    items,
    keys,
    ocarina,
    pickup_builder,
    progressive,
    progressive_carriers,
    progressive_models,
)
from clawshot.patch.plan import link, make_plan
from clawshot.patch.write import patch_tree
from clawshot.progressive import CHAINS, next_tier
from clawshot.world import load_spec

pytestmark = pytest.mark.dump


@pytest.fixture(scope="module")
def native_source(romfs):
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    source = next(row for row in scan(romfs) if row.id == tcg.FIRST_HASH)
    raw = dictionaries.decompress(tcg.FILE, (romfs / tcg.FILE).read_bytes())
    return source, dictionaries, raw


def compiled_case(romfs, native_source, family, *, models=False):
    source, dictionaries, raw = native_source
    settings, world = prepare(load_spec(), Settings())
    seed = Seed(world, 31000001, settings, {tcg.FIRST_PRIZE: family}, [tcg.FIRST_PRIZE], [])
    plan = make_plan(seed, link(world, seed.shuffled, definitions(), [source]), items.load(), events.load())
    prior = [pickup_builder.large_get_changes()]
    if family == progressive_carriers.FAMILY:
        carrier = progressive_carriers.build(romfs)
        prior.extend(
            [carrier.changes, {"GameData/GameDataList.Product.110.byml.zs": gifts.game_data_transform(carrier.flags)}]
        )
        plan.changes[0] = replace(plan.changes[0], new_actor=carrier.actors[family])
    plan, acquisition = progressive.changes(romfs, plan, prior_changes=tuple(prior))
    assert keys.flow_path(MINIGAME) in acquisition
    prior.extend([acquisition, bags.changes(romfs)])
    prior.append(ocarina.changes(romfs, prior_changes=tuple(prior)))
    additions = {}
    if models:
        changes, additions = progressive_models.changes(romfs, plan, prior_changes=tuple(prior))
        assert keys.flow_path(MINIGAME) in changes
        prior.append(changes)

    def read(path, steps=prior):
        data = dictionaries.decompress(path, (romfs / path).read_bytes())
        for changes in steps:
            if transform := changes.get(path):
                data = transform(data)
        return data

    names = (MINIGAME, keys.BIG, keys.SMALL, keys.POUCH, "NaviChat", "Dm_SY_Get")
    charts = {name: evfl.read(read(keys.flow_path(name))).flowchart for name in names}
    if models:
        charts[progressive_models.MODEL_FLOW] = evfl.read(additions[progressive_models.FLOW_PATH].data).flowchart
    rows = byml.read(read(keys.SETTINGS))
    analyzed = byml.read(read(keys.ANALYZED))
    event = plan.changes[0].key_event
    row = next(r for r in rows if r["__RowId"] == event)
    registration = next(r for r in analyzed if r["__RowId"] == event)
    assert row["FlowchartFileName"] == f"Work/Event/EventFlow/{MINIGAME}.evfc"
    assert keys.BIG in registration["SubFlowList"] and keys.POUCH in registration["SubFlowList"]
    if models:
        assert progressive_models.MODEL_FLOW in registration["SubFlowList"]
    original_rows = byml.read(dictionaries.decompress(keys.SETTINGS, (romfs / keys.SETTINGS).read_bytes()))
    assert next(r for r in rows if r["__RowId"] == tcg.EVENT) == next(
        r for r in original_rows if r["__RowId"] == tcg.EVENT
    )
    original = evfl.read(
        dictionaries.decompress(keys.flow_path(MINIGAME), (romfs / keys.flow_path(MINIGAME)).read_bytes())
    ).flowchart
    assert charts[MINIGAME].events[: len(original.events)] == original.events
    assert charts[MINIGAME].entry_points[: len(original.entry_points)] == original.entry_points
    cleanup = [
        event
        for event in charts[MINIGAME].events[len(original.events) :]
        if isinstance(event, evfl.ActionEvent)
        and charts[MINIGAME].actors[event.actor].name == "PouchContentGuestPerformer"
        and charts[MINIGAME].actors[event.actor].actions[event.action] == "EventTriggerRequestDeath"
    ]
    assert cleanup and all(event.params == {"DeathReason": 4} for event in cleanup), cleanup
    before = byml.read(raw)
    after = copy.deepcopy(before)
    patch_tree(after, tcg.FILE, plan)
    prize = next(a for a in after["Actors"] if a["Hash"] == tcg.FIRST_HASH)
    assert prize["Dynamic"]["GetEventName"] == event
    assert prize["Dynamic"]["Drop__DropActor"] == plan.changes[0].new_actor
    native = next(a for a in before["Actors"] if a["Hash"] == tcg.FIRST_HASH)
    for field in ("GetEventName", "Drop__DropActor"):
        prize["Dynamic"][field] = native["Dynamic"][field]
    assert byml.same(after, before)  # Repeat, room boxes, preview and all unrelated fields stay native.
    return charts, row


def selection_choices(owned, mp, selected, stocks):
    ordinary_choice = choices(mp)
    companion_bags = {bag for _, tiers in bags.FAMILIES.values() for bag in tiers}

    def choose(actor, query, params):
        if query == "EventQueryIsGameDataBool" and params.get("GameDataName", "").startswith("IsGet."):
            return 0 if params["GameDataName"].removeprefix("IsGet.") in owned else 1
        if query == "EventQueryIsGameDataString64" and params.get("GameDataName") == bags.MESSAGE_TARGET:
            return 0 if params["Value"] == selected else 1
        if query == "EventQueryIsExistInPouch" and params.get("Actor") in companion_bags:
            return 0 if stocks.get(params["Actor"], 0) >= params["Num"] else 1
        return ordinary_choice(actor, query, params)

    return choose


def assert_selected(charts, row, family, owned, mp, *, models=False, extra_stocks=None):
    selected = CHAINS[family][-1].actor if family == "Progressive Magic" and mp > 0 else next_tier(family, owned).actor
    stocks = {actor: 1 for actor in owned} | dict(extra_stocks or {})

    choose = selection_choices(owned, mp, selected, stocks)

    trace = read_paths(
        charts,
        MINIGAME,
        row["EntryPointName"],
        {
            "ContentName": progressive_carriers.CARRIER
            if family == progressive_carriers.FAMILY
            else CHAINS[family][0].actor
        },
        choose,
        opaque=OPAQUE,
    )
    receipt_flow = progressive_models.MODEL_FLOW if models else keys.POUCH
    cores = [c for c in trace.calls if c.flow == receipt_flow and c.entry == "GetPouchContent"]
    assert len(cores) == 1 and cores[0].params == {
        "ActorName": selected,
        "IsShowNumDisplay": True,
        "IsTreasureBox": True,
        "IsGetInEvent": True,
    }, cores
    primary = [
        a
        for a in trace.actions
        if a.actor == "PouchSystemActor"
        and a.operation == "EventTriggerAddOrRemovePouchContent"
        and a.params.get("IsGetEvent") is True
    ]
    assert [(a.params["Actor"], a.params["Num"]) for a in primary] == [(selected, 1)], primary
    # Native Event82 returns from the UI before entering the bag guard at the
    # original grant boundary. UI/engine effects are not simulated by this prefix.
    # Resolve the target setter and stock tests, requiring Small -> weapon iff absent.
    handoff = next(event for event in charts[receipt_flow].events if event.name == "Event82")
    assert isinstance(handoff, evfl.SubFlowEvent) and not handoff.flowchart
    assert handoff.entry_point == "OpenRupeeUIIfNeed" and handoff.params == {
        "ActorName": evfl.Argument("ActorName"),
        "IsShowNumDisplay": evfl.Argument("IsShowNumDisplay"),
    }
    assert_bag_prefix(charts[receipt_flow], selected, stocks, after="Event82")
    assert any(a.params.get("GameDataName") == tcg.COLLECTED and a.params.get("Value") is True for a in trace.actions)


@pytest.mark.parametrize("family", CHAINS)
def test_native_first_prize_public_binding_and_finalized_receipt_keep_every_tier(native_source, romfs, family):
    charts, row = compiled_case(romfs, native_source, family)
    tiers = CHAINS[family]
    for size in range(len(tiers) + 1):
        for held in combinations(tiers, size):
            assert_selected(charts, row, family, {tier.owned for tier in held}, 0)
    if family == "Progressive Magic":
        for capacity in (240, 480):
            assert_selected(charts, row, family, set(), capacity)
    if family in ("Progressive Quiver", "Progressive Slingshot"):
        bag_family = "bow" if family == "Progressive Quiver" else "slingshot"
        for bag in bags.FAMILIES[bag_family][1]:
            assert_selected(charts, row, family, set(), 0, extra_stocks={bag: 1})


def test_native_optional_model_pass_preserves_the_same_minigame_source_and_receipt(native_source, romfs):
    family = "Progressive Hookshot"
    charts, row = compiled_case(romfs, native_source, family, models=True)
    assert_selected(charts, row, family, {CHAINS[family][0].owned}, 0, models=True)
