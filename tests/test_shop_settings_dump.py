"""Partial shelf selection and exact scrub fees agree with written native resources."""

import copy

import pytest
from test_scrubs import restore_offer_guard

from clawshot.formats import byml, evfl, sarc, zsdic
from clawshot.generate import Settings
from clawshot.patch import make_seed, scrubs, shops, write_seed
from clawshot.patch.items import load as load_actors
from clawshot.settings import shop_price
from clawshot.world.search import Search


def without_bazaar_fire_release(goods):
    """Independent expected-tree edit; keep other Release conditions and every stock/price field."""
    expected = copy.deepcopy(goods)
    release = expected.get("Release", {})
    if release.get("SoldOutGameData") == "Get_StoneOfFire_IsCompleted_Exp":
        del release["SoldOutGameData"]
        del release["IsCheckSoldOutGameData"]
        if not release:
            del expected["Release"]
    return expected


@pytest.mark.dump
def test_partial_shelves_and_fixed_scrub_fees_preserve_unselected_stock_and_native_gates(romfs, tmp_path):
    settings = Settings(
        shuffle=("Chest", "Shop", "Scrub"),
        shop_slots=3,
        shop_prices="affordable",
        scrub_prices="fixed",
        scrub_price=201,
    )
    output = make_seed(romfs, 7, settings)
    write_seed(output, romfs, tmp_path / "partial-next")
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    palette = shops.native_items()
    actors = load_actors()
    packs, original_packs, trees = {}, {}, {}

    def raw(path, changed=True):
        written = tmp_path / "partial-next" / "romfs" / path
        source = written if changed and written.is_file() else romfs / path
        return dictionaries.decompress(path, source.read_bytes())

    selected = {name for name in output.seed.shuffled if output.seed.world.locations[name].type == "Shop"}
    assert len(selected) == 24
    for slot in shops.load():
        if slot.pack not in packs:
            packs[slot.pack] = sarc.read(raw(slot.pack))
            original_packs[slot.pack] = sarc.read(raw(slot.pack, False))
        if slot.file not in trees:
            trees[slot.file] = {int(actor["Hash"]): actor for actor in byml.read(raw(slot.file))["Actors"]}
        before = byml.read(original_packs[slot.pack][slot.member])["GoodsList"][slot.index]
        after = byml.read(packs[slot.pack][slot.member])["GoodsList"][slot.index]
        if slot.location in selected:
            assert slot.index < settings.shop_slots
            display = palette[output.seed.placements[slot.location]]["display"]
            assert trees[slot.file][slot.id]["Gyaml"] == display
            assert shops.actor_name(after["Actor"]) == display
            assert int(after["PriceOffset"]) + palette[output.seed.placements[slot.location]]["price"] == 10
            assert {
                k: v for k, v in before.items() if k not in ("Actor", "PriceOffset", "ConditionalPriceOffsetList")
            } == {k: v for k, v in after.items() if k not in ("Actor", "PriceOffset", "ConditionalPriceOffsetList")}
        else:
            assert trees[slot.file][slot.id]["Gyaml"] == slot.vanilla_item
            bazaar_bombs = slot.location in ("Market Bazaar Item 5", "Kak Bazaar Item 5")
            expected = without_bazaar_fire_release(before) if bazaar_bombs else copy.deepcopy(before)
            price = shop_price(slot.shop, slot.vanilla_item, slot.price)
            if price != slot.price:  # Existing independent cheap-shield setting, not partial shuffle.
                expected["PriceOffset"] = byml.I32(int(before.get("PriceOffset", 0)) + price - slot.price)
                if "ConditionalPriceOffsetList" in expected:
                    expected["ConditionalPriceOffsetList"] = []
            assert byml.same(after, expected), (slot.location, before, after)
            if bazaar_bombs:
                # Kakariko's own override keeps its unrelated Release map; its inherited base loses Fire too.
                member = "Component/ShopParam/Npc_Hylia_018_Shop.game__component__ShopParam.bgyml"
                original_base = byml.read(original_packs[slot.pack][member])["GoodsList"][4]
                written_base = byml.read(packs[slot.pack][member])["GoodsList"][4]
                assert original_base["Release"]["SoldOutGameData"] == "Get_StoneOfFire_IsCompleted_Exp"
                assert byml.same(written_base, without_bazaar_fire_release(original_base)), slot.location

    before, after = evfl.read(raw(scrubs.PATH, False)), evfl.read(raw(scrubs.PATH))
    events = {event.name: event for event in after.flowchart.events}
    native = {event.name: event for event in before.flowchart.events}
    for name, sale in scrubs.SALES.items():
        item = actors.actor(output.seed.placements[name])
        for event, old in sale.grants:
            assert events[event].params["ActorName"] == item
            assert events[event].params["Price"] == settings.scrub_price
            assert events[event].params["SellerMessageId"] == f"{scrubs.OFFER_FILE}:{scrubs.OFFER_LABELS[name]}"
            events[event].params.update(ActorName=old, Price=sale.price)
            events[event].params["SellerMessageId"] = native[event].params["SellerMessageId"]
        if sale.selection:
            assert events[sale.selection].params["Value"] == item
            events[sale.selection].params["Value"] = "Obj_Heart_Piece"
        rule = output.seed.world.locations[name].rule
        counts = {read: 10 for read in rule.reads}
        counts["Progressive Wallet"] = 0
        assert not rule(counts, "child", 1)
        counts["Progressive Wallet"] = 1
        assert rule(counts, "child", 1)
    restore_offer_guard(after.flowchart)
    assert after == before  # All native branches and saved gates are unchanged outside the selected fields.
    native_shop = evfl.read(raw(scrubs.SUMMONED_PATH, False))
    fixed_shop = evfl.read(raw(scrubs.SUMMONED_PATH))
    offers = {
        event.name: event for event in fixed_shop.flowchart.events if "Price" in (getattr(event, "params", None) or {})
    }
    assert offers.keys() == scrubs.SUMMONED_OFFERS.keys()
    for name, event in offers.items():
        assert event.params["Price"] == settings.scrub_price
        event.params["Price"] = scrubs.SUMMONED_OFFERS[name][1]
    assert fixed_shop == native_shop
    oracle = Search(output.seed.world)
    oracle.collect_spheres(output.seed.placements)
    assert oracle.won()
