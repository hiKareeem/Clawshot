"""Invented keeper lines: name replacements and normal-lure wording share one fingerprinted edit."""

from dataclasses import replace

import pytest

from clawshot.formats import msbt, rstb, sarc, zsdic
from clawshot.patch import event_lines, fishing, text
from clawshot.patch.plan import PatchError, Plan
from clawshot.patch.write import write

LANGUAGES = ("USen", "EUen", "USfr", "JPja")


@pytest.fixture
def source(monkeypatch):
    labels, instructions, introductions, marks = {}, {}, {}, {}
    for label, check, prefix, prize in (
        ("Talk_153", "LH Child Fishing", "Invented child size condition: ", "invented child reward"),
        ("Talk_154", "LH Adult Fishing", "Invented adult size condition: ", "invented adult reward"),
    ):
        parts = [
            msbt.Tag(0, 1, b"\x07\x00"),
            prefix,
            msbt.Tag(0, 3, b"\x00\x00"),
            prize,
            msbt.Tag(0, 3, b"\xff\xff"),
            "!",
        ]
        labels[label] = parts
        expected = event_lines.fingerprint(parts)
        instructions[label] = (expected, len(prefix), fishing.KEEPER_LINES[label][2])
        marks[label] = event_lines.Line(
            check,
            "Invented",
            fishing.MESSAGES,
            label,
            {language: event_lines.Marks(expected, ((len(prefix), len(prize)),)) for language in LANGUAGES},
        )
    for label, (_, _, _, given) in fishing.INTRO_LINES.items():
        fee = 10 if label in ("Talk_01", "Talk_129") else 30
        obsolete = "An invented size requirement."
        parts = [
            msbt.Tag(0, 1, b"\x07\x00"),
            "An invented rental fee: ",
            msbt.Tag(0, 3, b"\x00\x00"),
            str(fee),
            msbt.Tag(0, 3, b"\xff\xff"),
            " rupees. ",
            msbt.Tag(0, 3, b"\x01\x00"),
            obsolete,
            msbt.Tag(0, 3, b"\xff\xff"),
            msbt.Tag(0, 1, b"\x02\x00"),
            "An invented ending.",
        ]
        labels[label] = parts
        introductions[label] = (
            event_lines.fingerprint(parts),
            event_lines.raw_text(parts).index(obsolete),
            len(obsolete),
            given,
        )
    labels["Talk_152"] = ["An invented repeat-prize rule.", msbt.Tag(0, 1, b"\x03\x00")]
    labels["Unrelated"] = ["An invented separate keeper reply.", msbt.Tag(0, 1, b"\x01\x00")]
    pouch = msbt.Msbt(
        {"NewReward_Name": ["An invented 50 cm reward"], "AdultReward_Name": ["Another invented reward"]}, buckets=3
    )
    archive = sarc.write(
        {
            fishing.MESSAGES: msbt.write(msbt.Msbt(labels, buckets=3)),
            text.POUCH_TEXT: msbt.write(pouch),
            "Unrelated.bin": b"Unrelated invented bytes",
        }
    )
    monkeypatch.setattr(fishing, "KEEPER_LINES", instructions)
    monkeypatch.setattr(fishing, "INTRO_LINES", introductions)
    return archive, labels, marks


@pytest.mark.parametrize("language", LANGUAGES)
@pytest.mark.parametrize("moved", [(), ("Talk_153",), ("Talk_154",), ("Talk_153", "Talk_154")])
def test_language_scope_and_partial_shuffle_preserve_native_or_shuffled_prize_and_controls(source, language, moved):
    archive, originals, marks = source
    swaps = {
        (fishing.MESSAGES, label): [(marks[label], "NewReward" if label == "Talk_153" else "AdultReward")]
        for label in moved
    }
    named = event_lines.archive_transform(language, swaps)(archive)
    enabled = event_lines.archive_transform(language, swaps, fishing_prize_any_size=True)(archive)
    assert event_lines.archive_transform(language, swaps, fishing_prize_any_size=False)(archive) == named
    if language not in ("USen", "EUen"):
        assert enabled == named
        return
    before, after = sarc.read(named), sarc.read(enabled)
    assert after.keys() == before.keys()
    assert {name: data for name, data in after.items() if name != fishing.MESSAGES} == {
        name: data for name, data in before.items() if name != fishing.MESSAGES
    }
    named_messages = msbt.read(before[fishing.MESSAGES]).messages
    messages = msbt.read(after[fishing.MESSAGES]).messages
    assert messages["Unrelated"] == originals["Unrelated"]
    assert messages["Talk_152"] == originals["Talk_152"]
    for label, (_, start, length, given) in fishing.INTRO_LINES.items():
        old = named_messages[label]
        raw = event_lines.raw_text(old)
        assert event_lines.raw_text(messages[label]) == raw[:start] + given + raw[start + length :]
        assert [part for part in messages[label] if isinstance(part, msbt.Tag)] == [
            part for part in old if isinstance(part, msbt.Tag)
        ]
    for label, (_, start, prefix) in fishing.KEEPER_LINES.items():
        old = named_messages[label]
        assert event_lines.raw_text(messages[label]) == prefix + event_lines.raw_text(old)[start:]
        assert [part for part in messages[label] if isinstance(part, msbt.Tag)] == [
            part for part in old if isinstance(part, msbt.Tag)
        ]
        if label in moved:
            assert ("An invented 50 cm reward" if label == "Talk_153" else "Another invented reward") in (
                event_lines.raw_text(messages[label])
            )


@pytest.mark.parametrize("label", [*fishing.KEEPER_LINES, *fishing.INTRO_LINES])
def test_changed_native_instruction_refuses_even_when_its_reward_is_not_shuffled(source, label):
    archive, _, _ = source
    files = sarc.read(archive)
    document = msbt.read(files[fishing.MESSAGES])
    document.messages[label][1] += "An unexpected game update."
    files[fishing.MESSAGES] = msbt.write(document)
    with pytest.raises(PatchError, match="native fingerprint"):
        event_lines.archive_transform("USen", {}, fishing_prize_any_size=True)(sarc.write(files))


@pytest.mark.parametrize("label", [*fishing.KEEPER_LINES, *fishing.INTRO_LINES])
def test_missing_instruction_refuses_only_for_enabled_english(source, label):
    archive, _, _ = source
    files = sarc.read(archive)
    document = msbt.read(files[fishing.MESSAGES])
    del document.messages[label]
    files[fishing.MESSAGES] = msbt.write(document)
    incomplete = sarc.write(files)
    for language in LANGUAGES:
        assert event_lines.archive_transform(language, {}, fishing_prize_any_size=False)(incomplete) == incomplete
        if language in ("USen", "EUen"):
            with pytest.raises(PatchError, match="native fingerprint"):
                event_lines.archive_transform(language, {}, fishing_prize_any_size=True)(incomplete)
        else:
            assert event_lines.archive_transform(language, {}, fishing_prize_any_size=True)(incomplete) == incomplete


def test_conflicting_reward_marks_cannot_overwrite_the_instructions(source):
    archive, _, marks = source
    line = marks["Talk_153"]

    line = replace(
        line, marks={language: event_lines.Marks(mark.fingerprint, ((0, 5),)) for language, mark in line.marks.items()}
    )
    with pytest.raises(PatchError, match="prize naming changed the instructions"):
        event_lines.archive_transform(
            "USen", {(fishing.MESSAGES, line.label): [(line, "NewReward")]}, fishing_prize_any_size=True
        )(archive)


def test_off_needs_no_dump_or_messages(tmp_path):
    assert event_lines.changes(tmp_path / "not-a-dump", {}, fishing_prize_any_size=False) == {}
    assert fishing.changes(enabled=False) == {}


def test_off_preserves_every_file_of_the_complete_common_writer_output(source, zsdic_pack, tmp_path):
    archive, _, _ = source
    root = tmp_path / "romfs"
    pack = root / zsdic.PACK_PATH
    pack.parent.mkdir(parents=True)
    pack.write_bytes(zsdic_pack)
    dictionaries = zsdic.Dictionaries.from_romfs(root)
    paths = (text.archive_path("USen"), text.archive_path("EUen"))
    originals = {}
    table = rstb.ResourceSizeTable()
    for path in paths:
        originals[path] = dictionaries.compress(path, archive)
        target = root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(originals[path])
        table.set(path, 1)
    original_table = dictionaries.compress(rstb.TABLE_PATH, rstb.write(table))
    target = root / rstb.TABLE_PATH
    target.parent.mkdir(parents=True)
    target.write_bytes(original_table)
    legacy = {
        path: text.edit_messages(
            {fishing.MESSAGES: {"Unrelated": ["A larger invented keeper reply, independent of the fishing option."]}}
        )
        for path in paths
    }
    old, off = tmp_path / "old", tmp_path / "off"
    write(Plan([], [], []), root, old, extra_changes=(legacy,))
    write(
        Plan([], [], []),
        root,
        off,
        extra_changes=(
            legacy,
            fishing.changes(enabled=False),
            event_lines.changes(root, {}, fishing_prize_any_size=False),
        ),
    )
    before = {path.relative_to(old).as_posix(): path.read_bytes() for path in old.rglob("*") if path.is_file()}
    after = {path.relative_to(off).as_posix(): path.read_bytes() for path in off.rglob("*") if path.is_file()}
    assert before == after
    assert {f"romfs/{path}" for path in (*paths, rstb.TABLE_PATH)} == set(after)
    assert all((root / path).read_bytes() == data for path, data in originals.items())
    assert (root / rstb.TABLE_PATH).read_bytes() == original_table
