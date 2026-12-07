"""Exercise the gift writer with an invented first-visit grant and a shared animation/ordinary-get wrapper."""

from copy import deepcopy
from dataclasses import replace

import pytest

from clawshot.census.definitions import Definition
from clawshot.census.gifts import Gift
from clawshot.formats import evfl
from clawshot.patch import gifts, items

SITE = "Dm_FairyFountain_Din"
SHARED = "Dm_SY_GetInEvent"
WRAPPER = "GetInEvent_GreatFairyDin"
DEMO = "GetInEvent_DemoNotLookAtTurnOff"
ARG = {"ActorName": evfl.Argument("ActorName")}

FAIRIES = (
    ("Courage", "Event144", "Event116", "Event34", "Dm_fairyFountain_Courage_0004"),
    ("Din", "Event212", "Event206", "Event44", "Dm_FairyFountain_Din_0006_01"),
    ("Frore", "Event174", "Event126", "Event31", "Dm_FairyFountain_Frore_0004_01"),
    ("Nayru", "Event163", "Event109", "Event34", "Dm_FairyFountain_Nayru_0004"),
    ("Power", "Event141", "Event126", "Event33", "Dm_FairyFountain_Power_0004"),
    ("Wisdom", "Event144", "Event106", "Event34", "Dm_FairyFountain_Wisdom_0004"),
)


def encoded(flow, events, entries, actors=()):
    return evfl.write(evfl.EventFlowFile(flow, flowchart=evfl.Flowchart(flow, list(actors), events, entries)))


def scene(fairy, actor):
    suffix, grant, fork, talk, label = fairy
    flow = "Dm_FairyFountain_" + suffix
    return evfl.Flowchart(
        flow,
        [
            evfl.Actor("Fairy", actions=["EventTalk"]),
            evfl.Actor("GameDataActor", actions=["EventTriggerSetGameDataBool"], queries=["EventQueryIsGameDataBool"]),
        ],
        [
            evfl.SubFlowEvent(
                grant,
                SHARED,
                gifts._COURAGE_WRAPPER if suffix == "Courage" else WRAPPER,
                7 if suffix == "Power" else evfl.NONE,
                {"ActorName": actor},
            ),
            evfl.ForkEvent(fork, 4, [2, 3]),
            evfl.ActionEvent(talk, 0, 0, params={"MessageId": f"EventFlowMsg/{flow}:{label}"}),
            evfl.SubFlowEvent("Animation", "Native", "Animate"),
            evfl.JoinEvent("Join", 5),
            evfl.SubFlowEvent("Heal", "TriForcePoint", "Recover", 6),
            evfl.ActionEvent("Farewell", 0, 0, params={"MessageId": "Synthetic farewell"}),
            evfl.SubFlowEvent("Event35", "ActionGuide", "OpenActionGuideSceenForce", params={"ActionGuideType": 5}),
            evfl.SwitchEvent("Gate", 1, 0, [(0, 0), (1, 5)], {"GameDataName": "IsGet.NativePrize", "Index": -1}),
        ],
        [evfl.EntryPoint("Give", 8, [0, 3, 5, 7]), evfl.EntryPoint("C16", 1, [3, 5])],
    )


def source(actor):
    return evfl.write(evfl.EventFlowFile(SITE, flowchart=scene(FAIRIES[1], actor)))


def handover(binding):
    return encoded(
        SHARED,
        [
            evfl.SubFlowEvent("Show", "Native", "Animate", 1),
            evfl.SubFlowEvent("Event3", "GetPouchContent", "GetPouchContentByActorName", params=binding),
            evfl.SubFlowEvent("First", "", DEMO, 3, ARG),
            evfl.SubFlowEvent("Bye", "Native", "Finish"),
        ],
        [evfl.EntryPoint(DEMO, 0, [0, 1]), evfl.EntryPoint(WRAPPER, 2, [2, 3])],
    )


def transforms(item):
    step = Gift(
        f"{SITE}/Event212",
        "npc_gift",
        SITE,
        SITE,
        ("Give",),
        "Event212",
        f"{SHARED}:{WRAPPER}",
        "ActorName",
        "NativePrize",
        "",
    )
    change = gifts.GiftChange(gifts.Rule("DMT Great Fairy Reward", "swap"), (step,), item)
    return gifts.file_changes([change], {SITE: SITE, SHARED: SHARED})


def calls(chart, name):
    """External operations, in execution order; follow private local calls and their returns."""
    i = chart.entry_point(name).main_event
    while i != evfl.NONE:
        e = chart.events[i]
        if e.flowchart:
            yield (e.flowchart, e.entry_point, e.params)
        else:
            yield from calls(chart, e.entry_point)
        i = e.next


@pytest.mark.parametrize("actor", ["Obj_Heart_Container", "Obj_Heart_Piece"])
def test_fairy_replaces_immediate_effect_with_one_native_in_event_award(actor):
    changes = transforms(actor)
    src = evfl.read(changes[SITE](source("NativePrize"))).flowchart.events[0]
    native = handover(ARG)
    shared = evfl.read(changes[SHARED](native)).flowchart
    assert src.params == {"ActorName": actor}
    assert list(calls(shared, src.entry_point)) == [
        ("Native", "Animate", None),
        ("GetPouchContent", "GetPouchContentByActorName_ForGetInEvent", {**ARG, "IsGetInEvent": True}),
        ("Dm_SY_Get", "CheckHeart", ARG),
        ("Native", "Finish", None),
    ]
    assert list(calls(shared, WRAPPER)) == list(calls(evfl.read(native).flowchart, WRAPPER))


@pytest.mark.parametrize("fairy", FAIRIES)
@pytest.mark.parametrize("actor", ["Item_Hammer", "Obj_Heart_Container", "Obj_Heart_Piece"])
def test_shuffled_explanation_is_removed_without_losing_award_flag_heal_or_farewell(fairy, actor):
    before = scene(fairy, "NativePrize")
    chart = deepcopy(before)
    step = replace(
        transforms_step(),
        id=f"{chart.name}/{fairy[1]}",
        flow=chart.name,
        event=fairy[1],
        call=f"{SHARED}:{chart.events[0].entry_point}",
    )
    rule = gifts.Rule("Synthetic Fairy", "rewrite", given=(f"{chart.name}/Gate",))
    change = gifts.GiftChange(rule, (step,), actor)
    gifts.patch_flowchart(chart, chart.name, [change])
    assert chart.events[1] == replace(before.events[1], forks=[3])
    assert chart.events[2:8] == before.events[2:8]  # talk bytes, siblings, join, heal, farewell, other guide
    assert chart.events[8].params == {"GameDataName": change.flag, "Index": -1}
    setter = chart.events[chart.events[0].next]
    assert setter.params == {"GameDataName": change.flag, "Index": -1, "Value": True}
    assert setter.next == evfl.NONE  # Power's obsolete terminal guide is not retained after the source flag
    assert chart.events[0].params == {"ActorName": actor}
    assert chart.entry_points == before.entry_points
    assert evfl.read(evfl.write(evfl.EventFlowFile(chart.name, flowchart=chart))).flowchart == chart


def transforms_step():
    return Gift(
        f"{SITE}/Event212",
        "npc_gift",
        SITE,
        SITE,
        ("Give",),
        "Event212",
        f"{SHARED}:{WRAPPER}",
        "ActorName",
        "NativePrize",
        "",
    )


@pytest.mark.parametrize("fairy", FAIRIES)
def test_unshuffled_fairy_needs_no_transform_and_keeps_native_scene_bytes(fairy):
    chart = scene(fairy, "NativePrize")
    original = evfl.write(evfl.EventFlowFile(chart.name, flowchart=chart))
    grant = replace(
        transforms_step(),
        id=f"{chart.name}/{fairy[1]}",
        flow=chart.name,
        event=fairy[1],
        call=f"{SHARED}:{chart.events[0].entry_point}",
    )
    check = "Synthetic Fairy"
    rule = gifts.Rule(check, "rewrite", given=(f"{chart.name}/Gate",))
    definitions = [Definition(grant.id, "npc_gift", "", "Fairy", "NativePrize", check)]
    actors = items.loads('[items]\nOld = { actor = "NativePrize" }\nNew = { actor = "Item_Hammer" }\n')
    select = gifts.seed_step(
        [check], [grant], definitions, {check: rule}, actors, {check: "Old"}, {chart.name: chart.name, SHARED: SHARED}
    )
    unchanged = select({check: "Old"})
    assert chart.name not in unchanged
    output = unchanged.get(chart.name, lambda data: data)(original)
    assert output == original
    moved = evfl.read(select({check: "New"})[chart.name](original)).flowchart
    assert moved.events[1].forks == [3]


@pytest.mark.parametrize("damage", ["message", "continuation", "fork", "guide"])
def test_changed_fairy_presentation_contract_is_refused(damage):
    chart = scene(FAIRIES[4], "NativePrize")
    if damage == "message":
        chart.events[2].params["MessageId"] = "Unrelated speech"
    elif damage == "continuation":
        chart.events[2].next = 5
    elif damage == "fork":
        chart.events[1].forks = [3]
    else:
        chart.events[7].params["ActionGuideType"] = 6
    step = replace(transforms_step(), flow=chart.name, event="Event141")
    with pytest.raises(gifts.GiftPatchError, match="explanation branch|Spin Attack guide"):
        gifts.patch_flowchart(
            chart, chart.name, [gifts.GiftChange(gifts.Rule("Synthetic Fairy", "swap"), (step,), "Item_Hammer")]
        )


def test_changed_grant_binding_is_not_silently_specialized():
    with pytest.raises(gifts.GiftPatchError, match="terminal fairy grant"):
        transforms("Obj_Heart_Piece")[SHARED](handover({"ActorName": "ActorName"}))
