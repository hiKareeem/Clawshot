"""Invented minigame lifecycle; production progressive, bag and optional model writers."""

from test_key_bindings import key_analysis
from test_progressive_models import (
    GRANT,
    MP_MAX,
    ModelRun,
    compile_receipts,
    decoded,
    guest_steps,
    model_requests,
    model_sources,
    present,
)

from clawshot import treasure_game as tcg
from clawshot.formats import evfl
from clawshot.patch import bags, keys, ocarina
from clawshot.patch.progressive_carriers import CARRIER
from clawshot.progressive import CHAINS

FLOW = "MiniGame_SequentialChoiceTreasure"
WIN = FLOW + "_OpenClearTreasureBox"
BODY = "InventedSourceEntered"
CLEANUP = "InventedMinigameEnded"
ROOM = "InventedRoomFinished"
LOSS = "InventedLossFinished"


def sources():
    documents, rows = model_sources()
    documents[keys.POUCH].flowchart.actors.append(evfl.Actor("UISystemActor"))
    big = documents[keys.BIG].flowchart
    content = evfl.Argument("ContentName")
    give = len(big.events)
    big.events.extend(
        [
            evfl.SubFlowEvent(
                "GameReceipt", keys.POUCH, "GetPouchContentByActorNameForTreasureBox", params={"ActorName": content}
            ),
            evfl.SubFlowEvent(
                "OrdinaryReceipt",
                keys.POUCH,
                "GetPouchContentByActorNameForShowPickUpWindow",
                give + 2,
                {"ActorName": content},
            ),
            evfl.ActionEvent("OrdinaryPopup", 2, 1, params={"ActorName": content}),
            evfl.SubFlowEvent("FullDisplay", keys.POUCH, "DisplayGetByActorName", params={"ActorName": content}),
        ]
    )
    data, is_bool = keys._operation(big, "GameDataActor", "queries", "EventQueryIsBool")
    choose = len(big.events)
    big.events.append(
        evfl.SwitchEvent(
            "MiniOrOrdinary", data, is_bool, [(0, give), (1, give + 1)], {"BoolValue": evfl.Argument("IsMiniGame")}
        )
    )
    big.actors.append(evfl.Actor("PouchSystemActor"))
    pouch, can_add = keys._operation(big, "PouchSystemActor", "queries", "EventQueryCanAddToPorch")
    capacity = len(big.events)
    big.events.append(
        evfl.SwitchEvent("Fits", pouch, can_add, [(0, choose), (1, choose), (2, give + 3)], {"Actor": content})
    )
    first = guest_steps(big, capacity)
    big.entry_points.append(evfl.EntryPoint("InventedGenericContent", first, [give, give + 1, give + 3]))
    start = len(big.events)
    big.events.append(
        evfl.SubFlowEvent(
            "MiniGameEntry", "", "InventedGenericContent", params={"ContentName": content, "IsMiniGame": True}
        )
    )
    big.entry_points.append(evfl.EntryPoint("SuccessForMiniGame", start, [start]))
    source = evfl.Flowchart(
        FLOW,
        [evfl.Actor("GameDataActor", actions=["EventTriggerSetGameDataBool"])],
        [
            evfl.ActionEvent("SourceBody", 0, 0, 1, {"GameDataName": BODY, "Value": True}),
            evfl.SubFlowEvent("OpenPrize", "", "InventedOpenPrize", 2, {"ContentName": content}),
            evfl.ActionEvent("Win", 0, 0, 3, {"GameDataName": tcg.COLLECTED, "Value": True}),
            evfl.ActionEvent("End", 0, 0, params={"GameDataName": CLEANUP, "Value": True}),
            evfl.SubFlowEvent("Deliver", keys.BIG, "SuccessForMiniGame", params={"ContentName": content}),
            evfl.ActionEvent("Room", 0, 0, params={"GameDataName": ROOM, "Value": True}),
            evfl.ActionEvent("Loss", 0, 0, params={"GameDataName": LOSS, "Value": True}),
        ],
        [
            evfl.EntryPoint(WIN, 0, [1]),
            evfl.EntryPoint("InventedOpenPrize", 4, [4]),
            evfl.EntryPoint("Room", 5),
            evfl.EntryPoint("Loss", 6),
        ],
    )
    documents[FLOW] = evfl.EventFlowFile(FLOW, source)
    rows.append(
        {
            "__RowId": tcg.EVENT,
            "FlowchartFileName": f"Work/Event/EventFlow/{FLOW}.evfc",
            "EntryPointName": WIN,
            "Camera": "InventedNativeCamera",
        }
    )
    rows.sort(key=lambda row: row["__RowId"])
    analyzed = key_analysis(rows)
    next(row for row in analyzed if row["__RowId"] == tcg.EVENT)["SubFlowList"] = [keys.BIG, keys.POUCH]
    return documents, rows, analyzed


def compile_source(requests, *, models=False, finalize=True):
    documents, rows, analyzed = sources()
    plain = compile_receipts(documents, rows, analyzed, requests)
    if finalize:
        path = keys.flow_path(keys.POUCH)
        pouch = evfl.read(bags.transform(plain.data[path]))
        ocarina._add_helper(pouch.flowchart)
        ocarina.patch_grants(pouch.flowchart)
        plain = decoded(plain.bindings, plain.data | {path: evfl.write(pouch)})
    return present(plain, model_requests(plain, requests), enabled=models)


def content(family):
    return CARRIER if family == "Progressive Bomb Bag" else CHAINS[family][0].actor


class Run(ModelRun):
    def __init__(self, output, family, held=(), *, mp=0):
        super().__init__(output, content(family))
        self.state.update({tcg.COLLECTED: False, BODY: False, CLEANUP: False, ROOM: False, LOSS: False, MP_MAX: mp})
        for tier in held:
            self.state[f"IsGet.{tier.owned}"] = True
            self.stock[tier.actor] = 1

    def perform(self, operation, actor, params):
        if operation == GRANT and params.get("IsGetEvent") is not False:
            assert self.state[BODY] and not self.state[tcg.COLLECTED]
        super().perform(operation, actor, params)
