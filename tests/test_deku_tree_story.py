"""Synthetic first/repeat returns and parallel reward scene; optional native two-file delta oracle."""

import pytest

from clawshot.__main__ import main
from clawshot.app import schema, validate
from clawshot.app.schema import presets
from clawshot.formats import evfl, zsdic
from clawshot.generate import Settings
from clawshot.patch import deku_tree_story, owl_skips, rewards
from clawshot.patch.plan import PatchError

RETURN = owl_skips.DEKU_RETURN
REWARD = "Event/EventFlow/Dm_Kokiri_0130.bfevfl.zs"


def test_off_is_absent_and_the_cli_can_undo_an_app_selection(capsys):
    default = Settings()
    assert not default.skip_deku_tree_story
    assert "skip_deku_tree_story" not in default.as_dict()
    assert default.to_string() == "CS1"
    row = next(row for row in schema() if row["key"] == "skip_deku_tree_story")
    assert row["kind"] == "boolean" and row["default"] is False
    enabled = validate({"skip_deku_tree_story": True})
    assert main(["--skip-deku-tree-story", "--print-settings"]) == 0
    assert Settings.from_string(capsys.readouterr().out.strip()) == enabled
    assert main(["--settings", enabled.to_string(), "--no-skip-deku-tree-story", "--print-settings"]) == 0
    assert capsys.readouterr().out.strip() == "CS1"


def test_presets_and_existing_skip_choices_do_not_opt_in():
    for preset in presets():
        assert preset["values"]["skip_deku_tree_story"] is False
    prior = Settings(fast_start=("deku_tree", "kaepora"), skip_saria_farewell=True, dungeon_rewards=True)
    restored = validate(text=prior.to_string())
    assert not restored.skip_deku_tree_story
    assert "skip_deku_tree_story" not in restored.as_dict()
    assert restored.to_string() == prior.to_string()


@pytest.mark.parametrize("invalid", [1, "false", None])
def test_invalid_setting_refused(invalid):
    with pytest.raises(ValueError, match="skip_deku_tree_story"):
        Settings(skip_deku_tree_story=invalid)


def return_scene():
    def transition(name, suffix, target):
        return evfl.ActionEvent(
            name,
            1,
            0,
            target,
            {
                "IsWaitEnd": True,
                "SpecialEventActionType": 1,
                "FadeInTypeEventEnd": 2,
                "EventName": "Dm_Kokiri_" + suffix,
            },
        )

    step = {
        "ChallengeName": "Goto_HyruleCastle",
        "StepName": "Step01",
        "IsIgnoreCompletedChallenge": True,
        "IsIgnoreChallengeProgressUI": False,
        "IsWaitEnd": True,
    }
    chart = evfl.Flowchart(
        "Dm_SY_BancChange_EscapeDungeon",
        actors=[
            evfl.Actor("GameDataActor", actions=["Other", "EventTriggerSetGameDataBool"]),
            evfl.Actor("EventSystemActor", actions=["EventTransition"]),
            evfl.Actor("ChallengeSystemActor", actions=["EventExecuteProgressChallengeStep"]),
        ],
        events=[
            transition("Event8", "0080", 1),
            transition("Event315", "0095", 2),
            transition("Event245", "0090", 3),
            transition("Event2", "0130", 4),
            transition("Event3", "0140", 5),
            evfl.SubFlowEvent("Event83", "Synthetic", "Land", 6),
            evfl.ActionEvent("Finish", 2, 0, 7, {**step, "ChallengeName": "Get_StoneOfForest", "StepName": "Complete"}),
            evfl.ActionEvent("Event4", 2, 0, params=step),
            transition("Repeat", "0170", evfl.NONE),
        ],
        entry_points=[evfl.EntryPoint("Warp_Kokiri", 0, [5]), evfl.EntryPoint("RepeatWarp", 8)],
    )
    return evfl.EventFlowFile(chart.name, chart)


@pytest.mark.parametrize("kaepora", [False, True])
def test_first_return_replaces_only_story_with_histories_and_preserves_repeat(kaepora):
    data = evfl.write(return_scene())
    if kaepora:
        data = owl_skips.advance_skipped_field_quest(data)
    changes = deku_tree_story.changes()
    assert set(changes) == {RETURN, REWARD}  # no boss, floor pickup, other quest or GameDataList edits
    expected = evfl.read(data)
    for index, suffix in enumerate(("0080", "0095", "0090")):
        event = expected.flowchart.events[index]
        event.actor, event.action = 0, 1
        event.params = {"GameDataName": "HavePlayedEvent.Dm_Kokiri_" + suffix, "Index": -1, "Value": True}
    actual = evfl.read(changes[RETURN](data))
    assert actual == expected
    assert actual.flowchart.events[7].params["StepName"] == ("Step02" if kaepora else "Step01")


def test_refuse_to_skip_over_a_changed_grant_or_affect_a_second_entry():
    scene = return_scene()
    scene.flowchart.events[2].next = 4
    with pytest.raises(PatchError, match="Event245"):
        deku_tree_story.changes()[RETURN](evfl.write(scene))
    scene = return_scene()
    scene.flowchart.entry_points[1].main_event = 1
    with pytest.raises(PatchError, match="RepeatWarp"):
        deku_tree_story.changes()[RETURN](evfl.write(scene))


def award_scene():
    lines = ["Event39", "Event45", "Event132", "Event53", "Event57", "Event0", "Event1"]
    chart = evfl.Flowchart(
        "Dm_Kokiri_0130",
        actors=[
            evfl.Actor("Npc_Navi", actions=["EventTalk"]),
            evfl.Actor("Land_Kokiri_DekuTree_A_01", actions=["EventTalk"]),
            evfl.Actor("EventSystemActor", "Controller", actions=["EventWait"]),
            evfl.Actor("EventSystemActor", actions=["EventWait"]),
            evfl.Actor("GameSystemActor", actions=["EventTriggerZeldaNotesRequestSendDailyScreenShot", "Menu"]),
        ],
        events=[
            evfl.ForkEvent("TalksAndNotes", 9, list(range(1, 9))),
            *(evfl.ActionEvent(name, 0 if name == "Event53" else 1, 0, params={"ChoiceNumber": 0}) for name in lines),
            evfl.ActionEvent("Event109", 4, 0, params={"TargetID": "Item_Stone_Forest", "TypeID": "get_item"}),
            evfl.JoinEvent("GiveOnce", 10),
            evfl.SubFlowEvent(
                "Event22", "GetPouchContent", "GetPouchContentByActorName", 11, {"ActorName": "Item_Stone_Forest"}
            ),
            evfl.ActionEvent("Menu", 4, 1),
        ],
        entry_points=[evfl.EntryPoint("Award", 0, [10])],
    )
    return evfl.EventFlowFile(chart.name, chart)


@pytest.mark.parametrize("actor", ["Item_Stone_Forest", "Item_Medal_Light"])
def test_all_talks_end_but_the_parallel_notes_grant_and_menu_survive(actor):
    data = evfl.write(award_scene())
    if actor != "Item_Stone_Forest":
        data = rewards.transform(rewards.catalog()["slots"]["Queen Gohma"], actor)(data)
    result = evfl.read(deku_tree_story.changes()[REWARD](data))
    expected = evfl.read(data)
    for event in expected.flowchart.events[1:8]:
        event.actor, event.action = 3, 0
        event.params = {"IsWaitEnd": True, "Frames": 1}
    assert result == expected
    events = result.flowchart.events
    grant = events[events[events[0].join].next]
    assert grant.params["ActorName"] == events[8].params["TargetID"] == actor
    assert events[grant.next].name == "Menu" and events[grant.next].next == evfl.NONE


@pytest.mark.parametrize("change", ["choice", "speaker", "continuation", "missing"])
def test_changed_dialogue_cannot_silently_lose_a_choice_or_action(change):
    scene = award_scene()
    event = scene.flowchart.events[1]
    if change == "choice":
        event.params["ChoiceNumber"] = 2
    elif change == "speaker":
        event.actor = 0
    elif change == "continuation":
        event.next = 10
    else:
        event.actor = 3
    with pytest.raises(PatchError, match="talk"):
        deku_tree_story.changes()[REWARD](evfl.write(scene))


@pytest.mark.dump
def test_native_delta_keeps_every_other_action_and_all_edges(romfs):
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    for path, transform in deku_tree_story.changes().items():
        data = dictionaries.decompress(path, (romfs / path).read_bytes())
        expected = evfl.read(data)
        chart = expected.flowchart
        edits = 0
        for event in chart.events:
            if not isinstance(event, evfl.ActionEvent):
                continue
            actor = chart.actors[event.actor]
            op = actor.actions[event.action]
            if (
                path == RETURN
                and op == "EventTransition"
                and event.params["EventName"]
                in {
                    "Dm_Kokiri_0080",
                    "Dm_Kokiri_0095",
                    "Dm_Kokiri_0090",
                }
            ):
                name, action = "GameDataActor", "EventTriggerSetGameDataBool"
                history = "HavePlayedEvent." + event.params["EventName"]
                event.params = {"GameDataName": history, "Index": -1, "Value": True}
            elif path == REWARD and op == "EventTalk" and event.params["ChoiceNumber"] == 0:
                name, action = "EventSystemActor", "EventWait"
                event.params = {"IsWaitEnd": True, "Frames": 1}
            else:
                continue
            event.actor = next(i for i, a in enumerate(chart.actors) if a.name == name and not a.secondary_name)
            event.action = chart.actors[event.actor].actions.index(action)
            edits += 1
        assert edits == {RETURN: 3, REWARD: 7}[path]
        assert evfl.read(transform(data)) == expected
