"""Every edited native message is asserted, then restored for whole-file/archive inverse checks."""

from dataclasses import replace

import pytest

from clawshot.formats import msbt, sarc, zsdic
from clawshot.generate import Seed, Settings, prepare
from clawshot.patch import event_lines, items, text
from clawshot.world.load import load_spec
from clawshot.world.search import Search

pytestmark = pytest.mark.dump


@pytest.fixture(scope="module")
def native_archives(romfs):
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    return {
        text.archive_path(language): dictionaries.decompress(
            text.archive_path(language), (romfs / text.archive_path(language)).read_bytes()
        )
        for language in text.languages(romfs)
    }


def seed_for(door="open", *, junk=False):
    settings, world = prepare(
        load_spec(), Settings(shuffle=("Chest", "Gift"), logic={"free_time_travel": True}, door_of_time=door)
    )
    placements = {
        "KF Kokiri Sword Chest": "Progressive Hookshot",
        "Song from Malon": "Rupees (20)" if junk else "Boomerang",
        "ZR Frogs Ocarina Game": "Rupees (50)" if junk else "Megaton Hammer",
    }
    # This partial text fixture cannot meet the full goal, but its clue still needs the real reachable spheres.
    spheres = Search(world).collect_spheres(placements)
    return Seed(world, 25050001, settings, placements, list(placements), spheres)


def visible(parts):
    return " ".join(part.replace("\n", " ") for part in parts if isinstance(part, str))


def pages(parts):
    out = [[]]
    for part in parts:
        if part == text.PAGE_BREAK:
            out.append([])
        elif isinstance(part, str):
            out[-1].append(part)
    return ["".join(page).split("\n") for page in out]


@pytest.mark.parametrize("door", ["open", "song_only"])
@pytest.mark.parametrize("junk", [False, True])
def test_selected_givers_are_truthful_bounded_and_inverse_native_in_every_language(romfs, native_archives, door, junk):
    seed = seed_for(door, junk=junk)
    table = items.load()
    names = text.item_names(romfs, seed.placements.values(), table)
    changes = text.giver_hint_changes(romfs, seed, table)
    assert set(changes) == set(native_archives)
    targets = {
        text.DIARY_MESSAGES: text.DIARY_LABELS,
        text.MALON_MESSAGES: text.MALON_LABELS,
        text.FROG_MESSAGES: (text.FROG_LABEL,),
        text.ALTAR_MESSAGES: (text.ALTAR_LABEL,),
    }
    for path, raw in native_archives.items():
        before, after = sarc.read(raw), sarc.read(changes[path](raw))
        assert {file for file in before if before[file] != after[file]} == set(targets), path
        for file, labels in targets.items():
            native, changed = msbt.read(before[file]), msbt.read(after[file])
            changed_labels = {label for label in native.messages if native.messages[label] != changed.messages[label]}
            assert changed_labels == set(labels)
            for label in labels:
                parts = changed.messages[label]
                shown = visible(parts)
                ruby = [part for part in parts if isinstance(part, msbt.Tag) and (part.group, part.type) == (0, 0)]
                assert not ruby, (path, file, label, ruby)
                envelope = pages(parts)
                assert all(1 <= len(page) <= 2 for page in envelope), (path, file, label, envelope)
                assert all(
                    text._columns(row) <= (48 if file == text.ALTAR_MESSAGES else 40)
                    for page in envelope
                    for row in page
                )
                if file == text.DIARY_MESSAGES:
                    assert "Hookshot upgrade" in shown and "Kokiri Forest" in shown
                    assert "Chest" not in shown and "Longshot" not in shown
                elif file == text.MALON_MESSAGES:
                    assert names[seed.placements["Song from Malon"]] in shown
                    assert "Play along with me on your ocarina" in shown
                elif file == text.FROG_MESSAGES:
                    assert names[seed.placements["ZR Frogs Ocarina Game"]] in shown
                    assert "first game prize" in shown
                else:
                    assert "Impa's send-off" in shown and "Hyrule Field" in shown
                    assert ("No items are needed" in shown) == (door == "open")
                    assert ("Song of Time with an ocarina" in shown) == (door == "song_only")
                if file != text.ALTAR_MESSAGES:
                    assert msbt.Tag(0, 3, text.HIGHLIGHT) in parts
                    assert msbt.Tag(0, 3, text.RESET) in parts
                changed.messages[label] = native.messages[label]
            assert msbt.write(changed) == before[file], (path, file)
            after[file] = before[file]
        assert sarc.write(after) == raw, path


def test_frog_preview_composes_with_pr43_final_and_repeat_reward_names(romfs, native_archives):
    seed = seed_for()
    table = items.load()
    placements = {
        "ZR Frogs Ocarina Game": "Megaton Hammer",
        "MiniGame_FrogTenors Event162 (Obj_Rupee_Blue)": "Rupees (20)",
        "MiniGame_FrogTenors Event76 (Obj_Rupee_Blue)": "Rupees (50)",
    }
    moved = event_lines.moved_lines(event_lines.load(), placements, {}, table.actor)
    swaps = event_lines.changes(romfs, moved)
    hints = text.giver_hint_changes(romfs, seed, table)
    marked = {label for file, label in moved if file == text.FROG_MESSAGES}
    assert marked == {"Talk_19", "Talk_29", "Talk_31", "Talk_39", "Talk_41", "Talk_42"}
    for path, raw in native_archives.items():
        native = msbt.read(sarc.read(raw)[text.FROG_MESSAGES])
        hinted = sarc.read(hints[path](raw))
        preview = msbt.read(hinted[text.FROG_MESSAGES])
        existing = msbt.read(sarc.read(swaps[path](raw))[text.FROG_MESSAGES])
        combined = sarc.read(swaps[path](hints[path](raw)))
        document = msbt.read(combined[text.FROG_MESSAGES])
        for label in marked:
            assert document.messages[label] == existing.messages[label]
            assert document.messages[label] != native.messages[label]
            document.messages[label] = native.messages[label]
        assert document == preview
        document.messages[text.FROG_LABEL] = native.messages[text.FROG_LABEL]
        assert msbt.write(document) == sarc.read(raw)[text.FROG_MESSAGES]
        combined[text.FROG_MESSAGES] = hinted[text.FROG_MESSAGES]
        assert combined == hinted  # PR43 changes no other file in this recipe.


@pytest.mark.parametrize("rewards,bridge,count", [(True, "vanilla", 0), (False, "tokens", 1)])
def test_new_writer_never_overwrites_existing_altar_coverage(romfs, native_archives, rewards, bridge, count):
    seed = seed_for()
    settings, world = prepare(
        load_spec(), replace(seed.settings, dungeon_rewards=rewards, bridge=bridge, bridge_count=count)
    )
    seed = replace(seed, settings=settings, world=world)
    table = items.load()
    old, new = text.static_hint_changes(romfs, seed, table), text.giver_hint_changes(romfs, seed, table)
    for path, raw in native_archives.items():
        prior = old[path](raw)
        assert sarc.read(new[path](prior))[text.ALTAR_MESSAGES] == sarc.read(prior)[text.ALTAR_MESSAGES]
