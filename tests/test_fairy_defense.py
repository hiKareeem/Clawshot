"""Invented Courage handovers retain grants, waits and cleanup without a false defense HUD."""

from copy import deepcopy
from dataclasses import replace

import pytest
from test_fairy_heal import ARG, DEMO, FAIRIES, SHARED, scene, transforms_step

from clawshot.formats import evfl
from clawshot.patch import gifts

DEFENSE = "Item_FairyBless_DefenseDouble"
WRAPPER = "GetInEvent_GreatFairyCourge"


def shared():
    return evfl.Flowchart(
        SHARED,
        [
            evfl.Actor(
                "UISystemActor",
                actions=[
                    "EventTriggerReserveBornHeartGaugeDefence",
                    "EventTriggerSetDisplayHeartGauge",
                    "EventBornHeartGaugeDefence",
                ],
            ),
            evfl.Actor("EventSystemActor", actions=["EventWait"]),
        ],
        [
            evfl.SubFlowEvent("Event11", "", DEMO, 1, ARG),
            evfl.ActionEvent("Event176", 0, 0, 2),
            evfl.ActionEvent("Event173", 0, 1, 3, {"IsDisplayHeartGauge": True}),
            evfl.ActionEvent("Event247", 1, 0, 4, {"IsWaitEnd": True, "Frames": 100}),
            evfl.ActionEvent("Event245", 0, 2, 5, {"IsWaitEnd": True}),
            evfl.ActionEvent("Event143", 1, 0, 6, {"IsWaitEnd": True, "Frames": 30}),
            evfl.SubFlowEvent("Event111", "ActionGuide", "ActionGuide", 7, ARG),
            evfl.ForkEvent("Event80", 10, [8, 9]),
            evfl.SubFlowEvent("CleanupA", "Native", "DeleteShownItem"),
            evfl.SubFlowEvent("CleanupB", "Native", "StopEffect"),
            evfl.JoinEvent("CleanupJoin", 11),
            evfl.SubFlowEvent("SceneEnd", "Native", "ReturnToCinematic"),
            evfl.SubFlowEvent("Event3", "GetPouchContent", "GetPouchContentByActorName", params=ARG),
        ],
        [evfl.EntryPoint(WRAPPER, 0, [0, 6]), evfl.EntryPoint(DEMO, 12, [12])],
    )


def change(item):
    step = replace(
        transforms_step(),
        id="Dm_FairyFountain_Courage/Event144",
        flow="Dm_FairyFountain_Courage",
        event="Event144",
        call=f"{SHARED}:{WRAPPER}",
        vanilla_item=DEFENSE,
    )
    return gifts.GiftChange(gifts.Rule("OGC Great Fairy Reward", "swap"), (step,), item)


def operations(chart, entry):
    def walk(index):
        while index != evfl.NONE:
            event = chart.events[index]
            if isinstance(event, evfl.SubFlowEvent):
                if not event.flowchart:
                    yield from walk(chart.entry_point(event.entry_point).main_event)
                else:
                    yield event.flowchart, event.entry_point, event.params
            elif isinstance(event, evfl.ActionEvent):
                actor = chart.actors[event.actor]
                yield actor.name, actor.actions[event.action], event.params
            elif isinstance(event, evfl.ForkEvent):
                for branch in event.forks:
                    yield from walk(branch)
                index = event.join
                continue
            index = event.next

    return list(walk(chart.entry_point(entry).main_event))


@pytest.mark.parametrize("item", ["Item_Hammer", "Obj_Heart_Container", "Obj_Heart_Piece"])
def test_replacement_uses_one_correct_grant_and_keeps_both_waits_and_native_cleanup(item):
    award = change(item)
    source = scene(FAIRIES[0], DEFENSE)
    before = shared()
    handover = deepcopy(before)
    gifts.patch_flowchart(source, source.name, [award])
    gifts.patch_flowchart(handover, SHARED, [award])
    entry = source.events[0].entry_point
    result = operations(handover, entry)
    assert not any("Defence" in operation for _, operation, _ in result)
    assert ("UISystemActor", "EventTriggerSetDisplayHeartGauge", {"IsDisplayHeartGauge": True}) in result
    assert [params["Frames"] for _, operation, params in result if operation == "EventWait"] == [100, 30]
    assert result[-3:] == [
        ("Native", "DeleteShownItem", None),
        ("Native", "StopEffect", None),
        ("Native", "ReturnToCinematic", None),
    ]
    grants = [(owner, operation, params) for owner, operation, params in result if owner == "GetPouchContent"]
    heart = item.startswith("Obj_Heart_")
    assert grants == [
        (
            "GetPouchContent",
            "GetPouchContentByActorName_ForGetInEvent" if heart else "GetPouchContentByActorName",
            {**ARG, "IsGetInEvent": True} if heart else ARG,
        )
    ]
    assert sum(owner == "Dm_SY_Get" and operation == "CheckHeart" for owner, operation, _ in result) == int(heart)
    assert handover.events[: len(before.events)] == before.events
    assert handover.entry_points[: len(before.entry_points)] == before.entry_points
    assert source.events[3:8] == scene(FAIRIES[0], DEFENSE).events[3:8]  # Cinematic/heal/farewell untouched.
    document = evfl.EventFlowFile(SHARED, flowchart=handover)
    assert evfl.read(evfl.write(document)) == document
    assert SHARED in gifts.flows_changed([award])


def test_actual_defense_gift_retains_native_reservation_animation_and_entry():
    award = change(DEFENSE)
    chart = shared()
    before = deepcopy(chart)
    gifts.patch_flowchart(chart, SHARED, [award])
    assert chart == before
    assert SHARED not in gifts.flows_changed([award])
    assert [op for _, op, _ in operations(chart, WRAPPER) if "Defence" in op] == [
        "EventTriggerReserveBornHeartGaugeDefence",
        "EventBornHeartGaugeDefence",
    ]


@pytest.mark.parametrize("damage", ["reserve", "animate", "edge", "wait"])
def test_changed_defense_display_contract_is_not_silently_bypassed(damage):
    chart = shared()
    if damage == "reserve":
        chart.actors[0].actions[0] = "AnotherAction"
    elif damage == "animate":
        chart.events[4].params = {"IsWaitEnd": False}
    elif damage == "edge":
        chart.events[3].next = 5
    else:
        chart.events[3].params["Frames"] = 99
    with pytest.raises(gifts.GiftPatchError, match="fairy defense"):
        gifts.patch_flowchart(chart, SHARED, [change("Item_Hammer")])
