"""The moat grants before its window, in a different cut. A fresh selector there would overshoot."""

from dataclasses import replace

import pytest
import test_scene_handoff as handoff_tests
from test_gifts import game_data_list
from test_scene_gifts import story

from clawshot.census import definitions
from clawshot.census.event_items import NOTES_ACTION
from clawshot.census.gifts import DIRECT, Gift, scan_gifts
from clawshot.formats import byml, evfl, zsdic
from clawshot.patch import gifts, items, keys, progressive_gift, scene_gifts, scene_handoff
from clawshot.progressive import CHAINS
from clawshot.save import key

FLOW = "Dm_MelodyGet_Time"
CHECK = scene_gifts.MOAT
PATH = keys.flow_path(FLOW)
BAGS = "Progressive Bomb Bag"
handoff_fixture = handoff_tests.fixture


def native():
    item = "Item_Ocarina_Time"
    doc = story(CHECK, item)
    chart = doc.flowchart
    chart.actors.append(evfl.Actor("GameSystemActor", actions=[NOTES_ACTION]))
    chart.events[0].next = evfl.NONE
    chart.events[0].params["IsSetMessageTargetActorName"] = True
    chart.events += [
        evfl.JoinEvent("Event28", 4),
        evfl.ActionEvent("Event280", 3, 0, 5, {"TargetID": item, "TypeID": "get_item", "Frame": 58}),
        evfl.ActionEvent("Event225", 1, 0, 1, {"Frames": 60, "IsWaitEnd": True}),
        evfl.ForkEvent("Event3", 7, [0]),
        evfl.JoinEvent("Done"),
    ]
    chart.entry_points = [evfl.EntryPoint("EntryPoint0", 6), evfl.EntryPoint("C03", 3, [1])]
    step = Gift(
        progressive_gift.MOAT_GRANT, "npc_gift", FLOW, PATH, ("EntryPoint0",), "Event70", DIRECT, "Actor", item, ""
    )
    return doc, step


def compile_moat(doc, swaps, family, data):
    placed = {CHECK: family}
    changes = gifts.file_changes(swaps, {FLOW: PATH}, placed)
    flags = byml.read(changes[gifts.GAME_DATA_LIST](data))["Data"]["Bool"]
    assert {key(flag) for flag in progressive_gift.moat_flags(family)} <= {row["Hash"] for row in flags}
    first = changes[PATH](evfl.write(doc))
    return evfl.read(scene_gifts.changes(placed, items.load())[PATH](first))


def patched(family):
    doc, step = native()
    swap = gifts.GiftChange(gifts.load()[CHECK], (step,), CHAINS[family][0].actor)
    assert gifts.GAME_DATA_LIST not in gifts.file_changes([swap], {FLOW: PATH})
    return compile_moat(doc, [swap], family, byml.write(game_data_list()))


def check_cuts(chart, family, owned):
    tiers = CHAINS[family]
    expected = tiers[min(owned, len(tiers) - 1)].actor
    saved = {"IsGet." + tier.owned for tier in tiers[:owned]}
    events = {event.name: event for event in chart.events}
    fork = events["Event3"]
    # Only the branch containing the add and the C03 join through to the next fork.
    at = next(i for i in fork.forks if chart.events[i].name.startswith(progressive_gift.PREFIX))
    seen = []
    for _ in range(20):
        event = chart.events[at]
        actor, params = chart.actors[event.actor], event.params
        if isinstance(event, evfl.SwitchEvent):
            query = actor.queries[event.query]
            if query == "EventQueryIsGameDataInt":
                at = dict(event.cases)[2 if owned else 1]
            elif query == "EventQueryIsExistInPouch":
                assert not owned and params["Num"] == 1
                at = dict(event.cases)[1]  # no bag before the first weapon
            else:
                assert query == "EventQueryIsGameDataBool", event
                at = dict(event.cases)[0 if params["GameDataName"] in saved else 1]
        elif actor.actions[event.action] == "EventTriggerSetGameDataBool":
            assert params["Value"] is True
            saved.add(params["GameDataName"])
            at = event.next
        else:
            assert actor.actions[event.action] == "EventTriggerAddOrRemovePouchContent"
            assert params["Num"] == 1 and not params["IsGetEvent"]
            if not params["IsSetMessageTargetActorName"]:
                assert not owned and params["Actor"] in {"Item_BulletBag_Small", "Item_Quiver_Small"}
                at = event.next
                continue
            assert event.next == evfl.NONE
            seen.append(params["Actor"])
            break
    # Even if ownership and the message target change between cuts, display the original grant.
    saved.update("IsGet." + tier.owned for tier in tiers)
    at = events["Event28"].next
    while isinstance(event := chart.events[at], evfl.SwitchEvent):
        assert event.params["GameDataName"] in progressive_gift.moat_flags(family)
        at = dict(event.cases)[0 if event.params["GameDataName"] in saved else 1]
    assert chart.actors[event.actor].actions[event.action] == NOTES_ACTION
    seen.append(event.params["TargetID"])
    pause = chart.events[event.next]
    assert pause.params == {"Frames": 60, "IsWaitEnd": True}
    at = pause.next
    for entry in ("DisplayGetByActorName", "CheckHeart"):
        assert at in chart.entry_point("C03").sub_flow_events
        event = chart.events[at]
        assert event.entry_point == entry
        seen.append(event.params["ActorName"])
        at = event.next
    assert chart.events[at].name == "Event242"
    assert seen == [expected] * 4


@pytest.mark.parametrize("family", CHAINS)
def test_moat_grant_notes_window_and_recovery_share_one_decision(family):
    chart = patched(family).flowchart
    for owned in range(len(CHAINS[family]) + 1):
        check_cuts(chart, family, owned)


def test_no_instrument_moat_preserves_notes_after_the_second_reward(handoff_fixture):
    scene, documents, _ = handoff_fixture
    documents[FLOW] = patched(BAGS)
    scene = replace(
        scene,
        grants=(progressive_gift.MOAT_GRANT, "NativeScene/Gift"),
        after=(progressive_gift.MOAT_NOTES,),
    )
    chart = evfl.Flowchart(scene_handoff.FLOW)
    scene_handoff._plain_entry(chart, scene, documents)
    charts = {name: doc.flowchart for name, doc in documents.items()}
    charts[chart.name] = evfl.read(evfl.write(evfl.EventFlowFile(chart.name, flowchart=chart))).flowchart
    current = handoff_tests.state(child=True)
    first, second, _ = CHAINS[BAGS]
    current["IsGet." + first.owned] = True
    for _ in range(2):
        handoff_tests.run(charts, {}, chart.name, scene.name, current, data_only=True)
    assert [actor for actor, _, _ in current["grants"]] == [second.actor, "Item_Boomerang"]
    assert [params["TargetID"] for action, params in current["effects"] if action == NOTES_ACTION] == [second.actor]


@pytest.mark.dump
def test_native_moat_add_and_later_cut_reference_the_same_bag(romfs):
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)

    def read(path):
        return dictionaries.decompress(path, (romfs / path).read_bytes())

    swaps = gifts.plan({CHECK: CHAINS[BAGS][0].actor}, scan_gifts(romfs), definitions.load(), gifts.load())
    chart = compile_moat(evfl.read(read(PATH)), swaps, BAGS, read(gifts.GAME_DATA_LIST)).flowchart
    for owned in range(4):
        check_cuts(chart, BAGS, owned)
