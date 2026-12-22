"""Phase 5 of world-pickups (plan task 15): the progressive copies' pickups, on synthetic packs built in code.

A progressive copy's pickup is its chain's first tier on the shared builder (W26). What phase 5 adds:

- the table's ``progressive`` entries, one per native chain, named for the chain and granting its first tier; none is
  admitted anywhere until its rows are played (spec 4.3, 6.6);
- the pickup's own pouch member writes ``PlayGetEventManyTimes`` and ``IsPlayGetEventPouchMax`` at every contract:
  every copy is a new item, so its get plays with the first tier owned and at a full container;
- ``identity = "named"``: an item named for another actor whose pouch grants the item itself (the Goron Bracelet);
- a first tier whose own animation set is not the arrow body's plays on the body's (the Bomb Bag).
"""

import pytest
from test_pickup_builder import build_pack, edit
from test_pickup_builder_p2 import HEART, LARGE, din_pack, item_pack, refs

from clawshot.formats import byml
from clawshot.patch import actor_packs, pickup_builder, pickup_table, songs, tokens
from clawshot.patch.pickup_table import CONTRACTS, PLAIN
from clawshot.patch.plan import PatchError
from clawshot.progressive import CHAINS

TABLE = pickup_table.table()
BUILDERS = {
    "Progressive Hookshot": "item",
    "Progressive Strength": "named",
    "Progressive Scale": "item",
    "Progressive Wallet": "item",
    "Progressive Bomb Bag": "item_body",
    "Progressive Quiver": "equipment",
    "Progressive Slingshot": "equipment",
    "Progressive Magic": "native_get",
}
FLOOR_KINDS = ("BossHeart", "Freestanding", "Rupee")
BRACELET, BRACELET_NAME = "Item_Gauntlet_Goron", "Armor_Child_Gauntlet_Goron"
BOMB_BAG = "Item_BombBag_Small"
REPEAT = {"PlayGetEventManyTimes": True, "IsPlayGetEventPouchMax": True}


def own_pouch(members, pickup):
    return byml.read(members[songs.pouch_member(pickup)])


def bracelet_pack(*, pouch_actor=BRACELET):
    members = item_pack(BRACELET)
    name = f"?ActorSystem/ActorName/{BRACELET_NAME}.engine__actor__ActorName.bgyml"
    members = edit(members, actor_packs.actor_member(BRACELET), ActorNameRef=name)
    grant = None if pouch_actor is None else actor_packs.work_path(actor_packs.actor_member(pouch_actor))
    return edit(members, refs(members, BRACELET)["PouchContentRef"], PouchActor=grant)


def bomb_bag_pack():
    members = item_pack(BOMB_BAG)
    members = edit(members, actor_packs.actor_member(BOMB_BAG), ASRef="?AS/Item_BombBag.root.asb")
    return edit(members, refs(members, BOMB_BAG)["PouchContentRef"], IsPlayGetEventPouchMax=False)


def packs():
    return {
        "Item_Hookshot": item_pack("Item_Hookshot"),
        BRACELET: bracelet_pack(),
        "Item_Scale_Silver": item_pack("Item_Scale_Silver"),
        "Item_Wallet_Medium": item_pack("Item_Wallet_Medium"),
        BOMB_BAG: bomb_bag_pack(),
        "Item_FairyBless_MP": din_pack("Item_FairyBless_MP"),
    }


# ---------------------------------------------------------------------------------------------------------------
# The table


def test_every_native_chain_has_a_progressive_entry_on_its_first_tier_admitted_at_the_floor_kinds():
    assert set(BUILDERS) == set(CHAINS)
    for family, tiers in CHAINS.items():
        entry = TABLE.items[family]
        assert (entry.actor, entry.grant, entry.representation) == (tiers[0].actor, "progressive", "generated")
        assert entry.builder == BUILDERS[family]
        assert entry.world_actor == pickup_table.generated_name(tiers[0].actor)
        assert entry.kinds(trial=True) == FLOOR_KINDS, family  # plan task 16: runs wp39b to wp44k
        assert entry.trial == {}
        for kind, evidence in entry.admitted.items():
            assert "BBender" in evidence and "run" in evidence and "Played: phase 5" in evidence, (family, kind)
        assert "BBender, Longshot 4.1.0" in entry.admitted["Rupee"][:30], family  # each chain's own row: a rupee spot
        assert TABLE.by_actor(tiers[0].actor) is entry
    for kind in FLOOR_KINDS:
        assert {tiers[0].actor for tiers in CHAINS.values()} <= set(pickup_builder.items_for((kind,)))


def test_the_floor_types_provide_progressive_and_the_gift_type_of_the_table_does_not():
    for kind in FLOOR_KINDS:
        assert "progressive" in TABLE.location_types[kind].provides
    assert "progressive" not in TABLE.location_types["Gift"].provides


def test_no_fixed_tier_of_a_chain_is_a_table_item():
    """W28: the get flows cannot tell a fixed first tier from a progressive copy, and a seed's pool holds only
    copies."""
    for tiers in CHAINS.values():
        for tier in tiers:
            assert tier.item not in TABLE.items


def parsed(**items):
    data = {
        "location_types": {
            "Rupee": {
                "provides": ["single", "progressive"],
                "collection": {"collect": "touch", "fetch": True, "evidence": "test"},
            }
        },
        "builders": {},
        "items": items,
    }
    return pickup_table.parse(data, source="test")


def test_the_loader_ties_the_progressive_grant_to_a_chain_and_its_first_tier():
    entry = {"actor": "Item_Hookshot", "grant": "progressive", "representation": "generated"}
    table = parsed(**{"Progressive Hookshot": entry})
    assert table.items["Progressive Hookshot"].world_actor == "Obj_Clawshot_Item_Hookshot"
    with pytest.raises(PatchError, match="first tier"):
        parsed(**{"Progressive Hookshot": {**entry, "actor": "Item_Longshot"}})
    with pytest.raises(PatchError, match="progressive"):  # a chain is never another grant type
        parsed(**{"Progressive Hookshot": {**entry, "grant": "single"}})
    with pytest.raises(PatchError, match="progressive"):  # and no other item is progressive
        parsed(**{"Megaton Hammer": {"actor": "Item_Hammer", "grant": "progressive", "representation": "generated"}})
    with pytest.raises(PatchError, match="Progressive Hookshot"):  # W28: a fixed first tier
        parsed(**{"Hookshot": {"actor": "Item_Hookshot", "grant": "single", "representation": "generated"}})
    with pytest.raises(PatchError, match="unknown item"):
        parsed(**{"Progressive Sword": {**entry}})


def test_the_new_builders_differ_from_the_played_ones_only_in_one_declared_option():
    builders = TABLE.builders
    fields = [f for f in pickup_table.BuilderOptions.__dataclass_fields__ if f != "name"]

    def differing(a, b):
        return {f for f in fields if getattr(builders[a], f) != getattr(builders[b], f)}

    assert differing("named", "equipment") == {"identity"}
    assert builders["named"].identity == "named"
    assert differing("item_body", "item") == {"animation_set"}
    assert builders["item_body"].animation_set == "body"


# ---------------------------------------------------------------------------------------------------------------
# The pack


@pytest.mark.parametrize("actor", sorted(packs()))
@pytest.mark.parametrize("contract", CONTRACTS, ids=str)
def test_a_progressive_pickup_plays_its_get_on_every_pickup_and_at_a_full_container(actor, contract):
    members, _ = build_pack(actor, packs()[actor], contract=contract)
    pickup = pickup_builder.pickup_name(actor, contract)
    own = own_pouch(members, pickup)
    assert {key: own.get(key) for key in REPEAT} == REPEAT
    resolved = actor_packs.resolve_node([members], songs.pouch_member(pickup), builtin=tokens.POUCH_DEFAULT)
    assert {key: resolved.get(key) for key in REPEAT} == REPEAT  # over a chain that says false (the Bomb Bag's)
    assert pickup_builder.collection(members, pickup) == contract
    assert bool(own.get("DefaultAutoGet")) == (contract.collect == "touch")


def test_another_item_of_the_same_builder_keeps_its_own_repeat_fields():
    members, _ = build_pack("Item_Hammer", item_pack("Item_Hammer"))
    own = own_pouch(members, pickup_builder.pickup_name("Item_Hammer"))
    assert not set(REPEAT) & set(own)


def test_the_first_tiers_keep_their_get_type():
    members, _ = build_pack("Item_Hookshot", item_pack("Item_Hookshot"))
    assert byml.same(own_pouch(members, "Obj_Clawshot_Item_Hookshot")["GetType"], LARGE)
    members, _ = build_pack("Item_FairyBless_MP", din_pack("Item_FairyBless_MP"))
    assert byml.same(own_pouch(members, "Obj_Clawshot_Item_FairyBless_MP")["GetType"], HEART)


def test_an_item_named_for_another_actor_whose_pouch_grants_itself_keeps_both():
    members, _ = build_pack(BRACELET, bracelet_pack())
    pickup = pickup_builder.pickup_name(BRACELET, PLAIN)
    assert pickup == "Obj_Clawshot_Item_Gauntlet_Goron"
    components = actor_packs.closure([members], pickup).components
    assert tokens.canonical(components) == BRACELET_NAME  # the name its get text is keyed by
    grant = actor_packs.work_path(actor_packs.actor_member(BRACELET))
    assert own_pouch(members, pickup)["PouchActor"] == grant
    assert actor_packs.closure([members], pickup).actors == {actor_packs.actor_member(BRACELET)}


def test_the_named_identity_is_checked_both_ways():
    own_name = f"?ActorSystem/ActorName/{BRACELET}.engine__actor__ActorName.bgyml"
    with pytest.raises(PatchError, match="identity"):  # named for itself
        build_pack(BRACELET, edit(bracelet_pack(), actor_packs.actor_member(BRACELET), ActorNameRef=own_name))
    with pytest.raises(PatchError, match="grants"):  # the pouch grants the actor it is named for: "canonical"
        build_pack(BRACELET, bracelet_pack(pouch_actor=BRACELET_NAME))
    with pytest.raises(PatchError, match="grants"):  # or names none
        build_pack(BRACELET, bracelet_pack(pouch_actor=None))


def test_a_first_tier_with_its_own_animation_set_plays_on_the_arrow_bodys():
    members, _ = build_pack(BOMB_BAG, bomb_bag_pack())
    pickup = pickup_builder.pickup_name(BOMB_BAG)
    body = actor_packs.closure([members], pickup).components["ASRef"]
    assert body == "?AS/Item_Common.root.asb"


# ---------------------------------------------------------------------------------------------------------------
# The dump: every chain's pickup builds at every contract, and the real get flows dispatch every case


@pytest.mark.dump
def test_dump_every_progressive_pickup_builds_at_every_contract_and_its_rows_apply(romfs):
    from test_pickup_builder import rows_by_id

    from clawshot.formats import sarc, zsdic
    from clawshot.patch import getitem

    actors = [tiers[0].actor for tiers in CHAINS.values()]
    contracts = {actor: CONTRACTS for actor in actors}
    delivery = pickup_builder.build(romfs, actors, contracts=contracts)
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)

    def read(path: str) -> bytes:
        return dictionaries.decompress(path, (romfs / path).read_bytes())

    wanted = {getitem.pack_path(pickup_builder.pickup_name(a, c)) for a in actors for c in CONTRACTS}
    assert set(delivery.new_files) == wanted
    changed = {path: change(read(path)) for path, change in delivery.changes.items()}
    pouch = rows_by_id(changed[pickup_builder.POUCH_ACTOR_INFO])
    native_pouch = rows_by_id(read(pickup_builder.POUCH_ACTOR_INFO))
    actor_rows = rows_by_id(changed[pickup_builder.ACTOR_INFO])
    report = []
    for family, tiers in CHAINS.items():
        actor = tiers[0].actor
        for contract in CONTRACTS:
            pickup = pickup_builder.pickup_name(actor, contract)
            members = sarc.read(delivery.new_files[getitem.pack_path(pickup)].data)
            closure = actor_packs.closure([members], pickup)
            resolved = actor_packs.resolve_node([members], songs.pouch_member(pickup), builtin=tokens.POUCH_DEFAULT)
            # The name the get flows latch is the first tier's item or the actor it is named for (the dispatch's keys).
            assert tokens.canonical(closure.components) in (tiers[0].actor, tiers[0].owned), pickup
            assert actor_rows[pickup]["ActorName"] in (tiers[0].actor, tiers[0].owned)
            assert {key: resolved.get(key) for key in REPEAT} == REPEAT
            assert pickup_builder.collection(members, pickup) == contract
            assert byml.same(pouch[pickup], {**native_pouch[actor], "__RowId": pickup})
        assert byml.write(pouch[actor]) == byml.write(native_pouch[actor])
        report.append((family, actor, tokens.canonical(closure.components), pouch[pickup]["PouchGetType"]))
    print("progressive pickups (chain, first tier, name, get):", report)


@pytest.mark.dump
@pytest.mark.parametrize("name", ["Dm_SY_Get", "Dm_SY_Get_WithoutPlayer"])
def test_dump_the_real_get_flows_dispatch_every_ownership_case(romfs, name):
    from itertools import combinations

    from clawshot.formats import evfl, zsdic
    from clawshot.patch import keys, progressive_pickup
    from clawshot.progressive import next_tier

    path = keys.flow_path(name)
    changes = progressive_pickup.changes(romfs, list(CHAINS))
    native = zsdic.Dictionaries.from_romfs(romfs).decompress(path, (romfs / path).read_bytes())
    before = evfl.read(native).flowchart
    chart = evfl.read(changes[path](native)).flowchart
    changed = [i for i, event in enumerate(before.events) if chart.events[i] != event]
    assert len(changed) == 1  # the name latch's next
    latch = chart.events[changed[0]]
    actor = chart.actors[latch.actor]
    assert (actor.name, actor.actions[latch.action]) == (
        "PouchContentGuestPerformer",
        "EventTriggerSetOwnNameToMessage",
    )
    window = next(
        event
        for event in before.events
        if isinstance(event, evfl.ActionEvent)
        and chart.actors[event.actor].actions[event.action] == "EventTriggerRequestOpenPickUpWindow"
    )
    # Every entry point keeps its start and lists each call now made from it (an unlisted call fails in the game).
    calls = evfl.SubFlowEvent | evfl.SubFlowSwitchEvent
    listed = 0
    for entry, old in zip(chart.entry_points, before.entry_points, strict=True):
        assert (entry.name, entry.main_event, entry.variables) == (old.name, old.main_event, old.variables)
        assert entry.sub_flow_events[: len(old.sub_flow_events)] == old.sub_flow_events
        new = set(entry.sub_flow_events[len(old.sub_flow_events) :])
        gained = keys._reachable(chart, entry.main_event) - keys._reachable(before, old.main_event)
        assert new == {i for i in gained if isinstance(chart.events[i], calls)}, entry.name
        listed += len(new)
    assert listed

    def walk(target, owned, mp_max=0, tag=0):
        """From the latch: the named grants, the opened subflows of the flow itself, the window's name, the exit."""
        settle = chart.events[latch.next]  # the latched name is read a few frames on (run wp39a)
        system = chart.actors[settle.actor]
        assert (system.name, system.actions[settle.action]) == ("EventSystemActor", "EventWait")
        assert settle.params == {"Frames": progressive_pickup.SETTLE_FRAMES, "IsWaitEnd": True}
        at, grants, opened = settle.next, [], []
        for _ in range(200):
            event = chart.events[at]
            if not event.name.startswith(progressive_pickup.PREFIX):
                return grants, opened, None, at
            if isinstance(event, evfl.SubFlowEvent):
                if event.flowchart == keys.POUCH:
                    assert event.entry_point == progressive_pickup.GRANT_ENTRY
                    grants.append(event.params["ActorName"])
                else:
                    assert event.flowchart == "" and grants, event  # the flow's own step, after the grant
                    opened.append(event.entry_point)
                at = event.next
            elif isinstance(event, evfl.SwitchEvent):
                query, params = chart.actors[event.actor].queries[event.query], event.params
                if query == "EventQueryCheckTagOnPouchActor":
                    assert grants  # the flow's own check of the pickup's tag, after the grant
                    answer = tag
                elif query == "EventQueryIsGameDataString64":
                    answer = 0 if params["Value"] == target else 1
                elif query == "EventQueryIsGameDataBool":
                    answer = 0 if params["GameDataName"].removeprefix("IsGet.") in owned else 1
                else:
                    assert query == "EventQueryIsGameDataInt"
                    answer = 2 if mp_max > 0 else 1
                at = dict(event.cases)[answer]
            else:  # the copied pick-up window, then the flow's own continuation
                assert chart.actors[event.actor].actions[event.action] == "EventTriggerRequestOpenPickUpWindow"
                assert event.next == window.next
                return grants, opened, event.params["ActorName"], event.next
        raise AssertionError((name, target, owned))

    cases = 0
    for family, tiers in CHAINS.items():
        for size in range(len(tiers) + 1):
            for held in combinations(tiers, size):
                owned = {tier.owned for tier in held}
                expected = next_tier(family, owned).actor
                for target in dict.fromkeys((tiers[0].actor, tiers[0].owned)):
                    assert walk(target, owned) == ([expected], [], expected, window.next), (family, sorted(owned))
                    cases += 1
    assert walk("Item_FairyBless_MP", set(), 24)[0] == ["Item_FairyBless_MPDouble"]
    # The player's flow opens the magic meter for a pickup with that tag, between its own add and its window; a
    # chain pickup keeps that step. The flow without the player has nothing between the two.
    meter = [walk("Item_FairyBless_MP", set(), tag=tag)[1] for tag in range(5)]
    assert meter == ([[], ["MPOpen"], [], [], []] if name == "Dm_SY_Get" else [[]] * 5)
    for other in ("Item_Boomerang", "Item_Longshot", "Obj_Heart_Piece", "Item_Ocarina_Fairy"):
        assert walk(other, set()) == ([], [], None, before.events[changed[0]].next)
    print(
        f"{name}: {len(before.events)} -> {len(chart.events)} events, {listed} calls listed, "
        f"{cases} ownership cases walked, meter by tag {meter}"
    )


def test_the_named_items_actor_info_row_keeps_the_name_of_its_pack():
    from test_pickup_builder import rows_by_id
    from test_pickup_builder_p2 import actor_info, item_rows

    members, _ = build_pack(BRACELET, bracelet_pack())
    actor_row, _ = item_rows(BRACELET, ActorName=BRACELET_NAME)
    pickup = pickup_builder.pickup_name(BRACELET)
    out = rows_by_id(
        pickup_builder.patch_actor_info(byml.write(actor_info(actor_row)), [BRACELET], packs={BRACELET: members})
    )
    assert out[pickup]["ActorName"] == BRACELET_NAME


def test_a_location_type_holds_copies_exactly_when_the_table_admits_every_chain_there():
    """4.3: a floor type joins ``[native_progressive] destinations`` with its played rows, which also admit the eight
    chains there; one without the other would send copies where no pickup is built, or build pickups no copy reaches."""
    from clawshot.world.load import load_spec

    destinations = set(load_spec()["native_progressive"]["destinations"])
    for kind, info in TABLE.location_types.items():
        if not info.contract.pickup:
            continue
        admitted = {family for family in CHAINS if kind in TABLE.items[family].kinds()}
        assert admitted in (set(), set(CHAINS)), (kind, sorted(admitted))
        assert (kind in destinations) == bool(admitted), kind
