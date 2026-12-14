"""The real Kaepora fast-start writer precedes the real child trade progress guard."""

import pytest
from test_mido_schedule import STEPS
from test_trade_child import execute
from test_trade_child_chest import Run
from test_trade_child_chest import compiled as compiled
from test_trade_hatch import fixture as receipt_fixture

from clawshot.formats import evfl
from clawshot.generate import Settings
from clawshot.generate.trade import families
from clawshot.patch import gamedata, owl_skips, trade, trade_hatch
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
    values[child.HATCH_BEFORE] = Run(({}, definitions), stage=stage).expression(child.HATCH_BEFORE)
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
@pytest.mark.parametrize("egg_first", [False, True])
def test_deku_return_and_actual_egg_receipt_converge_without_rewinding_either_order(compiled, kaepora, mode, egg_first):
    _, definitions = compiled
    returning, _ = composed(mode, kaepora)
    receipt, commits = receipt_fixture()
    receipt = evfl.read(trade_hatch.receipt_transform(receipt.name, commits, child=True)(evfl.write(receipt)))
    stage, stock, fields = "Ready", {"Item_ZeldaLetter": 1}, {}
    for document in (receipt, returning) if egg_first else (returning, receipt):
        stock, fields, effects = execute(
            document, stock=stock, fields=fields, expressions=predicates(definitions, stage, inclusive=True)
        )
        for effect in effects:
            if effect[0] == "step":
                assert effect[1] == QUEST
                assert STEPS.index(effect[2]) >= STEPS.index(stage)
                stage = effect[2]
    assert stage == "Step03" and stock["Item_WeirdEgg"] == 1 and stock["Item_ZeldaLetter"] == 1
    assert not fields.get(child.CHECKS[0].flag, False)
    _, _, repeated = execute(returning, expressions=predicates(definitions, stage, inclusive=True))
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
