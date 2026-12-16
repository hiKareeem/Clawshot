"""Synthetic behavior cases and an explicitly native-derived schedule oracle; no generation or game access."""

from copy import deepcopy
from itertools import product

import pytest

from clawshot.formats import evfl
from clawshot.formats.zsdic import Dictionaries
from clawshot.patch import gamedata, owl_skips
from clawshot.patch.plan import PatchError


class Flow:
    def __init__(self, name):
        self.chart = evfl.Flowchart(name)

    def actor(self, name, operation, query=False):
        found = next((i for i, a in enumerate(self.chart.actors) if a.name == name), None)
        if found is None:
            found = len(self.chart.actors)
            self.chart.actors.append(evfl.Actor(name, params={"SyntheticBinding": {"Keep": True}}))
        actor = self.chart.actors[found]
        operations = actor.queries if query else actor.actions
        if operation not in operations:
            operations.append(operation)
        return found, operations.index(operation)

    def add(self, event):
        index = len(self.chart.events)
        self.chart.events.append(event)
        return index

    def action(self, name, actor, operation, params=None, next=evfl.NONE):
        a, op = self.actor(actor, operation)
        return self.add(evfl.ActionEvent(name, a, op, next, params))

    def switch(self, name, actor, query, cases, params=None):
        a, op = self.actor(actor, query, query=True)
        return self.add(evfl.SwitchEvent(name, a, op, cases, params))

    def chain(self, indices):
        for i, following in zip(indices, (*indices[1:], evfl.NONE), strict=True):
            self.chart.events[i].next = following
        return indices[0]

    def data(self):
        return evfl.write(evfl.EventFlowFile(self.chart.name, self.chart))


def params_for(flow, operation):
    if operation == owl_skips._RESET:
        return {
            "CameraResetPolicy": 0,
            "CameraResetInterpolateCountScale": 5.0
            if flow
            in (
                "Dm_HrlCastle_0000",
                "Dm_HrlField_0030",
            )
            else 0.0,
        }
    if operation == "EventTriggerOpenLocationUI":
        return {"LocationName": "Work/Location/HyruleCastle.game__location__Location.gyml"}
    if operation == owl_skips._BGM:
        return {"BgmName": "SyntheticOverworld", "StartType": 2}
    return {"SyntheticParameter": operation}


def demo_fixture(scene):
    builder = Flow(scene.flow)
    plan = owl_skips._DEMOS[scene.flow]
    cleanup = [builder.action(name, actor, op, params_for(scene.flow, op)) for name, actor, op in plan.keep]
    builder.chain(cleanup)
    introduction = builder.action("SyntheticIntro", "EventCamera", "EventMoveToTargetPosCamera")
    speech = [builder.action(name, scene.speaker, "EventTalk", {"ChoiceNumber": 0}) for name in scene.lines]
    departure = builder.action("SyntheticDeparture", "Npc_Kaepora", "EventPlayAS", {"ASName": "SyntheticFlight"})
    builder.chain([introduction, *speech, departure, *cleanup])
    builder.chart.entry_points = [evfl.EntryPoint(name, introduction) for name, _ in plan.entries]
    return builder


def patch(builder, scene):
    selected = gamedata.changes(gamedata.select(gamedata.load(), ["kaepora"]))
    return evfl.read(selected[scene.path](builder.data())).flowchart


def run(chart, state, entry="EntryPoint0", charts=None):
    """Execute the small synthetic contracts, including native NPC initialization/mask flag contracts."""
    charts = charts or {}

    def external(flow, point, params):
        if flow == "InitTalk":
            assert point in ("InitTalk", "Sub_InitTalk_Npc")
            # The synthetic fixture's external call represents initialization effects, not native schedule gates.
            # Actual gate domains/targets come from InitTalk in the native-derived test below.
            state["have_talked"] = state["recent_talk"] = True
            if point == "InitTalk":
                state["presentation"].append("shared talk camera")
            return 0
        if flow == "NpcCommon" and point == "CheckEquipmentMask":
            return state["mask_class"]
        if flow == "NpcCommon" and point == "Mask_Talk_Common_With_InitTalk_NotTalkMonolog":
            external("InitTalk", "InitTalk", {})
            if state["mask_class"] == 488279774:
                state["mask_flag"] = True
                return 4205900657
            if state["mask_class"] in (3745441359, 1844135360):
                if state["armor"] in {"Keaton", "Skull", "Spooky", "Bunny", "Goron", "Zora", "Gerudo"}:
                    state["mask_flag"] = True
                elif state["armor"]:
                    state["amiibo_flag"] = True
            return 4155567800
        if flow == "NpcCommon" and point == "Npc_IsConfront_WithLinkAS":
            state["presentation"].append("nod and turn")
            return 0
        if flow == "Minigame_CatchCucco":
            assert point == "CatchCucco_ResetTimeCheck"
            state["cucco_reset"] += 1
            return 0
        return run(charts[flow], state, point, charts)

    index = next(e.main_event for e in chart.entry_points if e.name == entry)
    for _ in range(500):
        if index == evfl.NONE:
            return 0
        event = chart.events[index]
        if isinstance(event, evfl.ReturnEvent):
            return event.value
        if isinstance(event, evfl.SubFlowEvent | evfl.SubFlowSwitchEvent):
            flow = event.flowchart or chart.name
            value = (
                external(flow, event.entry_point, event.params)
                if flow != chart.name
                else run(
                    chart,
                    state,
                    event.entry_point,
                    charts,
                )
            )
            index = event.next if isinstance(event, evfl.SubFlowEvent) else dict(event.cases).get(value, evfl.NONE)
            continue
        actor = chart.actors[event.actor]
        if isinstance(event, evfl.SwitchEvent):
            operation = actor.queries[event.query]
            if operation == "EventQueryTalkChoice2":
                value = state["choice"]
            elif operation == "EventQueryIsGameDataBool":
                value = 0 if state["flags"].get(event.params["GameDataName"], False) else 1
            elif operation in (
                "EventQueryAIScheduleIsOwnerSleeping",
                "EventQueryAIScheduleIsWokeUp",
                "EventQueryAIScheduleGetPosture",
            ):
                value = state[
                    {
                        "EventQueryAIScheduleIsOwnerSleeping": "sleeping",
                        "EventQueryAIScheduleIsWokeUp": "woke",
                        "EventQueryAIScheduleGetPosture": "posture",
                    }[operation]
                ]
            elif operation == "EventQueryPlayerIsEquipArmor":
                value = int(event.params["ArmorName"] != "Armor_Child_Mask_" + state["armor"])
            elif operation == "EventQueryPlayerIsEquipMask":
                value = int(not state["armor"])
            else:
                raise AssertionError(operation)
            index = dict(event.cases).get(value, evfl.NONE)
            continue
        assert isinstance(event, evfl.ActionEvent), event
        operation = actor.actions[event.action]
        params = event.params or {}
        if operation == "EventTalk":
            state["presentation"].append("offer" if params.get("ChoiceNumber") else "speech")
        elif operation in ("EventMoveToTargetPosCamera", "EventPlayAS", "EventPlayerPlayASForFlowchart"):
            state["presentation"].append(operation)
        elif operation == "EventTriggerSetGameDataBool":
            state["flags"][params["GameDataName"]] = params["Value"]
        elif operation == "EventExecuteProgressChallengeStep":
            state["quest"] = params["StepName"]
        elif operation == "EventTriggerForceSetMaskTalkFlag":
            state["mask_flag"] = params["value"]
        elif operation == "EventTriggerForceSetAmiiboMaskTalkFlag":
            state["amiibo_flag"] = params["value"]
        elif operation == "EventTriggerOpenLocationUI":
            state["visited"].append(params["LocationName"])
        elif operation == owl_skips._BGM:
            state["music"] = params["BgmName"]
        elif operation == "EventTransition":
            name = params["EventName"]
            if name in charts:
                run(charts[name], state, charts=charts)
            else:
                state["flights"].append(name)
        elif operation == "EventReserveBancChange":
            state["destination"] = params["NextBanc"]
        elif operation == "EventTraverseAroundAndWaitCreateActor":
            state["load_wait"] += 1
        elif operation == "EventEventFadeOut":
            state["fades"] += 1
        index = event.next
    raise AssertionError("synthetic flow did not terminate")


def initial(**updates):
    return {
        "flags": {},
        "presentation": [],
        "visited": [],
        "music": "SyntheticOverworld",
        "flights": [],
        "choice": 0,
        "destination": None,
        "load_wait": 0,
        "fades": 0,
        "cucco_reset": 0,
        "mask_class": 3362507297,
        "armor": "",
        "sleeping": 0,
        "woke": 0,
        "posture": 0,
        **updates,
    }


DEMOS = [s for s in owl_skips.SCENES if not s.offers and s.flow != "Dm_LostWood_0000"]


@pytest.mark.parametrize("scene", DEMOS, ids=lambda s: s.flow)
def test_every_remaining_demo_preserves_state_without_owl_presentation(scene):
    source = demo_fixture(scene)
    before, after = initial(), initial()
    run(source.chart, before)
    changed = patch(source, scene)
    run(changed, after)
    assert before.pop("presentation")
    assert after.pop("presentation") == []
    assert after == before
    assert changed.actors == source.chart.actors
    if scene.flow == "Dm_HrlCastle_0000":
        assert after["visited"] == ["Work/Location/HyruleCastle.game__location__Location.gyml"]


@pytest.mark.parametrize("scene", DEMOS, ids=lambda s: s.flow)
def test_no_other_scene_is_shortened_without_the_existing_choice(scene):
    selected = gamedata.changes(gamedata.select(gamedata.load(), []))
    assert scene.path not in selected
    state = initial()
    run(demo_fixture(scene).chart, state)
    assert "EventMoveToTargetPosCamera" in state["presentation"] and "EventPlayAS" in state["presentation"]


@pytest.mark.parametrize("scene", DEMOS, ids=lambda s: s.flow)
def test_added_gameplay_in_any_demo_is_refused_not_dropped(scene):
    source = demo_fixture(scene)
    write = source.action(
        "SyntheticNewGrantFlag",
        "GameDataActor",
        "EventTriggerSetGameDataBool",
        {"GameDataName": "SyntheticGranted", "Value": True},
        source.chart.entry_points[0].main_event,
    )
    source.chart.entry_points[0].main_event = write
    with pytest.raises(PatchError, match="unaudited.*effect"):
        patch(source, scene)


@pytest.mark.parametrize("meet_impa", [False, True])
def test_zora_owl_returns_to_the_native_conditional_quest_continuation(meet_impa):
    scene = next(s for s in DEMOS if s.flow == "Dm_ZoraRiver_0000")
    child = patch(demo_fixture(scene), scene)
    caller = Flow("SyntheticWaterCaller")
    step = caller.action("Advance", "ChallengeSystemActor", "EventExecuteProgressChallengeStep", {"StepName": "Step02"})
    query = caller.switch(
        "MeetImpa",
        "GameDataActor",
        "EventQueryIsGameDataBool",
        [(0, step)],
        {"GameDataName": "Get_StoneOfWater_MeetImpa"},
    )
    start = caller.action("Owl", "EventSystemActor", "EventTransition", {"EventName": scene.flow}, query)
    caller.chart.entry_points = [evfl.EntryPoint("EntryPoint0", start)]
    state = initial(flags={"Get_StoneOfWater_MeetImpa": meet_impa}, quest="Step01")
    run(caller.chart, state, charts={scene.flow: child})
    assert state["quest"] == ("Step02" if meet_impa else "Step01")
    assert state["presentation"] == []


def travel_fixture(scene):
    b = Flow(scene.flow)
    # These existing bindings must not be replaced by synthetic unbound actors during reduction.
    b.actor("Npc_EventStarter", "EventTalk")
    b.actor("Player_Event", "EventPlayerPlayASForFlowchart")
    b.actor("Player_Event", "EventQueryPlayerIsEquipArmor", query=True)
    end = b.add(evfl.ReturnEvent("SyntheticEnd", 0))
    destination = "KakarikoVillage_Child" if "DeathMountain" in scene.flow else "HyruleField_Child"
    reserve = b.action("SyntheticReserve", "GameSystemActor", "EventReserveBancChange", {"NextBanc": destination}, end)
    flight_names = (
        ("Dm_DeathMtTrail_0030",) * 2
        if "DeathMountain" in scene.flow
        else (
            "Dm_LakeHrl_0010",
            "Dm_LakeHrl_0011",
        )
    )
    flights = []
    for i, name in enumerate(flight_names):
        flight = b.action(
            "SyntheticFlight" + str(i), "EventSystemActor", "EventTransition", {"EventName": name}, reserve
        )
        wait = b.action(
            "SyntheticLoad" + str(i),
            "GameSystemActor",
            "EventTraverseAroundAndWaitCreateActor",
            {"IsWaitEnd": True, "IsFastLoad": True},
            flight,
        )
        cucco = b.add(
            evfl.SubFlowEvent("SyntheticClockCheck" + str(i), "Minigame_CatchCucco", "CatchCucco_ResetTimeCheck", wait)
        )
        flights.append(b.action("SyntheticFade" + str(i), "UISystemActor", "EventEventFadeOut", {"Length": 0}, cucco))
    offers = []
    for i, name in enumerate(scene.offers):
        no = b.action(
            "SyntheticDecline" + str(i),
            "Player_Event",
            "EventPlayerPlayASForFlowchart",
            {"ASCommand": "EvtTalkNo"},
            end,
        )
        choice = b.switch(
            "SyntheticChoice" + str(i), "GameSystemActor", "EventQueryTalkChoice2", [(0, flights[i]), (1, no)]
        )
        offers.append(
            b.action(name, scene.speaker, "EventTalk", {"ChoiceNumber": 2, "MessageId": "Synthetic" + str(i)}, choice)
        )
    choose = b.switch(
        "SyntheticRepeat",
        "GameDataActor",
        "EventQueryIsGameDataBool",
        [(1, offers[0]), (0, offers[1])],
        {"GameDataName": "SyntheticRepeat"},
    )
    flag = b.action(
        "SyntheticSpecial",
        "GameDataActor",
        "EventTriggerSetGameDataBool",
        {"GameDataName": "SyntheticSpecial", "Value": True},
        choose,
    )
    confrontation = b.add(
        evfl.SubFlowEvent(
            "SyntheticConfront",
            "NpcCommon",
            "Npc_IsConfront_WithLinkAS",
            flag,
            {"LinkAS": "EvtTalkYes", "NpcActor": evfl.ActorIdentifier("Npc_EventStarter")},
        )
    )
    speech = [b.action(name, scene.speaker, "EventTalk", {"ChoiceNumber": 0}) for name in scene.lines]
    b.chain([*speech, confrontation, flag])
    # Restore the flag's intended choice continuation after chaining the speech block.
    b.chart.events[flag].next = choose
    init = b.add(
        evfl.SubFlowEvent("SyntheticInit", "InitTalk", "InitTalk", speech[0], {"Arg_Greeting": 4, "Arg_Turn": 4})
    )
    mask_end = b.add(evfl.ReturnEvent("SyntheticMaskEnd", 0))
    mask = b.add(
        evfl.SubFlowSwitchEvent(
            "SyntheticMask",
            "NpcCommon",
            "Mask_Talk_Common_With_InitTalk_NotTalkMonolog",
            [(4205900657, mask_end), (4155567800, mask_end)],
            {"Arg_Turn_For_IgnoreMaskTalk": 4, "Arg_Turn_For_MaskTalk": 4},
        )
    )
    b.chart.entry_points = [
        evfl.EntryPoint("Talk", init, [init, confrontation]),
        evfl.EntryPoint("Mask_All", mask, [mask]),
    ]
    return b


TRAVEL = [s for s in owl_skips.SCENES if s.offers]


@pytest.mark.parametrize("scene", TRAVEL, ids=lambda s: s.flow)
@pytest.mark.parametrize("repeat", [False, True])
@pytest.mark.parametrize("choice", [0, 1], ids=["accept", "decline"])
def test_short_offers_preserve_flags_declines_loading_fades_and_both_native_flights(scene, repeat, choice):
    source = travel_fixture(scene)
    before = initial(choice=choice, flags={"SyntheticRepeat": repeat})
    after = deepcopy(before)
    run(source.chart, before, "Talk")
    changed = patch(source, scene)
    run(changed, after, "Talk")
    before.pop("presentation")
    assert after.pop("presentation") == ["offer"]
    assert after == before
    assert after["flags"]["SyntheticSpecial"] is True
    assert after["have_talked"] and after["recent_talk"]
    assert after["load_wait"] == after["fades"] == after["cucco_reset"] == (1 if choice == 0 else 0)
    if choice == 0:
        assert after["destination"] == (
            "KakarikoVillage_Child" if "DeathMountain" in scene.flow else "HyruleField_Child"
        )
        assert after["flights"] == (
            ["Dm_DeathMtTrail_0030"]
            if "DeathMountain" in scene.flow
            else [
                "Dm_LakeHrl_0011" if repeat else "Dm_LakeHrl_0010",
            ]
        )
    else:
        assert after["destination"] is None and after["flights"] == []
    for a, old in zip(changed.actors, source.chart.actors, strict=True):
        assert (a.name, a.params, a.argument_name, a.entry_point) == (
            old.name,
            old.params,
            old.argument_name,
            old.entry_point,
        )


@pytest.mark.parametrize(
    "mask_class,armor",
    [
        (3362507297, ""),
        (488279774, "Truth"),
        *((3745441359, armor) for armor in ("Keaton", "Skull", "Spooky", "Bunny", "Goron", "Zora", "Gerudo")),
        *((1844135360, armor) for armor in ("Amiibo1", "Amiibo0", "OtherMask")),
    ],
)
def test_mask_and_amiibo_flags_survive_without_shared_camera_or_dialogue(mask_class, armor):
    scene = TRAVEL[0]
    source = travel_fixture(scene)
    before = initial(mask_class=mask_class, armor=armor)
    after = deepcopy(before)
    run(source.chart, before, "Mask_All")
    changed = patch(source, scene)
    run(changed, after, "Mask_All")
    before.pop("presentation")
    assert after.pop("presentation") == []
    assert after == before
    assert after["have_talked"] and after["recent_talk"]


@pytest.mark.parametrize("scene", TRAVEL, ids=lambda s: s.flow)
def test_default_settings_leave_native_npc_presentation_untouched(scene):
    settings = gamedata.load()
    selected = gamedata.changes(gamedata.select(settings, gamedata.defaults(settings)))
    assert scene.path not in selected
    state = initial(choice=1)
    run(travel_fixture(scene).chart, state, "Talk")
    assert "shared talk camera" in state["presentation"]
    assert "speech" in state["presentation"]
    assert "EventPlayerPlayASForFlowchart" in state["presentation"]
    assert state["flights"] == [] and state["flags"]["SyntheticSpecial"] is True


def schedule_signature(chart, start, initialization):
    """Normalize actual switch edges, stopping only at the given native initialization call."""

    def target(index):
        if index == evfl.NONE:
            return "end"
        event = chart.events[index]
        if isinstance(event, evfl.SubFlowEvent):
            assert event.entry_point == initialization, event
            return "initialize"
        assert isinstance(event, evfl.SwitchEvent), event
        actor = chart.actors[event.actor]
        assert actor.name == "Npc_EventStarter", actor
        return actor.queries[event.query]

    pending, seen, switches = [start], set(), {}
    while pending:
        index = pending.pop()
        if index == evfl.NONE or index in seen:
            continue
        seen.add(index)
        query = target(index)
        if query == "initialize":
            continue
        event = chart.events[index]
        row = {"params": event.params, "cases": sorted((value, target(next)) for value, next in event.cases)}
        assert query not in switches or switches[query] == row
        switches[query] = row
        pending.extend(next for _, next in event.cases)
    return target(start), switches


@pytest.mark.dump
def test_native_schedule_cases_and_flag_routes_match_the_replacement(romfs):
    # No copied native fixture or independently guessed cardinality: read this build's actual control flow.
    path = "Event/EventFlow/InitTalk.bfevfl.zs"
    native = evfl.read(Dictionaries.from_romfs(romfs).decompress(path, (romfs / path).read_bytes())).flowchart
    native_start = next(entry.main_event for entry in native.entry_points if entry.name == "InitTalk")
    root, expected = schedule_signature(native, native_start, "InitTalk_NoMaskTalk")
    scene = TRAVEL[0]
    changed = patch(travel_fixture(scene), scene)
    changed_start = next(entry.main_event for entry in changed.entry_points if entry.name == "ClawshotKaeporaInit")
    assert schedule_signature(changed, changed_start, "Sub_InitTalk_Npc") == (root, expected)

    queries = tuple(expected)
    domains = [tuple(value for value, _ in expected[query]["cases"]) for query in queries]
    state_keys = {
        "EventQueryAIScheduleIsOwnerSleeping": "sleeping",
        "EventQueryAIScheduleIsWokeUp": "woke",
        "EventQueryAIScheduleGetPosture": "posture",
    }
    for values in product(*domains):
        results = dict(zip(queries, values, strict=True))
        cursor = root
        visited = set()
        while cursor not in ("initialize", "end"):
            assert cursor not in visited, results
            visited.add(cursor)
            cursor = dict(expected[cursor]["cases"]).get(results[cursor], "end")
        eligible = cursor == "initialize"
        for entry in ("Talk", "Mask_All"):
            state = initial(choice=1, **{state_keys[query]: value for query, value in results.items()})
            run(changed, state, entry)
            assert state.get("have_talked", False) is eligible, (entry, results, state)
            assert state.get("recent_talk", False) is eligible, (entry, results, state)
            assert state["presentation"] == (["offer"] if entry == "Talk" else [])
