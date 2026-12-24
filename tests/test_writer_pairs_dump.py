"""Native writer compositions, including the public registration handoff rather than rebuilt calls."""

from collections import ChainMap
from dataclasses import replace
from functools import lru_cache
from itertools import combinations
from pathlib import Path

import pytest
from test_digging_composition import CARRIER_ROW, expected_carrier_row
from test_fairy_prices_composition import assert_fee_operands
from test_master_sword_get import plan as master_display_plan
from test_songs import users_snapshot
from writer_pair_registry import EXCLUSIVE_FILE_PAIRS, FILES, FLOW_PROFILE_OTHER_WITNESSES
from writer_pair_support import assert_handin_order, preserve_edits, reaches, snapshot

from clawshot import treasure_game as tcg
from clawshot.census import definitions
from clawshot.census.gifts import FLOW_VERSIONS, flow_files, reachable, scan_gifts
from clawshot.census.hints import stone_labels
from clawshot.census.scan import CHEST, FREESTANDING, GOLD_SKULLTULA, HEART_CONTAINER, RUPEE, scan
from clawshot.formats import byml, elink, evfl, msbt, sarc, zsdic
from clawshot.generate import Seed, Settings, generate, prepare
from clawshot.generate import entrances as entrance_policy
from clawshot.generate.fill import shuffled_locations
from clawshot.generate.key_families import HIDEOUT_SOURCES
from clawshot.patch import (
    age,
    bags,
    big_poes,
    custom_items,
    dampe_first_race,
    dampe_safety,
    darunia,
    deku_tree_story,
    digging,
    door,
    drops,
    entrances,
    equipment,
    event_lines,
    event_models,
    fairy_prices,
    fire_cells,
    first_pull,
    fishing,
    floor_keys,
    fortress,
    freestanding,
    gamedata,
    getitem,
    gifts,
    items,
    jail_keys,
    key_text,
    keys,
    king_zora,
    lacs_guard,
    make_seed,
    market_bridge,
    master_sword,
    master_sword_get,
    merchant_prices,
    mido_schedule,
    ocarina,
    ocarina_pickup,
    pedestal_window,
    pickup_builder,
    progressive,
    progressive_bonus,
    progressive_carriers,
    progressive_models,
    progressive_pickup,
    receive_event,
    reward_bridge,
    rewards,
    richard,
    richard_white_dog,
    rolling_goron,
    rupees,
    saria_farewell,
    scene_gifts,
    scene_handoff,
    scrubs,
    shops,
    songs,
    start_items,
    story_gates,
    talon,
    text,
    tokens,
    trade,
    trade_handins,
    trade_text,
    trials,
    zelda_courtyard,
)
from clawshot.patch import events as chest_events
from clawshot.patch._goggles import longshot_vines
from clawshot.patch.plan import ChestChange, Plan, link, make_plan, remake_vanilla, restrict_event_openings
from clawshot.patch.write import patch_tree
from clawshot.progressive import CHAINS
from clawshot.save import key
from clawshot.world.fairy_prices import catalog as fairy_catalog
from clawshot.world.load import load_spec

pytestmark = pytest.mark.dump


DIGGING_REGISTRY_REWARD = "Farores Wind"  # Native variation is an actual GameActorInfo edit.
DIGGING_FLOW = f"Event/EventFlow/{digging.FLOW}.110.bfevfl.zs"
DIGGING_GIFT_REWARD = "Boomerang"


def test_public_generation_passes_nondefault_poe_count_to_the_moved_reward_writer(romfs, public_handoff):
    """Dropping the count keyword in make_seed must fail when its returned writers run."""
    check, reward, count, language = "Market 10 Big Poes", "Boomerang", 1, "USen"
    _, output = public_handoff
    assert output.seed.placements[check] == reward
    assert output.seed.settings.big_poe_count == count

    path = text.archive_path(language)
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    native = dictionaries.decompress(path, (romfs / path).read_bytes())
    written = native
    # No hand-built big_poes/event_lines calls here: these are exactly the registered writers.
    for changes in output.extra_changes:
        if transform := changes.get(path):
            written = transform(written)
    before = msbt.read(sarc.read(native)[big_poes.MESSAGES]).messages
    after = msbt.read(sarc.read(written)[big_poes.MESSAGES]).messages
    (collector,) = [line for line in event_lines.load() if line.check == check]
    key = text.read_text_key(romfs, "Item_Boomerang", dictionaries)
    name = event_lines.raw_text(text.item_name(msbt.read(sarc.read(native)[text.POUCH_TEXT]), key))
    assert name.strip()
    assert collector.item != "Item_Boomerang"
    for label in big_poes._LABELS:
        expected = event_lines.raw_text(before[label]).replace("500", str(100 * count))
        if label == collector.label:
            for start, length in reversed(collector.marks[language].spans):
                expected = expected[:start] + name + expected[start + length :]
        assert event_lines.raw_text(after[label]) == expected, (language, count, label)
        assert after[label] != before[label], (language, count, label)


def test_all_message_writers_preserve_each_others_native_archive_edits(romfs):
    """One native archive and an independent union of every real producer's per-label edits."""
    language, count = "USen", 1
    path = text.archive_path(language)
    table = items.load()
    settings, world = prepare(
        load_spec(),
        Settings(
            shuffle=("Chest", "Gift", "Scrub"),
            dungeon_rewards=True,
            bridge="tokens",
            bridge_count=1,
            big_poe_count=count,
            trials_count=0,
        ),
    )
    placements = {
        "Market 10 Big Poes": "Boomerang",
        talon.CHECK: "Megaton Hammer",
        "Song from Malon": "Boomerang",
        "ZR Frogs Ocarina Game": "Megaton Hammer",
        "LW Gift from Saria": "Boomerang",
        "KF Midos Top Left Chest": "Light Arrows",
        "KF Midos Top Right Chest": "Progressive Hookshot",
        text.GATED_FAIRY_CHECKS[0]: "Boomerang",
        digging.CHECK: "Boomerang",
    }
    seed = Seed(world, 27030002, settings, placements, list(placements), [])
    moved = event_lines.moved_lines(event_lines.load(), placements, {}, table.actor)
    foreign = {"synthetic remote check": custom_items.Foreign("Synthetic Player", "Synthetic Item")}
    previews = {name: "Item_Boomerang" for name in gifts.SKULLTULA_HINTS}
    sales = dict.fromkeys(scrubs.SALES, "Boomerang")
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    own_key = text.read_text_key(romfs, "Item_Boomerang", dictionaries)
    steps = [
        ("M01", gifts.skulltula_hint_changes(romfs, previews)[path]),
        (
            "M02",
            custom_items.text_transform(
                language,
                nothing=True,
                foreign=foreign,
                actors=custom_items.foreign_actors(foreign),
                own_keys=(own_key,),
            ),
        ),
        ("story_gates", story_gates.changes(romfs)[path]),
        ("M03", text.dampe_refusal_changes(romfs)[path]),
        ("M04", talon.changes(romfs, placements)[path]),
        ("M05", big_poes.changes(romfs, count=count)[path]),
        ("merchant_prices", merchant_prices.granny_changes(romfs)[path]),
        ("M06", text.scrub_hint_changes(romfs, sales, table, dict.fromkeys(sales, 17))[path]),
        ("M07", text.static_hint_changes(romfs, seed, table)[path]),
        ("M08", text.giver_hint_changes(romfs, seed, table)[path]),
        ("M09", event_lines.changes(romfs, moved, big_poe_count=count)[path]),
        (
            "M10",
            text.hint_changes(
                romfs,
                {next(iter(stone_labels().values())): "Synthetic hint."},
                [language],
                without_mask=False,
            )[path],
        ),
        ("M11", text.sheik_hint_changes(romfs, ["Synthetic region"])[path]),
        ("M12", trials.changes(romfs, seed=seed.seed, count=0)[path]),
        ("M14", progressive_carriers.build(romfs).changes[path]),
        ("M13", key_text.changes(romfs, ["ForestTemple"])[path]),
        ("trade", trade_text.changes()[path]),
        ("M15", digging.changes(romfs, {digging.CHECK: DIGGING_REGISTRY_REWARD}, table)[path]),
        ("trade-child", trade_text.changes(family="child")[path]),
        ("trade-adult", trade_text.changes(family="adult")[path]),
        (
            "M16",
            pedestal_window.changes(
                romfs,
                {master_sword.PEDESTAL: "Boomerang"},
                table,
                prior_changes=({master_sword.DOOR: master_sword.pedestal_transform(table.actor("Boomerang"))},),
            )[path],
        ),
    ]
    native = dictionaries.decompress(path, (romfs / path).read_bytes())
    native_files = sarc.read(native)
    expected = {}
    owners = {}
    overlaps = set()
    written = native
    for owner, transform in steps:
        # Marked collector text has one explicit predecessor contract; all other edits are label-disjoint.
        reference = big_poes.messages(native, count) if owner == "M09" else native
        reference_files = sarc.read(reference)
        isolated_files = sarc.read(transform(reference))
        assert isolated_files.keys() == reference_files.keys(), owner
        edits = 0
        for member, content in isolated_files.items():
            if content == reference_files[member]:
                continue
            original = msbt.read(reference_files[member])
            isolated = msbt.read(content)
            assert original.messages.keys() <= isolated.messages.keys(), (owner, member)
            for label, parts in isolated.messages.items():
                if original.messages.get(label) == parts:
                    continue
                site = (member, label)
                if site in owners:
                    overlaps.add((owners[site], owner, member, label))
                owners[site] = owner
                expected[site] = parts
                edits += 1
        assert edits, f"{owner} did not exercise an edit"
        written = transform(written)
    assert overlaps == {("M05", "M09", big_poes.MESSAGES, "Talk_63")}
    actual = sarc.read(written)
    assert actual.keys() == native_files.keys()
    for member, original in native_files.items():
        edits = {label: parts for (file, label), parts in expected.items() if file == member}
        if not edits:
            assert actual[member] == original, member
            continue
        document = msbt.read(original)
        document.messages.update(edits)
        assert msbt.read(actual[member]) == document, member


@pytest.mark.parametrize("location", ["Market Bazaar Item 5", "Kak Bazaar Item 5"])
def test_bazaar_stock_release_preserves_shuffled_goods_in_both_native_packs(romfs, location):
    slot = next(slot for slot in shops.load() if slot.location == location)
    path = slot.pack
    sale = "Shop_ArrowBundle_01"
    shop = shops.changes(romfs, {location: sale}, prices={location: 17})[path]
    release = story_gates.changes(romfs)[path]
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    data = dictionaries.decompress(path, (romfs / path).read_bytes())
    shuffled = shop(data)
    native, prior, written = map(sarc.read, (data, shuffled, release(shuffled)))
    assert native.keys() == prior.keys() == written.keys(), path
    assert shops.actor_name(shops.resolve_member(written, slot.member)["GoodsList"][slot.index]["Actor"]) == sale
    removed = set()
    for member, original in native.items():
        if not member.startswith("Component/ShopParam/"):
            assert written[member] == prior[member] == original, (path, member)
            continue
        before, _ = snapshot(member, original)
        edited, _ = snapshot(member, prior[member])
        after, _ = snapshot(member, written[member])
        owners = {}
        preserve_edits(member, before, edited, {}, owners, "shops")
        preserve_edits(member, edited, after, {}, owners, "story_gates")
        flags = {
            site
            for site, (_, value) in before.items()
            if site[-2:] == ("Release", "SoldOutGameData") and value == story_gates.FIRE_COMPLETE
        }
        assert flags.isdisjoint(after), (path, member, flags & after.keys())
        if flags:
            removed.add(member)
    assert removed, path


@pytest.fixture(scope="module")
def trade_writers(romfs):
    built = trade.build(romfs, dict.fromkeys(trade.flags("both"), "Item_Boomerang"), mode="both")

    def compose(groups):
        def at(path):
            def transform(data):
                for changes in groups:
                    if path in changes:
                        data = changes[path](data)
                return data

            return transform

        return {path: at(path) for path in sorted({path for changes in groups for path in changes})}

    return built, compose(built.changes), compose(built.receipts)


@pytest.fixture(scope="module")
def native_census(romfs):
    return scan(romfs)


@pytest.fixture(scope="module")
def registry_writers(romfs, native_census, trade_writers):
    """Real producers, not placeholder rows; registered order is part of the composition contract."""
    song = songs.build(romfs, pickups=True)
    ocarinas = pickup_builder.build(romfs, ocarina_pickup.PICKUPS, with_static=False)
    world = pickup_builder.build(romfs, pickup_builder.items_for(("Freestanding",)), with_static=False)
    generated = tokens.generated_donors(romfs, [(song.changes, song.new_files)])
    census = native_census
    sources = [loc for loc in census if loc.kind == GOLD_SKULLTULA and loc.has_save_flag and loc.files]
    donor = songs.pickup_name(next(iter(getitem.SONG_MODELS)))
    token = tokens.build(
        romfs,
        dict.fromkeys((source.id for source in sources), donor),
        census,
        rewards={donor: "song"},
        generated=generated,
    )
    custom = custom_items.changes(
        romfs,
        nothing_locations=("synthetic Nothing chest",),
        foreign={"synthetic foreign chest": custom_items.Foreign("Synthetic Player", "Synthetic Item")},
    )
    jail = jail_keys.build(romfs, dict.fromkeys(HIDEOUT_SOURCES, "Rupees (20)"))
    floor = floor_keys.build(romfs, {floor_keys.WELL.location: "Rupees (20)"})
    models, _ = event_models.seed_changes(
        romfs,
        {
            "HF Ocarina of Time Item": "Obj_Heart_Piece",
            "LW Gift from Saria": next(iter(getitem.SONG_MODELS)),
        },
    )
    farewell, _ = saria_farewell.changes(romfs)
    _, master_display, _ = master_sword_get.build(romfs, master_display_plan())
    digging_changes = digging.changes(romfs, {digging.CHECK: DIGGING_REGISTRY_REWARD}, items.load())
    carrier = progressive_carriers.build(romfs)
    archives = {text.archive_path(language) for language in text.languages(romfs)}
    assert len(archives) == 16
    assert digging_changes.keys() == {
        DIGGING_FLOW,
        getitem.pack_path(digging.CARRIER),
        tokens.ACTOR_INFO,
        tokens.GAME_ACTOR_INFO,
        songs.ELINK,
        *archives,
    }
    return [
        ("large_get", pickup_builder.large_get_changes()),
        ("tokens", token.changes),
        ("custom", custom.changes),
        ("jail_keys", jail.changes),
        ("floor_keys", floor.changes),
        ("event_models", models),
        ("saria_farewell", farewell),
        ("master_sword_get", master_display),
        ("progressive_carriers", carrier.changes),
        ("digging", digging_changes),
        ("getitem", getitem.ocarina_changes(romfs)),
        ("songs", song.changes),
        ("ocarina_pickups", ocarinas.changes),
        ("world_pickups", world.changes),
        ("trade", trade_writers[1]),
    ]


@pytest.mark.parametrize("path", tokens.REGISTRIES)
def test_real_registry_writers_preserve_the_union_of_every_producers_rows(romfs, registry_writers, path):
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    native = dictionaries.decompress(path, (romfs / path).read_bytes())

    def rows(data):
        table = byml.read(data)
        ids = [row["__RowId"] for row in table]
        assert ids == sorted(set(ids), key=str.encode), path
        return {row["__RowId"]: row for row in table}

    original = rows(native)
    expected, owners = dict(original), {}
    written = native
    active = []
    for owner, changes in registry_writers:
        if path not in changes:
            continue
        isolated = rows(changes[path](native))
        assert original.keys() <= isolated.keys(), (owner, path)
        edited = {
            name: row for name, row in isolated.items() if name not in original or not byml.same(row, original[name])
        }
        assert edited, (owner, path)
        assert not edited.keys() & owners.keys(), (owner, path, edited.keys() & owners.keys())
        if owner == "digging":
            assert set(edited) == {CARRIER_ROW}, path
            carrier = expected_carrier_row(original, path, items.load().actor(DIGGING_REGISTRY_REWARD))
            assert byml.same(edited[CARRIER_ROW], carrier), (path, byml.difference(edited[CARRIER_ROW], carrier))
        owners.update(dict.fromkeys(edited, owner))
        expected.update(edited)
        active.append(owner)
        written = changes[path](written)
    wanted = {
        tokens.ACTOR_INFO: {
            "tokens",
            "custom",
            "jail_keys",
            "floor_keys",
            "event_models",
            "saria_farewell",
            "getitem",
            "songs",
            "ocarina_pickups",
            "world_pickups",
            "digging",
            "master_sword_get",
            "progressive_carriers",
            "trade",
        },
        tokens.GAME_ACTOR_INFO: {
            "tokens",
            "custom",
            "floor_keys",
            "event_models",
            "saria_farewell",
            "songs",
            "ocarina_pickups",
            "world_pickups",
            "digging",
            "master_sword_get",
            "progressive_carriers",
            "trade",
        },
        tokens.POUCH_ACTOR_INFO: {
            "large_get",
            "tokens",
            "custom",
            "jail_keys",
            "floor_keys",
            "songs",
            "ocarina_pickups",
            "world_pickups",
            "master_sword_get",
            "progressive_carriers",
        },
    }
    assert set(active) == wanted[path]
    assert byml.same(rows(written), expected), byml.difference(expected, rows(written))


def test_event_song_and_both_pickup_effect_users_survive_in_one_native_table(romfs, registry_writers):
    path = songs.ELINK
    # The registry witness needs a donor with a native colour variant; this effect witness needs a song.
    actors = items.load()
    song_reward = "Song of Time"
    digging_song = digging.changes(romfs, {digging.CHECK: song_reward}, actors)
    user = digging.song_user(actors.actor(song_reward))
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    native = dictionaries.decompress(path, (romfs / path).read_bytes())
    before = elink.decode(native)
    expected = users_snapshot(before, before.user_names())
    written, active = native, []
    for owner, changes in registry_writers:
        if owner == "digging":
            changes = digging_song
        if path not in changes:
            continue
        isolated = elink.decode(changes[path](native))
        added = set(isolated.user_names()) - set(before.user_names())
        assert added and not added & expected.keys(), owner
        if owner == "digging":
            assert added == {user}
            assert isolated.call_params(user, "Wait")["Bone"] == "Skl_Root"
        assert users_snapshot(isolated, before.user_names()) == users_snapshot(before, before.user_names())
        expected.update(users_snapshot(isolated, added))
        written = changes[path](written)
        active.append(owner)
    assert active == ["event_models", "digging", "songs", "ocarina_pickups", "world_pickups"]
    table = elink.decode(written)
    assert set(table.user_names()) == expected.keys()
    assert users_snapshot(table, table.user_names()) == expected


@pytest.fixture(scope="module")
def public_handoff(romfs, native_census):
    settings = Settings(
        shuffle=("Chest", "Gift"),
        songs="song",
        big_poe_count=1,
        starting_items=("Song of Storms",),
        event_item_models=False,
        fairy_prices="fixed",
        fairy_price=10,
    )
    spec = load_spec()
    spec = {
        **spec,
        "locations": {
            **spec["locations"],
            gifts.GRANNY_CHECK: {
                **spec["locations"][gifts.GRANNY_CHECK],
                "keep_vanilla": "Unrelated merchant preload is exercised separately by the native pair recipe",
            },
        },
    }
    spec, settings, gift_step = gifts.seed_setup(romfs, spec, settings)
    _, world = prepare(spec, settings, seed=27030001)
    chests = [name for name in shuffled_locations(world, settings) if world.locations[name].type == "Chest"]
    links = link(world, chests, definitions.load(), native_census)
    vanilla = remake_vanilla(world, links, items.load())
    fill_spec = restrict_event_openings(spec, world, links, chest_events.load())
    initial = generate(fill_spec, 27030001, settings, vanilla=vanilla)
    placements = {name: initial.placements[name] for name in initial.shuffled}
    assert {"Market 10 Big Poes", "Song from Windmill"} <= placements.keys()
    placements.update({"Market 10 Big Poes": "Boomerang", "Song from Windmill": "Song of Time"})
    placements.update(dict.fromkeys(fairy_catalog()["fountain"], "Heart Container"))
    output = make_seed(romfs, 27030001, settings, spec, extra_steps=(gift_step,), placements=placements)
    return (initial, links), output


def apply_returned(romfs, path, changes):
    data = (romfs / path).read_bytes()
    if path.endswith(".zs"):
        dictionaries = zsdic.Dictionaries.from_romfs(romfs)
        data = dictionaries.decompress(path, data)
    for step in changes:
        if transform := step.get(path):
            data = transform(data)
    return data


def test_public_fee_fairy_text_and_courage_wrapper_edits_survive_in_one_seed(romfs, public_handoff):
    """The returned public recipe keeps fee, once-only gift, presentation repair and scene cleanup together."""
    _, output = public_handoff
    assert output.seed.settings.fairy_prices == "fixed"
    assert_fee_operands(lambda path: apply_returned(romfs, path, output.extra_changes), 10)
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    shared_path = "Event/EventFlow/Dm_SY_GetInEvent.bfevfl.zs"
    native_shared = evfl.read(dictionaries.decompress(shared_path, (romfs / shared_path).read_bytes())).flowchart
    shared = evfl.read(apply_returned(romfs, shared_path, output.extra_changes)).flowchart
    for name, site in fairy_catalog()["fountain"].items():
        path = f"Event/EventFlow/{site['flow']}.bfevfl.zs"
        chart = evfl.read(apply_returned(romfs, path, output.extra_changes)).flowchart
        events = {event.name: event for event in chart.events}
        fork, talk, _ = gifts._FAIRY_EXPLANATIONS[site["flow"]]
        assert chart.events.index(events[talk]) not in reachable(chart, chart.entry_point("C16").main_event), name
        assert chart.events.index(events[talk]) not in events[fork].forks, name
        grant = events[gifts._FAIRY_GRANTS[site["flow"]]]
        assert grant.params["ActorName"] == "Obj_Heart_Container", name
        setter = chart.events[grant.next]
        assert setter.params["GameDataName"] == f"Clawshot.Gift.{site['flow']}.{grant.name}", name
        assert setter.params["Value"] is True, name
        if site["flow"] != "Dm_FairyFountain_Courage":
            continue
        seen = reachable(shared, shared.entry_point(grant.entry_point).main_event)
        operations = {
            shared.actors[event.actor].actions[event.action]
            for index in seen
            if isinstance(event := shared.events[index], evfl.ActionEvent)
        }
        assert not operations & {"EventTriggerReserveBornHeartGaugeDefence", "EventBornHeartGaugeDefence"}
        assert "EventTriggerSetDisplayHeartGauge" in operations
        for label in ("Event143", "Event80", "Event82", "Event240", "Event243"):
            old = next(event for event in native_shared.events if event.name == label)
            assert old == next(event for event in shared.events if event.name == label), label
            assert shared.events.index(old) in seen, label


def test_public_handoff_preserves_darunias_once_tail_and_the_started_storm_song(romfs, public_handoff):
    _, output = public_handoff
    chart = evfl.read(apply_returned(romfs, "Event/EventFlow/Dm_Goron_0030.bfevfl.zs", output.extra_changes)).flowchart
    events = {event.name: event for event in chart.events}
    grant = events["Event127"]
    assert isinstance(grant, evfl.SubFlowEvent)
    assert grant.flowchart == "GetPouchContent" and grant.entry_point.startswith("Clawshot_Bonus_"), grant
    assert chart.events[grant.next].name == "ClawshotDaruniaSourceOnce", chart.events[grant.next]
    assert chart.events[events["Event130"].next].name == "ClawshotDaruniaBeforeCavern", chart.events[
        events["Event130"].next
    ]
    windmill = evfl.read(
        apply_returned(romfs, "Event/EventFlow/Npc_Hylia_009_Adult.bfevfl.zs", output.extra_changes)
    ).flowchart
    names = {event.name: event for event in windmill.events}
    for name in ("Event9", "Event17", "Event31", "Event69"):
        assert names[name].params["GameDataName"] == "HavePlayedEvent.Dm_MelodyGet_Storm"
    assert output.seed.placements["Song from Windmill"] == "Song of Time"
    pouch_data = apply_returned(romfs, keys.flow_path(keys.POUCH), output.extra_changes)
    pouch = evfl.read(pouch_data).flowchart
    source = pouch.events[0]
    assert isinstance(source, evfl.ActionEvent)
    assert pouch.events[source.next].name.startswith("ClawshotOcarina_"), pouch.events[source.next]
    entry = pouch.entry_point("GetPouchContentByActorName")
    _, graph = snapshot(keys.flow_path(keys.POUCH), pouch_data)
    for event in pouch.events:
        if isinstance(event, (evfl.SubFlowEvent, evfl.SubFlowSwitchEvent)) and event.flowchart in ("", pouch.name):
            target = pouch.entry_point(event.entry_point).main_event
            graph[event.name].append(None if target == evfl.NONE else pouch.events[target].name)
    start = pouch.events[entry.main_event].name
    assert reaches(graph, start, source.name), ("Native item entry cannot reach its grant", start)
    without_bag = {name: [] if name.startswith(bags.PREFIX) else targets for name, targets in graph.items()}
    assert not reaches(without_bag, start, source.name), "A path to the grant bypasses the bag guard"


def assert_trade_farewell_writers(files, gift_changes, built):
    # The trade profile leaves Saria vanilla and gives Malon's Egg to trade, not gifts. Thus only
    # the castle flow overlaps trade and saria_farewell; the two farewell scenes must stay independent.
    scenes = {files["Dm_Kokiri_0150"], files["Dm_Kokiri_0155"]}
    castle = files["Goto_HyruleCastle"]
    trade_paths = {path for group in (*built.changes, *built.receipts) for path in group}
    trade_paths.update(file.path for file in built.files)
    trade_paths.update(built.new_files)
    assert castle in trade_paths and not scenes & trade_paths, ("trade farewell overlap", scenes & trade_paths)
    assert not (scenes | {castle}) & gift_changes.keys(), "revisit the trade profile's gifts/farewell witness"


@pytest.fixture(scope="module", params=["heart-scenes", "fairy-receipts", "trade"])
def flow_writers(request, romfs, public_handoff, trade_writers):
    """The native transform families, with forced branch witnesses and no extra fill."""
    (initial, links), _ = public_handoff
    table = items.load()
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)

    def read(path):
        return dictionaries.decompress(path, (romfs / path).read_bytes())

    versions = byml.read(read(FLOW_VERSIONS))["Versions"]
    files = flow_files(romfs, {str(key): str(value) for key, value in versions.items()})
    rules, native_gifts, defined = gifts.load(), scan_gifts(romfs), definitions.load()
    selected = gifts.seed_checks(initial.world, native_gifts, defined, rules, table)
    placements = dict.fromkeys(selected, "Boomerang")
    placements.pop("GC Darunias Joy", None)
    # Keep the adult native scale bonus alongside the shuffled child gift and any-size gate.
    placements.pop("LH Adult Fishing", None)
    heart = request.param == "heart-scenes"
    trading = request.param == "trade"
    trade_owned = trade.flags("both") if trading else {}
    placements[scene_gifts.MOAT] = "Piece of Heart" if heart else "Fairy Ocarina"
    if heart:
        placements["LW Gift from Saria"] = "Piece of Heart"
    else:
        placements.pop("LW Gift from Saria", None)
    placements.update(
        {
            "Song from Windmill": "Boomerang",
            "HC Malon Egg": "Boomerang",
            "HC Zeldas Letter": "Boomerang",
            "LW Ocarina Memory Game": "Megaton Hammer",
            "LH Child Fishing": "Boomerang",
            talon.CHECK: "Boomerang",
            master_sword.PEDESTAL: "Rupees (20)",
            gifts.GRANNY_CHECK: "Boomerang",
            digging.CHECK: DIGGING_GIFT_REWARD,
        }
    )
    reward_slots = rewards.catalog()["slots"]
    reward_items = [row["item"] for row in reward_slots.values()]
    reward_places = dict(zip(reward_slots, reward_items[1:] + reward_items[:1], strict=True))
    placements.update(reward_places)
    given = {
        name: table.actor(item)
        for name, item in placements.items()
        if name in rules and name not in reward_places and name != master_sword.PEDESTAL and name not in trade_owned
    }
    gift_changes = gifts.file_changes(gifts.plan(given, native_gifts, defined, rules), files)
    start = Settings(starting_items=("Song of Storms",))
    chosen = [
        *gamedata.load_always(),
        *gamedata.select(gamedata.load(), ["intro", "deku_tree", "kaepora", "saria"]),
        *start_items.initial_values(start),
    ]
    steps = [
        ("gamedata", gamedata.changes(chosen)),
        ("skull_kid", gifts.skull_kid_changes()),
        ("gifts", gift_changes),
        ("fishing", fishing.changes(enabled=True)),
        ("scrubs", scrubs.changes(dict.fromkeys(scrubs.SALES, table.actor("Mirror Shield")))),
        ("rewards", rewards.changes(romfs, reward_places)),
    ]
    custom = custom_items.changes(romfs, own_actors=("Item_Boomerang",))
    event_changes, _ = receive_event.changes(romfs)
    steps.extend(
        [
            ("custom_items", custom.changes),
            ("receive_event", event_changes),
            ("flags", {gamedata.GAME_DATA_LIST: gifts.game_data_transform([receive_event.FLAG])}),
            ("age", age.changes({}, free_time_travel=True)),
            ("door", door.changes({}, mode="open", dungeon_rewards=True)),
            ("story_gates", story_gates.changes(romfs)),
            ("richard", richard.changes()),
            ("fire_cells", fire_cells.changes()),
            ("start_items", start_items.changes(start)),
            ("equipment", equipment.changes()),
            ("king_zora", king_zora.changes()),
            ("rolling_goron", rolling_goron.changes()),
            ("master_sword", master_sword.changes(placements)),
            ("dampe_safety", dampe_safety.changes()),
            ("dampe_first_race", dampe_first_race.changes()),
            ("talon", talon.changes(romfs, placements)),
            ("scene_gifts", scene_gifts.changes(placements, table)),
            ("reward_bridge", reward_bridge.changes(mode="tokens", count=1)),
            ("big_poes", big_poes.changes(romfs, count=1)),
            ("scrub_hint", scrubs.offer_changes(tuple(scrubs.SALES))),
        ]
    )
    model_changes, _ = event_models.seed_changes(romfs, {name: table.actor(item) for name, item in placements.items()})
    farewell, _ = saria_farewell.changes(romfs)
    steps.extend(
        [
            ("event_models", model_changes),
            ("saria_farewell", farewell),
            ("mido_schedule", mido_schedule.changes(kept=True)),
        ]
    )
    if trading:
        assert_trade_farewell_writers(files, gift_changes, trade_writers[0])
        steps.append(("trade", trade_writers[1]))

    memoized = {}

    def cached_changes(changes):
        # Preparation reads the same immutable inputs several times; never reserialize them needlessly.
        key = id(changes)
        if key not in memoized:
            memoized[key] = {path: lru_cache(maxsize=1)(transform) for path, transform in changes.items()}
        return memoized[key]

    def prior():
        return tuple(cached_changes(changes) for _, changes in steps)

    steps.append(("pedestal_window", pedestal_window.changes(romfs, placements, table, prior_changes=prior())))
    handoff = scene_handoff.build(romfs, skip_saria_farewell=True, prior_changes=prior())
    steps.append(("scene_handoff", handoff.changes))
    if not trading:
        courtyard = zelda_courtyard.build(romfs, prior_changes=prior())
        steps.append(("zelda_courtyard", courtyard.changes))
    short_pull = first_pull.build(romfs, prior_changes=prior())
    steps.append(("first_pull", short_pull.changes))
    steps.append(("darunia", darunia.changes()))
    source_seed = Seed(initial.world, initial.seed, initial.settings, placements, list(placements), [])
    steps.append(("progressive_bonus", progressive_bonus.changes(romfs, source_seed, prior_changes=prior())))
    forced = replace(initial, placements={**initial.placements, tcg.FIRST_PRIZE: "Progressive Hookshot"})
    plan = make_plan(forced, links, table, chest_events.load())
    plan, changes = keys.changes(romfs, plan, prior_changes=prior())
    steps.append(("keys", changes))
    plan, changes = progressive.changes(romfs, plan, prior_changes=prior())
    steps.extend([("progressive", changes), ("bags", bags.changes(romfs))])
    if trading:
        steps.append(("trade", trade_writers[2]))
    steps.append(("ocarina_receipt", ocarina_pickup.receipt_changes(romfs)))
    steps.append(("progressive_pickup", progressive_pickup.changes(romfs, list(CHAINS), prior_changes=prior())))
    steps.append(("ocarina", ocarina.changes(romfs, prior_changes=prior())))
    steps.append(("digging", digging.changes(romfs, placements, table)))
    steps.append(("fortress", fortress.changes(romfs, mode="fast")))
    steps.append(("fairy_prices", fairy_prices.changes(Settings(fairy_prices="fixed", fairy_price=10))))
    steps.append(("lacs_guard", lacs_guard.changes(romfs)))
    steps.append(("richard_white_dog", richard_white_dog.changes()))
    steps.append(("deku_tree_story", deku_tree_story.changes(enabled=True)))
    selected = {change.key_event for change in plan.changes if change.item in progressive.CHAINS}
    registered = read(keys.SETTINGS)
    for _, step in steps:
        if transform := step.get(keys.SETTINGS):
            registered = transform(registered)
    source_entries = {
        (Path(row["FlowchartFileName"]).stem, row["EntryPointName"])
        for row in byml.read(registered)
        if row["__RowId"] in selected
    }
    model_changes, _ = progressive_models.changes(romfs, plan, prior_changes=prior())
    steps.append(("progressive_models", model_changes))
    return request.param, [(owner, cached_changes(changes)) for owner, changes in steps], selected, source_entries


def test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units(romfs, flow_writers):
    profile, flow_writers, selected, source_entries = flow_writers
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    paths = sorted(
        {
            path
            for _, changes in flow_writers
            for path in changes
            if path.endswith(".bfevfl.zs") or path in (gamedata.GAME_DATA_LIST, keys.SETTINGS, keys.ANALYZED)
        }
    )
    if profile == "trade":
        granny = "Event/EventFlow/Npc_Hylia_053_Adult.bfevfl.zs"
        granny_users = {owner for owner, changes in flow_writers if granny in changes}
        assert {"gifts", "trade"} <= granny_users, ("Missing Granny per-file writer", granny_users)
    seen = set()
    for path in paths:
        users = [(owner, changes[path]) for owner, changes in flow_writers if path in changes]
        if len(users) < 2:
            continue
        data = dictionaries.decompress(path, (romfs / path).read_bytes())
        native_data = data
        owners = {}
        active = []
        for owner, transform in users:
            before, _ = snapshot(path, data)
            previous = data
            data = transform(data)
            after, graph = snapshot(path, data)
            if owner == "progressive_models" and path in (keys.SETTINGS, keys.ANALYZED):
                # Only selected source registrations are rebound to the copied receipt.
                # Protect every other prior row and every non-routing field as before.
                old_rows = {row["__RowId"]: row for row in byml.read(previous)}
                new_rows = {row["__RowId"]: row for row in byml.read(data)}
                routing = {"EntryPointName"} if path == keys.SETTINGS else {"SubFlowList", "ChildEventList"}
                assert old_rows.keys() <= new_rows.keys()
                for name, row in old_rows.items():
                    replacement = new_rows[name]
                    if name not in selected:
                        assert byml.same(row, replacement), (path, name)
                    else:
                        assert byml.same(
                            {key: value for key, value in row.items() if key not in routing},
                            {key: value for key, value in replacement.items() if key not in routing},
                        ), (path, name)
                owners = {
                    key: writer
                    for key, writer in owners.items()
                    if not (key[0] in selected and len(key) > 1 and key[1] in routing)
                }
            if owner == "progressive_models" and path.endswith(".bfevfl.zs"):
                old, new = evfl.read(previous).flowchart, evfl.read(data).flowchart
                old_entries = {entry.name: entry for entry in old.entry_points}
                removed = old_entries.keys() - {entry.name for entry in new.entry_points}
                assert {(old.name, name) for name in removed} <= source_entries, (path, removed)
                exclusive = set().union(*(keys._reachable(old, old_entries[name].main_event) for name in removed))
                for name, entry in old_entries.items():
                    if name not in removed:
                        exclusive.difference_update(keys._reachable(old, entry.main_event))
                old_events = {event.name for event in old.events}
                removed_events = old_events - {event.name for event in new.events}
                assert removed_events <= {old.events[index].name for index in exclusive}, (path, removed_events)
                owners = {
                    key: writer
                    for key, writer in owners.items()
                    if not (
                        len(key) > 2
                        and key[0] == "flowchart"
                        and (
                            (key[1] == "entries" and key[2] in removed)
                            or (key[1] == "events" and key[2] in removed_events)
                        )
                    )
                }
            preserve_edits(path, before, after, graph, owners, owner)
            if before != after:
                active.append(owner)
            elif owner == "start_items":
                independent, _ = snapshot(path, transform(native_data))
                original, _ = snapshot(path, native_data)
                assert independent != original
                active.append(owner)
        seen.update(tuple(sorted(pair)) for pair in combinations(active, 2))
        if path == fishing.FLOW:
            assert {"fishing", "gifts", "progressive_bonus"} <= set(active), (profile, active)
            chart = evfl.read(data).flowchart
            events = {event.name: event for event in chart.events}
            assert events["Event573"].params["ReveiveItem"] == "Item_Boomerang"
            assert events["Event579"].flowchart == keys.POUCH
            assert events["Event579"].entry_point == "Clawshot_Bonus_MiniGame_Fishing_Event579"
            for age_name, grant in (("Child", "Event573"), ("Adult", "Event579")):
                selector = events[fishing.PREFIX + age_name]
                assert chart.events[dict(selector.cases)[1]] == events[grant]
        if profile == "trade" and path == "Event/EventFlow/Npc_Hylia_053_Adult.bfevfl.zs":
            assert active == ["gifts", "trade"], ("Granny needs both actual writers in this file", active)
            chart = evfl.read(data).flowchart
            events = {event.name: event for event in chart.events}
            assert events["Event12"].params["ActorName"] == "Item_Boomerang"
            assert events["Event167"].params["ReveiveItem"] == "Item_Boomerang"
            assert events["Event54"].params["Actor"] == "Item_OddMushroom"
            assert events["Event54"].params["Num"] == -1
            sale_start = chart.events[chart.entry_point("Buy_BluePotion").main_event].name
            assert reaches(graph, sale_start, "Event12"), "Granny's independent sale grant became unreachable"
            check = trade_handins.load()[0]["Kak Granny Trade Odd Mushroom"]
            completions = [
                event.name
                for event in chart.events
                if isinstance(event, evfl.ActionEvent)
                and chart.actors[event.actor].name == "GameDataActor"
                and chart.actors[event.actor].actions[event.action] == "EventTriggerSetGameDataBool"
                and (event.params or {}).get("GameDataName") == check.flag
                and event.params.get("Value") is True
            ]
            assert len(completions) == 1
            # The snapshot's preservation graph omits joins; the transaction resumes after brewing's fork.
            order_graph = ChainMap(
                {
                    event.name: [*graph[event.name], chart.events[event.join].name]
                    for event in chart.events
                    if isinstance(event, evfl.ForkEvent) and event.join != evfl.NONE
                },
                graph,
            )
            for choice in check.choices:
                accepted = chart.events[dict(events[choice].cases)[0]].name
                assert_handin_order(order_graph, accepted, check.grant, check.take, completions[0])
        if path == gamedata.GAME_DATA_LIST:
            native, written = byml.read(native_data), byml.read(data)
            saved = len(written["Data"]["Bool"]) - len(native["Data"]["Bool"]) - 1
            fingerprint = byml.U32(key(richard.READY))
            ready = [row for row in written["Data"]["Bool"] if row["Hash"] == fingerprint]
            assert byml.same(
                ready,
                [
                    {
                        "DefaultValue": True,
                        "Hash": fingerprint,
                        "ResetTypeValue": byml.I32(0),
                        "SaveFileIndex": byml.I32(-1),
                    }
                ],
            )
            assert saved > 1, "gift flags and the separate receive flag must both be active"
            for field in ("SaveDataOffsetPos", "SaveDataSize"):
                assert written["MetaData"][field][0] == native["MetaData"][field][0] + 8 * saved
            for field in ("AllDataSaveOffset", "AllDataSaveSize"):
                assert written["MetaData"][field] == native["MetaData"][field] + 8 * (saved + 1)
        if path == DIGGING_FLOW:
            assert active == ["gifts", "digging"]
            chart = evfl.read(data).flowchart
            events = {event.name: event for event in chart.events}
            grant = events["Event628"]
            fork = events["Event449"]
            guard = chart.events[fork.forks[0]]
            saved = chart.events[grant.next]
            assert grant.params["ActorName"] == items.load().actor(DIGGING_GIFT_REWARD)
            assert guard.params["GameDataName"] == saved.params["GameDataName"] == digging.FLAG
            assert dict(guard.cases) == {0: evfl.NONE, 1: chart.events.index(grant)}
            assert saved.params["Value"] is True
            assert chart.events[events["Event93"].next].name == digging.ADDED
            retry = chart.events.index(events[digging.RETRY])
            assert all(dict(events["Event155"].cases)[result] == retry for result in (6, 7))
            line = chart.events[events["Event144"].next]
            assert line.name == digging.INSTRUCTION_EVENT
            assert line.params["MessageId"] == f"EventFlowMsg/{digging.FLOW}:{digging.INSTRUCTION_LABEL}"
            assert chart.events[line.next].name == "Event387"
    required = {
        tuple(sorted(pair))
        for path, writers in FILES.items()
        if path.startswith("Event/EventFlow/") or path in (gamedata.GAME_DATA_LIST, keys.SETTINGS, keys.ANALYZED)
        for pair in combinations(writers, 2)
        if (path, tuple(sorted(pair))) not in EXCLUSIVE_FILE_PAIRS
    }
    required -= {tuple(sorted(pair)) for pair in (("gifts", "darunia"), ("event_models", "darunia"))}
    required -= set(FLOW_PROFILE_OTHER_WITNESSES[profile])
    assert required <= seen, ("unexercised writer pairs", sorted(required - seen), "observed", sorted(seen))


def test_legacy_darunia_gift_and_prop_keep_the_source_once_guards(romfs):
    """The legacy-world gift API can move the source; copy-only public worlds keep it native."""
    path = "Event/EventFlow/Dm_Goron_0030.bfevfl.zs"
    changed = gifts.plan({"GC Darunias Joy": "Item_Boomerang"}, scan_gifts(romfs), definitions.load(), gifts.load())
    models, _ = event_models.seed_changes(romfs, {"GC Darunias Joy": "Item_Boomerang"})
    data = apply_returned(
        romfs, path, (gifts.file_changes(changed, {"Dm_Goron_0030": path}), models, darunia.changes())
    )
    chart = evfl.read(data).flowchart
    events = {event.name: event for event in chart.events}
    assert events["Event127"].params["ActorName"] == "Item_Boomerang"
    assert chart.events[events["Event127"].next].name == "ClawshotDaruniaSourceOnce"
    assert chart.events[events["Event130"].next].name == "ClawshotDaruniaBeforeCavern"
    assert any(actor.name.startswith("Dm_Item_Clawshot_") for actor in chart.actors)


def test_banc_writers_preserve_every_other_actors_native_edit(romfs, native_census, registry_writers, trade_writers):
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    cache = {}

    def tree(path):
        if path not in cache:
            cache[path] = byml.read(dictionaries.decompress(path, (romfs / path).read_bytes()))
        return cache[path]

    defined = {definition.id: definition for definition in definitions.load() if isinstance(definition.id, int)}
    spec = freestanding.restrict_spec(load_spec(), list(defined.values()))
    settings, world = prepare(
        spec,
        Settings(
            shuffle=("Chest", "Gift", "BossHeart", "Freestanding", "Rupee", "Token"), dungeon_items="all_anywhere"
        ),
    )
    selected = set(shuffled_locations(world, settings))
    sources = [
        location
        for location in native_census
        if location.id in defined
        and (defined[location.id].oot_randomizer_name or defined[location.id].name) in selected
    ]
    events = chest_events.load()
    changes = []
    for source in sources:
        if source.kind != CHEST:
            continue
        new = "Obj_Rupee_Blue" if source.vanilla_item == "Obj_Rupee_Red" else "Obj_Rupee_Red"
        event = events[source.event] if source.event else None
        changes.append(
            ChestChange(
                defined[source.id].oot_randomizer_name or defined[source.id].name,
                source.id,
                defined[source.id].name,
                source.files,
                source.actor,
                "Rupees (20)" if new == "Obj_Rupee_Red" else "Rupees (5)",
                source.vanilla_item,
                new,
                event,
            )
        )
    prize = next(source for source in sources if source.id == tcg.FIRST_HASH)
    changes.append(
        ChestChange(
            tcg.FIRST_PRIZE,
            prize.id,
            tcg.FIRST_PRIZE,
            prize.files,
            prize.actor,
            "Rupees (20)",
            prize.vanilla_item,
            "Obj_Rupee_Red",
            None,
            kept_event=events[tcg.EVENT],
        )
    )
    plan = Plan(changes, [], [])

    def chest_transform(path):
        def transform(data):
            document = byml.load(data)
            patch_tree(document.root, path, plan)
            return byml.dump(document)

        return transform

    chests = {path: chest_transform(path) for path in plan.files()}
    floor_pickup = drops.TABLE.palette(freestanding.SHUFFLE)["Rupees (20)"]
    boss_pickup = drops.TABLE.palette(drops.SHUFFLE)["Rupees (20)"]
    hearts = {
        source.id: floor_pickup
        for source in sources
        if source.kind == FREESTANDING and source.has_save_flag and source.actor in freestanding.HEART_PIECES
    }
    bosses = {source.id: boss_pickup for source in sources if source.kind == HEART_CONTAINER}
    rupee_sources = [source for source in sources if source.kind == RUPEE]
    banc = {path: tree(path) for source in rupee_sources for path in source.files}
    qualified = [rupees.qualify(source, banc, tree(gamedata.GAME_DATA_LIST)) for source in rupee_sources]
    rupee_changes = rupees.changes(
        {
            source.id: "Obj_Rupee_Blue" if source.actor == "Obj_Rupee_Red" else "Obj_Rupee_Red"
            for source in rupee_sources
        },
        qualified,
    )
    sales = {
        slot.location: "Shop_Armor_Goron" if slot.vanilla_item == "Shop_Heart" else "Shop_Heart"
        for slot in shops.load()
    }
    swapped = next(number for number in range(64) if dict(entrance_policy.connections(number))["forest"] == "fire")
    _, swapped_world = prepare(load_spec(), Settings(dungeon_entrances="paired"), seed=swapped)
    registry = dict(registry_writers)
    steps = [
        ("chests", chests),
        ("shops", shops.changes(romfs, sales)),
        ("freestanding", freestanding.changes(hearts, native_census)),
        ("drops", drops.changes(bosses, native_census)),
        ("rupees", rupee_changes),
        ("longshot_vines", longshot_vines.changes()),
        ("entrances", entrances.changes(romfs, swapped_world)),
        ("tokens", registry["tokens"]),
        ("floor_keys", registry["floor_keys"]),
        ("door", door.changes({}, mode="open")),
        ("market_bridge", market_bridge.changes()),
        ("talon", talon.changes(romfs, {talon.CHECK: "Boomerang"})),
        ("saria_farewell", registry["saria_farewell"]),
        ("trade", trade_writers[1]),
    ]
    seen = set()
    for path in sorted({path for _, step in steps for path in step if path.startswith("Banc/")}):
        writers = [(owner, step[path]) for owner, step in steps if path in step]
        if len(writers) < 2:
            continue
        data = dictionaries.decompress(path, (romfs / path).read_bytes())
        owners = {}
        active = []
        for owner, transform in writers:
            before, _ = snapshot(path, data)
            data = transform(data)
            after, _ = snapshot(path, data)
            assert before != after, (owner, path, "no actual edit")
            preserve_edits(path, before, after, {}, owners, owner)
            active.append(owner)
        seen.update(tuple(sorted(pair)) for pair in combinations(active, 2))
    required = {
        tuple(sorted(pair))
        for path, writers in FILES.items()
        if path.startswith("Banc/")
        for pair in combinations(writers, 2)
    }
    assert required <= seen, ("unexercised Banc writer pairs", sorted(required - seen), "observed", sorted(seen))


def test_public_seed_preserves_other_game_data_writers_when_fire_cells_are_added(romfs, public_handoff):
    _, output = public_handoff
    repair_paths = {gamedata.GAME_DATA_LIST, *(cell.path for cell in fire_cells.CELLS)}
    repair = [step for step in output.extra_changes if set(step) == repair_paths]
    assert len(repair) == 1
    path = gamedata.GAME_DATA_LIST
    before = byml.read(apply_returned(romfs, path, [step for step in output.extra_changes if step is not repair[0]]))
    after = byml.read(apply_returned(romfs, path, output.extra_changes))
    added = {key(cell.expression) for cell in fire_cells.CELLS}
    assert len([row for row in after["Data"]["BoolExp"] if row["Hash"] in added]) == 9
    after["Data"]["BoolExp"] = [row for row in after["Data"]["BoolExp"] if row["Hash"] not in added]
    assert byml.same(before, after), byml.difference(before, after)
    # The complete returned recipe, not a rebuilt factory list, must actually patch each native query.
    for cell in fire_cells.CELLS:
        from test_fire_cells import assert_only_query_changed

        native = (romfs / cell.path).read_bytes()
        assert_only_query_changed(native, apply_returned(romfs, cell.path, output.extra_changes), cell)
