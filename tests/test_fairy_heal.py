"""Exercise the gift writer with an invented first-visit grant and a shared animation/ordinary-get wrapper."""

import pytest

from clawshot.census.gifts import Gift
from clawshot.formats import evfl
from clawshot.patch import gifts

SITE = "Dm_FairyFountain_Din"
SHARED = "Dm_SY_GetInEvent"
WRAPPER = "GetInEvent_GreatFairyDin"
DEMO = "GetInEvent_DemoNotLookAtTurnOff"
ARG = {"ActorName": evfl.Argument("ActorName")}


def encoded(flow, events, entries):
    return evfl.write(evfl.EventFlowFile(flow, flowchart=evfl.Flowchart(flow, [], events, entries)))


def source(actor):
    return encoded(
        SITE,
        [evfl.SubFlowEvent("Event212", SHARED, WRAPPER, params={"ActorName": actor})],
        [evfl.EntryPoint("Give", 0, [0])],
    )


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


def test_nonheart_fountain_output_is_byte_identical_to_the_ordinary_gift_writer():
    # The entire synthetic seed output: the only 0.3.5 transform at this swap is the literal reward replacement.
    original = {SITE: source("NativePrize"), SHARED: handover(ARG), gifts.ANALYZED: b"untouched registry"}
    changes = transforms("Item_Hammer")
    assert changes.keys() == {SITE}
    assert {k: changes[k](v) if k in changes else v for k, v in original.items()} == {
        **original,
        SITE: source("Item_Hammer"),
    }


def test_changed_grant_binding_is_not_silently_specialized():
    with pytest.raises(gifts.GiftPatchError, match="terminal fairy grant"):
        transforms("Obj_Heart_Piece")[SHARED](handover({"ActorName": "ActorName"}))
