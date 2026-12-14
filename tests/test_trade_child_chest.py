"""Execute serialized key/bag/hatch/ocarina composition, then the castle's real step-and-stock gate."""

from collections import Counter

import pytest
from test_gifts import game_data_list
from test_key_bindings import PRESENTATION, key_analysis, key_sources
from test_mido_schedule import STEPS, expression, game_data
from test_trade_child import execute, hatch_fixture, source_fixture

from clawshot.formats import byml, evfl
from clawshot.patch import bags, keys, ocarina, trade_child, trade_hatch
from clawshot.patch.key_targets import DungeonGrant
from clawshot.save import key

EGG = "Item_WeirdEgg"
CUCCO = "Item_AlarmCucco"
LETTER = "Item_ZeldaLetter"


@pytest.fixture(scope="module")
def compiled():
    documents, rows = key_sources()
    pouch = documents[keys.POUCH].flowchart
    pouch.events[0].name = "Event0"
    pouch.actors[0].params = {"EventMemberCreateMethod": 0}
    pouch.actors.append(evfl.Actor("UISystemActor", params={"EventMemberCreateMethod": 0}))
    _, changes = keys.compile_bindings(
        documents, rows, key_analysis(rows), [(keys.SMALL, DungeonGrant("ForestTemple", "SmallKey", named=True))]
    )
    documents = {
        name: evfl.read(changes[keys.flow_path(name)](evfl.write(document)))
        if keys.flow_path(name) in changes
        else document
        for name, document in documents.items()
    }
    pouch = documents[keys.POUCH].flowchart
    bags.patch_flow(pouch)
    documents[keys.POUCH] = evfl.read(
        trade_hatch.receipt_transform(keys.POUCH, ("Event0",), child=True)(evfl.write(documents[keys.POUCH]))
    )
    pouch = documents[keys.POUCH].flowchart
    ocarina._add_helper(pouch)
    ocarina.patch_grants(pouch)
    documents = {name: evfl.read(evfl.write(document)) for name, document in documents.items()}
    definitions = game_data_list()
    definitions["Data"]["Enum"] = game_data()["Data"]["Enum"]
    definitions["Data"]["BoolExp"].append(
        expression(
            "Goto_HyruleCastle_IsAfter_Step02_01_Exp",
            [[12, key("Step_Goto_HyruleCastle")], [2, key("Step02_01")]],
        )
    )
    # One extra saved enum pair; the existing full synthetic header/section layout stays intact.
    for name in ("SaveDataOffsetPos", "SaveDataSize"):
        definitions["MetaData"][name][0] = byml.I32(definitions["MetaData"][name][0] + 8)
    for name in ("AllDataSaveOffset", "AllDataSaveSize"):
        definitions["MetaData"][name] = byml.I32(definitions["MetaData"][name] + 8)
    definitions = byml.read(trade_child.definitions_transform(byml.write(definitions)))
    return {name: document.flowchart for name, document in documents.items()}, definitions


class Run:
    def __init__(self, compiled, stage="Step02_01", *, owned=False, succeeds=True):
        self.charts, self.definitions = compiled
        self.stage = stage
        self.stock = Counter({EGG: int(owned), LETTER: 1})
        self.fields = {}
        self.strings = {}
        self.effects = []
        self.succeeds = succeeds

    def expression(self, name):
        row = next(row for row in self.definitions["Data"]["BoolExp"] if row["Hash"] == key(name))
        enums = {int(row["Hash"]): row for row in self.definitions["Data"]["Enum"]}
        commands, values = iter(row["Values"]), []
        for op, operand in commands:
            if op in (1, 11, 12):
                literal_op, literal = next(commands)
                assert literal_op == 2
                enum = enums[int(operand)]
                current, target = enum["RawValues"].index(self.stage), list(enum["Values"]).index(literal)
                # Exercise the inclusive boundary too: equality must be explicitly excluded by the predicate.
                values.append(current == target if op == 1 else current <= target if op == 11 else current >= target)
            elif op == 5:
                values.append(not values.pop())
            elif op == 3:
                right, left = values.pop(), values.pop()
                values.append(left and right)
            else:
                raise AssertionError((name, op, operand))
        assert len(values) == 1
        return values[0]

    def entry(self, flow, entry, arguments=None):
        chart = self.charts[flow]
        arguments = dict(arguments or {})
        index = chart.entry_point(entry).main_event
        for _ in range(600):
            if index == evfl.NONE:
                return
            event = chart.events[index]
            params = {
                name: arguments[str(value)] if isinstance(value, evfl.Argument) else value
                for name, value in (event.params or {}).items()
            }
            if isinstance(event, evfl.SubFlowEvent):
                self.entry(event.flowchart or flow, event.entry_point, {**arguments, **params})
                index = event.next
                continue
            actor = chart.actors[event.actor]
            if isinstance(event, evfl.SwitchEvent):
                query = actor.queries[event.query]
                if query == "EventQueryTreasureBoxIsDungeonCommonItemInside":
                    result = 4  # These cases deliver a trade item/currency, never a dungeon item.
                elif query == "EventQueryIsGameDataString64":
                    result = 0 if self.strings.get(params["GameDataName"]) == params["Value"] else 1
                elif query == "EventQueryIsExistInPouch":
                    result = 0 if self.stock[params["Actor"]] >= params["Num"] else 1
                elif query == "EventQueryIsGameDataBoolExp":
                    result = 0 if self.expression(params["GameDataName"]) else 1
                elif query == "EventQueryIsGameDataBool":
                    result = 0 if self.fields.get(params["GameDataName"], False) else 1
                else:
                    raise AssertionError((flow, event.name, query, params))
                index = dict(event.cases)[result]
                continue
            action = actor.actions[event.action]
            if action == "EventTriggerAddOrRemovePouchContent":
                if params["Num"] < 0 or self.succeeds:
                    self.stock[params["Actor"]] = max(0, min(1, self.stock[params["Actor"]] + params["Num"]))
                if params.get("IsSetMessageTargetActorName"):
                    self.strings[bags.MESSAGE_TARGET] = params["Actor"]
            elif action == "EventTriggerSetGameDataString64":
                self.strings[params["GameDataName"]] = params["Value"]
            elif action == "EventTriggerSetForGetWindow":
                self.strings[bags.MESSAGE_TARGET] = params["Actor"]
            elif action == "EventTriggerSetGameDataBool":
                self.fields[params["GameDataName"]] = params["Value"]
            elif action == "EventExecuteProgressChallengeStep":
                assert params["ChallengeName"] == "Goto_HyruleCastle"
                self.stage = params["StepName"]
                self.effects.append(self.stage)
            elif action not in PRESENTATION and action != "EventTalk":
                raise AssertionError((flow, event.name, action, params))
            index = event.next
        raise AssertionError("compiled receipt did not terminate")

    def chest(self, flow, reward=EGG):
        self.entry(flow, "Success", {"ContentName": reward, "IsMiniGame": False})

    def castle_area(self):
        # Area_73af's contact branch is additionally gated by exact native Step03, not day/night.
        if self.stage != "Step03":
            return False
        self.charts = {**self.charts, "Goto_HyruleCastle": hatch_fixture().flowchart}
        self.entry("Goto_HyruleCastle", "Step03_01_Npc_Navi_StepStart")
        return self.stage == "Step03_02"


@pytest.mark.parametrize("chest", (keys.SMALL, keys.BIG))
@pytest.mark.parametrize("stage", STEPS)
def test_compiled_chest_receipt_arms_only_early_stages_then_native_area_hatches(compiled, chest, stage):
    run = Run(compiled, stage)
    run.chest(chest)
    early = STEPS.index(stage) < STEPS.index("Step03")
    assert run.stock[EGG] == 1 and run.stock[LETTER] == 1
    assert run.stage == ("Step03" if early else stage)
    assert run.effects == (["Step03"] if early else [])
    assert not run.fields.get(trade_child.CHECKS[0].flag, False)
    hatches = early or stage == "Step03"
    assert run.castle_area() is hatches
    assert run.stock[EGG] == int(not hatches)
    assert run.stock[CUCCO] == int(hatches)
    assert run.stock[LETTER] == 1


@pytest.mark.parametrize("chest", (keys.SMALL, keys.BIG))
@pytest.mark.parametrize(
    "owned,succeeds,reward", [(True, True, EGG), (False, False, EGG), (False, True, "TBox_Rupee_Blue")]
)
def test_duplicate_failed_or_non_egg_receipt_cannot_arm_the_area(compiled, chest, owned, succeeds, reward):
    run = Run(compiled, owned=owned, succeeds=succeeds)
    run.chest(chest, reward)
    assert run.stage == "Step02_01" and not run.effects
    assert run.castle_area() is False
    assert run.stock[EGG] == int(owned)
    assert run.stock[CUCCO] == 0 and run.stock[LETTER] == 1


def test_malon_source_without_egg_cannot_arm_area_but_later_remote_receipt_can(compiled):
    run = Run(compiled)
    stock, flags, effects = execute(source_fixture(trade_child.CHECKS[0], "TBox_Rupee_Blue"), stock=run.stock)
    run.stock, run.fields = stock, flags
    assert not any(effect[0] == "step" for effect in effects)
    assert run.fields[trade_child.CHECKS[0].flag] is True
    assert not run.castle_area() and run.stock[CUCCO] == 0
    run.chest(keys.SMALL)
    assert run.stage == "Step03" and run.castle_area()
    assert run.stock[EGG] == 0 and run.stock[CUCCO] == 1 and run.stock[LETTER] == 1
