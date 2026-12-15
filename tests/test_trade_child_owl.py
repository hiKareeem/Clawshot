"""The real Kaepora fast-start writer precedes the real child trade progress guard."""

import pytest
from test_mido_schedule import STEPS
from test_trade_child import execute
from test_trade_child_chest import Run
from test_trade_child_chest import compiled as compiled

from clawshot.formats import evfl
from clawshot.generate import Settings
from clawshot.generate.trade import families
from clawshot.patch import gamedata, keys, owl_skips, trade
from clawshot.patch import trade_child as child
from clawshot.patch.plan import PatchError
from clawshot.save import key

FLOW = "Dm_SY_BancChange_EscapeDungeon"
QUEST = "Goto_HyruleCastle"


def native_return():
    chart = evfl.Flowchart(
        FLOW,
        [
            evfl.Actor("ChallengeSystemActor", actions=["EventExecuteProgressChallengeStep"]),
            evfl.Actor("GameDataActor"),
            evfl.Actor("Synthetic", actions=["Finish"]),
        ],
        [
            evfl.ActionEvent(
                "Event4",
                0,
                0,
                1,
                {
                    "IsWaitEnd": True,
                    "ChallengeName": QUEST,
                    "StepName": "Step01",
                    "IsIgnoreCompletedChallenge": True,
                    "IsIgnoreChallengeProgressUI": False,
                },
            ),
            evfl.ActionEvent("NativeTail", 2, 0),
        ],
        [evfl.EntryPoint("Give", 0)],
    )
    return evfl.EventFlowFile(chart.name, flowchart=chart)


def composed(mode, kaepora):
    settings = Settings(
        shuffle=("Chest", "Gift"),
        shuffle_trade_items=mode,
        fast_start=("kaepora",) if kaepora else (),
    )
    native = evfl.write(native_return())
    initial = gamedata.changes(gamedata.select(gamedata.load(), list(settings.fast_start)))
    legacy = initial.get(owl_skips.DEKU_RETURN, lambda data: data)(native)
    result = legacy
    if "child" in families(settings.shuffle_trade_items):
        result = child.progress_transform(FLOW, child.PROGRESS[FLOW])(result)
    return evfl.read(result), legacy


def predicates(definitions, stage, inclusive):
    """Evaluate the emitted before-step operands, including either native equality convention."""
    enum = next(row for row in definitions["Data"]["Enum"] if row["Hash"] == key("Step_" + QUEST))
    current = list(enum["RawValues"]).index(stage)
    values = {}
    for target in ("Step01", "Step02"):
        name = child.before_flag(QUEST, target)
        row = next(row for row in definitions["Data"]["BoolExp"] if row["Hash"] == key(name))
        (operation, variable), (literal_operation, literal) = row["Values"]
        assert operation == 11 and variable == enum["Hash"] and literal_operation == 2
        wanted = list(enum["Values"]).index(literal)
        values[name] = current <= wanted if inclusive else current < wanted
    return values


@pytest.mark.parametrize("kaepora", [False, True], ids=["natural-owl", "kaepora"])
@pytest.mark.parametrize("mode", ["off", "child", "both"])
@pytest.mark.parametrize("stage", STEPS)
@pytest.mark.parametrize("inclusive", [False, True], ids=["strict-before", "inclusive-before"])
def test_owl_trade_matrix_uses_effective_target_and_keeps_later_progress(
    compiled, tmp_path, kaepora, mode, stage, inclusive
):
    _, definitions = compiled
    document, legacy = composed(mode, kaepora)
    target = "Step02" if kaepora else "Step01"
    writer = next(event for event in document.flowchart.events if event.name == "Event4")
    assert writer.params["StepName"] == target
    if mode == "off":
        # The real OFF producer reads no native inputs, and the existing owl output is unchanged.
        assert trade.build(tmp_path / "no-dump", {}, mode=mode).changes == ()
        assert evfl.write(document) == legacy
    else:
        guard = document.flowchart.events[document.flowchart.entry_point("Give").main_event]
        assert isinstance(guard, evfl.SwitchEvent)
        assert guard.params == {"GameDataName": child.before_flag(QUEST, target)}
    _, _, effects = execute(document, expressions=predicates(definitions, stage, inclusive))
    before = STEPS.index(stage) <= STEPS.index(target) if inclusive else STEPS.index(stage) < STEPS.index(target)
    expected = [("step", QUEST, target)] if mode == "off" or before else []
    assert effects == [*expected, ("finish",)]
    if mode != "off" and STEPS.index(stage) > STEPS.index(target):
        assert not any(effect[0] == "step" for effect in effects)


@pytest.mark.parametrize("kaepora", [False, True])
@pytest.mark.parametrize("mode", ["child", "both"])
@pytest.mark.parametrize("cucco_first", [False, True])
def test_deku_return_and_cucco_receipt_do_not_arm_an_egg_or_change_each_others_inventory(
    compiled, kaepora, mode, cucco_first
):
    _, definitions = compiled
    returning, _ = composed(mode, kaepora)
    run = Run(compiled, "Ready", deferred=True)
    for receiving in (True, False) if cucco_first else (False, True):
        if receiving:
            run.chest(keys.SMALL)
        else:
            run.stock, run.fields, effects = execute(
                returning,
                stock=run.stock,
                fields=run.fields,
                expressions=predicates(definitions, run.stage, inclusive=True),
            )
            for effect in effects:
                if effect[0] == "step":
                    run.stage = effect[2]
    assert run.stage == ("Step02" if kaepora else "Step01")
    assert run.stock["Item_AlarmCucco"] == run.stock["Item_ZeldaLetter"] == 1
    assert run.stock["Item_WeirdEgg"] == 0
    assert not run.fields.get(child.CHECKS[0].flag, False)
    run.stage = "Step04"
    _, _, repeated = execute(returning, expressions=predicates(definitions, run.stage, inclusive=True))
    assert repeated == [("finish",)]


@pytest.mark.parametrize("fault", ["later-step", "quest", "actor", "operation", "other-flow", "other-event"])
def test_only_the_exact_audited_owl_boundary_accepts_step02(fault):
    document = evfl.read(owl_skips.advance_skipped_field_quest(evfl.write(native_return())))
    chart = document.flowchart
    event = chart.events[0]
    if fault == "later-step":
        event.params["StepName"] = "Step03"
    elif fault == "quest":
        event.params["ChallengeName"] = "AnotherQuest"
    elif fault == "actor":
        chart.actors[0].name = "AnotherActor"
    elif fault == "operation":
        chart.actors[0].actions[0] = "AnotherOperation"
    elif fault == "other-flow":
        document.name = chart.name = "AnotherFlow"
    else:
        event.name = "AnotherEvent"
    writes = {event.name: (QUEST, "Step01")}
    with pytest.raises(PatchError, match="child progress boundary differs"):
        child.progress_transform(chart.name, writes)(evfl.write(document))
