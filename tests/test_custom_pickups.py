"""Phase 2 of world-pickups (plan task 11): "Nothing" and another player's item as world pickups (spec 2.8, W15), on
synthetic packs and rows built in code (hard rule 1), plus one dump test.

The custom items (``patch.custom_items``) are actors a seed makes from Zelda's Letter: ``Item_Clawshot_Nothing`` and
one ``Item_Clawshot_AP_NNN`` per location holding another player's item. Their world pickups stand on the shared
builder (``[builders.custom]``): the letter model, the custom actor's own name (so its text), its own registry row
(``PouchSpecialDeal = NotPushToPouch``: nothing reaches the inventory)."""

import tomllib

import pytest
from test_pickup_builder import arrow_members, build_pack, by_id, edit, rows_by_id
from test_pickup_builder_p2 import actor_info, item_pack, item_rows
from test_tokens import pouch_rows

from clawshot.formats import byml, sarc
from clawshot.patch import actor_packs, custom_items, getitem, pickup_builder, pickup_table, songs, tokens
from clawshot.patch.plan import PatchError

LETTER = custom_items.DONOR
NOTHING = custom_items.NOTHING
AP = custom_items.FOREIGN.format(index=7)
ON_HAND = "?AS/Item_OnHand.root.asb"  # the letter's animation set in the dump; the arrow body's is Item_Common
EVIDENCE = "a played row (synthetic evidence for a test)"


def table_data(**admitted: dict) -> dict:
    """The project's table with the custom entries admitted as given (``Nothing={...}``, ``Archipelago={...}``)."""
    data = tomllib.loads(pickup_table.TABLE_TOML.read_text(encoding="utf-8"))
    for key, name in (("Nothing", custom_items.NOTHING_ITEM), ("Archipelago", custom_items.FOREIGN_ITEM)):
        if key in admitted:
            data["items"][name]["admitted"] = {kind: EVIDENCE for kind in admitted[key]}
    return data


def letter_pack() -> dict[str, bytes]:
    """A synthetic Zelda's Letter: the synthetic item pack with the in-hand animation set and no named grant."""
    members = edit(item_pack(LETTER), actor_packs.actor_member(LETTER), ASRef=ON_HAND)
    pouch = actor_packs.reference(byml.read(members[actor_packs.actor_member(LETTER)])["Components"]["PouchContentRef"])
    return edit(members, pouch, PouchActor=None)  # as in the dump: the letter's pouch names no grant


def custom_pack(actor: str) -> dict[str, bytes]:
    return sarc.read(custom_items.build_pack(sarc.write(letter_pack()), actor).data)


# ---------------------------------------------------------------------------------------------------------------
# The table entries


def test_the_custom_items_have_entries_admitted_where_played():
    table = pickup_table.table()
    nothing, foreign = table.items[custom_items.NOTHING_ITEM], table.items[custom_items.FOREIGN_ITEM]
    assert (nothing.actor, nothing.world_actor) == (NOTHING, "Obj_Clawshot_Nothing")
    assert (foreign.actor, foreign.world_actor) == ("Item_Clawshot_AP", "Obj_Clawshot_AP")
    for entry in (nothing, foreign):
        assert (entry.grant, entry.representation, entry.builder) == ("foreign", "generated", "custom")
    assert not nothing.per_location and foreign.per_location
    for kind in ("Freestanding", "Rupee", "BossHeart"):
        assert "foreign" in table.location_types[kind].provides
    for entry in (nothing, foreign):  # spec 6.6: the rows of WP14 and WP18
        assert entry.kinds() == ("BossHeart", "Freestanding", "Rupee", "Gift")
    assert not {NOTHING, "Item_Clawshot_AP"} & set(pickup_builder.items_for(tuple(table.location_types)))


def test_another_players_item_is_one_entry_with_an_actor_per_location():
    table = pickup_table.parse(table_data(Archipelago=("Freestanding",)), source="<test>")
    entry = table.items[custom_items.FOREIGN_ITEM]
    assert table.by_actor(AP) is entry and table.by_actor("Item_Clawshot_AP") is entry
    assert pickup_table.generated_name(AP) == "Obj_Clawshot_AP_007"
    assert table.require_actor("Obj_Clawshot_AP_007", "Freestanding") is entry
    assert table.lifted("Obj_Clawshot_AP_007") and table.lifted("Obj_Clawshot_Nothing")
    assert not table.lifted("Obj_Heart_Piece")
    for stray in ("Item_Clawshot_AP_07", "Item_Clawshot_AP_0007", "Item_Clawshot_AP_abc", "Item_Clawshot_APX"):
        with pytest.raises(PatchError, match="expected one table item"):
            table.by_actor(stray)
    with pytest.raises(PatchError, match="no evidence"):
        table.require_actor("Obj_Clawshot_AP_007", "Rupee")
    with pytest.raises(PatchError, match="no table item has this world actor"):
        table.require_actor("Obj_Clawshot_AP_07", "Freestanding")


def test_the_table_refuses_a_custom_entry_of_another_shape_and_a_foreign_grant_elsewhere():
    data = table_data()
    data["items"][custom_items.NOTHING_ITEM]["grant"] = "single"
    with pytest.raises(PatchError, match="a custom item is actor 'Item_Clawshot_Nothing', grant 'foreign'"):
        pickup_table.parse(data, source="<test>")
    data = table_data()
    data["items"]["Boomerang"]["grant"] = "foreign"
    with pytest.raises(PatchError, match="only the custom items"):
        pickup_table.parse(data, source="<test>")


# ---------------------------------------------------------------------------------------------------------------
# 2.8: the pickup shows the letter, carries the custom actor's name (its text) and grants nothing


@pytest.mark.parametrize(("actor", "pickup"), [(NOTHING, "Obj_Clawshot_Nothing"), (AP, "Obj_Clawshot_AP_007")])
def test_a_custom_item_gets_a_pickup_with_the_letter_model_and_its_own_name(actor, pickup):
    assert pickup_builder.pickup_name(actor) == pickup
    members, copied = build_pack(actor, custom_pack(actor))
    components = actor_packs.closure([members], pickup).components
    assert tokens.canonical(components) == actor  # the text key: "You found Nothing." / the player and item
    letter = actor_packs.closure([letter_pack()], LETTER).components
    assert components["ModelInfoRef"] == letter["ModelInfoRef"]
    assert components["AnimationRef"] == letter["AnimationRef"]
    assert components["ASRef"] == "?" + getitem.ANIMATION_SET  # the arrow body's set, not the letter's in-hand one
    own = byml.read(members[songs.pouch_member(pickup)])
    assert own["PouchActor"] == actor_packs.work_path(actor_packs.actor_member(actor))
    assert actor_packs.closure([members], pickup).actors == {actor_packs.actor_member(actor)}
    assert actor_packs.reference(letter["ModelInfoRef"]) in copied
    assert pickup_builder.glow_user(actor) == pickup.removeprefix("Obj_")


def test_the_differing_animation_set_is_a_declared_option():
    table = pickup_table.table()
    custom, item = table.builders["custom"], table.builders["item"]
    assert (custom.animation, custom.animation_set, item.animation_set) == ("native", "body", "same")
    fields = ("pack", "heaps", "pouch_get_type", "large_get", "glow", "receipt", "identity", "model_variation")
    assert all(getattr(custom, field) == getattr(item, field) for field in fields)
    # An item of [builders.item] with another set is still refused (phase 1's rule, unchanged).
    other = edit(item_pack("Item_Arrow_Ice"), actor_packs.actor_member("Item_Arrow_Ice"), ASRef=ON_HAND)
    with pytest.raises(PatchError, match="animation set"):
        build_pack("Item_Arrow_Ice", other)


def test_the_pickups_registry_row_is_the_custom_items_so_nothing_reaches_the_inventory():
    members = custom_pack(AP)
    built, _ = build_pack(AP, members)
    letter_actor, letter_pouch = item_rows(LETTER)
    rows = custom_items.add_rows(
        byml.write(by_id([*pouch_rows(), letter_pouch])), table=custom_items.POUCH_ACTOR_INFO, actors=[AP]
    )
    out = rows_by_id(pickup_builder.patch_pouch_actor_info(rows, [AP], packs={AP: built}))
    pickup = pickup_builder.pickup_name(AP)
    assert byml.same(out[pickup], {**custom_items.POUCH_ROW, "__RowId": pickup})
    assert out[pickup]["PouchSpecialDeal"] == "NotPushToPouch"
    rows = custom_items.add_rows(byml.write(actor_info(letter_actor)), table=custom_items.ACTOR_INFO, actors=[AP])
    out = rows_by_id(pickup_builder.patch_actor_info(rows, [AP], packs={AP: built}))
    assert out[pickup]["ActorName"] == AP
    for field in getitem.MODEL_FIELDS:  # the letter's model
        assert byml.same(out[pickup][field], letter_actor[field])


def test_arrow_fixture_keeps_the_common_animation_set():
    param = byml.read(arrow_members()[actor_packs.actor_member(songs.PICKUP_DONOR)])
    assert param["Components"]["ASRef"] == "?" + getitem.ANIMATION_SET != ON_HAND


# ---------------------------------------------------------------------------------------------------------------
# From the dump


@pytest.mark.dump
def test_dump_the_custom_pickups_build_on_the_seeds_custom_actors(romfs):
    from clawshot.formats import zsdic

    foreign = {"B": custom_items.Foreign("Kareem", "Morph Ball")}
    custom = custom_items.changes(romfs, nothing_locations=["A"], foreign=foreign)
    actors = sorted(set(custom.actors.values()))
    assert actors == ["Item_Clawshot_AP_000", NOTHING]
    packs = {actor: custom.new_files[custom_items.PACK.format(actor=actor)].data for actor in actors}
    delivery = pickup_builder.build(romfs, actors, item_packs=packs)
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    pickups = {actor: pickup_builder.pickup_name(actor) for actor in actors}
    assert set(delivery.new_files) == {getitem.pack_path(pickup) for pickup in pickups.values()}
    rows = {}
    for path in custom_items.TABLES:  # the seed's order: the custom actors' rows first, then their pickups'
        data = dictionaries.decompress(path, (romfs / path).read_bytes())
        rows[path] = rows_by_id(delivery.changes[path](custom.changes[path](data)))
    report = []
    for actor, pickup in pickups.items():
        file = delivery.new_files[getitem.pack_path(pickup)]
        # Every copied member names a pack of the dump (the letter's, the arrow's), never the seed's own actor.
        assert {str(source) for source in file.copied.values() if isinstance(source, str)} <= {
            getitem.pack_path(LETTER),
            getitem.pack_path(songs.PICKUP_DONOR),
        }
        members = sarc.read(file.data)
        closure = actor_packs.closure([members], pickup)
        assert tokens.canonical(closure.components) == actor
        assert rows[custom_items.ACTOR_INFO][pickup]["ActorName"] == actor
        assert rows[custom_items.ACTOR_INFO][pickup]["FmdbName"] == rows[custom_items.ACTOR_INFO][LETTER]["FmdbName"]
        assert byml.same(rows[custom_items.POUCH_ACTOR_INFO][pickup], {**custom_items.POUCH_ROW, "__RowId": pickup})
        report.append((actor, pickup, closure.components.get("ASRef"), len(members)))
    print("custom pickups (actor, pickup, animation set, members):", report)


def test_the_custom_items_ask_the_dump_for_no_pack_of_their_own():
    """Their actors are the seed's own: the files a seed needs from the dump name none (pack.source)."""
    actors = pickup_builder.generated_actors()
    assert not [actor for actor in actors if actor.startswith("Item_Clawshot_")]
    assert not [path for path in pickup_builder.native_inputs(actors) if "Item_Clawshot_" in path]
    assert getitem.pack_path("Item_Boomerang") in pickup_builder.native_inputs(actors)
