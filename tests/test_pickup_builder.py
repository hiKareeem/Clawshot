"""The shared world-pickup builder (``patch/pickup_builder.py``; plan task 6, spec 2.1-2.7, A6.1, A6.2) on synthetic
packs and tables built in code (hard rule 1), plus one dump test for the Megaton Hammer.

One builder makes every generated pickup (pack, ActorInfo/GameActorInfo/PouchActorInfo rows, glow user) from the
compatibility table's entry, the item's native pack and the ``Obj_Arrow_Fire`` body. What differs per item is a
declared option of ``[builders.<name>]`` in ``data/world_pickups.toml``, each pinned here to the old behaviour."""

import dataclasses
import importlib.util
import re
import tomllib
from pathlib import Path
from typing import NamedTuple

import pytest
from synthetic_effects import HEART_USERS, build_table
from test_ocarina_pickup import arrow_members as ocarina_arrow_members
from test_ocarina_pickup import ocarina_members
from test_songs import actor_info as song_actor_info
from test_songs import (
    arrow_pack,
    catch_pack,
    heart_pack,
    native_files,
    pouch_actor_info,
    song_pack,
    users_snapshot,
    write_romfs,
)
from test_tokens import actor_rows as token_actor_rows
from test_tokens import boomerang_pack, pouch_rows

from clawshot.formats import byml, elink, rstb, sarc, vfx, zsdic
from clawshot.formats.byml import F32, I32, U32
from clawshot.patch import (
    actor_packs,
    drops,
    getitem,
    ocarina_pickup,
    pickup_builder,
    pickup_table,
    songs,
    tokens,
)
from clawshot.patch.plan import PatchError, Plan
from clawshot.patch.write import write
from clawshot.save import murmur3_32

TABLE = pickup_table.table()
BOOMERANG, HAMMER = "Item_Boomerang", "Item_Hammer"
FAIRY, TIME = getitem.FAIRY, getitem.TIME
SONGS = tuple(getitem.SONG_MODELS)
LARGE = U32(murmur3_32(b"Large"))
SRC = Path(pickup_builder.__file__).resolve().parent
ARROW_PARAM = actor_packs.actor_member(songs.PICKUP_DONOR)


def rows_by_id(data: bytes) -> dict[str, dict]:
    return {row["__RowId"]: row for row in byml.read(data)}


def by_id(rows) -> list[dict]:
    return sorted(rows, key=lambda row: row["__RowId"].encode())


def renamed(value, old: str, new: str):
    """``value`` (a parsed BYML tree) with every string's ``old`` replaced by ``new``."""
    if isinstance(value, str):
        return value.replace(old, new)
    if isinstance(value, dict):
        return {k: renamed(v, old, new) for k, v in value.items()}
    if isinstance(value, list):
        return [renamed(v, old, new) for v in value]
    return value


def arrow_members() -> dict[str, bytes]:
    """The songs' synthetic arrow, with the ``AS/Item_Common`` animation set the native arrow names."""
    members = arrow_pack()
    param = byml.read(members[ARROW_PARAM])
    param["Components"]["ASRef"] = "?" + getitem.ANIMATION_SET
    members[ARROW_PARAM] = byml.write(param)
    return members


def edit(members: dict[str, bytes], name: str, **fields) -> dict[str, bytes]:
    node = byml.read(members[name])
    target = node["Components"] if name.startswith("Actor/") else node
    for key, value in fields.items():
        if value is None:
            target.pop(key)
        else:
            target[key] = value
    return {**members, name: byml.write(node)}


ARROW_RENDER_HEAP = 13136  # Obj_Arrow_Fire's: below the Boomerang's 29192, above the Hammer's 7608
AABB = {"X": F32(0.25), "Y": F32(0.5), "Z": F32(0.75)}
HAMMER_ANIMATIONS = [{"ModelProjectName": "Item_Common_Animation"}, {"ModelProjectName": "Item_Hammer_Animation"}]
HAMMER_COMPONENTS = {
    "ASInfoRef": byml.read(boomerang_pack()[actor_packs.actor_member(BOOMERANG)])["Components"]["ASInfoRef"],
    "ASRef": "?" + getitem.ANIMATION_SET,
    "ActorNameRef": "?ActorSystem/ActorName/Item_Hammer.engine__actor__ActorName.bgyml",
    "AnimationRef": "?Component/AnimationParam/Item_Hammer.engine__component__AnimationParam.bgyml",
    "GameParameterTableRef": "?GameParameter/GameParameterTable/Item_Hammer.engine__actor__GameParameterTable.bgyml",
    "ModelInfoRef": "?Component/ModelInfo/Item_Hammer.engine__component__ModelInfo.bgyml",
    "PouchContentRef": "?Component/PouchContentParam/Item_Hammer.game__component__PouchContentParam.bgyml",
}


def hammer_pack() -> dict[str, bytes]:
    """A synthetic ``Item_Hammer`` pack in the Hammer's own shape, not the Boomerang's renamed (no game data): the
    event-item base, performer and ``Item_GetDemo`` ASInfo the Boomerang's pack holds too, a weapon table of its own
    (equipment type, assignable item), two animation resources, and a pouch naming no ``PouchActor``, whose grant is
    its canonical ``ActorName``."""
    c = HAMMER_COMPONENTS
    base = actor_packs.work_path(actor_packs.actor_member("Item_EventObject_Base"))
    equipment = "GameParameter/XLink/EquipmentTypeParam/Weapon_Hammer.game__xlink__EquipmentTypeParam.bgyml"
    assignable = "GameParameter/AssginableItemParam/Item_Hammer.game__actor__AssginableItemParam.bgyml"
    table = {
        "AssignableItemParam": actor_packs.component_ref(assignable),
        "EquipmentTypeParam": actor_packs.component_ref(equipment),
    }
    return {
        **{name: data for name, data in boomerang_pack().items() if BOOMERANG not in name},
        actor_packs.actor_member(HAMMER): byml.write({"$parent": base, "Components": c}),
        actor_packs.reference(c["AnimationRef"]): byml.write({"AnimationResources": HAMMER_ANIMATIONS}),
        actor_packs.reference(c["GameParameterTableRef"]): byml.write({"Components": table}),
        assignable: byml.write({"AssignableItem": "Hammer"}),
        equipment: byml.write({"Type": "Hammer"}),
        actor_packs.reference(c["ModelInfoRef"]): byml.write(
            {"FmdbName": "Item_Hammer", "ModelProjectName": "Item_Hammer"}
        ),
        actor_packs.reference(c["PouchContentRef"]): byml.write(
            {
                "$parent": actor_packs.work_path(tokens.POUCH_DEFAULT),
                "Category": U32(957554845),
                "GetType": U32(1746592023),
            }
        ),
    }


def hammer_actor_row() -> dict:
    """The Hammer's ActorInfo row: heaps of its own, the render-info heap below the arrow body's."""
    return {
        "ActorName": HAMMER,
        "AnimationResources": HAMMER_ANIMATIONS,
        "CalcRadius": F32(70.0),
        "ClassName": "GameActor",
        "DisplayRadius": F32(70.0),
        "FmdbName": HAMMER,
        "InstanceHeapSize": I32(92488),
        "ModelAabbMax": AABB,
        "ModelAabbMin": AABB,
        "ModelProjectName": HAMMER,
        "PreActorRenderInfoHeapSize": I32(7608),
        "__RowId": HAMMER,
    }


def hammer_pouch_row() -> dict:
    """The Hammer's pouch row: the Boomerang's grant fields, with its own assignable identity."""
    return {
        "ActionGuideType": "Hammer",
        "AssignableItem": "Hammer",
        "BundleActorNum": I32(1),
        "IsAutoSaveAfterGet": True,
        "PouchCategory": "Material",
        "PouchGetType": "Large",
        "PouchSpecialDeal": "None",
        "PouchTabCategory": "Item",
        "__RowId": HAMMER,
    }


def hammer_rows() -> tuple[dict, dict]:
    return hammer_actor_row(), hammer_pouch_row()


def item_actor_rows() -> list[dict]:
    """The Boomerang's ActorInfo row and the Hammer's."""
    return [next(row for row in token_actor_rows() if row["__RowId"] == BOOMERANG), hammer_actor_row()]


def item_actor_info() -> list[dict]:
    """The songs' rows, the arrow's with a radius both items' differ from and a render-info heap between theirs, and
    the items' rows."""
    rows = song_actor_info()
    for row in rows:
        if row["__RowId"] == songs.PICKUP_DONOR:
            row.update(CalcRadius=F32(45.0), ClassName="GameActor", PreActorRenderInfoHeapSize=I32(ARROW_RENDER_HEAP))
    return by_id([*rows, *item_actor_rows()])


def build_pack(
    actor: str, item: dict[str, bytes], arrow: dict[str, bytes] | None = None, *, contract=pickup_table.PLAIN
):
    file = pickup_builder.pickup_pack(
        actor,
        arrow=sarc.write(arrow_members() if arrow is None else arrow),
        item_pack=sarc.write(item),
        contract=contract,
        catch_donor=sarc.write(catch_pack()),  # read by a touch pickup only (probe WP27 T3)
    )
    return sarc.read(file.data), dict(file.copied)


# ---------------------------------------------------------------------------------------------------------------
# 6.1 (spec 2.1): one builder, from the table entry; no per-item builder module remains


# Phase 2 (plan task 10): admitted at the three floor kinds (runs WP13, WP17, WP18), in the table's order.
PHASE_TWO = [
    "Item_HeavyBoot",
    "Item_HoverBoot",
    "Item_Shield_Mirror",
    "Item_Sword_Kokiri",
    "Item_Sword_Biggoron",
    "Item_GlassTruth",
    "Item_AgonyStone",
    "Item_DinFire",
    "Item_FaroreWind",
    "Item_NayruLove",
    "Item_FairyBless_DefenseDouble",
    "Item_Arrow_Ice",
    "Item_Arrow_Light",
]
# Plan task 12 (12.6): the ammo bundles and the fixed capacities, admitted at the three floor kinds (runs WP31, WP32),
# after phase 2's items and the tunics in the table's order.
PHASE_THREE = [
    "Obj_ArrowBundle_Medium",
    "Obj_ArrowBundle_Large",
    "Item_BombBundle_Small",
    "Item_BombchuBundle_Small",
    "TBox_DekuNutBundle",
    "Item_DekuStickBundle_Small",
    "Item_NutBag_Medium",
    "Item_StickBag_Medium",
]
# Plan task 13 (13.4): the bottles, admitted at the three floor kinds (run WP35), last in the table's order.
PHASE_FOUR = ["Item_Bottle", "Item_Bottle_Milk"]
# Plan task 16: the progressive chains' first tiers, admitted at the three floor kinds (runs wp39b to wp44k), after
# the bottles in the table's order.
PHASE_FIVE = [
    "Item_Hookshot",
    "Item_Gauntlet_Goron",
    "Item_Scale_Silver",
    "Item_Wallet_Medium",
    "Item_BombBag_Small",
    "Item_Range_Bow",
    "Item_Range_SlingShot",
    "Item_FairyBless_MP",
]


def test_every_generated_table_item_is_built_by_the_one_builder_with_its_declared_options():
    generated = [entry for entry in TABLE.items.values() if entry.generated]
    admitted = {entry.actor for entry in generated if entry.kinds()}
    custom = {"Item_Clawshot_Nothing", "Item_Clawshot_AP"}  # plan task 11 (WP14)
    assert admitted == {
        *SONGS,
        FAIRY,
        TIME,
        BOOMERANG,
        HAMMER,
        *PHASE_TWO,
        *PHASE_THREE,
        *PHASE_FOUR,
        *PHASE_FIVE,
        *custom,
    }
    for entry in generated:
        options = pickup_builder.options(entry.actor)
        assert options == TABLE.builders[entry.builder]
        assert pickup_builder.pickup_name(entry.actor) == entry.world_actor
        assert pickup_builder.glow_user(entry.actor) == entry.glow_user
    assert {pickup_builder.options(song).name for song in SONGS} == {"song"}
    assert {pickup_builder.options(o).name for o in (FAIRY, TIME)} == {"ocarina"}
    assert {pickup_builder.options(i).name for i in (BOOMERANG, HAMMER)} == {"item"}


def test_no_per_item_builder_module_remains():
    assert importlib.util.find_spec("clawshot.patch.world_pickups") is None
    for module, gone in (
        (songs, ("pickup_pack", "arrow_pickup_pack", "patch_game_actor_info", "patch_pouch_actor_info")),
        (ocarina_pickup, ("pickup_pack", "build", "patch_actor_info", "patch_glow", "patch_elink")),
    ):
        assert not [name for name in gone if hasattr(module, name)], module.__name__
    defining = [path.name for path in SRC.glob("*.py") if "def arrow_pickup_pack" in path.read_text("utf-8")]
    assert defining == ["pickup_builder.py"]


# ---------------------------------------------------------------------------------------------------------------
# 6.3 (spec 2.3): the item's own members copied with provenance; closure resolves; refusals before writing


def test_a_new_single_item_is_built_from_data_alone_with_its_members_and_provenance():
    members, copied = build_pack(HAMMER, hammer_pack())
    pickup = pickup_builder.pickup_name(HAMMER)
    assert pickup == "Obj_Clawshot_Item_Hammer"
    native = actor_packs.closure([hammer_pack()], HAMMER).components
    for key in ("ModelInfoRef", "AnimationRef", "PouchContentRef"):
        name = actor_packs.reference(native[key])
        assert members[name] == hammer_pack()[name] and copied[name] == getitem.pack_path(HAMMER)
    for name, data in arrow_members().items():
        if name != actor_packs.actor_member(songs.PICKUP_DONOR):
            assert members[name] == data and copied[name] == getitem.pack_path(songs.PICKUP_DONOR)
    packed = actor_packs.closure([members], pickup)
    assert set(packed.members) <= set(members)
    body = actor_packs.closure([arrow_members()], songs.PICKUP_DONOR).external
    item = actor_packs.closure([hammer_pack()], HAMMER).external
    assert packed.external <= body | item
    assert packed.actors == {actor_packs.actor_member(HAMMER)}


@pytest.mark.parametrize(
    ("change", "message"),
    [
        (lambda m: {k: v for k, v in m.items() if not k.startswith("Component/ModelInfo/")}, "not a member"),
        (lambda m: {k: v for k, v in m.items() if not k.startswith("Component/AnimationParam/")}, "not a member"),
        (lambda m: {k: v for k, v in m.items() if not k.startswith("Actor/Item_Hammer")}, "the pack has no"),
    ],
    ids=["model", "animation", "actor parameter"],
)
def test_a_missing_model_or_animation_is_refused(change, message):
    with pytest.raises(PatchError, match=message):
        build_pack(HAMMER, change(hammer_pack()))


def test_a_missing_row_is_refused():
    actor, pouch = hammer_rows()
    members, _ = build_pack(HAMMER, hammer_pack())
    with pytest.raises(PatchError, match="no row Item_Hammer"):
        pickup_builder.patch_actor_info(byml.write(by_id(song_actor_info())), [HAMMER], packs={HAMMER: members})
    with pytest.raises(PatchError, match="no row Item_Hammer"):
        pickup_builder.patch_pouch_actor_info(byml.write(by_id(pouch_rows())), [HAMMER])
    assert rows_by_id(pickup_builder.patch_pouch_actor_info(byml.write(by_id([*pouch_rows(), pouch])), [HAMMER]))


def test_a_copied_member_without_a_size_is_refused_before_anything_is_written(tmp_path, zsdic_pack):
    romfs, out = tmp_path / "dump", tmp_path / "out"
    item = hammer_pack()
    file = pickup_builder.pickup_pack(HAMMER, arrow=sarc.write(arrow_members()), item_pack=sarc.write(item))
    sizes = rstb.ResourceSizeTable()
    for name, source in file.copied.items():
        if source == getitem.pack_path(songs.PICKUP_DONOR):
            sizes.set(name, 1000)
    files = {
        rstb.TABLE_PATH: rstb.write(sizes),
        getitem.pack_path(songs.PICKUP_DONOR): sarc.write(arrow_members()),
        getitem.pack_path(HAMMER): sarc.write(item),
    }
    write_romfs(romfs, zsdic_pack, files)
    with pytest.raises(PatchError, match="has no native size entry"):
        write(Plan([], [], []), romfs, out, new_files={getitem.pack_path(pickup_builder.pickup_name(HAMMER)): file})
    assert not out.exists() or not any(out.rglob("*.zs"))


# ---------------------------------------------------------------------------------------------------------------
# 6.4 (spec 2.4 with W34): every generated pickup has the Large get, in the pouch chain and in the registry row


def pouch_get(members: dict[str, bytes], actor: str):
    components = actor_packs.closure([members], actor).components
    pouch = actor_packs.resolve_node(
        [members], actor_packs.reference(components["PouchContentRef"]), builtin=tokens.POUCH_DEFAULT
    )
    return pouch.get("GetType"), tokens.pouch_grant(pouch, components)


def get_types_agree(get_type, row: dict) -> bool:
    """W34: every generated pickup is Large; a GetType written in the pouch chain is the registry's
    ``PouchGetType`` (murmur3 of its name), and a chain naming none inherits the engine's built-in default."""
    return get_type is None or byml.same(get_type, U32(murmur3_32(row["PouchGetType"].encode())))


@pytest.mark.parametrize("actor", [BOOMERANG, HAMMER, FAIRY, TIME])
def test_each_pickup_has_the_large_get_in_both_representations_and_grants_the_item(actor):
    item = {BOOMERANG: boomerang_pack, HAMMER: hammer_pack}.get(actor, lambda: ocarina_members(actor))()
    arrow = arrow_members() if actor in (BOOMERANG, HAMMER) else ocarina_arrow_members()
    members, _ = build_pack(actor, item, arrow)
    pickup = pickup_builder.pickup_name(actor)
    get_type, grant = pouch_get(members, pickup)
    assert grant == actor_packs.work_path(actor_packs.actor_member(actor))  # the canonical item, once
    native = actor_packs.resolve_node(
        [item], actor_packs.reference(_pouch_ref(item, actor)), builtin=tokens.POUCH_DEFAULT
    )
    assert byml.same(get_type, LARGE)  # the pouch component's get is Large
    if actor == FAIRY:  # its native chain names none (the engine's Small); only the pickup writes Large
        assert native.get("GetType") is None
    else:  # the item's own get is Large already
        assert byml.same(get_type, native.get("GetType"))
    rows = {
        BOOMERANG: [r for r in pouch_rows() if r["__RowId"] == BOOMERANG],
        HAMMER: [hammer_rows()[1]],
        FAIRY: [{"__RowId": FAIRY, "PouchGetType": "Small", "OcarinaTypeValue": byml.I32(1)}],
        TIME: [{"__RowId": TIME, "PouchGetType": "Large", "OcarinaTypeValue": byml.I32(2)}],
    }[actor]
    out = rows_by_id(pickup_builder.patch_pouch_actor_info(byml.write(rows), [actor], packs={actor: members}))
    assert out[pickup]["PouchGetType"] == "Large"  # the registry's get is Large too
    assert get_types_agree(get_type, out[pickup])
    assert byml.write(out[actor]) == byml.write(rows[0])  # the native row unchanged (the Fairy's stays Small)


def _pouch_ref(members, actor):
    return actor_packs.closure([members], actor).components["PouchContentRef"]


def test_a_song_pickups_pouch_writes_the_large_get_the_native_song_does_not_name():
    """W34 for songs: the native (patched) song chain names no GetType (the engine's Small, its row Small); the
    pickup's own pouch member writes Large and its generated row is Large, the native row unchanged."""
    song = SONGS[0]
    changed = sarc.read(
        songs.patch_song_pack(sarc.write(song_pack(song)), song=song, effect_donor=sarc.write(heart_pack()))
    )
    members, _ = build_pack(song, changed, arrow_pack())
    pickup = songs.pickup_name(song)
    get_type, grant = pouch_get(members, pickup)
    assert pouch_get(changed, song)[0] is None  # the native song names none
    assert byml.same(get_type, LARGE)
    assert byml.same(byml.read(members[songs.pouch_member(pickup)])["GetType"], LARGE)  # written on the pickup alone
    assert grant == actor_packs.work_path(actor_packs.actor_member(song))
    rows = [{**row, "PouchGetType": "Small"} for row in pouch_actor_info()]
    out = rows_by_id(pickup_builder.patch_pouch_actor_info(byml.write(rows), [song], packs={song: members}))
    assert out[pickup]["PouchGetType"] == "Large"
    assert out[song]["PouchGetType"] == "Small"
    assert byml.write(out[song]) == byml.write(next(row for row in rows if row["__RowId"] == song))
    assert get_types_agree(get_type, out[pickup])


def test_a_pouch_get_that_disagrees_with_its_registry_row_is_refused():
    """The row is always Large (W34), so the disagreement is a pickup pouch member writing another get."""
    members, _ = build_pack(TIME, ocarina_members(TIME), ocarina_arrow_members())
    member = songs.pouch_member(pickup_builder.pickup_name(TIME))
    node = byml.read(members[member])
    node["GetType"] = U32(murmur3_32(b"Small"))
    members = {**members, member: byml.write(node)}
    rows = [{"__RowId": TIME, "PouchGetType": "Large"}]
    with pytest.raises(PatchError, match="disagree"):
        pickup_builder.patch_pouch_actor_info(byml.write(rows), [TIME], packs={TIME: members})


def test_a_large_get_item_whose_native_get_is_not_large_is_refused():
    item = hammer_pack()
    pouch = next(name for name in item if name.startswith("Component/PouchContentParam/Item_Hammer"))
    node = byml.read(item[pouch])
    node["GetType"] = U32(murmur3_32(b"Small"))
    with pytest.raises(PatchError, match="not the Large get"):
        build_pack(HAMMER, {**item, pouch: byml.write(node)})
    _, row = hammer_rows()
    with pytest.raises(PatchError, match="PouchGetType 'Small'"):
        pickup_builder.patch_pouch_actor_info(byml.write([{**row, "PouchGetType": "Small"}]), [HAMMER])


# ---------------------------------------------------------------------------------------------------------------
# 6.5 (spec 2.6): native floor actors stay; the builder makes none for them


def test_items_with_a_native_floor_actor_get_no_generated_actor_but_their_variant():
    natives = [entry for entry in TABLE.items.values() if not entry.generated]
    assert {e.name for e in natives} >= {"Piece of Heart", "Heart Container", "Deku Shield", "Hylian Shield"}
    built = set(pickup_builder.generated_actors())
    # Plan 23.6 (W53): a native item away from its own location type is a variant from its own floor pack, built with
    # its declared options; one without (the other rupee colours, native_at their only kind) has none. The Zora Tunic
    # has one by W56, the red rupee by plan task 12 (a bundle keeping its grant).
    assert pickup_builder.variant_actors() == [
        "Obj_Heart_Container",
        "Obj_Heart_Piece",
        "Obj_Shield_Deku",
        "Obj_Shield_Hylian",
        "Obj_Rupee_Red",
        "Obj_Armor_Goron",
        "Obj_Armor_Zora",
    ]
    for entry in natives:
        assert entry.actor not in built and not entry.world_actor.startswith(tokens.GENERATED_PREFIX)
        if entry.actor in pickup_builder.variant_actors():
            assert pickup_builder.options(entry.actor) is TABLE.builders[entry.builder]
            assert pickup_builder.pickup_name(entry.actor) == pickup_table.variant_name(entry.world_actor)
            continue
        with pytest.raises(PatchError, match="native floor actor"):
            pickup_builder.options(entry.actor)
        with pytest.raises(PatchError, match="native floor actor"):
            pickup_builder.build("unused", [entry.actor])


# ---------------------------------------------------------------------------------------------------------------
# 6.6 (spec 2.7 as changed by W18): packs are chosen by settings, as today; an item no setting places gets none


def test_packs_follow_todays_settings_rules_and_an_unplaceable_item_gets_none():
    every_kind = ("Chest", "Gift", "Token", "BossHeart", "Freestanding", "Rupee")
    assert HAMMER not in ocarina_pickup.pickups_for(every_kind)  # not an ocarina: the single items have their own rule
    assert HAMMER not in getitem.SONG_MODELS
    assert pickup_builder.items_for(every_kind) == [
        BOOMERANG,
        HAMMER,
        *PHASE_TWO,
        *PHASE_THREE,
        *PHASE_FOUR,
        *PHASE_FIVE,
    ]
    assert pickup_builder.items_for(("Chest", "Token", "Gift")) == []  # no floor kind shuffled: nothing to build
    for kind in [kind for kind in TABLE.location_types if kind != "Gift"]:  # Gift: the custom items only (plan task 11)
        assert "Megaton Hammer" in TABLE.palette(kind)
        assert pickup_builder.pickup_name(HAMMER, TABLE.contract(kind)) in TABLE.actors(kind)  # plan 23.6
    assert pickup_builder.pickup_name(HAMMER) in drops.PICKUPS


# ---------------------------------------------------------------------------------------------------------------
# 6.7 (A6.1): each per-item option keeps the old behaviour


def test_the_declared_options_are_the_old_per_item_behaviour_except_the_large_get_w34():
    item, song, ocarina = (TABLE.builders[name] for name in ("item", "song", "ocarina"))
    assert (item.animation, song.animation, ocarina.animation) == ("native", "ocarina", "ocarina")
    assert (item.pack, song.pack, ocarina.pack) == ("native", "song_get_effects", "native")
    assert (item.heaps, song.heaps, ocarina.heaps) == ("summed", "body", "body")
    assert (item.pouch_get_type, song.pouch_get_type, ocarina.pouch_get_type) == ("explicit", "large", "large")
    assert (item.large_get, song.large_get, ocarina.large_get) == (True, False, False)
    assert (item.pouch_row_dropped, song.pouch_row_dropped, ocarina.pouch_row_dropped) == (
        (),
        (),
        ("OcarinaTypeValue",),
    )
    assert (item.glow, song.glow, ocarina.glow) == ("light", "song", "light")
    assert (item.receipt, song.receipt, ocarina.receipt) == (False, False, True)


def test_ocarina_option_builds_the_animation_param_in_code():
    for ocarina in (FAIRY, TIME):
        members, copied = build_pack(ocarina, ocarina_members(ocarina), ocarina_arrow_members())
        animation = getitem.animation_member(pickup_builder.pickup_name(ocarina))
        assert members[animation] == getitem.animation_param(ocarina) and animation not in copied


def test_song_option_shows_the_ocarina_with_the_songs_own_effect_user_and_leaves_glow_and_static_to_the_song_step(
    tmp_path, zsdic_pack
):
    write_romfs(tmp_path, zsdic_pack, native_files())
    delivery = pickup_builder.build(tmp_path, SONGS)
    assert songs.ELINK not in delivery.changes and songs.STATIC not in delivery.changes and not delivery.receipt
    for song in SONGS:
        pack = sarc.read(delivery.new_files[getitem.pack_path(songs.pickup_name(song))].data)
        assert byml.read(pack[songs.elink_member(songs.pickup_name(song))]) == {"UserName": songs.user_name(song)}
        assert pack[getitem.animation_member(songs.pickup_name(song))] == getitem.animation_param(
            getitem.SONG_MODELS[song]
        )
        assert byml.same(pouch_get(pack, songs.pickup_name(song))[0], LARGE)  # W34: Large on every song pickup
    natives = native_files()[songs.POUCH_ACTOR_INFO]
    rows = rows_by_id(delivery.changes[songs.POUCH_ACTOR_INFO](natives))
    for song in SONGS:
        assert rows[songs.pickup_name(song)]["PouchGetType"] == "Large"
        assert rows[song] == rows_by_id(natives)[song]  # the native row is unchanged
    # The song step itself writes these packs through the builder: the same bytes and provenance.
    step = songs.build(tmp_path, pickups=True)
    assert {path: (f.data, dict(f.copied)) for path, f in step.new_files.items()} == {
        path: (f.data, dict(f.copied)) for path, f in delivery.new_files.items()
    }
    for path in (songs.GAME_ACTOR_INFO, songs.POUCH_ACTOR_INFO):
        native = native_files()[path]
        assert step.changes[path](native) == delivery.changes[path](native)


def test_ocarina_option_adds_the_receipt_and_the_light_glow_the_item_option_only_the_glow(tmp_path, zsdic_pack):
    files = native_files()  # its ActorInfo already holds both ocarinas' rows
    files[getitem.pack_path(songs.PICKUP_DONOR)] = sarc.write(ocarina_arrow_members())
    for ocarina in (FAIRY, TIME):
        files[getitem.pack_path(ocarina)] = sarc.write(ocarina_members(ocarina))
    files[songs.POUCH_ACTOR_INFO] = byml.write(
        by_id(
            [
                *byml.read(files[songs.POUCH_ACTOR_INFO]),
                {"__RowId": FAIRY, "PouchGetType": "Small", "OcarinaTypeValue": byml.I32(1)},
                {"__RowId": TIME, "PouchGetType": "Large", "OcarinaTypeValue": byml.I32(2)},
            ]
        )
    )
    write_romfs(tmp_path, zsdic_pack, files)
    delivery = pickup_builder.build(tmp_path, [TIME, FAIRY])
    assert delivery.receipt and songs.STATIC in delivery.changes
    users = elink.decode(delivery.changes[songs.ELINK](files[songs.ELINK])).user_names()
    glow = [pickup_builder.glow_user(FAIRY), pickup_builder.glow_user(TIME)]
    assert users[-2:] == glow  # in the old fixed order: Fairy, then Time
    pouch = rows_by_id(delivery.changes[songs.POUCH_ACTOR_INFO](files[songs.POUCH_ACTOR_INFO]))
    assert "OcarinaTypeValue" not in pouch[pickup_builder.pickup_name(FAIRY)]
    assert "OcarinaTypeValue" in pouch[FAIRY]
    assert songs.STATIC not in pickup_builder.build(tmp_path, [TIME], with_static=False).changes


def test_heaps_stay_the_bodys_for_songs_and_ocarinas_and_are_summed_for_single_items():
    rows = item_actor_info()
    arrow = next(row for row in rows if row["__RowId"] == songs.PICKUP_DONOR)
    hammer = hammer_rows()[0]
    members, _ = build_pack(HAMMER, hammer_pack())
    out = rows_by_id(pickup_builder.patch_actor_info(byml.write(rows), [HAMMER], packs={HAMMER: members}))
    new = out[pickup_builder.pickup_name(HAMMER)]
    assert int(new["InstanceHeapSize"]) == int(arrow["InstanceHeapSize"]) + int(hammer["InstanceHeapSize"])
    assert int(new["PreActorRenderInfoHeapSize"]) == max(
        int(arrow["PreActorRenderInfoHeapSize"]), int(hammer["PreActorRenderInfoHeapSize"])
    )
    out = rows_by_id(pickup_builder.patch_actor_info(byml.write(rows), [*SONGS, FAIRY, TIME]))
    for actor in (*SONGS, FAIRY, TIME):
        new = out[pickup_builder.pickup_name(actor)]
        for field in ("InstanceHeapSize", "PreActorRenderInfoHeapSize"):
            assert byml.same(new[field], arrow[field])


def test_every_pickup_writes_or_inherits_the_large_get_in_its_pouch_component():
    members, _ = build_pack(HAMMER, hammer_pack())
    own = byml.read(members[songs.pouch_member(pickup_builder.pickup_name(HAMMER))])
    assert byml.same(own["GetType"], LARGE)  # explicit: the item's own get
    members, _ = build_pack(FAIRY, ocarina_members(FAIRY), ocarina_arrow_members())
    own = byml.read(members[songs.pouch_member(pickup_builder.pickup_name(FAIRY))])
    assert byml.same(own["GetType"], LARGE)  # W34: written, the native chain names none
    members, _ = build_pack(TIME, ocarina_members(TIME), ocarina_arrow_members())
    own = byml.read(members[songs.pouch_member(pickup_builder.pickup_name(TIME))])
    assert "GetType" not in own  # inherited: its native parent is already Large
    assert byml.same(pouch_get(members, pickup_builder.pickup_name(TIME))[0], LARGE)


def test_an_unknown_option_value_is_refused_by_the_table():
    data = {
        "builders": {
            "item": {
                "animation": "guess",
                "pack": "native",
                "heaps": "summed",
                "pouch_get_type": "explicit",
                "large_get": True,
                "pouch_row_dropped": [],
                "glow": "light",
                "receipt": False,
                "identity": "own",
                "animation_set": "same",
                "model_variation": "none",
                "bundle": "refuse",
            }
        }
    }
    with pytest.raises(PatchError, match="animation"):
        pickup_table.parse(data, source="<test>")
    data["builders"]["item"]["animation"] = "native"
    del data["builders"]["item"]["receipt"]
    with pytest.raises(PatchError, match="receipt"):
        pickup_table.parse(data, source="<test>")


# ---------------------------------------------------------------------------------------------------------------
# 6.8 (A6.2): Megaton Hammer is a table entry only


def test_megaton_hammer_is_a_generated_single_table_entry_admitted_at_the_floor_kinds():
    entry = TABLE.items["Megaton Hammer"]
    assert (entry.actor, entry.grant, entry.representation) == (HAMMER, "single", "generated")
    assert entry.world_actor == "Obj_Clawshot_Item_Hammer" and entry.builder == "item"
    floor = {kind for kind in TABLE.location_types if kind != "Gift"}
    assert set(entry.admitted) == floor and entry.trial == {}
    assert pickup_builder.glow_user(HAMMER) == "Clawshot_Item_Hammer"


@pytest.mark.dump
def test_dump_megaton_hammer_pack_builds_from_the_dump_with_no_builder_change(romfs, tmp_path):
    delivery = pickup_builder.build(romfs, [HAMMER])
    pickup = pickup_builder.pickup_name(HAMMER)
    path = getitem.pack_path(pickup)
    out = tmp_path / "seed"
    write(Plan([], [], []), romfs, out, extra_changes=(delivery.changes,), new_files=delivery.new_files)
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)

    def read(name):
        return dictionaries.decompress(name, (out / "romfs" / name).read_bytes())

    def dump(name):
        return dictionaries.decompress(name, (romfs / name).read_bytes())

    pack = sarc.read(read(path))
    file = delivery.new_files[path]
    assert pack == sarc.read(file.data)
    native = sarc.read(dump(getitem.pack_path(HAMMER)))
    for name, source in file.copied.items():
        assert pack[name] == sarc.read(dump(source))[name]
    components = actor_packs.closure([pack], pickup).components
    item_components = actor_packs.closure([native], HAMMER).components
    for key in ("ModelInfoRef", "AnimationRef"):
        assert components[key] == item_components[key] and file.copied[actor_packs.reference(components[key])] == (
            getitem.pack_path(HAMMER)
        )
    get_type, grant = pouch_get(pack, pickup)
    assert grant == actor_packs.work_path(actor_packs.actor_member(HAMMER)) and byml.same(get_type, LARGE)
    rows = {registry: rows_by_id(read(registry)) for registry in tokens.REGISTRIES}
    originals = {registry: rows_by_id(dump(registry)) for registry in tokens.REGISTRIES}
    pouch_row = rows[songs.POUCH_ACTOR_INFO][pickup]
    assert pouch_row["PouchGetType"] == "Large" and get_types_agree(get_type, pouch_row)
    for registry in tokens.REGISTRIES:
        for name, row in originals[registry].items():
            assert byml.write(rows[registry][name]) == byml.write(row)
    actor, original = rows[songs.ACTOR_INFO][pickup], originals[songs.ACTOR_INFO]
    heaps = {
        field: (int(original[songs.PICKUP_DONOR][field]), int(original[HAMMER][field]), int(actor[field]))
        for field in ("InstanceHeapSize", "PreActorRenderInfoHeapSize")
    }
    print("arrow, Hammer, pickup heaps:", heaps)
    assert heaps["InstanceHeapSize"][2] == heaps["InstanceHeapSize"][0] + heaps["InstanceHeapSize"][1]
    assert heaps["PreActorRenderInfoHeapSize"][2] == max(heaps["PreActorRenderInfoHeapSize"][:2])
    assert pickup_builder.glow_user(HAMMER) in elink.decode(read(songs.ELINK)).user_names()
    table = rstb.read(read(rstb.TABLE_PATH))
    assert table.get(path) == rstb.required_size(path, len(read(path)))


# ---------------------------------------------------------------------------------------------------------------
# The single items, the Boomerang and the Megaton Hammer, each on its own native shape (ported from main's retired
# tests/test_world_pickups.py; asked back by Kareem's review of pull request 44, 2026-12-02)

ITEMS = (BOOMERANG, HAMMER)
OTHER = {BOOMERANG: HAMMER, HAMMER: BOOMERANG}
SHARED = "Component/Shared/Item_Boomerang.engine__component__Shared.bgyml"  # a synthetic model dependency


def item_pack(item: str) -> dict[str, bytes]:
    return {BOOMERANG: boomerang_pack, HAMMER: hammer_pack}[item]()


class Names(NamedTuple):
    """An item's generated members (``pickup``'s param, pouch, glow link and parameter table) and its native ones."""

    pickup: str
    param: str
    pouch: str
    link: str
    table: str
    native_param: str
    model: str
    animation: str
    native_pouch: str


def names(item: str) -> Names:
    pickup = pickup_builder.pickup_name(item)
    native = byml.read(item_pack(item)[actor_packs.actor_member(item)])["Components"]
    model, animation, pouch = (
        actor_packs.reference(native[key]) for key in ("ModelInfoRef", "AnimationRef", "PouchContentRef")
    )
    return Names(
        pickup,
        actor_packs.actor_member(pickup),
        songs.pouch_member(pickup),
        songs.elink_member(pickup),
        pickup_builder.table_member(pickup),
        actor_packs.actor_member(item),
        model,
        animation,
        pouch,
    )


def built(
    item: str,
    members: dict[str, bytes] | None = None,
    arrow: dict[str, bytes] | None = None,
    *,
    contract=pickup_table.PLAIN,
):
    return build_pack(item, item_pack(item) if members is None else members, arrow, contract=contract)


def packs() -> dict[str, dict[str, bytes]]:
    return {item: built(item)[0] for item in ITEMS}


def item_pouch_rows() -> list[dict]:
    """The tokens' pouch rows (the Boomerang's among them) and the Hammer's."""
    return by_id([*pouch_rows(), hammer_pouch_row()])


def arrow_param_pouch() -> str:
    return byml.read(arrow_members()[ARROW_PARAM])["Components"]["PouchContentRef"]


def test_the_single_items_names_are_the_literal_ones():
    assert [(pickup_builder.pickup_name(item), pickup_builder.glow_user(item)) for item in ITEMS] == [
        ("Obj_Clawshot_Item_Boomerang", "Clawshot_Item_Boomerang"),
        ("Obj_Clawshot_Item_Hammer", "Clawshot_Item_Hammer"),
    ]
    assert pickup_builder.items_for(("Chest", "Freestanding")) == [
        BOOMERANG,
        HAMMER,
        *PHASE_TWO,
        *PHASE_THREE,
        *PHASE_FOUR,
        *PHASE_FIVE,
    ]


@pytest.mark.parametrize("item", ITEMS)
def test_pickup_is_the_arrow_body_pointing_at_the_native_item(item):
    n = names(item)
    members, copied = built(item)
    param = byml.read(members[n.param])
    arrow = byml.read(arrow_members()[ARROW_PARAM])
    native_components = byml.read(item_pack(item)[n.native_param])["Components"]
    assert param["$parent"] == arrow["$parent"]
    expected = {k: v for k, v in arrow["Components"].items() if k not in songs.PICKUP_DROPPED}
    expected |= {
        "ActorNameRef": native_components["ActorNameRef"],
        "ModelInfoRef": native_components["ModelInfoRef"],
        "AnimationRef": native_components["AnimationRef"],
        "PouchContentRef": "?" + n.pouch,
        "ELinkRef": "?" + n.link,
        "GameParameterTableRef": "?" + n.table,  # its own table, never the arrow's (probe WP25 V3)
        "LiftableRef": "",  # W51: the plain (button, no fetch) contract of the heart spots empties the lift reference
    }
    assert param["Components"] == expected  # the arrow body's AS, ASInfo and XLink; no SLink or Capture
    assert byml.read(members[n.link]) == {"UserName": pickup_builder.glow_user(item)}
    native = item_pack(item)
    for member in (n.model, n.animation, n.native_pouch):  # the item's own model, animations and pouch, unchanged
        assert members[member] == native[member] and copied[member] == getitem.pack_path(item)
    for name, data in arrow_members().items():
        if name != ARROW_PARAM:
            assert members[name] == data and copied[name] == getitem.pack_path(songs.PICKUP_DONOR)
    assert set(members) - set(copied) == {n.param, n.pouch, n.link, n.table}
    # Nothing else of the inventory actor: neither its weapon table, get-pose ASInfo and physics base, nor its param.
    assert not (set(native) - {n.model, n.animation, n.native_pouch}) & set(members)
    other = OTHER[item]  # and nothing of the other single item: no member, reference or grant
    assert not any(other in name or other.encode() in data for name, data in members.items())


@pytest.mark.parametrize("item", ITEMS)
def test_the_get_is_large_and_the_grant_canonical_in_the_pack_and_the_registry(item):
    n = names(item)
    members, _ = built(item)
    grant = actor_packs.work_path(n.native_param)
    assert byml.same(
        byml.read(members[n.pouch]),
        {
            "$parent": actor_packs.work_path(n.native_pouch),
            "GetDemoOffsetPos": byml.read(arrow_members()[actor_packs.reference(arrow_param_pouch())])[
                "GetDemoOffsetPos"
            ],
            "GetType": LARGE,  # explicit and typed, not only inherited
            "PouchActor": grant,
        },
    )
    resolved = actor_packs.resolve_node([members], n.pouch, builtin=tokens.POUCH_DEFAULT)
    native_pack = item_pack(item)
    native = actor_packs.resolve_node([native_pack], n.native_pouch, builtin=tokens.POUCH_DEFAULT)
    assert byml.same(resolved["GetType"], LARGE) and byml.same(native["GetType"], LARGE)
    # The native grant is the item itself: the Boomerang's pouch names it, the Hammer's names none and grants its
    # canonical ActorName; the pickup's pouch names that grant explicitly either way.
    assert (tokens.GRANT_KEY in native) is (item == BOOMERANG)
    assert tokens.pouch_grant(native, actor_packs.closure([native_pack], item).components) == grant
    unshared = ("GetDemoOffsetPos", tokens.GRANT_KEY)
    assert {k: v for k, v in resolved.items() if k not in unshared} == {
        k: v for k, v in native.items() if k not in unshared
    }  # every other pouch field the item's own
    components = actor_packs.closure([members], n.pickup).components
    assert tokens.pouch_grant(resolved, components) == resolved[tokens.GRANT_KEY] == grant
    assert tokens.canonical(components) == item

    rows = item_pouch_rows()
    out = rows_by_id(pickup_builder.patch_pouch_actor_info(byml.write(rows), [item]))
    native_row = next(row for row in rows if row["__RowId"] == item)
    assert byml.same(out[n.pickup], {**native_row, "PouchGetType": pickup_builder.LARGE, "__RowId": n.pickup})
    assert out[n.pickup]["AssignableItem"] == {BOOMERANG: "Boomerang", HAMMER: "Hammer"}[item]
    assert pickup_builder.pickup_name(OTHER[item]) not in out  # only the selected item's row
    for row in rows:
        assert byml.write(out[row["__RowId"]]) == byml.write(row)
    assert pickup_builder.LARGE_GET_TYPE == LARGE


def test_members_the_item_side_reaches_are_copied_with_their_provenance():
    model = names(BOOMERANG).model
    item = edit(boomerang_pack(), model, MaterialRef="?" + SHARED)
    item[SHARED] = byml.write({"Material": "Item_Boomerang"})
    members, copied = built(BOOMERANG, item)
    assert members[SHARED] == item[SHARED] and copied[SHARED] == getitem.pack_path(BOOMERANG)
    # One the arrow's pack holds with the same bytes stays the arrow's copy.
    arrow = {**arrow_members(), SHARED: item[SHARED]}
    members, copied = built(BOOMERANG, item, arrow)
    assert members[SHARED] == item[SHARED] and copied[SHARED] == getitem.pack_path(songs.PICKUP_DONOR)
    # One it holds with other bytes is refused rather than silently replaced.
    with pytest.raises(PatchError, match="differs from Obj_Arrow_Fire"):
        built(BOOMERANG, item, {**arrow_members(), SHARED: byml.write({"Material": "Item_Arrow_Fire"})})


ARROW_ITEM = actor_packs.work_path(actor_packs.actor_member("Item_Arrow_Fire"))
ARROW_NAME = "?ActorSystem/ActorName/Item_Arrow_Fire.engine__actor__ActorName.bgyml"


def other_grant(item: str) -> str:
    return actor_packs.work_path(actor_packs.actor_member(OTHER[item]))


REFUSALS = [
    (lambda m, item, n: edit(m, n.native_pouch, GetType=U32(murmur3_32(b"Small"))), "not the Large get"),
    (lambda m, item, n: edit(m, n.native_pouch, IsBundle=True), "bundle"),
    (lambda m, item, n: edit(m, n.native_pouch, PouchActor=ARROW_ITEM), "grants"),
    (lambda m, item, n: edit(m, n.native_pouch, PouchActor=other_grant(item)), "grants"),
    (lambda m, item, n: edit(m, n.native_param, ASRef="?AS/Pouch_Longshot.root.asb"), "animation set"),
    (lambda m, item, n: edit(m, n.native_param, AnimationRef=None), "no AnimationRef"),
    (lambda m, item, n: edit(m, n.native_param, ActorNameRef=ARROW_NAME), "not its own"),
    (lambda m, item, n: {k: v for k, v in m.items() if k != n.model}, "is not a member of its pack"),
    (lambda m, item, n: {k: v for k, v in m.items() if k != n.native_param}, "the pack has no"),
]
REFUSAL_IDS = ["small get", "bundle", "grants the arrow", "grants the other item", "animation set", "no animation"]
REFUSAL_IDS += ["another name", "no model member", "no actor parameter"]


@pytest.mark.parametrize("item", ITEMS)
@pytest.mark.parametrize(("change", "message"), REFUSALS, ids=REFUSAL_IDS)
def test_an_item_that_is_not_a_single_canonical_large_grant_on_the_arrow_body_is_refused(change, message, item):
    with pytest.raises(PatchError, match=message):
        built(item, change(item_pack(item), item, names(item)))


INHERITED = "Component/PouchContentParam/Inherited.game__component__PouchContentParam.bgyml"  # synthetic


def inheriting(item: str, **own) -> dict[str, bytes]:
    """``item``'s pack whose pouch member inherits :data:`INHERITED`, a pouch member naming the other item's grant (as
    ``Obj_Armor_Zora``'s inherits ``Obj_Armor_Goron``'s, W56), with ``own`` set on the item's own pouch member."""
    n, members = names(item), item_pack(item)
    parent = byml.read(members[n.native_pouch])["$parent"]
    members[INHERITED] = byml.write({"$parent": parent, "PouchActor": other_grant(item), "IsAutoSaveAfterGet": True})
    return edit(members, n.native_pouch, **{"$parent": actor_packs.work_path(INHERITED), **own})


@pytest.mark.parametrize("item", ITEMS)
def test_a_pouch_chain_whose_parent_names_another_actor_but_whose_effective_grant_is_the_item_is_built(item):
    # W56: the builder compares the pickup's effective grant with the item's, and does not count a PouchActor that a
    # nearer member of its pouch chain overrides.
    n, grant = names(item), actor_packs.work_path(names(item).native_param)
    native = inheriting(item, PouchActor=grant)
    assert actor_packs.actor_member(OTHER[item]) in actor_packs.closure([native], item).actors
    members, copied = built(item, native)
    assert members[INHERITED] == native[INHERITED] and copied[INHERITED] == getitem.pack_path(item)  # its provenance
    packed = actor_packs.closure([members], n.pickup)
    effective = actor_packs.resolve_node([members], n.pouch, builtin=tokens.POUCH_DEFAULT)
    assert tokens.pouch_grant(effective, packed.components) == effective[tokens.GRANT_KEY] == grant
    assert effective["IsAutoSaveAfterGet"] is True  # the inherited member's other fields still apply
    assert packed.actors == {n.native_param, actor_packs.actor_member(OTHER[item])}  # named, not the grant
    assert pickup_builder._overridden_grants([members], packed.components) == {
        n.native_pouch: grant,  # the item's own member: the pickup's own names the grant again
        INHERITED: other_grant(item),
    }


@pytest.mark.parametrize("item", ITEMS)
def test_a_pouch_chain_whose_effective_grant_is_another_actor_is_still_refused(item):
    native = inheriting(item, PouchActor=None) if item == BOOMERANG else inheriting(item)  # the Hammer's names none
    assert tokens.GRANT_KEY not in byml.read(native[names(item).native_pouch])
    with pytest.raises(PatchError, match=re.escape(f"its pouch grants {other_grant(item)!r}, not {item}")):
        built(item, native)
    # Only an overridden PouchActor is not counted: the same actor named by another field is refused.
    grant = actor_packs.work_path(names(item).native_param)
    native = edit(inheriting(item, PouchActor=grant), INHERITED, Extra=other_grant(item))
    with pytest.raises(PatchError, match="names the actors"):
        built(item, native)


def test_an_item_without_a_world_pickup_or_a_broken_arrow_is_refused():
    with pytest.raises(PatchError, match="no world pickup"):  # the Longshot: a fixed higher tier, never a table item
        pickup_builder.pickup_pack("Item_Longshot", arrow=sarc.write(arrow_members()), item_pack=sarc.write({}))
    arrow = {k: v for k, v in arrow_members().items() if k != ARROW_PARAM}
    for item in ITEMS:
        with pytest.raises(PatchError, match="Obj_Arrow_Fire"):
            built(item, arrow=arrow)


def test_actor_info_rows_reserve_both_heaps_and_show_each_native_item():
    rows = item_actor_info()
    out = rows_by_id(pickup_builder.patch_actor_info(byml.write(rows), ITEMS, packs=packs()))
    before = {row["__RowId"]: row for row in rows}
    arrow = before[songs.PICKUP_DONOR]
    # The larger render-info heap: the Boomerang's above the arrow's, the arrow's above the Hammer's.
    render = {BOOMERANG: 29192, HAMMER: ARROW_RENDER_HEAP}
    for item in ITEMS:
        native, new = before[item], out[pickup_builder.pickup_name(item)]
        for field in (*getitem.MODEL_FIELDS, "AnimationResources"):
            assert byml.same(new[field], native[field])
        assert new["ActorName"] == item and new["ELinkUserName"] == pickup_builder.glow_user(item)
        assert "SLinkUserName" not in new
        assert byml.same(new["InstanceHeapSize"], I32(int(arrow["InstanceHeapSize"]) + int(native["InstanceHeapSize"])))
        assert byml.same(new["PreActorRenderInfoHeapSize"], I32(render[item]))
        assert byml.same(new["CalcRadius"], F32(45.0))  # the arrow body's, not the Boomerang's 40 or Hammer's 70
        shown = {*getitem.MODEL_FIELDS, "AnimationResources", "ActorName", "ELinkUserName", "SLinkUserName"}
        heaps = {"InstanceHeapSize", "PreActorRenderInfoHeapSize", "__RowId"}
        assert {k: v for k, v in new.items() if k not in shown | heaps} == {
            k: v for k, v in arrow.items() if k not in shown | heaps
        }  # every other field the arrow body's
    for name, row in before.items():
        assert byml.write(out[name]) == byml.write(row)
    # One item alone inserts its row only.
    alone = rows_by_id(pickup_builder.patch_actor_info(byml.write(rows), [HAMMER], packs={HAMMER: built(HAMMER)[0]}))
    assert set(alone) - set(before) == {pickup_builder.pickup_name(HAMMER)}


@pytest.mark.parametrize("item", ITEMS)
def test_actor_info_row_must_agree_with_its_pack(item):
    rows = item_actor_info()
    for row in rows:
        if row["__RowId"] == item:
            row["AnimationResources"] = [{"ModelProjectName": "Item_Arrow_Fire_Animation"}]
    with pytest.raises(PatchError, match="disagrees"):
        pickup_builder.patch_actor_info(byml.write(rows), [item], packs={item: built(item)[0]})


def test_game_actor_info_rows_are_the_arrows_and_native_rows_stay():
    arrow = {"IsRespawn": True, "MainRigidBodyLayer": "Object", "__RowId": "Obj_Arrow_Fire"}
    rows = by_id([arrow, *({"__RowId": item} for item in ITEMS)])
    out = rows_by_id(pickup_builder.patch_game_actor_info(byml.write(rows), ITEMS))
    for pickup in map(pickup_builder.pickup_name, ITEMS):
        assert out[pickup] == {**arrow, "__RowId": pickup}
    for row in rows:
        assert byml.write(out[row["__RowId"]]) == byml.write(row)
    alone = rows_by_id(pickup_builder.patch_game_actor_info(byml.write(rows), [HAMMER]))
    assert set(alone) - {row["__RowId"] for row in rows} == {pickup_builder.pickup_name(HAMMER)}


@pytest.mark.parametrize("item", ITEMS)
def test_a_native_item_whose_registry_get_is_not_large_is_refused(item):
    rows = item_pouch_rows()
    for row in rows:
        if row["__RowId"] == item:
            row["PouchGetType"] = "Small"
    with pytest.raises(PatchError, match=f"{item} has PouchGetType 'Small'"):
        pickup_builder.patch_pouch_actor_info(byml.write(rows), ITEMS)


@pytest.mark.parametrize("item", ITEMS)
@pytest.mark.parametrize(
    "patch",
    [
        lambda data: pickup_builder.patch_actor_info(data, ITEMS, packs=packs()),
        lambda data: pickup_builder.patch_game_actor_info(data, ITEMS),
        lambda data: pickup_builder.patch_pouch_actor_info(data, ITEMS),
    ],
    ids=["actor", "game", "pouch"],
)
def test_a_table_already_holding_a_pickup_is_refused(patch, item):
    pouch = {row["__RowId"]: row for row in item_pouch_rows()}
    natives = [{**row, **pouch[row["__RowId"]]} if row["__RowId"] in ITEMS else row for row in item_actor_info()]
    pickup = pickup_builder.pickup_name(item)
    with pytest.raises(PatchError, match=pickup):
        patch(byml.write(by_id([*natives, {"__RowId": pickup}])))


def test_the_glow_is_the_ocarina_pickups_own():
    effects = songs.load_effects()
    native = build_table(HEART_USERS)
    ocarinas = [FAIRY, TIME]
    with_ocarinas = pickup_builder.patch_elink(native, ocarinas, effects=effects)
    table = elink.decode(pickup_builder.patch_elink(with_ocarinas, ITEMS, effects=effects))
    users, time = [pickup_builder.glow_user(item) for item in ITEMS], pickup_builder.glow_user(TIME)
    assert sorted(table.user_names()) == sorted(
        [*elink.decode(native).user_names(), *map(pickup_builder.glow_user, ocarinas), *users]
    )
    for user in users:
        assert users_snapshot(table, [user])[user] == users_snapshot(table, [time])[time]
    with pytest.raises(PatchError, match="already has the user"):
        pickup_builder.patch_elink(pickup_builder.patch_elink(native, ITEMS, effects=effects), ITEMS, effects=effects)


def romfs_files() -> dict[str, bytes]:
    """The songs' synthetic romfs with both items' packs and rows."""
    files = native_files()
    files[getitem.pack_path(songs.PICKUP_DONOR)] = sarc.write(arrow_members())
    for item in ITEMS:
        files[getitem.pack_path(item)] = sarc.write(item_pack(item))
    files[songs.ACTOR_INFO] = byml.write(by_id([*byml.read(files[songs.ACTOR_INFO]), *item_actor_rows()]))
    item_rows = [row for row in item_pouch_rows() if row["__RowId"] in ITEMS]
    files[songs.POUCH_ACTOR_INFO] = byml.write(by_id([*byml.read(files[songs.POUCH_ACTOR_INFO]), *item_rows]))
    return files


def test_build_composes_with_the_song_step_and_leaves_static_to_it(tmp_path, zsdic_pack):
    files = romfs_files()
    write_romfs(tmp_path, zsdic_pack, files)
    song = songs.build(tmp_path, pickups=True)
    world = pickup_builder.build(tmp_path, ITEMS, with_static=False)
    tables = (pickup_builder.ACTOR_INFO, pickup_builder.GAME_ACTOR_INFO, pickup_builder.POUCH_ACTOR_INFO)
    pickups = {item: pickup_builder.pickup_name(item) for item in ITEMS}
    assert set(world.new_files) == {getitem.pack_path(pickup) for pickup in pickups.values()}
    for item, pickup in pickups.items():
        members, copied = built(item)
        file = world.new_files[getitem.pack_path(pickup)]
        assert sarc.read(file.data) == members and dict(file.copied) == copied
    for path in (*tables, songs.ELINK):
        data = files[path]
        for step in (song.changes, world.changes):
            data = step[path](data)
        if path == songs.ELINK:
            users = set(elink.decode(data).user_names())
            assert {*map(pickup_builder.glow_user, ITEMS), *map(songs.user_name, getitem.SONG_MODELS)} <= users
            continue
        ids = list(rows_by_id(data))
        assert ids == sorted(ids, key=str.encode) and set(pickups.values()) <= set(ids)
        assert {songs.pickup_name(song) for song in getitem.SONG_MODELS} <= set(ids)
    # Alone, the step grows static with the light its glow plays; after the song step it would clone it twice.
    alone = pickup_builder.build(tmp_path, ITEMS)
    grown = alone.changes[songs.STATIC](files[songs.STATIC])
    assert songs.LIGHT in vfx.effect_names(byml.read(grown)["PtclBin"].data)
    with pytest.raises(PatchError, match="already exists"):
        alone.changes[songs.STATIC](song.changes[songs.STATIC](files[songs.STATIC]))


def test_build_reads_exactly_its_native_inputs_and_refuses_an_existing_pack(tmp_path, zsdic_pack):
    inputs = pickup_builder.native_inputs(ITEMS)
    assert {getitem.pack_path(item) for item in ITEMS} <= set(inputs)
    keep = {path.removesuffix(".zs") for path in inputs}
    kept = {k: v for k, v in romfs_files().items() if k.removesuffix(".zs") in keep}
    write_romfs(tmp_path / "dump", zsdic_pack, kept)
    delivery = pickup_builder.build(tmp_path / "dump", ITEMS)
    for item in ITEMS:
        pickup = pickup_builder.pickup_name(item)
        members = sarc.read(delivery.new_files[getitem.pack_path(pickup)].data)
        get_type, grant = pouch_get(members, pickup)
        assert grant == actor_packs.work_path(actor_packs.actor_member(item))
        assert byml.same(get_type, LARGE)
    for pickup in map(pickup_builder.pickup_name, ITEMS):
        root = tmp_path / pickup
        write_romfs(root, zsdic_pack, {**kept, getitem.pack_path(pickup): sarc.write({})})
        with pytest.raises(PatchError, match=f"already has .*{pickup}"):
            pickup_builder.build(root, ITEMS)


@pytest.mark.dump
def test_dump_single_item_pickups_write_with_the_ocarina_pickups(romfs, tmp_path):
    ocarinas = pickup_builder.build(romfs, ocarina_pickup.PICKUPS, with_static=False)
    world = pickup_builder.build(romfs, ITEMS, with_static=False)
    pickups = {item: pickup_builder.pickup_name(item) for item in ITEMS}
    assert set(world.new_files) == {getitem.pack_path(pickup) for pickup in pickups.values()}
    out = tmp_path / "seed"
    write(
        Plan([], [], []),
        romfs,
        out,
        extra_changes=(ocarinas.changes, world.changes),
        new_files={**ocarinas.new_files, **world.new_files},
    )
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)

    def read(path):
        return dictionaries.decompress(path, (out / "romfs" / path).read_bytes())

    def dump(path):
        return dictionaries.decompress(path, (romfs / path).read_bytes())

    def effective_pouch(members, components):
        return actor_packs.resolve_node(
            [members], actor_packs.reference(components["PouchContentRef"]), builtin=tokens.POUCH_DEFAULT
        )

    arrow = actor_packs.closure([sarc.read(dump(getitem.pack_path(songs.PICKUP_DONOR)))], songs.PICKUP_DONOR)
    table = rstb.read(read(rstb.TABLE_PATH))
    actor, original = rows_by_id(read(pickup_builder.ACTOR_INFO)), rows_by_id(dump(pickup_builder.ACTOR_INFO))
    pouches = rows_by_id(read(pickup_builder.POUCH_ACTOR_INFO))
    original_pouches = rows_by_id(dump(pickup_builder.POUCH_ACTOR_INFO))
    for item, pickup in pickups.items():
        path = getitem.pack_path(pickup)
        pack = sarc.read(read(path))
        assert pack == sarc.read(world.new_files[path].data)
        components = actor_packs.closure([pack], pickup).components
        for key in ("ASRef", "ASInfoRef", "PhysicsRef", "AIInfoRef"):  # the arrow's body and floor spin
            assert components[key] == arrow.components[key]
        native = sarc.read(dump(getitem.pack_path(item)))
        native_components = actor_packs.closure([native], item).components
        assert native_components["ASRef"] == components["ASRef"]
        assert actor_packs.reference(native_components["GameParameterTableRef"]) not in pack  # no weapon side
        # The canonical single Large grant, the native pouch's own (named, or the canonical ActorName).
        pouch, native_pouch = effective_pouch(pack, components), effective_pouch(native, native_components)
        assert tokens.canonical(components) == item
        assert tokens.pouch_grant(pouch, components) == tokens.pouch_grant(native_pouch, native_components)
        assert tokens.pouch_grant(pouch, components) == actor_packs.work_path(actor_packs.actor_member(item))
        assert byml.same(pouch["GetType"], pickup_builder.LARGE_GET_TYPE) and not pouch.get(tokens.BUNDLE_KEY)
        model = byml.read(pack[actor_packs.reference(components["ModelInfoRef"])])
        animations = byml.read(pack[actor_packs.reference(components["AnimationRef"])])["AnimationResources"]
        for name in (
            f"Model/{model['ModelProjectName']}.{model['FmdbName']}.bfres.zs",
            *(f"Model/{entry['ModelProjectName']}.anim.bfres.zs" for entry in animations),
            getitem.ANIMATION_SET + ".zs",
        ):
            assert (romfs / name).is_file(), name
        for name, source in world.new_files[path].copied.items():
            assert table.get(name) is not None and pack[name] == sarc.read(dump(source))[name]
            if source == getitem.pack_path(item):
                assert pack[name] == native[name]
        assert table.get(path) == rstb.required_size(path, len(read(path)))
        heaps = {
            field: (int(original[songs.PICKUP_DONOR][field]), int(original[item][field]), int(actor[pickup][field]))
            for field in ("InstanceHeapSize", "PreActorRenderInfoHeapSize")
        }
        print(f"arrow, {item}, pickup heaps:", heaps)
        assert heaps["InstanceHeapSize"][2] == heaps["InstanceHeapSize"][0] + heaps["InstanceHeapSize"][1]
        assert heaps["PreActorRenderInfoHeapSize"][2] == max(heaps["PreActorRenderInfoHeapSize"][:2])
        assert actor[pickup]["ActorName"] == item and actor[pickup]["ELinkUserName"] == pickup_builder.glow_user(item)
        assert byml.same(
            pouches[pickup], {**original_pouches[item], "PouchGetType": pickup_builder.LARGE, "__RowId": pickup}
        )
    for registry in tokens.REGISTRIES:
        rows, originals = rows_by_id(read(registry)), rows_by_id(dump(registry))
        assert list(rows) == sorted(rows, key=str.encode) and set(pickups.values()) <= set(rows)
        for name, row in originals.items():
            assert byml.write(rows[name]) == byml.write(row)
    users = set(elink.decode(read(songs.ELINK)).user_names())
    assert {*map(pickup_builder.glow_user, ITEMS), *map(pickup_builder.glow_user, ocarina_pickup.PICKUPS)} <= users


# ---------------------------------------------------------------------------------------------------------------
# W18 for single items: their packs follow the settings, where the table admits (or trials) them


def test_other_items_are_built_by_settings_where_the_table_admits_or_trials_them(monkeypatch):
    every = tuple(TABLE.location_types)
    assert pickup_builder.items_for(("Chest", "Freestanding")) == [
        BOOMERANG,
        HAMMER,
        *PHASE_TWO,
        *PHASE_THREE,
        *PHASE_FOUR,
        *PHASE_FIVE,
    ]
    assert pickup_builder.items_for(("Chest", "Rupee", "BossHeart")) == [
        BOOMERANG,
        HAMMER,
        *PHASE_TWO,
        *PHASE_THREE,
        *PHASE_FOUR,
        *PHASE_FIVE,
    ]
    assert pickup_builder.items_for(("Chest", "Token", "Gift")) == []
    assert not {FAIRY, TIME, *getitem.SONG_MODELS} & set(pickup_builder.items_for(every))  # own rules
    # The parser still understands a trial: a synthetic table with the Boomerang on trial at Freestanding only and
    # the Hammer admitted at Rupee only (phase 2's and plan task 12's items keep their three kinds).
    data = tomllib.loads(pickup_table.TABLE_TOML.read_text(encoding="utf-8"))
    boomerang, hammer = data["items"]["Boomerang"], data["items"]["Megaton Hammer"]
    boomerang["trial"] = {"Freestanding": "a trial row (synthetic evidence for a test)"}
    boomerang["admitted"] = {}
    hammer["admitted"] = {"Rupee": "a played row (synthetic evidence for a test)"}
    synthetic = pickup_table.parse(data, source="<test>")
    monkeypatch.setattr(pickup_table, "table", lambda: synthetic)
    assert pickup_builder.items_for(("Chest", "Freestanding")) == [
        *PHASE_TWO,
        *PHASE_THREE,
        *PHASE_FOUR,
        *PHASE_FIVE,
    ]  # a trial is not built for a public seed
    assert pickup_builder.items_for(("Chest", "Freestanding"), trial=True) == [
        BOOMERANG,
        *PHASE_TWO,
        *PHASE_THREE,
        *PHASE_FOUR,
        *PHASE_FIVE,
    ]
    assert pickup_builder.items_for(("Chest", "Rupee", "BossHeart", "Token", "Gift"), trial=True) == [
        HAMMER,
        *PHASE_TWO,
        *PHASE_THREE,
        *PHASE_FOUR,
        *PHASE_FIVE,
    ]
    assert pickup_builder.items_for(("Chest", "Rupee")) == [HAMMER, *PHASE_TWO, *PHASE_THREE, *PHASE_FOUR, *PHASE_FIVE]
    assert pickup_builder.items_for(("Chest", "BossHeart")) == [*PHASE_TWO, *PHASE_THREE, *PHASE_FOUR, *PHASE_FIVE]
    assert pickup_builder.items_for(("Chest", "Freestanding", "Rupee"), trial=True) == [
        BOOMERANG,
        HAMMER,
        *PHASE_TWO,
        *PHASE_THREE,
        *PHASE_FOUR,
        *PHASE_FIVE,
    ]


def test_the_songs_and_ocarinas_own_rows_get_the_large_get_and_nothing_else_changes():
    """W35: the game reads the granted item's own row (played, WP-B2b), so that row is Large in every seed."""
    assert pickup_builder.large_get_actors() == [
        e.actor for e in TABLE.items.values() if e.actor in {FAIRY, TIME, *SONGS}
    ]
    rows = [
        {"__RowId": BOOMERANG, "PouchGetType": "Large"},
        {"__RowId": "Item_Arrow_Fire", "PouchGetType": "Small"},
        {"__RowId": FAIRY, "PouchGetType": "Small", "OcarinaTypeValue": byml.I32(1)},
        {"__RowId": TIME, "PouchGetType": "Large", "OcarinaTypeValue": byml.I32(2)},
        *({"__RowId": song, "PouchGetType": "Small", "PouchSpecialDeal": "Melody"} for song in SONGS),
    ]
    rows.sort(key=lambda r: r["__RowId"].encode())
    out = rows_by_id(pickup_builder.patch_large_gets(byml.write(rows)))
    assert list(out) == [r["__RowId"] for r in rows]
    for row in rows:
        expected = {**row, "PouchGetType": "Large"} if row["__RowId"] in {FAIRY, TIME, *SONGS} else row
        assert byml.write(out[row["__RowId"]]) == byml.write(expected)
    assert pickup_builder.large_get_changes() == {pickup_builder.POUCH_ACTOR_INFO: pickup_builder.patch_large_gets}
    with pytest.raises(PatchError, match="no row"):
        pickup_builder.patch_large_gets(byml.write([r for r in rows if r["__RowId"] != FAIRY]))


# ---------------------------------------------------------------------------------------------------------------
# Plan task 12 (12.2, W62, W63, W65): a bundle keeps its grant on the arrow body, synthetic packs only

BOMBS = "Item_BombBundle_Small"  # a table bundle built with [builders.bundle]
BOMBCHUS = "Item_BombchuBundle_Small"  # a table bundle with a Large get of its own (W66: the first case of W67)
BUNDLED = actor_packs.work_path(actor_packs.actor_member("Item_Bomb"))
SMALL = U32(murmur3_32(b"Small"))
RED, GREEN = "Obj_Rupee_Red", "Obj_Rupee_Green"
WALLET = actor_packs.work_path(actor_packs.actor_member("Item_Wallet_Small"))
RUPEE_DEFAULT = "Component/PouchContentParam/RupeeDefault.game__component__PouchContentParam.bgyml"  # synthetic
W63 = {"IsPlayGetEventPouchMax": True}  # W67: no bundle writes PlayGetEventManyTimes (repeat_get = false)
REPEATING = {"PlayGetEventManyTimes": True, **W63}  # what a repeat_get = true builder would write (none does)
TOUCH_FETCH = pickup_table.Contract(pickup_table.TOUCH, True)


def renamed_pack(members: dict[str, bytes], old: str, new: str) -> dict[str, bytes]:
    return {name.replace(old, new): byml.write(renamed(byml.read(data), old, new)) for name, data in members.items()}


def bundle_pouch(actor: str) -> str:
    return f"Component/PouchContentParam/{actor}.game__component__PouchContentParam.bgyml"


def bundle_pack(actor: str = BOMBS, num: int = 3, **pouch) -> dict[str, bytes]:
    """A synthetic bundle in the Hammer's shape (no game data): its pouch a bundle of ``num`` ``Item_Bomb`` naming no
    ``PouchActor``, with no GetType (the engine's default get, as the native bombs, nuts and sticks), plus ``pouch``."""
    members = renamed_pack(hammer_pack(), HAMMER, actor)
    node = {
        "$parent": actor_packs.work_path(tokens.POUCH_DEFAULT),
        "Category": U32(957554845),
        tokens.BUNDLE_KEY: True,
        "BundleActor": BUNDLED,
        "BundleActorNum": I32(num),
        **pouch,
    }
    members[bundle_pouch(actor)] = byml.write({k: v for k, v in node.items() if v is not None})
    return members


def bundle_pouch_row(actor: str = BOMBS, get: str = "Small") -> dict:
    return {
        "BundleActor": "Item_Bomb",
        "BundleActorNum": I32(3),
        "PouchCategory": "Material",
        "PouchGetType": get,
        "PouchSpecialDeal": "None",
        "PouchTabCategory": "Item",
        "__RowId": actor,
    }


def effective_pouch(members: dict[str, bytes], actor: str) -> dict:
    components = actor_packs.closure([members], actor).components
    return actor_packs.resolve_node(
        [members], actor_packs.reference(components["PouchContentRef"]), builtin=tokens.POUCH_DEFAULT
    )


def test_the_bundle_builders_keep_the_grant_and_the_native_get():
    for name in ("bundle", "native_bundle"):
        options = TABLE.builders[name]
        assert (options.bundle, options.pouch_get_type, options.large_get) == ("keep", "inherited", False)  # W65
        assert options.repeat_get is False  # W67
    assert {name for name, options in TABLE.builders.items() if options.bundle == "keep"} == {"bundle", "native_bundle"}
    assert pickup_builder.options(BOMBS) is TABLE.builders["bundle"]
    assert pickup_builder.options(BOMBCHUS) is TABLE.builders["bundle"]  # W67: one builder for every ammo bundle
    assert BOMBS not in pickup_builder.large_get_actors()  # W35 leaves every bundle's own row alone
    assert BOMBCHUS not in pickup_builder.large_get_actors()


@pytest.mark.parametrize("contract", [pickup_table.PLAIN, TOUCH_FETCH], ids=["button", "touch"])
def test_a_bundle_pickup_keeps_the_native_count_and_multiplies_nothing(contract):
    """The no-multiplication test (plan 12.2): a fake bundle of 3. The pickup's own pouch member is ``$parent`` + the
    contract's field + W63's field, never PlayGetEventManyTimes (W67), nothing else; the effective pouch is the native
    bundle's but for those."""
    native = bundle_pack()
    members, _ = build_pack(BOMBS, native, contract=contract)
    pickup = pickup_builder.pickup_name(BOMBS, contract)
    own = byml.read(members[songs.pouch_member(pickup)])
    fields = {**({"DefaultAutoGet": True} if contract == TOUCH_FETCH else {}), **W63}
    assert own == {"$parent": actor_packs.work_path(bundle_pouch(BOMBS)), **fields}
    assert pickup_builder.REPEAT_GET not in effective_pouch(members, pickup)  # W67: the chain's own (unset) stands
    for key in ("PouchActor", "IsBundle", "BundleActor", "BundleActorNum", "GetType", "GetDemoOffsetPos"):
        assert key not in own, key
    mine, theirs = effective_pouch(members, pickup), effective_pouch(native, BOMBS)
    free = ("DefaultAutoGet", *W63)
    assert {k: v for k, v in mine.items() if k not in free} == {k: v for k, v in theirs.items() if k not in free}
    assert (mine["IsBundle"], mine["BundleActor"], mine["BundleActorNum"]) == (True, BUNDLED, I32(3))
    assert "GetType" not in mine  # W65: no get written, the native one (the engine's default)
    assert tokens.pouch_grant(mine, actor_packs.closure([members], pickup).components) is None
    assert pickup_builder.collection(members, pickup) == contract
    # The registry row is the bundle's own, renamed: its BundleActor, count and native get kept (W65).
    rows = by_id([*item_pouch_rows(), bundle_pouch_row()])
    out = rows_by_id(pickup_builder.patch_pouch_actor_info(byml.write(rows), [BOMBS], contracts={BOMBS: (contract,)}))
    assert byml.same(out[pickup], {**bundle_pouch_row(), "__RowId": pickup})
    for row in rows:
        assert byml.write(out[row["__RowId"]]) == byml.write(row)


def test_a_bundles_large_get_stays_its_own_and_a_button_over_an_auto_get_chain_turns_it_off():
    # Bombchus: the chain gives Large itself; the pickup writes nothing more (W65). The arrows: the chain sets
    # DefaultAutoGet; a button spot writes it false (run WP20, row N4).
    members, _ = build_pack(BOMBS, bundle_pack(GetType=LARGE, DefaultAutoGet=True))
    pickup = pickup_builder.pickup_name(BOMBS)
    own = byml.read(members[songs.pouch_member(pickup)])
    assert own == {"$parent": actor_packs.work_path(bundle_pouch(BOMBS)), "DefaultAutoGet": False, **W63}
    assert byml.same(effective_pouch(members, pickup)["GetType"], LARGE)
    rows = by_id([*item_pouch_rows(), bundle_pouch_row(get="Large")])
    out = rows_by_id(pickup_builder.patch_pouch_actor_info(byml.write(rows), [BOMBS], packs={BOMBS: members}))
    assert out[pickup]["PouchGetType"] == "Large"
    small, _ = build_pack(BOMBS, bundle_pack(GetType=SMALL))
    assert byml.same(effective_pouch(small, pickup)["GetType"], SMALL)  # a Small get stays Small


@pytest.mark.parametrize("contract", [pickup_table.PLAIN, TOUCH_FETCH], ids=["button", "touch"])
def test_the_bombchus_play_their_large_get_once(contract):
    """W66 (BBender, 2026-12-09, run WP31 rows BC1/BC2/A2: the game's own drop plays its Large get once; every bundle
    since W67): ``repeat_get = false`` writes no ``PlayGetEventManyTimes`` at either contract, the touch fields too; the
    chain's own value (here unset, as the game's) stands; ``IsPlayGetEventPouchMax`` stays true (W63)."""
    native = bundle_pack(BOMBCHUS, 5, GetType=LARGE)
    members, _ = build_pack(BOMBCHUS, native, contract=contract)
    pickup = pickup_builder.pickup_name(BOMBCHUS, contract)
    own = byml.read(members[songs.pouch_member(pickup)])
    touch = {"DefaultAutoGet": True} if contract == TOUCH_FETCH else {}
    assert own == {"$parent": actor_packs.work_path(bundle_pouch(BOMBCHUS)), **touch, "IsPlayGetEventPouchMax": True}
    mine = effective_pouch(members, pickup)
    assert pickup_builder.REPEAT_GET not in mine and mine["IsPlayGetEventPouchMax"] is True
    assert byml.same(mine["GetType"], LARGE) and mine["BundleActorNum"] == I32(5)
    assert pickup_builder.collection(members, pickup) == contract


def test_a_bombchu_chain_that_repeats_its_get_is_refused():
    with pytest.raises(PatchError, match="repeat_get = false .W66., but its pouch chain sets PlayGetEventManyTimes"):
        build_pack(BOMBCHUS, bundle_pack(BOMBCHUS, 5, GetType=LARGE, PlayGetEventManyTimes=True))
    # The chain setting it false stays the native value: nothing is written over it.
    members, _ = build_pack(BOMBCHUS, bundle_pack(BOMBCHUS, 5, GetType=LARGE, PlayGetEventManyTimes=False))
    assert effective_pouch(members, pickup_builder.pickup_name(BOMBCHUS))["PlayGetEventManyTimes"] is False


def test_the_pouch_fields_follow_repeat_get_and_only_a_kept_bundle_drops_it():
    first = TABLE.builders["bundle"]
    assert (first.repeat_get, TABLE.builders["native_bundle"].repeat_get) == (False, False)  # W67
    repeating = dataclasses.replace(first, repeat_get=True)  # the option's other value, which no builder declares
    assert pickup_builder.pouch_fields_for(repeating, touch=True) == (pickup_builder.TOUCH_FIELDS, REPEATING)
    assert pickup_builder.pouch_fields_for(first, touch=True) == (
        {"DefaultAutoGet": True, "IsPlayGetEventPouchMax": True},
        {"IsPlayGetEventPouchMax": True},
    )
    assert pickup_builder.pouch_fields_for(first, touch=False) == ({}, {"IsPlayGetEventPouchMax": True})
    item = TABLE.builders["item"]
    assert item.repeat_get and pickup_builder.pouch_fields_for(item, touch=True) == (pickup_builder.TOUCH_FIELDS, {})
    with pytest.raises(PatchError, match='repeat_get = false is a bundle = "keep" option'):
        pickup_builder.pouch_fields_for(dataclasses.replace(item, repeat_get=False), touch=True)


BUNDLE_REFUSALS = [
    ({"IsBundle": None}, "is no bundle"),
    ({"BundleActor": None}, "is no bundle"),
    ({"PouchActor": BUNDLED}, "none is kept"),
    ({"Extra": actor_packs.work_path(actor_packs.actor_member(HAMMER))}, "names the actors"),
    # W64: no ammo pickup names a container; a bag in its effective pouch is another actor, refused
    ({"SmallBagActor": actor_packs.work_path(actor_packs.actor_member("Item_BombBag_Small"))}, "names the actors"),
]


@pytest.mark.parametrize(
    ("pouch", "message"),
    BUNDLE_REFUSALS,
    ids=["not a bundle", "no bundled actor", "grant", "other actor", "a container"],
)
def test_a_kept_bundle_that_would_change_its_grant_is_refused(pouch, message):
    with pytest.raises(PatchError, match=message):
        build_pack(BOMBS, bundle_pack(**pouch))


def test_a_single_item_builder_still_refuses_a_bundle():
    assert TABLE.builders["item"].bundle == "refuse"
    hammer = edit(hammer_pack(), names(HAMMER).native_pouch, IsBundle=True)
    with pytest.raises(PatchError, match="a bundle, whose grant a world pickup would change"):
        built(HAMMER, hammer)


def red_rupee_pack() -> dict[str, bytes]:
    """A synthetic red rupee in the game's shape (no game data): a touch, fetchable floor actor whose pouch member
    writes ``SmallBagActor`` empty over a parent that names the wallet, a bundle of 20 green rupees; an animation set
    other than the arrow body's (``animation_set = "body"``)."""
    members = bundle_pack(RED, 20)
    param = actor_packs.actor_member(RED)
    members = edit(members, param, ASRef="?AS/Item_Rupee_Green.root.asb")
    members[RUPEE_DEFAULT] = byml.write(
        {
            "$parent": actor_packs.work_path(tokens.POUCH_DEFAULT),
            "DefaultAutoGet": True,
            "SmallBagActor": WALLET,
            tokens.BUNDLE_KEY: True,
            "BundleActor": actor_packs.work_path(actor_packs.actor_member(GREEN)),
            "BundleActorNum": I32(20),
        }
    )
    members[bundle_pouch(RED)] = byml.write({"$parent": actor_packs.work_path(RUPEE_DEFAULT), "SmallBagActor": ""})
    return members


def test_the_red_rupee_variant_at_the_heart_spots_keeps_its_bundle_of_20():
    native = red_rupee_pack()
    assert pickup_builder.collection(native, RED) == TOUCH_FETCH  # the game's own rupee: touch and fetch (Rupee)
    members, _ = build_pack(RED, native)
    pickup = pickup_builder.pickup_name(RED)
    assert pickup == "Obj_Clawshot_Rupee_Red" and pickup_builder.options(RED) is TABLE.builders["native_bundle"]
    own = byml.read(members[songs.pouch_member(pickup)])
    assert own == {"$parent": actor_packs.work_path(bundle_pouch(RED)), "DefaultAutoGet": False, **W63}
    mine = effective_pouch(members, pickup)
    assert (mine["BundleActorNum"], mine["SmallBagActor"], "GetType" in mine) == (I32(20), "", False)
    assert pickup_builder.collection(members, pickup) == pickup_table.PLAIN  # button, no fetch at the heart spots
    packed = actor_packs.closure([members], pickup)
    # The wallet its parent names is overridden by the empty SmallBagActor: not counted (12.2's closure check).
    assert actor_packs.actor_member("Item_Wallet_Small") in packed.actors
    assert pickup_builder._overridden([members], packed.components, pickup_builder.BUNDLE_OVERRIDABLE) == {
        RUPEE_DEFAULT: {"SmallBagActor": WALLET}
    }
    with pytest.raises(PatchError, match="the game's own actor serves the"):  # at a rupee spot the game's own rupee
        build_pack(RED, native, contract=TOUCH_FETCH)
    # Its colour is a model variation of the shared rupee model: GameActorInfo's ModelVariationAnims copied.
    arrow = {"IsRespawn": True, "__RowId": songs.PICKUP_DONOR}
    variation = [{"Name": "Color", "Frame": F32(2.0)}]
    rows = by_id([arrow, {"__RowId": RED, "ModelVariationAnims": variation}])
    out = rows_by_id(pickup_builder.patch_game_actor_info(byml.write(rows), [RED]))
    assert out[pickup] == {**arrow, "ModelVariationAnims": variation, "__RowId": pickup}


def test_a_wallet_named_by_an_effective_field_is_refused_for_the_red_rupee():
    native = red_rupee_pack()
    native[bundle_pouch(RED)] = byml.write({"$parent": actor_packs.work_path(RUPEE_DEFAULT)})  # no override
    with pytest.raises(PatchError, match="names the actors"):
        build_pack(RED, native)


TABLE_BUNDLES = [entry.actor for entry in TABLE.items.values() if entry.grant == "bundle" and entry.builder is not None]


@pytest.mark.dump
@pytest.mark.parametrize("actor", TABLE_BUNDLES)
def test_dump_every_table_bundle_keeps_its_native_grant_and_get(romfs, tmp_path, actor):
    """Plan task 12 (12.2, W63, W65) over the dump: every bundle of the table, at each contract it has a pickup for,
    keeps the native bundle's effective pouch but for the contract's fields and W63's one (``repeat_get = false``,
    W67: no ``PlayGetEventManyTimes``), names no PouchActor, and its
    registry row is the native bundle's renamed; every native row is unchanged."""
    entry = next(e for e in TABLE.items.values() if e.actor == actor)
    own_contract = None if entry.generated else TABLE.native_contract(entry)
    contracts = tuple(c for c in (pickup_table.PLAIN, TOUCH_FETCH) if c != own_contract)
    delivery = pickup_builder.build(romfs, [actor], contracts={actor: contracts})
    out = tmp_path / "seed"
    write(Plan([], [], []), romfs, out, extra_changes=(delivery.changes,), new_files=delivery.new_files)
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)

    def read(name):
        return dictionaries.decompress(name, (out / "romfs" / name).read_bytes())

    def dump(name):
        return dictionaries.decompress(name, (romfs / name).read_bytes())

    native = sarc.read(dump(getitem.pack_path(actor)))
    theirs = effective_pouch(native, actor)
    rows = {registry: rows_by_id(read(registry)) for registry in tokens.REGISTRIES}
    originals = {registry: rows_by_id(dump(registry)) for registry in tokens.REGISTRIES}
    repeat = TABLE.options(entry).repeat_get  # false for every bundle (W67): its get plays in full once
    fields = REPEATING if repeat else W63
    free = ("DefaultAutoGet", *fields)
    for contract in contracts:
        pickup = pickup_builder.pickup_name(actor, contract)
        pack = sarc.read(read(getitem.pack_path(pickup)))
        own = byml.read(pack[songs.pouch_member(pickup)])
        mine = effective_pouch(pack, pickup)
        print(pickup, "own:", own, "native:", {k: theirs.get(k) for k in ("GetType", "DefaultAutoGet", *REPEATING)})
        assert set(own) <= {"$parent", *free}, own
        assert {k: v for k, v in mine.items() if k not in free} == {k: v for k, v in theirs.items() if k not in free}
        assert all(mine[key] is True for key in fields)
        assert repeat or mine.get(pickup_builder.REPEAT_GET) is not True
        assert mine[tokens.BUNDLE_KEY] and tokens.GRANT_KEY not in mine
        assert not mine.get("SmallBagActor") and not mine.get("ExpansionMaxNumActor")  # W64: names no container
        assert pickup_builder.collection(pack, pickup) == contract
        native_row = originals[songs.POUCH_ACTOR_INFO][actor]
        assert byml.same(rows[songs.POUCH_ACTOR_INFO][pickup], {**native_row, "__RowId": pickup})
    for registry in tokens.REGISTRIES:
        for name, row in originals[registry].items():
            assert byml.write(rows[registry][name]) == byml.write(row)


# ---------------------------------------------------------------------------------------------------------------
# Plan task 13 (A13.1, spec 2.5 P4 part): a bottle keeps its native contents on the arrow body, synthetic packs only

BOTTLE, MILK = "Item_Bottle", "Item_Bottle_Milk"
BOTTLE_DEAL = U32(murmur3_32(b"Bottle"))
BOTTLE_CONTENTS = {BOTTLE: None, MILK: "MaxMilk"}  # the registry row's BottleItem: none is an empty bottle


def bottle_pack(actor: str) -> dict[str, bytes]:
    """A synthetic bottle in the Hammer's shape (no game data): its pouch names no ``PouchActor``, has the Large get
    and the bottle's special deal, and sets the automatic get and the repeated get as the native bottles' chain."""
    members = renamed_pack(hammer_pack(), HAMMER, actor)
    members[bundle_pouch(actor)] = byml.write(
        {
            "$parent": actor_packs.work_path(tokens.POUCH_DEFAULT),
            "Category": U32(957554845),
            "GetType": LARGE,
            "SpecialDeal": BOTTLE_DEAL,
            "DefaultAutoGet": True,
            "PlayGetEventManyTimes": True,
        }
    )
    return members


def bottle_pouch_row(actor: str) -> dict:
    row = {
        "ActionGuideType": "Bottle",
        "AssignableItem": "BottleA",
        "BottleItem": BOTTLE_CONTENTS[actor],
        "BundleActorNum": I32(1),
        "PouchCategory": "Material",
        "PouchGetType": "Large",
        "PouchSpecialDeal": "Bottle",
        "PouchTabCategory": "Item",
        "__RowId": actor,
    }
    return {k: v for k, v in row.items() if v is not None}


def test_the_bottles_are_built_by_the_single_item_builder():
    for actor in BOTTLE_CONTENTS:
        entry = next(e for e in TABLE.items.values() if e.actor == actor)
        assert (entry.grant, entry.generated, entry.builder) == ("bottle", True, "item")
        assert pickup_builder.options(actor) is TABLE.builders["item"]
    assert [pickup_builder.pickup_name(actor) for actor in BOTTLE_CONTENTS] == [
        "Obj_Clawshot_Item_Bottle",
        "Obj_Clawshot_Item_Bottle_Milk",
    ]


@pytest.mark.parametrize("contract", [pickup_table.PLAIN, TOUCH_FETCH], ids=["button", "touch"])
@pytest.mark.parametrize("actor", list(BOTTLE_CONTENTS))
def test_a_bottle_pickup_keeps_its_native_contents_and_grants_the_bottle_once(actor, contract):
    """Spec 2.5 (P4 part): the pickup's pouch grants the native bottle actor itself, once, with the bottle's special
    deal and Large get; its registry row is the bottle's own renamed, so the contents (``BottleItem``) and the slot
    rule (``AssignableItem``, ``PouchSpecialDeal``) are the native ones. Only the contract's fields differ."""
    native = bottle_pack(actor)
    members, _ = build_pack(actor, native, contract=contract)
    pickup = pickup_builder.pickup_name(actor, contract)
    grant = actor_packs.work_path(actor_packs.actor_member(actor))
    mine, theirs = effective_pouch(members, pickup), effective_pouch(native, actor)
    free = ("GetDemoOffsetPos", tokens.GRANT_KEY, *pickup_builder.TOUCH_FIELDS)
    assert {k: v for k, v in mine.items() if k not in free} == {k: v for k, v in theirs.items() if k not in free}
    assert byml.same(mine["SpecialDeal"], BOTTLE_DEAL) and byml.same(mine["GetType"], LARGE)
    components = actor_packs.closure([members], pickup).components
    assert tokens.pouch_grant(mine, components) == mine[tokens.GRANT_KEY] == grant
    assert tokens.canonical(components) == actor
    assert not mine.get(tokens.BUNDLE_KEY) and "BundleActor" not in mine  # one bottle, never a bundle
    assert mine["DefaultAutoGet"] is (contract == TOUCH_FETCH)  # the button over the bottles' auto get (WP20 N4)
    assert mine["PlayGetEventManyTimes"] is True  # the native chain's: every bottle plays its get
    assert pickup_builder.collection(members, pickup) == contract
    rows = by_id([*item_pouch_rows(), *(bottle_pouch_row(a) for a in BOTTLE_CONTENTS)])
    out = rows_by_id(pickup_builder.patch_pouch_actor_info(byml.write(rows), [actor], contracts={actor: (contract,)}))
    assert byml.same(out[pickup], {**bottle_pouch_row(actor), "__RowId": pickup})
    assert out[pickup].get("BottleItem") == BOTTLE_CONTENTS[actor]
    assert (out[pickup]["AssignableItem"], out[pickup]["PouchSpecialDeal"]) == ("BottleA", "Bottle")
    for row in rows:
        assert byml.write(out[row["__RowId"]]) == byml.write(row)


def test_the_milk_bottles_pickup_holds_nothing_of_the_empty_bottles_row_or_pack():
    members, _ = build_pack(MILK, bottle_pack(MILK))
    rows = by_id([*item_pouch_rows(), *(bottle_pouch_row(a) for a in BOTTLE_CONTENTS)])
    out = rows_by_id(pickup_builder.patch_pouch_actor_info(byml.write(rows), [MILK]))
    assert pickup_builder.pickup_name(BOTTLE) not in out and out[pickup_builder.pickup_name(MILK)]["BottleItem"]
    assert actor_packs.closure([members], pickup_builder.pickup_name(MILK)).actors == {actor_packs.actor_member(MILK)}


TABLE_BOTTLES = [entry.actor for entry in TABLE.items.values() if entry.grant == "bottle"]


@pytest.mark.dump
@pytest.mark.parametrize("actor", TABLE_BOTTLES)
def test_dump_every_table_bottle_keeps_its_native_contents(romfs, tmp_path, actor):
    """Plan task 13 (2.5, P4 part) over the dump: every bottle of the table, at both contracts, grants the native
    bottle actor with the native effective pouch but for the offset, the named grant and the contract's fields, and
    its registry row is the native bottle's renamed (``BottleItem``, ``AssignableItem``); every native row is
    unchanged."""
    contracts = (pickup_table.PLAIN, TOUCH_FETCH)
    delivery = pickup_builder.build(romfs, [actor], contracts={actor: contracts})
    out = tmp_path / "seed"
    write(Plan([], [], []), romfs, out, extra_changes=(delivery.changes,), new_files=delivery.new_files)
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)

    def read(name):
        return dictionaries.decompress(name, (out / "romfs" / name).read_bytes())

    def dump(name):
        return dictionaries.decompress(name, (romfs / name).read_bytes())

    native = sarc.read(dump(getitem.pack_path(actor)))
    theirs = effective_pouch(native, actor)
    rows = {registry: rows_by_id(read(registry)) for registry in tokens.REGISTRIES}
    originals = {registry: rows_by_id(dump(registry)) for registry in tokens.REGISTRIES}
    grant = actor_packs.work_path(actor_packs.actor_member(actor))
    free = ("GetDemoOffsetPos", tokens.GRANT_KEY, *pickup_builder.TOUCH_FIELDS)
    native_row = originals[songs.POUCH_ACTOR_INFO][actor]
    assert (native_row["AssignableItem"], native_row["PouchSpecialDeal"]) == ("BottleA", "Bottle")
    for contract in contracts:
        pickup = pickup_builder.pickup_name(actor, contract)
        pack = sarc.read(read(getitem.pack_path(pickup)))
        mine = effective_pouch(pack, pickup)
        print(pickup, "own:", byml.read(pack[songs.pouch_member(pickup)]), "row:", rows[songs.POUCH_ACTOR_INFO][pickup])
        assert {k: v for k, v in mine.items() if k not in free} == {k: v for k, v in theirs.items() if k not in free}
        assert tokens.pouch_grant(mine, actor_packs.closure([pack], pickup).components) == grant
        assert byml.same(mine["GetType"], LARGE) and not mine.get(tokens.BUNDLE_KEY)
        assert pickup_builder.collection(pack, pickup) == contract
        assert byml.same(rows[songs.POUCH_ACTOR_INFO][pickup], {**native_row, "__RowId": pickup})
    for registry in tokens.REGISTRIES:
        for name, row in originals[registry].items():
            assert byml.write(rows[registry][name]) == byml.write(row)
