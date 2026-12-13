"""Synthetic compositions of the paid-dig route, appearance and common resource writer."""

import pytest
from synthetic_effects import HEART_ACTION_USERS, build_table
from test_digging import appearance, start_tour
from test_gifts_digging import change as moved_gift
from test_gifts_digging import chart as award_chart
from test_songs import AS_INFO, native_files, users_snapshot, write_romfs

from clawshot.census.gifts import FLOW_VERSIONS
from clawshot.formats import byml, elink, evfl, msbt, rstb, sarc
from clawshot.patch import actor_packs, digging, getitem, gifts, items, placed_models, songs, text
from clawshot.patch.plan import Plan
from clawshot.patch.shops import member_path
from clawshot.patch.write import write

FLOW_PATH = f"Event/EventFlow/{digging.FLOW}.110.bfevfl.zs"
MALS_PATH = text.archive_path("USen")
CARRIER_PACK = getitem.pack_path(digging.CARRIER)
SONG_REWARD = "Song of Time"
SONG = "Item_Melody_TimeSong"

# Name the one native row this feature owns, independently of which row the writer selects.
CARRIER_ROW = "Obj_Heart_Piece_Digging_Hole"


def expected_carrier_row(native, path, model, *, song=None):
    """Build the expected row from the dump's carrier and model, not from a digging transform."""
    original, donor = native[CARRIER_ROW], native[model]
    expected = dict(original)
    if path == songs.GAME_ACTOR_INFO:
        if "ModelVariationAnims" in donor:
            expected["ModelVariationAnims"] = donor["ModelVariationAnims"]
        else:
            expected.pop("ModelVariationAnims", None)
        return expected

    assert path == songs.ACTOR_INFO, path
    for field in (
        "FmdbName",
        "ModelProjectName",
        "ModelAabbMin",
        "ModelAabbMax",
        "ModelVariationFmabName",
        "ModelVariationFmabFrame",
    ):
        if field in donor:
            expected[field] = donor[field]
        else:
            expected.pop(field, None)
    for field in ("InstanceHeapSize", "PreActorRenderInfoHeapSize"):
        if field in original and field in donor:
            expected[field] = type(original[field])(original[field] + donor[field])
    for field in ("CalcRadius", "DisplayRadius", "LoadRadius"):
        if field in original and field in donor:
            expected[field] = type(original[field])(max(original[field], donor[field]))
    resources = [*original.get("AnimationResources", []), *donor.get("AnimationResources", [])]
    if model in getitem.OCARINAS:
        resources += [{"ModelProjectName": "Item_Common_Animation"}, {"ModelProjectName": f"{model}_Animation"}]
    expected["AnimationResources"] = [resource for i, resource in enumerate(resources) if resource not in resources[:i]]
    if song is not None:
        expected["ELinkUserName"] = f"Clawshot_Dampe_{song}"
    elif model != "Obj_Heart_Piece":
        expected["ELinkUserName"] = "Clawshot_Dampe_NoHeart"
    return expected


def _with_award():
    document = start_tour()
    chart = document.flowchart
    award = award_chart()
    offset = len(chart.events)
    data = chart.actors[1]
    data.actions.append(gifts.SET_ACTION)
    cleanup = len(chart.actors)
    chart.actors.append(award.actors[1])
    fork, grant, remove_prop, join, close = award.events
    fork.forks = [offset + index for index in fork.forks]
    fork.join += offset
    remove_prop.actor = cleanup
    join.next += offset
    close.actor = 1
    close.action = data.actions.index(gifts.SET_ACTION)
    next(node for node in chart.events if node.name == "ExtraPay").next = offset
    chart.events.extend([fork, grant, remove_prop, join, close])
    chart.entry_points.append(evfl.EntryPoint("Prize", offset))
    return document


def _digging_files(document, model):
    carrier, donor, fixture_model = appearance()
    own = actor_packs.actor_member(digging.CARRIER)
    param = byml.read(carrier[own])
    param["Components"]["ASRef"] = "?AS/Obj_Heart_Piece.root.asb"
    carrier[own] = byml.write(param)
    carrier["NativeRiseInfo"] = byml.write({"AutoPlayASName": "Act_Dig"})
    source = donor.pop(actor_packs.actor_member(fixture_model))
    model_info = member_path(byml.read(source)["Components"]["ModelInfoRef"])
    info = byml.read(donor[model_info])
    info.update(FmdbName=model, ModelProjectName=model)
    donor[model_info] = byml.write(info)
    donor[actor_packs.actor_member(model)] = source

    refusal, _ = text.REFUSAL_MESSAGE.split(":")
    voice = msbt.Tag(3, 0, b"\x0f\x00\x00")
    messages = {
        digging.MESSAGES: msbt.write(msbt.Msbt({"Talk_33": [voice, "Tonight's tour begins."]}, 7)),
        f"{refusal}.msbt": msbt.write(msbt.Msbt({text.DAMPE_DONOR: [voice, "Have a good race."]}, 7)),
        "Unrelated.bin": b"untouched",
    }
    return {
        FLOW_VERSIONS: byml.write({"Versions": {digging.FLOW: "110"}}),
        FLOW_PATH: evfl.write(document),
        CARRIER_PACK: sarc.write(carrier),
        getitem.pack_path(model): sarc.write(donor),
        MALS_PATH: sarc.write(messages),
    }


def _play(chart, entry="Talk", *, soil=9, roll=0, cash=100, paid=False, accept=True):
    """Replay the fixture's route and actual guarded fork; record the grant, cleanup and dialogue."""
    flags = {digging.FLAG: paid}
    granted, actions = [], []
    budget = 50

    def walk(index):
        nonlocal cash, budget
        while index != evfl.NONE:
            budget -= 1
            assert budget > 0, (entry, soil, roll)
            event = chart.events[index]
            if isinstance(event, evfl.ForkEvent):
                for branch in event.forks:
                    walk(branch)
                index = event.join
                continue
            if isinstance(event, evfl.SwitchEvent):
                query = chart.actors[event.actor].queries[event.query]
                match query:
                    case digging.LOTTERY:
                        value = roll
                    case digging.SPOT_QUERY:
                        value = soil
                    case gifts.READ_QUERY:
                        value = 0 if flags[event.params["GameDataName"]] else 1
                    case "HasMoney":
                        value = 0 if cash >= event.params["Value"] else 1
                    case "Accept":
                        value = 0 if accept else 1
                    case _:
                        raise AssertionError((event.name, query))
                index = dict(event.cases)[value]
                continue
            if isinstance(event, evfl.SubFlowEvent):
                assert (event.flowchart, event.entry_point) == ("Dm_SY_GetInEvent", "GetInEvent_NotTurn_NotNpc_Dampe")
                granted.append(event.params["ActorName"])
            elif isinstance(event, evfl.ActionEvent):
                action = chart.actors[event.actor].actions[event.action]
                match action:
                    case "Pay" | "Rupee":
                        cash += event.params["Value"]
                    case gifts.SET_ACTION:
                        flags[event.params["GameDataName"]] = event.params["Value"]
                    case "Cleanup" | "EventFadeOut":
                        actions.append(action)
                    case "EventTalk":
                        actions.append(event.params["MessageId"])
                    case "EventWait":
                        pass
                    case _:
                        raise AssertionError((event.name, action))
            index = event.next

    walk(chart.entry_point(entry).main_event)
    return cash, flags[digging.FLAG], granted, actions


def _directions(archive):
    parts = msbt.read(archive[digging.MESSAGES]).messages[digging.INSTRUCTION_LABEL]
    return " ".join(" ".join(part for part in parts if isinstance(part, str)).split())


def test_digging_and_gifts_keep_award_guard_and_routes(tmp_path, zsdic_pack):
    gift = moved_gift()
    table = items.load()
    actor = table.actor("Boomerang")
    files = _digging_files(_with_award(), actor)
    write_romfs(tmp_path, zsdic_pack, files)
    gifts_step = gifts.file_changes([gift], {digging.FLOW: FLOW_PATH})
    digging_step = digging.changes(tmp_path, {digging.CHECK: "Boomerang"}, table)
    given = gifts_step[FLOW_PATH](files[FLOW_PATH])
    chart = evfl.read(digging_step[FLOW_PATH](given)).flowchart

    for roll in (0, 6, 7):
        assert _play(chart, roll=roll) == (85, True, [actor], ["Cleanup"])
        assert _play(chart, soil=8, roll=roll) == (95, False, [], [])
    assert _play(chart, cash=9) == (9, False, [], [])
    assert _play(chart, cash=14) == (4, False, [], [])
    cash, paid, _, _ = refused = _play(chart, accept=False)
    assert refused == (90, False, [], [])
    for roll in (6, 7):
        assert _play(chart, "Retry", roll=roll, cash=cash, paid=paid) == (85, True, [actor], ["Cleanup"])
        assert _play(chart, "Retry", soil=8, roll=roll, cash=cash, paid=paid) == (95, False, [], [])
        assert _play(chart, "Retry", roll=roll, cash=cash, paid=paid, accept=False) == (90, False, [], [])
        assert _play(chart, "Retry", roll=roll, cash=4, paid=paid) == (4, False, [], [])
    assert _play(chart, paid=True) == (95, True, [], [])
    # Enter the award fork directly as well: the outer claimed-soil query cannot stand in for the gift's guard.
    assert _play(chart, "Prize", paid=True) == (100, True, [], ["Cleanup"])
    grant = next(event for event in chart.events if event.name == "Event628")
    saved = chart.events[grant.next]
    assert chart.actors[saved.actor].actions[saved.action] == gifts.SET_ACTION
    assert saved.params == {"GameDataName": digging.FLAG, "Index": -1, "Value": True}

    assert _play(chart, "StartTour")[3] == [
        f"EventFlowMsg/{digging.FLOW}:Talk_33",
        f"EventFlowMsg/{digging.FLOW}:{digging.INSTRUCTION_LABEL}",
        "EventFadeOut",
    ]
    messages = sarc.read(digging_step[MALS_PATH](files[MALS_PATH]))
    assert _directions(messages) == digging.INSTRUCTION


@pytest.fixture
def song_composition(tmp_path, zsdic_pack):
    romfs = tmp_path / "dump"
    files = native_files()
    model = getitem.model_actor(SONG)
    files.update(_digging_files(start_tour(), model))
    files[songs.ELINK] = build_table(HEART_ACTION_USERS)
    # Native-shaped inputs: only the carrier rises and the instrument has its own appearance row.
    motion = [{"ModelProjectName": "SyntheticRise"}]
    files[songs.ACTOR_INFO] = byml.write(
        sorted(
            [
                *byml.read(files[songs.ACTOR_INFO]),
                {"__RowId": digging.CARRIER, "ActorName": digging.CARRIER, "AnimationResources": motion},
            ],
            key=lambda row: row["__RowId"].encode(),
        )
    )
    files[songs.GAME_ACTOR_INFO] = byml.write(
        sorted(
            [
                *byml.read(files[songs.GAME_ACTOR_INFO]),
                {"__RowId": digging.CARRIER, "IsRespawn": False},
                {"__RowId": model, "ModelVariationAnims": [{"Fmab": "ToolPose"}]},
            ],
            key=lambda row: row["__RowId"].encode(),
        )
    )
    dictionaries = write_romfs(romfs, zsdic_pack, files)
    return (
        romfs,
        files,
        dictionaries,
        songs.build(romfs).changes,
        digging.changes(romfs, {digging.CHECK: SONG_REWARD}, items.load()),
    )


@pytest.mark.parametrize("digging_first", [True, False], ids=["production-order", "former-order"])
def test_digging_table_and_effect_writers_keep_both_edits(song_composition, digging_first):
    _, files, _, song_step, digging_step = song_composition
    steps = (digging_step, song_step) if digging_first else (song_step, digging_step)
    model = getitem.model_actor(SONG)
    for path in (songs.ACTOR_INFO, songs.GAME_ACTOR_INFO):
        native = {row["__RowId"]: row for row in byml.read(files[path])}
        baseline = song_step[path](files[path]) if path in song_step else files[path]
        expected = {row["__RowId"]: row for row in byml.read(baseline)}
        expected[CARRIER_ROW] = expected_carrier_row(native, path, model, song=SONG)
        actual = files[path]
        for step in steps:
            if path in step:
                actual = step[path](actual)
        rows = {row["__RowId"]: row for row in byml.read(actual)}
        assert byml.same(rows, expected), byml.difference(rows, expected)

    path = songs.ELINK
    before = elink.decode(song_step[path](files[path]))
    after = elink.decode(steps[1][path](steps[0][path](files[path])))
    user = digging.song_user(SONG)
    assert set(after.user_names()) == {*before.user_names(), user}
    assert users_snapshot(after, before.user_names()) == users_snapshot(before, before.user_names())
    previous = after.call_params(songs.user_name(SONG), "Wait")
    rise = after.call_params(user, "Wait")
    assert rise["RuntimeAssetName"] == previous["RuntimeAssetName"] == songs.load_effects().songs[SONG].effect
    assert previous["Bone"] == "Root" and rise["Bone"] == "Skl_Root"
    assert ("AS[Lower]", "Act_Dig", ["Wait"]) in after.action_triggers(user)


def _round32(length):
    return (length + 31) // 32 * 32


def _assert_song_members(read, final, original, files):
    for song in getitem.SONG_MODELS:
        path = getitem.pack_path(song)
        old, new = sarc.read(files[path]), sarc.read(read(path))
        param = actor_packs.actor_member(song)
        components = byml.read(new[param])["Components"]
        need = rstb.required_size(param, len(new[param]), len(components))
        assert final.get(param) == need > original.get(param)
        model = member_path(components["ModelInfoRef"])
        growth = max(0, _round32(len(new[model])) - _round32(len(old[model])))
        assert final.get(model) == original.get(model) + growth
        anim = getitem.animation_member(song)
        assert final.get(anim) == _round32(len(new[anim])) + 5096 + 88 * 2
        link = songs.elink_member(song)
        assert final.get(link) == _round32(len(new[link])) + 5064
        assert byml.read(new[link])["UserName"] == songs.user_name(song)


def test_common_writer_keeps_digging_and_prior_allocations(song_composition, tmp_path):
    romfs, files, dictionaries, song_step, digging_step = song_composition
    refusal_step = text.dampe_refusal_changes(romfs)
    prior_steps = (refusal_step, song_step)
    all_paths = refusal_step.keys() | song_step.keys() | digging_step.keys()
    original = rstb.ResourceSizeTable(names={"UnrelatedNamedEntry": 12345})
    original.set("Unrelated.bin", 7000)
    original.set(AS_INFO, 6000)
    for path in sorted(all_paths):
        original.set(path, rstb.required_size(path, len(files[path])))
        if not path.endswith(".pack.zs"):
            continue
        for member, content in sarc.read(files[path]).items():
            entry = 6000
            if member.endswith(rstb.ACTOR_PARAM):
                count = len(byml.read(content)["Components"])
                entry = rstb.required_size(member, len(content), count)
            original.set(member, entry)
    original.set(songs.STATIC, 1 << 20)  # An already ample native entry must not be lowered.
    (romfs / rstb.TABLE_PATH).parent.mkdir(parents=True)
    (romfs / rstb.TABLE_PATH).write_bytes(dictionaries.compress(rstb.TABLE_PATH, rstb.write(original)))

    prior_root, final_root = tmp_path / "earlier", tmp_path / "combined"
    write(Plan([], [], []), romfs, prior_root, extra_changes=prior_steps)
    write(Plan([], [], []), romfs, final_root, extra_changes=(refusal_step, digging_step, song_step))

    def read(path, root=final_root):
        return dictionaries.decompress(path, (root / "romfs" / path).read_bytes())

    prior = rstb.read(read(rstb.TABLE_PATH, prior_root))
    final = rstb.read(read(rstb.TABLE_PATH))
    carrier_param = actor_packs.actor_member(digging.CARRIER)
    may_grow = {rstb.path_hash(path) for path in (*digging_step, carrier_param)}
    for crc, size in prior.hashes.items():
        assert final.hashes[crc] >= size, hex(crc)
        if crc not in may_grow:
            assert final.hashes[crc] == size, hex(crc)
    for crc, size in original.hashes.items():
        assert prior.hashes[crc] >= size, hex(crc)
    assert final.names == prior.names == original.names
    assert final.get("Unrelated.bin") == original.get("Unrelated.bin")
    assert final.get(AS_INFO) == original.get(AS_INFO)

    for path in sorted(all_paths):
        data = read(path)
        assert final.get(path) == max(original.get(path), rstb.required_size(path, len(data))), path
    for path in (songs.ELINK, MALS_PATH, songs.ACTOR_INFO):
        assert final.get(path) > prior.get(path), path  # Both writers' growth must fit the shared file.
    _assert_song_members(read, final, original, files)

    old, carrier = sarc.read(files[CARRIER_PACK]), sarc.read(read(CARRIER_PACK))
    components = byml.read(carrier[carrier_param])["Components"]
    assert final.get(carrier_param) == _round32(len(carrier[carrier_param])) + 5144 + 48 * len(components)
    assert final.get(carrier_param) > original.get(carrier_param)
    model = placed_models.member_name(digging.CARRIER)
    donor = member_path(placed_models.effective_components(old, digging.CARRIER)["ModelInfoRef"])
    growth = _round32(len(carrier[model])) - _round32(len(old[donor]))
    assert growth > 0
    assert final.get(model) == original.get(donor) + growth
    animation = byml.read(carrier[digging.ANIMATION])["AnimationResources"]
    assert len(animation) == 3  # Native rise library plus both instrument libraries.
    assert final.get(digging.ANIMATION) == _round32(len(carrier[digging.ANIMATION])) + 5096 + 88 * len(animation)
    assert final.get(digging.ELINK_MEMBER) == _round32(len(carrier[digging.ELINK_MEMBER])) + 5064
    assert byml.read(carrier[digging.ELINK_MEMBER])["UserName"] == digging.song_user(SONG)

    game = byml.read(files[songs.GAME_ACTOR_INFO])
    game_rows = {row["__RowId"]: row for row in game}
    game_rows[digging.CARRIER][placed_models.VARIATION] = game_rows[getitem.model_actor(SONG)][placed_models.VARIATION]
    assert byml.same(byml.read(read(songs.GAME_ACTOR_INFO)), game)

    earlier_mals, final_mals = sarc.read(read(MALS_PATH, prior_root)), sarc.read(read(MALS_PATH))
    refusal, label = text.REFUSAL_MESSAGE.split(":")
    refusal_member = f"{refusal}.msbt"
    assert label in msbt.read(earlier_mals[refusal_member]).messages
    assert final_mals[refusal_member] == earlier_mals[refusal_member]
    assert _directions(final_mals) == digging.INSTRUCTION
