"""Supported dump witnesses: native EVFL, shared grant writers and real English prize marks."""

from copy import deepcopy

import pytest

from clawshot.census.gifts import NPC_GIFT, Gift
from clawshot.formats import evfl, msbt, rstb, sarc, zsdic
from clawshot.generate import Settings
from clawshot.patch import event_lines, fishing, gifts, keys, make_seed, progressive_bonus, text
from clawshot.patch.plan import Plan
from clawshot.patch.write import write

pytestmark = pytest.mark.dump


def assert_only_ordinary_edge_changed(before, after):
    expected = deepcopy(before.flowchart.events)
    gate = next(event for event in expected if event.name == "Event226")
    gate.cases[1] = (1, len(expected))
    assert after.flowchart.events[: len(expected)] == expected
    assert len(after.flowchart.events) == len(expected) + 4
    assert after.flowchart.actors == before.flowchart.actors
    expected_document = deepcopy(before)
    expected_document.flowchart.events = expected + after.flowchart.events[len(expected) :]
    assert after == expected_document


def test_native_first_prize_writers_preserve_gifts_and_bonus_guard(romfs):
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    native = dictionaries.decompress(fishing.FLOW, (romfs / fishing.FLOW).read_bytes())
    original = evfl.read(native)
    assert_only_ordinary_edge_changed(original, evfl.read(fishing.patch(native)))
    grant = next(event for event in original.flowchart.events if event.name == "Event573")
    step = Gift(
        "MiniGame_Fishing/Event573",
        NPC_GIFT,
        "MiniGame_Fishing",
        fishing.FLOW,
        ("GiveReward",),
        grant.name,
        f"{grant.flowchart}:{grant.entry_point}",
        "ReveiveItem",
        grant.params["ReveiveItem"],
        "HyruleField",
    )
    change = gifts.GiftChange(gifts.load()["LH Child Fishing"], (step,), "Item_Boomerang")
    gifted = gifts.flow_transform("MiniGame_Fishing", (change,))(native)
    before = evfl.read(gifted)
    combined = evfl.read(fishing.patch(gifted))
    assert_only_ordinary_edge_changed(before, combined)
    pouch_path = keys.flow_path(keys.POUCH)
    pouch = evfl.read(dictionaries.decompress(pouch_path, (romfs / pouch_path).read_bytes()))
    progressive_bonus.guard_grants(combined.flowchart, pouch.flowchart, {"Event579": "Item_Scale_Gold"})
    written = evfl.read(evfl.write(combined))
    assert written == combined
    combined = written
    events = {event.name: event for event in combined.flowchart.events}
    child = events["Event573"]
    adult = events["Event579"]
    assert child.params["ReveiveItem"] == "Item_Boomerang"
    assert adult.flowchart == keys.POUCH
    assert adult.entry_point == "Clawshot_Bonus_MiniGame_Fishing_Event579"
    helper = pouch.flowchart.entry_point(adult.entry_point)
    assert helper.main_event != evfl.NONE
    give = next(event for event in pouch.flowchart.events if event.name == adult.entry_point + "_Give")
    assert give.params == {key: evfl.Argument(key) for key in adult.params}
    for name, grant_name in (("Child", "Event573"), ("Adult", "Event579")):
        selector = events[fishing.PREFIX + name]
        target = combined.flowchart.events[dict(selector.cases)[1]]
        assert target == events[grant_name]


def test_native_english_instructions_preserve_shuffled_names_and_all_other_locale_bytes(romfs):
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    lines = [
        line for line in event_lines.load() if line.file == fishing.MESSAGES and line.label in fishing.KEEPER_LINES
    ]
    assert {line.label for line in lines} == set(fishing.KEEPER_LINES)
    moved = {(line.file, line.label): [(line, "Item_Boomerang")] for line in lines}
    off = event_lines.changes(romfs, moved)
    enabled = event_lines.changes(romfs, moved, fishing_prize_any_size=True)
    assert enabled.keys() == off.keys()
    for path in sorted(enabled):
        language = path.split("/")[1].split(".")[0]
        native = dictionaries.decompress(path, (romfs / path).read_bytes())
        named = off[path](native)
        result = enabled[path](native)
        if language not in ("USen", "EUen"):
            assert result == named, language
            continue
        before, after = sarc.read(named), sarc.read(result)
        assert before.keys() == after.keys()
        assert {name: content for name, content in after.items() if name != fishing.MESSAGES} == {
            name: content for name, content in before.items() if name != fishing.MESSAGES
        }
        named_document = msbt.read(before[fishing.MESSAGES])
        document = msbt.read(after[fishing.MESSAGES])
        assert document.messages["Talk_152"] == named_document.messages["Talk_152"], language
        for label, (_, start, length, given) in fishing.INTRO_LINES.items():
            old = named_document.messages[label]
            parts = document.messages[label]
            raw = event_lines.raw_text(old)
            assert event_lines.raw_text(parts) == raw[:start] + given + raw[start + length :], (language, label)
            assert [part for part in parts if isinstance(part, msbt.Tag)] == [
                part for part in old if isinstance(part, msbt.Tag)
            ], (language, label)
            visible = event_lines.collapse(event_lines.raw_text(parts))[0]
            assert "Keep any fish caught with the normal lure for your first prize" in visible
            fee = 10 if label in ("Talk_01", "Talk_129") else 30
            assert f"{fee} rupees" in visible, (language, label)
            document.messages[label] = old
        for label, (_, start, prefix) in fishing.KEEPER_LINES.items():
            assert event_lines.raw_text(document.messages[label]) == (
                prefix + event_lines.raw_text(named_document.messages[label])[start:]
            ), (language, label)
            document.messages[label] = named_document.messages[label]
        assert msbt.write(document) == before[fishing.MESSAGES], language


def test_public_factory_runs_the_enabled_flow_and_english_instruction_edits(romfs):
    settings = Settings(
        areas=("KokiriForest",), goal="True", fishing_prize_any_size=True, fast_start=(), event_item_models=False
    )
    output = make_seed(romfs, 3202001, settings)
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    paths = (fishing.FLOW, text.archive_path("USen"), text.archive_path("EUen"))
    written = {path: dictionaries.decompress(path, (romfs / path).read_bytes()) for path in paths}
    for changes in output.extra_changes:
        for path in paths:
            if transform := changes.get(path):
                written[path] = transform(written[path])
    chart = evfl.read(written[fishing.FLOW]).flowchart
    events = {event.name: event for event in chart.events}
    assert chart.events[dict(events["Event226"].cases)[1]].name == fishing.PREFIX + "Lure"
    for path in paths[1:]:
        messages = msbt.read(sarc.read(written[path])[fishing.MESSAGES]).messages
        for label, (_, _, prefix) in fishing.KEEPER_LINES.items():
            assert event_lines.raw_text(messages[label]).startswith(prefix)
        for label in fishing.INTRO_LINES:
            assert (
                "Keep any fish caught with the normal lure for your first prize"
                in event_lines.collapse(event_lines.raw_text(messages[label]))[0]
            )


def test_native_common_writer_sizes_the_grown_flow_without_new_saved_flags(romfs, tmp_path):
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    original = (romfs / fishing.FLOW).read_bytes()
    written = write(Plan([], [], []), romfs, tmp_path, extra_changes=(fishing.changes(enabled=True),))
    paths = {file.path for file in written}
    assert fishing.FLOW in paths and paths <= {fishing.FLOW, rstb.TABLE_PATH}
    raw = dictionaries.decompress(fishing.FLOW, (tmp_path / "romfs" / fishing.FLOW).read_bytes())
    assert_only_ordinary_edge_changed(evfl.read(dictionaries.decompress(fishing.FLOW, original)), evfl.read(raw))
    table_path = tmp_path / "romfs" / rstb.TABLE_PATH
    if not table_path.is_file():
        table_path = romfs / rstb.TABLE_PATH
    table = rstb.read(dictionaries.decompress(rstb.TABLE_PATH, table_path.read_bytes()))
    assert table.get(fishing.FLOW) >= rstb.required_size(fishing.FLOW, len(raw))
    assert not (tmp_path / "romfs/GameData").exists()
    assert (romfs / fishing.FLOW).read_bytes() == original
