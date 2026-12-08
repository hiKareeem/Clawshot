"""The song get effects on the player's dump (plan 8.2-8.5, 8.9): the step's output decodes to the data file's values
and keeps every native user, effect, member and row; a Gift seed writes them all and no floor pickup (rounds/r21-pr41.md
finding 4); a seed whose settings keep songs home writes none of them and refuses a moved song; the same seed gives
the same folder in two processes. The full step, pickups included, is still checked on the dump (``applied``, the
sizing test)."""

import math
import os
import subprocess
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

import pytest
from test_digging_composition import CARRIER_ROW, SONG, SONG_REWARD, expected_carrier_row
from test_digging_text_composition import DAMPE_SITE, LANGUAGES, assert_directions
from test_elink_dump import decoded_users
from test_getitem_ocarina_dump import assert_ocarina_pack, step_module
from test_hint_dungeon_names import shown
from test_songs import users_snapshot

from clawshot.census.hints import flow_path
from clawshot.formats import byml, elink, evfl, msbt, rstb, sarc, vfx, zsdic
from clawshot.generate import Settings
from clawshot.generate.fill import FillError, allowed, check_beatable
from clawshot.patch import (
    OCARINA_GET_MODEL,
    SONG_GET_EFFECTS,
    actor_packs,
    digging,
    event_lines,
    getitem,
    gifts,
    make_seed,
    placed_models,
    saria_farewell,
    songs,
    text,
    write_seed,
)
from clawshot.patch import items as item_actors
from clawshot.patch import (
    ocarina as ocarina_receipt,
)
from clawshot.patch.plan import PatchError, Plan
from clawshot.patch.shops import actor_path, member_path
from clawshot.patch.write import write
from clawshot.world.load import load_spec

EFFECTS = songs.load_effects()
SONG_SEED = ("--seed", "4242", "--shuffle", "Chest", "Gift", "--songs", "anywhere")  # all twelve songs move
FEATURE_FILES = (songs.ELINK, songs.STATIC, *(getitem.pack_path(s) for s in getitem.SONG_MODELS))
PICKUP_FILES = tuple(getitem.pack_path(songs.pickup_name(s)) for s in getitem.SONG_MODELS)


@pytest.fixture(scope="module")
def applied(romfs):
    """The step built on the dump and every change applied to its native file."""
    dicts = zsdic.Dictionaries.from_romfs(romfs)
    delivery = songs.build(romfs, pickups=True)
    native = {path: dicts.decompress(path, (romfs / path).read_bytes()) for path in delivery.changes}
    return delivery, native, {path: transform(native[path]) for path, transform in delivery.changes.items()}


@pytest.mark.dump
def test_dump_elink_users_decode_to_the_data_file_and_natives_stay(applied):
    """2.1: the twelve users' calls carry the values of data/song_effects.toml; every native user is unchanged."""
    _, native, out = applied
    before, after = elink.decode(native[songs.ELINK]), elink.decode(out[songs.ELINK])
    names = before.user_names()
    assert decoded_users(after, names) == decoded_users(before, names)
    for song, effect in EFFECTS.songs.items():
        user = songs.user_name(song)
        if isinstance(effect, songs.NonWarpEffect):
            for key in ("Wait", "GetDemo"):
                params = after.call_params(user, key)
                assert params["RuntimeAssetName"] == effect.effect and params["Scale"] == pytest.approx(effect.scale)
                assert params["Bone"] == "Root"
            assert after.call_params(user, "GetDemo")["PositionY"] == 0.0
            continue
        calls = after.calls(user)
        for key, place, condition in (
            ("Wait", effect.floor, EFFECTS.floor_condition),
            ("GetDemo", effect.get_pose, EFFECTS.get_pose_condition),
        ):
            kind, first, last = after.container(user, key)
            assert (kind, last - first) == (3, 8)
            for i in range(9):
                child, call = after.call_params(user, first + i), calls[first + i]
                assert call.condition == condition and child["Bone"] == "Root"
                assert child["RuntimeAssetName"] == (songs.SPARK, songs.AURA, songs.LIGHT)[min(i // 4, 2)]
                colour = (place.sparks, place.aura, place.light)[min(i // 4, 2)]
                assert (child["Red"], child["Green"], child["Blue"]) == pytest.approx(colour)
                assert (child["Scale"], child["PositionY"]) == pytest.approx((place.scale, place.position_y))
                assert (child["RotationX"], child["LifeScale"]) == pytest.approx((effect.rotation_x, effect.life_scale))
                radius = effect.ring_radius if i < 8 else 0.0
                angle = math.radians(90 * (i % 4))
                assert child["PositionX"] == pytest.approx(radius * math.cos(angle), abs=1e-6)


@pytest.mark.dump
def test_dump_static_gets_the_clones_and_keeps_every_effect(applied):
    """2.2"""
    _, native, out = applied
    before, after = byml.read(native[songs.STATIC])["PtclBin"].data, byml.read(out[songs.STATIC])["PtclBin"].data
    names = vfx.effect_names(before)
    assert vfx.effect_names(after) == names + list(songs.CLONES)
    for name, keep in songs.CLONES.items():
        assert vfx.emitters(after, name) == list(keep)
    assert [n for n in names if vfx.effect_bytes(after, n) != vfx.effect_bytes(before, n)] == []
    vfx.check(after, dict.fromkeys(songs.CLONES, songs.CHARGE))


@pytest.mark.dump
def test_dump_song_packs_and_rows(applied):
    """2.3: each song pack changed as the record says and otherwise native; its row shows the ocarina."""
    _, native, out = applied
    rows = {row["__RowId"]: row for row in byml.read(out[songs.ACTOR_INFO])}
    native_rows = {row["__RowId"]: row for row in byml.read(native[songs.ACTOR_INFO])}
    for song, ocarina in getitem.SONG_MODELS.items():
        path = getitem.pack_path(song)
        old, new = sarc.read(native[path]), sarc.read(out[path])
        param = member_path(actor_path(song))
        components = byml.read(new[param])["Components"]
        assert components["XLinkRef"] == songs.XLINK and components["ASRef"] == "?AS/Item_Common.root.asb"
        model = member_path(components["ModelInfoRef"])
        assert byml.read(new[model])["FmdbName"] == ocarina
        added = {getitem.animation_member(song), songs.elink_member(song), member_path(components["ASInfoRef"])}
        assert set(new) == set(old) | added
        assert {n for n in old if new[n] != old[n]} == {param, model}
        for field in getitem.MODEL_FIELDS:
            assert rows[song][field] == native_rows[ocarina][field]
        assert rows[song]["ELinkUserName"] == songs.user_name(song)


@pytest.mark.dump
def test_dump_pickup_packs_and_rows(applied):
    """2.4: the twelve pickups and their rows in all three tables."""
    delivery, _, out = applied
    for path in (songs.ACTOR_INFO, songs.GAME_ACTOR_INFO, songs.POUCH_ACTOR_INFO):
        ids = [row["__RowId"] for row in byml.read(out[path])]
        assert {songs.pickup_name(s) for s in getitem.SONG_MODELS} <= set(ids), path
    for song in getitem.SONG_MODELS:
        pack = sarc.read(delivery.new_files[getitem.pack_path(songs.pickup_name(song))].data)
        components = byml.read(pack[member_path(actor_path(songs.pickup_name(song)))])["Components"]
        assert components["ActorNameRef"] == f"?ActorSystem/ActorName/{song}.engine__actor__ActorName.bgyml"
        assert byml.read(pack[songs.elink_member(songs.pickup_name(song))]) == {"UserName": songs.user_name(song)}


def _pin_digging_song(seed):
    """Move the song without inventing or losing items, and keep the tour reachable in a beatable fill."""
    placements = {name: seed.placements[name] for name in seed.shuffled}
    target = digging.CHECK
    source = next(name for name, item in placements.items() if item == SONG_REWARD)
    displaced = placements[target]
    assert allowed(seed.world, seed.settings, target, SONG_REWARD)

    def candidates():
        if allowed(seed.world, seed.settings, source, displaced):
            yield {source: displaced, target: SONG_REWARD}
        # A restricted source (or a reward needed before it) can use an early filler check as a third slot.
        for sphere in seed.spheres:
            for via in sphere:
                if via in (source, target) or via not in placements:
                    continue
                filler = placements[via]
                if (
                    not seed.world.items[filler].progression
                    and allowed(seed.world, seed.settings, source, filler)
                    and allowed(seed.world, seed.settings, via, displaced)
                ):
                    yield {source: filler, via: displaced, target: SONG_REWARD}

    failures = []
    for swap in candidates():
        try:
            spheres = check_beatable(seed.world, seed.placements | swap)
        except FillError as error:
            failures.append((swap, str(error)))
            continue
        if any(target in sphere for sphere in spheres):
            pinned = placements | swap
            assert Counter(pinned.values()) == Counter(placements.values())
            return pinned
        failures.append((swap, "the tour is out of logic"))
    pytest.fail(f"Cannot put {SONG_REWARD} at the tour from {source!r}, replacing {displaced!r}: {failures}")


def _romfs_reader(romfs, dictionaries):
    return lambda path: dictionaries.decompress(path, (romfs / path).read_bytes())


@pytest.fixture(scope="module")
def song_seed(romfs, tmp_path_factory):
    out = tmp_path_factory.mktemp("song-seed")
    # As the CLI builds a Gift seed (clawshot.__main__): the gift setup first, then make_seed.
    settings = Settings(shuffle=("Chest", "Gift"), songs="anywhere")
    spec, settings, step = gifts.seed_setup(romfs, load_spec(), settings)
    output = make_seed(romfs, 4242, settings, spec, extra_steps=[step])
    if output.seed.placements[digging.CHECK] != SONG_REWARD:
        placements = _pin_digging_song(output.seed)
        output = make_seed(romfs, 4242, settings, spec, extra_steps=[step], placements=placements)
    assert output.seed.placements[digging.CHECK] == SONG_REWARD
    written = write_seed(output, romfs, out)
    return output, {info.path: info for info in written}, out


@pytest.mark.dump
def test_dump_a_gift_seed_writes_every_feature_file_and_no_pickup(romfs, song_seed):
    """2.1-2.3 in a seed: the files are written, .100 is not; no pickup pack, no pickup row in any actor table, and
    no placement file names a pickup (Kareem, 2026-11-23: written only once a feature places them)."""
    output, files, out = song_seed
    assert output.steps == (OCARINA_GET_MODEL, SONG_GET_EFFECTS)  # Chest and Gift shuffle: both steps, by setting
    assert output.spoiler()["patch"]["steps"] == list(output.steps)
    assert set(FEATURE_FILES) <= set(files)
    assert not set(PICKUP_FILES) & (set(files) | set(output.new_files))
    assert "ELink2/elink2.Product.100.belnk.zs" not in files
    # Identify the song step by its ActorInfo writer, not by whichever step happens to end up last on ELink.
    (song_index,) = [
        i for i, step in enumerate(output.extra_changes) if step.get(songs.ACTOR_INFO) is songs.patch_actor_info
    ]
    song_step = output.extra_changes[song_index]
    assert song_step.keys() == {songs.ACTOR_INFO, *FEATURE_FILES}
    assert not any(song_step.keys() & step.keys() for step in output.extra_changes[song_index + 1 :])
    dicts = zsdic.Dictionaries.from_romfs(romfs)
    for path in files:
        if path.startswith("Banc/") or path in (songs.ACTOR_INFO, songs.GAME_ACTOR_INFO, songs.POUCH_ACTOR_INFO):
            assert b"Obj_Clawshot_Melody_" not in dicts.decompress(path, (out / "romfs" / path).read_bytes()), path
    table = rstb.read(dicts.decompress(rstb.TABLE_PATH, (out / "romfs" / rstb.TABLE_PATH).read_bytes()))
    static = files[songs.STATIC]
    assert table.get(songs.STATIC) == rstb.required_size(songs.STATIC, static.new_size)  # own formula, no margin


@pytest.mark.dump
def test_dump_song_digging_keeps_the_award_and_every_language_message(romfs, song_seed):
    _, files, out = song_seed
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    native = _romfs_reader(romfs, dictionaries)
    written = _romfs_reader(out / "romfs", dictionaries)
    path = flow_path(romfs, digging.FLOW)
    chart = evfl.read(written(path)).flowchart
    events = {event.name: event for event in chart.events}
    grant = events["Event628"]
    assert grant.params["ActorName"] == SONG
    assert chart.events[grant.next].params == {"GameDataName": digging.FLAG, "Index": -1, "Value": True}
    assert chart.events[events["Event93"].next] == events[digging.ADDED]
    assert {soil: chart.events[i].name for soil, i in events[digging.ADDED].cases} == {
        soil: "Event119" if soil == 9 else "Event219" for soil in range(11)
    }
    direction = chart.events[events["Event144"].next]
    assert direction.params["MessageId"] == f"EventFlowMsg/{digging.FLOW}:{digging.INSTRUCTION_LABEL}"
    assert chart.events[direction.next].name == "Event387"

    assert {path for path in files if path.startswith("Mals/")} == {text.archive_path(lang) for lang in LANGUAGES}
    key = text.read_text_key(romfs, SONG, dictionaries)
    reward_member, reward_label = DAMPE_SITE
    (marks,) = [
        line.marks
        for line in event_lines.load()
        if line.check == digging.CHECK and (line.file, line.label) == DAMPE_SITE
    ]
    refusal_name, refusal_label = text.REFUSAL_MESSAGE.split(":")
    refusal_member = f"{refusal_name}.msbt"
    for language in LANGUAGES:
        path = text.archive_path(language)
        before, after = sarc.read(native(path)), sarc.read(written(path))
        assert_directions(before, after, language)
        old, new = (msbt.read(archive[reward_member]).messages for archive in (before, after))
        pouch = msbt.read(before[text.POUCH_TEXT])
        prize = event_lines.raw_text(text.item_name(pouch, key))
        expected = event_lines.raw_text(old[reward_label])
        for start, length in reversed(marks[language].spans):
            expected = expected[:start] + prize + expected[start + length :]
        assert expected != event_lines.raw_text(old[reward_label]), language
        assert event_lines.raw_text(new[reward_label]) == expected, language
        assert {label: parts for label, parts in new.items() if label != digging.INSTRUCTION_LABEL} == {
            **old,
            reward_label: new[reward_label],
        }, language
        refusal = msbt.read(after[refusal_member]).messages[refusal_label]
        plain = " ".join(text.DAMPE_REFUSAL[language]).replace("[", "").replace("]", "")
        expected_refusal = " ".join(plain.split())
        assert shown(refusal) == expected_refusal, language


@pytest.mark.dump
def test_dump_song_digging_composes_with_both_cosmetic_writers(romfs, song_seed, applied):
    output, _, out = song_seed
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    native = _romfs_reader(romfs, dictionaries)
    written = _romfs_reader(out / "romfs", dictionaries)
    steps = output.extra_changes
    receipt = max(
        i for i, step in enumerate(steps) if any(step_module(t) == ocarina_receipt.__name__ for t in step.values())
    )
    (dig_index,) = [
        i
        for i, step in enumerate(steps)
        if songs.ACTOR_INFO in step and step_module(step[songs.ACTOR_INFO]) == digging.__name__
    ]
    (get_index,) = [i for i, step in enumerate(steps) if step.get(songs.ACTOR_INFO) is getitem.patch_ocarina_actor_info]
    (song_index,) = [i for i, step in enumerate(steps) if step.get(songs.ACTOR_INFO) is songs.patch_actor_info]
    assert receipt + 1 == dig_index < get_index < song_index

    def peers_only(path, data):
        for i, step in enumerate(steps):
            if i != dig_index and path in step:
                data = step[path](data)
        return data

    model = getitem.FAIRY  # Song of Time uses the Fairy Ocarina, not the native song's rupee body.
    for path in saria_farewell.TABLES:
        raw = native(path)
        rows = {row["__RowId"]: row for row in byml.read(raw)}
        carrier = expected_carrier_row(rows, path, model, song=SONG)
        expected = [carrier if row["__RowId"] == CARRIER_ROW else row for row in byml.read(peers_only(path, raw))]
        final_rows = byml.read(written(path))
        assert byml.same(final_rows, expected), (path, byml.difference(final_rows, expected))
        final = {row["__RowId"]: row for row in final_rows}
        farewell = saria_farewell.FAREWELL
        assert byml.same(final[farewell], {**rows[saria_farewell.SARIA], "__RowId": farewell}), path
        if path == songs.ACTOR_INFO:
            assert all("CalcPriority" not in final[actor] for actor in getitem.OCARINAS)
            assert final[getitem.SARIA_PROP]["CalcPriority"] == "After"
            for song, donor in getitem.SONG_MODELS.items():
                assert final[song]["FmdbName"] == rows[donor]["FmdbName"] != rows[song]["FmdbName"]
                assert final[song]["ELinkUserName"] == songs.user_name(song)

    path = songs.ELINK
    baseline = elink.decode(peers_only(path, native(path)))
    final = elink.decode(written(path))
    user = f"Clawshot_Dampe_{SONG}"
    assert set(final.user_names()) == {*baseline.user_names(), user}
    assert users_snapshot(final, baseline.user_names()) == users_snapshot(baseline, baseline.user_names())
    for song in getitem.SONG_MODELS:
        get_user = songs.user_name(song)
        assert final.action_triggers(get_user) == baseline.action_triggers(get_user)
    assert ("AS[Lower]", "Act_Dig", ["Wait"]) in final.action_triggers(user)
    wait = final.call_params(user, "Wait")
    assert wait["RuntimeAssetName"] == EFFECTS.songs[SONG].effect
    assert wait["Scale"] == pytest.approx(EFFECTS.songs[SONG].scale)
    assert wait["Bone"] == "Skl_Root" and wait["PositionY"] == 0.0

    for instrument in getitem.OCARINAS:
        assert_ocarina_pack(native, written, instrument)
    _, _, songs_alone = applied
    for path in (songs.STATIC, *(getitem.pack_path(song) for song in getitem.SONG_MODELS)):
        assert written(path) == songs_alone[path], path

    path = getitem.pack_path(CARRIER_ROW)
    before, after = sarc.read(native(path)), sarc.read(written(path))
    param = actor_packs.actor_member(CARRIER_ROW)
    old_components = placed_models.effective_components(before, CARRIER_ROW)
    donor = sarc.read(native(getitem.pack_path(model)))
    donor_components = placed_models.effective_components(donor, model)
    model_member = placed_models.member_name(CARRIER_ROW)
    expected_param = byml.read(before[param])
    expected_param["Components"].update(
        ModelInfoRef=f"?{model_member}",
        AnimationRef=f"?{digging.ANIMATION}",
        ELinkRef=f"?{digging.ELINK_MEMBER}",
        XLinkRef=songs.XLINK,
    )
    assert byml.same(byml.read(after[param]), expected_param)
    assert set(after) - set(before) == {model_member, digging.ANIMATION, digging.ELINK_MEMBER}
    assert {name for name in before if before[name] != after[name]} == {param}
    expected_model = actor_packs.resolve_node([donor], member_path(donor_components["ModelInfoRef"]))
    assert byml.same(byml.read(after[model_member]), expected_model)
    rise = actor_packs.resolve_node([before], member_path(old_components["AnimationRef"]))
    library = rise["AnimationResources"]
    for name in ("Item_Common_Animation", f"{model}_Animation"):
        resource = {"ModelProjectName": name}
        if resource not in library:
            library.append(resource)
    assert byml.same(byml.read(after[digging.ANIMATION]), rise)
    assert byml.read(after[digging.ELINK_MEMBER]) == {"UserName": user}


@pytest.mark.dump
def test_dump_a_seed_whose_settings_keep_songs_home_writes_none_of_the_feature_files(romfs, tmp_path):
    output = make_seed(romfs, seed=4242, settings=Settings())  # the defaults: no Gift shuffle
    assert output.steps == ()
    assert not songs.moved_songs(output.seed.placements, output.seed.world, item_actors.load())
    assert all(songs.ELINK not in step for step in output.extra_changes)
    assert not (set(FEATURE_FILES) | set(PICKUP_FILES)) & set(output.new_files)


@pytest.mark.dump
def test_dump_a_moved_song_the_settings_do_not_allow_is_refused(romfs):
    """S8: a placement the settings rule does not cover (another placer's) stops the seed; no rupee-model song."""
    filled = make_seed(romfs, seed=4242, settings=Settings())
    chest = filled.seed.shuffled[0]
    placements = {name: filled.seed.placements[name] for name in filled.seed.shuffled} | {chest: "Zeldas Lullaby"}
    with pytest.raises(PatchError, match="do not run the song get effects"):
        make_seed(romfs, seed=4242, settings=Settings(), placements=placements)


@pytest.mark.dump
def test_dump_song_seed_same_folder_in_two_processes(romfs, tmp_path):
    """2.8: same seed, settings and version, two processes with different hash seeds: identical folders, the song
    files among them."""

    def run(hash_seed):
        out = tmp_path / f"run{hash_seed}"
        argv = [sys.executable, "-m", "clawshot", "--romfs", str(romfs), "--out", str(out), *SONG_SEED]
        result = subprocess.run(argv, capture_output=True, text=True, env={**os.environ, "PYTHONHASHSEED": hash_seed})
        assert result.returncode == 0, result.stderr
        return {p.relative_to(out).as_posix(): p.read_bytes() for p in sorted(out.rglob("*")) if p.is_file()}

    with ThreadPoolExecutor(2) as pool:
        first, second = pool.map(run, ("1", "2"))
    assert first == second
    for path in (songs.ELINK, songs.STATIC, getitem.pack_path("Item_Melody_SunSong")):
        assert f"romfs/{path}" in first, path
    assert not any("Obj_Clawshot_Melody_" in path for path in first)


@pytest.mark.dump
def test_dump_song_step_sizes_every_changed_and_new_member(romfs, tmp_path):
    """3.4 on the dump (replaces test_getitem_dump's oracle for the removed mesh swap): written through the common
    writer alone, every entry is the native one kept or raised to its formula, every new resource gets its formula,
    copied members keep the entry of what they copy, and the song ModelInfo keeps its native entry plus its rounded
    growth."""
    dicts = zsdic.Dictionaries.from_romfs(romfs)
    delivery = songs.build(romfs, pickups=True)
    out = tmp_path / "songs"
    written = write(Plan([], [], []), romfs, out, extra_changes=(delivery.changes,), new_files=delivery.new_files)
    original = rstb.read(dicts.decompress(rstb.TABLE_PATH, (romfs / rstb.TABLE_PATH).read_bytes()))
    table = rstb.read(dicts.decompress(rstb.TABLE_PATH, (out / "romfs" / rstb.TABLE_PATH).read_bytes()))
    assert all(table.hashes[crc] >= entry for crc, entry in original.hashes.items())
    for info in written:
        if info.path == rstb.TABLE_PATH:
            continue
        need = rstb.required_size(info.path, info.new_size)
        assert table.get(info.path) == (need if info.entry is None else max(info.entry, need)), info.path
    for song in getitem.SONG_MODELS:
        path = getitem.pack_path(song)
        old = sarc.read(dicts.decompress(path, (romfs / path).read_bytes()))
        new = sarc.read(dicts.decompress(path, (out / "romfs" / path).read_bytes()))
        param = member_path(actor_path(song))
        components = byml.read(new[param])["Components"]
        need = rstb.required_size(param, len(new[param]), len(components))
        assert table.get(param) == max(original.get(param), need)
        model = member_path(components["ModelInfoRef"])
        growth = max(0, ((len(new[model]) + 31) // 32 - (len(old[model]) + 31) // 32) * 32)
        assert table.get(model) == original.get(model) + growth
        animation, link = getitem.animation_member(song), songs.elink_member(song)
        assert table.get(animation) == rstb.required_size(animation, len(new[animation]), resources=2)
        assert table.get(link) == rstb.required_size(link, len(new[link]))
        assert table.get(member_path(components["ASInfoRef"])) == original.get(member_path(components["ASInfoRef"]))
    for path, file in delivery.new_files.items():
        members = sarc.read(file.data)
        for name, source in file.copied.items():
            native = original.get(name)
            assert table.get(name) >= native, (path, name, source)
        for name in set(members) - set(file.copied):
            assert original.get(name) is None and table.get(name) is not None, name
