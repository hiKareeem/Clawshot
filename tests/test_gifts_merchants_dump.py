"""Native merchant stock admission changes only the randomized sale closures."""

from dataclasses import replace

import pytest

from clawshot.census import definitions
from clawshot.census.gifts import FLOW_VERSIONS, flow_files, reachable, scan_gifts
from clawshot.census.scan import read_romfs_byml
from clawshot.formats import evfl, zsdic
from clawshot.generate import Settings, prepare
from clawshot.patch import gifts, items
from clawshot.world import load_spec

pytestmark = pytest.mark.dump


@pytest.fixture(scope="module")
def merchant_context(romfs):
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    versions = read_romfs_byml(romfs, dictionaries, FLOW_VERSIONS)["Versions"]
    files = flow_files(romfs, {str(key): str(value) for key, value in versions.items()})
    rows = read_romfs_byml(romfs, dictionaries, "RSDB/PouchActorInfo.Product.111.rstbl.byml.zs")
    return dictionaries, files, scan_gifts(romfs), gifts._stock_sale_actors(rows)


@pytest.mark.parametrize("check,gate_name", [("GC Medigoron", "Event120"), ("Wasteland Bombchu Salesman", "Event17")])
@pytest.mark.parametrize("reward", ["Rupees (5)", "Bombchus (10)", "Arrows (5)", "Bottle", "Megaton Hammer"])
def test_native_pre_payment_gate_is_bypassed_only_for_stock_in_the_private_sale(
    romfs, merchant_context, check, gate_name, reward
):
    dictionaries, files, census, stock_actors = merchant_context
    actor = items.load().actor(reward)
    stock = reward in {"Rupees (5)", "Bombchus (10)", "Arrows (5)"}
    assert (actor in stock_actors) is stock
    changes = gifts.plan({check: actor}, census, definitions.load(), gifts.load(), stock_actors=stock_actors)
    path = files["SimpleShop"]
    original = dictionaries.decompress(path, (romfs / path).read_bytes())
    written = gifts.file_changes(changes, files)[path](original)
    native, changed = evfl.read(original).flowchart, evfl.read(written).flowchart
    assert changed.events[: len(native.events)] == native.events
    entry = "ClawshotGiftPurchase" + changes[0].steps[0].flow
    private = reachable(changed, changed.entry_point(entry).main_event)
    [gate] = [changed.events[index] for index in private if changed.events[index].name.endswith("_" + gate_name)]
    if stock:
        source = next(event for event in native.events if event.name == gate_name)
        successor = native.events[dict(source.cases)[0]]
        assert not isinstance(gate, evfl.SwitchEvent)
        # The Carpet success call must use its specialized buyer, not the pristine repeat buyer.
        if check == "Wasteland Bombchu Salesman":
            assert isinstance(gate, evfl.SubFlowEvent)
            assert gate.entry_point == entry + "Buy"
            assert gate.params == successor.params
        else:
            assert replace(gate, name=successor.name, next=successor.next) == successor
    else:
        assert isinstance(gate, evfl.SwitchEvent)
        assert changed.actors[gate.actor].queries[gate.query] == "EventQueryCanAddToPorch"


def test_real_gift_setup_classifies_the_stock_reward_before_compiling_the_private_sale(romfs, merchant_context):
    dictionaries, files, _, _ = merchant_context
    spec, settings, step = gifts.seed_setup(romfs, load_spec(), Settings(shuffle=("Chest", "Gift")))
    _, world = prepare(spec, settings)
    placements = {name: location.vanilla for name, location in world.locations.items()}
    placements["GC Medigoron"] = "Rupees (5)"
    path = files["SimpleShop"]
    raw = dictionaries.decompress(path, (romfs / path).read_bytes())
    changed = evfl.read(step(placements)[path](raw)).flowchart
    entry = changed.entry_point("ClawshotGiftPurchaseNpc_Goron_Medigoron_Adult")
    [gate] = [
        changed.events[index]
        for index in reachable(changed, entry.main_event)
        if changed.events[index].name.endswith("_Event120")
    ]
    assert isinstance(gate, evfl.ActionEvent)
    assert changed.actors[gate.actor].actions[gate.action] == "EventTriggerParticipateEvent"


@pytest.mark.parametrize("shuffle,bypassed", [(("Chest",), False), (("Chest", "Gift"), True)])
def test_unshuffled_carpet_refill_keeps_its_pre_payment_capacity_gate(romfs, merchant_context, shuffle, bypassed):
    dictionaries, files, census, _ = merchant_context
    spec, settings, step = gifts.seed_setup(romfs, load_spec(), Settings(shuffle=shuffle))
    _, world = prepare(spec, settings)
    placements = {name: location.vanilla for name, location in world.locations.items()}
    path = files["SimpleShop"]
    raw = dictionaries.decompress(path, (romfs / path).read_bytes())
    flow = gifts.check_steps(census, definitions.load())["Wasteland Bombchu Salesman"][0].flow
    entry_name = "ClawshotGiftPurchase" + flow
    changed = evfl.read(step(placements)[path](raw)).flowchart
    entry = changed.entry_point(entry_name)
    [gate] = [
        changed.events[index]
        for index in reachable(changed, entry.main_event)
        if changed.events[index].name.endswith("_Event17")
    ]
    if bypassed:
        assert isinstance(gate, evfl.SubFlowEvent)
        assert gate.entry_point == entry_name + "Buy"
    else:
        assert isinstance(gate, evfl.SwitchEvent)
        assert changed.actors[gate.actor].queries[gate.query] == "EventQueryCanAddToPorch"
        assert gate.params == {"Actor": evfl.Argument("ActorName")}
