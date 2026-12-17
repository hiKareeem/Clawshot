"""Data execution only: maps, receipts and UI admission, not an engine/fade simulation."""

from collections import deque

from test_child_sword import EQUIPPED, KOKIRI, MASTER, initial
from test_child_sword import run as era_run
from test_scene_handoff import run as pouch_run

from clawshot.formats import evfl


def operation(chart, event):
    actor = chart.actors[event.actor]
    return actor.name, actor.actions[event.action] if isinstance(event, evfl.ActionEvent) else actor.queries[
        event.query
    ]


class PullRun:
    def __init__(self, charts, settings, *, visibility="buffered", owned=False):
        self.charts = charts
        self.rows = {
            row["__RowId"]: (row["FlowchartFileName"].split("/")[-1].removesuffix(".evfc"), row["EntryPointName"])
            for row in settings
            if "FlowchartFileName" in row and "EntryPointName" in row
        }
        self.state = initial("", owned=True, child=True)
        self.state.update(
            {
                "stock": {KOKIRI: 1, MASTER: int(owned)},
                "IsGet." + MASTER: owned,
                "PouchData." + MASTER + ".StockNum": int(owned),
                "life": 1,
                "max_life": 12,
                "world_time": 21,
            }
        )
        self.visibility = visibility
        self.visible = True
        self.queue = deque()
        self.maps = []
        self.effects = []
        self.transitions = []

    def execute(self, flow, entry):
        chart = self.charts[flow]
        point = chart.entry_point(entry)
        at = point.main_event
        for _ in range(300):
            if at == evfl.NONE:
                return
            event = chart.events[at]
            params = getattr(event, "params", None) or {}
            if isinstance(event, evfl.SubFlowEvent):
                if event.flowchart == "ReplaceEquipmentForEraChange":
                    era_run(
                        self.charts[event.flowchart],
                        self.state,
                        self.state["stock"],
                        child=self.state["Sequence_IsChildhood"],
                        visibility=self.visibility,
                    )
                elif event.flowchart == "GetPouchContent":
                    assert self.visible, ("Dialog in white boot handoff", flow, event)
                    assert at in point.sub_flow_events, (entry, event)
                    self.get(params["ActorName"])
                else:
                    self.execute(event.flowchart or flow, event.entry_point)
                at = event.next
                continue
            if isinstance(event, evfl.SwitchEvent):
                _, op = operation(chart, event)
                if op == "EventQueryHavePlayedEvent":
                    answer = self.state.get("HavePlayedEvent." + params["EventName"], False)
                elif op == "EventQueryIsExistInPouch":
                    answer = self.state["stock"].get(params["Actor"], 0) >= params["Num"]
                else:
                    raise AssertionError((flow, event))
                at = dict(event.cases).get(0 if answer else 1, evfl.NONE)
                continue
            assert isinstance(event, evfl.ActionEvent), (flow, event)
            actor, op = operation(chart, event)
            self.effects.append((op, dict(params)))
            if op == "EventTransition":
                name = params["EventName"]
                self.transitions.append(name)
                if name == "Market_Child_Field_ChildToAdult":
                    return  # Its unchanged native movie has separate full-cut coverage.
                assert name.startswith("Clawshot_FirstPull_"), ("Entered a long movie", name)
                self.execute(*self.rows[name])
                self.state["HavePlayedEvent." + name] = True
            elif op == "EventTriggerSetGameDataBool":
                self.state[params["GameDataName"]] = params["Value"]
            elif op == "EventTriggerAddOrRemovePouchContent":
                assert params["IsGetEvent"] is False, ("Blocking pedestal receipt", event)
                item = params["Actor"]
                self.state["stock"][item] = self.state["stock"].get(item, 0) + params["Num"]
                self.state["IsGet." + item] = True
                self.state["PouchData." + item + ".StockNum"] = self.state["stock"][item]
                if params["IsEquipDIrect"]:
                    self.state[EQUIPPED] = item
            elif op == "EventReserveBancChange":
                self.maps.append((params["NextBanc"], self.state["Sequence_IsChildhood"], params["BootEventName"]))
                self.queue.append(params["BootEventName"])
                self.visible = False
            elif op == "EventEventFadeIn":
                self.visible = True
            elif op == "EventEventFadeOut":
                self.visible = False
            elif op == "EventExecuteProgressChallengeStep":
                self.state["Step_" + params["ChallengeName"]] = params["StepName"]
            elif op == "EventTriggerHealLifeMax":
                self.state["life"] = self.state["max_life"]
            elif op == "EventTriggerPlayerHealMPMax":
                self.state["mp_full"] = True
            elif op == "EventPlayerWarpToTargetPosAndRot":
                self.state["position"] = params["Position"]
            elif op == "EventTriggerZeldaNotesSimpleAddNPCTalkCount":
                self.state["talk_count"] = self.state.get("talk_count", 0) + 1
            elif op == "EventTriggerStartInGameBgm":
                self.state["bgm"] = "gameplay"
            else:
                assert (actor, op) in {
                    ("GameSystemActor", "EventTriggerBancRequestBeforehandLoad"),
                    ("GameSystemActor", "EventTriggerZeldaNotesRequestSendDailyScreenShot"),
                    ("EventSystemActor", "EventWait"),
                    ("Player_Event", "EventTriggerParticipateEvent"),
                    ("UISystemActor", "EventTriggerSetDisplayHeartGauge"),
                    ("UISystemActor", "EventWaitHeartGaugeStable"),
                    ("SoundSystemActor", "EventTriggerStopInGameBgm"),
                }, (flow, event, op)
            at = event.next
        raise AssertionError(("First-pull path did not terminate", flow, entry, self.effects))

    def get(self, actor):
        # Enter the actual actor-argument wrapper via a tiny serialized caller.
        call = evfl.Flowchart(
            "GetCaller",
            events=[
                evfl.SubFlowEvent(
                    "Receive", "GetPouchContent", "GetPouchContentByActorName", params={"ActorName": actor}
                )
            ],
            entry_points=[evfl.EntryPoint("Receive", 0, [0])],
        )
        self.charts[call.name] = evfl.read(evfl.write(evfl.EventFlowFile(call.name, call))).flowchart
        pouch_run(self.charts, {}, call.name, "Receive", self.state, data_only=True)

    def first(self):
        self.execute("DoorOfTime", "DoorOfTime_Draw")
        while self.queue:
            self.execute(*self.rows[self.queue.popleft()])
        return self
