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
def test_dump_digging_preserves_true_award_once_guard_fees_and_cleanup(romfs, native_context, reward):
    dictionaries, files, census = native_context
    actor = items.load().actor(reward)
    plan = gifts.plan({digging.CHECK: actor}, census, definitions.load(), gifts.load())
    transforms = gifts.file_changes(plan, files)
    path = files[digging.FLOW]
    original = dictionaries.decompress(path, (romfs / path).read_bytes())
    given = evfl.read(transforms[path](original))
    changed = evfl.read(digging.prize_spot(evfl.write(given)))
    before, after = given.flowchart, changed.flowchart
    old = {event.name: event for event in before.events}
    new = {event.name: event for event in after.events}
    assert new["Event628"].params["ActorName"] == actor
    assert new["Event628"].next == old["Event628"].next
    assert old["Event449"] == new["Event449"]
    assert len(after.events) == len(before.events) + 2
    selector = new[digging.ADDED]
    selected = dict(selector.cases)
    assert set(selected) == {value for value, _ in old["Event433"].cases}
    assert selected[9] == before.events.index(old["Event119"])
    assert all(target == before.events.index(old["Event219"]) for soil, target in selector.cases if soil != 9)
    assert dict(new["Event219"].cases)[6] == dict(old["Event119"].cases)[0]
    assert dict(new["Event219"].cases)[7] == dict(old["Event132"].cases)[0]
    retry = new[digging.RETRY]
    assert dict(retry.cases)[9] == dict(old["Event155"].cases)[6]
    assert all(target == dict(old["Event119"].cases)[0] for soil, target in retry.cases if soil != 9)
    for result in (6, 7):
        assert dict(new["Event155"].cases)[result] == after.events.index(retry)
    # Restore exactly the allowed route changes. Every fee, refusal, grant, flag and parallel cleanup stays native.
    new["Event93"].next = old["Event93"].next
    new["Event219"].cases = copy.deepcopy(old["Event219"].cases)
    new["Event155"].cases = copy.deepcopy(old["Event155"].cases)
    after.events.pop()
    after.events.pop()
    assert changed == given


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
