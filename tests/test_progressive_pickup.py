"""A progressive copy at a world pickup: the tier is picked in the shared get flows before the get window, the
pickup's own add is skipped, and every other pickup runs as before (plan task 15: 4.1, 4.2, A15.1)."""

import copy
from itertools import combinations

import pytest
from test_songs import write_romfs
from test_t1a_receipt import FLOW_NAMES, TARGET, flow

from clawshot.formats import evfl
from clawshot.patch import keys, ocarina, ocarina_pickup, progressive_pickup
from clawshot.patch.plan import PatchError
from clawshot.progressive import CHAINS, next_tier

FIRST = ("Progressive Strength", "Progressive Quiver", "Progressive Slingshot")
MAGIC = "Progressive Magic"


def meter_flow(name):
    """``flow`` with what the game's ``Dm_SY_Get`` runs between the own add and the pick-up window: a check of the
    pickup's tag that opens the magic meter first (a call of the flow's own ``MPOpen``)."""
    chart = flow(name)
    chart.actors[0].queries.append("EventQueryCheckTagOnPouchActor")
    chart.actors[1].actions.append("EventTriggerOpenMeter")
    tag, call, opened = len(chart.events), len(chart.events) + 1, len(chart.events) + 2
    chart.events += [
        evfl.SwitchEvent("Tag", 0, 0, [(0, 3), (1, call)]),
        evfl.SubFlowEvent("Open", "", "MPOpen", 3),
        evfl.ActionEvent("Opened", 1, 1, evfl.NONE),
    ]
    chart.events[2].next = tag
    chart.entry_points[0].sub_flow_events.append(call)
    chart.entry_points.append(evfl.EntryPoint("MPOpen", opened))
    return chart


def patched(name, families=tuple(CHAINS), source=flow):
    chart = source(name)
    progressive_pickup.patch_dispatch(chart, families)
    document = evfl.EventFlowFile(name, flowchart=chart)
    again = evfl.read(evfl.write(document))
    assert again == document
    return again.flowchart


def run(chart, own, owned=frozenset(), mp_max=0, tag=0, before=None):
    """Walk ``chart`` from its entry for a pickup whose pouch name is ``own``: what was granted and shown, in order.
    ``before``: the name the pickup taken before this one left as the message target."""
    seen = {"grants": [], "own_adds": 0, "windows": [], "cleanup": 0, "autosaves": 0, "target": before, "meter": []}
    pending = None
    entry = chart.entry_point("Pickup")
    at = entry.main_event
    for _ in range(200):
        if at == evfl.NONE:
            return seen
        event = chart.events[at]
        if isinstance(event, evfl.SubFlowEvent):
            assert at in entry.sub_flow_events, f"{event.name}: a call the entry point does not list"
            if event.entry_point == "MPOpen":
                seen["meter"].append(len(seen["grants"]))  # after how many grants the meter opened
                at = event.next
                continue
            assert (event.flowchart, event.entry_point) == (keys.POUCH, progressive_pickup.GRANT_ENTRY), event
            assert set(event.params) == {"ActorName"}
            seen["grants"].append(event.params["ActorName"])
            seen["target"] = event.params["ActorName"]
            at = event.next
            continue
        actor = chart.actors[event.actor]
        if isinstance(event, evfl.SwitchEvent):
            query, params = actor.queries[event.query], event.params
            if query == "EventQueryCheckTagOnPouchActor":
                at = dict(event.cases)[tag]
                continue
            assert actor.name == "GameDataActor" and params["Index"] == -1
            if query == "EventQueryIsGameDataString64":
                assert params["GameDataName"] == TARGET
                answer = 0 if seen["target"] == params["Value"] else 1
            elif query == "EventQueryIsGameDataBool":
                answer = 0 if params["GameDataName"].removeprefix("IsGet.") in owned else 1
            else:
                assert query == "EventQueryIsGameDataInt", event
                assert (params["GameDataName"], params["Value"]) == ("PlayerStatus.MPMax", 0)
                answer = 0 if mp_max < 0 else 1 if mp_max == 0 else 2
            at = dict(event.cases)[answer]
            continue
        action = actor.actions[event.action]
        if action == "EventTriggerSetOwnNameToMessage":
            # The game stores the name late: a query right after this step still reads the pickup before (run wp39a,
            # BBender 2026-12-21: each chain pickup was told by the one taken before it).
            pending = own
        elif action == "EventWait":
            assert actor.name == "EventSystemActor" and event.params == {"Frames": 3, "IsWaitEnd": True}
            seen["target"], pending = (pending, None) if pending else (seen["target"], None)
        elif action == "EventTriggerAddOwnToPouch":
            seen["own_adds"] += 1
            seen["grants"].append(own)
        elif action == "EventTriggerRequestOpenPickUpWindow":
            if pending:
                seen["target"], pending = pending, None
            shown = event.params["ActorName"]
            seen["windows"].append(own if isinstance(shown, evfl.Argument) else shown)
        elif action == "EventGoOffstageForUser":
            seen["cleanup"] += 1
        elif action == "EventTriggerRequestAutoSave":
            seen["autosaves"] += 1
        at = event.next
    raise AssertionError((chart.name, at, seen))


def subsets(tiers):
    for size in range(len(tiers) + 1):
        for held in combinations(tiers, size):
            yield {tier.owned for tier in held}


@pytest.mark.parametrize("name", FLOW_NAMES)
@pytest.mark.parametrize("family", CHAINS)
def test_every_ownership_case_gives_the_next_tier_once_in_text_and_grant(name, family):
    """A15.1: no tier owned, a middle tier, the top tier, a higher tier without its first; 4.1 and 4.2."""
    chart = patched(name)
    tiers = CHAINS[family]
    for owned in subsets(tiers):
        expected = next_tier(family, owned).actor
        for own in dict.fromkeys((tiers[0].actor, tiers[0].owned)):
            seen = run(chart, own, owned)
            assert seen["grants"] == [expected], (family, sorted(owned), own)
            assert seen["windows"] == [expected]
            assert seen["own_adds"] == 0
            assert (seen["cleanup"], seen["autosaves"]) == (1, 1)


def test_the_named_cases_of_a_first_chain_and_the_top_tier():
    chart = patched("Dm_SY_Get")
    bracelet, silver, gold = (tier.owned for tier in CHAINS["Progressive Strength"])
    cases = {
        (): "Item_Gauntlet_Goron",
        (bracelet,): "Item_Gauntlet_Silver",
        (bracelet, silver): "Item_Gauntlet_Gold",
        (bracelet, silver, gold): "Item_Gauntlet_Gold",
        (silver, gold): "Item_Gauntlet_Goron",
    }
    for owned, expected in cases.items():
        assert run(chart, "Item_Gauntlet_Goron", set(owned))["grants"] == [expected]
    assert run(chart, "Item_Hookshot", {"Item_Longshot"})["grants"] == ["Item_Longshot"]


@pytest.mark.parametrize("name", FLOW_NAMES)
def test_the_pickup_taken_before_does_not_decide_this_one(name):
    """Run wp39a: the third Strength copy after a Silver grant was left to the game, and the Magic copy after it was
    given the Golden Gauntlets. The dispatch reads the name only once the game has stored it."""
    chart = patched(name)
    bracelet, silver, _ = (tier.owned for tier in CHAINS["Progressive Strength"])
    seen = run(chart, "Item_Gauntlet_Goron", {bracelet, silver}, before="Item_Gauntlet_Silver")
    assert (seen["grants"], seen["windows"], seen["own_adds"]) == (["Item_Gauntlet_Gold"], ["Item_Gauntlet_Gold"], 0)
    seen = run(chart, "Item_FairyBless_MP", {bracelet, silver}, before="Item_Gauntlet_Goron")
    assert seen["grants"] == seen["windows"] == ["Item_FairyBless_MP"]
    seen = run(chart, "Item_Boomerang", before="Item_Hookshot")
    assert (seen["grants"], seen["own_adds"]) == (["Item_Boomerang"], 1)


@pytest.mark.parametrize("name", FLOW_NAMES)
@pytest.mark.parametrize(("mp_max", "expected"), [(0, "Item_FairyBless_MP"), (24, "Item_FairyBless_MPDouble")])
def test_magic_capacity_from_another_source_counts_as_the_first_meter(name, mp_max, expected):
    seen = run(patched(name), "Item_FairyBless_MP", set(), mp_max)
    assert seen["grants"] == seen["windows"] == [expected]


@pytest.mark.parametrize("name", FLOW_NAMES)
@pytest.mark.parametrize("own", ["Item_Boomerang", "Item_Longshot", "Item_Gauntlet_Silver", "Obj_Heart_Piece"])
def test_another_pickup_runs_the_native_path_unchanged(name, own):
    """Only a chain's first tier is a progressive pickup; a higher tier's own name is not dispatched."""
    assert run(patched(name), own) == run(flow(name), own)
    assert run(patched(name), own)["own_adds"] == 1


@pytest.mark.parametrize("name", FLOW_NAMES)
def test_only_the_given_families_are_dispatched_and_their_order_does_not_matter(name):
    chart = patched(name, ["Progressive Hookshot", MAGIC])
    assert run(chart, "Item_Hookshot", {"Item_Hookshot"})["grants"] == ["Item_Longshot"]
    assert run(chart, "Item_Wallet_Medium", {"Item_Wallet_Medium"}) == run(flow(name), "Item_Wallet_Medium")
    assert chart == patched(name, [MAGIC, "Progressive Hookshot", MAGIC])


@pytest.mark.parametrize("name", FLOW_NAMES)
def test_the_native_nodes_are_kept_and_one_changes_its_next(name):
    native, chart = flow(name), patched(name)
    changed = [i for i, event in enumerate(native.events) if chart.events[i] != event]
    assert [native.events[i].name for i in changed] == ["Name"]
    kept = copy.deepcopy(chart.events[changed[0]])
    kept.next = native.events[changed[0]].next
    assert kept == native.events[changed[0]]
    assert [(entry.name, entry.main_event) for entry in chart.entry_points] == [("Pickup", 0)]
    added = chart.events[len(native.events) :]
    calls = [len(native.events) + i for i, event in enumerate(added) if isinstance(event, evfl.SubFlowEvent)]
    assert chart.entry_points[0].sub_flow_events == calls  # one named grant per tier of every chain, each listed
    assert len(calls) == sum(len(tiers) for tiers in CHAINS.values())
    assert added and all(event.name.startswith(progressive_pickup.PREFIX) for event in added)
    assert len({event.name for event in chart.events}) == len(chart.events)


@pytest.mark.parametrize("name", FLOW_NAMES)
def test_what_the_flow_runs_between_its_add_and_its_window_runs_for_the_picked_tier(name):
    """The game opens the magic meter there for a pickup with that tag; a chain pickup keeps it, after its grant."""
    native, chart = meter_flow(name), patched(name, source=meter_flow)
    assert chart.events[: len(native.events)] == [
        event if event.name != "Name" else chart.events[1] for event in native.events
    ]
    for tag in (0, 1):
        for mp_max, tier in ((0, "Item_FairyBless_MP"), (24, "Item_FairyBless_MPDouble")):
            seen = run(chart, "Item_FairyBless_MP", set(), mp_max, tag)
            assert (seen["grants"], seen["windows"], seen["own_adds"]) == ([tier], [tier], 0)
            assert seen["meter"] == ([1] if tag else [])
            assert (seen["cleanup"], seen["autosaves"]) == (1, 1)
        assert run(chart, "Item_Boomerang", tag=tag) == run(native, "Item_Boomerang", tag=tag)
    entry = chart.entry_point("Pickup")
    reached = keys._reachable(chart, entry.main_event)
    assert sorted(entry.sub_flow_events) == [
        i for i in sorted(reached) if isinstance(chart.events[i], evfl.SubFlowEvent)
    ]
    assert chart.entry_point("MPOpen") == native.entry_point("MPOpen")


def test_a_window_that_does_not_follow_the_own_add_is_refused():
    chart = flow("Dm_SY_Get")
    chart.events[2].next = 4  # the own add skips the window
    with pytest.raises(PatchError, match="does not follow the own add"):
        progressive_pickup.patch_dispatch(chart, ["Progressive Hookshot"])


@pytest.mark.parametrize("name", FLOW_NAMES)
def test_a_flow_that_is_not_the_expected_shape_is_refused(name):
    chart = flow(name)
    progressive_pickup.patch_dispatch(chart, ["Progressive Hookshot"])
    with pytest.raises(PatchError, match="already"):
        progressive_pickup.patch_dispatch(chart, ["Progressive Hookshot"])
    for broken, match in ((1, "SetOwnNameToMessage"), (2, "AddOwnToPouch"), (3, "RequestOpenPickUpWindow")):
        chart = flow(name)
        chart.events[broken] = evfl.ActionEvent("Other", 0, 3, chart.events[broken].next)
        with pytest.raises(PatchError, match=match):
            progressive_pickup.patch_dispatch(chart, ["Progressive Hookshot"])
    with pytest.raises(PatchError, match="Progressive Sword"):
        progressive_pickup.patch_dispatch(flow(name), ["Progressive Sword"])
    with pytest.raises(PatchError, match="no progressive"):
        progressive_pickup.patch_dispatch(flow(name), [])


@pytest.fixture
def romfs(tmp_path, zsdic_pack):
    from test_ocarina import fixture as pouch_fixture

    native = {}
    for name in FLOW_NAMES:
        native[keys.flow_path(name)] = evfl.write(evfl.EventFlowFile(name, flowchart=flow(name)))
    for name in ("GetPouchContent", "Dm_SY_GetInEvent", "Dm_Kokiri_0155", "Dm_MelodyGet_Time"):
        chart = pouch_fixture()
        chart.name = name
        native[keys.flow_path(name)] = evfl.write(evfl.EventFlowFile(name, flowchart=chart))
    write_romfs(tmp_path, zsdic_pack, native)
    return tmp_path, native


def test_no_family_changes_no_file(romfs):
    assert progressive_pickup.changes(romfs[0], []) == {}


def test_changes_patch_both_flows_and_refuse_another_source(romfs):
    root, native = romfs
    changes = progressive_pickup.changes(root, ["Progressive Scale", "Progressive Hookshot"])
    assert sorted(changes) == sorted(keys.flow_path(name) for name in FLOW_NAMES)
    assert changes.keys() == progressive_pickup.changes(root, ["Progressive Hookshot", "Progressive Scale"]).keys()
    for name in FLOW_NAMES:
        path = keys.flow_path(name)
        written = changes[path](native[path])
        assert written == progressive_pickup.changes(root, ["Progressive Hookshot", "Progressive Scale"])[path](
            native[path]
        )
        chart = evfl.read(written).flowchart
        assert chart == patched(name, ["Progressive Hookshot", "Progressive Scale"])
        other = evfl.write(evfl.EventFlowFile("Other", flowchart=flow("Other")))
        with pytest.raises(PatchError, match="source changed"):
            changes[path](other)


@pytest.mark.parametrize("name", FLOW_NAMES)
def test_the_dispatch_composes_after_the_ocarina_receipt_and_before_the_keep_time_guard(romfs, name):
    """A seed with ocarina pickups patches the same two flows first; a chain pickup then skips the receipt with the
    own add, and an ocarina still gets it."""
    root, native = romfs
    path = keys.flow_path(name)
    receipt = ocarina_pickup.receipt_changes(root)
    dispatch = progressive_pickup.changes(root, list(CHAINS), prior_changes=(receipt,))
    keep_time = ocarina.changes(root, prior_changes=(receipt, dispatch))
    data = native[path]
    for step in (receipt, dispatch, keep_time):
        if path in step:
            data = step[path](data)
    chart = evfl.read(data).flowchart
    receipt_only = evfl.read(receipt[path](native[path])).flowchart
    assert chart.events[2].next == receipt_only.events[2].next  # the own add still leads into the receipt
    names = [event.name for event in chart.events]
    assert any(n.startswith(ocarina_pickup.RECEIPT_PREFIX) for n in names)
    assert any(n.startswith(progressive_pickup.PREFIX) for n in names)
    settle = chart.events[chart.events[1].next]  # from the name latch: the wait, then a Hookshot with one owned
    assert settle.params == {"Frames": progressive_pickup.SETTLE_FRAMES, "IsWaitEnd": True}
    at, steps = settle.next, 0
    while not isinstance(chart.events[at], evfl.SubFlowEvent):
        event = chart.events[at]
        assert isinstance(event, evfl.SwitchEvent), event
        params = event.params
        hit = params.get("Value") == "Item_Hookshot" or params["GameDataName"] == "IsGet.Item_Hookshot"
        at = dict(event.cases)[0 if hit else 1]
        steps += 1
        assert steps < 100
    assert chart.events[at].params == {"ActorName": "Item_Longshot"}


def test_a_seed_dispatches_only_the_chains_it_places_at_a_world_pickup():
    kinds = {"chest": "Chest", "rupee": "Rupee", "heart": "BossHeart", "piece": "Freestanding", "gift": "NPC"}
    kinds["token"] = "Token"
    placed = progressive_pickup.placed
    assert placed({"chest": "Progressive Hookshot", "gift": "Progressive Scale", "rupee": "Boomerang"}, kinds) == ()
    assert placed({"token": MAGIC, "rupee": "Progressive Hookshot", "heart": MAGIC}, kinds) == (
        "Progressive Hookshot",
        MAGIC,
    )
    assert placed({"piece": "Progressive Wallet", "elsewhere": "Progressive Scale"}, kinds) == ("Progressive Wallet",)
