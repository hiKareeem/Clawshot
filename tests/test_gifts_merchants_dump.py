"""Native merchant stock admission changes only the randomized sale closures."""

from dataclasses import replace

import pytest

from clawshot.census import definitions
from clawshot.census.gifts import FLOW_VERSIONS, flow_files, reachable, scan_gifts
from clawshot.census.scan import read_romfs_byml
from clawshot.formats import evfl, msbt, sarc, zsdic
from clawshot.generate import Settings, prepare
from clawshot.generate.fill import allowed
from clawshot.patch import PatchError, gifts, items, make_seed, merchant_prices, text
from clawshot.progressive import CHAINS
from clawshot.world import load_spec, merchants

pytestmark = pytest.mark.dump


@pytest.fixture(scope="module")
def merchant_context(romfs):
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    versions = read_romfs_byml(romfs, dictionaries, FLOW_VERSIONS)["Versions"]
    files = flow_files(romfs, {str(key): str(value) for key, value in versions.items()})
    rows = read_romfs_byml(romfs, dictionaries, "RSDB/PouchActorInfo.Product.111.rstbl.byml.zs")
    return dictionaries, files, scan_gifts(romfs), gifts._stock_sale_actors(rows)


def test_first_sale_quotes_in_every_language_keep_native_repeats(romfs, merchant_context):
    dictionaries, *_ = merchant_context
    changes = merchant_prices.granny_changes(romfs)
    assert len(changes) == 16
    for language in text.languages(romfs):
        path = text.archive_path(language)
        data = dictionaries.decompress(path, (romfs / path).read_bytes())
        native = sarc.read(data)
        for npc, labels in (("Goron_Medigoron", ("Talk_02",)), ("Hylia_044", ("Talk_08", "Talk_09"))):
            messages = msbt.read(native[f"EventFlowMsg/Npc_{npc}_Adult.msbt"]).messages
            for label in labels:
                price_tag = msbt.Tag(2, 12, b"\x10\x00SimpleShop_Price\xff\xff")
                assert messages[label].count(price_tag) == 1, (language, label)
        granny = "EventFlowMsg/Npc_Hylia_053_Adult.msbt"
        before = msbt.read(native[granny]).messages
        after = msbt.read(sarc.read(changes[path](data))[granny]).messages
        offer = after.pop("ClawshotFirstSale")
        assert after == before
        assert offer == [
            part.replace("100", "50").replace("１００", "５０") if isinstance(part, str) else part
            for part in before["Talk_101"]
        ], language
        assert offer != before["Talk_101"]


def test_matching_sales_cannot_authorize_a_different_gift_writer_or_screen(romfs):
    choices = Settings(expensive_merchants="shuffle", starting_items=("Fairy Ocarina",), songs="anywhere")
    sales, sellers, sale_step = gifts.seed_setup(romfs, load_spec(), choices)
    full, recipe, gift_step = gifts.seed_setup(romfs, load_spec(), replace(choices, shuffle=("Chest", "Gift")))
    assert gift_step.sales == sale_step.sales == merchants.PRICES.keys()
    for spec, settings, step in (
        (full, recipe, sale_step),
        (sales, sellers, gift_step),
        (sales, recipe, gift_step),
        (full, replace(recipe, starting_items=()), gift_step),
    ):
        with pytest.raises(PatchError, match="same gifts.seed_setup"):
            supplied = {"Kak Anju as Child": "Progressive Hookshot"}
            make_seed(romfs, 330052, settings, spec, extra_steps=[step], placements=supplied)


def test_merchants_without_other_gifts_price_only_the_first_branch(romfs, merchant_context):
    dictionaries, files, _, _ = merchant_context
    choices = Settings(expensive_merchants="shuffle", merchant_prices="affordable")
    spec, settings, step = gifts.seed_setup(romfs, load_spec(), choices)
    _, world = prepare(spec, settings)
    changes = step({name: loc.vanilla for name, loc in world.locations.items()})
    assert step.sales == merchants.PRICES.keys()
    assert all(set(CHAINS) <= set(world.locations[name].excluded_items) for name in step.sales)
    assert all(not allowed(world, settings, name, chain) for name in step.sales for chain in CHAINS)
    assert "Chest" in settings.item_location_types["Bombchus (10)"]
    assert "Chest" not in settings.item_location_types["Giants Knife"]
    assert gifts.SHOPKEEPER_CHECK not in world.locations
    assert not any(path.startswith("Mals/") for path in changes)
    for flow, setter, caller, price in (
        ("Npc_Goron_Medigoron_Adult", "Event29", "Event11", 200),
        ("Npc_Hylia_044_Adult", "Event5", "Event3", 90),
        ("Npc_Hylia_053_Adult", "Event179", "Event11", 100),
    ):
        path = files[flow]
        raw = dictionaries.decompress(path, (romfs / path).read_bytes())
        changed = evfl.read(changes[path](raw)).flowchart
        events = {e.name: e for e in changed.events}
        entry = changed.entry_point("ClawshotGiftNativePurchase" + flow)
        repeat = {
            changed.events[i].name.split("_", 1)[1]: changed.events[i] for i in reachable(changed, entry.main_event)
        }
        assert events[setter].params["Value"] == 50 and repeat[setter].params["Value"] == price
        if price == 100:
            assert events[caller].params["Value"] == 50 and repeat[caller].params["Value"] == 100
            assert events["Event111"].params["MessageId"].endswith(":ClawshotFirstSale")
            assert repeat["Event111"].params["MessageId"].endswith(":Talk_101")
        else:
            for event, amount in ((events[caller], 50), (repeat[caller], price)):
                assert (event.params["Price"], event.params["MinusRupeeValue"]) == (amount, -amount)


@pytest.mark.parametrize("prepared", [False, True])
def test_unrelated_step_keeps_one_writer_per_forced_sale(romfs, merchant_context, prepared):
    dictionaries, files, *_ = merchant_context
    settings = Settings(expensive_merchants="shuffle", merchant_prices="affordable")
    spec = load_spec()
    archive = text.archive_path("USen")
    member = "EventFlowMsg/Npc_Hylia_053_Adult.msbt"

    def unrelated(placements):
        return {archive: text.add_messages({member: {"ExtraGreeting": ["Welcome."]}})}

    steps = [unrelated]
    if prepared:
        spec, settings, step = gifts.seed_setup(romfs, spec, settings)
        steps.append(step)
    output = make_seed(romfs, 321221, settings, spec, extra_steps=steps)

    def composed(path):
        data = dictionaries.decompress(path, (romfs / path).read_bytes())
        for changes in output.extra_changes:
            if path in changes:
                data = changes[path](data)
        return data

    for flow, grant in (
        ("Npc_Goron_Medigoron_Adult", "Event11"),
        ("Npc_Hylia_044_Adult", "Event3"),
        ("Npc_Hylia_053_Adult", "Event12"),
    ):
        graph = evfl.read(composed(files[flow])).flowchart
        flag = f"Clawshot.Gift.{flow}.{grant}"
        assert any(
            isinstance(event, evfl.SwitchEvent) and (event.params or {}).get("GameDataName") == flag
            for event in graph.events
        )
        assert sum(entry.name == "ClawshotGiftNativePurchase" + flow for entry in graph.entry_points) == 1
        assert any(
            isinstance(event, evfl.ActionEvent)
            and event.params is not None
            and event.params.get("GameDataName") == "SimpleShop_Price"
            and event.params.get("Value") == 50
            for event in graph.events
        )
    messages = msbt.read(sarc.read(composed(archive))[member]).messages
    assert messages["ExtraGreeting"] == ["Welcome."]
    assert "ClawshotFirstSale" in messages


def test_normal_sales_only_has_no_merchant_writes_with_gifts_enabled(romfs, merchant_context):
    _, files, _, _ = merchant_context
    choices = Settings(shuffle=("Chest", "Gift"), expensive_merchants="vanilla", merchant_prices="affordable")
    spec, settings, step = gifts.seed_setup(romfs, load_spec(), choices)
    _, world = prepare(spec, settings)
    changes = step({name: loc.vanilla for name, loc in world.locations.items()})
    assert world.locations[gifts.GRANNY_CHECK].vanilla == "Blue Potion"
    for flow in ("Npc_Goron_Medigoron_Adult", "Npc_Hylia_044_Adult", "Npc_Hylia_053_Adult", "SimpleShop"):
        assert files[flow] not in changes


def test_partial_song_recipe_does_not_discount_unshuffled_sales(romfs, merchant_context):
    dictionaries, files, _, _ = merchant_context
    settings = Settings(shuffle=("Chest", "Song"))

    def outputs(choices):
        spec, effective, step = gifts.seed_setup(romfs, load_spec(), choices)
        _, world = prepare(spec, effective)
        transforms = step({name: loc.vanilla for name, loc in world.locations.items()})
        return {
            path: transforms[path](dictionaries.decompress(path, (romfs / path).read_bytes()))
            for path in (files["Npc_Goron_Medigoron_Adult"], files["Npc_Hylia_044_Adult"], files["SimpleShop"])
            if path in transforms
        }

    baseline = outputs(settings)
    assert files["Npc_Hylia_044_Adult"] in baseline
    assert outputs(replace(settings, merchant_prices="affordable")) == baseline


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
    assert "Chest" not in settings.item_location_types["Bombchus (10)"]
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
