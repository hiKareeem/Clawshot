"""The Boomerang and the Megaton Hammer on the floor are public: admitted by the table at every floor kind, written
with the world body, and still held to the settings palette, to world membership and to source identity. Each case
runs for both items (the forced placement, missing world membership and restrictive palette cases of main's retired
``tests/test_private_world_pickups.py``, asked back by Kareem's review of pull request 44, 2026-12-02)."""

import copy
from dataclasses import replace

import pytest
from test_floor_ocarinas_songs import boss_heart, boss_setup, floor_heart, floor_tree, world

from clawshot.census.definitions import Definition
from clawshot.formats import byml
from clawshot.formats.byml import U64
from clawshot.generate import FillError, Settings, from_placements, prepare
from clawshot.patch import drops, freestanding, pickup_builder, pickup_table
from clawshot.patch import items as item_actors
from clawshot.patch.plan import PatchError

ITEMS = ("Boomerang", "Megaton Hammer")
OTHER = {"Boomerang": "Megaton Hammer", "Megaton Hammer": "Boomerang"}
PICKUPS = {"Boomerang": "Obj_Clawshot_Item_Boomerang", "Megaton Hammer": "Obj_Clawshot_Item_Hammer"}


def floor_setup(*, palette=None, items=ITEMS):
    spec, _, _ = boss_setup(*items, "Fairy Ocarina")
    spec["locations"]["Heart A"] = {"type": "Collectable", "vanilla": "Piece of Heart"}
    spec["items"]["Piece of Heart"] = {"class": "normal"}
    spec["regions"][0]["area"] = "Test"
    definitions = [Definition(44, "freestanding", "Test", "Heart A", "Obj_Heart_Piece", "Heart A")]
    settings = Settings(
        shuffle=("Chest", "Freestanding"),
        location_type_items={} if palette is None else {"Freestanding": tuple(palette)},
    )
    spec = freestanding.restrict_spec(spec, definitions)
    _, prepared = prepare(spec, settings)
    effective, step = freestanding.seed_setup(prepared, settings, [floor_heart()], definitions, {})
    return spec, effective, step


def written(step, item: str) -> str:
    (transform,) = step({"Heart A": item}).values()
    return byml.read(transform(byml.write(floor_tree())))["Actors"][0]["Gyaml"]


def test_each_logical_item_maps_to_the_pickup_of_its_own_canonical_grant():
    actors = item_actors.load().actors
    assert {item: pickup_builder.pickup_name(actors[item]) for item in ITEMS} == PICKUPS
    assert len(set(PICKUPS.values())) == len(PICKUPS)


@pytest.mark.parametrize("item", ITEMS)
def test_the_floor_ceiling_and_external_assignments_admit_each_item(item):
    spec, settings, step = floor_setup()
    assert set(ITEMS) <= set(settings.location_type_items["Freestanding"])
    seed = from_placements(spec, 1, settings, {"Heart A": item, "Chest": "Piece of Heart"})
    assert seed.placements["Heart A"] == item
    assert step(seed.placements)
    table = pickup_table.table()
    for kind in ("Freestanding", "BossHeart", "Rupee"):  # plan 23.6: the item's actor of the kind's contract
        expected = pickup_table.contract_name(PICKUPS[item], table.contract(kind))
        assert drops.floor_items(world(item), settings, item_actors.load(), kind=kind)[item] == expected


@pytest.mark.parametrize("item", ITEMS)
def test_a_palette_without_the_item_still_refuses_it(item):
    spec, settings, step = floor_setup(palette=("Piece of Heart",))
    assert item not in settings.location_type_items["Freestanding"]
    with pytest.raises(FillError, match="may not hold"):
        from_placements(spec, 1, settings, {"Heart A": item, "Chest": "Piece of Heart"})
    with pytest.raises(PatchError, match="no floor pickup"):
        step({"Heart A": item})


@pytest.mark.parametrize("item", ITEMS)
def test_floor_receipt_is_admitted_without_gift_and_uses_its_own_world_body(item):
    spec, settings, step = floor_setup()
    seed = from_placements(spec, 1, settings, {"Heart A": item, "Chest": "Piece of Heart"})
    (transform,) = step(seed.placements).values()
    before = floor_tree()
    after = byml.read(transform(byml.write(before)))
    actor = after["Actors"][0]
    assert actor["Gyaml"] == PICKUPS[item] != PICKUPS[OTHER[item]]
    assert actor["Hash"] == actor["Phive"]["Placement"]["ID"] == 44
    assert float(actor["Translate"][1]) == pytest.approx(float(before["Actors"][0]["Translate"][1]) + 0.3)
    actor["Gyaml"], actor["Translate"] = before["Actors"][0]["Gyaml"], before["Actors"][0]["Translate"]
    assert byml.same(after, before)


@pytest.mark.parametrize("item", ITEMS)
def test_the_palette_admits_only_the_single_items_the_world_holds(item):
    absent = OTHER[item]
    spec, settings, step = floor_setup(items=(item,))
    palette = settings.location_type_items["Freestanding"]
    assert item in palette and absent not in palette
    with pytest.raises(FillError, match="unknown item"):
        from_placements(spec, 1, settings, {"Heart A": absent, "Chest": "Piece of Heart"})
    with pytest.raises(PatchError, match="no floor pickup"):
        step({"Heart A": absent})
    assert written(step, item) == PICKUPS[item]


@pytest.mark.parametrize("item", [*ITEMS, "Fairy Ocarina"])
def test_an_explicit_palette_without_the_item_is_not_bypassed(item):
    palettes = [("Piece of Heart",)]
    if item in ITEMS:
        palettes.append(("Piece of Heart", OTHER[item]))  # naming the other item admits that one alone
    for palette in palettes:
        _, settings, step = floor_setup(palette=palette)
        assert item not in settings.location_type_items["Freestanding"]
        with pytest.raises(PatchError, match="no floor pickup"):
            step({"Heart A": item})


@pytest.mark.parametrize("item", ITEMS)
def test_an_explicit_palette_naming_one_single_item_admits_it_alone(item):
    _, settings, step = floor_setup(palette=("Piece of Heart", item))
    assert OTHER[item] not in settings.location_type_items["Freestanding"]
    assert written(step, item) == PICKUPS[item]
    with pytest.raises(PatchError, match="no floor pickup"):
        step({"Heart A": OTHER[item]})


@pytest.mark.parametrize("pickup", sorted(PICKUPS.values()))
def test_world_body_preserves_every_saved_copy_and_rejects_other_sources(pickup):
    loc = replace(floor_heart(), files=("Banc/Test/Child.bcett.byml.zs", "Banc/Test/Adult.bcett.byml.zs"))
    before = floor_tree()
    before["Actors"][0]["Presence"] = {"FlagName": "Source44", "IsNegation": False}
    changes = freestanding.changes({44: pickup}, [loc])
    assert set(changes) == set(loc.files)
    for transform in changes.values():
        after = byml.read(transform(byml.write(before)))
        actor = after["Actors"][0]
        assert actor["Gyaml"] == pickup
        assert float(actor["Translate"][1]) == pytest.approx(111.8)
        actor["Gyaml"], actor["Translate"] = before["Actors"][0]["Gyaml"], before["Actors"][0]["Translate"]
        assert byml.same(after, before)
    assert drops.changes({42: pickup}, [boss_heart()])  # the boss-heart writer admits it too
    with pytest.raises(PatchError, match="not a saved freestanding heart piece"):
        freestanding.changes({42: pickup}, [boss_heart()])


@pytest.mark.parametrize(
    "pickup", ["Obj_Arrow_Fire", "Item_Boomerang", "Item_Hammer", "Item_HeavyBoot", "Obj_Clawshot_Item_Arrow_Fire"]
)
def test_bare_native_and_unadmitted_majors_are_never_written(pickup):
    with pytest.raises(PatchError, match="not a supported floor pickup"):
        freestanding.changes({44: pickup}, [floor_heart()])
    with pytest.raises(PatchError, match="not a supported boss-heart pickup"):
        drops.changes({42: pickup}, [boss_heart()])


def test_two_floors_in_one_file_each_take_their_own_world_item():
    tree = floor_tree()
    twin = copy.deepcopy(tree["Actors"][0])
    twin["Hash"] = twin["Phive"]["Placement"]["ID"] = U64(45)
    tree["Actors"].append(twin)
    targets = {44: PICKUPS["Boomerang"], 45: PICKUPS["Megaton Hammer"]}
    hearts = [floor_heart(), replace(floor_heart(), id=45)]
    (transform,) = freestanding.changes(targets, hearts).values()
    after = byml.read(transform(byml.write(tree)))
    assert {int(actor["Hash"]): actor["Gyaml"] for actor in after["Actors"]} == targets
