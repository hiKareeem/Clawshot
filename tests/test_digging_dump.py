"""Read-only native inputs: route inverse, genuine gift guard composition, held-carrier dependencies."""

import copy

import pytest

from clawshot.census import definitions
from clawshot.census.gifts import FLOW_VERSIONS, flow_files, scan_gifts
from clawshot.census.scan import read_romfs_byml
from clawshot.formats import byml, evfl, sarc, zsdic
from clawshot.patch import actor_packs, digging, gifts, items, placed_models
from clawshot.patch.shops import member_path

pytestmark = pytest.mark.dump


@pytest.fixture(scope="module")
def native_context(romfs):
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    versions = read_romfs_byml(romfs, dictionaries, FLOW_VERSIONS)["Versions"]
    return dictionaries, flow_files(romfs, versions), scan_gifts(romfs)


@pytest.mark.parametrize("reward", ["Progressive Hookshot", "Megaton Hammer"])
@pytest.mark.parametrize(
    "transform,selected",
    [(digging.prize_spot, (9,)), (digging.prize_scenes, (8, 9, 10)), (digging.prize_experiment, (0,))],
)
def test_dump_digging_preserves_true_award_once_guard_fees_and_cleanup(
    romfs, native_context, reward, transform, selected
):
    dictionaries, files, census = native_context
    actor = items.load().actor(reward)
    plan = gifts.plan({digging.CHECK: actor}, census, definitions.load(), gifts.load())
    transforms = gifts.file_changes(plan, files)
    path = files[digging.FLOW]
    original = dictionaries.decompress(path, (romfs / path).read_bytes())
    given = evfl.read(transforms[path](original))
    changed = evfl.read(transform(evfl.write(given)))
    before, after = given.flowchart, changed.flowchart
    old = {event.name: event for event in before.events}
    new = {event.name: event for event in after.events}
    assert new["Event628"].params["ActorName"] == actor
    assert new["Event628"].next == old["Event628"].next
    assert old["Event449"] == new["Event449"]
    experimental = transform is digging.prize_experiment
    assert len(after.events) == len(before.events) + (10 if experimental else 2)
    selector = new[digging.ADDED]
    routes = dict(selector.cases)
    assert set(routes) == {value for value, _ in old["Event433"].cases}
    assert all(
        target == before.events.index(old["Event119"] if soil in selected else old["Event219"])
        for soil, target in selector.cases
    )
    assert dict(new["Event219"].cases)[6] == dict(old["Event119"].cases)[0]
    assert dict(new["Event219"].cases)[7] == dict(old["Event132"].cases)[0]
    retry = new[digging.RETRY]
    assert all(
        target == (dict(old["Event155"].cases)[6] if soil in selected else dict(old["Event119"].cases)[0])
        for soil, target in retry.cases
    )
    for result in (6, 7):
        assert dict(new["Event155"].cases)[result] == after.events.index(retry)
    if experimental:
        for result, target in old["Event155"].cases:
            if result in (6, 7):
                continue
            extra = after.events[dict(new["Event155"].cases)[result]]
            assert isinstance(extra, evfl.SwitchEvent)
            assert all(
                destination == (dict(old["Event155"].cases)[6] if soil in selected else target)
                for soil, destination in extra.cases
            )
    # Restore exactly the allowed route changes. Every fee, refusal, grant, flag and parallel cleanup stays native.
    new["Event93"].next = old["Event93"].next
    new["Event219"].cases = copy.deepcopy(old["Event219"].cases)
    new["Event155"].cases = copy.deepcopy(old["Event155"].cases)
    del after.events[len(before.events) :]
    assert changed == given


def test_dump_all_soils_prepared_and_only_three_have_matching_native_scene_anchors(romfs, native_context):
    dictionaries, files, _ = native_context
    path = files[digging.FLOW]
    chart = evfl.read(dictionaries.decompress(path, (romfs / path).read_bytes())).flowchart
    events = {event.name: event for event in chart.events}
    bank = read_romfs_byml(romfs, dictionaries, "Banc/Graveyard/Graveyard_Child_Static.bcett.byml.zs")
    actors = {actor["Name"]: actor for actor in bank["Actors"] if actor.get("Name")}
    assert [value for value, _ in events["Event433"].cases] == list(range(11))
    expected = tuple(f"Soil_{letter}" for letter in "ABCDEFGH") + digging.SCENE_SOILS
    for code, target in events["Event433"].cases:
        params = chart.events[target].params
        assert params["SoilInstanceName"] == expected[code]
        assert all(name in actors for name in params.values())
        soil = actors[expected[code]]
        assert soil["Gyaml"] == "Obj_Graveyard_DiggingHoleSoil_A_01"
        if code >= 8:
            assert soil["Dynamic"]["SoilType"] == 2
            letter = "ABC"[code - 8]
            assert params["LocatorInstanceName"] == f"Dm_Locator_Soil_{letter}"
            assert all(f"Dm_Anchor_Locator_Soil_{letter}_{side}" in actors for side in ("Left", "Center", "Right"))
    # A/B/C use the same effective side pairing, despite differing event order and world transforms.
    for demo_code, side_index in events["Event286"].cases:
        side = chart.events[side_index]
        for choice, scene_index in side.cases:
            params = chart.events[scene_index].params
            prefix = f"Dm_Anchor_Locator_Soil_{'ABC'[demo_code]}_"
            assert params["DestinationAnchorNameCenter"] == prefix + "Center"
            assert params["DestinationAnchorNameDampe"] == prefix + ("Right" if choice == 0 else "Left")
            assert params["DestinationAnchorNamePlayer"] == prefix + ("Left" if choice == 0 else "Right")


@pytest.mark.parametrize("reward", ["Progressive Hookshot", "Megaton Hammer"])
def test_dump_appearance_is_private_and_keeps_rise_libraries_and_item_pose(romfs, native_context, reward):
    dictionaries, _, _ = native_context
    actor = items.load().actor(reward)
    changes = digging.changes(romfs, {digging.CHECK: reward}, items.load())

    def pair(path):
        original = dictionaries.decompress(path, (romfs / path).read_bytes())
        return original, changes[path](original)

    before, after = map(sarc.read, pair(digging.getitem.pack_path(digging.CARRIER)))
    param = actor_packs.actor_member(digging.CARRIER)
    for name in before:
        if name != param:
            assert before[name] == after[name], name
    assert set(after) - set(before) == {placed_models.member_name(digging.CARRIER), digging.ANIMATION}
    old_components = placed_models.effective_components(before, digging.CARRIER)
    new_components = placed_models.effective_components(after, digging.CARRIER)
    for key in old_components.keys() - {"ModelInfoRef", "AnimationRef"}:
        assert old_components[key] == new_components[key], key
    assert byml.read(after[member_path(new_components["ASInfoRef"])])["AutoPlayASName"] == "Act_Dig"
    source_path = digging.getitem.pack_path(actor)
    source = sarc.read(dictionaries.decompress(source_path, (romfs / source_path).read_bytes()))
    source_components = placed_models.effective_components(source, actor)
    expected_model = actor_packs.resolve_node([source], member_path(source_components["ModelInfoRef"]))
    assert byml.read(after[placed_models.member_name(digging.CARRIER)]) == expected_model
    native_motion = actor_packs.resolve_node([before], member_path(old_components["AnimationRef"]))
    model_motion = actor_packs.resolve_node([source], member_path(source_components["AnimationRef"]))
    motions = byml.read(after[digging.ANIMATION])["AnimationResources"]
    assert all(resource in motions for resource in native_motion["AnimationResources"])
    assert all(resource in motions for resource in model_motion["AnimationResources"])
    for path in (placed_models.ACTOR_INFO, placed_models.GAME_ACTOR_INFO):
        original, written = pair(path)
        old_rows, new_rows = byml.read(original), byml.read(written)
        old_index = {row["__RowId"]: row for row in old_rows}
        new_index = {row["__RowId"]: row for row in new_rows}
        carrier = new_index[digging.CARRIER]
        if path == placed_models.ACTOR_INFO:
            assert carrier["FmdbName"] == old_index[actor]["FmdbName"]
            assert carrier["ActorName"] == old_index[digging.CARRIER]["ActorName"]
            assert all(
                resource in carrier["AnimationResources"]
                for resource in old_index[digging.CARRIER]["AnimationResources"]
            )
            assert all(resource in carrier["AnimationResources"] for resource in old_index[actor]["AnimationResources"])
        else:
            assert carrier.get("ModelVariationAnims") == old_index[actor].get("ModelVariationAnims")
            assert carrier["IsRespawn"] == old_index[digging.CARRIER]["IsRespawn"]
        new_rows[new_rows.index(carrier)] = old_index[digging.CARRIER]
        assert new_rows == old_rows
