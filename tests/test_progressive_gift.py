"""A progressive copy at a gift (world-pickups plan task 15, W29): the step's own grant gives the next tier.

Synthetic flows only: a hand-over callee, a source that calls it and a source that adds to the pouch itself. A small
interpreter walks the changed flows for every ownership case.
"""

import copy
from itertools import combinations

import pytest

from clawshot.census.gifts import DIRECT, Gift
from clawshot.formats import evfl
from clawshot.patch import gifts, progressive_gift
from clawshot.patch.plan import PatchError
from clawshot.progressive import CHAINS, next_tier

CALLEE, SOURCE = "NpcCommon", "Npc_Test"
HANDOVER = "NpcCommon_HandOver"
ADD = "EventTriggerAddOrRemovePouchContent"
SHOW = "EventCreateShowItemFromActorFileName"
MAGIC = "Progressive Magic"


def callee():
    """``NpcCommon_HandOver {ReveiveItem, Num}``: show the item, then call the flow's own giving entry."""
    return evfl.Flowchart(
        CALLEE,
        [evfl.Actor("Npc", actions=[SHOW]), evfl.Actor("PouchSystemActor", actions=[ADD])],
        [
            evfl.ActionEvent("Event0", 0, 0, 1, {"Actor": evfl.Argument("ReveiveItem")}),
            evfl.SubFlowEvent(
                "Event1", "", "Give", params={"ActorName": evfl.Argument("ReveiveItem"), "Num": evfl.Argument("Num")}
            ),
            evfl.ActionEvent(
                "Event2", 1, 0, evfl.NONE, {"Actor": evfl.Argument("ActorName"), "Num": evfl.Argument("Num")}
            ),
        ],
        [evfl.EntryPoint(HANDOVER, 0, [1]), evfl.EntryPoint("Give", 2)],
    )


def source(first: str, *, game_data: str = "full"):
    """Two entries: ``Talk`` hands ``first`` over through the callee, ``Direct`` adds it to the pouch itself; each then
    sets a flag. ``game_data``: the flow's ``GameDataActor`` has the Bool query (full), lacks it (bare) or is absent
    (none; the flag steps then belong to another actor)."""
    actors = [evfl.Actor("PouchSystemActor", actions=[ADD]), evfl.Actor("Npc", actions=["EventTriggerTalk", "Done"])]
    if game_data != "none":
        queries = ["EventQueryIsGameDataBool"] if game_data == "full" else []
        actors.append(evfl.Actor("GameDataActor", actions=["EventTriggerSetGameDataBool"], queries=queries))
    return evfl.Flowchart(
        SOURCE,
        actors,
        [
            evfl.ActionEvent("Event0", 1, 0, 1, {"MessageId": "Talk_00"}),
            evfl.SubFlowEvent("Event1", CALLEE, HANDOVER, 2, {"ReveiveItem": first, "Num": 1}),
            evfl.ActionEvent("Event2", 1, 1, evfl.NONE, {"Flag": "Given"}),
            evfl.SwitchEvent("Event3", 1, 0, [(0, 4), (1, 5)], {}),
            evfl.ActionEvent("Event4", 0, 0, 5, {"Actor": first, "Num": 1, "IsGetEvent": True}),
            evfl.ActionEvent("Event5", 1, 1, evfl.NONE, {"Flag": "Given"}),
        ],
        [evfl.EntryPoint("Talk", 0, [1]), evfl.EntryPoint("Direct", 3)],
    )


def step(event: str, first: str, call: str, param: str) -> Gift:
    return Gift(f"{SOURCE}/{event}", "npc_gift", SOURCE, "", ("Talk",), event, call, param, first, "")


def handover_step(first):
    return step("Event1", first, f"{CALLEE}:{HANDOVER}", "ReveiveItem")


def direct_step(first):
    return step("Event4", first, DIRECT, "Actor")


class Run:
    """Walk ``entry`` of ``flow`` over ``charts`` with ``owned`` IsGet names: what was shown, added and flagged."""

    def __init__(self, charts, owned, mp_max=0):
        self.charts, self.owned, self.mp_max = charts, owned, mp_max
        self.shown, self.added, self.flags, self.steps = [], [], [], 0

    def call(self, flow, entry, params):
        chart = self.charts[flow]
        point = chart.entry_point(entry)
        self.walk(chart, point.main_event, params, set(point.sub_flow_events))

    def walk(self, chart, at, frame, calls):
        def value(raw):
            return frame[str(raw)] if isinstance(raw, evfl.Argument) else raw

        while at != evfl.NONE:
            self.steps += 1
            assert self.steps < 500
            event = chart.events[at]
            if isinstance(event, evfl.SubFlowEvent):
                assert at in calls, f"{chart.name}/{event.name}: a call its entry point does not list"
                params = {key: value(raw) for key, raw in (event.params or {}).items()}
                self.call(event.flowchart or chart.name, event.entry_point, params)
                at = event.next
            elif isinstance(event, evfl.SwitchEvent):
                actor = chart.actors[event.actor]
                query = actor.queries[event.query] if actor.name == "GameDataActor" else ""
                if query == "EventQueryIsGameDataBool":
                    answer = 0 if event.params["GameDataName"].removeprefix("IsGet.") in self.owned else 1
                elif query == "EventQueryIsGameDataInt":
                    answer = 2 if self.mp_max > 0 else 1
                else:
                    answer = 0
                at = dict(event.cases)[answer]
            else:
                actor = chart.actors[event.actor]
                action = actor.actions[event.action]
                if action == ADD:
                    self.added.append((value(event.params["Actor"]), value(event.params["Num"])))
                elif action == SHOW:
                    self.shown.append(value(event.params["Actor"]))
                elif action == "Done":
                    self.flags.append(event.params["Flag"])
                at = event.next


def ownerships(family):
    tiers = CHAINS[family]
    for size in range(len(tiers) + 1):
        for held in combinations(tiers, size):
            yield {tier.owned for tier in held}


def patched(family, *, game_data="full"):
    first = CHAINS[family][0].actor
    charts = {CALLEE: callee(), SOURCE: source(first, game_data=game_data)}
    wanted = {handover_step(first): family, direct_step(first): family}
    for name, chart in charts.items():
        progressive_gift.patch(chart, name, wanted)
    return charts


@pytest.mark.parametrize("family", list(CHAINS))
def test_a_hand_over_shows_and_gives_the_next_tier_once_in_every_ownership_case(family):
    charts = patched(family)
    for owned in ownerships(family):
        run = Run(charts, owned)
        run.call(SOURCE, "Talk", {})
        tier = next_tier(family, owned).actor
        assert (run.shown, run.added, run.flags) == ([tier], [(tier, 1)], ["Given"]), sorted(owned)


@pytest.mark.parametrize("family", list(CHAINS))
@pytest.mark.parametrize("game_data", ["full", "bare", "none"])
def test_a_direct_add_gives_the_next_tier_once_in_every_ownership_case(family, game_data):
    charts = patched(family, game_data=game_data)
    for owned in ownerships(family):
        run = Run(charts, owned)
        run.call(SOURCE, "Direct", {})
        assert (run.added, run.flags) == ([(next_tier(family, owned).actor, 1)], ["Given"]), sorted(owned)


def test_magic_at_a_gift_takes_the_double_meter_once_any_magic_is_held():
    charts = patched(MAGIC)
    for entry in ("Talk", "Direct"):
        run = Run(charts, set(), mp_max=24)
        run.call(SOURCE, entry, {})
        assert [actor for actor, _ in run.added] == ["Item_FairyBless_MPDouble"]


def test_a_call_keeps_its_step_and_callee_and_lists_each_tiers_call_in_its_entry_point():
    family = "Progressive Strength"
    first = CHAINS[family][0].actor
    native = source(first)
    charts = {CALLEE: callee(), SOURCE: source(first)}
    for name, chart in charts.items():
        progressive_gift.patch(chart, name, {handover_step(first): family})
    assert charts[CALLEE] == callee()
    chart = charts[SOURCE]
    assert chart.actors == native.actors
    assert chart.events[1:6] == native.events[1:]  # the step itself: the first tier's call, its next unchanged
    assert chart.events[0].next >= 6  # the one way in now asks first
    copies = [(i, e) for i, e in enumerate(chart.events) if i >= 6 and isinstance(e, evfl.SubFlowEvent)]
    assert [(e.flowchart, e.entry_point, e.next, e.params) for _, e in copies] == [
        (CALLEE, HANDOVER, 2, {"ReveiveItem": tier.actor, "Num": 1}) for tier in CHAINS[family][1:]
    ]
    assert chart.entry_points == [
        evfl.EntryPoint("Talk", 0, [1, *(i for i, _ in copies)]),
        evfl.EntryPoint("Direct", 3),
    ]


def test_the_direct_add_keeps_its_step_and_every_way_in_goes_through_the_selector():
    family = "Progressive Hookshot"
    first = CHAINS[family][0].actor
    native = source(first)
    chart = source(first)
    progressive_gift.patch(chart, SOURCE, {direct_step(first): family})
    assert chart.events[4] == native.events[4]  # the step itself: the first tier's grant, its next unchanged
    assert chart.entry_points == native.entry_points
    assert [e for i, e in enumerate(chart.events[:6]) if i != 3] == [e for i, e in enumerate(native.events) if i != 3]
    assert dict(chart.events[3].cases)[1] == 5 and dict(chart.events[3].cases)[0] >= 6
    longshot = [e for e in chart.events[6:] if isinstance(e, evfl.ActionEvent)]
    assert [(e.params, e.next) for e in longshot] == [({"Actor": "Item_Longshot", "Num": 1, "IsGetEvent": True}, 5)]


def test_changed_flows_write_and_read_back():
    for family in CHAINS:
        for game_data in ("full", "none"):
            for chart in patched(family, game_data=game_data).values():
                file = evfl.EventFlowFile(chart.name, chart)
                assert evfl.read(evfl.write(file)) == file


def test_refusals_name_the_step():
    family = "Progressive Hookshot"
    first = CHAINS[family][0].actor
    with pytest.raises(PatchError, match="Item_Boomerang"):  # the gift writer has not put the first tier there
        progressive_gift.patch(source("Item_Boomerang"), SOURCE, {handover_step(first): family})
    with pytest.raises(PatchError, match="Item_Boomerang"):
        progressive_gift.patch(source("Item_Boomerang"), SOURCE, {direct_step(first): family})
    with pytest.raises(PatchError, match="not the NpcCommon:Missing step"):
        progressive_gift.patch(
            source(first), SOURCE, {step("Event1", first, f"{CALLEE}:Missing", "ReveiveItem"): family}
        )
    with pytest.raises(PatchError, match="not the PouchSystemActor"):  # a call where the census saw a pouch add
        progressive_gift.patch(source(first), SOURCE, {step("Event1", first, DIRECT, "ReveiveItem"): family})
    with pytest.raises(PatchError, match="expected one such event"):
        progressive_gift.patch(source(first), SOURCE, {step("Event99", first, DIRECT, "Actor"): family})
    with pytest.raises(PatchError, match="not a progressive chain"):
        progressive_gift.patch(source(first), SOURCE, {handover_step(first): "Boomerang"})
    twice = source(first)
    progressive_gift.patch(twice, SOURCE, {direct_step(first): family})
    with pytest.raises(PatchError, match="already there"):
        progressive_gift.patch(twice, SOURCE, {direct_step(first): family})


def test_shapes_name_what_a_play_must_show():
    first = CHAINS["Progressive Hookshot"][0].actor
    assert progressive_gift.shape(handover_step(first), source(first)) == f"{CALLEE}:{HANDOVER}"
    assert progressive_gift.shape(handover_step(first), source(first, game_data="none")) == (
        f"{CALLEE}:{HANDOVER}+actor"
    )
    assert progressive_gift.shape(direct_step(first), source(first)) == DIRECT
    assert progressive_gift.shape(direct_step(first), source(first, game_data="bare")) == DIRECT + "+query"
    assert progressive_gift.shape(direct_step(first), source(first, game_data="none")) == DIRECT + "+actor"


# ---------------------------------------------------------------------------------------------------------------
# The gift writer


def change(first, *steps):
    return gifts.GiftChange(gifts.Rule("Test Gift", gifts.REWRITE), steps, first)


def test_the_gift_writer_specializes_a_chain_after_its_own_edits():
    family = "Progressive Bomb Bag"
    first = CHAINS[family][0].actor
    native = handover_step("Item_Boomerang")
    changes = [change(first, native)]
    tiered = {"Test Gift": family}
    assert gifts.flows_changed(changes) == [SOURCE]
    charts = {CALLEE: callee(), SOURCE: source("Item_Boomerang")}
    for name, chart in charts.items():
        gifts.patch_flowchart(chart, name, changes, tiered)
    for owned in ownerships(family):
        run = Run(charts, owned)
        run.call(SOURCE, "Talk", {})
        tier = next_tier(family, owned).actor
        assert (run.shown, run.added) == ([tier], [(tier, 1)])
    assert charts[CALLEE] == callee()
    plain = source("Item_Boomerang")
    gifts.patch_flowchart(plain, SOURCE, changes)  # without a chain: the first tier as a fixed item, as before
    fixed = source("Item_Boomerang")
    fixed.events[1].params["ReveiveItem"] = first
    assert plain == fixed


def test_gifts_whose_shape_is_not_played_exclude_every_chain():
    spec = {
        "locations": {
            "Played Gift": {"type": "NPC"},
            "Unplayed Gift": {"type": "NPC", "excluded_items": ("Boomerang",)},
            "Some Chest": {"type": "Chest"},
        }
    }
    shapes = {"Played Gift": ("A:Give",), "Unplayed Gift": ("A:Give", "B:Other")}
    out = gifts.restrict_progressive(spec, shapes, admitted={"A:Give": "played"})
    assert "excluded_items" not in out["locations"]["Played Gift"]
    assert out["locations"]["Unplayed Gift"]["excluded_items"] == ("Boomerang", *CHAINS)
    assert out["locations"]["Some Chest"] == {"type": "Chest"}
    assert gifts.restrict_progressive(spec, shapes, admitted={})["locations"]["Played Gift"]["excluded_items"] == tuple(
        CHAINS
    )


def test_a_gift_type_location_the_gift_step_does_not_write_excludes_every_chain():
    """A trade source is shuffled but written by the trade writers, which pick no tier: no shape, so no chain."""
    spec = {
        "locations": {
            "Played Gift": {"type": "NPC"},
            "Trade Source": {"type": "NPC"},
            "Trade Scene": {"type": "Cutscene", "excluded_items": ("Boomerang",)},
            "Some Chest": {"type": "Chest"},
        }
    }
    out = gifts.restrict_progressive(spec, {"Played Gift": ("A:Give",)}, admitted={"A:Give": "played"})
    assert "excluded_items" not in out["locations"]["Played Gift"]
    assert out["locations"]["Trade Source"]["excluded_items"] == tuple(CHAINS)
    assert out["locations"]["Trade Scene"]["excluded_items"] == ("Boomerang", *CHAINS)
    assert out["locations"]["Some Chest"] == {"type": "Chest"}


def test_a_gift_shape_is_admitted_only_with_its_played_row():
    """W72 (BBender): one played gift admits its shape; the seven played ones, each citing its run and row."""
    from clawshot.settings import CATALOG
    from clawshot.world.load import load_spec

    shapes = CATALOG["progressive_gifts"]["shapes"]
    assert set(shapes) == {
        "NpcCommon:NpcCommon_HandOver_NpcToPlayer_NoDisplay",
        "GetPouchContent:GetPouchContentByActorName+query",
        "GetPouchContent:GetPouchContentByActorName+actor",
        "Dm_SY_GetInEvent:GetInEvent_NotLookatObjectTurnOff",
        "PouchSystemActor.EventTriggerAddOrRemovePouchContent",
        "Dm_SY_GetInEvent:GetInEvent_Demo_NotLookatObjectEntry",
        "Dm_SY_GetInEvent:GetInEvent",
    }
    for shape, evidence in shapes.items():
        assert "BBender" in evidence and "run wp4" in evidence and " row " in evidence, shape
    assert set(gifts.GIFT_TYPES) <= set(load_spec()["native_progressive"]["destinations"])


# ---------------------------------------------------------------------------------------------------------------
# The dump: every gift step of the game takes a chain, or says why not


def _dump_outcomes(romfs):
    """Shape -> ([steps that compile], {refusal: [steps]}) over every gift step of the dump with a literal item."""
    from clawshot.census.gifts import FLOW_VERSIONS, flow_files, scan_gifts
    from clawshot.census.scan import read_romfs_byml
    from clawshot.formats import zsdic

    dicts = zsdic.Dictionaries.from_romfs(romfs)
    versions = {str(k): str(v) for k, v in read_romfs_byml(romfs, dicts, FLOW_VERSIONS)["Versions"].items()}
    files = flow_files(romfs, versions)
    native = {}

    def chart(flow):
        if flow not in native:
            path = files[flow]
            native[flow] = evfl.read(dicts.decompress(path, (romfs / path).read_bytes()))
        return copy.deepcopy(native[flow])

    outcomes = {}
    for gift in scan_gifts(romfs):
        if not gift.param or not gift.vanilla_item:
            continue  # the variable-rupee call sites name no item
        shape = progressive_gift.shape(gift, chart(gift.flow).flowchart)
        done, refused = outcomes.setdefault(shape, ([], {}))
        error = None
        for family in ("Progressive Strength", MAGIC):
            first = CHAINS[family][0].actor
            step = Gift(
                gift.id, gift.kind, gift.flow, gift.file, gift.entries, gift.event, gift.call, gift.param, first, ""
            )
            documents = {gift.flow: chart(gift.flow)}
            source = documents[gift.flow].flowchart
            event = next(e for e in source.events if e.name == gift.event)
            assert event.params[gift.param] == gift.vanilla_item, gift.id
            event.params[gift.param] = first  # as the gift writer leaves the step
            try:
                for flow, document in documents.items():
                    progressive_gift.patch(document.flowchart, flow, {step: family})
                    assert evfl.read(evfl.write(document)) == document, (gift.id, flow)
            except PatchError as refusal:
                error = str(refusal).split(": ", 1)[1]
                break
        if error is None:
            done.append(gift.id)
        else:
            refused.setdefault(error, []).append(gift.id)
    return outcomes


@pytest.mark.dump
def test_dump_every_gift_step_takes_a_chain_or_names_its_refusal(romfs):
    outcomes = _dump_outcomes(romfs)
    for shape, (done, refused) in sorted(outcomes.items()):
        print(f"{shape}: {len(done)} compile")
        for error, steps in sorted(refused.items()):
            print(f"    refused ({len(steps)}): {error}; {steps[:4]}")
    assert sum(len(done) + sum(map(len, refused.values())) for done, refused in outcomes.values()) > 100
    assert not {shape: refused for shape, (_, refused) in outcomes.items() if refused}
