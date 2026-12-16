"""Play the serialized, source-bound chest receipts without a dump or a game."""

import copy
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path

import pytest
from test_key_bindings import GET_TEXT, ITEMS, PRESENTATION, KeyRun, key_analysis, key_sources

from clawshot.formats import byml, evfl
from clawshot.patch import bags, events, keys, ocarina, progressive, progressive_models, scene_handoff
from clawshot.patch.plan import PatchError
from clawshot.patch.progressive_carriers import CARRIER as BOMB_CONTENT
from clawshot.patch.progressive_carriers import FAMILY as BOMB
from clawshot.progressive import CHAINS, next_tier

BOMB_ACTORS = {20: "Item_BombBag_Small", 30: "Item_BombBag_Medium", 40: "Item_BombBag_Large"}
MAGIC = "Progressive Magic"
MP_MAX = "PlayerStatus.MPMax"
TARGET = "UI_MessageTargetActorName"
OWNED = {tier.actor: tier.owned for chain in CHAINS.values() for tier in chain}
PLAYER = "Player_Event"
GUEST = "PouchContentGuestPerformer"
BIND = "EventTriggerModelBindForItemGetDemo"
ROTATE = "EventPlayAS"
WINDOW = "EventTriggerSetForGetWindow"
CREATE = "EventCreateShowItemFromActorFileName"
IGNITE = "EventIgnitionShowItem"
DELETE = "EventDeleteShowItem"
TALK = "EventTalk"
GRANT = "EventTriggerAddOrRemovePouchContent"
POPUP = "EventTriggerRequestOpenPickUpWindow"
TRANSITION = "EventTransition"
TREASURE = "GetPouchContentByActorNameForTreasureBox"
PICKUP = "GetPouchContentByActorNameForShowPickUpWindow"
DISPLAY = "DisplayGetByActorName"
SUB_CALLS = (evfl.SubFlowEvent, evfl.SubFlowSwitchEvent)
PLAYER_BINDING = {"ExceptionalBindType": 4, "BindTargetActorNameComponent": "Player"}
GUEST_ACTIONS = (
    "EventTriggerSetModelLodManual",
    "EventTriggerPlayerNoHit",
    BIND,
    ROTATE,
    "EventTriggerInvalidateShadow",
)
NATIVE_PRESENTATION = PRESENTATION | {
    "EventTriggerTBoxRequestCancelSleepActorHolderData",
    "EventTriggerSoundStartFanfare",
    "EventEffectStartGetItem",
    "EventPlayerPlayASForFlowchart",
}
MIDO = "KokiriForest_TreasureBox_NaviChatOff"
SOURCES = (keys.SMALL, keys.BIG, MIDO)
REQUESTS = tuple((source, family) for source in SOURCES for family in CHAINS)
STALE_TARGET = "Item_Hookshot"
INDEPENDENT_GRANT = "SyntheticIndependentBombBagGrant"
AFTER_RECEIPT = "SyntheticReceiptNotYetReturned"
STORY_COMPLETE = "SyntheticRetainedStoryComplete"
NO_INSTRUMENT = "SyntheticMissingSceneInstrument"


def guest_steps(chart, continuation):
    """Native-shaped holder cleanup, guest setup, bind and animation before the chest receipt."""
    holder, cleanup = keys._operation(
        chart, "TreasureBox_EventStarter", "actions", "EventTriggerTBoxRequestCancelSleepActorHolderData"
    )
    guest = len(chart.actors)
    chart.actors.append(evfl.Actor(GUEST, actions=list(GUEST_ACTIONS)))
    first = len(chart.events)
    chart.events.extend(
        [
            evfl.ActionEvent("Event56", holder, cleanup, first + 1),
            evfl.ActionEvent("Event91", guest, 0, first + 2, {"LodLevel": 0}),
            evfl.ActionEvent("Event83", guest, 1, first + 3),
            evfl.ActionEvent("Event10", guest, 2, first + 4, {"ActorName": PLAYER, "InstanceName": "", "BoneName": ""}),
            evfl.ActionEvent("Event34", guest, 3, first + 5, {"ASName": "Rotate_GetDemo", "IsWaitEnd": False}),
            evfl.ActionEvent("Event63", guest, 4, continuation),
        ]
    )
    return first


def model_sources():
    """Extend the key fixtures with the big/small guest lifecycle and small chest's two receipts."""
    documents, rows = key_sources()
    small = documents[keys.SMALL].flowchart
    grant = next(i for i, event in enumerate(small.events) if event.name == "Grant")
    popup = small.events[grant].next
    gate, choice, show = range(len(small.events), len(small.events) + 3)
    content = evfl.Argument("ContentName")
    small.actors.append(evfl.Actor(PLAYER, actions=["EventPlayerPlayASForFlowchart"], params=dict(PLAYER_BINDING)))
    player = len(small.actors) - 1
    small.actors.extend(
        evfl.Actor(name)
        for name in ("PouchSystemActor", "TreasureBox_EventStarter", "SoundSystemActor", "EventEffectEmitter")
    )
    pouch = documents[keys.POUCH].flowchart
    treasure = pouch.entry_point(TREASURE)
    pouch.entry_points.append(evfl.EntryPoint(PICKUP, treasure.main_event, list(treasure.sub_flow_events)))
    data_actor, bool_query = keys._operation(small, "GameDataActor", "queries", "EventQueryIsBool")
    pouch_actor, capacity = keys._operation(small, "PouchSystemActor", "queries", "EventQueryCanAddToPorch")
    display = show + 1
    small.events.extend(
        [
            evfl.SwitchEvent(
                "Event17", pouch_actor, capacity, [(0, choice), (1, choice), (2, display)], {"Actor": content}
            ),
            evfl.SwitchEvent(
                "Event6", data_actor, bool_query, [(0, grant), (1, show)], {"BoolValue": evfl.Argument("IsMiniGame")}
            ),
            evfl.SubFlowEvent("Event5", keys.POUCH, PICKUP, popup, {"ActorName": content}),
            evfl.SubFlowEvent("FullPouch", keys.POUCH, DISPLAY, popup, {"ActorName": content}),
        ]
    )
    guest = guest_steps(small, gate)
    opening = len(small.events)
    small.events.append(
        evfl.ActionEvent("Event4", player, 0, guest, {"ASCommand": "DemoOpenTreasureBoxWithKick", "IsWaitEnd": True})
    )
    sound, fanfare = keys._operation(small, "SoundSystemActor", "actions", "EventTriggerSoundStartFanfare")
    effect, start_effect = keys._operation(small, "EventEffectEmitter", "actions", "EventEffectStartGetItem")
    small.events.extend(
        [
            evfl.ActionEvent("Event85", effect, start_effect, opening, {"ActorName": content}),
            evfl.ActionEvent("Event35", sound, fanfare, opening + 1, {"ActorName": content}),
        ]
    )
    point = small.entry_point("Success_")
    point.main_event = opening + 2
    point.sub_flow_events = sorted(
        i for i in keys._reachable(small, point.main_event) if isinstance(small.events[i], SUB_CALLS)
    )
    # The transitioned ordinary/minigame chest passes its actual IsMiniGame argument to Success_.
    for event in small.events:
        if isinstance(event, evfl.SubFlowEvent) and event.entry_point == "Success_":
            event.params["IsMiniGame"] = evfl.Argument("IsMiniGame")
    big = documents[keys.BIG].flowchart
    generic_grant = next(i for i, event in enumerate(big.events) if event.name == "Event90")
    big.events[generic_grant].next = next(i for i, event in enumerate(big.events) if event.name == "Event21")
    dispatch = big.events[big.entry_point("Success").main_event]
    next_node = guest_steps(big, generic_grant)
    dispatch.cases = [(value, next_node if target == generic_grant else target) for value, target in dispatch.cases]
    return documents, rows


@dataclass(frozen=True)
class Compiled:
    bindings: dict
    flows: dict
    rows: list
    analyzed: list
    data: dict


def decoded(bindings, data):
    return Compiled(
        bindings,
        {
            Path(path).name.removesuffix(".bfevfl.zs"): evfl.read(value)
            for path, value in data.items()
            if path.startswith("Event/EventFlow/")
        },
        byml.read(data[keys.SETTINGS]),
        byml.read(data[keys.ANALYZED]),
        data,
    )


def compile_receipts(documents, rows, analyzed, requests):
    data = {keys.flow_path(name): evfl.write(doc) for name, doc in documents.items()}
    data.update({keys.SETTINGS: byml.write(rows), keys.ANALYZED: byml.write(analyzed)})
    bindings, transforms = progressive.compile_bindings(documents, rows, analyzed, requests)
    data.update({path: transform(data[path]) for path, transform in transforms.items()})
    return decoded(bindings, data)


def present(plain, requests, *, enabled):
    transforms, new_files = progressive_models.compile_experiment(
        plain.flows, plain.rows, plain.analyzed, requests, enabled=enabled
    )
    data = dict(plain.data)
    data.update({path: transform(data[path]) for path, transform in transforms.items()})
    assert not set(new_files) & data.keys()
    data.update({path: file.data for path, file in new_files.items()})
    return decoded(plain.bindings, data)


@pytest.fixture(scope="module")
def plain():
    documents, rows = model_sources()
    return compile_receipts(documents, rows, key_analysis(rows), REQUESTS)


def model_requests(compiled, requests):
    return {compiled.bindings[request].event: request[1] for request in requests}


@pytest.fixture(scope="module")
def all_models(plain):
    return present(plain, model_requests(plain, REQUESTS), enabled=True)


@pytest.fixture(scope="module", params=[False, True], ids=["model-off", "model-on"])
def bomb_output(request, plain):
    selected = (binding for binding in REQUESTS if binding[1] == BOMB)
    return request.param, present(plain, model_requests(plain, selected), enabled=request.param)


class ModelRun(KeyRun):
    """Run a registered chest and its real subflow/transition shape; log presentation and grants separately."""

    def __init__(self, output, content, *, minigame=False):
        super().__init__(output.flows, output.rows, output.analyzed, content)
        self.minigame = minigame
        self.state.update({TARGET: STALE_TARGET, MP_MAX: 0})
        self.log = []
        self.receipt = []
        self.models = []
        self.guest = []
        self.pending = []
        self.shown = []

    def event(self, name):
        row = self.rows[name]
        flow = Path(row["FlowchartFileName"]).stem
        if self.active:
            assert name in self.active[1]["ChildEventList"], name
        previous = self.active
        self.active = (flow, self.analyzed[name])
        self.entry(flow, row["EntryPointName"], {"ContentName": self.content, "IsMiniGame": self.minigame})
        self.active = previous

    def entry(self, flow, name, arguments):
        if self.active and flow != self.active[0]:
            assert flow in self.active[1]["SubFlowList"], (flow, name)
        chart = self.documents[flow].flowchart
        index = chart.entry_point(name).main_event
        while index != evfl.NONE:
            event = chart.events[index]
            if isinstance(event, evfl.ReturnEvent):
                return event.value
            params = {
                key: arguments[str(value)] if isinstance(value, evfl.Argument) else value
                for key, value in (event.params or {}).items()
            }
            if isinstance(event, SUB_CALLS):
                called = event.flowchart or flow
                self.log.append(("call", called, event.entry_point, params))
                result = self.entry(called, event.entry_point, params)
                if isinstance(event, evfl.SubFlowSwitchEvent):
                    index = dict(event.cases)[result]
                    continue
            elif isinstance(event, evfl.SwitchEvent):
                operation = chart.actors[event.actor].queries[event.query]
                self.log.append(("query", flow, operation, params))
                index = dict(event.cases)[self.answer(operation, params)]
                continue
            else:
                actor = chart.actors[event.actor]
                operation = actor.actions[event.action]
                self.log.append(("action", actor.name, operation, params))
                self.perform(operation, actor.name, params)
            index = event.next

    def answer(self, operation, params):
        match operation:
            case "EventQueryIsGameDataBool":
                return 0 if self.state.get(params["GameDataName"], False) else 1
            case "EventQueryIsGameDataInt":
                current, expected = self.state[params["GameDataName"]], params["Value"]
                return 0 if current < expected else 1 if current == expected else 2
            case "EventQueryIsGameDataString64":
                return 0 if self.state.get(params["GameDataName"], "") == params["Value"] else 1
            case "EventQueryIsBool":
                return 0 if params["BoolValue"] else 1
            case "EventQueryIsExistInPouch":
                return 0 if self.stock.get(params["Actor"], 0) >= params["Num"] else 1
            case "EventQueryCanAddToPorch":
                return 2 if self.stock.get(params["Actor"], 0) else 0
            case "EventQueryTreasureBoxIsDungeonCommonItemInside":
                items = list(ITEMS.values())
                return items.index(params["ActorName"]) if params["ActorName"] in items else len(items)
        raise AssertionError((operation, params))

    def perform(self, operation, actor, params):
        if operation == WINDOW:
            # The setter is only an observation. No canonical ownership or UI target is manufactured here.
            self.windows.append(params["Actor"])
        elif operation == TALK:
            message = params["MessageId"]
            self.messages.append(message)
            self.receipt.append((TALK, message, tuple(self.shown), self.state[TARGET]))
        elif operation == GRANT:
            item = params["Actor"]
            self.pouch.append(item)
            self.stock[item] = self.stock.get(item, 0) + params["Num"]
            if item in OWNED and params["Num"] > 0:
                self.state[f"IsGet.{OWNED[item]}"] = True
            if params.get("IsSetMessageTargetActorName"):
                self.state[TARGET] = item
            self.receipt.append((GRANT, item, tuple(self.shown), self.state[TARGET]))
        elif operation == POPUP:
            self.pickups.append(params["ActorName"])
            self.receipt.append((POPUP, params["ActorName"], tuple(self.shown), self.state[TARGET]))
        elif operation == CREATE:
            assert not self.pending and not self.shown
            self.pending.append(params["Actor"])
            self.models.append((CREATE, params["Actor"]))
        elif operation == IGNITE:
            assert params["ASCommand"] == "Rotate_GetDemo"
            self.shown.append(self.pending.pop())
            self.models.append((IGNITE, self.shown[-1]))
        elif operation == DELETE:
            self.models.append((DELETE, self.shown.pop()))
        elif operation == TRANSITION:
            self.event(params["EventName"])
        elif operation in {"EventTriggerSetGameDataBool", "EventTriggerSetGameDataString64"}:
            self.state[params["GameDataName"]] = params["Value"]
            self.writes.append((params["GameDataName"], params["Value"]))
        elif actor == GUEST:
            self.guest.append(operation)
        else:
            assert operation in NATIVE_PRESENTATION, (actor, operation)


def actions(run):
    return [(actor, operation, params) for kind, actor, operation, params in run.log if kind == "action"]


def assert_show_item(run, selected, *, enabled, prior_target=STALE_TARGET):
    displayed = (selected,) if enabled else ()
    assert run.receipt[: len(GET_TEXT)] == [(TALK, text, displayed, prior_target) for text in GET_TEXT]
    assert (GRANT, selected, displayed, selected) in run.receipt
    assert run.receipt[-1] == (POPUP, selected, (), selected)
    assert not run.shown and not run.pending
    assert run.models == ([(operation, selected) for operation in (CREATE, IGNITE, DELETE)] if enabled else [])
    expected_guest = [operation for operation in GUEST_ACTIONS if not enabled or operation not in {BIND, ROTATE}]
    assert run.guest == expected_guest
    if not enabled:
        return
    played = actions(run)
    operations = [operation for _, operation, _ in played]
    first_text = operations.index(TALK)
    assert operations[first_text - 3 : first_text] == [WINDOW, CREATE, IGNITE]
    assert played[first_text - 2] == (PLAYER, CREATE, {"Actor": selected, "IsWaitEnd": True})
    assert operations.index(GRANT) < operations.index(DELETE) < operations.index(POPUP)
    # The show-item call itself must receive the already-selected actor without another query.
    create = next(i for i, entry in enumerate(run.log) if entry[2] == CREATE)
    assert run.log[create - 1][0] == "call"
    assert run.log[create - 1][3] == {"ActorName": selected}
    assert run.log[create - 2][:3] == ("action", "PouchSystemActor", WINDOW)
    assert [entry[:3] for entry in run.log[create + 1 : create + 3]] == [
        ("action", PLAYER, IGNITE),
        ("action", "SystemTextNPC", TALK),
    ]


def assert_bomb_receipt(run, capacity, enabled, *, prior_target=STALE_TARGET):
    selected = BOMB_ACTORS[capacity]
    assert run.pouch == run.windows == run.pickups == [selected]
    assert run.messages == GET_TEXT
    assert [params for _, operation, params in actions(run) if operation == GRANT] == [
        {"Num": 1, "Actor": selected, "IsSetMessageTargetActorName": True}
    ]
    assert not [(key, value) for key, value in run.writes if key.startswith("IsGet.") or key == TARGET]
    assert_show_item(run, selected, enabled=enabled, prior_target=prior_target)


def test_first_second_third_bomb_chests_grant_20_30_40_from_observed_ownership(bomb_output):
    enabled, output = bomb_output
    run = ModelRun(output, BOMB_CONTENT)
    for source, capacity in zip(SOURCES, (20, 30, 40), strict=True):
        before = {flag for flag, value in run.state.items() if flag.startswith("IsGet.") and value}
        target = run.state[TARGET]
        # Carry only game state between distinct sources; every receipt assertion is per opening.
        run.event(output.bindings[source, BOMB].event)
        assert_bomb_receipt(run, capacity, enabled, prior_target=target)
        after = {flag for flag, value in run.state.items() if flag.startswith("IsGet.") and value}
        assert after - before == {f"IsGet.{BOMB_ACTORS[capacity]}"}
        for history in (
            run.log,
            run.receipt,
            run.models,
            run.guest,
            run.pouch,
            run.windows,
            run.pickups,
            run.messages,
            run.writes,
        ):
            history.clear()
    assert run.stock == dict.fromkeys(BOMB_ACTORS.values(), 1)


@pytest.mark.parametrize(
    ("held", "expected"),
    [
        pytest.param(20, 30, id="starting-small-30"),
        pytest.param(30, 40, id="starting-medium-40"),
        pytest.param(40, 40, id="capped-40"),
    ],
)
def test_bomb_chest_upgrades_from_starting_ownership(bomb_output, held, expected):
    enabled, output = bomb_output
    run = ModelRun(output, BOMB_CONTENT)
    run.state[f"IsGet.{BOMB_ACTORS[held]}"] = True
    run.stock[BOMB_ACTORS[held]] = 1
    run.event(output.bindings[keys.SMALL, BOMB].event)
    assert_bomb_receipt(run, expected, enabled)
    assert run.state[f"IsGet.{BOMB_ACTORS[held]}"] is True
    assert run.state[f"IsGet.{BOMB_ACTORS[expected]}"] is True


def test_bomb_receipt_stays_fixed_when_an_independent_grant_changes_ownership_after_selection(bomb_output):
    enabled, output = bomb_output
    pouch = copy.deepcopy(output.flows[keys.POUCH])
    chart = pouch.flowchart
    actor, grant = keys._operation(chart, "PouchSystemActor", "actions", GRANT)
    chart.entry_points.append(evfl.EntryPoint(INDEPENDENT_GRANT, len(chart.events)))
    chart.events.append(evfl.ActionEvent(INDEPENDENT_GRANT, actor, grant, params={"Actor": BOMB_ACTORS[30], "Num": 1}))
    output = decoded(output.bindings, output.data | {keys.flow_path(keys.POUCH): evfl.write(pouch)})

    class ConcurrentGrantRun(ModelRun):
        def perform(self, operation, actor, params):
            if operation == TRANSITION:
                # Inject an actual add after the root selected its wrapper, before the chest's get window.
                previous = self.active
                self.active = None
                self.entry(keys.POUCH, INDEPENDENT_GRANT, {})
                self.active = previous
                assert self.state[f"IsGet.{BOMB_ACTORS[30]}"] is True
            super().perform(operation, actor, params)

    run = ConcurrentGrantRun(output, BOMB_CONTENT)
    run.state[f"IsGet.{BOMB_ACTORS[20]}"] = True
    run.event(output.bindings[keys.BIG, BOMB].event)
    assert run.pouch.pop(0) == BOMB_ACTORS[30]
    assert run.receipt.pop(0) == (GRANT, BOMB_ACTORS[30], (), STALE_TARGET)
    external = next(i for i, entry in enumerate(run.log) if entry[:3] == ("action", "PouchSystemActor", GRANT))
    assert any(
        kind == "query" and params.get("GameDataName") == f"IsGet.{BOMB_ACTORS[20]}"
        for kind, _, _, params in run.log[:external]
    )
    assert not [
        entry
        for entry in run.log[external + 1 :]
        if entry[0] == "query" and entry[3].get("GameDataName", "").startswith("IsGet.")
    ]
    del run.log[external]
    assert_bomb_receipt(run, 30, enabled)


@pytest.mark.parametrize("minigame", [False, True], ids=["pickup-window", "treasure-box"])
def test_selected_model_uses_only_the_receipt_the_small_chest_takes(bomb_output, minigame):
    enabled, output = bomb_output
    run = ModelRun(output, BOMB_CONTENT, minigame=minigame)
    run.event(output.bindings[keys.SMALL, BOMB].event)
    assert_bomb_receipt(run, 20, enabled)
    calls = [(name, params) for kind, _, name, params in run.log if kind == "call" and name in {TREASURE, PICKUP}]
    assert calls == [(TREASURE if minigame else PICKUP, {"ActorName": BOMB_ACTORS[20]})]


@pytest.mark.parametrize("source", SOURCES)
@pytest.mark.parametrize("family", [family for family in CHAINS if family != BOMB])
def test_other_progressive_families_keep_receipt_parity_for_each_ownership_subset(plain, all_models, source, family):
    tiers = CHAINS[family]
    event = plain.bindings[source, family].event
    for size in range(len(tiers) + 1):
        for held in combinations(tiers, size):
            expected = next_tier(family, {tier.owned for tier in held}).actor
            before, run = (ModelRun(output, tiers[0].actor) for output in (plain, all_models))
            for execution in (before, run):
                execution.state.update({f"IsGet.{tier.owned}": True for tier in held})
                execution.event(event)
            assert run.windows == before.windows == [expected]
            assert run.pouch == before.pouch == [expected]
            assert run.pickups == before.pickups == [expected]
            assert run.messages == before.messages == GET_TEXT
            assert (run.state, run.writes, run.stock) == (before.state, before.writes, before.stock)
            assert_show_item(before, expected, enabled=False)
            assert_show_item(run, expected, enabled=True)


@pytest.mark.parametrize("capacity", [0, 24, 48])
def test_enabled_magic_model_uses_native_capacity_without_meter_ownership(all_models, capacity):
    run = ModelRun(all_models, "Item_FairyBless_MP")
    run.state[MP_MAX] = capacity
    run.event(all_models.bindings[keys.SMALL, MAGIC].event)
    expected = "Item_FairyBless_MPDouble" if capacity else "Item_FairyBless_MP"
    assert run.windows == run.pouch == run.pickups == [expected]
    assert_show_item(run, expected, enabled=True)


@pytest.mark.parametrize("enabled", [False, True], ids=["model-off", "model-on"])
def test_unrequested_chests_keep_their_native_guest_and_capacity_refusal(plain, enabled):
    output = present(plain, model_requests(plain, [(keys.SMALL, BOMB)]), enabled=enabled)
    if not enabled:
        assert output.data == plain.data
    else:
        assert output.data[keys.flow_path(keys.POUCH)] == plain.data[keys.flow_path(keys.POUCH)]
    for compiled in (plain, output):
        hookshot = "Item_Hookshot"
        run = ModelRun(compiled, hookshot)
        run.stock[hookshot] = 1
        run.event(keys.SMALL)
        assert run.pouch == []
        assert run.windows == run.pickups == [hookshot]
        assert run.messages == GET_TEXT
        assert {BIND, ROTATE} <= set(run.guest)
        assert run.models == []
        run = ModelRun(compiled, hookshot)
        run.state[f"IsGet.{hookshot}"] = True
        run.event(compiled.bindings[keys.SMALL, "Progressive Hookshot"].event)
        assert run.windows == run.pouch == ["Item_Longshot"]
        assert_show_item(run, "Item_Longshot", enabled=False)


def test_model_compilation_is_deterministic_and_preserves_native_callers(plain, all_models):
    assert present(plain, model_requests(plain, reversed(REQUESTS)), enabled=True).data == all_models.data
    assert set(all_models.flows) - plain.flows.keys() == {progressive_models.MODEL_FLOW}
    assert all_models.data[keys.flow_path(keys.POUCH)] == plain.data[keys.flow_path(keys.POUCH)]
    native, _ = model_sources()
    for name, before in native.items():
        after = all_models.flows[name].flowchart
        assert after.events[: len(before.flowchart.events)] == before.flowchart.events
        assert after.entry_points[: len(before.flowchart.entry_points)] == before.flowchart.entry_points
    for field in ("rows", "analyzed"):
        old = {row["__RowId"]: row for row in getattr(plain, field)}
        new = {row["__RowId"]: row for row in getattr(all_models, field)}
        requests = model_requests(plain, REQUESTS)
        assert [name for name in old if old[name] != new[name]] == [name for name in old if name in requests]


@pytest.mark.parametrize(
    ("family", "companion"),
    [("Progressive Quiver", "Item_Quiver_Small"), ("Progressive Slingshot", "Item_BulletBag_Small")],
)
@pytest.mark.parametrize("held", [None, 1, 2], ids=["no-bag", "medium", "large"])
def test_model_spans_the_finalized_weapon_grants_and_late_receipt_text(plain, family, companion, held):
    path = keys.flow_path(keys.POUCH)
    pouch = evfl.read(bags.transform(plain.data[path]))
    chart = pouch.flowchart
    text, talk = keys._operation(chart, "SystemTextNPC", "actions", TALK)
    autosave = next(node for node in chart.events if node.name == "AutoSave")
    autosave.next = len(chart.events)
    chart.events.append(evfl.ActionEvent(AFTER_RECEIPT, text, talk, params={"MessageId": AFTER_RECEIPT}))
    plain = decoded(plain.bindings, plain.data | {path: evfl.write(pouch)})
    event = plain.bindings[keys.SMALL, family].event
    modeled = present(plain, {event: family}, enabled=True)
    weapon = CHAINS[family][0].actor
    capacity = companion if held is None else CHAINS[family][held].actor
    before, run = (ModelRun(output, weapon) for output in (plain, modeled))
    for execution in (before, run):
        if held is not None:
            execution.stock[capacity] = 1
            execution.state[f"IsGet.{capacity}"] = True
        execution.event(event)
    assert run.pouch == before.pouch == ([companion, weapon] if held is None else [weapon])
    assert run.stock == before.stock == {capacity: 1, weapon: 1}
    assert run.messages == before.messages == [*GET_TEXT, AFTER_RECEIPT]
    assert run.receipt == [
        (kind, value, () if kind == POPUP else (weapon,), target) for kind, value, _, target in before.receipt
    ]
    assert_show_item(run, weapon, enabled=True)


def retained_source(source, native_entry, *, scene_helper=False):
    """Author chest then continuation, with the same registered source and native-style handoff."""
    documents, rows = model_sources()
    analyzed = key_analysis(rows)
    flow, entry = source.flow.split(":")
    assert flow not in documents
    chart = evfl.Flowchart(flow, [evfl.Actor("GameDataActor"), evfl.Actor("EventSystemActor")], [], [])
    documents[flow] = evfl.EventFlowFile(flow, chart)
    story_actor, write_story = keys._operation(chart, "GameDataActor", "actions", "EventTriggerSetGameDataBool")
    event_actor, transition = keys._operation(chart, "EventSystemActor", "actions", TRANSITION)
    native = "SyntheticStoryContinuation"
    chart.events.extend(
        [
            evfl.SubFlowEvent("OpenChest", "NaviChat", "PlayDemo", 1),
            evfl.ActionEvent(
                "ContinueStory",
                event_actor,
                transition,
                2,
                {"EventName": native, "IsWaitEnd": True, "SpecialEventActionType": 1, "FadeInTypeEventEnd": 1},
            ),
            evfl.ActionEvent(
                "StoryState",
                story_actor,
                write_story,
                params={"GameDataName": STORY_COMPLETE, "Index": -1, "Value": True},
            ),
        ]
    )
    if scene_helper:
        scene_handoff._usable(documents[keys.POUCH].flowchart)
        chart.events[0].next = len(chart.events)
        chart.events.extend(
            [
                evfl.SubFlowSwitchEvent("OwnOcarina", keys.POUCH, scene_handoff.USABLE, [(0, 1), (1, 4)]),
                evfl.ActionEvent(
                    "MissingInstrument",
                    story_actor,
                    write_story,
                    1,
                    {"GameDataName": NO_INSTRUMENT, "Index": -1, "Value": True},
                ),
            ]
        )
    chart.entry_points.append(evfl.EntryPoint(entry, 0, [0, 3] if scene_helper else [0]))
    native_row = {"__RowId": native, "FlowchartFileName": "Work/Event/EventFlow/SyntheticNativeStory.evfc"}
    if native_entry is not None:
        native_row["EntryPointName"] = native_entry
    rows.extend(
        [
            {"__RowId": source.name, "FlowchartFileName": f"Work/Event/EventFlow/{flow}.evfc", "EntryPointName": entry},
            native_row,
        ]
    )
    analyzed.extend(
        [
            {"__RowId": source.name, "SubFlowList": ["NaviChat", keys.POUCH], "ChildEventList": [keys.BIG, native]},
            {"__RowId": native},
        ]
    )
    rows.sort(key=lambda row: row["__RowId"])
    analyzed.sort(key=lambda row: row["__RowId"])
    plain = compile_receipts(documents, rows, analyzed, [(source.name, BOMB)])
    return plain, native_row


def play_retained(output, event, native_row, instrument=None):
    class StoryRun(ModelRun):
        def event(self, name):
            if name == native_row["__RowId"]:
                assert name in self.active[1]["ChildEventList"]
                # Opaque native continuation: record its entry without inventing its body or default entry.
                self.story = (
                    tuple(self.pouch),
                    tuple(self.shown),
                    self.state[STORY_COMPLETE],
                    self.state[NO_INSTRUMENT],
                )
                return
            super().event(name)

    run = StoryRun(output, BOMB_CONTENT)
    run.state.update({STORY_COMPLETE: False, NO_INSTRUMENT: False, f"IsGet.{BOMB_ACTORS[20]}": True})
    if instrument is not None:
        run.stock[instrument] = 1
    run.event(event)
    return run


@pytest.mark.parametrize("native_entry", [None, "NativeStory"], ids=["default-entry", "named-entry"])
@pytest.mark.parametrize(
    "source",
    ["InsideGanonCastle_Get_Gauntlet_Gold", "SageOfSpirit_NaboorIsTakenAway", "SageOfWater_MelodyGet_Water"],
)
def test_retained_chest_completes_its_story_after_the_selected_receipt(source, native_entry):
    plain, continuation = retained_source(events.load()[source], native_entry)
    event = plain.bindings[source, BOMB].event
    model = present(plain, {event: BOMB}, enabled=True)
    assert next(row for row in model.rows if row["__RowId"] == continuation["__RowId"]) == continuation
    for enabled, output in ((False, plain), (True, model)):
        run = play_retained(output, event, continuation)
        assert_bomb_receipt(run, 30, enabled)
        assert run.story == ((BOMB_ACTORS[30],), (), False, False)
        assert run.state[STORY_COMPLETE] is True


@pytest.mark.parametrize("instrument", [None, ocarina.FAIRY, ocarina.TIME], ids=["no-instrument", "fairy", "time"])
def test_retained_model_chest_calls_the_real_scene_helper_and_honors_both_return_cases(instrument):
    source = events.load()["SageOfWater_MelodyGet_Water"]
    plain, continuation = retained_source(source, None, scene_helper=True)
    event = plain.bindings[source.name, BOMB].event
    model = present(plain, {event: BOMB}, enabled=True)
    assert model.data[keys.flow_path(keys.POUCH)] == plain.data[keys.flow_path(keys.POUCH)]
    for enabled, output in ((False, plain), (True, model)):
        run = play_retained(output, event, continuation, instrument)
        assert_bomb_receipt(run, 30, enabled)
        checked = [
            (flow, params["Actor"])
            for kind, flow, operation, params in run.log
            if kind == "query" and operation == "EventQueryIsExistInPouch"
        ]
        expected = [(keys.POUCH, ocarina.TIME)]
        if instrument != ocarina.TIME:
            expected.append((keys.POUCH, ocarina.FAIRY))
        assert checked == expected
        assert run.story == ((BOMB_ACTORS[30],), (), False, instrument is None)
        assert run.state[STORY_COMPLETE] is True


@pytest.mark.parametrize("fault", ["literal-argument-name", "wrong-argument", "extra-parameter", "continuation"])
def test_model_refuses_a_changed_fixed_actor_forwarder(plain, fault):
    pouch = copy.deepcopy(plain.flows[keys.POUCH])
    chart = pouch.flowchart
    event = plain.bindings[keys.SMALL, BOMB].event
    run = ModelRun(plain, BOMB_CONTENT, minigame=True)
    run.event(event)
    entries = {entry.name for entry in chart.entry_points} - {TREASURE, PICKUP, DISPLAY}
    receipt = next(name for kind, flow, name, _ in run.log if kind == "call" and flow == keys.POUCH and name in entries)
    call = chart.events[chart.entry_point(receipt).main_event]
    if fault == "literal-argument-name":
        call.params["ActorName"] = "ActorName"
    elif fault == "wrong-argument":
        call.params["ActorName"] = evfl.Argument("ContentName")
    elif fault == "extra-parameter":
        call.params["IsMiniGame"] = False
    else:
        call.next = next(i for i, node in enumerate(chart.events) if node.name == "AutoSave")
    broken = decoded(plain.bindings, plain.data | {keys.flow_path(keys.POUCH): evfl.write(pouch)})
    with pytest.raises(PatchError, match="ActorName forwarder"):
        present(broken, {event: BOMB}, enabled=True)


@pytest.mark.parametrize("all_families", [False, True], ids=["bomb-only", "all-families"])
@pytest.mark.parametrize("literal_window", [False, True], ids=["bonus-helper", "bonus-and-unused-window"])
def test_selected_model_receipt_has_no_unregistered_unrelated_pouch_dependencies(all_families, literal_window):
    from test_event_registration import changed_dependencies, checked_entries

    from clawshot.patch import progressive_bonus

    documents, rows = model_sources()
    flow = "SyntheticScaleSource"
    source = evfl.Flowchart(
        flow,
        [],
        [evfl.SubFlowEvent("Bonus", keys.POUCH, TREASURE, params={"ActorName": "Item_Scale_Silver"})],
        [evfl.EntryPoint("Give", 0, [0])],
    )
    documents[flow] = evfl.EventFlowFile(flow, source)
    rows.append({"__RowId": flow, "FlowchartFileName": f"Work/Event/EventFlow/{flow}.evfc", "EntryPointName": "Give"})
    rows.sort(key=lambda row: row["__RowId"])
    pouch = documents[keys.POUCH].flowchart
    progressive_bonus.guard_grants(source, pouch, {"Bonus": "Item_Scale_Silver"})
    bonus_entry = source.events[0].entry_point
    if literal_window:
        actor, action = keys._operation(pouch, "PouchSystemActor", "actions", WINDOW)
        index = len(pouch.events)
        pouch.events.append(evfl.ActionEvent("UnusedLiteralWindow", actor, action, params={"Actor": BOMB_ACTORS[20]}))
        pouch.entry_points.append(evfl.EntryPoint("UnusedLiteralReceipt", index))
    requests = REQUESTS if all_families else [(keys.SMALL, BOMB)]
    before = {name: copy.deepcopy(document.flowchart) for name, document in documents.items()}
    plain = compile_receipts(documents, rows, key_analysis(rows), requests)
    modeled = present(plain, model_requests(plain, requests), enabled=True)
    assert modeled.data[keys.flow_path(keys.POUCH)] == plain.data[keys.flow_path(keys.POUCH)]
    assert (keys.POUCH, bonus_entry) in checked_entries(before, rows)
    after = {name: document.flowchart for name, document in modeled.flows.items()}
    # Compare against the native-shaped input, not the already-compiled OFF output:
    # rebinding a source otherwise hides a now-orphaned unchanged Snapshot entry.
    unchecked = changed_dependencies(before, after) - checked_entries(after, modeled.rows)
    assert not unchecked, sorted(unchecked)


def test_another_registered_caller_keeps_its_original_snapshot_and_native_presentation(plain):
    event = plain.bindings[keys.SMALL, BOMB].event
    original = next(row for row in plain.rows if row["__RowId"] == event)
    analysis = next(row for row in plain.analyzed if row["__RowId"] == event)
    alias = "SyntheticOtherReceipt"
    shared = decoded(
        plain.bindings,
        plain.data
        | {
            keys.SETTINGS: byml.write(
                sorted([*plain.rows, original | {"__RowId": alias}], key=lambda row: row["__RowId"])
            ),
            keys.ANALYZED: byml.write(
                sorted([*plain.analyzed, analysis | {"__RowId": alias}], key=lambda row: row["__RowId"])
            ),
        },
    )
    modeled = present(shared, {event: BOMB}, enabled=True)
    other = ModelRun(modeled, BOMB_CONTENT)
    other.event(alias)
    assert_bomb_receipt(other, 20, False)
    selected = ModelRun(modeled, BOMB_CONTENT)
    selected.event(event)
    assert_bomb_receipt(selected, 20, True)
