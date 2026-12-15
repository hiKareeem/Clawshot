"""Read-only native source, helper-dependency and isolated-folder oracles."""

from collections import Counter
from copy import deepcopy

import pytest
from held_trade import HeldTradeSettings
from test_event_registration import World, changed_dependencies, checked_entries, dump_events

from clawshot.census.hints import flow_path
from clawshot.formats import byml, evfl, rstb, sarc, zsdic
from clawshot.generate import prepare
from clawshot.generate import trade as policy
from clawshot.generate.fill import shuffled_locations
from clawshot.patch import bags, event_models, gifts, trade, trade_child, trade_hatch, trade_selector
from clawshot.patch.gamedata import GAME_DATA_LIST
from clawshot.patch.plan import Plan
from clawshot.patch.write import write
from clawshot.save import key
from clawshot.world import load_spec

pytestmark = pytest.mark.dump


@pytest.fixture(scope="module")
def feature(romfs):
    rewards = {check.name: "Item_Boomerang" for check in trade_child.CHECKS}
    built = trade.build(romfs, rewards, mode="both")
    steps = (*built.changes, bags.changes(romfs), *built.receipts)
    return built, steps


def patched(romfs, dictionaries, steps, path):
    data = dictionaries.decompress(path, (romfs / path).read_bytes())
    for changes in steps:
        if path in changes:
            data = changes[path](data)
    return data


@pytest.mark.parametrize("mode", ("child", "adult", "both"))
def test_native_setup_releases_exact_source_items_without_extra_cuccos(romfs, mode):
    original = HeldTradeSettings(shuffle=("Chest", "Gift"), shuffle_trade_items=mode)
    spec, settings, _ = gifts.seed_setup(romfs, load_spec(), original)
    effective, world = prepare(spec, settings)
    shuffled = shuffled_locations(world, effective)
    pool = Counter(world.locations[name].vanilla for name in shuffled)
    selected = policy.sources(mode)
    for name, item in policy.sources("both").items():
        assert (name in shuffled) == (name in selected), (mode, name, world.locations[name])
        assert pool[item] == int(name in selected), (mode, item, pool[item])
    assert pool["Chicken"] == pool["Pocket Cucco"] == 0
    assert "Hideout Gerudo Membership Card" not in shuffled
    assert "DMT Biggoron" in shuffled
    replay, again = prepare(spec, HeldTradeSettings.from_string(effective.to_string()))
    assert replay.to_string() == effective.to_string()
    assert shuffled_locations(again, replay) == shuffled


def test_castle_source_does_not_rebind_ranch_or_native_hatch_conversations(romfs, feature):
    built, steps = feature
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    native_path = flow_path(romfs, trade_child.MALON)
    assert all(native_path not in changes for changes in steps)
    native_goto = flow_path(romfs, "Goto_HyruleCastle")
    before = evfl.read(dictionaries.decompress(native_goto, (romfs / native_goto).read_bytes())).flowchart
    after = evfl.read(patched(romfs, dictionaries, steps, native_goto)).flowchart
    for old, new in zip(before.actors, after.actors, strict=False):
        assert (old.name, old.secondary_name, old.argument_name, old.params) == (
            new.name,
            new.secondary_name,
            new.argument_name,
            new.params,
        )
    old_banc = byml.read(dictionaries.decompress(trade_child.PLACEMENT, (romfs / trade_child.PLACEMENT).read_bytes()))
    new_banc = byml.read(patched(romfs, dictionaries, steps, trade_child.PLACEMENT))
    for old, new in zip(old_banc["Actors"], new_banc["Actors"], strict=True):
        expected = deepcopy(old)
        if old["Hash"] == trade_child.MALON_HASH:
            expected["Gyaml"] = trade_child.CASTLE_MALON
            expected["Presence"]["FlagName"] = trade_child.HIDDEN
        assert byml.same(new, expected)
    assert set(new_banc) == set(old_banc)
    assert all(byml.same(new_banc[name], value) for name, value in old_banc.items() if name != "Actors")
    donor = "Pack/Actor/" + trade_child.MALON + ".pack.zs"
    native_pack = sarc.read(dictionaries.decompress(donor, (romfs / donor).read_bytes()))
    clone = sarc.read(built.new_files["Pack/Actor/" + trade_child.CASTLE_MALON + ".pack.zs"].data)
    for name, origin in built.new_files["Pack/Actor/" + trade_child.CASTLE_MALON + ".pack.zs"].copied.items():
        assert origin == donor and clone[name] == native_pack[name]


def test_new_helpers_have_real_call_targets_and_no_undeclared_or_dead_entry_dependencies(romfs, feature):
    built, steps = feature
    native, files = dump_events(romfs)
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    charts = dict(native.charts)
    for flow, path in files.items():
        if any(path in changes for changes in steps):
            charts[flow] = evfl.read(patched(romfs, dictionaries, steps, path)).flowchart
    for path, file in built.new_files.items():
        if path.endswith(".bfevfl.zs"):
            document = evfl.read(file.data)
            charts[document.flowchart.name] = document.flowchart
    settings = byml.read(patched(romfs, dictionaries, steps, trade_child.SETTINGS))
    analyzed = byml.read(patched(romfs, dictionaries, steps, trade_child.ANALYZED))
    result = World(charts, settings, analyzed)
    added = result.gaps() - native.gaps()
    assert not added, sorted(map(str, added))
    unchecked = changed_dependencies(native.charts, charts) - checked_entries(charts, settings)
    assert not unchecked, sorted(unchecked)


def test_all_new_source_bools_are_saved_and_receipt_services_keep_creation_metadata(romfs, feature):
    _, steps = feature
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    data = byml.read(patched(romfs, dictionaries, steps, GAME_DATA_LIST))
    saved = {int(row["Hash"]): row for row in data["Data"]["Bool"]}
    for flag in trade.flags("both").values():
        row = saved[key(flag)]
        assert row["SaveFileIndex"] == 0 and row["ResetTypeValue"] == 8 and row["DefaultValue"] is False
    for flow, name in (
        *((flow, "ChallengeSystemActor") for flow in trade_hatch.COMMITS),
        ("Dm_HrlCastle_0050", "PouchSystemActor"),
    ):
        path = flow_path(romfs, flow)
        chart = evfl.read(patched(romfs, dictionaries, steps, path)).flowchart
        service = next(actor for actor in chart.actors if actor.name == name and not actor.secondary_name)
        assert service.params is not None and service.params["EventMemberCreateMethod"] == 0
        assert not service.argument_name and service.entry_point == evfl.NONE


def test_child_adult_composition_writes_a_self_contained_private_folder(romfs, feature, tmp_path):
    built, steps = feature
    written = write(
        Plan([], [], []), romfs, tmp_path, extra_changes=steps, fast_start_files=built.files, new_files=built.new_files
    )
    assert set(built.new_files) <= {file.path for file in written}
    pouch = byml.read((tmp_path / "romfs" / trade_selector.TABLE).read_bytes())
    for rows in pouch.values():
        if isinstance(rows, list):
            for row in rows:
                if "Actor" in row:
                    assert row["Actor"], row["BtnName"]
    assert [actor["ActorShort"] for actor in pouch["ItemArray"][22]["Actor"]] == ["Item_WeirdEgg"]
    assert len(pouch["ItemArray"][24:]) == 13
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    allocations = rstb.read(
        dictionaries.decompress(rstb.TABLE_PATH, (tmp_path / "romfs" / rstb.TABLE_PATH).read_bytes())
    )
    for file in written:
        if file.entry is not None and file.new_entry is not None:
            assert file.new_entry >= file.entry, file
        if file.path != rstb.TABLE_PATH and file.new_entry is not None:
            assert allocations.get(file.path) == file.new_entry, file


def test_song_at_letter_source_emits_in_courtyard_but_only_sleeps_in_shared_cleanup(romfs):
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    song = "Item_Melody_SariaSong"
    built = trade.build(romfs, {"HC Zeldas Letter": song}, mode="child")
    models, _ = event_models.seed_changes(romfs, {"HC Zeldas Letter": song})
    prior = (*built.changes, bags.changes(romfs), *built.receipts)
    steps = (*prior, models)
    container = "Dm_Item_Clawshot_" + song
    cleanup_path = flow_path(romfs, "Dm_SY_GetInEvent")
    original = evfl.read(patched(romfs, dictionaries, prior, cleanup_path))
    expected = deepcopy(original)
    actor = next(actor for actor in expected.flowchart.actors if actor.name == "Item_ZeldaLetter")
    actor.name = container
    assert evfl.read(patched(romfs, dictionaries, steps, cleanup_path)) == expected
    courtyard_path = flow_path(romfs, "Dm_HrlCastle_0050")
    courtyard = evfl.read(patched(romfs, dictionaries, steps, courtyard_path)).flowchart
    actors = [index for index, actor in enumerate(courtyard.actors) if actor.name == container]
    assert actors
    for index in actors:
        actor = courtyard.actors[index]
        emits = [
            event
            for event in courtyard.events
            if isinstance(event, evfl.ActionEvent)
            and event.actor == index
            and actor.actions[event.action] == event_models.EMIT
        ]
        assert emits and all(event.params["ELinkKey"] == "GetDemo" for event in emits)


def test_registered_trade_footprint_covers_every_actual_native_and_new_resource(romfs, feature):
    from writer_pair_registry import FILES, SINGLE_TARGETS

    built, _ = feature
    actual = {
        *(path for changes in (*built.changes, *built.receipts) for path in changes),
        *(file.path for file in built.files),
        *built.new_files,
    }
    actual = {"Mals/<language>.Product.110.sarc.zs" if path.startswith("Mals/") else path for path in actual}
    declared = {path for path, owners in FILES.items() if "trade" in owners} | set(SINGLE_TARGETS["trade"])
    assert actual == declared, ("undeclared or nonexistent trade output", actual ^ declared)


@pytest.mark.parametrize("mode", ("child", "adult", "both"))
def test_trade_source_flows_are_not_also_compiled_by_the_external_gift_writer(romfs, mode):
    requested = HeldTradeSettings(shuffle=("Chest", "Gift"), shuffle_trade_items=mode)
    spec, settings, gift_step = gifts.seed_setup(romfs, load_spec(), requested)
    _, world = prepare(spec, settings)
    placements = dict.fromkeys(shuffled_locations(world, settings), "Boomerang")
    changes = gift_step(placements)
    owned = set()
    if "child" in policy.families(mode):
        owned.update(("Goto_HyruleCastle", "Dm_HrlCastle_0050"))
    if "adult" in policy.families(mode):
        owned.update(("Dm_DeathMtTrail_0050", "Npc_Goron_Biggoron_Adult"))
    assert not {flow_path(romfs, flow) for flow in owned} & changes.keys()
    child = trade.build(romfs, dict.fromkeys(trade.flags(mode), "Item_Boomerang"), mode=mode)
    actual = {path for step in child.changes for path in step}
    assert {flow_path(romfs, flow) for flow in owned} <= actual
