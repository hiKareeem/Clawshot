"""Synthetic native-rupee identity and fail-closed qualification contracts."""

import copy
from collections import Counter
from dataclasses import replace

import pytest

from clawshot.census.definitions import Definition
from clawshot.census.scan import RUPEE, RUPEE_ACTORS, Location
from clawshot.formats import byml
from clawshot.formats.byml import U32, U64
from clawshot.generate import Settings, generate, prepare
from clawshot.generate.fill import allowed
from clawshot.patch import drops, rupees
from clawshot.patch.plan import PatchError

CHILD = "Banc/Test/Test_Child_Dynamic.bcett.byml.zs"
ADULT = "Banc/Test/Test_Adult_Dynamic.bcett.byml.zs"


def location(actor_id=42, actor="Obj_Rupee_Blue", files=(CHILD, ADULT)):
    return Location(actor_id, RUPEE, "Test", None, files, "both", (1, 2, 3), actor, actor, None, True)


def tree(actor_id=42, actor="Obj_Rupee_Blue"):
    return {
        "Actors": [
            {
                "Hash": U64(actor_id),
                "Gyaml": actor,
                "Phive": {"Placement": {"ID": U64(actor_id)}},
                "Translate": [1.0, 2.0, 3.0],
                "Rotate": [0.0, 0.5, 0.0],
                "SRTHash": U32(123),
                "IsPhysicsStable": True,
            },
            {"Hash": U64(90), "Gyaml": "Unrelated", "Translate": [4.0, 5.0, 6.0]},
        ],
        "AiGroups": [{"References": [{"Reference": U64(90), "Id": "Unrelated"}]}],
        "SimultaneousGroups": [[U64(90), U64(91)]],
        "FarDeleteGroups": [[U64(90), U64(91)]],
    }


def flags(actor_id=42):
    return {"Data": {"Bool64bitKey": [{"Hash": U64(actor_id), "ResetTypeValue": 24, "SaveFileIndex": 0}]}}


def qualify(loc=None, banc=None, game_data=None):
    loc = location() if loc is None else loc
    banc = {path: tree(loc.id, loc.actor) for path in loc.files} if banc is None else banc
    return rupees.qualify(loc, banc, flags(loc.id) if game_data is None else game_data), banc


@pytest.mark.parametrize("original", sorted(RUPEE_ACTORS))
@pytest.mark.parametrize("pickup", sorted(RUPEE_ACTORS))
def test_native_colour_swap_keeps_every_copy_and_all_other_tree_fields(original, pickup):
    source, banc = qualify(location(actor=original))
    changes = rupees.changes({42: pickup}, [source])
    if pickup == original:
        assert changes == {}
        return
    assert set(changes) == set(source.location.files)
    for path, transform in changes.items():
        encoded = byml.write(banc[path])
        output = transform(encoded)
        assert transform(encoded) == output
        result = byml.read(output)
        actor = result["Actors"][0]
        assert actor["Gyaml"] == pickup
        actor["Gyaml"] = original
        assert byml.same(result, banc[path])


@pytest.mark.parametrize("original", sorted(RUPEE_ACTORS))
# The game's own floor actors a rupee source shows (the shields, the tunics, the red rupee; plan 23.6: the hearts are
# their lifted variants here, covered by the lifted test below).
@pytest.mark.parametrize(
    "pickup", sorted({actor for actor in rupees.ITEMS.values() if not drops.TABLE.lifted(actor)} - RUPEE_ACTORS)
)
def test_native_floor_pickups_keep_every_copy_without_lift_or_other_field_changes(original, pickup):
    source, banc = qualify(location(actor=original))
    changes = rupees.changes({42: pickup}, [source])
    assert set(changes) == set(source.location.files)
    for path, transform in changes.items():
        encoded = byml.write(banc[path])
        output = transform(encoded)
        assert transform(encoded) == output
        result = byml.read(output)
        actor = result["Actors"][0]
        assert (actor["Gyaml"], actor["Translate"]) == (pickup, [1.0, 2.0, 3.0])
        actor["Gyaml"] = original
        assert byml.same(result, banc[path])


@pytest.mark.parametrize("pickup", sorted(rupees.PICKUPS & drops.LIFTED))
def test_generated_time_and_songs_reuse_the_floor_lift_without_changing_source_identity(pickup):
    source, banc = qualify()
    for path, transform in rupees.changes({42: pickup}, [source]).items():
        result = byml.read(transform(byml.write(banc[path])))
        actor = result["Actors"][0]
        assert actor["Gyaml"] == pickup
        assert actor["Translate"] == pytest.approx([1.0, 2.3, 3.0])
        actor["Gyaml"] = source.location.actor
        actor["Translate"] = banc[path]["Actors"][0]["Translate"]
        assert byml.same(result, banc[path])


def test_two_hashes_getting_the_same_reward_keep_independent_native_identities():
    banc = {CHILD: tree()}
    banc[CHILD]["Actors"].insert(1, tree(43)["Actors"][0])
    data = flags()
    data["Data"]["Bool64bitKey"] += flags(43)["Data"]["Bool64bitKey"]
    sources = [rupees.qualify(location(actor_id=i, files=(CHILD,)), banc, data) for i in (42, 43)]
    [transform] = rupees.changes({42: "Obj_Rupee_Red", 43: "Obj_Rupee_Red"}, sources).values()
    result = byml.read(transform(byml.write(banc[CHILD])))
    assert [(a["Hash"], a["Phive"]["Placement"]["ID"], a["Gyaml"]) for a in result["Actors"][:2]] == [
        (42, 42, "Obj_Rupee_Red"),
        (43, 43, "Obj_Rupee_Red"),
    ]


@pytest.mark.parametrize("fault", ["missing", "duplicate", "reset", "file"])
def test_nonpermanent_or_ambiguous_source_flags_are_refused(fault):
    data = flags()
    rows = data["Data"]["Bool64bitKey"]
    if fault == "missing":
        rows.clear()
    elif fault == "duplicate":
        rows.append(copy.deepcopy(rows[0]))
    elif fault == "reset":
        rows[0]["ResetTypeValue"] = 88
    else:
        rows[0]["SaveFileIndex"] = -1
    with pytest.raises(PatchError, match="permanent saved rupee row"):
        qualify(game_data=data)


@pytest.mark.parametrize(
    "loc",
    [
        replace(location(), kind="freestanding"),
        replace(location(), actor="Obj_RupeeToken_Silver"),
        replace(location(), actor="Obj_Rupee_Gold"),
        replace(location(), actor="TBox_Rupee_Red"),
        replace(location(), has_save_flag=False),
        replace(location(), files=()),
        replace(location(), files=(CHILD, CHILD)),
        replace(location(), files=("Banc/Test/Demo_Child_Dynamic.bcett.byml.zs",)),
        replace(location(), area="DreamWorld", files=("Banc/DreamWorld/Test_Child_Dynamic.bcett.byml.zs",)),
    ],
)
def test_noneligible_sources_are_refused(loc):
    with pytest.raises(PatchError):
        qualify(loc)


@pytest.mark.parametrize("fault", ["missing", "duplicate", "actor", "placement", "presence", "scrub", "dynamic"])
def test_every_copy_is_qualified_before_a_writer_is_built(fault):
    banc = {path: tree() for path in (CHILD, ADULT)}
    other = banc[ADULT]["Actors"][0]
    if fault == "missing":
        banc[ADULT]["Actors"].pop(0)
    elif fault == "duplicate":
        banc[ADULT]["Actors"].append(copy.deepcopy(other))
    elif fault == "actor":
        other["Gyaml"] = "Obj_Rupee_Green"
    elif fault == "placement":
        other["Phive"]["Placement"]["ID"] = U64(7)
    elif fault == "presence":
        other["Presence"] = {"FlagName": "UnknownGate"}
    elif fault == "scrub":
        other["Presence"] = {"FlagName": rupees.SCRUB_DROP_FLAG + "_01"}
    else:
        other["Dynamic"] = {"UnknownInstanceParam": True}
    with pytest.raises(PatchError):
        qualify(banc=banc)


@pytest.mark.parametrize("binding", ["AiGroups", "SimultaneousGroups", "FarDeleteGroups", "Links", "Rails"])
def test_source_bindings_remain_held_without_a_specific_contract(binding):
    banc = {CHILD: tree()}
    if binding == "AiGroups":
        banc[CHILD][binding][0]["References"].append({"Reference": U64(42), "Id": "Scripted"})
    elif binding in ("Links", "Rails"):
        banc[CHILD]["Actors"][0][binding] = [{"Dst": U64(90)}]
    else:
        banc[CHILD][binding][0].append(U64(42))
    with pytest.raises(PatchError, match="bindings"):
        qualify(location(files=(CHILD,)), banc)


@pytest.mark.parametrize("field", ["Translate", "Rotate", "Dynamic", "Phive", "SRTHash"])
def test_writer_refuses_changed_source_fields_after_qualification(field):
    source, banc = qualify()
    banc[CHILD]["Actors"][0][field] = {} if field in ("Dynamic", "Phive") else [9, 9, 9]
    transform = rupees.changes({42: "Obj_Rupee_Red"}, [source])[CHILD]
    with pytest.raises(PatchError, match="stale rupee"):
        transform(byml.write(banc[CHILD]))


def test_writer_refuses_a_new_incoming_script_binding_after_qualification():
    source, banc = qualify()
    banc[CHILD]["Actors"][1]["Links"] = [{"Dst": U64(42)}]
    transform = rupees.changes({42: "Obj_Rupee_Red"}, [source])[CHILD]
    with pytest.raises(PatchError, match="bindings"):
        transform(byml.write(banc[CHILD]))


def river():
    path = "Banc/ZoraRiver/ZoraRiver_Child_Dynamic.bcett.byml.zs"
    banc = {path: tree()}
    banc[path]["Actors"][0]["Dynamic"] = {"IsInZoraRiver": True}
    return path, replace(location(files=(path,)), area="ZoraRiver"), banc


def test_river_parameter_is_preserved_for_the_same_native_rupee_mechanism():
    path, loc, banc = river()
    source, _ = qualify(loc, banc)
    result = byml.read(rupees.changes({42: "Obj_Rupee_Red"}, [source])[path](byml.write(banc[path])))
    assert result["Actors"][0]["Dynamic"] == {"IsInZoraRiver": True}


@pytest.mark.parametrize("pickup", sorted(rupees.PICKUPS - RUPEE_ACTORS))
def test_every_river_pickup_preserves_the_native_instance_parameter(pickup):
    path, loc, banc = river()
    source, _ = qualify(loc, banc)
    result = byml.read(rupees.changes({42: pickup}, [source])[path](byml.write(banc[path])))
    assert result["Actors"][0]["Gyaml"] == pickup
    assert result["Actors"][0]["Dynamic"] == {"IsInZoraRiver": True}


@pytest.mark.parametrize(
    "pickup",
    [
        "Item_Hookshot",
        "Item_Boomerang",
        "Item_Hammer",
        "Obj_Arrow_Fire",
        "Obj_GerudoValley_Heart_Piece",
        "Obj_Token_Gold",
        "",
    ],
)
def test_raw_writer_cannot_widen_the_native_rupee_palette(pickup):
    source, _ = qualify()
    with pytest.raises(PatchError, match="native rupee replacement"):
        rupees.changes({42: pickup}, [source])


def test_unknown_and_duplicate_sources_are_refused():
    source, _ = qualify()
    with pytest.raises(PatchError, match="no qualified rupee source"):
        rupees.changes({43: "Obj_Rupee_Red"}, [source])
    with pytest.raises(PatchError, match="duplicate qualified"):
        rupees.changes({42: "Obj_Rupee_Red"}, [source, source])


def test_an_extra_physical_copy_cannot_be_silently_omitted():
    banc = {path: tree() for path in (CHILD, ADULT)}
    with pytest.raises(PatchError, match="copy files differ"):
        qualify(location(files=(CHILD,)), banc)


RUPEE_SPOTS = {"Green A": (42, "Obj_Rupee_Green", "Rupee (1)"), "Blue B": (43, "Obj_Rupee_Blue", "Rupees (5)")}


def seed_inputs(area="Test"):
    """Two selected world rupees, a held world rupee without a source, and a catalogue-only scripted source."""
    files = tuple(f"Banc/{area}/{area}_{age}_Dynamic.bcett.byml.zs" for age in ("Adult", "Child"))
    vanilla = {name: item for name, (_, _, item) in RUPEE_SPOTS.items()}
    vanilla |= {"Held C": "Rupee (1)", "Sword": "Sword", "Heart": "Piece of Heart", "Shield": "Hylian Shield"}
    vanilla["Red"] = "Rupees (20)"
    spec = {
        "start": "Root",
        "goal": "Sword",
        "settings": {"starting_age": "child"},
        "items": {item: {"class": "progression" if item == "Sword" else "normal"} for item in vanilla.values()},
        "regions": [{"name": "Root", "area": area, "locations": {name: "True" for name in vanilla}}],
        "locations": {
            name: {"type": rupees.SHUFFLE if name in RUPEE_SPOTS else "Chest", "vanilla": item}
            for name, item in vanilla.items()
        },
    }
    spec["locations"]["Held C"] |= {"type": rupees.SHUFFLE, "keep_vanilla": "qualification held"}
    sources = [(i, actor, name) for name, (i, actor, _) in RUPEE_SPOTS.items()]
    sources.append((44, "Obj_Rupee_Green", "Catalogue D"))
    census = [
        Location(i, RUPEE, area, None, files, "both", (1, 2, 3), actor, actor, None, True) for i, actor, _ in sources
    ]
    definitions = [Definition(i, RUPEE, area, name, actor, name) for i, actor, name in sources]
    banc = {}
    for path in files:
        banc[path] = tree(42, "Obj_Rupee_Green")
        banc[path]["Actors"][1:1] = [tree(i, actor)["Actors"][0] for i, actor, _ in sources[1:]]
        banc[path]["AiGroups"][0]["References"].append({"Reference": U64(44), "Id": "Scripted"})
        if area == "ZoraRiver":
            for actor in banc[path]["Actors"][:3]:
                actor["Dynamic"] = {"IsInZoraRiver": True}
    data = flags()
    data["Data"]["Bool64bitKey"] = [row for i, _, _ in sources for row in flags(i)["Data"]["Bool64bitKey"]]
    return spec, census, definitions, banc, data


def rupee_setup(spec, census, definitions, banc, data, settings, vanilla=None):
    _, world = prepare(spec, settings)
    return rupees.seed_setup(world, settings, census, definitions, vanilla or {}, banc=banc, game_data=data)


def test_selected_world_rupees_fill_a_native_palette_and_unmoved_rewards_write_nothing():
    spec, census, definitions, banc, data = seed_inputs()
    before = copy.deepcopy(spec), byml.write(banc[census[0].files[0]])
    settings = Settings(shuffle=("Chest", rupees.SHUFFLE))
    _, world = prepare(spec, settings)
    effective, step = rupee_setup(spec, census, definitions, banc, data, settings)
    assert (spec, byml.write(banc[census[0].files[0]])) == before
    palette = ("Hylian Shield", "Piece of Heart", "Rupee (1)", "Rupees (20)", "Rupees (5)")
    assert effective.location_type_items == {rupees.SHUFFLE: palette}
    seed = generate(spec, 0, effective, attempts=1)
    assert Counter(seed.placements[name] for name in seed.shuffled) == Counter(
        world.locations[name].vanilla for name in seed.shuffled
    )
    assert seed.placements["Held C"] == "Rupee (1)" and "Held C" not in seed.shuffled
    assert all(allowed(seed.world, effective, name, seed.placements[name]) for name in seed.shuffled)
    assert {seed.placements[name] for name in RUPEE_SPOTS} <= set(palette)
    assert step({"Green A": "Rupee (1)", "Blue B": "Rupees (5)"}) == {}
    transforms = step({"Green A": "Hylian Shield", "Blue B": "Rupees (5)"})
    assert set(transforms) == set(census[0].files)
    for path, transform in transforms.items():
        result = byml.read(transform(byml.write(banc[path])))
        assert [a["Gyaml"] for a in result["Actors"][:3]] == ["Obj_Shield_Hylian", "Obj_Rupee_Blue", "Obj_Rupee_Green"]
        result["Actors"][0]["Gyaml"] = "Obj_Rupee_Green"
        assert byml.same(result, banc[path])
    for placements in ({"Green A": "Sword", "Blue B": "Rupees (5)"}, {"Blue B": "Rupees (5)"}):
        with pytest.raises(PatchError, match="palette"):
            step(placements)


def test_a_given_palette_only_narrows_the_native_rupee_palette():
    given = {rupees.SHUFFLE: ("Rupee (1)", "Rupees (5)", "Sword"), "BossHeart": ("Piece of Heart",)}
    settings = Settings(shuffle=("Chest", rupees.SHUFFLE), location_type_items=given)
    effective, step = rupee_setup(*seed_inputs(), settings)
    assert effective.location_type_items == {**given, rupees.SHUFFLE: ("Rupee (1)", "Rupees (5)")}
    with pytest.raises(PatchError, match="palette"):
        step({"Green A": "Piece of Heart", "Blue B": "Rupees (5)"})


def test_choosing_rupee_without_admitted_world_locations_refuses_rather_than_shuffling_none():
    spec, census, definitions, banc, data = seed_inputs()
    for name in RUPEE_SPOTS:
        spec["locations"][name]["keep_vanilla"] = "qualification held"
    with pytest.raises(PatchError, match="qualification is held"):
        rupee_setup(spec, census, definitions, banc, data, Settings(shuffle=("Chest", rupees.SHUFFLE)))
    native = Settings(shuffle=("Chest",))
    assert rupee_setup(spec, census, definitions, banc, data, native) == (native, None)


@pytest.mark.parametrize(
    "fault",
    [
        "definition",
        "duplicate",
        "kind",
        "census",
        "census_duplicate",
        "stale",
        "area",
        "item",
        "remake",
        "colour",
        "shared",
        "flag",
        "copy",
        "script",
    ],
)
def test_missing_stale_duplicate_or_held_sources_refuse_seed_setup(fault):
    spec, census, definitions, banc, data = seed_inputs()
    vanilla = {}
    if fault == "definition":
        definitions.pop(0)
    elif fault == "duplicate":
        definitions.append(replace(definitions[0], id=99, name="Copy"))
    elif fault == "kind":
        definitions[0] = replace(definitions[0], kind="freestanding")
    elif fault == "census":
        census.pop(0)
    elif fault == "census_duplicate":
        census.append(census[0])
    elif fault == "stale":
        definitions[0] = replace(definitions[0], vanilla_item="Obj_Rupee_Purple")
    elif fault == "area":
        spec["locations"]["Green A"]["area"] = "Other"
    elif fault == "item":
        spec["locations"]["Green A"]["vanilla"] = "Rupees (20)"
    elif fault == "remake":
        vanilla = {"Green A": "Piece of Heart"}
    elif fault == "colour":
        spec["locations"]["Blue B"]["vanilla"] = "Rupee (1)"
    elif fault == "shared":
        spec["locations"]["Blue B"]["vanilla"] = "Rupee (1)"
        definitions[1] = replace(definitions[1], id=42, vanilla_item="Obj_Rupee_Green")
    elif fault == "flag":
        data["Data"]["Bool64bitKey"] = [row for row in data["Data"]["Bool64bitKey"] if row["Hash"] != 42]
    elif fault == "copy":
        banc.pop(census[0].files[0])
    else:
        banc[census[0].files[0]]["AiGroups"][0]["References"].append({"Reference": U64(42), "Id": "Scripted"})
    with pytest.raises(PatchError):
        rupee_setup(spec, census, definitions, banc, data, Settings(shuffle=("Chest", rupees.SHUFFLE)), vanilla)


def test_river_sources_admit_the_full_palette_unless_an_explicit_world_exclusion_narrows_it():
    spec, census, definitions, banc, data = seed_inputs("ZoraRiver")
    settings = Settings(shuffle=("Chest", rupees.SHUFFLE))
    colours = Settings(shuffle=settings.shuffle, location_type_items={rupees.SHUFFLE: ("Rupee (1)", "Rupees (5)")})
    effective, _ = rupee_setup(spec, census, definitions, banc, data, colours)
    assert effective.location_type_items == colours.location_type_items
    _, step = rupee_setup(spec, census, definitions, banc, data, settings)
    for path, transform in step({"Green A": "Piece of Heart", "Blue B": "Hylian Shield"}).items():
        result = byml.read(transform(byml.write(banc[path])))
        # plan 23.6: the heart piece is its touch-and-fetch variant at a rupee spot, the shield the game's own
        assert [a["Gyaml"] for a in result["Actors"][:2]] == [
            "Obj_Clawshot_Heart_Piece_TouchFetch",
            "Obj_Shield_Hylian",
        ]
        assert all(actor["Dynamic"] == {"IsInZoraRiver": True} for actor in result["Actors"][:3])
    for name in RUPEE_SPOTS:
        spec["locations"][name]["excluded_items"] = ["Hylian Shield", "Piece of Heart"]
    effective, step = rupee_setup(spec, census, definitions, banc, data, settings)
    seed = generate(spec, 0, effective, attempts=1)
    assert {seed.placements[name] for name in RUPEE_SPOTS} <= {"Rupee (1)", "Rupees (5)", "Rupees (20)"}
    for path, transform in step({"Green A": "Rupees (20)", "Blue B": "Rupees (5)"}).items():
        result = byml.read(transform(byml.write(banc[path])))
        assert all(actor["Dynamic"] == {"IsInZoraRiver": True} for actor in result["Actors"][:3])
    with pytest.raises(PatchError, match="palette/surface"):
        step({"Green A": "Piece of Heart", "Blue B": "Rupees (5)"})


@pytest.mark.parametrize("case", ["none", "one", "missing", "held", "all_held", "n64_only", "impostor"])
@pytest.mark.parametrize("areas", [(), ("Elsewhere",)])
def test_public_seed_entry_refuses_an_incomplete_global_rupee_catalog_before_native_io(tmp_path, case, areas):
    from clawshot.census.definitions import load
    from clawshot.patch import make_seed

    definitions = [d for d in load() if d.kind == RUPEE]
    selected = definitions[: {"none": 0, "one": 1, "missing": len(definitions) - 1}.get(case, len(definitions))]
    locations = {d.oot_randomizer_name or d.name: {"type": rupees.SHUFFLE, "vanilla": "Rupee (1)"} for d in selected}
    if case == "held":
        next(iter(locations.values()))["keep_vanilla"] = "qualification held"
    elif case == "all_held":
        for info in locations.values():
            info["keep_vanilla"] = "qualification held"
    elif case == "n64_only":
        next(iter(locations.values()))["n64_only"] = True
    elif case == "impostor":
        locations["Synthetic Uncatalogued Rupee"] = locations.pop(next(iter(locations)))
    spec = {
        "start": "Root",
        "goal": "True",
        "settings": {"starting_age": "child"},
        "items": {"Rupee (1)": {"class": "normal"}},
        "regions": [
            {"name": "Root", "exits": {"Rupee Region": "True", "Elsewhere": "True"}},
            {"name": "Rupee Region", "area": "Rupee Area", "locations": dict.fromkeys(locations, "True")},
            {"name": "Elsewhere", "area": "Elsewhere"},
        ],
        "locations": locations,
    }
    settings = Settings(shuffle=("Chest", rupees.SHUFFLE), areas=areas)
    # This is a valid synthetic world even when the selected area contains no rupees.
    # A leaked partial admission would continue to the missing dump, not fail world construction.
    prepare(spec, settings)
    with pytest.raises(PatchError):
        make_seed(tmp_path / "no-dump-needed", 0, settings, spec)


def scripted_source(monkeypatch):
    """Synthetic letter-shaped source: pin the complete groups, not an extracted native fixture."""
    import hashlib

    banc = {CHILD: tree()}
    banc[CHILD]["AiGroups"][0]["References"].append({"Reference": U64(42), "Id": "Rupee"})
    banc[CHILD]["SimultaneousGroups"] = [[U64(42), U64(900)]]
    banc[CHILD]["FarDeleteGroups"] = [[U64(42), U64(900)]]
    refs = rupees._references(banc[CHILD], 42)
    checksum = hashlib.sha256(byml.write({"bindings": refs})).hexdigest()
    monkeypatch.setattr(rupees, "_BINDING_CONTRACTS", {42: {CHILD: checksum}})
    return location(files=(CHILD,)), banc


def test_audited_scripted_source_preserves_complete_group_wiring_for_every_pickup(monkeypatch):
    loc, banc = scripted_source(monkeypatch)
    source, _ = qualify(loc, banc)
    transformed = rupees.changes({42: "Obj_Rupee_Red"}, [source])[CHILD](byml.write(banc[CHILD]))
    result = byml.read(transformed)
    assert result["Actors"][0]["Gyaml"] == "Obj_Rupee_Red"
    result["Actors"][0]["Gyaml"] = loc.actor
    assert byml.same(result, banc[CHILD])
    for pickup in sorted(rupees.PICKUPS - RUPEE_ACTORS):
        output = rupees.changes({42: pickup}, [source])[CHILD](byml.write(banc[CHILD]))
        result = byml.read(output)
        assert result["Actors"][0]["Gyaml"] == pickup
        result["Actors"][0]["Gyaml"] = loc.actor
        result["Actors"][0]["Translate"] = banc[CHILD]["Actors"][0]["Translate"]
        assert byml.same(result, banc[CHILD])


@pytest.mark.parametrize("change", ["logic", "reference", "simultaneous", "far_delete", "removed", "moved"])
def test_script_binding_freshness_is_checked_during_qualification_and_write(monkeypatch, change):
    loc, banc = scripted_source(monkeypatch)
    source, _ = qualify(loc, banc)
    changed = copy.deepcopy(banc)
    if change == "logic":
        changed[CHILD]["AiGroups"][0]["Logic"] = "DifferentLogic"
    elif change == "reference":
        changed[CHILD]["AiGroups"][0]["References"][-1]["Id"] = "DifferentActor"
    elif change == "simultaneous":
        changed[CHILD]["SimultaneousGroups"][0].append(U64(901))
    elif change == "far_delete":
        changed[CHILD]["FarDeleteGroups"][0].remove(U64(900))
    else:
        for key in ("AiGroups", "SimultaneousGroups", "FarDeleteGroups"):
            changed[CHILD][key] = []
    if change == "moved":
        changed = {ADULT: changed[CHILD]}
        with pytest.raises(PatchError, match="script/group/link"):
            qualify(replace(loc, files=(ADULT,)), changed)
    else:
        with pytest.raises(PatchError, match="script/group/link"):
            qualify(loc, changed)
        with pytest.raises(PatchError, match="script/group/link"):
            rupees.changes({42: "Obj_Rupee_Red"}, [source])[CHILD](byml.write(changed[CHILD]))


@pytest.mark.parametrize("song_mode", ["song", "anywhere"])
def test_full_palette_has_time_fairy_boomerang_hammer_and_only_anywhere_songs_never_raw_major_items(song_mode):
    spec, census, definitions, banc, data = seed_inputs()
    spec["items"].update(
        {name: {} for name in ("Ocarina of Time", "Fairy Ocarina", "Song of Time", "Boomerang", "Megaton Hammer")}
    )
    effective, _ = rupee_setup(
        spec,
        census,
        definitions,
        banc,
        data,
        Settings(shuffle=("Chest", rupees.SHUFFLE), songs=song_mode),
    )
    palette = effective.location_type_items[rupees.SHUFFLE]
    assert "Ocarina of Time" in palette
    assert ("Song of Time" in palette) is (song_mode == "anywhere")
    assert {"Fairy Ocarina", "Boomerang", "Megaton Hammer"} <= set(palette)
    assert "Sword" not in palette


@pytest.mark.parametrize(
    "pickup",
    # plan 23.6: the touch-and-fetch actors of the Rupee contract (W49, W51)
    [
        "Obj_Clawshot_Item_Boomerang_TouchFetch",
        "Obj_Clawshot_Item_Hammer_TouchFetch",
        "Obj_Clawshot_Ocarina_Fairy_TouchFetch",
    ],
)
def test_raw_writer_accepts_the_table_admitted_world_actors(pickup):
    source, _ = qualify()
    assert rupees.changes({42: pickup}, [source])
