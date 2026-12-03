"""Canonical conversation routing; run only after the round gate is released."""

import pytest

from clawshot.formats import evfl, zsdic
from clawshot.patch import trade_availability, trade_handins

pytestmark = pytest.mark.dump


@pytest.mark.parametrize("flow", ["Npc_Hylia_053_Adult", "Npc_Hylia_012_Adult"])
def test_independent_conversation_routes_leave_native_shop_and_story_bodies_intact(romfs, flow):
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    changes = trade_availability.build_routes(romfs)
    path = next(path for path in changes if path.rsplit("/", 1)[-1].startswith(flow + "."))
    data = dictionaries.decompress(path, (romfs / path).read_bytes())
    before = evfl.read(data).flowchart
    after = evfl.read(changes[path](data)).flowchart
    gate = "Event29" if flow == "Npc_Hylia_053_Adult" else "Event80"
    assert [node.name for old, node in zip(before.events, after.events, strict=True) if old != node] == [gate]
    assert before.entry_points == after.entry_points
    event = next(node for node in after.events if node.name == gate)
    actor = after.actors[event.actor]
    assert actor.queries[event.query] == "EventQueryIsGameDataBool"
    checks, _ = trade_handins.load()
    check = "Kak Granny Trade Odd Mushroom" if flow == "Npc_Hylia_053_Adult" else "GV Trade Poachers Saw"
    assert event.params == {"GameDataName": checks[check].flag, "Index": -1}
    if flow == "Npc_Hylia_053_Adult":
        accepted = after.events[dict(event.cases)[0]]
        assert isinstance(accepted, evfl.SubFlowEvent)
        assert (accepted.flowchart, accepted.entry_point) == ("", "Buy_BluePotion")


def test_anju_availability_keeps_hatch_definitions_save_layout_and_native_schedule_bodies(romfs):
    from clawshot.formats import byml
    from clawshot.patch.gamedata import GAME_DATA_LIST
    from clawshot.save import key

    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    routes = trade_availability.build_routes(romfs)
    callers = trade_handins.build_transactions(romfs, {})
    native = dictionaries.decompress(GAME_DATA_LIST, (romfs / GAME_DATA_LIST).read_bytes())
    with_checks = callers[GAME_DATA_LIST](native)
    before = byml.read(with_checks)
    after = byml.read(routes[GAME_DATA_LIST](with_checks))
    assert after["MetaData"] == before["MetaData"]
    for kind, rows in before["Data"].items():
        written = {row["Hash"]: row for row in after["Data"][kind]}
        for row in rows:
            if kind == "BoolExp" and row["Hash"] == key(trade_availability.CUCCO_PRELOAD):
                assert {name: value for name, value in written[row["Hash"]].items() if name != "Values"} == {
                    name: value for name, value in row.items() if name != "Values"
                }
            else:
                assert written[row["Hash"]] == row

    path = trade_availability.ANJU_SCHEDULE
    data = (romfs / path).read_bytes()
    after = byml.read(routes[path](data))
    expected = byml.read(data)
    expected["ConditionalSchedule"][0]["ConditionFlag"] = trade_availability.EGG_AVAILABLE
    expected["ConditionalSchedule"][0]["IsReverseCondition"] = False
    expected["ConditionalSchedule"][2]["ConditionFlag"] = trade_availability.CUCCO_AVAILABLE
    assert after == expected
    assert len(byml.write(after)) <= len(data)


def test_anju_routes_preserve_hatch_and_handover_bodies_after_transaction_composition(romfs):
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    routes = trade_availability.build_routes(romfs)
    callers = trade_handins.build_transactions(romfs, {})
    path = next(path for path in routes if path.rsplit("/", 1)[-1].startswith("Npc_Hylia_049_Adult."))
    native = dictionaries.decompress(path, (romfs / path).read_bytes())
    transactional = callers[path](native)
    before = evfl.read(transactional).flowchart
    after = evfl.read(routes[path](transactional)).flowchart
    changed = {old.name for old, new in zip(before.events, after.events, strict=True) if old != new}
    assert changed == {"Event29", "Event31", "Event53", "Event182"}
    checks, _ = trade_handins.load()
    for node in after.events:
        if node.name not in changed:
            continue
        actor = after.actors[node.actor]
        if node.name in ("Event31", "Event53"):
            assert actor.queries[node.query] == "EventQueryIsGameDataBoolExp"
            assert node.params == {"GameDataName": trade_availability.TALON_READY}
        else:
            source = "Kak Anju as Adult" if node.name == "Event29" else "Kak Anju Trade Pocket Cucco"
            assert actor.queries[node.query] == "EventQueryIsGameDataBool"
            assert node.params == {"GameDataName": checks[source].flag, "Index": -1}
