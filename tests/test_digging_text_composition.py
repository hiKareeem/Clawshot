"""All Mals writers on invented archives, with the same composition oracle as the dump test."""

from itertools import takewhile

import pytest
import test_trade_text as trade_fixture
from test_big_poe_lines import source_archive
from test_hint_dungeon_names import shown
from test_key_text import write_romfs
from test_pedestal_window import authored_sources
from test_progressive_carriers import DONOR_PACK, _archive, _pack, _registry_rows, _store
from writer_pair_registry import FILES

from clawshot.census.gifts import FLOW_DIR, FLOW_SUFFIX, FLOW_VERSIONS
from clawshot.census.hints import GOSSIP_MESSAGES
from clawshot.formats import byml, evfl, msbt, rstb, sarc, zsdic
from clawshot.generate import Seed, Settings, prepare
from clawshot.generate.hints import Hint
from clawshot.patch import (
    big_poes,
    custom_items,
    digging,
    event_lines,
    gifts,
    hint_step,
    items,
    key_text,
    keys,
    master_sword,
    merchant_prices,
    pedestal_window,
    progressive_carriers,
    scrubs,
    story_gates,
    talon,
    text,
    trade_text,
    trials,
)
from clawshot.patch.plan import Plan
from clawshot.patch.write import write
from clawshot.world.load import load_spec

LANGUAGES = (
    "CNzh",
    "EUde",
    "EUen",
    "EUes",
    "EUfr",
    "EUit",
    "EUnl",
    "EUpl",
    "EUru",
    "JPja",
    "KRko",
    "TWzh",
    "USen",
    "USes",
    "USfr",
    "USpt",
)
DIRECTIONS = "Go to the Royal Tomb, face out, and dig just past the middle grave in the first row of seven."
KEY = "Small Key (Forest Temple)"
KEY_HINT = f"They say Mido's house — middle right holds the {KEY}."
POE_CHECK = "Market 10 Big Poes"
POE_SITE = (big_poes.MESSAGES, "Talk_63")
DAMPE_SITE = (digging.MESSAGES, "Talk_26")
GRANNY = "EventFlowMsg/Npc_Hylia_053_Adult.msbt"
WISDOM_CHECK = "DMC Great Fairy Reward"
WISDOM_SITE = ("EventFlowMsg/Dm_FairyFountain_Wisdom.msbt", "Dm_FairyFountain_Wisdom_0002_01")


def composition_seed(stone, label):
    settings, world = prepare(
        load_spec(),
        Settings(
            shuffle=("Chest", "Gift", "Scrub"),
            hints="mask",
            dungeon_items="all_anywhere",
            dungeon_rewards=True,
            bridge="tokens",
            bridge_count=1,
            big_poe_count=1,
            trials_count=0,
        ),
    )
    key_location = "KF Midos Bottom Left Chest"
    placements = {
        POE_CHECK: "Boomerang",
        talon.CHECK: "Megaton Hammer",
        "Song from Malon": "Boomerang",
        "ZR Frogs Ocarina Game": "Megaton Hammer",
        "LW Gift from Saria": "Boomerang",
        "KF Midos Top Left Chest": "Light Arrows",
        "KF Midos Top Right Chest": "Progressive Hookshot",
        key_location: KEY,
        WISDOM_CHECK: "Boomerang",
        digging.CHECK: "Megaton Hammer",
    }
    hints = (Hint(stone, label, "random", "Kokiri Forest", key_location, KEY),)
    return Seed(world, 27030002, settings, placements, list(placements), [], hints)


def message_writers(romfs, seed, table, marks, digging_changes):
    """Build each real writer once, outside the per-archive composition loop."""
    count = seed.settings.big_poe_count
    vanilla = {name: seed.world.locations[name].vanilla for name in seed.shuffled}
    moved = event_lines.moved_lines(marks, seed.placements, vanilla, table.actor)
    previews = dict.fromkeys(gifts.SKULLTULA_HINTS, table.actor("Boomerang"))
    sales = dict.fromkeys(scrubs.SALES, "Boomerang")
    writers = {
        "gifts": gifts.skulltula_hint_changes(romfs, previews),
        "custom_items": custom_items.changes(
            romfs,
            nothing_locations=("Synthetic empty check",),
            foreign={"Synthetic remote check": custom_items.Foreign("Synthetic Player", "Synthetic Item")},
            own_actors=(table.actor("Boomerang"),),
        ).changes,
        "story_gates": story_gates.changes(romfs),
        "dampe_refusal": text.dampe_refusal_changes(romfs),
        "talon": talon.changes(romfs, seed.placements),
        "big_poes": big_poes.changes(romfs, count=count),
        "merchant_prices": merchant_prices.granny_changes(romfs),
        "scrub_hint": text.scrub_hint_changes(romfs, sales, table, dict.fromkeys(sales, 17)),
        "static_hint": text.static_hint_changes(romfs, seed, table),
        "giver_hint": text.giver_hint_changes(romfs, seed, table),
        "event_lines": event_lines.changes(romfs, moved, big_poe_count=count),
        "trade": trade_text.changes(),
        "gossip_hint": hint_step(romfs, seed, table)[1],
        "sheik_hint": text.sheik_hint_changes(romfs, ["Synthetic region"]),
        "trials": trials.changes(romfs, seed=seed.seed, count=seed.settings.trials_count),
        "progressive_carriers": progressive_carriers.build(romfs).changes,
        "keys": key_text.changes(romfs, ["ForestTemple"]),
        "digging": digging_changes,
        "pedestal_window": pedestal_window.changes(
            romfs,
            {master_sword.PEDESTAL: "Boomerang"},
            table,
            prior_changes=({master_sword.DOOR: master_sword.pedestal_transform(table.actor("Boomerang"))},),
        ),
    }
    assert set(writers) == set(FILES["Mals/<language>.Product.110.sarc.zs"])
    return writers


def assert_composition(native, writers, language):
    """Compare the actual ordered composition with independent, per-label edits on the native input."""
    path = text.archive_path(language)
    native_files = sarc.read(native)
    baseline = {}
    owners = {}
    expected = {}
    overlaps = set()
    written = native
    counted = None
    for owner, changes in writers.items():
        if owner == "trade" and language not in ("USen", "EUen"):
            assert path not in changes, (language, owner)
            continue
        assert path in changes, (language, owner)
        transform = changes[path]
        # Only the marked Big Poe line requires a preceding edit: its validated fingerprint is for the new count.
        if owner == "event_lines":
            assert counted is not None, (language, "Big Poe count must precede its marked reward line")
            reference, reference_files = counted
        else:
            reference, reference_files = native, native_files
        isolated = transform(reference)
        isolated_files = sarc.read(isolated)
        if owner == "big_poes":
            counted = isolated, isolated_files
        assert isolated_files.keys() == reference_files.keys(), (language, owner)
        edits = 0
        for member, content in isolated_files.items():
            if content == reference_files[member]:
                continue
            if member not in baseline:
                baseline[member] = msbt.read(native_files[member])
            original = (
                msbt.read(reference_files[member])
                if reference_files[member] != native_files[member]
                else baseline[member]
            )
            changed = msbt.read(content)
            assert original.messages.keys() <= changed.messages.keys(), (language, owner, member)
            for label, parts in changed.messages.items():
                if original.messages.get(label) == parts:
                    continue
                site = (member, label)
                if site in owners:
                    overlap = (owners[site], owner, site)
                    assert overlap == ("big_poes", "event_lines", POE_SITE), (language, overlap)
                    overlaps.add(overlap)
                owners[site] = owner
                expected.setdefault(member, {})[label] = parts
                edits += 1
        assert edits, (language, owner, "no message edits")
        written = isolated if written is reference else transform(written)
    assert overlaps == {("big_poes", "event_lines", POE_SITE)}, (language, overlaps)
    actual = sarc.read(written)
    assert actual.keys() == native_files.keys(), language
    for member, original in native_files.items():
        if member not in expected:
            assert actual[member] == original, (language, member)
            continue
        document = baseline[member]
        document.messages.update(expected[member])
        assert msbt.read(actual[member]) == document, (language, member)
    granny = msbt.read(actual[GRANNY]).messages
    assert granny["Talk_101"] == msbt.read(native_files[GRANNY]).messages["Talk_101"], language
    assert granny["ClawshotFirstSale"] == [
        part.replace("100", "50").replace("１００", "５０") if isinstance(part, str) else part
        for part in granny["Talk_101"]
    ], language
    return native_files, actual


def assert_directions(before, after, language):
    native = msbt.read(before[digging.MESSAGES]).messages["Talk_33"]
    messages = msbt.read(after[digging.MESSAGES]).messages
    assert messages["Talk_33"] == native, language
    parts = messages[digging.INSTRUCTION_LABEL]
    assert shown(parts) == DIRECTIONS, language
    tags = list(takewhile(lambda part: not isinstance(part, str), native))
    style = [tag for tag in tags if not isinstance(tag, (msbt.Tag, msbt.TagEnd)) or (tag.group, tag.type) != (0, 0)]
    assert list(takewhile(lambda part: not isinstance(part, str), parts)) == style, language
    pages = [""]
    for part in parts:
        if part == text.PAGE_BREAK:
            pages.append("")
        elif isinstance(part, str):
            pages[-1] += part
    for page in pages:
        rows = page.split("\n")
        assert 1 <= len(rows) <= 2 and all(1 <= len(row) <= 40 for row in rows), (language, rows)


def synthetic_messages(language, table):
    poe_data, _ = source_archive(True)
    poe = msbt.read(sarc.read(poe_data)[big_poes.MESSAGES]).messages
    voice = msbt.Tag(3, 0, b"\x0f\x00\x00")
    return {
        big_poes.MESSAGES: poe,
        GRANNY: {"Talk_101": [voice, f"A refill costs 100 rupees ({language})."]},
        trade_fixture.FILE: {trade_fixture.LABEL: trade_fixture.original()},
        digging.MESSAGES: {
            "Talk_33": [voice, f"The tour starts now ({language})."],
            "Talk_26": [voice, "The tour prize is a crystal."],
        },
        WISDOM_SITE[0]: {WISDOM_SITE[1]: [voice, "I offer a silver charm."]},
        f"{text.REFUSAL_MESSAGE.split(':')[0]}.msbt": {text.DAMPE_DONOR: [voice, "Come in."]},
        talon.MESSAGES: dict.fromkeys(talon.LINES, [voice, "The farm has a prize."]),
        f"{scrubs.OFFER_FILE}.msbt": {"Enemy_Scrub_Business_Heart_01": [voice, "A sale."]},
        text.ALTAR_MESSAGES: {text.ALTAR_LABEL: ["The sign."]},
        text.GANONDORF_MESSAGES: {text.GANONDORF_LABEL: [voice, "An introduction."]},
        text.FAIRY_MESSAGES: dict.fromkeys(("Talk_00", "Talk_01", "Talk_02"), ["Try again."]),
        text.DIARY_MESSAGES: dict.fromkeys(text.DIARY_LABELS, ["Old diary clue."]),
        text.MALON_MESSAGES: dict.fromkeys(text.MALON_LABELS, [voice, "Old invitation."]),
        text.FROG_MESSAGES: {text.FROG_LABEL: ["Old frog prize."]},
        text.SHEIK_MESSAGES: dict.fromkeys(text.SHEIK_TOOL_LABELS, [voice, "Old directions."]),
        text.SHEIK_ARRIVAL_MESSAGES: dict.fromkeys(text.SHEIK_ARRIVAL_LABELS, [voice, "Old instructions."]),
        trials.MESSAGE_FILE: dict.fromkeys((trials.MESSAGE, trials.ZERO_MESSAGE), ["A barrier."]),
        GOSSIP_MESSAGES: {"SyntheticStone": [voice, "Old rumor."]},
        key_text.GET_TEXT: {"UnchangedGet": ["Old pickup message."], "GetMessage": [msbt.Tag(2, 23)]},
        key_text.LOCATION_TEXT: {"ForestTemple": ["Forest Temple"]},
        **{
            member: {"Shop_03": [voice, "Shop offer."]}
            for member in (story_gates.MESSAGE_FILE, *story_gates.STOCK_MESSAGE_FILES)
        },
        text.POUCH_TEXT: {
            **msbt.read(_archive(language)[text.POUCH_TEXT]).messages,
            key_text.KEY_NOUN: ["Tiny Key"],
            f"{table.actor('Boomerang')}_Name": [f"Returning Disc {language}"],
            f"{table.actor('Megaton Hammer')}_Name": [f"Silver Mallet {language}"],
        },
        "EventFlowMsg/Npc_SkullDad.msbt": {
            f"Talk_{i}": [voice, "The token prize."] for i in (23, 24, 25, 26, 27, 28, 201, 202)
        },
        **{
            f"EventFlowMsg/Npc_SkullChild_{i:03}.msbt": {
                "Talk_00": [voice, msbt.Tag(0, 0, b"\x01\x00\x03\x00x"), "A curse."],
                "Mask_05": [voice, "A private thought."],
            }
            for i in range(1, 6)
        },
        **{
            f"EventFlowMsg/{actor}.msbt": dict.fromkeys(
                (*labels, *(f"Talk_{i}" for i in range(15, 20))) if count == 10 else labels,
                [voice, "The house's old story."],
            )
            for count, (actor, labels) in gifts.SKULLTULA_CHILDREN.items()
        },
    }


@pytest.fixture(scope="module")
def text_fixture(tmp_path_factory, zsdic_pack):
    table = items.load()
    root = tmp_path_factory.mktemp("digging-text")
    archives = {}
    sites = {
        POE_SITE: (POE_CHECK, "Item_Bottle", "a bottle"),
        DAMPE_SITE: (digging.CHECK, "Obj_Heart_Piece", "a crystal"),
        WISDOM_SITE: (WISDOM_CHECK, "Item_FairyBless_MPDouble", "a silver charm"),
    }
    marks_by_site = {site: {} for site in sites}
    for language in LANGUAGES:
        messages = synthetic_messages(language, table)
        for (file, label), (_, _, old_name) in sites.items():
            parts = messages[file][label]
            start = event_lines.raw_text(parts).index(old_name)
            marks_by_site[file, label][language] = event_lines.Marks(
                event_lines.fingerprint(parts), ((start, len(old_name)),)
            )
        members = {
            file: msbt.write(msbt.Msbt({**document, "Untouched": ["Other conversation."]}, buckets=7))
            for file, document in messages.items()
        }
        archives[language] = sarc.write({**members, "Untouched.bin": b"unrelated bytes"})
    write_romfs(root, zsdic_pack, archives)
    dictionaries = zsdic.Dictionaries.from_pack(zsdic_pack)
    donor = custom_items.DONOR
    actors = (donor, *(table.actor(item) for item in ("Boomerang", "Megaton Hammer", KEY)))
    (root / "Pack" / "Actor").mkdir()
    _store(root, dictionaries, DONOR_PACK, sarc.write(_pack()))
    for path, rows in _registry_rows().items():
        _store(root, dictionaries, path, byml.write(rows))
    for actor in actors:
        path = text.ACTOR_PACK.format(actor=actor)
        params = byml.write({"Components": {"ActorNameRef": custom_items.ACTOR_NAME_REF.format(actor=actor)}})
        pack = sarc.write({custom_items.PARAM.format(actor=actor): params})
        (root / path).write_bytes(dictionaries.compress(path, pack))
    get_flow = custom_items.GET_FLOW
    (root / FLOW_DIR).mkdir(parents=True)
    version_data = byml.write({"Versions": {}})
    (root / FLOW_VERSIONS).write_bytes(dictionaries.compress(FLOW_VERSIONS, version_data))
    get_path = f"{FLOW_DIR}/{get_flow}{FLOW_SUFFIX}"
    chart = evfl.Flowchart(get_flow, [], [], [evfl.EntryPoint("Talk")])
    get_data = evfl.write(evfl.EventFlowFile(get_flow, flowchart=chart))
    (root / get_path).write_bytes(dictionaries.compress(get_path, get_data))
    for flow, document in authored_sources(master_sword.MASTER).items():
        if flow == "DoorOfTime":
            grant = pedestal_window._event(document.flowchart, "Event115")
            grant.params.update(IsSetMessageTargetActorName=True, IsEquipDIrect=True)
        path = keys.flow_path(flow)
        (root / path).write_bytes(dictionaries.compress(path, evfl.write(document)))
    marks = tuple(
        event_lines.Line(check, actor, *site, marks_by_site[site]) for site, (check, actor, _) in sites.items()
    )
    return root, archives, marks, table, composition_seed("Synthetic Stone", "SyntheticStone")


def test_digging_text_composes_with_every_message_writer_in_every_language(text_fixture, monkeypatch):
    monkeypatch.setattr(trade_text, "load", lambda: (trade_fixture.line(),))
    romfs, archives, marks, table, seed = text_fixture
    instructions = digging.instruction_changes(romfs)
    assert instructions.keys() == {text.archive_path(language) for language in LANGUAGES}
    writers = message_writers(romfs, seed, table, marks, instructions)
    for language in LANGUAGES:
        before, after = assert_composition(archives[language], writers, language)
        assert_directions(before, after, language)
        for (file, label), line in {
            POE_SITE: f"Earn 100 points for Returning Disc {language}.",
            DAMPE_SITE: f"The tour prize is Silver Mallet {language}.",
            WISDOM_SITE: f"I offer Returning Disc {language}.",
        }.items():
            assert shown(msbt.read(after[file]).messages[label]) == line, (language, file, label)


def test_common_writer_sizes_the_new_merchant_offer(text_fixture, tmp_path, zsdic_pack):
    _, archives, *_ = text_fixture
    romfs = write_romfs(tmp_path / "input", zsdic_pack, archives)
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    original = rstb.ResourceSizeTable()
    for language in LANGUAGES:
        original.set(text.archive_path(language), 1 << 20 if language == "USen" else 1)
    path = romfs / rstb.TABLE_PATH
    path.parent.mkdir(parents=True)
    path.write_bytes(dictionaries.compress(rstb.TABLE_PATH, rstb.write(original)))
    out = tmp_path / "output"
    write(Plan([], [], []), romfs, out, extra_changes=(merchant_prices.granny_changes(romfs),))

    def result(name):
        return dictionaries.decompress(name, (out / "romfs" / name).read_bytes())

    final = rstb.read(result(rstb.TABLE_PATH))
    for language in LANGUAGES:
        name = text.archive_path(language)
        data = result(name)
        assert final.get(name) == max(original.get(name), rstb.required_size(name, len(data)))
        messages = msbt.read(sarc.read(data)[GRANNY]).messages
        assert shown(messages["ClawshotFirstSale"]) == f"A refill costs 50 rupees ({language})."
        assert shown(messages["Talk_101"]) == f"A refill costs 100 rupees ({language})."


def test_digging_directions_keep_dungeon_qualified_hints(text_fixture):
    romfs, archives, _, table, seed = text_fixture
    names, hints = hint_step(romfs, seed, table)
    instructions = digging.instruction_changes(romfs)
    assert names[KEY] == KEY
    for language in LANGUAGES:
        path = text.archive_path(language)
        native = archives[language]
        after = sarc.read(instructions[path](hints[path](native)))
        assert_directions(sarc.read(native), after, language)
        assert shown(msbt.read(after[GOSSIP_MESSAGES]).messages[seed.hints[0].label]) == KEY_HINT, language
