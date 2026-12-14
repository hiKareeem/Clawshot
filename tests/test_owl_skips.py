"""Optional owl cuts preserve gameplay, both flights and native arrival cleanup."""

from copy import deepcopy

import pytest

from clawshot.formats import evfl
from clawshot.formats.zsdic import Dictionaries
from clawshot.patch import gamedata, owl_skips
from clawshot.patch.plan import PatchError


def projected(fc, omitted=()):
    """Compare control-flow by stable names, erasing only the specified speech nodes."""
    missing = set(omitted)

    def target(index):
        while index != evfl.NONE and fc.events[index].name in missing:
            index = fc.events[index].next
        return None if index == evfl.NONE else fc.events[index].name

    nodes = {}
    for event in fc.events:
        if event.name in missing:
            continue
        node = deepcopy(event)
        if hasattr(node, "next"):
            node.next = target(node.next)
        if hasattr(node, "cases"):
            node.cases = [(value, name) for value, index in node.cases if (name := target(index)) is not None]
        if isinstance(node, evfl.ForkEvent):
            node.join = target(node.join)
            node.forks = [name for index in node.forks if (name := target(index)) is not None]
        nodes[event.name] = node
    entries = {
        entry.name: (target(entry.main_event), [fc.events[i].name for i in entry.sub_flow_events], entry.variables)
        for entry in fc.entry_points
    }
    return nodes, entries


def test_omitting_a_fork_speech_leaf_keeps_its_flag_branch():
    fc = evfl.Flowchart(
        "Example",
        actors=[evfl.Actor("Npc_Kaepora", actions=["EventTalk"]), evfl.Actor("GameDataActor", actions=["SetFlag"])],
        events=[
            evfl.ForkEvent("Fork", 3, [1, 2]),
            evfl.ActionEvent("Speech", 0, 0, params={"ChoiceNumber": 0}),
            evfl.ActionEvent("Flag", 1, 0, params={"Value": True}),
            evfl.JoinEvent("Join"),
        ],
        entry_points=[evfl.EntryPoint("Main", 0)],
    )
    scene = owl_skips.OwlScene("Example", "Npc_Kaepora", ("Speech",))
    result = evfl.read(owl_skips.omit_lines(evfl.write(evfl.EventFlowFile("Example", fc)), scene)).flowchart
    assert projected(result) == projected(fc, scene.lines)
    assert result.events[0].forks == [1]
    assert result.events[1].params == {"Value": True}


def lost_woods_fixture():
    """Synthetic dialogue/camera encounter with both arrival roots and the native cleanup contract."""
    scene = next(scene for scene in owl_skips.SCENES if scene.flow == "Dm_LostWood_0000")
    actors = [
        evfl.Actor("Npc_Kaepora", actions=["EventTalk", "EventPlayAS"], params={"EventMemberCreateMethod": 1}),
        evfl.Actor(
            "EventCamera",
            actions=["EventMoveToTargetPosCamera", "EventTriggerSendReserveCameraResetMessageToPlayerCamera"],
            params={"SyntheticBinding": {"Preserve": True}},
        ),
        evfl.Actor("SoundSystemActor", actions=["EventSoundReleaseDucking"], params={"EventMemberCreateMethod": 0}),
        evfl.Actor("UISystemActor", actions=["EventEventFadeIn"], params={"EventMemberCreateMethod": 0}),
    ]
    events = [
        evfl.ActionEvent("Event51", 1, 1, params={"CameraResetPolicy": 0, "CameraResetInterpolateCountScale": 0.0}),
        evfl.ActionEvent("Event52", 1, 1, params={"CameraResetPolicy": 0, "CameraResetInterpolateCountScale": 0.0}),
        evfl.ActionEvent("Event316", 2, 0, 3, {"DuckingName": "SyntheticArrival", "IsImmediately": False}),
        evfl.ActionEvent("Event287", 3, 0, 4, {"IsWaitEnd": True, "Length": 1}),
        evfl.SubFlowEvent("EnterCut", "", "C01", 1),
        evfl.ActionEvent("ArrivalCamera", 1, 0, 6, {"SyntheticShot": "intro"}),
        evfl.ActionEvent("ArrivalAnimation", 0, 1, 7, {"ASName": "SyntheticArrival"}),
    ]
    for name in scene.lines:
        events.append(evfl.ActionEvent(name, 0, 0, len(events) + 1, {"ChoiceNumber": 0}))
    events.extend(
        [
            evfl.ActionEvent("DepartureCamera", 1, 0, len(events) + 1, {"SyntheticShot": "outro"}),
            evfl.ActionEvent("DepartureAnimation", 0, 1, 0, {"ASName": "SyntheticDeparture"}),
        ]
    )
    entries = [
        evfl.EntryPoint("EnterFromKokiriForest", 5),
        evfl.EntryPoint("EnterFromGoronCity", 2, [4]),
        *(evfl.EntryPoint(f"C0{i}", 5) for i in range(1, 6)),
        *(evfl.EntryPoint(f"C0{i}_kokiri", 5) for i in range(1, 6)),
    ]
    chart = evfl.Flowchart(scene.flow, actors=actors, events=events, entry_points=entries)
    return evfl.EventFlowFile(scene.flow, chart), scene


def assert_lost_woods_cleanup(before, after):
    assert after.name == before.name
    assert after.actors == before.actors  # No synthesized actors or null binding parameters.
    assert [entry.name for entry in after.entry_points] == [entry.name for entry in before.entry_points]
    expected = {
        event.name: event for event in before.events if event.name in {"Event51", "Event52", "Event287", "Event316"}
    }
    assert {event.name for event in after.events} == set(expected)
    for event in after.events:
        original = expected[event.name]
        assert (event.actor, event.action, event.params) == (original.actor, original.action, original.params)
    for entry in after.entry_points:
        assert entry.variables == {} and entry.sub_flow_events == []
        names = []
        index = entry.main_event
        while index != evfl.NONE:
            event = after.events[index]
            assert isinstance(event, evfl.ActionEvent) and event.name not in names
            names.append(event.name)
            index = event.next
        if entry.name == "EnterFromGoronCity":
            assert names == ["Event316", "Event287", "Event52"]
        elif entry.name == "EnterFromKokiriForest" or entry.name.endswith("_kokiri"):
            assert names == ["Event51"]
        else:
            assert names == ["Event52"]


@pytest.mark.parametrize("skip", [False, True], ids=["natural-owl", "kaepora"])
def test_lost_woods_camera_and_animation_cuts_follow_the_existing_setting(skip):
    document, scene = lost_woods_fixture()
    original = evfl.write(document)
    chosen = gamedata.changes(gamedata.select(gamedata.load(), ["kaepora"] if skip else []))
    if not skip:
        assert scene.path not in chosen
        before = evfl.read(original).flowchart
        assert {"ArrivalCamera", "DepartureCamera", "DepartureAnimation"} <= {
            before.events[index].name for index in owl_skips.reachable(before, before.entry_points[0].main_event)
        }
        return
    after = evfl.read(chosen[scene.path](original)).flowchart
    assert_lost_woods_cleanup(document.flowchart, after)


@pytest.mark.parametrize(
    "actor,operation",
    [
        ("GameDataActor", "EventTriggerSetGameDataBool"),
        ("ChallengeSystemActor", "EventExecuteProgressChallengeStep"),
        ("PouchSystemActor", "EventTriggerAddOrRemovePouchContent"),
        ("UISystemActor", "EventTriggerOpenLocationUI"),
        ("GameSystemActor", "EventReserveBancChange"),
        ("EventWorldManagerController", "EventTriggerSetWorldTime"),
    ],
)
def test_lost_woods_cut_refuses_to_drop_unaudited_gameplay(actor, operation):
    document, scene = lost_woods_fixture()
    fc = document.flowchart
    fc.actors.append(evfl.Actor(actor, actions=[operation]))
    fc.events.append(
        evfl.ActionEvent("SyntheticGameplay", len(fc.actors) - 1, 0, fc.entry_points[0].main_event, {"Value": True})
    )
    fc.entry_points[0].main_event = len(fc.events) - 1
    with pytest.raises(PatchError, match="unaudited Lost Woods effect"):
        owl_skips.omit_lines(evfl.write(document), scene)


def test_lost_woods_cut_refuses_an_unaudited_external_call():
    document, scene = lost_woods_fixture()
    document.flowchart.events[4].flowchart = "SyntheticRewardFlow"
    with pytest.raises(PatchError, match="unaudited Lost Woods call"):
        owl_skips.omit_lines(evfl.write(document), scene)


@pytest.mark.parametrize("name", ["Event51", "Event52", "Event287", "Event316"])
def test_lost_woods_cut_requires_each_native_arrival_cleanup(name):
    document, scene = lost_woods_fixture()
    next(event for event in document.flowchart.events if event.name == name).name = "ChangedCleanup"
    with pytest.raises(PatchError, match="changed Lost Woods cleanup"):
        owl_skips.omit_lines(evfl.write(document), scene)


@pytest.mark.parametrize("name", ["Event51", "Event52"])
def test_lost_woods_cut_refuses_an_animated_camera_return(name):
    document, scene = lost_woods_fixture()
    next(event for event in document.flowchart.events if event.name == name).params[
        "CameraResetInterpolateCountScale"
    ] = 1.0
    with pytest.raises(PatchError, match="changed Lost Woods cleanup"):
        owl_skips.omit_lines(evfl.write(document), scene)


@pytest.mark.parametrize("entry", ["EnterFromGoronCity", "C05_kokiri"])
def test_lost_woods_cut_refuses_changed_public_or_local_entries(entry):
    document, scene = lost_woods_fixture()
    document.flowchart.entry_points = [point for point in document.flowchart.entry_points if point.name != entry]
    with pytest.raises(PatchError, match="changed Lost Woods entry points"):
        owl_skips.omit_lines(evfl.write(document), scene)


@pytest.mark.dump
@pytest.mark.parametrize("scene", owl_skips.SCENES, ids=lambda scene: scene.flow)
def test_native_owl_skip_preserves_gameplay_and_declared_cleanup(romfs, scene):
    dictionaries = Dictionaries.from_romfs(romfs)
    original = dictionaries.decompress(scene.path, (romfs / scene.path).read_bytes())
    before = evfl.read(original).flowchart
    after = evfl.read(owl_skips.omit_lines(original, scene)).flowchart
    if scene.flow == "Dm_LostWood_0000":
        assert_lost_woods_cleanup(before, after)
    elif not scene.offers:
        assert {event.name for event in after.events} == {name for name, _, _ in owl_skips._DEMOS[scene.flow].keep}
        for event in after.events:
            original_event = next(original for original in before.events if original.name == event.name)
            assert (event.actor, event.action, event.params) == (
                original_event.actor,
                original_event.action,
                original_event.params,
            )
    else:
        state_operations = {
            "EventTriggerSetGameDataBool",
            "EventReserveBancChange",
            "EventTriggerBancRequestBeforehandLoad",
            "EventTransition",
            "EventEventFadeOut",
            "EventTraverseAroundAndWaitCreateActor",
        }
        after_by_name = {event.name: event for event in after.events}
        for event in before.events:
            if (
                isinstance(event, evfl.ActionEvent)
                and before.actors[event.actor].actions[event.action] in state_operations
            ):
                copied = after_by_name[event.name]
                assert (copied.actor, copied.action, copied.params) == (event.actor, event.action, event.params)
        assert not any(
            isinstance(event, evfl.ActionEvent)
            and after.actors[event.actor].name == "Player_Event"
            and after.actors[event.actor].actions[event.action] == "EventPlayerPlayASForFlowchart"
            for event in after.events
        )
    assert len(after.actors) == len(before.actors)
    for original_actor, changed_actor in zip(before.actors, after.actors, strict=True):
        assert (changed_actor.name, changed_actor.secondary_name, changed_actor.params, changed_actor.entry_point) == (
            original_actor.name,
            original_actor.secondary_name,
            original_actor.params,
            original_actor.entry_point,
        )
    talks = [
        e
        for e in after.events
        if isinstance(e, evfl.ActionEvent)
        and after.actors[e.actor].name == scene.speaker
        and after.actors[e.actor].actions[e.action] == owl_skips.TALK
    ]
    assert {event.name for event in talks} == set(scene.offers)
    assert all(event.params[owl_skips.CHOICES] > 0 for event in talks)
    # Gameplay effects and actor bindings survive; presentations do not.
