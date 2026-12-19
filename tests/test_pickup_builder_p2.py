"""Phase 2 of world-pickups (plan task 10): fixed equipment and single items on the shared builder, on synthetic packs
and rows built in code (hard rule 1), plus one dump test that every phase 2 pickup builds.

What phase 2 adds to the builder, each a declared option of ``[builders.<name>]``:

- ``identity = "canonical"``: an item whose ActorName is another actor's (Iron Boots: ``Armor_Adult_HeavyBoot``) keeps
  that name and grants that actor, as the native item and the Skulltula donors do (``tokens.pouch_grant``);
- ``large_get = false`` with ``pouch_get_type = "explicit"``: an item whose native get is not Large (the spells' and
  Double Defense's ``Heart``) keeps its own get;
- ``model_variation = "native"``: the item's model variation fields reach the pickup's rows (Farore's Wind and
  Nayru's Love are Din's Fire's model with another variation frame);
- a member the item shows that the arrow body's pack already holds with the same bytes is the body's copy (the
  magic arrows show the body's own AnimationParam)."""

import pytest
from test_pickup_builder import arrow_members, build_pack, by_id, edit, renamed, rows_by_id
from test_songs import actor_info as song_actor_info
from test_tokens import actor_rows as token_actor_rows
from test_tokens import boomerang_pack, pouch_rows

from clawshot.formats import byml
from clawshot.formats.byml import F32, U32
from clawshot.patch import actor_packs, getitem, pickup_builder, pickup_table, songs, tokens
from clawshot.patch.plan import PatchError
from clawshot.save import murmur3_32

TABLE = pickup_table.table()
HEART = U32(murmur3_32(b"Heart"))
LARGE = U32(murmur3_32(b"Large"))
BOOTS, BOOTS_NAME = "Item_HeavyBoot", "Armor_Adult_HeavyBoot"
DIN, FARORE = "Item_DinFire", "Item_FaroreWind"
ICE = "Item_Arrow_Ice"
ARROW_PARAM = actor_packs.actor_member(songs.PICKUP_DONOR)

GENERATED = {
    "Iron Boots": ("Item_HeavyBoot", "equipment", "equipment"),
    "Hover Boots": ("Item_HoverBoot", "equipment", "equipment"),
    "Mirror Shield": ("Item_Shield_Mirror", "equipment", "equipment"),
    "Kokiri Sword": ("Item_Sword_Kokiri", "equipment", "equipment"),
    "Biggoron Sword": ("Item_Sword_Biggoron", "equipment", "equipment"),
    "Lens of Truth": ("Item_GlassTruth", "equipment", "equipment"),
    "Stone of Agony": ("Item_AgonyStone", "equipment", "item"),
    "Dins Fire": ("Item_DinFire", "single", "native_get"),
    "Farores Wind": ("Item_FaroreWind", "single", "native_get"),
    "Nayrus Love": ("Item_NayruLove", "single", "native_get"),
    "Double Defense": ("Item_FairyBless_DefenseDouble", "single", "native_get"),
    "Ice Arrows": ("Item_Arrow_Ice", "single", "item"),
    "Light Arrows": ("Item_Arrow_Light", "single", "item"),
}
NATIVE = {"Goron Tunic": "Obj_Armor_Goron", "Zora Tunic": "Obj_Armor_Zora"}


def item_pack(actor: str) -> dict[str, bytes]:
    """A synthetic item pack: the synthetic Boomerang's with every name changed (no game data)."""
    short = actor.removeprefix("Item_")
    return {
        name.replace("Boomerang", short): byml.write(renamed(byml.read(data), "Boomerang", short))
        for name, data in boomerang_pack().items()
    }


def refs(members: dict[str, bytes], actor: str) -> dict[str, str]:
    components = byml.read(members[actor_packs.actor_member(actor)])["Components"]
    return {key: actor_packs.reference(value) for key, value in components.items() if isinstance(value, str)}


def boots_pack(*, pouch_actor: str | None = None) -> dict[str, bytes]:
    """The boots' shape: the ActorName is the equipment actor's and the pouch names no grant (or ``pouch_actor``)."""
    members = item_pack(BOOTS)
    name = f"?ActorSystem/ActorName/{BOOTS_NAME}.engine__actor__ActorName.bgyml"
    members = edit(members, actor_packs.actor_member(BOOTS), ActorNameRef=name)
    return edit(members, refs(members, BOOTS)["PouchContentRef"], PouchActor=pouch_actor)


def item_rows(actor: str, **actor_fields) -> tuple[dict, dict]:
    short = actor.removeprefix("Item_")
    actor_row = next(row for row in token_actor_rows() if row["__RowId"] == "Item_Boomerang")
    pouch_row = next(row for row in pouch_rows() if row["__RowId"] == "Item_Boomerang")
    return {**renamed(actor_row, "Boomerang", short), **actor_fields}, renamed(pouch_row, "Boomerang", short)


def actor_info(*rows: dict) -> list[dict]:
    return by_id([*song_actor_info(), *rows])


# ---------------------------------------------------------------------------------------------------------------
# A10.1: the table entries


def test_every_phase_two_item_has_a_table_entry_admitted_at_the_three_floor_kinds():
    for item, (actor, grant, builder) in GENERATED.items():
        entry = TABLE.items[item]
        assert (entry.actor, entry.grant, entry.representation, entry.builder) == (actor, grant, "generated", builder)
        assert entry.world_actor == "Obj_Clawshot_" + actor
        assert entry.kinds() == ("BossHeart", "Freestanding", "Rupee"), item  # runs WP13, WP17, WP18
    for item, actor in NATIVE.items():  # W6: the game's own floor actors, as the Deku and Hylian Shield
        entry = TABLE.items[item]
        assert (entry.actor, entry.world_actor, entry.grant, entry.representation) == (
            actor,
            actor,
            "equipment",
            "native",
        )
        assert entry.kinds() == ("BossHeart", "Freestanding", "Rupee")
    generated = {actor for actor, _, _ in GENERATED.values()}
    for kind in ("Rupee", "Freestanding", "BossHeart"):
        assert generated <= set(pickup_builder.items_for((kind,)))


def test_the_phase_two_builders_differ_from_the_item_builder_only_in_their_declared_options():
    base, equipment, native_get = (TABLE.builders[name] for name in ("item", "equipment", "native_get"))
    fields = ("animation", "pack", "heaps", "glow", "receipt", "pouch_row_dropped")
    for other in (equipment, native_get):
        assert all(getattr(other, field) == getattr(base, field) for field in fields)
    assert (base.identity, base.model_variation, base.large_get, base.pouch_get_type) == (
        "own",
        "none",
        True,
        "explicit",
    )
    assert (equipment.identity, equipment.model_variation, equipment.large_get) == ("canonical", "native", True)
    assert (native_get.identity, native_get.model_variation, native_get.large_get, native_get.pouch_get_type) == (
        "own",
        "native",
        False,
        "explicit",
    )
    for name in ("song", "ocarina"):  # phase 1 pickups: unchanged
        assert (TABLE.builders[name].identity, TABLE.builders[name].model_variation) == ("own", "none")


def test_fire_arrows_have_no_entry_because_no_seed_can_place_them():
    # "Fire Arrows" is a logic item (LH Sun's vanilla reward, an NPC row that is not shuffled) with no actor in
    # data/item_actors.toml: nothing places it, so it gets no pickup until a shuffle moves it (plans/world-pickups.md).
    from clawshot.patch import items as item_actors

    assert "Fire Arrows" not in item_actors.load().actors
    assert "Fire Arrows" not in TABLE.items


# ---------------------------------------------------------------------------------------------------------------
# identity = "canonical" (spec 2.5, P2 part: an equipment item keeps its target)


@pytest.mark.parametrize("pouch_actor", [None, actor_packs.work_path(actor_packs.actor_member(BOOTS_NAME))])
def test_an_item_named_for_its_equipment_keeps_that_name_and_grants_that_actor(pouch_actor):
    members, _ = build_pack(BOOTS, boots_pack(pouch_actor=pouch_actor))
    pickup = pickup_builder.pickup_name(BOOTS)
    assert pickup == "Obj_Clawshot_Item_HeavyBoot"
    components = actor_packs.closure([members], pickup).components
    assert tokens.canonical(components) == BOOTS_NAME  # the name the get text and IsGet are keyed by
    own = byml.read(members[songs.pouch_member(pickup)])
    grant = actor_packs.work_path(actor_packs.actor_member(BOOTS_NAME))
    assert own["PouchActor"] == grant and byml.same(own["GetType"], LARGE)
    resolved = actor_packs.resolve_node([members], songs.pouch_member(pickup), builtin=tokens.POUCH_DEFAULT)
    assert tokens.pouch_grant(resolved, components) == grant
    assert actor_packs.closure([members], pickup).actors == {actor_packs.actor_member(BOOTS_NAME)}


def test_the_equipment_items_rows_keep_its_name_and_its_equipment_target():
    members, _ = build_pack(BOOTS, boots_pack())
    actor_row, pouch_row = item_rows(BOOTS, ActorName=BOOTS_NAME)
    target = actor_packs.work_path(actor_packs.actor_member(BOOTS_NAME))
    pouch_row["AdultEquipment"] = target
    pickup = pickup_builder.pickup_name(BOOTS)
    out = rows_by_id(
        pickup_builder.patch_actor_info(byml.write(actor_info(actor_row)), [BOOTS], packs={BOOTS: members})
    )
    assert out[pickup]["ActorName"] == BOOTS_NAME
    rows = by_id([*pouch_rows(), pouch_row])
    out = rows_by_id(pickup_builder.patch_pouch_actor_info(byml.write(rows), [BOOTS], packs={BOOTS: members}))
    assert byml.same(out[pickup], {**pouch_row, "__RowId": pickup})  # AdultEquipment and every amount the native row's
    assert out[pickup]["AdultEquipment"] == target
    assert byml.write(out[BOOTS]) == byml.write(pouch_row)


def test_identity_is_declared_and_checked_both_ways():
    own_name = f"?ActorSystem/ActorName/{BOOTS}.engine__actor__ActorName.bgyml"
    with pytest.raises(PatchError, match="identity"):  # declared canonical, but the item is named for itself
        build_pack(BOOTS, edit(boots_pack(), actor_packs.actor_member(BOOTS), ActorNameRef=own_name))
    other = actor_packs.work_path(actor_packs.actor_member("Armor_Adult_HoverBoot"))
    with pytest.raises(PatchError, match="grants"):  # a pouch naming a third actor
        build_pack(BOOTS, boots_pack(pouch_actor=other))
    foreign = f"?ActorSystem/ActorName/{BOOTS_NAME}.engine__actor__ActorName.bgyml"
    with pytest.raises(PatchError, match="not its own"):  # identity own: unchanged refusal
        build_pack(DIN, edit(din_pack(), actor_packs.actor_member(DIN), ActorNameRef=foreign))


# ---------------------------------------------------------------------------------------------------------------
# The native get (the spells and Double Defense: Heart)


def din_pack(actor: str = DIN) -> dict[str, bytes]:
    members = item_pack(actor)
    return edit(members, refs(members, actor)["PouchContentRef"], GetType=HEART)


def test_an_item_whose_get_is_not_large_keeps_its_own_get_in_the_pack_and_the_registry():
    members, _ = build_pack(DIN, din_pack())
    pickup = pickup_builder.pickup_name(DIN)
    own = byml.read(members[songs.pouch_member(pickup)])
    assert byml.same(own["GetType"], HEART)
    assert own["PouchActor"] == actor_packs.work_path(actor_packs.actor_member(DIN))
    _, pouch_row = item_rows(DIN)
    pouch_row["PouchGetType"] = "Heart"
    rows = by_id([*pouch_rows(), pouch_row])
    out = rows_by_id(pickup_builder.patch_pouch_actor_info(byml.write(rows), [DIN], packs={DIN: members}))
    assert out[pickup]["PouchGetType"] == "Heart" and out[DIN]["PouchGetType"] == "Heart"
    assert DIN not in pickup_builder.large_get_actors()  # W35 does not reach it: its own row stays as the game's


# ---------------------------------------------------------------------------------------------------------------
# model_variation = "native"

VARIATION = {"ModelVariationFmabName": "Item_DinFire_Color", "ModelVariationFmabFrame": F32(1.0)}


def test_the_items_model_variation_reaches_the_pickups_rows_only_where_declared():
    members, _ = build_pack(FARORE, din_pack(FARORE))
    actor_row, _ = item_rows(FARORE, **VARIATION)
    pickup = pickup_builder.pickup_name(FARORE)
    out = rows_by_id(
        pickup_builder.patch_actor_info(byml.write(actor_info(actor_row)), [FARORE], packs={FARORE: members})
    )
    for field, value in VARIATION.items():
        assert byml.same(out[pickup][field], value)
    anims = [{"Fmab": "Item_DinFire_Color", "Frame": F32(1.0)}]
    game = by_id(
        [
            {"IsRespawn": True, "__RowId": songs.PICKUP_DONOR},
            {"ModelVariationAnims": anims, "__RowId": FARORE},
        ]
    )
    out = rows_by_id(pickup_builder.patch_game_actor_info(byml.write(game), [FARORE]))
    assert byml.same(out[pickup], {"IsRespawn": True, "ModelVariationAnims": anims, "__RowId": pickup})

    # The item builder (phase 1) copies no variation: its rows stay as they were built before.
    ice_members, _ = build_pack(ICE, item_pack(ICE))
    ice_row, _ = item_rows(ICE, **VARIATION)
    out = rows_by_id(pickup_builder.patch_actor_info(byml.write(actor_info(ice_row)), [ICE], packs={ICE: ice_members}))
    assert not set(VARIATION) & set(out[pickup_builder.pickup_name(ICE)])


def test_a_declared_variation_the_item_does_not_have_adds_nothing():
    members, _ = build_pack(DIN, din_pack())
    actor_row, _ = item_rows(DIN)
    out = rows_by_id(pickup_builder.patch_actor_info(byml.write(actor_info(actor_row)), [DIN], packs={DIN: members}))
    assert not set(VARIATION) & set(out[pickup_builder.pickup_name(DIN)])
    game = by_id([{"IsRespawn": True, "__RowId": songs.PICKUP_DONOR}, {"__RowId": DIN}])
    out = rows_by_id(pickup_builder.patch_game_actor_info(byml.write(game), [DIN]))
    assert out[pickup_builder.pickup_name(DIN)] == {"IsRespawn": True, "__RowId": pickup_builder.pickup_name(DIN)}


# ---------------------------------------------------------------------------------------------------------------
# A member the item shows that the arrow body already holds (the magic arrows)


def test_a_shown_member_the_arrow_body_holds_with_the_same_bytes_is_the_bodys_copy():
    arrow = arrow_members()
    body_animation = actor_packs.reference(byml.read(arrow[ARROW_PARAM])["Components"]["AnimationRef"])
    item = item_pack(ICE)
    own_animation = refs(item, ICE)["AnimationRef"]
    item = edit(item, actor_packs.actor_member(ICE), AnimationRef="?" + body_animation)
    item = {k: v for k, v in item.items() if k != own_animation} | {body_animation: arrow[body_animation]}
    members, copied = build_pack(ICE, item, arrow)
    pickup = pickup_builder.pickup_name(ICE)
    assert actor_packs.closure([members], pickup).components["AnimationRef"] == "?" + body_animation
    assert members[body_animation] == arrow[body_animation]
    assert copied[body_animation] == getitem.pack_path(songs.PICKUP_DONOR)

    item[body_animation] = byml.write({"AnimationResources": [{"ModelProjectName": "Another"}]})
    with pytest.raises(PatchError, match="differs from Obj_Arrow_Fire"):
        build_pack(ICE, item, arrow)


# ---------------------------------------------------------------------------------------------------------------
# A10.1: every phase 2 pack builds from the dump


@pytest.mark.dump
def test_dump_every_phase_two_pickup_builds_and_its_rows_apply(romfs):
    from clawshot.formats import sarc, zsdic

    actors = [actor for actor, _, _ in GENERATED.values()]
    delivery = pickup_builder.build(romfs, actors)
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)

    def read(path: str) -> bytes:
        return dictionaries.decompress(path, (romfs / path).read_bytes())

    assert set(delivery.new_files) == {getitem.pack_path(pickup_builder.pickup_name(actor)) for actor in actors}
    changed = {path: change(read(path)) for path, change in delivery.changes.items()}
    actor_rows = rows_by_id(changed[pickup_builder.ACTOR_INFO])
    pouch = rows_by_id(changed[pickup_builder.POUCH_ACTOR_INFO])
    native_pouch = rows_by_id(read(pickup_builder.POUCH_ACTOR_INFO))
    native_actor = rows_by_id(read(pickup_builder.ACTOR_INFO))
    report = []
    for actor in actors:
        pickup = pickup_builder.pickup_name(actor)
        members = sarc.read(delivery.new_files[getitem.pack_path(pickup)].data)
        closure = actor_packs.closure([members], pickup)
        resolved = actor_packs.resolve_node([members], songs.pouch_member(pickup), builtin=tokens.POUCH_DEFAULT)
        name = tokens.canonical(closure.components)
        # 2.5: the grant, the get and every amount and equipment target are the native item's.
        assert name == native_actor[actor]["ActorName"] == actor_rows[pickup]["ActorName"]
        assert tokens.pouch_grant(resolved, closure.components) == actor_packs.work_path(actor_packs.actor_member(name))
        assert byml.same(pouch[pickup], {**native_pouch[actor], "__RowId": pickup})
        assert byml.write(pouch[actor]) == byml.write(native_pouch[actor])
        for field in ("ModelVariationFmabName", "ModelVariationFmabFrame"):
            if pickup_builder.options(actor).model_variation == "native":
                assert byml.same(actor_rows[pickup].get(field), native_actor[actor].get(field)), (actor, field)
        report.append((actor, name, pouch[pickup]["PouchGetType"], len(members)))
    print("phase 2 pickups (actor, name and grant, get, members):", report)


@pytest.mark.dump
def test_dump_fire_arrows_would_build_once_a_shuffle_places_them(romfs, monkeypatch):
    """W39: no seed can place Fire Arrows today, so the table has no entry for them. This shows the entry is all that
    is missing: with one (the Ice Arrows' shape) the pickup builds from the dump and its rows apply."""
    import tomllib
    from dataclasses import replace

    from clawshot.formats import zsdic
    from clawshot.patch import items as item_actors

    fire, name = "Item_Arrow_Fire", "Fire Arrows"
    known = item_actors.load()
    monkeypatch.setattr(item_actors, "load", lambda *a, **k: replace(known, actors={**known.actors, name: fire}))
    data = tomllib.loads(pickup_table.TABLE_TOML.read_text(encoding="utf-8"))
    data["items"][name] = {**data["items"]["Ice Arrows"], "actor": fire}
    synthetic = pickup_table.parse(data, source="<test>")
    monkeypatch.setattr(pickup_table, "table", lambda: synthetic)

    delivery = pickup_builder.build(romfs, [fire])
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    pickup = pickup_builder.pickup_name(fire)
    assert pickup == "Obj_Clawshot_Item_Arrow_Fire" and set(delivery.new_files) == {getitem.pack_path(pickup)}
    rows = {}
    for path, change in delivery.changes.items():
        changed = change(dictionaries.decompress(path, (romfs / path).read_bytes()))
        if path in (pickup_builder.ACTOR_INFO, pickup_builder.POUCH_ACTOR_INFO):
            rows[path] = rows_by_id(changed)
    assert rows[pickup_builder.ACTOR_INFO][pickup]["ActorName"] == fire
    native = rows[pickup_builder.POUCH_ACTOR_INFO][fire]
    assert byml.same(rows[pickup_builder.POUCH_ACTOR_INFO][pickup], {**native, "__RowId": pickup})
    print(
        "fire arrows pickup:", pickup, native["PouchGetType"], len(delivery.new_files[getitem.pack_path(pickup)].data)
    )


# ---------------------------------------------------------------------------------------------------------------
# Plan 10.6: the proven items are admitted, and the gift hold lets them reach the floor kinds admitting them

FLOOR = ("BossHeart", "Freestanding", "Rupee")
# The rows played at a heart piece (WP17) and at a boss heart (WP18): one item per build type.
PLAYED = {
    "Freestanding": {"Kokiri Sword": "WP17", "Light Arrows": "WP17", "Dins Fire": "WP17", "Goron Tunic": "WP17"},
    "BossHeart": {"Lens of Truth": "WP18", "Ice Arrows": "WP18", "Nayrus Love": "WP18", "Zora Tunic": "WP18"},
}
PLAYED_AT_RUPEE = (
    "Iron Boots",
    "Hover Boots",
    "Mirror Shield",
    "Kokiri Sword",
    "Biggoron Sword",
    "Lens of Truth",
    "Stone of Agony",
    "Dins Fire",
    "Farores Wind",
    "Nayrus Love",
    "Double Defense",
    "Ice Arrows",
    "Light Arrows",
    "Goron Tunic",
    "Zora Tunic",
)


def test_the_phase_two_items_are_admitted_at_the_three_floor_kinds_each_citing_its_row():
    table = pickup_table.table()
    for item in PLAYED_AT_RUPEE:
        entry = table.items[item]
        assert entry.kinds() == FLOOR, item
        assert "WP13" in entry.admitted["Rupee"] and "BBender" in entry.admitted["Rupee"]  # each its own row
        for kind, played in PLAYED.items():  # one played row per build type; the others cite it (W8, spec 6.5)
            evidence = entry.admitted[kind]
            if item in played:
                assert evidence.startswith(f"BBender, {played[item]} PASS"), (item, kind)
            else:
                assert evidence.startswith("inferred from ") and "same build type" in evidence, (item, kind)
            assert item in table.palette(kind)


def test_every_build_type_has_a_played_row_at_a_heart_piece_and_at_a_boss_heart():
    table = pickup_table.table()
    build = {
        item: "tunic" if not table.items[item].generated else table.items[item].builder for item in PLAYED_AT_RUPEE
    }
    assert set(build.values()) == {"equipment", "item", "native_get", "tunic"}
    for kind, played in PLAYED.items():
        assert {build[item] for item in played} == set(build.values()), kind


def test_the_custom_items_are_admitted_where_wp14_and_wp18_played_them():
    from clawshot.patch import custom_items

    table = pickup_table.table()
    for item in (custom_items.NOTHING_ITEM, custom_items.FOREIGN_ITEM):
        entry = table.items[item]
        assert entry.kinds() == (*FLOOR, "Gift")
        assert all(evidence.startswith("BBender, WP1") for evidence in entry.admitted.values())  # each its own row
    # No seed builds them from the table: their actors and packs are the seed's own (make_seed).
    assert not {custom_items.NOTHING, "Item_Clawshot_AP"} & set(pickup_builder.items_for(tuple(table.location_types)))


def test_a_held_gift_item_may_also_go_to_the_floor_kinds_admitting_it():
    from clawshot.generate import Settings
    from clawshot.generate.fill import allowed
    from clawshot.patch import gifts, items
    from clawshot.world.load import build_world

    held_item, other = "Nayrus Love", "Biggoron Sword"
    kinds = ("Chest", "NPC", "Rupee", "Freestanding")
    world = build_world(
        {
            "start": "Root",
            "goal": "True",
            "items": {held_item: {"class": "normal"}, other: {"class": "normal"}},
            "regions": [{"name": "Root", "locations": {kind: {"type": kind, "rule": "True"} for kind in kinds}}],
        }
    )
    plain = gifts.held_items(world, [held_item, other], items.load(), set())
    assert "Rupee" not in plain[held_item]  # the hold as it was: gift types only
    held = gifts.held_items(world, [held_item, other], items.load(), set(), floor_kinds={held_item: ("Rupee",)})
    assert held[held_item] == (*plain[held_item], "Rupee")
    assert held[other] == plain[other]
    settings = Settings(shuffle=kinds, item_location_types=held)
    assert allowed(world, settings, "Rupee", held_item) and allowed(world, settings, "NPC", held_item)
    assert not allowed(world, settings, "Freestanding", held_item)
    assert not allowed(world, settings, "Rupee", other)
    floor = gifts.floor_kinds(("Chest", "NPC"))
    assert floor[held_item] == FLOOR  # Older holds keep even inactive kinds in saved settings.
    assert floor["Archipelago Item"] == FLOOR  # "Gift" is no location type
