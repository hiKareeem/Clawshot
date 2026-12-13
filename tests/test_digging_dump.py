"""Read-only native inputs: route inverse, genuine gift guard composition, held-carrier dependencies."""

import copy

import pytest

from clawshot.census import definitions
from clawshot.census.gifts import FLOW_VERSIONS, flow_files, reachable, scan_gifts
from clawshot.census.scan import read_romfs_byml
from clawshot.formats import byml, elink, evfl, msbt, sarc, zsdic
from clawshot.patch import actor_packs, custom_items, digging, getitem, gifts, items, placed_models, songs, text
from clawshot.patch.shops import member_path

pytestmark = pytest.mark.dump


@pytest.fixture(scope="module")
def native_context(romfs):
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    versions = read_romfs_byml(romfs, dictionaries, FLOW_VERSIONS)["Versions"]
    return dictionaries, flow_files(romfs, versions), scan_gifts(romfs)


@pytest.mark.parametrize("reward", ["Piece of Heart", "Rupees (5)", "Progressive Hookshot", "Megaton Hammer"])
@pytest.mark.parametrize("selected", [(8,), (9,), (10,), (8, 9, 10)])
def test_dump_digging_preserves_true_award_once_guard_fees_and_cleanup(romfs, native_context, reward, selected):
    dictionaries, files, census = native_context
    actor = items.load().actor(reward)
    plan = gifts.plan({digging.CHECK: actor}, census, definitions.load(), gifts.load())
    path = files[digging.FLOW]
    original = dictionaries.decompress(path, (romfs / path).read_bytes())
    if reward == "Piece of Heart":
        given = evfl.read(original)  # Gift off: the native check is not rewritten by the gift step.
    else:
        transforms = gifts.file_changes(plan, files)
        given = evfl.read(transforms[path](original))
    soils = tuple(digging.SCENE_SOILS[code - 8] for code in selected)
    changed = evfl.read(digging.prize_spot(evfl.write(given), soils=soils))
    before, after = given.flowchart, changed.flowchart
    old = {event.name: event for event in before.events}
    new = {event.name: event for event in after.events}
    assert new["Event628"].params["ActorName"] == actor
    assert new["Event628"].next == old["Event628"].next
    assert old["Event449"] == new["Event449"]
    assert len(after.events) == len(before.events) + 2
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
    added_calls = set()
    calls = (evfl.SubFlowEvent, evfl.SubFlowSwitchEvent)
    for original_entry, written_entry in zip(before.entry_points, after.entry_points, strict=True):
        previous = reachable(before, original_entry.main_event)
        additions = [
            index
            for index in sorted(reachable(after, written_entry.main_event) - previous)
            if isinstance(after.events[index], calls) and index not in original_entry.sub_flow_events
        ]
        expected = copy.deepcopy(original_entry)
        expected.sub_flow_events.extend(additions)
        assert written_entry == expected, (original_entry.name, written_entry, expected)
        added_calls.update(after.events[index].name for index in additions)
        written_entry.sub_flow_events = list(original_entry.sub_flow_events)
    assert added_calls == {"Event56"}, added_calls
    # Invert exactly the proven route/dependency changes; fees, grant, once flag and cleanup stay native.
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


@pytest.mark.parametrize("reward", ["Progressive Hookshot", "Megaton Hammer", "Arrows (5)", "Piece of Heart"])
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
    added = {placed_models.member_name(digging.CARRIER), digging.ANIMATION}
    if actor != "Obj_Heart_Piece":
        added.add(digging.ELINK_MEMBER)
    assert set(after) - set(before) == added
    old_components = placed_models.effective_components(before, digging.CARRIER)
    new_components = placed_models.effective_components(after, digging.CARRIER)
    for key in old_components.keys() - {"ModelInfoRef", "AnimationRef", "ELinkRef"}:
        assert old_components[key] == new_components[key], key
    assert byml.read(after[member_path(new_components["ASInfoRef"])])["AutoPlayASName"] == "Act_Dig"
    source_path = digging.getitem.pack_path(actor)
    if actor == "Obj_Heart_Piece":
        assert new_components["ELinkRef"] == old_components["ELinkRef"]
        assert songs.ELINK not in changes
    else:
        assert new_components["ELinkRef"] == "?" + digging.ELINK_MEMBER
        assert byml.read(after[digging.ELINK_MEMBER]) == {"UserName": digging.NEUTRAL_USER}
        old_effects, new_effects = map(elink.decode, pair(songs.ELINK))
        assert set(new_effects.user_names()) == {*old_effects.user_names(), digging.NEUTRAL_USER}
        for user in old_effects.user_names():
            assert new_effects.user_data(user) == old_effects.user_data(user), user
        source = "Obj_Heart_Piece"
        assert new_effects.action_triggers(digging.NEUTRAL_USER) == old_effects.action_triggers(source)
        for index, call in enumerate(old_effects.calls(source)):
            expected = old_effects.call_params(source, index)
            if call.key in ("Wait", "Digging_Hit"):
                expected = {**expected, "RuntimeAssetName": "@Blank"}
            assert new_effects.call_params(digging.NEUTRAL_USER, index) == expected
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
            expected_user = (
                old_index[digging.CARRIER]["ELinkUserName"] if actor == "Obj_Heart_Piece" else digging.NEUTRAL_USER
            )
            assert carrier["ELinkUserName"] == expected_user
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


def test_dump_all_catalogue_model_donors_keep_carrier_lifecycle_and_render_the_resolved_item(romfs, native_context):
    dictionaries, _, _ = native_context
    table = items.load()
    models = sorted({getitem.model_actor(table.actor(name)) for name in table.actors} | {custom_items.DONOR})
    path = getitem.pack_path(digging.CARRIER)
    native = dictionaries.decompress(path, (romfs / path).read_bytes())
    before = sarc.read(native)
    actor = actor_packs.actor_member(digging.CARRIER)
    old_components = placed_models.effective_components(before, digging.CARRIER)
    for model in models:
        path = getitem.pack_path(model)
        source = sarc.read(dictionaries.decompress(path, (romfs / path).read_bytes()))
        components = placed_models.effective_components(source, model)
        expected = actor_packs.resolve_node([source], member_path(components["ModelInfoRef"]))
        after = sarc.read(digging.carrier_transform(source, model)(native))
        assert byml.read(after[placed_models.member_name(digging.CARRIER)]) == expected, model
        changed_components = placed_models.effective_components(after, digging.CARRIER)
        assert all(
            changed_components[key] == value
            for key, value in old_components.items()
            if key not in ("ModelInfoRef", "AnimationRef")
        ), model
        assert all(after[name] == data for name, data in before.items() if name != actor), model


def test_dump_tour_directions_follow_talk_33_and_preserve_every_native_message_in_all_languages(romfs, native_context):
    dictionaries, files, _ = native_context
    path = files[digging.FLOW]
    native = dictionaries.decompress(path, (romfs / path).read_bytes())
    before = evfl.read(native)
    after = evfl.read(digging.instruction_flow(native))
    events = {event.name: event for event in after.flowchart.events}
    original_talk = next(event for event in before.flowchart.events if event.name == "Event144")
    line = events[digging.INSTRUCTION_EVENT]
    assert events["Event144"].params == original_talk.params
    assert line.next == original_talk.next == before.flowchart.events.index(events["Event387"])
    assert line.params == {
        **original_talk.params,
        "MessageId": f"EventFlowMsg/{digging.FLOW}:{digging.INSTRUCTION_LABEL}",
    }
    events["Event144"].next = original_talk.next
    after.flowchart.events.pop()
    assert after == before
    changes = digging.instruction_changes(romfs)
    assert len(changes) == 16
    for path, transform in changes.items():
        raw = dictionaries.decompress(path, (romfs / path).read_bytes())
        native_archive, changed = sarc.read(raw), sarc.read(transform(raw))
        document = msbt.read(changed[digging.MESSAGES])
        parts = document.messages.pop(digging.INSTRUCTION_LABEL)
        visible = " ".join(" ".join(part.replace("\n", " ") for part in parts if isinstance(part, str)).split())
        assert visible == digging.INSTRUCTION, path
        assert not any(
            isinstance(part, (msbt.Tag, msbt.TagEnd)) and (part.group, part.type) == (0, 0) for part in parts
        ), path
        pages = [""]
        for part in parts:
            if part == text.PAGE_BREAK:
                pages.append("")
            elif isinstance(part, str):
                pages[-1] += part
        assert all(1 <= len(page.split("\n")) <= 2 for page in pages), (path, pages)
        assert all(text._columns(row) <= 40 for page in pages for row in page.split("\n")), (path, pages)
        assert msbt.write(document) == native_archive[digging.MESSAGES]
        changed[digging.MESSAGES] = native_archive[digging.MESSAGES]
        assert sarc.write(changed) == raw


@pytest.mark.parametrize("song", getitem.SONG_MODELS)
def test_dump_song_effect_uses_carriers_native_act_dig_and_skl_root_outside_ui(romfs, native_context, song):
    dictionaries, _, _ = native_context
    effects = songs.load_effects()
    path = songs.ELINK
    original = dictionaries.decompress(path, (romfs / path).read_bytes())
    baseline = songs.patch_elink(original, effects=effects)
    table = elink.decode(digging.song_effect_transform(song, effects)(baseline))
    # The native carrier starts Wait from this exact action/slot, not a guessed scene-root prefix.
    native = elink.decode(original)
    slots, actions, _ = native._action_table("Obj_Heart_Piece", native.user_data("Obj_Heart_Piece"))
    lower = next(slot for slot in slots if native.name_at(slot[0]) == "AS[Lower]")
    assert digging.RISE_ACTION in [native.name_at(row[0]) for row in actions[lower[1] : lower[2] + 1]]
    path = getitem.pack_path(digging.CARRIER)
    carrier = sarc.read(dictionaries.decompress(path, (romfs / path).read_bytes()))
    components = placed_models.effective_components(carrier, digging.CARRIER)
    assert byml.read(carrier[member_path(components["ASInfoRef"])])["AutoPlayASName"] == digging.RISE_ACTION
    model = getitem.SONG_MODELS[song]
    path = getitem.pack_path(model)
    source = sarc.read(dictionaries.decompress(path, (romfs / path).read_bytes()))
    shown = sarc.read(digging.carrier_transform(source, model, elink_user=digging.song_user(song))(sarc.write(carrier)))
    own = byml.read(shown[actor_packs.actor_member(digging.CARRIER)])["Components"]
    assert own["XLinkRef"] == songs.XLINK
    assert byml.read(shown[member_path(own["ELinkRef"])])["UserName"] == digging.song_user(song)
    assert all(
        shown[name] == data for name, data in carrier.items() if name != actor_packs.actor_member(digging.CARRIER)
    )
    wait = next(i for i, call in enumerate(table.calls(digging.song_user(song))) if call.key == "Wait")
    effect = effects.songs[song]
    if isinstance(effect, songs.WarpEffect):
        children = [(i, call) for i, call in enumerate(table.calls(digging.song_user(song))) if call.parent == wait]
        assert len(children) == 9
        assert all(call.condition == effects.floor_condition for _, call in children)
        assert all(table.call_params(digging.song_user(song), i)["Bone"] == "Skl_Root" for i, _ in children)
    else:
        params = table.call_params(digging.song_user(song), "Wait")
        assert params["RuntimeAssetName"] == effect.effect and params["Bone"] == "Skl_Root"
