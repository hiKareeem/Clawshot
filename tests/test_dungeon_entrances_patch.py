"""Synthetic native files: paired routes and front-only preloads are changed atomically."""

from copy import deepcopy
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import pytest
from test_app import app_source as app_source
from test_app import synthetic_spec
from test_dungeon_entrances import swapped as swapped

from clawshot.census.scan import FREESTANDING
from clawshot.formats import byml, zsdic
from clawshot.generate import Seed, Settings, prepare
from clawshot.patch import SeedOutput, entrances, freestanding, write_seed
from clawshot.patch.plan import ChestChange, Links, PatchError, Plan


def point(x):
    return {"X": float(x), "Y": 2.0, "Z": -3.0}


def resource_path(banc):
    scene = banc.removesuffix("_Child").removesuffix("_Adult")
    return f"Work/Banc/Scene/{scene}/{banc}.bcett.json"


def unit(banc, *, reverse=False, boss=False, side=False, x=1):
    positions = [point(x)] if reverse else [point(x), point(x)]
    result = {
        "BancParamName": banc,
        "BancResourcePath": resource_path(banc),
        "HasMQ": not reverse,
        "BasePos": positions,
        "LoadRadius": float(25 + x),
        "Priority": byml.I32(x),
    }
    if reverse and not side:
        result["IsUseFailSafe"] = True
    if boss:
        result["EnableGameDataHash"] = byml.U32(1234)
        result.pop("IsUseFailSafe", None)
    return result


@pytest.fixture
def native(tmp_path, monkeypatch, swapped):
    _, _, world = swapped
    monkeypatch.setattr(
        zsdic.Dictionaries,
        "from_romfs",
        lambda root: SimpleNamespace(decompress=lambda path, data: data),
    )
    definitions = tuple(
        replace(
            mouth,
            entry_start="start",
            entry_event=f"synthetic_arrive_{mouth.id}",
            entry_intro=f"synthetic_intro_{mouth.id}",
            return_start="front",
            return_event=f"synthetic_return_{mouth.id}",
        )
        for mouth in entrances.mouths()
    )
    monkeypatch.setattr(entrances, "mouths", lambda: definitions)
    trees = {}
    starts = {}
    for index, mouth in enumerate(entrances.mouths(), 1):
        if mouth.fixed_reason:
            continue
        outside = [Path(ref.file).name.removesuffix("_Static.bcett.byml.zs") for ref in mouth.outer]
        refs = (*mouth.outer, mouth.inner)
        for reference in refs:
            inner = reference == mouth.inner
            route = {
                "FirstEventName": "Dm_SY_BancChangeGo",
                "NextBancParamNameChild": outside[0] if inner else mouth.banc,
                "NextBancParamNameAdult": outside[1] if inner else mouth.banc,
                "NextStartPosName": "front" if inner else "start",
                "NextEventName": f"synthetic_{'return' if inner else 'arrive'}_{mouth.id}",
            }
            if not inner:
                route.update(
                    InitEventFlag=f"HavePlayedEvent.synthetic_intro_{mouth.id}",
                    InitEventName=f"synthetic_intro_{mouth.id}",
                )
            trees[reference.file] = {
                "Actors": [
                    {
                        "Hash": byml.U64(reference.hash),
                        "Gyaml": entrances.ACTOR,
                        "Dynamic": route,
                        "Translate": [1.0, 2.0, -3.0],
                        "Links": [{"Dst": byml.U64(42)}],
                    },
                    {"Hash": byml.U64(42), "Gyaml": "SyntheticSourceBlocker", "Dynamic": {"Locked": True}},
                ],
                "AiGroups": [{"Name": "synthetic_source_trigger"}],
            }
        starts[mouth.banc] = {"start": {}}
        for age, banc in zip(("Child", "Adult"), outside, strict=True):
            starts[banc] = {"front": {}}
            param = {
                "OptimizeChangeBancUnits": [unit(mouth.banc, x=index), unit("SyntheticNeighbor", x=100)],
                "IsChildWhenChangeBanc": age == "Child",
            }
            if age == "Child":
                param["IsForceSwitchChildOrAdult"] = True
            else:
                param["$parent"] = f"Work/{entrances.PARAM_DIR}/{outside[0]}.game__banc__GameBancParam.gyml"
            trees[f"{entrances.PARAM_DIR}/{banc}{entrances.PARAM_SUFFIX}"] = param
        trees[f"{entrances.PARAM_DIR}/{mouth.banc}{entrances.PARAM_SUFFIX}"] = {
            "IsForceSwitchChildOrAdult": False,
            "OptimizeChangeBancUnits": [
                row
                for banc in outside
                for row in (
                    unit(banc, reverse=True, x=index),
                    unit(banc, reverse=True, boss=True, x=90),
                    unit(banc, reverse=True, side=True, x=50),
                )
            ],
        }
    trees[entrances.STARTS] = starts
    trees[entrances.BANC_INFO] = [{"__RowId": name, "BancMain": resource_path(name)} for name in sorted(starts)]
    for relative, tree in trees.items():
        path = tmp_path / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(byml.write(tree))
    originals = {relative: byml.read((tmp_path / relative).read_bytes()) for relative in trees}
    return tmp_path, world, originals


def test_routes_and_both_era_preloads_move_without_source_or_boss_changes(native):
    root, world, original = native
    changes = entrances.changes(root, world)
    changed = {path: byml.read(transform((root / path).read_bytes())) for path, transform in changes.items()}
    definitions = {mouth.id: mouth for mouth in entrances.mouths()}
    expected = deepcopy(original)
    for source, target in world.entrances:
        if source == target:
            continue
        outer, inner = definitions[source], definitions[target]
        for reference, donor in zip(outer.outer, inner.outer, strict=True):
            expected[reference.file]["Actors"][0]["Dynamic"] = original[donor.file]["Actors"][0]["Dynamic"]
            banc = Path(reference.file).name.removesuffix("_Static.bcett.byml.zs")
            donor_banc = Path(donor.file).name.removesuffix("_Static.bcett.byml.zs")
            path = f"{entrances.PARAM_DIR}/{banc}{entrances.PARAM_SUFFIX}"
            donor_path = f"{entrances.PARAM_DIR}/{donor_banc}{entrances.PARAM_SUFFIX}"
            source_unit = expected[path]["OptimizeChangeBancUnits"][0]
            donor_unit = original[donor_path]["OptimizeChangeBancUnits"][0]
            source_unit.update({key: donor_unit[key] for key in entrances.RESOURCE_FIELDS})
            inside_path = f"{entrances.PARAM_DIR}/{inner.banc}{entrances.PARAM_SUFFIX}"
            donor_path = f"{entrances.PARAM_DIR}/{outer.banc}{entrances.PARAM_SUFFIX}"
            source_unit = next(
                unit
                for unit in expected[inside_path]["OptimizeChangeBancUnits"]
                if unit["BancParamName"] == donor_banc and unit.get("IsUseFailSafe") is True
            )
            donor_unit = next(
                unit
                for unit in original[donor_path]["OptimizeChangeBancUnits"]
                if unit["BancParamName"] == banc and unit.get("IsUseFailSafe") is True
            )
            source_unit.update({key: donor_unit[key] for key in entrances.RESOURCE_FIELDS})
        expected[inner.inner.file]["Actors"][0]["Dynamic"] = original[outer.inner.file]["Actors"][0]["Dynamic"]
    assert set(changed) == {path for path in expected if not byml.same(expected[path], original[path])}
    for path, tree in changed.items():
        assert byml.same(tree, expected[path]), (path, byml.difference(tree, expected[path]))


def test_writer_refuses_an_already_changed_route(native):
    root, world, original = native
    changes = entrances.changes(root, world)
    path = next(path for path in changes if "_Static.bcett" in path)
    altered = deepcopy(original[path])
    altered["Actors"][0]["Dynamic"]["NextEventName"] = "synthetic_unrelated_prior_route"
    with pytest.raises(PatchError, match="changed before retargeting"):
        changes[path](byml.write(altered))


def test_duplicate_front_preload_fails_instead_of_touching_a_boss_or_side_unit(native):
    root, world, original = native
    mouth = next(mouth for mouth in entrances.mouths() if mouth.id == "forest")
    path = f"{entrances.PARAM_DIR}/{mouth.banc}{entrances.PARAM_SUFFIX}"
    altered = deepcopy(original[path])
    altered["OptimizeChangeBancUnits"].append(deepcopy(altered["OptimizeChangeBancUnits"][0]))
    (root / path).write_bytes(byml.write(altered))
    with pytest.raises(PatchError, match="expected one native return preload"):
        entrances.changes(root, world)


def test_forced_era_dungeon_is_refused_before_any_output(native):
    root, world, original = native
    path = f"{entrances.PARAM_DIR}/FireTemple{entrances.PARAM_SUFFIX}"
    altered = deepcopy(original[path])
    altered["IsForceSwitchChildOrAdult"] = True
    (root / path).write_bytes(byml.write(altered))
    with pytest.raises(PatchError, match="may not force an era"):
        entrances.changes(root, world)


@pytest.mark.parametrize("field", ["NextEventName", "NextStartPosName", "InitEventName", "InitEventFlag"])
@pytest.mark.parametrize("value", [None, "", "synthetic_unrelated"])
def test_altered_arrival_contract_names_the_dump_as_the_cause(native, field, value):
    root, world, original = native
    mouth = next(mouth for mouth in entrances.mouths() if mouth.id == "forest")
    path = mouth.outer[1].file
    tree = deepcopy(original[path])
    if value is None:
        tree["Actors"][0]["Dynamic"].pop(field)
    else:
        tree["Actors"][0]["Dynamic"][field] = value
    (root / path).write_bytes(byml.write(tree))
    with pytest.raises(PatchError, match="game dump"):
        entrances.changes(root, world)


def test_unfamiliar_return_event_is_not_accepted_even_when_it_names_another_native_arrival(native):
    root, world, original = native
    mouth = next(mouth for mouth in entrances.mouths() if mouth.id == "forest")
    tree = deepcopy(original[mouth.inner.file])
    tree["Actors"][0]["Dynamic"]["NextEventName"] = "synthetic_return_fire"
    (root / mouth.inner.file).write_bytes(byml.write(tree))
    with pytest.raises(PatchError, match="game dump"):
        entrances.changes(root, world)


@pytest.mark.parametrize("reverse", [False, True])
@pytest.mark.parametrize(
    "field, value",
    [
        ("BancResourcePath", "missing/scene.json"),
        ("BancResourcePath", "Work/Banc/Scene/FireTemple/FireTemple.bcett.json"),
        ("HasMQ", None),
    ],
)
def test_altered_preload_resources_are_refused_before_transforms_are_returned(native, reverse, field, value):
    root, world, original = native
    mouth = next(mouth for mouth in entrances.mouths() if mouth.id == "forest")
    banc = mouth.banc if reverse else "SacredForestMeadow_Adult"
    path = f"{entrances.PARAM_DIR}/{banc}{entrances.PARAM_SUFFIX}"
    tree = deepcopy(original[path])
    tree["OptimizeChangeBancUnits"][0][field] = value
    (root / path).write_bytes(byml.write(tree))
    with pytest.raises(PatchError, match="game dump"):
        entrances.changes(root, world)


def test_preload_and_registry_cannot_agree_on_a_foreign_scene(native):
    root, world, original = native
    path = f"{entrances.PARAM_DIR}/ForestTemple{entrances.PARAM_SUFFIX}"
    tree = deepcopy(original[path])
    wrong = "Work/Banc/Scene/FireTemple/FireTemple.bcett.json"
    tree["OptimizeChangeBancUnits"][0]["BancResourcePath"] = wrong
    (root / path).write_bytes(byml.write(tree))
    rows = deepcopy(original[entrances.BANC_INFO])
    next(row for row in rows if row["__RowId"] == "SacredForestMeadow_Child")["BancMain"] = wrong
    (root / entrances.BANC_INFO).write_bytes(byml.write(rows))
    with pytest.raises(PatchError, match="game dump"):
        entrances.changes(root, world)


@pytest.mark.parametrize(
    "path",
    [
        entrances.STARTS,
        entrances.BANC_INFO,
        "Banc/ForestTemple/ForestTemple_Static.bcett.byml.zs",
        f"{entrances.PARAM_DIR}/ForestTemple{entrances.PARAM_SUFFIX}",
    ],
)
def test_missing_required_input_gives_player_dump_recovery(native, path):
    root, world, _ = native
    (root / path).unlink()
    with pytest.raises(PatchError, match="Use a complete, unmodified supported game dump") as refused:
        entrances.changes(root, world)
    assert path in str(refused.value)


def test_world_pickup_and_entrance_edits_preserve_each_other_on_a_shared_banc(native):
    root, world, original = native
    mouth = next(mouth for mouth in entrances.mouths() if mouth.id == "forest")
    path = mouth.inner.file
    tree = deepcopy(original[path])
    tree["Actors"].append(
        {
            "Hash": byml.U64(77),
            "Gyaml": "Obj_Heart_Piece",
            "Translate": [1.0, 2.0, 3.0],
            "Phive": {"Placement": {"ID": byml.U64(77)}},
        }
    )
    data = byml.write(tree)
    (root / path).write_bytes(data)
    source = SimpleNamespace(id=77, kind=FREESTANDING, actor="Obj_Heart_Piece", has_save_flag=True, files=(path,))
    pickup = freestanding.changes({77: "Obj_Clawshot_Item_Hammer"}, [source])[path]
    route = entrances.changes(root, world)[path]
    # make_seed registers floor placements before entrances; the reverse order must also preserve them.
    written = byml.read(route(pickup(data)))
    assert byml.same(written, byml.read(pickup(route(data))))
    expected = deepcopy(tree)
    donor = next(mouth for mouth in entrances.mouths() if mouth.id == "fire")
    expected["Actors"][0]["Dynamic"] = original[donor.inner.file]["Actors"][0]["Dynamic"]
    expected["Actors"][-1]["Gyaml"] = "Obj_Clawshot_Item_Hammer"
    expected["Actors"][-1]["Translate"][1] = 2.3
    expected = byml.read(byml.write(expected))
    assert byml.same(written, expected), byml.difference(written, expected)


def test_off_output_matches_main_no_entrance_step_byte_for_byte(app_source, tmp_path):
    settings, world = prepare(synthetic_spec(), Settings())
    placements = {"First": "Rupees (5)", "Second": "Sword"}
    seed = Seed(world, 7, settings, placements, list(placements), [["First", "Second"]])
    resource = "Banc/Test/Test_Static.bcett.byml.zs"
    plan = Plan(
        [
            ChestChange(
                "First",
                1,
                "First",
                (resource,),
                "Obj_TBox_A_01",
                "Rupees (5)",
                "Item_Sword",
                "TBox_Rupee_Blue",
                None,
            ),
            ChestChange(
                "Second",
                2,
                "Second",
                (resource,),
                "Obj_TBox_A_01",
                "Sword",
                "TBox_Rupee_Blue",
                "Item_Sword",
                None,
            ),
        ],
        [],
        [],
    )
    output = SeedOutput(seed, Links({}, {}, []), plan)
    before = {p.relative_to(app_source): p.read_bytes() for p in app_source.rglob("*") if p.is_file()}
    # Main's OFF pipeline has no entrance step. Compare every written file, not just graph equality.
    write_seed(output, app_source, tmp_path / "main-off")
    write_seed(
        replace(output, extra_changes=(entrances.changes(app_source, world),)), app_source, tmp_path / "hardened-off"
    )

    def files(root):
        return {p.relative_to(root): p.read_bytes() for p in root.rglob("*") if p.is_file()}

    assert files(tmp_path / "hardened-off") == files(tmp_path / "main-off")
    assert files(app_source) == before


def test_registered_but_wrong_arrival_start_is_refused(native):
    root, world, original = native
    mouth = next(mouth for mouth in entrances.mouths() if mouth.id == "forest")
    tree = deepcopy(original[mouth.outer[0].file])
    tree["Actors"][0]["Dynamic"]["NextStartPosName"] = "other_registered_start"
    (root / mouth.outer[0].file).write_bytes(byml.write(tree))
    starts = deepcopy(original[entrances.STARTS])
    starts[mouth.banc]["other_registered_start"] = {}
    (root / entrances.STARTS).write_bytes(byml.write(starts))
    with pytest.raises(PatchError, match="game dump"):
        entrances.changes(root, world)


@pytest.mark.dump
def test_supported_dump_front_routes_pass_closed_contracts_and_retarget_in_memory(romfs, swapped):
    _, _, world = swapped
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    changes = entrances.changes(romfs, world)
    definitions = {mouth.id: mouth for mouth in entrances.mouths()}
    before = {
        path: byml.read(dictionaries.decompress(path, (romfs / path).read_bytes()))
        for path in changes
        if path.endswith(".zs")
    }
    after = {path: byml.read(changes[path](byml.write(tree))) for path, tree in before.items()}

    def actor(tree, reference):
        return next(row for row in tree["Actors"] if int(row["Hash"]) == reference.hash)

    for source, target in world.entrances:
        if source == target:
            continue
        outer, inner = definitions[source], definitions[target]
        for reference, donor in zip(outer.outer, inner.outer, strict=True):
            expected = deepcopy(before[reference.file])
            actor(expected, reference)["Dynamic"] = actor(before[donor.file], donor)["Dynamic"]
            assert byml.same(after[reference.file], expected)
        expected = deepcopy(before[inner.inner.file])
        actor(expected, inner.inner)["Dynamic"] = actor(before[outer.inner.file], outer.inner)["Dynamic"]
        assert byml.same(after[inner.inner.file], expected)
