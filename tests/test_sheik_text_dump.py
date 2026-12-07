"""All native archives: repeat and first-arrival Sheik directions, with inverse checks and stone composition."""

import pytest

from clawshot.formats import msbt, sarc, zsdic
from clawshot.patch import text

pytestmark = pytest.mark.dump


def test_sheik_directions_in_every_language_preserve_all_other_messages(romfs):
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    location = "Synthetic Forest Reward Chest"
    transforms = text.sheik_hint_changes(romfs, [location])
    assert set(transforms) == {text.archive_path(language) for language in text.languages(romfs)}
    assert len(transforms) == 16
    for path, transform in transforms.items():
        data = dictionaries.decompress(path, (romfs / path).read_bytes())
        originals = sarc.read(data)
        stone = next(
            label
            for label in msbt.read(originals["EventFlowMsg/GossipStone.msbt"]).messages
            if label.startswith("GOSSIP_")
        )
        composed = text.stone_lines_transform({stone: "A separate synthetic rumor."})(data)
        before = sarc.read(composed)
        after = sarc.read(transform(composed))
        targets = {
            text.SHEIK_MESSAGES: text.SHEIK_TOOL_LABELS,
            text.SHEIK_ARRIVAL_MESSAGES: text.SHEIK_ARRIVAL_LABELS,
        }
        assert {file for file in before if before[file] != after[file]} == set(targets)
        for file, labels in targets.items():
            expected = msbt.read(before[file])
            changed = msbt.read(after[file])
            assert {label for label in expected.messages if expected.messages[label] != changed.messages[label]} == set(
                labels
            )
            clue_labels = text.SHEIK_TOOL_LABELS if file == text.SHEIK_MESSAGES else ("Dm_TimeTemple_0055_0025",)
            for label in labels:
                shown = msbt.plain(changed.messages[label])
                if label in clue_labels:
                    assert location in shown.replace("\n", " ")
                    assert "Hookshot" in shown
                    assert msbt.Tag(0, 3, text.HIGHLIGHT) in changed.messages[label]
                    assert msbt.Tag(0, 3, text.RESET) in changed.messages[label]
                assert "Kakariko" not in shown
                if file == text.SHEIK_ARRIVAL_MESSAGES:
                    assert not any(
                        isinstance(part, msbt.Tag) and (part.group, part.type) == (0, 0)
                        for part in changed.messages[label]
                    ), (path, label)
                    if label in ("Dm_TimeTemple_0055_0024", "Dm_TimeTemple_0055_0028"):
                        assert text.keep_style(changed.messages[label], []) == text._giver_style(
                            expected.messages[label]
                        )
                changed.messages[label] = expected.messages[label]
            assert changed == expected
            after[file] = before[file]
        assert after == before
