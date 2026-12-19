"""World pickups, plan task 23 (A23.5, A23.6; W48, W49, W51): each location type's collection contract.

Every ``[location_types.<Kind>]`` of ``data/world_pickups.toml`` states how a pickup there is collected (``button``,
``touch`` or ``event``) and whether the Boomerang and the Hookshot can fetch it; no item entry and no builder option
names a collection behaviour. A generated item gets one actor per contract (its collection fields live in its pack
and rows): touch is the two pouch fields ``pickup_builder.TOUCH_FIELDS`` (W67) on the pickup's own pouch member,
no fetch an empty ``LiftableRef`` as the game's heart piece writes it. Synthetic packs, rows and sources built in code
(hard rule 1).
"""

import hashlib
import tomllib

import pytest
from test_custom_pickups import custom_pack
from test_ocarina_pickup import arrow_members as ocarina_arrow_members
from test_ocarina_pickup import ocarina_members
from test_pickup_builder import (
    ITEMS,
    PHASE_THREE,
    arrow_members,
    bundle_pack,
    by_id,
    edit,
    hammer_pack,
    item_actor_info,
    item_pouch_rows,
    renamed,
    renamed_pack,
    romfs_files,
)
from test_pickup_builder import item_pack as single_pack
from test_pickup_builder_p2 import BOOTS, DIN, boots_pack, din_pack
from test_pickup_table_writers import floor_seed
from test_pickup_table_writers import write as write_one
from test_songs import RUPEE_CHECKS, arrow_pack, catch_pack, heart_pack, song_pack, write_romfs
from test_tokens import (  # noqa: F401 (world: the imported fixture)
    AUTO_PICK,
    GENERATED,
    GENERATED_REWARDS,
    TOWER,
    census,
    generated_donor,
    raw,
    shield_pack,
    world,
)
from test_tokens import actor_rows as token_actor_rows
from test_tokens import game_actor_rows as token_game_actor_rows
from test_tokens import pouch_rows as token_pouch_rows
from test_write_new_files import MODEL

from clawshot.formats import byml, elink, rstb, sarc, zsdic
from clawshot.generate import from_placements
from clawshot.patch import actor_packs, custom_items, getitem, pickup_builder, pickup_table, songs, tokens
from clawshot.patch.pickup_table import CONTRACTS, PLAIN, Contract
from clawshot.patch.plan import PatchError, Plan
from clawshot.patch.write import NewFile
from clawshot.patch.write import write as write_files
from clawshot.save import murmur3_32

TABLE = pickup_table.table()
FLOOR_KINDS = ("BossHeart", "Freestanding", "Rupee")
TOUCH_FETCH = Contract("touch", True)
LIFT = "Component/LiftableParam/Obj_Item_Arrow_Fire.game__component__LiftableParam.bgyml"
SONG = next(iter(getitem.SONG_MODELS))
NOTHING, AP = custom_items.NOTHING, custom_items.FOREIGN.format(index=7)
CATCH = sarc.write(catch_pack())  # the synthetic Obj_Rupee_Green, whose Catch client a touch pickup reads (WP27 T3)


def with_lift(members: dict[str, bytes]) -> dict[str, bytes]:
    """A synthetic arrow body with the lift reference the native arrow has (``Obj_Item_Arrow_Fire``'s)."""
    param = actor_packs.actor_member(songs.PICKUP_DONOR)
    tree = byml.read(members[param])
    tree["Components"]["LiftableRef"] = "?" + LIFT
    return {**members, param: byml.write(tree), LIFT: byml.write({"LiftPosOffset": {"Y": byml.F32(0.1)}})}


def song_item() -> dict[str, bytes]:
    data = songs.patch_song_pack(sarc.write(song_pack(SONG)), song=SONG, effect_donor=sarc.write(heart_pack()))
    return sarc.read(data)


# Every generated builder type ([builders.<name>]): an item of it, its (synthetic) pack and the arrow it is built on.
BUILDER_TYPES = {
    "item": ("Item_Boomerang", lambda: single_pack("Item_Boomerang"), arrow_members),
    "song": (SONG, song_item, arrow_pack),
    "ocarina": (getitem.FAIRY, lambda: ocarina_members(getitem.FAIRY), ocarina_arrow_members),
    "equipment": (BOOTS, boots_pack, arrow_members),
    "native_get": (DIN, din_pack, arrow_members),
    "custom": (NOTHING, lambda: custom_pack(NOTHING), arrow_members),
    "custom per location": (AP, lambda: custom_pack(AP), arrow_members),
}


def build(builder: str, contract: Contract) -> tuple[str, dict[str, bytes]]:
    actor, item, arrow = BUILDER_TYPES[builder]
    file = pickup_builder.pickup_pack(
        actor, arrow=sarc.write(with_lift(arrow())), item_pack=sarc.write(item()), contract=contract, catch_donor=CATCH
    )
    return pickup_builder.pickup_name(actor, contract), sarc.read(file.data)


def own_pouch(members: dict[str, bytes], pickup: str) -> dict:
    return byml.read(members[songs.pouch_member(pickup)])


def components(members: dict[str, bytes], pickup: str) -> dict:
    return byml.read(members[actor_packs.actor_member(pickup)])["Components"]


# ---------------------------------------------------------------------------------------------------------------
# A23.5: the table states each location type's contract, with evidence


def test_every_location_type_states_its_decided_contract_with_evidence():
    found = {name: kind.contract for name, kind in TABLE.location_types.items()}
    assert found == {
        "BossHeart": Contract("button", False),  # W49: the game's heart container (row H, run wp19b)
        "Freestanding": Contract("button", False),  # W49: the game's heart piece (row HP, run wp19c)
        "Rupee": Contract("touch", True),  # W49, W51: the game's rupee (row R) and a generated pickup (row P1)
        "Gift": Contract("event", False),  # no world pickup (plan 23.1)
    }
    rows = {"BossHeart": "row H", "Freestanding": "row HP", "Rupee": "row P1", "Gift": "plan 23.1"}
    for name, kind in TABLE.location_types.items():
        assert rows[name] in kind.evidence, (name, kind.evidence)
    assert TABLE.contract("Rupee") is TABLE.location_types["Rupee"].contract
    assert TABLE.pickup_contracts() == (PLAIN, TOUCH_FETCH)


COLLECTION_WORDS = {
    "collect",
    "collection",
    "fetch",
    "touch",
    "button",
    "lift",
    "liftable",
    "liftableref",
    "defaultautoget",
    "playgeteventmanytimes",
    "isplaygeteventpouchmax",
    "attention",
    "sender",
}


def test_no_item_entry_and_no_builder_option_names_a_collection_behaviour():
    data = tomllib.loads(pickup_table.TABLE_TOML.read_text(encoding="utf-8"))
    for name, info in data["items"].items():
        assert not {key.lower() for key in info} & COLLECTION_WORDS, name
        assert set(info) <= pickup_table._ITEM_KEYS, name
    for name, info in data["builders"].items():
        assert not {key.lower() for key in info} & COLLECTION_WORDS, name
    assert not {key.lower() for key in pickup_table._ITEM_KEYS} & COLLECTION_WORDS  # the keys are closed
    known = {*pickup_table.BUILDER_CHOICES, *pickup_table._BUILDER_FLAGS, "pouch_row_dropped"}
    assert not {key.lower() for key in known} & COLLECTION_WORDS
    fields = set(pickup_table.BuilderOptions.__dataclass_fields__)
    assert not {key.lower() for key in fields} & COLLECTION_WORDS
    assert not {key.lower() for key in pickup_table.ItemEntry.__dataclass_fields__} & COLLECTION_WORDS


# ---------------------------------------------------------------------------------------------------------------
# A23.6: one actor per item and contract, named from the item and the contract alone


def test_each_contract_has_a_suffix_of_its_own_and_the_plain_one_keeps_the_name():
    suffixes = {contract: contract.suffix for contract in CONTRACTS}
    assert suffixes == {
        Contract("button", False): "",
        Contract("button", True): "_Fetch",
        Contract("touch", False): "_Touch",
        Contract("touch", True): "_TouchFetch",
    }
    with pytest.raises(PatchError, match="no world pickup"):
        _ = Contract("event", False).suffix
    for contract in CONTRACTS:
        for plain in ("Obj_Clawshot_Item_Hammer", "Obj_Clawshot_AP_007", "Obj_Clawshot_Melody_ZeldaLullaby"):
            name = pickup_table.contract_name(plain, contract)
            assert pickup_table.split_contract(name) == (plain, contract)


@pytest.mark.parametrize("contract", CONTRACTS, ids=str)
def test_every_generated_entry_shows_its_actors_of_every_contract_and_they_share_the_glow(contract):
    for entry in TABLE.items.values():
        if not entry.generated:
            continue
        name = pickup_table.contract_name(entry.world_actor, contract)
        assert entry.shows(name) and entry.contract_of(name) == contract
        assert TABLE.lifted(name)  # the 0.3 m floor lift, whatever the contract
        assert pickup_table.glow_user(name, entry.actor) == entry.glow_user  # one ELink user per item
    member = pickup_table.contract_name("Obj_Clawshot_AP_007", contract)
    foreign = TABLE.items[custom_items.FOREIGN_ITEM]
    assert foreign.shows(member) and TABLE.lifted(member) and foreign.contract_of(member) == contract
    assert pickup_builder.pickup_name(AP, contract) == member
    assert pickup_builder.glow_user(AP) == "Clawshot_AP_007"


def test_a_kinds_actor_follows_its_contract_and_a_native_item_keeps_its_own_only_where_native():
    hammer, heart = TABLE.items["Megaton Hammer"], TABLE.items["Piece of Heart"]
    assert TABLE.world_actor(hammer, "Freestanding") == "Obj_Clawshot_Item_Hammer"
    assert TABLE.world_actor(hammer, "BossHeart") == "Obj_Clawshot_Item_Hammer"
    assert TABLE.world_actor(hammer, "Rupee") == "Obj_Clawshot_Item_Hammer_TouchFetch"
    assert TABLE.world_actor(heart, "Freestanding") == "Obj_Heart_Piece"  # native_at: the game's own (W50)
    assert TABLE.world_actor(heart, "Rupee") == "Obj_Clawshot_Heart_Piece_TouchFetch"  # elsewhere its variant (W53)
    foreign = TABLE.items[custom_items.FOREIGN_ITEM]
    assert TABLE.world_actor(foreign, "Rupee", member="Obj_Clawshot_AP_007") == "Obj_Clawshot_AP_007_TouchFetch"
    with pytest.raises(PatchError, match="not one of its per-location actors"):
        TABLE.world_actor(foreign, "Rupee", member="Obj_Clawshot_Item_Hammer")
    with pytest.raises(PatchError, match="collected by event, with no world pickup"):
        TABLE.world_actor(TABLE.items["Nothing"], "Gift")
    with pytest.raises(PatchError, match="no world pickup"):
        TABLE.palette("Gift")


@pytest.mark.parametrize("kind", FLOOR_KINDS)
def test_a_raw_writer_check_refuses_an_actor_of_another_contract_naming_item_kind_and_contracts(kind):
    other = PLAIN if TABLE.contract(kind) != PLAIN else TOUCH_FETCH
    for entry in TABLE.items.values():
        if not entry.generated or kind not in entry.admitted:
            continue
        assert TABLE.require_actor(TABLE.world_actor(entry, kind), kind) is entry
        stray = pickup_table.contract_name(entry.world_actor, other)
        with pytest.raises(PatchError) as refused:
            TABLE.require_actor(stray, kind)
        message = str(refused.value)
        for part in (stray, repr(entry.name), f"at {kind}", str(other), str(TABLE.contract(kind))):
            assert part in message, message


# ---------------------------------------------------------------------------------------------------------------
# A23.5 / A23.6: a pickup written for a location type carries that type's contract whatever the item


@pytest.mark.parametrize("kind", FLOOR_KINDS)
@pytest.mark.parametrize("builder", list(BUILDER_TYPES))
def test_a_pickup_written_for_a_location_type_carries_its_contract_whatever_the_item(builder, kind):
    contract = TABLE.contract(kind)
    pickup, members = build(builder, contract)
    assert pickup_builder.collection(members, pickup) == contract
    pouch = own_pouch(members, pickup)
    for key, value in pickup_builder.TOUCH_FIELDS.items():  # touch: its pouch fields on the pickup's own member
        assert (pouch.get(key) == value) is (contract.collect == "touch"), (key, pouch)
    lift = components(members, pickup).get("LiftableRef")
    assert lift == ("?" + LIFT if contract.fetch else "")  # W51: no fetch empties it, at the pickup's own level
    body = actor_packs.closure([with_lift(BUILDER_TYPES[builder][2]())], songs.PICKUP_DONOR).components
    effective = actor_packs.closure([members], pickup).components
    for key in ("PhysicsRef", "AIInfoRef"):  # the arrow's body, never swapped
        assert effective.get(key) == body.get(key), key
    own_sender = "?" + pickup_builder.sender_member(pickup)  # touch: a sender of its own (WP27 T3); else the arrow's
    assert effective["AttentionSenderRef"] == (
        own_sender if contract.collect == "touch" else body["AttentionSenderRef"]
    )


@pytest.mark.parametrize("contract", CONTRACTS[1:], ids=str)
@pytest.mark.parametrize("builder", list(BUILDER_TYPES))
def test_an_items_pickups_differ_only_in_their_contracts_fields(builder, contract):
    plain, base = build(builder, PLAIN)
    name, members = build(builder, contract)
    assert name == plain + contract.suffix
    as_plain = {key.replace(name, plain): data for key, data in members.items()}
    attention = {pickup_builder.sender_member(plain), pickup_builder.client_member(plain)}
    if contract.collect == "touch":  # touch adds its own sender and Catch client (WP27 T3), nothing else
        assert attention <= set(as_plain)
        as_plain = {key: data for key, data in as_plain.items() if key not in attention}
    assert set(as_plain) == set(base)  # the same members, named for the pickup
    param, pouch = actor_packs.actor_member(plain), songs.pouch_member(plain)
    for key, data in as_plain.items():
        tree, expected = renamed(byml.read(data), name, plain), byml.read(base[key])
        if key == param:  # model, animation, pouch, glow, body: all the same; only lift and sender references differ
            lift = tree["Components"].pop("LiftableRef", None), expected["Components"].pop("LiftableRef", None)
            assert lift[0] == ("?" + LIFT if contract.fetch else "") and lift[1] == ""
            sender = tree["Components"].pop("AttentionSenderRef"), expected["Components"].pop("AttentionSenderRef")
            assert sender[1] == "?" + pickup_builder.SENDER  # the arrow's, unchanged on the button
            assert sender[0] == (
                "?" + pickup_builder.sender_member(plain) if contract.collect == "touch" else sender[1]
            )
        elif key == pouch:  # the grant and the get the same; only the touch fields differ
            for field in pickup_builder.TOUCH_FIELDS:
                if contract.collect == "touch":
                    assert tree.pop(field) is True
                assert field not in expected
        assert byml.same(tree, expected), key
        if key not in (param, pouch, songs.elink_member(plain), getitem.animation_member(plain)):
            assert data == base[key], key  # every other member byte-identical


# Plan 13.6 (W67, BBender, 2026-12-10): the touch contract is the trigger and the project rule that a check can always
# be collected; what plays when an item is picked up again is the item's own.
W67_TOUCH = {"DefaultAutoGet": True, "IsPlayGetEventPouchMax": True}
REPEATED_GET = "PlayGetEventManyTimes"


def test_the_touch_fields_are_the_trigger_and_the_full_pouch_rule_only():
    assert pickup_builder.TOUCH_FIELDS == W67_TOUCH
    assert REPEATED_GET not in pickup_builder.TOUCH_FIELDS
    # the token writer keeps the repeated get: its source closes through a get event only (run WP35, probe WP37)
    assert tokens.POLICY == {**W67_TOUCH, REPEATED_GET: True}


@pytest.mark.parametrize("builder", list(BUILDER_TYPES))
def test_a_touch_pickup_writes_no_repeated_get_whatever_the_item(builder):
    pickup, members = build(builder, TOUCH_FETCH)
    own = own_pouch(members, pickup)
    assert {key: own.get(key) for key in W67_TOUCH} == W67_TOUCH, own
    assert REPEATED_GET not in own, own
    button = own_pouch(*reversed(build(builder, PLAIN)))
    assert not set(button) & {REPEATED_GET, "IsPlayGetEventPouchMax"}, button  # a button pickup writes neither


@pytest.mark.parametrize("value", [True, None], ids=["set by the item", "not set by the item"])
def test_an_items_own_repeated_get_stands_at_a_touch_spot(value):
    """Where the item's own pouch chain sets PlayGetEventManyTimes (the bottles do) the touch pickup inherits it; where
    it does not, the pickup has none. Either way the pickup's own member does not name the field."""
    actor, item, arrow = BUILDER_TYPES["item"]
    native = item()
    pouch = actor_packs.reference(actor_packs.closure([native], actor).components["PouchContentRef"])
    tree = byml.read(native[pouch])
    tree.pop(REPEATED_GET, None)
    if value is not None:
        tree[REPEATED_GET] = value
    native[pouch] = byml.write(tree)
    file = pickup_builder.pickup_pack(
        actor,
        arrow=sarc.write(with_lift(arrow())),
        item_pack=sarc.write(native),
        contract=TOUCH_FETCH,
        catch_donor=CATCH,
    )
    pickup, members = pickup_builder.pickup_name(actor, TOUCH_FETCH), sarc.read(file.data)
    assert REPEATED_GET not in own_pouch(members, pickup)
    effective = actor_packs.resolve_node([members], songs.pouch_member(pickup), builtin=tokens.POUCH_DEFAULT)
    assert effective.get(REPEATED_GET) is value
    assert {key: effective.get(key) for key in W67_TOUCH} == W67_TOUCH


def test_a_button_pickup_whose_item_pouch_already_sets_auto_get_writes_it_false():
    """Plan 23.6 (run WP20, row N4): the button over a pouch chain that sets DefaultAutoGet writes it false on the
    pickup's own pouch member (it was refused before the native variants)."""
    pack = single_pack("Item_Boomerang")
    param = byml.read(pack[actor_packs.actor_member("Item_Boomerang")])
    pouch = actor_packs.reference(param["Components"]["PouchContentRef"])
    tree = byml.read(pack[pouch])
    tree["DefaultAutoGet"] = True
    pack[pouch] = byml.write(tree)
    button = pickup_builder.pickup_pack("Item_Boomerang", arrow=sarc.write(arrow_members()), item_pack=sarc.write(pack))
    members = sarc.read(button.data)
    assert own_pouch(members, "Obj_Clawshot_Item_Boomerang")["DefaultAutoGet"] is False
    assert pickup_builder.collection(members, "Obj_Clawshot_Item_Boomerang") == PLAIN
    touch = pickup_builder.pickup_pack(  # touch keeps it: the contract asks for it
        "Item_Boomerang",
        arrow=sarc.write(arrow_members()),
        item_pack=sarc.write(pack),
        contract=TOUCH_FETCH,
        catch_donor=CATCH,
    )
    assert pickup_builder.collection(sarc.read(touch.data), "Obj_Clawshot_Item_Boomerang_TouchFetch") == TOUCH_FETCH
    plain = pickup_builder.pickup_pack(  # an item whose chain does not set it gets no explicit false
        "Item_Boomerang", arrow=sarc.write(arrow_members()), item_pack=sarc.write(single_pack("Item_Boomerang"))
    )
    assert "DefaultAutoGet" not in own_pouch(sarc.read(plain.data), "Obj_Clawshot_Item_Boomerang")


def test_the_rows_of_an_items_contracts_differ_only_in_their_name():
    contracts = {item: (PLAIN, TOUCH_FETCH) for item in ITEMS}
    packs: dict[str, dict[str, bytes]] = {item: {} for item in ITEMS}
    for item in ITEMS:
        for contract in contracts[item]:
            file = pickup_builder.pickup_pack(
                item,
                arrow=sarc.write(arrow_members()),
                item_pack=sarc.write(single_pack(item)),
                contract=contract,
                catch_donor=CATCH,
            )
            packs[item].update(sarc.read(file.data))
    actor = {
        r["__RowId"]: r
        for r in byml.read(
            pickup_builder.patch_actor_info(byml.write(item_actor_info()), ITEMS, packs=packs, contracts=contracts)
        )
    }
    pouch = {
        r["__RowId"]: r
        for r in byml.read(
            pickup_builder.patch_pouch_actor_info(
                byml.write(item_pouch_rows()), ITEMS, packs=packs, contracts=contracts
            )
        )
    }
    arrow = {"IsRespawn": True, "__RowId": songs.PICKUP_DONOR}
    game = {
        r["__RowId"]: r
        for r in byml.read(
            pickup_builder.patch_game_actor_info(
                byml.write(by_id([arrow, *({"__RowId": i} for i in ITEMS)])), ITEMS, contracts=contracts
            )
        )
    }
    for item in ITEMS:
        plain = pickup_builder.pickup_name(item)
        touch = pickup_builder.pickup_name(item, TOUCH_FETCH)
        for rows in (actor, pouch, game):
            assert byml.same({**rows[touch], "__RowId": plain}, rows[plain])
        assert actor[touch]["ELinkUserName"] == actor[plain]["ELinkUserName"] == pickup_builder.glow_user(item)
    with pytest.raises(PatchError, match="contracts given for"):
        pickup_builder.patch_game_actor_info(byml.write([arrow]), [ITEMS[0]], contracts={ITEMS[1]: (PLAIN,)})
    with pytest.raises(PatchError, match="no world pickup"):
        pickup_builder.patch_game_actor_info(
            byml.write([arrow]), [ITEMS[0]], contracts={ITEMS[0]: (Contract("event", False),)}
        )


# ---------------------------------------------------------------------------------------------------------------
# A23.6: each adapter writes its kind's actor and refuses another contract's


@pytest.mark.parametrize("kind", FLOOR_KINDS)
def test_each_adapter_writes_its_kinds_actor_and_refuses_another_contracts(kind):
    other = PLAIN if TABLE.contract(kind) != PLAIN else TOUCH_FETCH
    for item in ("Boomerang", "Megaton Hammer", "Fairy Ocarina", "Zeldas Lullaby", "Nothing"):
        entry = TABLE.items[item]
        shown = TABLE.world_actor(entry, kind)
        assert pickup_table.split_contract(shown) == (entry.world_actor, TABLE.contract(kind))
        changes, trees = write_one(kind, shown)
        for path, transform in changes.items():
            assert byml.read(transform(byml.write(trees[path])))["Actors"][0]["Gyaml"] == shown
        stray = pickup_table.contract_name(entry.world_actor, other)
        with pytest.raises(PatchError) as refused:
            write_one(kind, stray)
        message = str(refused.value)
        for part in (stray, repr(item), f"at {kind}", str(other), str(TABLE.contract(kind))):
            assert part in message, message


# ---------------------------------------------------------------------------------------------------------------
# W18 with contracts: a seed builds an item's pickups for the contracts of the location types it shuffles


def test_seed_contracts_follow_the_shuffled_location_types_never_the_item():
    fairy = getitem.FAIRY
    assert pickup_builder.seed_contracts(ITEMS, ("Chest", "Rupee")) == dict.fromkeys(ITEMS, (TOUCH_FETCH,))
    assert pickup_builder.seed_contracts(ITEMS, ("Chest", "BossHeart")) == dict.fromkeys(ITEMS, (PLAIN,))
    assert pickup_builder.seed_contracts(ITEMS, ("Freestanding", "Rupee")) == dict.fromkeys(ITEMS, (PLAIN, TOUCH_FETCH))
    # The Skulltula donor (songs, ocarinas) is the plain actor: Token adds it, for them only.
    assert pickup_builder.seed_contracts([fairy, SONG], ("Gift", "Token")) == dict.fromkeys([fairy, SONG], (PLAIN,))
    assert pickup_builder.seed_contracts([fairy], ("Gift", "Token", "Rupee")) == {fairy: (PLAIN, TOUCH_FETCH)}
    with pytest.raises(PatchError, match="no shuffled location type collects a world pickup"):
        pickup_builder.seed_contracts(ITEMS, ("Chest", "Token"))
    assert pickup_builder.seed_contracts([AP, NOTHING], ("Rupee",)) == {AP: (TOUCH_FETCH,), NOTHING: (TOUCH_FETCH,)}


@pytest.mark.parametrize(
    ("shuffle", "suffixes"),
    [
        (("Chest", "Rupee"), ("_TouchFetch",)),
        (("Chest", "BossHeart"), ("",)),
        (("Freestanding", "Rupee"), ("", "_TouchFetch")),
    ],
    ids=["rupee only", "boss hearts only", "both"],
)
def test_only_the_shuffled_contracts_packs_and_rows_are_written(tmp_path, zsdic_pack, shuffle, suffixes):
    files = romfs_files()
    write_romfs(tmp_path, zsdic_pack, files)
    delivery = pickup_builder.build(tmp_path, ITEMS, contracts=pickup_builder.seed_contracts(ITEMS, shuffle))
    names = {pickup_builder.pickup_name(item) + suffix for item in ITEMS for suffix in suffixes}
    assert set(delivery.new_files) == {getitem.pack_path(name) for name in names}
    for path in (pickup_builder.ACTOR_INFO, pickup_builder.GAME_ACTOR_INFO, pickup_builder.POUCH_ACTOR_INFO):
        ids = {row["__RowId"] for row in byml.read(delivery.changes[path](files[path]))}
        assert ids & {pickup_builder.pickup_name(i, c) for i in ITEMS for c in CONTRACTS} == names, path
    for path, file in delivery.new_files.items():  # each pack carries its own contract
        name = path.removeprefix("Pack/Actor/").removesuffix(".pack.zs")
        assert pickup_builder.collection(sarc.read(file.data), name) == pickup_table.split_contract(name)[1]
    # One glow user per item whatever the contracts: the ELink table is the same for every shuffle.
    users = elink.decode(delivery.changes[songs.ELINK](files[songs.ELINK])).user_names()
    assert [user for user in users if user.startswith("Clawshot_Item_")] == list(map(pickup_builder.glow_user, ITEMS))
    plain = pickup_builder.build(tmp_path, ITEMS)
    assert delivery.changes[songs.ELINK](files[songs.ELINK]) == plain.changes[songs.ELINK](files[songs.ELINK])


@pytest.mark.parametrize(
    ("shuffle", "suffixes"),
    [
        (("Gift", "Rupee"), ("_TouchFetch",)),
        (("Gift", "Token"), ("",)),
        (("Gift", "Token", "Rupee"), ("", "_TouchFetch")),
    ],
    ids=["rupee only", "token only", "both"],
)
def test_the_song_step_builds_the_shuffled_contracts_and_the_token_donor_only_with_token(
    tmp_path, zsdic_pack, shuffle, suffixes
):
    files = romfs_files()
    write_romfs(tmp_path, zsdic_pack, files)
    contracts = pickup_builder.seed_contracts(getitem.SONG_MODELS, shuffle)
    step = songs.build(tmp_path, pickups=True, contracts=contracts)
    names = {songs.pickup_name(song) + suffix for song in getitem.SONG_MODELS for suffix in suffixes}
    assert set(step.new_files) == {getitem.pack_path(name) for name in names}
    for path in (songs.ACTOR_INFO, songs.GAME_ACTOR_INFO, songs.POUCH_ACTOR_INFO):
        ids = {row["__RowId"] for row in byml.read(step.changes[path](files[path]))}
        assert {i for i in ids if i.startswith("Obj_Clawshot_Melody_")} == names, path
    donors = tokens.generated_donors(tmp_path, [(step.changes, step.new_files)])
    assert set(donors) == names  # the Skulltula writer is given every pack; it takes the plain one (token_rewards)


# ---------------------------------------------------------------------------------------------------------------
# Spec 5.3: determinism for a seed placing a generated item at each floor type


def test_a_seed_with_a_generated_item_at_each_floor_type_writes_the_same_bytes_twice(tmp_path, zsdic_pack):
    def once() -> dict[str, bytes]:
        out = {}
        for kind in FLOOR_KINDS:
            seed = floor_seed(kind)
            forced = from_placements(seed.spec, 7, seed.settings, {seed.spot: "Megaton Hammer", **seed.rest})
            for path, transform in seed.step(forced.placements).items():
                out[f"{kind}:{path}"] = transform(byml.write(seed.trees[path]))
        shuffle = ("Chest", *FLOOR_KINDS)
        delivery = pickup_builder.build(tmp_path, ITEMS, contracts=pickup_builder.seed_contracts(ITEMS, shuffle))
        for path, file in delivery.new_files.items():
            out[path] = file.data
        for path, change in delivery.changes.items():
            out[f"change:{path}"] = change(files[path])
        return out

    files = romfs_files()
    write_romfs(tmp_path, zsdic_pack, files)
    first, second = once(), once()
    assert first == second
    shown = set()
    for key, data in first.items():
        if key.split(":")[0] in FLOOR_KINDS:
            shown |= {a["Gyaml"] for a in byml.read(data)["Actors"] if a["Gyaml"].startswith("Obj_Clawshot_")}
    assert shown == {"Obj_Clawshot_Item_Hammer", "Obj_Clawshot_Item_Hammer_TouchFetch"}
    assert {getitem.pack_path(name) for name in shown} <= set(first)  # every actor written is a pack built


# ---------------------------------------------------------------------------------------------------------------
# Item 6 (A17.1): the Skulltula writer reads its donor's identity, display and pouch, never its lift reference


def test_the_token_output_does_not_depend_on_the_donors_lift_reference(world):  # noqa: F811 (the imported fixture)
    donor = generated_donor()
    pack = sarc.read(donor.file.data)
    param = actor_packs.actor_member(GENERATED)
    tree = byml.read(pack[param])
    assert tree["Components"]["LiftableRef"]  # the synthetic donor is fetchable
    tree["Components"]["LiftableRef"] = ""  # as the plain (button, no fetch) pickup now writes it
    unfetchable = tokens.GeneratedDonor(
        NewFile(sarc.write({**pack, param: byml.write(tree)}), copied=donor.file.copied), donor.rows
    )

    def delivered(given):
        delivery = tokens.build(
            world, {TOWER: GENERATED}, census(), rewards=GENERATED_REWARDS, generated={GENERATED: given}
        )
        files = {path: (file.data, dict(file.copied)) for path, file in delivery.new_files.items()}
        changes = {path: change(raw(world, path)) for path, change in delivery.changes.items()}
        return files, changes

    assert delivered(donor) == delivered(unfetchable)


# ---------------------------------------------------------------------------------------------------------------
# Plan 23.6 (W50, W53, W54): a native item is the game's own actor at its ``native_at`` location types and a variant
# on the generated body, from its own floor pack, everywhere else; the location type's contract decides (W48).

NATIVE_ENTRIES = [entry for entry in TABLE.items.values() if not entry.generated]
HEART_SPOTS = ("BossHeart", "Freestanding")
VARIANTS = {  # item -> (its location types of the game's own actor, its variant's base name)
    "Heart Container": (HEART_SPOTS, "Obj_Clawshot_Heart_Container"),
    "Piece of Heart": (HEART_SPOTS, "Obj_Clawshot_Heart_Piece"),
    "Deku Shield": (("Rupee",), "Obj_Clawshot_Shield_Deku"),
    "Hylian Shield": (("Rupee",), "Obj_Clawshot_Shield_Hylian"),
    "Goron Tunic": (("Rupee",), "Obj_Clawshot_Armor_Goron"),
    "Zora Tunic": (("Rupee",), "Obj_Clawshot_Armor_Zora"),  # W56
    "Rupees (20)": (("Rupee",), "Obj_Clawshot_Rupee_Red"),  # plan task 12: a bundle keeping its grant
}
SHIELD, SHIELD_VARIANT = "Obj_Shield_Hylian", "Obj_Clawshot_Shield_Hylian"
HEART_PIECE = "Obj_Heart_Piece"
MEDIUM = byml.U32(murmur3_32(b"Medium"))


def test_every_native_item_resolves_per_location_type():
    for entry in NATIVE_ENTRIES:
        home, variant = VARIANTS.get(entry.name, (entry.native_at, None))
        assert entry.native_at == home, entry.name
        assert entry.generated_actor == variant, entry.name
        for kind in entry.kinds(trial=True):
            shown = TABLE.world_actor(entry, kind)
            if kind in entry.native_at:  # the game's own actor
                assert shown == entry.world_actor and not TABLE.lifted(shown), (entry.name, kind)
            else:
                assert shown == pickup_table.contract_name(variant, TABLE.contract(kind)), (entry.name, kind)
                assert TABLE.lifted(shown), (entry.name, kind)
            assert TABLE.require_actor(shown, kind) is entry
    # No limit remains (plan task 12): the red rupee, the last native item the builder refused, has its variant.
    assert not hasattr(pickup_table, "NATIVE_LIMITS")


@pytest.mark.parametrize("item", list(VARIANTS))
def test_a_native_item_has_no_actor_of_its_own_contract_and_no_native_actor_at_a_variant_kind(item):
    entry = TABLE.items[item]
    home, variant = VARIANTS[item]
    own = TABLE.native_contract(entry)
    assert own == TABLE.contract(home[0])
    for kind in entry.kinds():
        other = entry.world_actor if kind not in home else pickup_table.contract_name(variant, own)
        with pytest.raises(PatchError, match=f"at {kind}"):
            TABLE.require_actor(other, kind)


def heart_piece_pack() -> dict[str, bytes]:
    """A synthetic heart piece in the game's heart shape (no game data): the synthetic shield renamed, no lift
    reference (no fetch), a pouch on the default chain with the Medium get, granting its own actor, no auto get."""
    members = {
        name.replace(SHIELD, HEART_PIECE): byml.write(
            renamed(renamed(byml.read(data), "Weapon_Shield_Hylian", HEART_PIECE), SHIELD, HEART_PIECE)
        )
        for name, data in shield_pack().items()
        if name != AUTO_PICK
    }
    param = actor_packs.actor_member(HEART_PIECE)
    members = edit(members, param, LiftableRef="")
    pouch = actor_packs.reference(byml.read(members[param])["Components"]["PouchContentRef"])
    fields = {"$parent": actor_packs.work_path(tokens.POUCH_DEFAULT), "GetType": MEDIUM, "PlayGetEventManyTimes": None}
    return edit(members, pouch, **fields)


def variant(actor: str, item: dict[str, bytes], contract: Contract) -> dict[str, bytes]:
    file = pickup_builder.pickup_pack(
        actor,
        arrow=sarc.write(with_lift(arrow_members())),
        item_pack=sarc.write(item),
        contract=contract,
        catch_donor=CATCH,
    )
    return sarc.read(file.data)


def test_a_shield_variant_at_a_heart_spot_takes_the_button_cannot_be_fetched_and_grants_the_shield():
    native = shield_pack()
    assert pickup_builder.native_check(TABLE.items["Hylian Shield"], native) == TOUCH_FETCH  # the game's own
    members = variant(SHIELD, native, PLAIN)
    assert pickup_builder.collection(members, SHIELD_VARIANT) == PLAIN
    pouch = own_pouch(members, SHIELD_VARIANT)
    assert pouch["DefaultAutoGet"] is False  # the chain sets it true (AutoPickShield): the button writes it false
    assert pouch["PouchActor"] == actor_packs.work_path(actor_packs.actor_member("Weapon_Shield_Hylian"))
    assert byml.same(pickup_builder.pouch_get_type(members, SHIELD_VARIANT), byml.U32(1746592023))  # its own get
    assert not {"IsPlayGetEventPouchMax"} & set(pouch)
    found = components(members, SHIELD_VARIANT)
    assert found["LiftableRef"] == ""  # no fetch
    assert found["ModelInfoRef"] == components(native, SHIELD)["ModelInfoRef"]  # the shield's own model
    body = actor_packs.closure([with_lift(arrow_members())], songs.PICKUP_DONOR).components
    effective = actor_packs.closure([members], SHIELD_VARIANT).components
    for key in ("AttentionSenderRef", "PhysicsRef", "AIInfoRef"):  # the arrow's body, as every generated pickup
        assert effective.get(key) == body.get(key), key
    with pytest.raises(PatchError, match=r"game's own actor serves the \(touch, fetch\) contract"):
        variant(SHIELD, native, TOUCH_FETCH)


def test_a_heart_variant_at_a_rupee_spot_is_collected_by_touch_can_be_fetched_and_grants_the_heart_once():
    native = heart_piece_pack()
    assert pickup_builder.native_check(TABLE.items["Piece of Heart"], native) == PLAIN
    name = "Obj_Clawshot_Heart_Piece_TouchFetch"
    members = variant(HEART_PIECE, native, TOUCH_FETCH)
    assert pickup_builder.collection(members, name) == TOUCH_FETCH
    pouch = own_pouch(members, name)
    assert {key: pouch[key] for key in pickup_builder.TOUCH_FIELDS} == pickup_builder.TOUCH_FIELDS  # W67
    assert pouch["PouchActor"] == actor_packs.work_path(actor_packs.actor_member(HEART_PIECE))  # one grant, its own
    assert byml.same(pickup_builder.pouch_get_type(members, name), MEDIUM)  # its own get kept (point to confirm)
    assert components(members, name)["LiftableRef"] == "?" + LIFT  # fetchable: the arrow body's lift
    assert components(members, name)["ASRef"] == "?" + getitem.ANIMATION_SET  # animation_set = "body"
    with pytest.raises(PatchError, match=r"game's own actor serves the \(button, no fetch\) contract"):
        variant(HEART_PIECE, native, PLAIN)


ZORA, ZORA_VARIANT = "Obj_Armor_Zora", "Obj_Clawshot_Armor_Zora"
ZORA_ARMOR, GORON_ARMOR = (
    actor_packs.work_path(actor_packs.actor_member(a)) for a in ("Armor_Adult_Zora", "Armor_Adult_Goron")
)
GORON_POUCH = "Component/PouchContentParam/Obj_Armor_Goron.game__component__PouchContentParam.bgyml"


def zora_pack() -> dict[str, bytes]:
    """A synthetic Zora Tunic in the game's tunic shape (no game data): the synthetic shield renamed, its pouch member
    inheriting the Goron Tunic's, which names ``Armor_Adult_Goron`` over the auto-get chain, while its own names
    ``Armor_Adult_Zora`` (the shape printed from the 1.1.1 dump, W53/W56)."""
    members = {
        name.replace(SHIELD, ZORA): byml.write(
            renamed(renamed(byml.read(data), "Weapon_Shield_Hylian", "Armor_Adult_Zora"), SHIELD, ZORA)
        )
        for name, data in shield_pack().items()
    }
    members[GORON_POUCH] = byml.write(
        {"$parent": actor_packs.work_path(AUTO_PICK), "GetType": byml.U32(1746592023), "PouchActor": GORON_ARMOR}
    )
    param = actor_packs.actor_member(ZORA)
    pouch = actor_packs.reference(byml.read(members[param])["Components"]["PouchContentRef"])
    return edit(members, pouch, **{"$parent": actor_packs.work_path(GORON_POUCH)})


def test_the_zora_tunic_is_its_variant_at_the_heart_spots_and_the_games_own_at_a_rupee_spot():
    entry = TABLE.items["Zora Tunic"]  # W56
    assert entry.builder == TABLE.items["Goron Tunic"].builder == "native_equipment"
    assert {kind: TABLE.world_actor(entry, kind) for kind in FLOOR_KINDS} == {
        "BossHeart": ZORA_VARIANT,
        "Freestanding": ZORA_VARIANT,
        "Rupee": ZORA,
    }
    assert TABLE.lifted(ZORA_VARIANT) and not TABLE.lifted(ZORA)


def test_the_zora_tunic_variant_grants_the_zora_armor_though_its_chain_inherits_the_goron_tunics():
    native = zora_pack()
    zora_pouch = actor_packs.reference(components(native, ZORA)["PouchContentRef"])
    assert pickup_builder.native_check(TABLE.items["Zora Tunic"], native) == TOUCH_FETCH  # the game's own
    assert actor_packs.closure([native], ZORA).actors >= {
        actor_packs.reference(GORON_ARMOR),
        actor_packs.reference(ZORA_ARMOR),
    }
    file = pickup_builder.pickup_pack(ZORA, arrow=sarc.write(with_lift(arrow_members())), item_pack=sarc.write(native))
    members = sarc.read(file.data)
    assert pickup_builder.collection(members, ZORA_VARIANT) == PLAIN
    pouch = own_pouch(members, ZORA_VARIANT)
    assert pouch["PouchActor"] == ZORA_ARMOR and pouch["DefaultAutoGet"] is False  # explicit: the chain sets it
    packed = actor_packs.closure([members], ZORA_VARIANT)
    effective = actor_packs.resolve_node([members], songs.pouch_member(ZORA_VARIANT), builtin=tokens.POUCH_DEFAULT)
    assert tokens.pouch_grant(effective, packed.components) == effective["PouchActor"] == ZORA_ARMOR
    assert effective["DefaultAutoGet"] is False and byml.same(effective["GetType"], byml.U32(1746592023))
    assert packed.components["LiftableRef"] == ""
    # The inherited Goron member is copied unchanged with its provenance (the Zora pouch's $parent needs it); no member
    # makes the Goron armor the grant: it is named only there, overridden by both Zora members.
    assert members[GORON_POUCH] == native[GORON_POUCH] and file.copied[GORON_POUCH] == getitem.pack_path(ZORA)
    assert [name for name, data in members.items() if b"Armor_Adult_Goron" in data] == [GORON_POUCH]
    assert pickup_builder._overridden_grants([members], packed.components) == {
        zora_pouch: ZORA_ARMOR,
        GORON_POUCH: GORON_ARMOR,
    }
    # Without the Zora members' own PouchActor the Goron armor would be the grant: refused.
    pouch_member = zora_pouch
    with pytest.raises(PatchError, match="its pouch grants .*Armor_Adult_Goron.*, not Armor_Adult_Zora"):
        variant(ZORA, edit(native, pouch_member, PouchActor=None), PLAIN)


def test_a_native_pack_disagreeing_with_its_native_at_contract_is_refused_with_the_read_values():
    fetchable = edit(heart_piece_pack(), actor_packs.actor_member(HEART_PIECE), LiftableRef="?" + LIFT)
    with pytest.raises(PatchError) as refused:
        pickup_builder.native_check(TABLE.items["Piece of Heart"], fetchable)
    message = str(refused.value)
    for part in (HEART_PIECE, "(button, fetch)", repr("?" + LIFT), "['BossHeart', 'Freestanding']", str(PLAIN)):
        assert part in message, message
    with pytest.raises(PatchError, match="the game's own actor carries"):
        variant(HEART_PIECE, fetchable, TOUCH_FETCH)
    button = edit(shield_pack(), AUTO_PICK, DefaultAutoGet=None)
    with pytest.raises(PatchError, match=r"carries \(button, fetch\)"):
        pickup_builder.native_check(TABLE.items["Hylian Shield"], button)


@pytest.mark.parametrize("kind", FLOOR_KINDS)
def test_each_adapter_writes_a_native_items_actor_of_its_kind_lifting_only_a_variant(kind):
    for item in VARIANTS:
        entry = TABLE.items[item]
        if kind not in entry.kinds():
            continue
        shown = TABLE.world_actor(entry, kind)
        changes, trees = write_one(kind, shown)
        for path, transform in changes.items():
            before = trees[path]["Actors"]
            after = byml.read(transform(byml.write(trees[path])))["Actors"]
            index = next(i for i, actor in enumerate(after) if actor["Gyaml"] == shown)
            lift = [a - b for a, b in zip(after[index]["Translate"], before[index]["Translate"], strict=True)]
            expected = [0.0, 0.3, 0.0] if kind not in entry.native_at else [0.0, 0.0, 0.0]
            assert lift == pytest.approx(expected, abs=1e-4), (item, kind, lift)  # F32 positions
        other = entry.world_actor if kind not in entry.native_at else VARIANTS[item][1] + TOUCH_FETCH.suffix
        with pytest.raises(PatchError, match=f"at {kind}"):
            write_one(kind, other)


def test_variants_are_built_only_when_a_shuffled_kind_shows_them():
    hearts = ["Obj_Heart_Container", HEART_PIECE]
    equipment = ["Obj_Shield_Deku", SHIELD, "Obj_Rupee_Red", "Obj_Armor_Goron", "Obj_Armor_Zora"]  # + the red rupee
    assert pickup_builder.variants_for(("Chest", "Rupee")) == hearts
    assert pickup_builder.variants_for(("Chest", "Freestanding")) == equipment
    assert pickup_builder.variants_for(("BossHeart", "Rupee")) == [*hearts, *equipment]
    assert pickup_builder.variants_for(("Chest", "Token", "Gift")) == []
    assert pickup_builder.seed_contracts(hearts, ("Freestanding", "Rupee")) == dict.fromkeys(hearts, (TOUCH_FETCH,))
    assert pickup_builder.seed_contracts(equipment, ("Freestanding", "Rupee")) == dict.fromkeys(equipment, (PLAIN,))
    with pytest.raises(PatchError, match="no shuffled location type collects a world pickup"):
        pickup_builder.seed_contracts(hearts, ("Chest", "BossHeart"))  # the game's own actor there: nothing to build


def shield_romfs() -> dict[str, bytes]:
    """The single items' synthetic romfs with the synthetic Hylian Shield's pack and rows."""
    files = romfs_files()
    files[getitem.pack_path(SHIELD)] = sarc.write(shield_pack())
    tables = (
        (songs.ACTOR_INFO, token_actor_rows()),
        (songs.GAME_ACTOR_INFO, token_game_actor_rows()),
        (songs.POUCH_ACTOR_INFO, token_pouch_rows()),
    )
    for path, rows in tables:
        own = [row for row in rows if row["__RowId"] == SHIELD]
        files[path] = byml.write(by_id([*byml.read(files[path]), *own]))
    return files


def test_a_seed_builds_the_shield_variant_with_its_rows_the_same_bytes_twice(tmp_path, zsdic_pack):
    files = shield_romfs()
    write_romfs(tmp_path, zsdic_pack, files)
    contracts = pickup_builder.seed_contracts([SHIELD], ("Chest", "Freestanding", "Rupee"))
    assert contracts == {SHIELD: (PLAIN,)}

    def once():
        delivery = pickup_builder.build(tmp_path, [SHIELD], contracts=contracts)
        changed = {path: change(files[path]) for path, change in delivery.changes.items()}
        return {path: file.data for path, file in delivery.new_files.items()}, changed

    (packs, changed), again = once(), once()
    assert (packs, changed) == again
    assert set(packs) == {getitem.pack_path(SHIELD_VARIANT)}
    assert pickup_builder.collection(sarc.read(packs[getitem.pack_path(SHIELD_VARIANT)]), SHIELD_VARIANT) == PLAIN
    actor_row = next(r for r in byml.read(changed[pickup_builder.ACTOR_INFO]) if r["__RowId"] == SHIELD_VARIANT)
    pouch_row = next(r for r in byml.read(changed[pickup_builder.POUCH_ACTOR_INFO]) if r["__RowId"] == SHIELD_VARIANT)
    assert (actor_row["ActorName"], actor_row["ELinkUserName"]) == ("Weapon_Shield_Hylian", "Clawshot_Shield_Hylian")
    native = next(r for r in token_pouch_rows() if r["__RowId"] == SHIELD)
    assert pouch_row == {**native, "__RowId": SHIELD_VARIANT}  # the shield's own grant row, Large get
    for path in (pickup_builder.ACTOR_INFO, pickup_builder.POUCH_ACTOR_INFO):  # the game's own rows unchanged
        assert [r for r in byml.read(changed[path]) if r["__RowId"] == SHIELD] == [
            r for r in byml.read(files[path]) if r["__RowId"] == SHIELD
        ]


# ---------------------------------------------------------------------------------------------------------------
# Probe WP25 row V3 (BBender, 2026-12-08): every Arrow-body pickup names a GameParameterTable of its own, whatever
# its item, builder type or contract; without it the pickup inherited Obj_Item_Base's table, whose file is in no
# generated pack, and a pickup at a heart piece spot was missing after a save made beside it was loaded.

ITEM_BASE_PHYSICS = (
    "?GameParameter/GamePhysicsControllerParam/Obj_Item_Base.game__physics__GamePhysicsControllerParam.bgyml"
)
V3_TABLE = {  # the table probe WP25 V3 wrote and played (Obj_Clawshot_Item_AgonyStone)
    "Category": "GameParameterTableDefault",
    "Components": {"GamePhysicsControllerParam": ITEM_BASE_PHYSICS},
}
V3_TABLE_SIZE = 264  # its bytes: rounded 288 + 5128 + 48 for its one component = 5464 (rstb.GAME_PARAMETER_TABLE)
NATIVE_VARIANTS = {  # a native item's variant on the generated body: (its floor actor, its pack, a contract it takes)
    "shield": (SHIELD, shield_pack, PLAIN),
    "heart piece": (HEART_PIECE, heart_piece_pack, TOUCH_FETCH),
    "zora tunic": (ZORA, zora_pack, PLAIN),
}


def assert_own_table(pickup: str, members: dict[str, bytes]) -> None:
    table = f"GameParameter/GameParameterTable/{pickup}.engine__actor__GameParameterTable.bgyml"
    assert pickup_builder.table_member(pickup) == table
    assert byml.read(members[table]) == V3_TABLE and len(members[table]) == V3_TABLE_SIZE
    assert members[table] == byml.write(pickup_builder.PARAMETER_TABLE)  # the same bytes in every pack
    assert components(members, pickup)["GameParameterTableRef"] == "?" + table  # at the pickup's own level
    packed = actor_packs.closure([members], pickup)
    assert packed.components["GameParameterTableRef"] == "?" + table  # the effective one: not Obj_Item_Base's
    assert table in packed.members and actor_packs.reference(ITEM_BASE_PHYSICS) in packed.members
    assert not [ref for ref in packed.external if "GameParameterTable" in ref]  # no table outside the pack


@pytest.mark.parametrize("contract", CONTRACTS, ids=str)
@pytest.mark.parametrize("builder", list(BUILDER_TYPES))
def test_every_generated_pickup_names_its_own_parameter_table_whatever_the_item_and_contract(builder, contract):
    pickup, members = build(builder, contract)
    assert_own_table(pickup, members)


@pytest.mark.parametrize("name", list(NATIVE_VARIANTS))
def test_a_native_items_variant_on_the_generated_body_names_its_own_parameter_table(name):
    actor, pack, contract = NATIVE_VARIANTS[name]
    members = variant(actor, pack(), contract)
    assert_own_table(pickup_builder.pickup_name(actor, contract), members)


def test_an_arrow_without_the_item_bases_physics_controller_is_refused():
    arrow = {k: v for k, v in arrow_members().items() if k != actor_packs.reference(ITEM_BASE_PHYSICS)}
    with pytest.raises(PatchError, match="which the pickup's table names"):
        pickup_builder.pickup_pack(
            "Item_Boomerang", arrow=sarc.write(arrow), item_pack=sarc.write(single_pack("Item_Boomerang"))
        )


def test_each_pickups_own_table_gets_the_tables_size_entry_and_the_same_bytes_twice(tmp_path, zsdic_pack):
    files, dump = romfs_files(), tmp_path / "dump"
    contracts = pickup_builder.seed_contracts(ITEMS, ("Chest", *FLOOR_KINDS))
    write_romfs(dump, zsdic_pack, files)
    delivery = pickup_builder.build(dump, ITEMS, contracts=contracts)
    again = pickup_builder.build(dump, ITEMS, contracts=contracts)
    assert {p: f.data for p, f in delivery.new_files.items()} == {p: f.data for p, f in again.new_files.items()}
    sizes = rstb.ResourceSizeTable()  # an entry for every copied member, none for the new ones
    for file in delivery.new_files.values():
        for name in file.copied:
            sizes.set(name, 1000)
    dicts = write_romfs(dump, zsdic_pack, {**files, rstb.TABLE_PATH: rstb.write(sizes)})
    out = tmp_path / "out"
    write_files(Plan([], [], []), dump, out, new_files=delivery.new_files)
    table = rstb.read(dicts.decompress(rstb.TABLE_PATH, (out / "romfs" / rstb.TABLE_PATH).read_bytes()))
    pickups = [pickup_builder.pickup_name(item, contract) for item in ITEMS for contract in contracts[item]]
    assert len(pickups) == 4  # both items, plain and touch-fetch
    for pickup in pickups:
        members = sarc.read(delivery.new_files[getitem.pack_path(pickup)].data)
        assert_own_table(pickup, members)
        member = pickup_builder.table_member(pickup)
        assert table.get(member) == rstb.required_size(member, len(members[member]), 1) == 288 + 5128 + 48


# ---------------------------------------------------------------------------------------------------------------
# Probe WP27 row T3 (BBender, 2026-12-08): a touch pickup has a PickUpItem-shaped sender of its own whose Catch client
# holds the game rupee's check list (Auto_Item_Catch's, read from Obj_Rupee_Green's pack); it was taken at a rupee's
# distance with the full hold-up, where the arrow's own client (Item_Catch) reached about three times as far.

CATCH_PARENT = actor_packs.work_path(pickup_builder.CATCH)
LOOK_ONLY = "Work/Attention/ClientParam/LookOnly_High_Medium.game__attention__ClientParam.gyml"
TOUCH_CONTRACTS = [contract for contract in CONTRACTS if contract.collect == "touch"]
BUTTON_CONTRACTS = [contract for contract in CONTRACTS if contract.collect == "button"]


def assert_own_catch(pickup: str, members: dict[str, bytes]) -> None:
    """T3's two members, named for the pickup, and the ActorParam naming the own sender."""
    sender, client = pickup_builder.sender_member(pickup), pickup_builder.client_member(pickup)
    assert sender == f"Component/AttentionSenderParam/{pickup}.game__component__AttentionSenderParam.bgyml"
    assert client == f"Attention/ClientParam/{pickup}.game__attention__ClientParam.bgyml"
    assert byml.read(members[sender]) == {
        "$parent": actor_packs.work_path(pickup_builder.SENDER),  # PickUpItem: its shape kept (WP19 P3)
        "ClientList": [actor_packs.work_path(client), LOOK_ONLY],  # Item_Catch replaced, LookOnly kept
    }
    tree = byml.read(members[client])
    assert set(tree) == {"$parent", "CheckList"} and tree["$parent"] == CATCH_PARENT
    assert byml.same(tree["CheckList"], RUPEE_CHECKS)  # the rupee's five checks, types and fields as read
    assert components(members, pickup)["AttentionSenderRef"] == "?" + sender  # at the pickup's own level
    packed = actor_packs.closure([members], pickup)
    assert packed.components["AttentionSenderRef"] == "?" + sender
    assert {sender, client, pickup_builder.CATCH, actor_packs.reference(LOOK_ONLY)} <= set(packed.members)
    for member in (pickup_builder.SENDER, pickup_builder.CATCH):  # the arrow's own, still in the pack, unchanged
        assert members[member] == arrow_members()[member]


@pytest.mark.parametrize("contract", TOUCH_CONTRACTS, ids=str)
@pytest.mark.parametrize("builder", list(BUILDER_TYPES))
def test_every_touch_pickup_has_its_own_sender_with_the_rupees_catch_checks(builder, contract):
    pickup, members = build(builder, contract)
    assert_own_catch(pickup, members)


def test_a_heart_variant_at_a_rupee_spot_has_its_own_sender_with_the_rupees_catch_checks():
    members = variant(HEART_PIECE, heart_piece_pack(), TOUCH_FETCH)
    assert_own_catch("Obj_Clawshot_Heart_Piece_TouchFetch", members)


def test_the_own_client_is_the_same_bytes_for_every_touch_pickup():
    clients = set()
    for builder in BUILDER_TYPES:
        pickup, members = build(builder, TOUCH_FETCH)
        clients.add(members[pickup_builder.client_member(pickup)])
    assert len(clients) == 1  # it names no pickup: only the rupee's checks under Item_Catch


@pytest.mark.parametrize("contract", BUTTON_CONTRACTS, ids=str)
@pytest.mark.parametrize("builder", list(BUILDER_TYPES))
def test_a_button_pickup_keeps_the_arrows_sender_and_ignores_the_catch_donor(builder, contract):
    actor, item, arrow = BUILDER_TYPES[builder]
    given = {"arrow": sarc.write(with_lift(arrow())), "item_pack": sarc.write(item()), "contract": contract}
    with_donor = pickup_builder.pickup_pack(actor, catch_donor=CATCH, **given)
    assert with_donor.data == pickup_builder.pickup_pack(actor, **given).data
    pickup, members = pickup_builder.pickup_name(actor, contract), sarc.read(with_donor.data)
    assert not {pickup_builder.sender_member(pickup), pickup_builder.client_member(pickup)} & set(members)
    assert not [name for name in members if "ClientParam/" + pickup in name or "SenderParam/" + pickup in name]
    assert actor_packs.closure([members], pickup).components["AttentionSenderRef"] == "?" + pickup_builder.SENDER


# The button packs of the synthetic fixtures as the builder made them before the touch sender (WP27 T3) was added:
# sha256 of pickup_pack's bytes, computed by the code of probe WP27's source snapshot (outside the repository) on these
# inputs. A button pickup's pack is byte-identical before and after.
BUTTON_DIGESTS = {
    ("item", PLAIN): "191f10984d7ae4f40aa44f3d4d7bd2864ca404be25b8d57ea44a805162945c24",
    ("item", Contract("button", True)): "856f11f0bf6017af8d20e99ab634baf9b8ef15130e46a92ecc6d095898ca7c83",
    ("song", PLAIN): "db423f85f9a086235cb444332c8d622dc3b88854899e9a945afdecf9828cff55",
    ("song", Contract("button", True)): "c598f8d81813f664ceb680671bab996b97a11393bbb9085914e023bb41fa6cc5",
    ("ocarina", PLAIN): "aba504fba9cfe3836f9778b04f6dbfb6149e0899c4113574961ab3288bc82b33",
    ("ocarina", Contract("button", True)): "b569a34d75f96d2b3c2b29e9fe34ec1c36c83ea13b0b0dfacc7b20e54c61e128",
    ("equipment", PLAIN): "0355ffb5466cfb58899e2e8598c4671edbbda4685b3bbc0bb38a0e52d0280c45",
    ("equipment", Contract("button", True)): "d17a1dc0e3bdadd13f7fd499ca284a6bbf1ebbe7abdcaeabbe711638e4c64c2a",
    ("native_get", PLAIN): "f14774729459ace2440a7ea3518f4c751a2721c0b6ec149ae2fc9e618b587762",
    ("native_get", Contract("button", True)): "7e11bd81a1d74f55376ba587997e7aa294d0b527934241d431f313af4f5435eb",
    ("custom", PLAIN): "2b63a73df1dd71fb921b9b451475ea140ec748f941f1ffcd30922037efc6713d",
    ("custom", Contract("button", True)): "63e9b77221acfd94bd36a154b0c4d7b0c13509f57ab62383670f4fae0f6d19fb",
    ("custom per location", PLAIN): "ae1b5103e75450266ce7adb95c58a28372db322eca5980c7757730927ab6ebdd",
    (
        "custom per location",
        Contract("button", True),
    ): "cb925c5c634a0611be4e87b5e5547c1948eaba5701667828f4d72c5681f5984a",
}


@pytest.mark.parametrize(("builder", "contract"), list(BUTTON_DIGESTS), ids=str)
def test_a_button_pickups_pack_is_byte_identical_to_the_builders_before_the_touch_sender(builder, contract):
    actor, item, arrow = BUILDER_TYPES[builder]
    file = pickup_builder.pickup_pack(
        actor, arrow=sarc.write(with_lift(arrow())), item_pack=sarc.write(item()), contract=contract, catch_donor=CATCH
    )
    assert hashlib.sha256(file.data).hexdigest() == BUTTON_DIGESTS[builder, contract]


def test_a_touch_pickup_without_the_catch_donor_is_refused():
    actor, item, arrow = BUILDER_TYPES["item"]
    with pytest.raises(PatchError, match="a touch pickup needs Obj_Rupee_Green's pack"):
        pickup_builder.pickup_pack(actor, arrow=sarc.write(arrow()), item_pack=sarc.write(item()), contract=TOUCH_FETCH)


def touch_with(*, arrow: dict[str, bytes] | None = None, donor: dict[str, bytes] | None = None) -> None:
    actor, item, _ = BUILDER_TYPES["item"]
    pickup_builder.pickup_pack(
        actor,
        arrow=sarc.write(arrow_members() if arrow is None else arrow),
        item_pack=sarc.write(item()),
        contract=TOUCH_FETCH,
        catch_donor=sarc.write(catch_pack() if donor is None else donor),
    )


def edited(members: dict[str, bytes], name: str, **fields) -> dict[str, bytes]:
    tree = byml.read(members[name])
    for key, value in fields.items():
        if value is None:
            tree.pop(key)
        else:
            tree[key] = value
    return {**members, name: byml.write(tree)}


@pytest.mark.parametrize(
    ("donor", "message"),
    [
        ({}, "has no Attention/ClientParam/Auto_Item_Catch"),
        (edited(catch_pack(), pickup_builder.CATCH_DONOR_CLIENT, CheckList=RUPEE_CHECKS[:4]), "'s checks are"),
        (edited(catch_pack(), pickup_builder.CATCH_DONOR_CLIENT, CheckList=RUPEE_CHECKS[::-1]), "'s checks are"),
        (edited(catch_pack(), pickup_builder.CATCH_DONOR_CLIENT, **{"$parent": CATCH_PARENT}), "not a CheckList of"),
        (edited(catch_pack(), pickup_builder.CATCH_DONOR_CLIENT, ClientName="Talk"), r"differ in \['ClientName'\]"),
    ],
    ids=["no client", "four checks", "other order", "inherits", "other client name"],
)
def test_a_catch_donor_without_the_rupees_five_checks_is_refused(donor, message):
    with pytest.raises(PatchError, match=message):
        touch_with(donor=donor)


def test_an_arrow_without_the_pickup_sender_and_catch_client_is_refused():
    arrow = arrow_members()
    param = actor_packs.actor_member(songs.PICKUP_DONOR)
    with pytest.raises(PatchError, match="its AttentionSenderRef is None"):
        touch_with(arrow={**arrow, param: byml.write(edit_components(arrow[param], AttentionSenderRef=None))})
    for member in (pickup_builder.SENDER, pickup_builder.CATCH):
        with pytest.raises(PatchError, match=f"the pack has no {member}"):
            touch_with(arrow={k: v for k, v in arrow.items() if k != member})
    with pytest.raises(PatchError, match="naming Attention/ClientParam/Item_Catch.* once"):
        touch_with(arrow=edited(arrow, pickup_builder.SENDER, ClientList=[LOOK_ONLY]))
    with pytest.raises(PatchError, match="naming Attention/ClientParam/Item_Catch.* once"):
        touch_with(arrow=edited(arrow, pickup_builder.SENDER, IsLookAtTarget=True))
    with pytest.raises(PatchError, match="inherits"):
        touch_with(arrow=edited(arrow, pickup_builder.CATCH, **{"$parent": LOOK_ONLY}))


def edit_components(data: bytes, **fields) -> dict:
    tree = byml.read(data)
    for key, value in fields.items():
        if value is None:
            tree["Components"].pop(key)
        else:
            tree["Components"][key] = value
    return tree


def test_touch_packs_get_the_attention_size_entries_and_the_same_bytes_twice(tmp_path, zsdic_pack):
    files, dump = romfs_files(), tmp_path / "dump"
    contracts = pickup_builder.seed_contracts(ITEMS, ("Chest", *FLOOR_KINDS))
    write_romfs(dump, zsdic_pack, files)
    assert getitem.pack_path(pickup_builder.CATCH_DONOR) in pickup_builder.native_inputs(ITEMS, touch=True)
    assert getitem.pack_path(pickup_builder.CATCH_DONOR) not in pickup_builder.native_inputs(ITEMS)
    delivery = pickup_builder.build(dump, ITEMS, contracts=contracts)
    again = pickup_builder.build(dump, ITEMS, contracts=contracts)
    assert {p: f.data for p, f in delivery.new_files.items()} == {p: f.data for p, f in again.new_files.items()}
    sizes = rstb.ResourceSizeTable()  # an entry for every copied member, none for the new ones
    for file in delivery.new_files.values():
        for name in file.copied:
            sizes.set(name, 1000)
    dicts = write_romfs(dump, zsdic_pack, {**files, rstb.TABLE_PATH: rstb.write(sizes)})
    out = tmp_path / "out"
    write_files(Plan([], [], []), dump, out, new_files=delivery.new_files)
    table = rstb.read(dicts.decompress(rstb.TABLE_PATH, (out / "romfs" / rstb.TABLE_PATH).read_bytes()))
    for item in ITEMS:
        touch, plain = pickup_builder.pickup_name(item, TOUCH_FETCH), pickup_builder.pickup_name(item)
        members = sarc.read(delivery.new_files[getitem.pack_path(touch)].data)
        assert_own_catch(touch, members)
        client, sender = pickup_builder.client_member(touch), pickup_builder.sender_member(touch)
        rounded = [(len(members[m]) + 31) // 32 * 32 for m in (client, sender)]
        assert table.get(client) == rounded[0] + 5152 + 3088 * 5  # the rupee's five checks
        assert table.get(sender) == rounded[1] + 5120 + 8 * 2  # its own client and LookOnly
        button = sarc.read(delivery.new_files[getitem.pack_path(plain)].data)
        assert table.get(pickup_builder.client_member(plain)) is None and pickup_builder.SENDER in button
    # A seed shuffling no touch location type reads no catch donor: its romfs may lack it.
    write_romfs(tmp_path / "bare", zsdic_pack, {k: v for k, v in files.items() if "Obj_Rupee_Green" not in k})
    assert pickup_builder.build(
        tmp_path / "bare", ITEMS, contracts=pickup_builder.seed_contracts(ITEMS, ("BossHeart",))
    )
    with pytest.raises(PatchError, match="the dump has no Pack/Actor/Obj_Rupee_Green.pack.zs"):
        pickup_builder.build(tmp_path / "bare", ITEMS, contracts=contracts)


@pytest.mark.dump
def test_dump_touch_pickup_holds_the_rupees_catch_checks_under_its_own_sender(romfs):
    """Built from the dump as probe WP27 T3 wrote it: the dump's Obj_Rupee_Green Auto_Item_Catch checks under
    Item_Catch, the own client and LookOnly_High_Medium under PickUpItem; a button pickup keeps the arrow's sender."""
    actor = "Item_Arrow_Light"
    contracts = {actor: (PLAIN, TOUCH_FETCH)}
    delivery = pickup_builder.build(romfs, [actor], contracts=contracts, with_static=False)
    dicts = zsdic.Dictionaries.from_romfs(romfs)
    rupee = getitem.pack_path(pickup_builder.CATCH_DONOR)
    auto = byml.read(
        sarc.read(dicts.decompress(rupee, (romfs / rupee).read_bytes()))[pickup_builder.CATCH_DONOR_CLIENT]
    )
    touch = pickup_builder.pickup_name(actor, TOUCH_FETCH)
    members = sarc.read(delivery.new_files[getitem.pack_path(touch)].data)
    sender, client = pickup_builder.sender_member(touch), pickup_builder.client_member(touch)
    assert byml.read(members[client]) == {"$parent": CATCH_PARENT, "CheckList": auto["CheckList"]}
    assert byml.same(byml.read(members[client])["CheckList"], auto["CheckList"])
    assert byml.read(members[sender]) == {
        "$parent": actor_packs.work_path(pickup_builder.SENDER),
        "ClientList": [actor_packs.work_path(client), LOOK_ONLY],
    }
    assert actor_packs.closure([members], touch).components["AttentionSenderRef"] == "?" + sender
    plain = pickup_builder.pickup_name(actor)
    button = sarc.read(delivery.new_files[getitem.pack_path(plain)].data)
    assert actor_packs.closure([button], plain).components["AttentionSenderRef"] == "?" + pickup_builder.SENDER
    assert not [
        name
        for name in button
        if name.startswith(("Attention/ClientParam/Obj_", "Component/AttentionSender")) and plain in name
    ]


def test_the_app_working_set_holds_the_catch_donor():
    from types import SimpleNamespace

    from clawshot.pack.source import resource_spec, working_files

    wanted = working_files(SimpleNamespace(files=[]), resource_spec())
    inputs = pickup_builder.native_inputs(pickup_builder.generated_actors(), touch=True)
    assert getitem.pack_path(pickup_builder.CATCH_DONOR) in inputs
    assert set(inputs) <= wanted, sorted(set(inputs) - wanted)


@pytest.mark.parametrize("case", [*(name for name in BUILDER_TYPES if not name.startswith("custom")), *PHASE_THREE])
@pytest.mark.parametrize("contract", TABLE.pickup_contracts())
def test_the_app_working_set_covers_new_pickup_member_inputs(case, contract, tmp_path):
    from types import SimpleNamespace

    from clawshot.pack.source import record_source_names, resource_spec, working_files
    from clawshot.patch.write import _CrcOwners

    if case in BUILDER_TYPES:
        actor, item, arrow = BUILDER_TYPES[case]
        native, donor = item(), arrow()
    else:
        actor, donor = case, arrow_members()
        native = (
            bundle_pack(actor)
            if pickup_builder.entry(actor).grant == "bundle"
            else renamed_pack(hammer_pack(), "Item_Hammer", actor)
        )
    file = pickup_builder.pickup_pack(
        actor, arrow=sarc.write(with_lift(donor)), item_pack=sarc.write(native), contract=contract, catch_donor=CATCH
    )
    # Size ownership is also an input dependency, even when the builder never reads its bytes.
    source = SimpleNamespace(files=[MODEL + ".zs"])
    wanted = working_files(source, resource_spec())
    new_members = set(sarc.read(file.data)) - set(file.copied)
    required = {rstb.TABLE_PATH, "Pack/ZsDic.pack.zs", *file.copied.values()}
    cache = tmp_path / "names"
    record_source_names(source, cache)
    owners = _CrcOwners(cache)
    for member in new_members:
        for path in source.files:
            if rstb.path_hash(path) == rstb.path_hash(member):
                assert rstb.resource_path(path) in owners.others(member), (member, path)
    assert required <= wanted, (case, contract, sorted(required - wanted))
