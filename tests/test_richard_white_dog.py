"""Synthetic Richard return routes; no dump, native payloads or simulated follower latches."""

from dataclasses import dataclass, replace

import pytest
from test_event_registration import CALLS, checked_entries, registration_gaps

from clawshot.census.gifts import NPC_GIFT, Gift, reachable
from clawshot.formats import evfl
from clawshot.patch import gifts, richard_white_dog
from clawshot.patch.plan import PatchError

FLOW = "SubEvent_FindRichard"
PATH = f"Event/EventFlow/{FLOW}.bfevfl.zs"
TALK = "Ready_Npc_Hylia_052_Child_Talk"
NEAR = "Ready_Npc_Hylia_052_Child_Near"
NIGHT = "nightTalk_moving"
STRAY = "StrayDog"
CAMERA = "DogCamera"
CLEAR = f"{FLOW}_ClearEvent"
ENDING = f"{CLEAR}_Ending"
OWNER = "Npc_Hylia_052_Child"
RICHARD = "Animal_Dog_Richard_01"
GAME_DATA = "GameDataActor"
EXPLAINED = f"Market_{OWNER}_IsAfterFirstExplain"
BRING_DOG = f"Market_{OWNER}_BringDog"
BRING_RICHARD = f"Market_{OWNER}_BringRichard"
COMPLETED = f"{FLOW}_IsCompleted_Exp"
GO_HOME = f"Market_{OWNER}_RichardGoHome"
GOT_REWARD = f"{FLOW}_GetHeartPiece"
RANDOM_APPEAR = tuple(f"{FLOW}_RandomAppear_{i:02}" for i in range(1, 4))
THANKS = "Market_SubEvent_FindRichard_MadamSayThankyou"
FOUND_TIME = f"Market_{OWNER}_FoundRichard_ElapsedTime"
REVIVAL = f"{FLOW}_RichardRivival"
SELECT = "EventQueryGameDataCheckStrayDogTakenAway"
ADVANCE = "EventExecuteProgressChallengeStep"
SET_TIME = "EventTriggerSetDayTimeStruct"
PARTICIPATE = "EventTriggerParticipateEvent"
DISABLE = "EventStrayDogSetTakenAwayDisableAll"
WARP = "EventAIScheduleWarpToAnchor"
SIT = "EventPlayAS"
CAMERA_MOVE = "EventMoveToTargetPosCamera"
PLAYER_WARP = "EventPlayerWarpToStarterLinkAnchor"
PLAYER_LOOK = "EventTriggerPlayerLookAtObject"
TURN = "EventNPCTurnToTarget"
SPEAK = "EventTriggerBecomeSpeaker"
MESSAGE = f"EventFlowMsg/{OWNER}:"
SUCCESS = MESSAGE + "Talk_43_2"
REFUSAL = MESSAGE + "Talk_11"
HANDOVER = "NpcCommon_HandOver_NpcToPlayer_NoDisplay"
HEART = "Obj_Heart_Piece"
BOOMERANG = "Item_Boomerang"
RUPEE = "Obj_Rupee_Blue"
CALL_NAMES = (
    "Event24",
    "Event26",
    "Event34",
    "Event92",
    "Event93",
    "Event101",
    "Event103",
    "Event107",
    "Event110",
    "Event111",
    "Event133",
)
WHITE_CALLS = CALL_NAMES[8:]
DOG_ARG = "Animal_Dog_Actor"
NAME_ARG = "Animal_Dog_ActorName"
CAMERA_INSTANCE_ARG = "Animal_Dog_InstanceName"


def _dog(case):
    color, number = ("Brown", case + 1) if case < 8 else ("White", case - 7)
    return evfl.ActorIdentifier(f"Animal_Dog_{color}", f"Stray_{color}_{number:02}")


def _chart():
    """Minimal authored graph: native contract identifiers, invented staging details and short continuations."""
    entry_names = (TALK, NEAR, NIGHT, "WhichStrayDog", STRAY, CAMERA, CLEAR, ENDING)
    actors = {
        "data": evfl.Actor(GAME_DATA),
        "quest": evfl.Actor("ChallengeSystemActor"),
        "owner": evfl.Actor(OWNER),
        "starter": evfl.Actor("Npc_EventStarter"),
        "player": evfl.Actor("Player_Event"),
        "camera": evfl.Actor("EventCamera"),
        "system": evfl.Actor("EventSystemActor"),
        "richard": evfl.Actor(RICHARD),
        "stray": evfl.Actor(
            "Npc_EventStarter",
            "StrayDog(Animal_Dog_Actor)",
            DOG_ARG,
            entry_point=entry_names.index(STRAY),
        ),
        "speaker": evfl.Actor(RICHARD, "DogCamera(Animal_Dog_Actor)", DOG_ARG, entry_point=entry_names.index(CAMERA)),
    }
    actor_indices = {name: i for i, name in enumerate(actors)}
    indices, nodes = {}, {}

    def index(name):
        return indices.setdefault(name, len(indices)) if name else evfl.NONE

    def add(event):
        index(event.name)
        nodes[event.name] = event

    def slot(table, op):
        if op not in table:
            table.append(op)
        return table.index(op)

    def action(name, actor, op, then="", **params):
        add(evfl.ActionEvent(name, actor_indices[actor], slot(actors[actor].actions, op), index(then), params or None))

    def ask(name, op, cases, **params):
        add(
            evfl.SwitchEvent(
                name,
                actor_indices["data"],
                slot(actors["data"].queries, op),
                [(case, index(target)) for case, target in cases.items()],
                params or None,
            )
        )

    def call(name, target, then="", *, flow="", **params):
        add(evfl.SubFlowEvent(name, flow, target, index(then), params or None))

    def fork(name, join, *branches):
        add(evfl.ForkEvent(name, index(join), [index(branch) for branch in branches]))

    def flag(name, field, value, then):
        action(name, "data", gifts.SET_ACTION, then, GameDataName=field, Value=value, Index=-1)

    def say(name, message, then="", *, actor="owner"):
        action(name, actor, "EventTalk", then, MessageId=message, IsWaitEnd=True)

    # The authored talk root takes either original night/first-explanation continuation. The selector alone does
    # not admit a follower: the owner's original BringRichard and BringDog guards must already have admitted one.
    ask("Event115", gifts.READ_QUERY, {0: "Event4", 1: "FirstExplanation"}, GameDataName=EXPLAINED)
    call("Event4", NIGHT)
    say("FirstExplanation", "First explanation", "Event129")
    for bring_richard, bring_dog, clear, which, tail in (
        ("Event14", "Event13", "Event52", "Event217", "AfterExplained"),
        ("Event129", "Event161", "Event131", "Event165", "AfterFirst"),
    ):
        ask(bring_richard, gifts.READ_QUERY, {0: clear, 1: bring_dog}, GameDataName=BRING_RICHARD)
        ask(bring_dog, gifts.READ_QUERY, {0: which, 1: "NoFollower"}, GameDataName=BRING_DOG)
        call(clear, CLEAR)
        call(which, "WhichStrayDog", tail)
        action(tail, "system", "EventWait", Frames=4)
    say("NoFollower", "Owner still looking")
    say("Event2", "Nearby owner")

    ask("Event266", SELECT, dict(enumerate(CALL_NAMES)))
    for case, name in enumerate(CALL_NAMES):
        dog = _dog(case)
        call(name, STRAY, **{NAME_ARG: dog.name, "InstanceName": dog.secondary_name, DOG_ARG: dog})

    dog_name = evfl.Argument(NAME_ARG)
    instance = evfl.Argument("InstanceName")
    fork("Event277", "Event288", "Event278", "Event279", "Event281")
    action("Event278", "camera", CAMERA_MOVE, TargetFovy=37.5)
    action("Event279", "stray", WARP, "Event280", InstanceName="Richard_Stay", AnchorType=23, IsWaitEnd=True)
    action("Event280", "stray", SIT, ASName="SitGround")
    action("Event281", "player", PLAYER_WARP, "Event284", InstanceName="SubEvent_FindRichard_Link_Stay")
    fork("Event284", "Event285", "Event282", "Event283")
    action("Event282", "owner", TURN, Target=2)
    action("Event283", "player", PLAYER_LOOK, ActorName=dog_name, InstanceName=instance)
    add(evfl.JoinEvent("Event285"))
    add(evfl.JoinEvent("Event288", index("Event11")))
    say("Event11", MESSAGE + "Talk_12", "Event289")
    action("Event289", "owner", TURN, "Event173", ActorName=dog_name, InstanceName=instance)
    action("Event173", "owner", "EventTriggerChangeEmotion", "Event82", EmotionType=2)
    call(
        "Event82",
        CAMERA,
        "Event264",
        **{CAMERA_INSTANCE_ARG: instance, NAME_ARG: dog_name, DOG_ARG: evfl.Argument(DOG_ARG)},
    )
    call("Event264", "CameraDoF_Event_Common", "Event256", flow="Common_Camera_Pln")
    say("Event256", REFUSAL)
    action(
        "Event40",
        "camera",
        CAMERA_MOVE,
        "Event47",
        Actor1ActorName=dog_name,
        Actor1InstanceName=evfl.Argument(CAMERA_INSTANCE_ARG),
    )
    action("Event47", "speaker", SPEAK)

    flag("Event48", GO_HOME, True, "Event97")
    action("Event97", "system", "EventWait", "Event98", Frames=1)
    action("Event98", "richard", "EventTriggerAIScheduleSelectSchedule", "Event164")
    say("Event164", SUCCESS, "Event50", actor="starter")
    ask("Event50", "EventQueryIsGameDataBoolExp", {0: "Event73", 1: "Event16"}, GameDataName=COMPLETED)
    for name, reward, then in (("Event16", HEART, "Event55"), ("Event73", RUPEE, "Event152")):
        call(
            name,
            HANDOVER,
            then,
            flow="NpcCommon",
            ReveiveItem=reward,
            NpcActor=evfl.ActorIdentifier("Npc_EventStarter"),
            ASName="SyntheticHandover",
        )
    flag("Event55", GOT_REWARD, True, "Event106")
    action("Event106", "owner", TURN, "Event32", ActorName=RICHARD, InstanceName="")
    action("Event32", "quest", ADVANCE, "Event94", ChallengeName=FLOW, StepName="Complete")
    action("Event94", "richard", "EventTriggerAIScheduleSelectSchedule", "Event75")
    call("Event75", ENDING)
    action("Event77", "richard", "EventAIScheduleMoveToAnchor", "Event88", AnchorType=2)
    for name, field, then in zip(
        ("Event88", "Event89", "Event90"), RANDOM_APPEAR, ("Event89", "Event90", "Event105"), strict=True
    ):
        flag(name, field, False, then)
    flag("Event105", THANKS, True, "Event128")
    action("Event128", "data", SET_TIME, "Event91", GameDataName=FOUND_TIME)
    flag("Event91", REVIVAL, True, "Event145")
    action("Event145", "system", "EventWait", Frames=1, IsWaitEnd=True)
    action("Event152", "system", "EventWait", Frames=2)

    roots = ("Event115", "Event2", "Event14", "Event266", "Event277", "Event40", "Event48", "Event77")
    chart = evfl.Flowchart(FLOW, list(actors.values()), [nodes[name] for name in indices])
    for entry, root in zip(entry_names, roots, strict=True):
        main = indices[root]
        calls = [i for i in sorted(reachable(chart, main)) if isinstance(chart.events[i], CALLS)]
        chart.entry_points.append(evfl.EntryPoint(entry, main, calls))
    return chart


def _write(chart):
    return evfl.write(evfl.EventFlowFile(FLOW, chart))


def _node(chart, name):
    return next(node for node in chart.events if node.name == name)


@dataclass
class Talk:
    step: str
    entries: list[str]
    nodes: list[str]
    effects: list[tuple[str, evfl.ActorIdentifier | str, dict]]

    def rewards(self):
        return [params["ReveiveItem"] for _, _, params in self.effects if "ReveiveItem" in params]


def _play(chart, follower, *, explained, step="Step01"):
    """Consume emitted control flow and typed bindings, not the engine's scheduler or Dog_CurrentBringAlong."""
    run = Talk(step, [], [], [])
    inputs = {EXPLAINED: explained, BRING_RICHARD: follower == RICHARD, BRING_DOG: isinstance(follower, int)}
    budget = len(chart.events) * 3

    def enter(name, arguments):
        run.entries.append(name)
        walk(chart.entry_point(name).main_event, name, arguments)

    def walk(i, entry, arguments, stop=evfl.NONE):
        nonlocal budget
        while i not in (stop, evfl.NONE):
            budget -= 1
            assert budget >= 0, (entry, run.nodes)
            node = chart.events[i]
            run.nodes.append(node.name)
            if isinstance(node, evfl.ForkEvent):
                for branch in node.forks:
                    walk(branch, entry, arguments, node.join)
                i = node.join
                continue
            params = {
                key: arguments[str(value)] if isinstance(value, evfl.Argument) else value
                for key, value in (getattr(node, "params", None) or {}).items()
            }
            if isinstance(node, evfl.SwitchEvent):
                actor = chart.actors[node.actor]
                query = actor.queries[node.query]
                if query == SELECT:
                    # Even with a white selector result on offer, no-follower talk must not reach this query.
                    result = follower if isinstance(follower, int) else 8
                elif query == "EventQueryIsGameDataBoolExp":
                    assert params["GameDataName"] == COMPLETED
                    result = 0 if run.step == "Complete" else 1
                else:
                    assert query == gifts.READ_QUERY, (node.name, query, params)
                    result = 0 if inputs[params["GameDataName"]] else 1
                i = dict(node.cases)[result]
                continue
            if isinstance(node, evfl.SubFlowEvent):
                assert i in chart.entry_point(entry).sub_flow_events, (entry, node.name)
                if node.flowchart and node.flowchart != chart.name:
                    run.effects.append((node.entry_point, node.flowchart, params))
                else:
                    enter(node.entry_point, params)
            elif isinstance(node, evfl.ActionEvent):
                actor = chart.actors[node.actor]
                target = evfl.ActorIdentifier(actor.name, actor.secondary_name)
                if actor.argument_name:
                    assert chart.entry_points[actor.entry_point].name == entry
                    target = arguments[actor.argument_name]
                    assert isinstance(target, evfl.ActorIdentifier)
                operation = actor.actions[node.action]
                if operation == ADVANCE:
                    assert params["ChallengeName"] == FLOW
                    run.step = params["StepName"]
                run.effects.append((operation, target, params))
            else:
                assert isinstance(node, evfl.JoinEvent), node
            i = node.next

    enter(TALK, {})
    return run


def _messages(run):
    return [params["MessageId"] for op, _, params in run.effects if op == "EventTalk"]


def _writes(run):
    return [(op, params) for op, actor, params in run.effects if actor == evfl.ActorIdentifier(GAME_DATA)]


@pytest.mark.parametrize("case", range(8, 11))
@pytest.mark.parametrize("explained", [False, True], ids=["first-talk", "explained-night-talk"])
def test_each_white_completes_once_with_its_own_actor(case, explained):
    native = _chart()
    patched = evfl.read(richard_white_dog.patch(_write(native))).flowchart
    dog = _dog(case)
    first = _play(patched, case, explained=explained)
    assert first.rewards() == [HEART]
    assert first.step == "Complete"
    assert first.nodes[-1] == ("AfterExplained" if explained else "AfterFirst")
    assert _messages(first) == ([SUCCESS] if explained else ["First explanation", SUCCESS])
    assert STRAY not in first.entries
    assert first.entries.count(CAMERA) == 1
    assert [(op, params) for op, target, params in first.effects if target == dog] == [
        (PARTICIPATE, {}),
        (DISABLE, {"IsWaitEnd": True}),
        (WARP, {"InstanceName": "Richard_Stay", "AnchorType": 23, "IsWaitEnd": True}),
        (SIT, {"ASName": "SitGround"}),
        (SPEAK, {}),
    ]
    assert not any(
        isinstance(target, evfl.ActorIdentifier) and target.name == RICHARD for _, target, _ in first.effects
    )
    assert [params for op, _, params in first.effects if op == PLAYER_WARP] == [
        {"InstanceName": "SubEvent_FindRichard_Link_Stay"}
    ]
    look_targets = [
        params for op, _, params in first.effects if op == PLAYER_LOOK or (op == TURN and "ActorName" in params)
    ]
    assert look_targets == [{"ActorName": dog.name, "InstanceName": dog.secondary_name}] * 2
    assert [params for op, _, params in first.effects if op == CAMERA_MOVE] == [
        {"TargetFovy": 37.5},
        {"Actor1ActorName": dog.name, "Actor1InstanceName": dog.secondary_name},
    ]
    operations = [op for op, _, _ in first.effects]
    assert operations.count(ADVANCE) == 1
    assert operations.count(DISABLE) == 1
    reward = operations.index(HANDOVER)
    complete = operations.index(ADVANCE)
    native_writes = [i for i, (_, actor, _) in enumerate(first.effects) if actor == evfl.ActorIdentifier(GAME_DATA)]
    assert operations.index(DISABLE) < native_writes[0] < reward < native_writes[1] < complete < native_writes[2]
    assert [(op, params) for op, _, params in first.effects[-2:]] == [
        ("EventWait", {"Frames": 1, "IsWaitEnd": True}),
        ("EventWait", {"Frames": 4}),
    ]
    assert _writes(first) == [
        (gifts.SET_ACTION, {"GameDataName": GO_HOME, "Value": True, "Index": -1}),
        (gifts.SET_ACTION, {"GameDataName": GOT_REWARD, "Value": True, "Index": -1}),
        *((gifts.SET_ACTION, {"GameDataName": field, "Value": False, "Index": -1}) for field in RANDOM_APPEAR),
        (gifts.SET_ACTION, {"GameDataName": THANKS, "Value": True, "Index": -1}),
        (SET_TIME, {"GameDataName": FOUND_TIME}),
        (gifts.SET_ACTION, {"GameDataName": REVIVAL, "Value": True, "Index": -1}),
    ]

    other_white = 8 + (case - 7) % 3
    repeat = _play(patched, other_white, explained=explained, step=first.step)
    ordinary = _play(native, other_white, explained=explained, step=first.step)
    assert repeat.entries.count(STRAY) == 1
    assert repeat.rewards() == [] and repeat.step == "Complete"
    assert REFUSAL in _messages(repeat) and SUCCESS not in _messages(repeat)
    assert repeat.effects == ordinary.effects


@pytest.mark.parametrize("explained", [False, True], ids=["first-talk", "explained-night-talk"])
def test_browns_and_no_follower_do_not_enter_white_return(explained):
    native = _chart()
    patched = evfl.read(richard_white_dog.patch(_write(native))).flowchart
    for follower in (*range(8), None):
        talk = _play(patched, follower, explained=explained)
        assert talk == _play(native, follower, explained=explained)
        assert talk.rewards() == [] and talk.step == "Step01" and _writes(talk) == []
        if follower is None:
            assert "Event266" not in talk.nodes and STRAY not in talk.entries
        else:
            assert REFUSAL in _messages(talk) and talk.entries.count(STRAY) == 1


def test_shuffled_reward_and_original_return_paths_survive():
    step = Gift(
        f"{FLOW}/Event16",
        NPC_GIFT,
        FLOW,
        PATH,
        (CLEAR,),
        "Event16",
        f"NpcCommon:{HANDOVER}",
        "ReveiveItem",
        HEART,
        "Market",
    )
    change = gifts.GiftChange(gifts.Rule("Market Lost Dog", "swap"), (step,), BOOMERANG)
    move_gift = gifts.file_changes([change], {FLOW: PATH})[PATH]
    finalized = move_gift(_write(_chart()))
    patched = evfl.read(richard_white_dog.changes()[PATH](finalized)).flowchart
    previous = evfl.read(finalized).flowchart
    for case in range(8, 11):
        result = _play(patched, case, explained=True)
        assert result.rewards() == [BOOMERANG] and result.step == "Complete"
    first = _play(patched, RICHARD, explained=False)
    assert first == _play(previous, RICHARD, explained=False)
    assert first.rewards() == [BOOMERANG] and first.step == "Complete"
    repeat = _play(patched, RICHARD, explained=True, step=first.step)
    assert repeat == _play(previous, RICHARD, explained=True, step=first.step)
    assert repeat.rewards() == [RUPEE] and repeat.step == "Complete"


def test_only_white_call_targets_change_and_new_entry_round_trips():
    original = _chart()
    exported = richard_white_dog.changes()
    assert set(exported) == {PATH} and richard_white_dog.FLOW == PATH
    data = exported[PATH](_write(original))
    document = evfl.read(data)
    chart = document.flowchart
    assert evfl.write(document) == data
    entry = chart.entry_point("ClawshotWhiteDogReturn")
    assert chart.entry_points == [*original.entry_points, entry]
    assert chart.actors[:-1] == original.actors
    assert len(chart.actors) == len(original.actors) + 1
    scoped = chart.actors[-1]
    stray_index = original.entry_points.index(original.entry_point(STRAY))
    donor = next(actor for actor in original.actors if actor.entry_point == stray_index)
    assert scoped.entry_point == chart.entry_points.index(entry)
    assert (scoped.name, scoped.argument_name) == (donor.name, donor.argument_name)
    assert set(scoped.actions) == {*donor.actions, PARTICIPATE, DISABLE}

    restored = []
    for event in chart.events[: len(original.events)]:
        if event.name in WHITE_CALLS:
            assert isinstance(event, evfl.SubFlowEvent) and event.entry_point == entry.name
            restored.append(replace(event, entry_point=STRAY))
        else:
            restored.append(event)
    assert _write(
        replace(original, actors=chart.actors[:-1], events=restored, entry_points=chart.entry_points[:-1])
    ) == _write(original)
    new = reachable(chart, entry.main_event)
    assert new == set(range(len(original.events), len(chart.events)))
    assert all(chart.events[i].name.startswith(richard_white_dog.PREFIX) for i in new)
    assert sorted(len(chart.events[i].forks) for i in new if isinstance(chart.events[i], evfl.ForkEvent)) == [2, 3]


def test_registered_talk_reaches_helper_with_finalized_grant_and_no_new_preloads():
    native = _chart()
    grant = _node(native, "Event16")
    grant.flowchart = "Dm_SY_GetInEvent"
    grant.entry_point = "SyntheticFinalizedHandover"
    grant.params = {**grant.params, "ReveiveItem": BOOMERANG, "NpcActor": evfl.ActorIdentifier(OWNER, "OwnerTest")}
    charts = {
        FLOW: native,
        "Common_Camera_Pln": evfl.Flowchart(
            "Common_Camera_Pln",
            entry_points=[evfl.EntryPoint("CameraDoF_Event_Common")],
        ),
        "NpcCommon": evfl.Flowchart(
            "NpcCommon",
            events=[evfl.SubFlowEvent("Get", "Dm_SY_GetInEvent", "SyntheticGet")],
            entry_points=[evfl.EntryPoint(HANDOVER, 0, [0])],
        ),
        "Dm_SY_GetInEvent": evfl.Flowchart(
            "Dm_SY_GetInEvent",
            events=[evfl.SubFlowEvent("Grant", "GetPouchContent", "Give")],
            entry_points=[evfl.EntryPoint("SyntheticGet", 0, [0]), evfl.EntryPoint(grant.entry_point, 0, [0])],
        ),
        "GetPouchContent": evfl.Flowchart("GetPouchContent", entry_points=[evfl.EntryPoint("Give")]),
    }
    settings = [
        {"__RowId": entry, "FlowchartFileName": f"Work/Event/EventFlow/{FLOW}.evfc", "EntryPointName": entry}
        for entry in (NEAR, TALK)
    ]
    analyzed = [
        {"__RowId": NEAR},
        {"__RowId": TALK, "SubFlowList": ["NpcCommon", "Dm_SY_GetInEvent", "GetPouchContent", "Common_Camera_Pln"]},
    ]
    assert not registration_gaps(charts, settings, analyzed)
    chart = evfl.read(richard_white_dog.patch(_write(native))).flowchart
    charts[FLOW] = chart
    assert (FLOW, richard_white_dog.ENTRY) in checked_entries(charts, settings)
    assert checked_entries(charts, settings[:1]) == {(FLOW, NEAR)}
    assert not registration_gaps(charts, settings, analyzed)
    entry = chart.entry_point(richard_white_dog.ENTRY)
    live = reachable(chart, entry.main_event)
    assert sorted(entry.sub_flow_events) == sorted(i for i in live if isinstance(chart.events[i], CALLS))
    given = _play(chart, 10, explained=True)
    assert given.rewards() == [BOOMERANG]
    assert [effect for effect in given.effects if "ReveiveItem" in effect[2]] == [
        (grant.entry_point, grant.flowchart, grant.params)
    ]


@pytest.mark.parametrize(
    "stale",
    ["selector", "completion-case", "white-binding", "white-argument", "grant-continuation"],
)
def test_stale_required_source_contract_is_rejected(stale):
    chart = _chart()
    if stale == "selector":
        selector = _node(chart, "Event266")
        selector.cases = selector.cases[:-1]
    elif stale == "completion-case":
        completion = _node(chart, "Event50")
        completion.cases[0] = (0, completion.cases[1][1])
    elif stale == "white-binding":
        _node(chart, "Event110").params[DOG_ARG] = _dog(9)
    elif stale == "white-argument":
        _node(chart, "Event110").params[NAME_ARG] = evfl.Argument(_dog(8).name)
    else:
        _node(chart, "Event16").next = evfl.NONE
    with pytest.raises(PatchError):
        richard_white_dog.patch(_write(chart))
