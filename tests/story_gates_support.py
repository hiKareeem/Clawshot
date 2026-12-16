"""Observe shop flow control and explicit Bool writes; do not emulate pouch setters or game presentation."""

import pytest

from clawshot.formats import evfl
from clawshot.patch import story_gates


def outcome(
    document,
    *,
    owned=(),
    fire=False,
    bombchu=False,
    funds=True,
    capacity=0,
    entry="Buy",
    messages=None,
    speaker="Npc_Hylia_018_Shop_Child",
    flags=None,
    trace=None,
    stop_at=None,
):
    chart = document.flowchart
    flags = flags if flags is not None else {"Market_Hylia_018_Shop_Talking": True}
    trace = trace if trace is not None else []
    arguments = {"ShopOwnerActorName": speaker, "GameDataName": "CallerFlag", "ASName": "Wait", "EmotionType": 0}
    stack = []
    at = chart.entry_point(entry).main_event

    def resolve(value):
        return arguments[str(value)] if isinstance(value, evfl.Argument) else value

    for _ in range(150):
        if at == evfl.NONE:
            if stack:
                at, arguments = stack.pop()
                continue
            return "End"
        event = chart.events[at]
        if isinstance(event, evfl.ReturnEvent):
            return event.name
        params = {name: resolve(value) for name, value in (event.params or {}).items()}
        if isinstance(event, evfl.SubFlowEvent):
            assert event.flowchart in ("", chart.name), event
            trace.append((event.name, "call", event.entry_point))
            if event.entry_point == stop_at:
                return f"handoff:{stop_at}"
            stack.append((event.next, arguments))
            arguments = params
            at = chart.entry_point(event.entry_point).main_event
            continue
        actor = chart.actors[event.actor]
        if isinstance(event, evfl.ActionEvent):
            operation = actor.actions[event.action]
            trace.append((event.name, operation, params))
            if operation == "EventTalk":
                message = params["MessageId"]
                if params.get("ChangeMstxtForActor", False):
                    message = f"EventFlowMsg/{speaker}:{message.split(':')[1]}"
                if messages is not None:
                    messages.append(message)
            elif operation == "EventTriggerSetGameDataBool":
                flags[params["GameDataName"]] = params["Value"]
            elif operation not in ("EventTriggerChangeEmotion", "EventPlayAS"):
                pytest.fail(f"unexpected shop action: {event!r} / {operation}")
            at = event.next
            continue
        assert isinstance(event, evfl.SwitchEvent), event
        operation = actor.queries[event.query]
        if operation == "EventQueryCheckShopSelectItemName":
            result = 7 if bombchu else 4
        elif operation == "EventQueryIsGameDataBoolExp":
            value = (
                fire
                if params["GameDataName"] == story_gates.FIRE_COMPLETE
                else flags.get(params["GameDataName"], False)
            )
            result = 0 if value else 1
        elif operation == "EventQueryIsGameDataBool":
            result = 0 if flags.get(params["GameDataName"], False) else 1
        elif operation == "EventQueryIsExistInPouch":
            result = 0 if params["Actor"] in owned else 1
        elif operation == "EventQueryCheckBuyResult":
            result = 0 if funds else 1
        elif operation == "EventQueryCanAddToPorchByGameData":
            result = capacity
        else:
            pytest.fail(f"unexpected shop query: {event!r} / {operation}")
        at = dict(event.cases)[result]
    pytest.fail(f"shop entry did not finish: {entry}, at={at}, event={chart.events[at]!r}, trace={trace!r}")
