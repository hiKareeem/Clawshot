"""Exercise the two late writes with an independent model of native quest-step order."""

from dataclasses import replace

import pytest
from test_door_stage import evaluate, indexed

from clawshot.formats import byml, evfl, zsdic
from clawshot.patch import lacs_guard, master_sword, reward_bridge
from clawshot.patch.gamedata import GAME_DATA_LIST
from clawshot.patch.plan import PatchError
from clawshot.save import key

STEPS = (
    "NotReady",
    "Ready",
    "Step01",
    "Step01_00",
    "Step01_00_01",
    "Step01_00_02",
    "Step01_00_03",
    "Step01_01",
    "Step01_02",
    "Step02",
    "Complete",
)
PROGRESS = "EventExecuteProgressChallengeStep"
ROLLBACK = "EventExecuteRollbackChallengeStep"
QUERY = "EventQueryIsGameDataBoolExp"
FOREST = ("Dm_SY_BancChange_EscapeDungeon", "Event208", "Event174", "Step01_00")
PRELUDE = ("AllSage", "Event34", "Event75", "Step01_01")


def _game_data():
    return byml.write(
        {
            "Data": {
                "Enum": [
                    {
                        "Hash": byml.U32(key("Step_AllSage")),
                        "RawValues": list(STEPS),
                        "Values": [byml.U64(key(step)) for step in STEPS],
                    }
                ],
                "Bool": [],
                "BoolExp": [],
            }
        }
    )


def _flow(source):
    flow, writer, following, step = source
    forest = source == FOREST
    first = {"ChallengeName": "SageOfForest", "StepName": "Complete"} if forest else {"EventName": "Dm_MelodyGet_Shine"}
    chart = evfl.Flowchart(
        flow,
        actors=[
            evfl.Actor("ChallengeSystemActor", actions=[PROGRESS, ROLLBACK, "EventTriggerShowChallengeProgressUI"]),
            evfl.Actor("GameDataActor", queries=[QUERY]),
            evfl.Actor("EventSystemActor", actions=["EventTransition"]),
        ],
        events=[
            evfl.ActionEvent(
                "Event199" if forest else "Event37",
                0 if forest else 2,
                0,
                1,
                first,
            ),
            evfl.ActionEvent(
                writer,
                0,
                0 if forest else 1,
                2,
                {
                    "ChallengeName": "AllSage",
                    "StepName" if forest else "ChallengeStep": step,
                    "IsWaitEnd": True,
                    "IsIgnoreCompletedChallenge": forest,
                    "IsIgnoreChallengeProgressUI": forest,
                },
            ),
            evfl.ActionEvent(following, 0, 2, params={"ChallengeName": "AllSage", "IsFirstStep": False}),
        ],
        entry_points=[evfl.EntryPoint("Fixture", 0)],
    )
    return evfl.write(evfl.EventFlowFile(flow, chart))


def _execute(data, rows, current):
    chart = evfl.read(data).flowchart
    state = {"Step_AllSage": current}
    trace = []
    at = chart.entry_points[0].main_event
    for _ in chart.events:
        if at == evfl.NONE:
            break
        event = chart.events[at]
        actor = chart.actors[event.actor]
        if isinstance(event, evfl.SwitchEvent):
            assert actor.queries[event.query] == QUERY
            later = evaluate(rows, key(event.params["GameDataName"]), state)
            at = dict(event.cases)[0 if later else 1]
            continue
        action = actor.actions[event.action]
        trace.append((actor.name, action, event.params))
        if action in (PROGRESS, ROLLBACK):
            field = "StepName" if action == PROGRESS else "ChallengeStep"
            state["Step_" + event.params["ChallengeName"]] = event.params[field]
        at = event.next
    assert at == evfl.NONE, trace
    return state["Step_AllSage"], trace


def _apply(changes, path, data):
    return changes[path](data) if path in changes else data


def _write_flow(root, source):
    path = root / f"Event/EventFlow/{source[0]}.bfevfl.zs"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(_flow(source))


@pytest.fixture
def story_romfs(tmp_path):
    for source in (FOREST, PRELUDE):
        _write_flow(tmp_path, source)
    return tmp_path


@pytest.mark.parametrize("source,missing", [(FOREST, PRELUDE[0]), (PRELUDE, FOREST[0])])
def test_one_missing_story_flow_refuses_partial_guard(tmp_path, source, missing):
    _write_flow(tmp_path, source)
    with pytest.raises(PatchError, match=rf"incomplete native story; missing .*{missing}\.bfevfl"):
        lacs_guard.changes(tmp_path)


@pytest.mark.parametrize("missing", [True, False], ids=["absent", "reordered"])
def test_native_story_flows_require_the_supported_enum(story_romfs, missing):
    original = byml.load(_game_data())
    data = original.root["Data"]
    if missing:
        del data["Enum"]
    else:
        data["Enum"][0]["RawValues"].reverse()
    with pytest.raises(PatchError, match="changed native Step_AllSage enum"):
        lacs_guard.changes(story_romfs)[GAME_DATA_LIST](byml.dump(original))


@pytest.mark.parametrize("source", [FOREST, PRELUDE], ids=["forest", "prelude"])
@pytest.mark.parametrize("current", STEPS)
def test_late_writer_preserves_newer_steps_and_native_side_effects(story_romfs, source, current):
    flow, _, _, target = source
    path = f"Event/EventFlow/{flow}.bfevfl.zs"
    changes = lacs_guard.changes(story_romfs)
    rows = indexed(byml.read(_apply(changes, GAME_DATA_LIST, _game_data())))
    native = _flow(source)
    actual, trace = _execute(_apply(changes, path, native), rows, current)
    _, native_trace = _execute(native, rows, current)
    if STEPS.index(current) > STEPS.index(target):
        assert actual == current
        assert trace == [native_trace[0], native_trace[2]]
    else:
        assert actual == target
        assert trace == native_trace


@pytest.mark.dump
@pytest.mark.parametrize("bridge_and_blade", [False, True], ids=["options-off", "bridge-and-blade"])
def test_native_guard_preserves_every_other_event_and_saved_row(romfs, bridge_and_blade):
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)

    def read(path):
        return dictionaries.decompress(path, (romfs / path).read_bytes())

    changes = lacs_guard.changes(romfs)
    for flow, writer, _, _ in (FOREST, PRELUDE):
        path = f"Event/EventFlow/{flow}.bfevfl.zs"
        baseline = read(path)
        if flow == "AllSage" and bridge_and_blade:
            baseline = master_sword.force_transform(flow, "Event175")(baseline)
            baseline = reward_bridge.light_arrow_story(baseline)
        native = evfl.read(baseline)
        patched = evfl.read(changes[path](baseline))
        guarded = next(i for i, event in enumerate(native.flowchart.events) if event.name == writer)
        appended = patched.flowchart.events.pop()
        patched.flowchart.events[guarded] = replace(appended, name=writer)
        assert evfl.write(patched) == evfl.write(native), path

    baseline = read(GAME_DATA_LIST)
    if bridge_and_blade:
        baseline = reward_bridge.changes(mode="medallions", count=4)[GAME_DATA_LIST](baseline)
    native = byml.load(baseline)
    patched = byml.load(changes[GAME_DATA_LIST](baseline))
    added = patched.root["Data"]["BoolExp"][-2:]
    assert all(row["SaveFileIndex"] == -1 and row["ResetTypeValue"] == 0 for row in added)
    del patched.root["Data"]["BoolExp"][-2:]
    assert byml.dump(patched) == byml.dump(native)
