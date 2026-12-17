"""Invented shop flows and goods; no game data or native compilation.

The runner observes purchase/stock outcomes. Native capacity decisions are supplied, not reimplemented.
"""

from copy import deepcopy
from dataclasses import replace

import pytest
from story_gates_support import outcome

from clawshot.formats import byml, evfl, msbt, sarc
from clawshot.patch import shops, story_gates, text
from clawshot.patch.plan import PatchError
from clawshot.world import Search, build_world
from clawshot.world.load import load_spec


def shop_flow():
    return evfl.EventFlowFile(
        "SyntheticShop",
        evfl.Flowchart(
            "DisplayShop",
            [
                evfl.Actor(
                    "GameDataActor",
                    actions=["EventTriggerSetGameDataBool"],
                    queries=["EventQueryIsGameDataBoolExp", "EventQueryIsGameDataBool"],
                ),
                evfl.Actor(
                    "PouchSystemActor", queries=["EventQueryIsExistInPouch", "EventQueryCanAddToPorchByGameData"]
                ),
                evfl.Actor(
                    "Npc_EventStarter",
                    actions=["EventTalk", "EventTriggerChangeEmotion", "EventPlayAS"],
                    queries=["EventQueryCheckShopSelectItemName", "EventQueryCheckBuyResult"],
                ),
            ],
            [
                evfl.SwitchEvent("Select", 2, 0, [(4, 1), (7, 2)]),
                evfl.SwitchEvent("Event327", 0, 0, [(0, 2), (1, 11)], {"GameDataName": story_gates.FIRE_COMPLETE}),
                evfl.SwitchEvent("Funds", 2, 1, [(0, 3), (1, 6)]),
                evfl.SwitchEvent(
                    "Capacity", 1, 1, [(0, 4), (1, 4), (2, 7)], {"GameDataForActorName": "Shop_SelectItemName"}
                ),
                evfl.ReturnEvent("Accepted", 1),
                evfl.ReturnEvent("StoryRefusal", 2),
                evfl.ReturnEvent("Poor", 3),
                evfl.ReturnEvent("Full", 4),
                evfl.SwitchEvent("Event372", 0, 0, [(0, 9), (1, 10)], {"GameDataName": story_gates.FIRE_COMPLETE}),
                evfl.ReturnEvent("StockAvailable", 5),
                evfl.SwitchEvent(
                    "MarketSeller", 0, 1, [(0, 12), (1, 13)], {"GameDataName": "Market_Hylia_018_Shop_Talking"}
                ),
                evfl.ActionEvent(
                    "Event326",
                    2,
                    0,
                    5,
                    {"MessageId": "Synthetic:OldFireStory", "ChangeMstxtForActor": True, "IsWaitEnd": True},
                ),
                evfl.SubFlowEvent(
                    "Event21",
                    "",
                    "OutOfStock_Talk",
                    15,
                    {
                        "GameDataName": "Market_Shop_SelectBomb",
                        "MessageId_FirstTalk": "EventFlowMsg/Npc_Hylia_018_Shop_Child:Shop_10",
                        "MessageId_SecondTalk": "EventFlowMsg/Npc_Hylia_018_Shop_Child:Shop_12",
                    },
                ),
                evfl.SwitchEvent("GoronSeller", 0, 1, [(0, 14), (1, 15)], {"GameDataName": "GoronCity_Shop_Talking"}),
                evfl.SubFlowEvent(
                    "Event26",
                    "",
                    "OutOfStock_Talk",
                    15,
                    {
                        "GameDataName": "GoronCity_Shop_SelectBomb",
                        "MessageId_FirstTalk": "EventFlowMsg/Npc_Goron_011_Shop_Child:Shop_10",
                        "MessageId_SecondTalk": "EventFlowMsg/Npc_Goron_011_Shop_Child:Shop_12",
                    },
                ),
                evfl.ActionEvent("Event28", 2, 1, 16),
                evfl.ActionEvent("Event37", 2, 2, 17),
                evfl.ReturnEvent("StockUnavailable", 6),
                evfl.SwitchEvent("Event140", 0, 1, [(0, 19), (1, 20)], {"GameDataName": evfl.Argument("GameDataName")}),
                evfl.ActionEvent(
                    "Event142",
                    2,
                    0,
                    evfl.NONE,
                    {"MessageId": evfl.Argument("MessageId_SecondTalk"), "ChangeMstxtForActor": True},
                ),
                evfl.ActionEvent(
                    "Event143",
                    2,
                    0,
                    21,
                    {"MessageId": evfl.Argument("MessageId_FirstTalk"), "ChangeMstxtForActor": True},
                ),
                evfl.ActionEvent(
                    "Event141", 0, 0, evfl.NONE, {"GameDataName": evfl.Argument("GameDataName"), "Value": True}
                ),
            ],
            [evfl.EntryPoint("Buy", 0), evfl.EntryPoint("Stock", 8), evfl.EntryPoint("OutOfStock_Talk", 18)],
        ),
    )


@pytest.fixture
def patched_shop():
    return evfl.read(story_gates.shop_bombs(evfl.write(shop_flow())))


@pytest.mark.parametrize("bag", story_gates.BOMB_BAGS)
@pytest.mark.parametrize("fire", [False, True])
def test_any_owned_bag_can_buy_and_show_stock_without_changing_the_story(patched_shop, bag, fire):
    assert outcome(patched_shop, owned=(bag,), fire=fire) == "Accepted"
    assert outcome(patched_shop, owned=(bag,), fire=fire, entry="Stock") == "StockAvailable"


@pytest.mark.parametrize("fire", [False, True])
def test_story_completion_does_not_allow_a_bagless_purchase(patched_shop, fire):
    assert outcome(patched_shop, fire=fire) == "StoryRefusal"
    assert outcome(patched_shop, fire=fire, entry="Stock") == "StockUnavailable"


@pytest.mark.parametrize(
    ("funds", "capacity", "expected"), [(False, 0, "Poor"), (True, 2, "Full"), (True, 1, "Accepted")]
)
def test_owned_bag_still_obeys_native_funds_full_and_partial_capacity(patched_shop, funds, capacity, expected):
    assert outcome(patched_shop, owned=story_gates.BOMB_BAGS, funds=funds, capacity=capacity) == expected


@pytest.mark.parametrize("funds", [False, True])
@pytest.mark.parametrize("capacity", [0, 1, 2])
@pytest.mark.parametrize("fire", [False, True])
def test_bombchu_purchase_follows_its_unchanged_native_path(patched_shop, funds, capacity, fire):
    args = {"bombchu": True, "funds": funds, "capacity": capacity, "fire": fire}
    assert outcome(patched_shop, **args) == outcome(shop_flow(), **args)


def test_non_bomb_queries_returns_and_actor_bindings_are_untouched(patched_shop):
    before = shop_flow().flowchart
    after = patched_shop.flowchart
    assert after.actors == before.actors
    assert after.entry_points == before.entry_points
    for old, new in zip(before.events, after.events, strict=False):
        if old.name not in ("Event327", "Event372", "Event326", "Event21", "Event26"):
            assert new == old


def test_changed_story_gate_is_refused_with_the_observed_event():
    original = shop_flow()
    original.flowchart.events[1].params["GameDataName"] = "DifferentQuest"
    with pytest.raises(PatchError, match="changed native Event327.*DifferentQuest"):
        story_gates.shop_bombs(evfl.write(original))


@pytest.mark.parametrize("pack_path", story_gates.BAZAAR_PACKS)
def test_bazaar_release_removal_preserves_other_release_rules_and_shuffled_stock(pack_path, tmp_path):
    native = {
        "GoodsList": [
            {
                "Actor": shops.actor_path("Shop_BombBundle_01"),
                "Release": {"IsCheckSoldOutGameData": True, "SoldOutGameData": story_gates.FIRE_COMPLETE},
                "StockNum": byml.I32(-1),
                "PriceOffset": byml.I32(5),
            },
            {
                "Actor": shops.actor_path("Shop_DekuNutBundle_01"),
                "Release": {"IsCheckSoldOutGameData": True, "SoldOutGameData": "UnrelatedStockFlag"},
            },
            {
                "Actor": shops.actor_path("Shop_ArrowBundle_01"),
                "Release": {
                    "IsCheckSoldOutGameData": True,
                    "SoldOutGameData": story_gates.FIRE_COMPLETE,
                    "IsCheckReleaseGameData": True,
                    "ReleaseGameData": "UnrelatedOpeningFlag",
                },
            },
        ]
    }
    base = "Component/ShopParam/Base.bgyml"
    derived = "Component/ShopParam/Derived.bgyml"
    parent = {"$parent": "Work/Component/ShopParam/Base.gyml", "GoodsList": deepcopy(native["GoodsList"])}
    original = sarc.write({base: byml.write(native), derived: byml.write(parent), "other.bin": b"kept"})
    output = sarc.read(story_gates.changes(tmp_path)[pack_path](original))
    for name, source in ((base, native), (derived, parent)):
        expected = deepcopy(source)
        del expected["GoodsList"][0]["Release"]
        del expected["GoodsList"][2]["Release"]["SoldOutGameData"]
        del expected["GoodsList"][2]["Release"]["IsCheckSoldOutGameData"]
        assert byml.same(byml.read(output[name]), expected)
    assert output["other.bin"] == b"kept"


@pytest.fixture(scope="module")
def shop_world():
    return build_world(load_spec())


@pytest.mark.parametrize("bag", ["Bomb Bag", "Bomb Bag (30)", "Bomb Bag (40)"])
@pytest.mark.parametrize(
    "item", ["Buy Bombs (5) for 35 Rupees", "Buy Bombs (10)", "Buy Bombs (20)", "Buy Bombs (30)", "Bombs (5)"]
)
def test_bomb_purchase_requirement_follows_the_item_to_a_kokiri_shelf(shop_world, bag, item):
    name = "KF Shop Item 7"
    world = replace(shop_world, start=shop_world.locations[name].region)
    search = Search(world)
    assert search.collect_spheres({name: item}) == []
    assert item not in search.counts
    search.collect(bag)
    assert search.collect_spheres({name: item}) == [[name]]
    assert search.counts[item] == 1
    assert "Defeat King Dodongo" not in search.counts


def test_non_bomb_on_original_bazaar_shelf_needs_neither_bag_nor_fire_completion(shop_world):
    name = "Market Bazaar Item 5"
    world = replace(shop_world, start=shop_world.locations[name].region)
    search = Search(world)
    assert search.collect_spheres({name: "Buy Deku Nut (5)"}) == [[name]]
    assert "Bomb Bag" not in search.counts
    assert "Defeat King Dodongo" not in search.counts


@pytest.mark.parametrize("wallets", [0, 1, 2])
def test_shuffled_bombs_keep_the_destination_wallet_price(shop_world, wallets):
    name = "GC Shop Item 4"  # The original 600-rupee slot, not the native bomb price.
    world = replace(shop_world, start=shop_world.locations[name].region)
    search = Search(world, ["Bomb Bag", *(["Progressive Wallet"] * wallets)])
    assert bool(search.collect_spheres({name: "Buy Bombs (10)"})) is (wallets == 2)


def test_purchase_wakes_when_the_bag_and_price_become_available_in_the_same_search():
    world = build_world(
        {
            "start": "Shop",
            "goal": "True",
            "items": {"Bag": {}, "Wallet": {}, "Refill": {}},
            "shop_item_rules": {"Refill": {"rule": "Bag", "source": "synthetic purchase"}},
            "regions": [
                {
                    "name": "Shop",
                    "locations": {
                        "Sale": {"type": "Shop", "rule": "Wallet"},
                        "Bag source": {"type": "Chest", "rule": "True"},
                        "Money source": {"type": "Chest", "rule": "True"},
                    },
                }
            ],
        }
    )
    search = Search(world)
    assert search.collect_spheres({"Sale": "Refill", "Bag source": "Bag", "Money source": "Wallet"}) == [
        ["Bag source", "Money source"],
        ["Sale"],
    ]


@pytest.mark.parametrize(
    "name",
    [
        "Market Bazaar Item 5",
        "Kak Bazaar Item 5",
        "GC Shop Item 5",
        "GC Shop Item 6",
        "GC Shop Item 7",
        "GC Shop Item 8",
    ],
)
def test_unshuffled_bomb_shelves_need_the_bag_without_dodongo(shop_world, name):
    world = replace(shop_world, start=shop_world.locations[name].region)
    item = world.locations[name].vanilla
    assert item.startswith("Buy Bombs")
    search = Search(world)
    assert search.collect_spheres({name: item}) == []
    search.collect("Bomb Bag")
    assert search.collect_spheres({name: item}) == [[name]]
    assert "Defeat King Dodongo" not in search.counts


def test_bombchus_moved_to_kokiri_keep_their_existing_purchase_logic(shop_world):
    name = "KF Shop Item 7"
    world = replace(shop_world, start=shop_world.locations[name].region)
    search = Search(world)
    assert search.collect_spheres({name: "Buy Bombchu (10)"}) == [[name]]
    assert "Bomb Bag" not in search.counts


@pytest.mark.parametrize("language", ["USen", "JPja"])
@pytest.mark.parametrize(
    "speaker",
    ["Npc_Hylia_018_Shop_Child", "Npc_Hylia_018_Shop_Adult", "Npc_Goron_011_Shop_Child", "Npc_Goron_011_Shop_Adult"],
)
def test_bagless_purchase_and_stock_refusal_resolve_the_requirement_without_old_story_text(
    patched_shop, tmp_path, language, speaker
):
    original_messages = msbt.Msbt(
        {
            "Shop_03": [msbt.Tag(3, 0, b"\x12\x34"), "Synthetic capacity refusal."],
            "Shop_10": ["Synthetic story restriction."],
        },
        7,
    )
    original = sarc.write(
        {
            member: msbt.write(original_messages)
            for member in (story_gates.MESSAGE_FILE, *story_gates.STOCK_MESSAGE_FILES)
        }
        | {"other.bin": b"unchanged"}
    )
    path = tmp_path / text.archive_path(language)
    path.parent.mkdir(parents=True)
    path.write_bytes(original)
    patched = sarc.read(story_gates.changes(tmp_path)[text.archive_path(language)](original))
    shown = []
    assert outcome(patched_shop, fire=True, messages=shown, speaker="Npc_SyntheticBazaar") == "StoryRefusal"
    assert outcome(patched_shop, entry="Stock", messages=shown, speaker=speaker) == "StockUnavailable"
    assert len(shown) == 2
    for message_id in shown:
        member, label = message_id.split(":")
        document = msbt.read(patched[member + ".msbt"])
        assert msbt.plain(document.messages[label]) == "You need a Bomb Bag\nbefore you can buy bombs."
    for member in (story_gates.MESSAGE_FILE, *story_gates.STOCK_MESSAGE_FILES):
        document = msbt.read(patched[member])
        del document.messages[story_gates.REFUSAL_LABEL]
        if member == story_gates.MESSAGE_FILE:
            del document.messages[story_gates.BOWLING_LABEL]
        assert document == original_messages
    assert patched["other.bin"] == b"unchanged"


@pytest.mark.parametrize("market", [False, True])
@pytest.mark.parametrize("visited", [False, True])
def test_stock_requirement_keeps_the_seller_flag_and_cleanup(patched_shop, market, visited):
    selected = "Market_Shop_SelectBomb" if market else "GoronCity_Shop_SelectBomb"
    flags = {"Market_Hylia_018_Shop_Talking": market, "GoronCity_Shop_Talking": not market, selected: visited}
    trace, messages = [], []
    speaker = "Npc_Hylia_018_Shop_Adult" if market else "Npc_Goron_011_Shop_Adult"
    assert (
        outcome(patched_shop, entry="Stock", flags=flags, trace=trace, messages=messages, speaker=speaker)
        == "StockUnavailable"
    )
    assert flags[selected] is True
    assert [step[0] for step in trace if step[1] == "EventTriggerSetGameDataBool"] == ([] if visited else ["Event141"])
    assert [step[0] for step in trace if step[1] in ("EventTriggerChangeEmotion", "EventPlayAS")] == [
        "Event28",
        "Event37",
    ]
    assert messages == [f"EventFlowMsg/{speaker}:{story_gates.REFUSAL_LABEL}"]
