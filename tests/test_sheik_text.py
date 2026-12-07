"""Static Sheik directions cannot send players to the vanilla Hookshot in a shuffled seed."""

import pytest

from clawshot.formats import msbt, sarc
from clawshot.formats.msbt import Msbt, Tag
from clawshot.patch import text
from clawshot.patch.plan import PatchError


def archive(labels=("Talk_01", "Talk_03", "Talk_00"), arrival_labels=text.SHEIK_ARRIVAL_LABELS):
    def messages(names):
        return msbt.write(Msbt({label: [Tag(0, 2, b"P\0"), f"Synthetic {label}"] for label in names}, buckets=3))

    return sarc.write(
        {
            text.SHEIK_MESSAGES: messages(labels),
            text.SHEIK_ARRIVAL_MESSAGES: messages((*arrival_labels, "Unrelated")),
            "Other.bin": b"unrelated",
        }
    )


def apply(tmp_path, locations):
    (tmp_path / "Mals").mkdir()
    (tmp_path / text.archive_path("Synthetic")).touch()
    return text.sheik_hint_changes(tmp_path, locations)[text.archive_path("Synthetic")]


def test_both_directions_name_actual_location_and_preserve_other_messages(tmp_path):
    source = archive()
    patch = apply(tmp_path, ["Synthetic Hill Chest"])
    files = sarc.read(patch(source))
    messages = msbt.read(files[text.SHEIK_MESSAGES]).messages
    for label in text.SHEIK_TOOL_LABELS:
        assert "Synthetic Hill Chest" in msbt.plain(messages[label])
        assert "Hookshot" in msbt.plain(messages[label])
        assert Tag(0, 3, text.HIGHLIGHT) in messages[label]
        assert Tag(0, 3, text.RESET) in messages[label]
    assert messages["Talk_00"] == msbt.read(sarc.read(source)[text.SHEIK_MESSAGES]).messages["Talk_00"]
    assert files["Other.bin"] == b"unrelated"
    arrival = msbt.read(files[text.SHEIK_ARRIVAL_MESSAGES]).messages
    assert "Synthetic Hill Chest" in msbt.plain(arrival["Dm_TimeTemple_0055_0025"]).replace("\n", " ")
    for label in text.SHEIK_ARRIVAL_LABELS:
        assert "Kakariko" not in msbt.plain(arrival[label])
        assert all(len(row) <= 40 for part in arrival[label] if isinstance(part, str) for row in part.split("\n"))
    assert arrival["Unrelated"] == msbt.read(sarc.read(source)[text.SHEIK_ARRIVAL_MESSAGES]).messages["Unrelated"]


def test_no_hookshot_in_slice_omits_false_tool_directions(tmp_path):
    files = sarc.read(apply(tmp_path, [])(archive()))
    for label in text.SHEIK_TOOL_LABELS:
        line = msbt.plain(msbt.read(files[text.SHEIK_MESSAGES]).messages[label])
        assert "Hookshot" not in line
        assert "Kakariko" not in line
    for label in text.SHEIK_ARRIVAL_LABELS:
        line = msbt.plain(msbt.read(files[text.SHEIK_ARRIVAL_MESSAGES]).messages[label])
        assert "Hookshot" not in line
        assert "Kakariko" not in line


def test_multiple_real_sources_select_same_true_location_in_any_order(tmp_path):
    patch = apply(tmp_path, ["B chest", "A chest"])
    original = archive()
    forward = patch(original)
    reverse = text.sheik_hint_changes(tmp_path, ["A chest", "B chest"])[text.archive_path("Synthetic")](original)
    assert forward == reverse
    said = msbt.plain(msbt.read(sarc.read(forward)[text.SHEIK_MESSAGES]).messages["Talk_03"])
    assert any(location in said for location in ("A chest", "B chest"))


def test_missing_native_tool_line_refuses_instead_of_leaving_wrong_directions(tmp_path):
    with pytest.raises(PatchError):
        apply(tmp_path, ["Hill"])(archive(("Talk_01", "Talk_00")))


@pytest.mark.parametrize("missing", text.SHEIK_ARRIVAL_LABELS)
def test_missing_arrival_direction_refuses_instead_of_retaining_false_context(tmp_path, missing):
    with pytest.raises(PatchError, match=missing):
        apply(tmp_path, ["Hill"])(archive(arrival_labels=tuple(x for x in text.SHEIK_ARRIVAL_LABELS if x != missing)))


def test_arrival_discards_ruby_for_replaced_words_but_keeps_speaker_style(tmp_path):
    files = sarc.read(archive())
    messages = msbt.read(files[text.SHEIK_ARRIVAL_MESSAGES])
    label = "Dm_TimeTemple_0055_0027"
    voice = Tag(4, 0, b"synthetic voice")
    messages.messages[label] = [voice, Tag(0, 0, b"synthetic ruby"), "Synthetic old word"]
    files[text.SHEIK_ARRIVAL_MESSAGES] = msbt.write(messages)
    changed = sarc.read(apply(tmp_path, ["Hill"])(sarc.write(files)))
    parts = msbt.read(changed[text.SHEIK_ARRIVAL_MESSAGES]).messages[label]
    assert voice in parts
    assert not any(isinstance(part, Tag) and (part.group, part.type) == (0, 0) for part in parts)
    assert "new tool" in msbt.plain(parts)
