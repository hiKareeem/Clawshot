"""Invented Mido caller: keep saved effects and native continuations, not simulated AI latches."""

import copy
from itertools import product

import pytest
from test_deku_tree_story import RETURN, REWARD, award_scene, return_scene
from test_fast_start_mido import mido_flow

from clawshot.formats import evfl, zsdic
from clawshot.generate import Settings
from clawshot.patch import deku_tree_story, gamedata, mido
from clawshot.patch.owl_skips import reachable
from clawshot.patch.plan import PatchError
from clawshot.settings import CATALOG

ENTRY = "KokiriForest_Get_StoneOfForest_Completed_Event"
HISTORY = "HavePlayedEvent.Dm_Kokiri_0145"
TALK_END = "Get_StoneOfForest_Complete_Mido_TalkEnd"
FADE = {"IsWaitEnd": True, "IsNoPlayAnime": False, "Color": 0, "Length": 1}


def path_scene(*, fade_registered=False):
    """Build the real caller archetype around invented early dialogue, never extracted bytes."""
    document = mido_flow()
    chart = document.flowchart
    chart.actors[1].actions = [
        "EventTriggerPlayerEventStartWithRolling",
        "EventPlayerWarpToStarterLinkAnchor",
        "EventTriggerPlayerRequestLookAtTheFrontLock",
        "EventTriggerPlayerRequestLookAtTheFront",
    ]
    chart.actors[2].actions += ["EventTriggerKokiriCancelSleepFairy", "EventAIScheduleWarpToAnchor"]
    chart.actors += [
        evfl.Actor("EventSystemActor", "FairyWait", actions=["EventWait"]),
        evfl.Actor("EventSystemActor", actions=["EventTransition", "EventWait"]),
        evfl.Actor("Npc_Navi", actions=["EventTalk", "EventNaviLookAtObject", "EventTriggerChangeEmotion"]),
        evfl.Actor("UISystemActor", actions=["EventEventFadeIn", *(["EventEventFadeOut"] if fade_registered else [])]),
        evfl.Actor("SoundSystemActor", actions=["EventSoundChangeListenerPreset", "EventSoundReleaseDucking"]),
        evfl.Actor(
            "EventCamera",
            actions=["EventMoveToTargetPosCamera", "EventTriggerSendReserveCameraResetMessageToPlayerCamera"],
        ),
        evfl.Actor("GameSystemActor", actions=["EventTriggerRequestAutoSave"]),
    ]
    names = (
        "Event105",
        "Event111",
        "Event29",
        "Event69",
        "Event114",
        "Event163",
        "Event170",
        "Event2",
        "Event66",
        "Event179",
        "Event113",
        "Event95",
        "Event106",
        "Event112",
        "Event217",
        "Event117",
        "Event157",
        "Event225",
        "Event115",
        "Event180",
        "Event85",
        "Event109",
        "Event110",
        "Event116",
        "Event93",
        "Event99",
        "Event108",
        "Event226",
        "Event127",
        "Event102",
    )
    indices = {name: len(chart.events) + index for index, name in enumerate(names)}

    def action(name, actor, operation, following=None, params=None):
        return evfl.ActionEvent(name, actor, operation, indices[following] if following else evfl.NONE, params)

    chart.events += [
        action("Event105", 1, 0, "Event111"),
        action(
            "Event111",
            5,
            0,
            "Event29",
            {
                "EventName": "Dm_Kokiri_0145",
                "IsWaitEnd": True,
                "SpecialEventActionType": 1,
                "FadeInTypeEventEnd": 2,
            },
        ),
        action("Event29", 0, 0, "Event69", {"GameDataName": mido.BLOCKER, "Index": -1, "Value": False}),
        action("Event69", 0, 0, "Event114", {"GameDataName": TALK_END, "Index": -1, "Value": True}),
        evfl.ForkEvent("Event114", indices["Event113"], [indices["Event163"], indices["Event66"]]),
        action("Event163", 2, 1, "Event170"),
        action("Event170", 4, 0, "Event2", {"Frames": 1, "IsWaitEnd": True}),
        action("Event2", 2, 2, params={"AnchorType": 6, "IsWaitEnd": True, "ForceGetUpDuringSleep": True}),
        action("Event66", 1, 1, "Event179", {"InstanceName": "Dm_Kokiri_0145_Link_EndPosition", "UseDemoWait": True}),
        evfl.SubFlowEvent("Event179", "NaviEventCommon", "NaviWarp_PlayerHomePos"),
        evfl.JoinEvent("Event113", indices["Event95"]),
        action("Event95", 1, 2, "Event106", {"IsImmediate": False}),
        action("Event106", 8, 0, "Event112", {"ListenerPresetName": "NotFollow"}),
        action("Event112", 9, 0, "Event217", {"IsWaitEnd": True}),
        action("Event217", 6, 2, "Event117", {"EmotionType": 3}),
        action("Event117", 5, 1, "Event157", {"Frames": 60, "IsWaitEnd": True}),
        action("Event157", 8, 0, "Event225", {"ListenerPresetName": "Normal"}),
        action("Event225", 8, 1, "Event115", {"DuckingName": "SyntheticPathDucking"}),
        action("Event115", 7, 0, "Event180", dict(FADE)),
        evfl.SubFlowEvent("Event180", "NaviEventCommon", "NaviMove_PlayerHomePos", indices["Event85"]),
        action(
            "Event85",
            6,
            0,
            "Event109",
            {
                "ChoiceNumber": 0,
                "MessageId": "EventFlowMsg/Dm_Kokiri_0145:Dm_Kokiri_0145_0027",
            },
        ),
        evfl.ForkEvent("Event109", indices["Event99"], [indices["Event110"], indices["Event116"]]),
        action("Event110", 6, 1, params={"IsWaitEnd": True}),
        action("Event116", 5, 1, "Event93", {"Frames": 15, "IsWaitEnd": True}),
        action("Event93", 1, 3),
        evfl.JoinEvent("Event99", indices["Event108"]),
        action(
            "Event108",
            6,
            0,
            "Event226",
            {
                "ChoiceNumber": 0,
                "MessageId": "EventFlowMsg/Dm_Kokiri_0145:Dm_Kokiri_0145_0028",
            },
        ),
        evfl.SubFlowEvent("Event226", "NaviChat", "NaviEmotionChange", indices["Event127"], {"EmotionType": 3}),
        action("Event127", 9, 1, "Event102"),
        action("Event102", 10, 0),
    ]
    chart.entry_points.append(
        evfl.EntryPoint(ENTRY, indices["Event105"], [indices[name] for name in ("Event179", "Event180", "Event226")])
    )
    return document


def fast_start(settings):
    names = [*settings.fast_start, *CATALOG["forest"][settings.forest]["fast_start"]]
    return gamedata.changes([*gamedata.load_always(), *gamedata.select(gamedata.load(), names)])


def apply(changes, sources):
    return {path: changes[path](data) if path in changes else data for path, data in sources.items()}


def assert_path_delta(before, after):
    """No actor, entry, native edge or parameter outside the four selected nodes may disappear."""
    original, actual = before.flowchart, after.flowchart
    assert actual.entry_points == original.entry_points
    assert len(actual.events) == len(original.events) + 1
    ui = next(index for index, actor in enumerate(original.actors) if actor.name == "UISystemActor")
    wanted_actions = list(original.actors[ui].actions)
    if "EventEventFadeOut" not in wanted_actions:
        wanted_actions.append("EventEventFadeOut")
    assert actual.actors[ui].actions == wanted_actions
    restored = copy.deepcopy(after)
    restored.flowchart.events.pop()
    restored.flowchart.actors[ui].actions = list(original.actors[ui].actions)
    mutable = {"Event105", "Event111", "Event85", "Event108"}
    for index, event in enumerate(original.events):
        if event.name in mutable:
            restored.flowchart.events[index] = copy.deepcopy(event)
    assert restored == before
    indices = {event.name: index for index, event in enumerate(actual.events)}
    events = {event.name: event for event in actual.events}
    start = events["Event105"]
    fade = actual.events[start.next]
    assert actual.actors[fade.actor].name == "UISystemActor"
    assert actual.actors[fade.actor].actions[fade.action] == "EventEventFadeOut"
    assert fade.params == events["Event115"].params == FADE
    assert fade.next == indices["Event111"]
    assert events["Event111"].next == indices["Event29"]
    assert events["Event111"].params == {"GameDataName": HISTORY, "Index": -1, "Value": True}
    for name, following in (("Event85", "Event109"), ("Event108", "Event226")):
        event = events[name]
        assert actual.actors[event.actor].name == "EventSystemActor"
        assert not actual.actors[event.actor].secondary_name
        assert actual.actors[event.actor].actions[event.action] == "EventWait"
        assert event.params == {"Frames": 1, "IsWaitEnd": True}
        assert event.next == indices[following]
    assert reachable(actual, indices["Event29"]) == reachable(original, indices["Event29"])
    for entry in actual.entry_points:
        calls = {
            index
            for index in reachable(actual, entry.main_event)
            if isinstance(actual.events[index], evfl.SubFlowEvent)
        }
        prior_calls = {
            index
            for index in reachable(original, entry.main_event)
            if isinstance(original.events[index], evfl.SubFlowEvent)
        }
        assert calls == prior_calls, (entry.name, calls, prior_calls)
    for event in actual.events:
        if isinstance(event, evfl.ActionEvent):
            assert event.action < len(actual.actors[event.actor].actions), event


def saved_effects(chart, castle_step):
    """Replay explicit Bool writes only; do not invent schedule, warp, history or subflow side effects."""
    state = {"Step_Goto_HyruleCastle": castle_step, HISTORY: False, TALK_END: False, mido.BLOCKER: True}
    operations = []

    def walk(index):
        while index != evfl.NONE:
            event = chart.events[index]
            if isinstance(event, evfl.ForkEvent):
                for fork in event.forks:
                    walk(fork)
                index = event.join
                continue
            if isinstance(event, evfl.ActionEvent):
                actor = chart.actors[event.actor]
                operation = actor.actions[event.action]
                operations.append((actor.name, operation, event.params))
                if actor.name == "GameDataActor" and operation == "EventTriggerSetGameDataBool":
                    state[event.params["GameDataName"]] = event.params["Value"]
            index = event.next

    walk(chart.entry_point(ENTRY).main_event)
    return state, operations


@pytest.mark.parametrize("forest", ["closed", "closed_deku", "open"])
@pytest.mark.parametrize("tree,owl,farewell,zelda,pull", list(product((False, True), repeat=5)))
def test_off_matches_main_fast_start_flow_bytes(forest, tree, owl, farewell, zelda, pull):
    settings = Settings(
        forest=forest,
        fast_start=tuple(name for name, enabled in (("deku_tree", tree), ("kaepora", owl)) if enabled),
        skip_saria_farewell=farewell,
        skip_zelda_courtyard=zelda,
        skip_first_master_sword_pull=pull,
        skip_deku_tree_story=False,
    )
    sources = {
        mido.FLOW: evfl.write(path_scene()),
        RETURN: evfl.write(return_scene()),
        REWARD: evfl.write(award_scene()),
    }
    # Published main's pre-existing fast-start transform is unchanged. Compare bytes, not just a default flag.
    main_output = apply(fast_start(settings), sources)
    actual = dict(main_output)
    for path, transform in deku_tree_story.changes(enabled=settings.skip_deku_tree_story).items():
        actual[path] = transform(actual[path])
    assert actual == main_output


@pytest.mark.parametrize("forest", ["closed", "closed_deku", "open"])
@pytest.mark.parametrize("tree,owl", list(product((False, True), repeat=2)))
@pytest.mark.parametrize("castle_step", ["Step01", "Complete"])
def test_cut_in_every_forest_keeps_saved_effects_and_native_tail(forest, tree, owl, castle_step):
    settings = Settings(
        forest=forest,
        fast_start=tuple(name for name, enabled in (("deku_tree", tree), ("kaepora", owl)) if enabled),
        skip_deku_tree_story=True,
    )
    source = evfl.write(path_scene())
    before = apply(fast_start(settings), {mido.FLOW: source})[mido.FLOW]
    after = deku_tree_story.changes(enabled=settings.skip_deku_tree_story)[mido.FLOW](before)
    original, actual = evfl.read(before), evfl.read(after)
    assert_path_delta(original, actual)
    state, operations = saved_effects(actual.flowchart, castle_step)
    assert state == {"Step_Goto_HyruleCastle": castle_step, HISTORY: True, TALK_END: True, mido.BLOCKER: False}
    assert not {operation for _, operation, _ in operations} & {
        "EventTalk",
        "EventTransition",
        "EventExecuteProgressChallengeStep",
    }
    assert [operation for _, operation, _ in operations].count("EventTriggerRequestAutoSave") == 1
    assert [operation for _, operation, _ in operations].count("EventAIScheduleWarpToAnchor") == 1
    assert [operation for _, operation, _ in operations].count("EventPlayerWarpToStarterLinkAnchor") == 1
    assert [
        params["ListenerPresetName"]
        for _, operation, params in operations
        if operation == "EventSoundChangeListenerPreset"
    ] == ["NotFollow", "Normal"]


def test_already_registered_fade_action_is_reused_without_index_drift():
    source = evfl.write(path_scene(fade_registered=True))
    actual = evfl.read(deku_tree_story.changes(enabled=True)[mido.FLOW](source))
    assert_path_delta(evfl.read(source), actual)


@pytest.mark.parametrize(
    "change", ["choice", "speaker", "continuation", "entry", "shared", "fade", "transition", "missing"]
)
def test_changed_native_path_cannot_silently_drop_work(change):
    scene = path_scene()
    chart = scene.flowchart
    events = {event.name: event for event in chart.events}
    if change == "choice":
        events["Event85"].params["ChoiceNumber"] = 2
    elif change == "speaker":
        events["Event85"].actor = 0
    elif change == "continuation":
        events["Event108"].next = evfl.NONE
    elif change == "entry":
        chart.entry_point(ENTRY).main_event = next(
            index for index, event in enumerate(chart.events) if event.name == "Event111"
        )
    elif change == "shared":
        chart.entry_points[1].main_event = chart.entry_point(ENTRY).main_event
    elif change == "fade":
        events["Event115"].params["Color"] = 1
    elif change == "transition":
        events["Event111"].params["EventName"] = "SyntheticOtherScene"
    else:
        events["Event69"].name = "SyntheticMissingCompletion"
    with pytest.raises(PatchError, match="path"):
        deku_tree_story.changes(enabled=True)[mido.FLOW](evfl.write(scene))


@pytest.mark.dump
@pytest.mark.parametrize("forest", ["closed", "closed_deku", "open"])
def test_native_path_delta_after_main_kept_mido_composition(romfs, forest):
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    settings = Settings(forest=forest, fast_start=("deku_tree",), skip_deku_tree_story=True)
    source = dictionaries.decompress(mido.FLOW, (romfs / mido.FLOW).read_bytes())
    before = apply(fast_start(settings), {mido.FLOW: source})[mido.FLOW]
    after = deku_tree_story.changes(enabled=True)[mido.FLOW](before)
    assert_path_delta(evfl.read(before), evfl.read(after))
