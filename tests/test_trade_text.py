"""Authored message fixtures: no native message bodies or decoded game records."""

import json

import pytest

from clawshot.formats import msbt, sarc
from clawshot.patch import text, trade_no_spoil, trade_text
from clawshot.patch.plan import PatchError

FILE = "EventFlowMsg/SyntheticDelivery.msbt"
LABEL = "DeliveryNote"


def original():
    return [
        msbt.Tag(3, 0, b"voice"),
        "A reminder. ",
        msbt.Tag(0, 3, b"\x00\x00"),
        "the parcel",
        msbt.Tag(0, 3, b"\xff\xff"),
        " must arrive before the bell.\n",
        msbt.Tag(0, 4),
        "Keep this unrelated sentence.",
        msbt.TagEnd(2, 1),
    ]


def archive(parts=None):
    return sarc.write(
        {
            FILE: msbt.write(
                msbt.Msbt({LABEL: original() if parts is None else parts, "NativeOtherLine": ["Unrelated."]}, buckets=3)
            ),
            "EventFlowMsg/SyntheticRace.msbt": msbt.write(msbt.Msbt({"Race": ["Race instructions."]}, buckets=2)),
            "opaque.bin": b"untouched companion",
        }
    )


def line(*, edits=None, parts=None):
    return trade_text.Line(
        FILE,
        LABEL,
        trade_text.fingerprint(original() if parts is None else parts),
        edits
        if edits is not None
        else (trade_text.Edit(5, 0, len(" must arrive before the bell."), " will stay fresh until you deliver it."),),
    )


def test_deadline_clause_changes_without_losing_highlight_voice_page_or_dynamic_tags():
    source = archive()
    actual = sarc.read(trade_text.archive_transform((line(),))(source))
    before = sarc.read(source)
    expected = original()
    expected[5] = " will stay fresh until you deliver it.\n"
    messages = msbt.read(actual[FILE]).messages
    assert messages[LABEL] == expected
    assert messages["NativeOtherLine"] == msbt.read(before[FILE]).messages["NativeOtherLine"]
    assert actual["EventFlowMsg/SyntheticRace.msbt"] == before["EventFlowMsg/SyntheticRace.msbt"]
    assert actual["opaque.bin"] == before["opaque.bin"]


def test_several_unicode_spans_use_original_offsets_even_if_given_out_of_order():
    parts = ["α beta urgent gamma"]
    edits = (
        trade_text.Edit(0, 2, 4, "envelope"),
        trade_text.Edit(0, 7, 6, "at your pace"),
    )
    changed = trade_text.archive_transform((line(parts=parts, edits=edits),))(archive(parts))
    assert msbt.read(sarc.read(changed)[FILE]).messages[LABEL] == ["α envelope at your pace gamma"]


@pytest.mark.parametrize("change", ["text", "tag"])
def test_changed_native_message_or_control_tag_is_refused_before_replacement(change):
    parts = original()
    if change == "text":
        parts[7] = "An updated unrelated sentence."
    else:
        parts[0] = msbt.Tag(3, 0, b"new voice")
    with pytest.raises(PatchError, match="changed .*DeliveryNote, fingerprint"):
        trade_text.archive_transform((line(),))(archive(parts))


@pytest.mark.parametrize("missing", ["file", "label"])
def test_missing_message_surface_is_refused(missing):
    files = sarc.read(archive())
    if missing == "file":
        del files[FILE]
    else:
        files[FILE] = msbt.write(msbt.Msbt({"Other": ["Unrelated."]}, buckets=2))
    with pytest.raises(PatchError, match="missing"):
        trade_text.archive_transform((line(),))(sarc.write(files))


@pytest.mark.parametrize(
    "edits",
    [
        (trade_text.Edit(2, 0, 1, "not a tag"),),
        (trade_text.Edit(5, 0, 8, "a"), trade_text.Edit(5, 4, 8, "b")),
        (trade_text.Edit(5, 0, 1000, "outside"),),
    ],
)
def test_invalid_marks_cannot_corrupt_a_message_or_control_tag(edits):
    with pytest.raises(PatchError, match="mark targets a tag|invalid/overlapping span"):
        trade_text.archive_transform((line(edits=edits),))(archive())


@pytest.mark.parametrize("enabled", [False, True], ids=["native-off", "english-C"])
def test_only_approved_english_archives_change_and_disabled_bytes_stay_native(tmp_path, monkeypatch, enabled):
    mark = line()
    replacement = mark.edits[0]
    marks = tmp_path / "synthetic_marks.toml"
    marks.write_text(
        "[[line]]\n"
        f"file = {json.dumps(FILE)}\nlabel = {json.dumps(LABEL)}\n"
        f"fingerprint = {json.dumps(mark.fingerprint)}\n"
        f"replace = [{{at = [5, 0, {replacement.length}], with = {json.dumps(replacement.text)}}}]\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(trade_text, "MARKS", marks)
    changes = trade_text.changes() if enabled else trade_no_spoil.build(tmp_path / "missing-dump", enabled=False)
    source = archive()
    for language in (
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
    ):
        callback = changes.get(text.archive_path(language))
        output = callback(source) if callback else source
        if enabled and language in ("USen", "EUen"):
            parts = msbt.read(sarc.read(output)[FILE]).messages[LABEL]
            assert msbt.plain(parts) == (
                "A reminder. the parcel will stay fresh until you deliver it.\nKeep this unrelated sentence."
            )
            assert [p for p in parts if not isinstance(p, str)] == [p for p in original() if not isinstance(p, str)]
        else:
            assert output == source
