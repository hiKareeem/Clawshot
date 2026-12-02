"""Native commit bodies and conversion remain native; only receipt routing is added."""

import pytest

from clawshot.formats import evfl, zsdic
from clawshot.patch import bags, trade_hatch

pytestmark = pytest.mark.dump


@pytest.mark.parametrize("with_bags", (False, True))
@pytest.mark.parametrize("flow", tuple(trade_hatch.COMMITS))
def test_hatch_receipt_preserves_native_actor_grants_and_return_paths(romfs, flow, with_bags):
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    changes = trade_hatch.build_receipts(romfs)
    path = next(path for path in changes if path.rsplit("/", 1)[-1].startswith(flow + "."))
    before_data = dictionaries.decompress(path, (romfs / path).read_bytes())
    if with_bags:
        compiler = bags.transform if flow == bags.FLOW else bags.handover_transform
        before_data = compiler(before_data)
    before = evfl.read(before_data).flowchart
    after = evfl.read(changes[path](before_data)).flowchart
    for index, actor in enumerate(before.actors):
        actual = after.actors[index]
        assert (actual.name, actual.secondary_name, actual.params) == (actor.name, actor.secondary_name, actor.params)
        assert actual.actions[: len(actor.actions)] == actor.actions
        assert actual.queries[: len(actor.queries)] == actor.queries
    originals = {node.name: node for node in before.events if node.name in trade_hatch.COMMITS[flow]}
    original_params = [
        node.params
        for node in before.events
        if isinstance(node, evfl.ActionEvent)
        and before.actors[node.actor].actions[node.action] == "EventTriggerAddOrRemovePouchContent"
    ]
    for node in after.events:
        if not isinstance(node, evfl.ActionEvent):
            continue
        actor = after.actors[node.actor]
        command = actor.actions[node.action]
        if command == "EventTriggerAddOrRemovePouchContent":
            assert node.params in original_params
        if node.name in originals:
            native = originals[node.name]
            assert (node.actor, node.action, node.params) == (native.actor, native.action, native.params)
            assert node.next == native.next
    for entry in before.entry_points:
        actual = after.entry_point(entry.name)
        assert actual.variables == entry.variables
        if entry.main_event == evfl.NONE:
            assert actual.main_event == evfl.NONE
            continue
        native = before.events[entry.main_event]
        if native.name in originals:
            capture = after.events[actual.main_event]
            assert isinstance(capture, evfl.SwitchEvent)
            assert capture.params == {"Actor": trade_hatch.EGG, "Num": 1}
            assert dict(capture.cases)[0] == entry.main_event
        else:
            assert actual.main_event == entry.main_event
