"""Dungeon actors share a generic noun; the rendered hint must retain the intended owner."""

from dataclasses import replace

import pytest

from clawshot.census import hints as census
from clawshot.formats import msbt, sarc, zsdic
from clawshot.generate import Seed, Settings, hints, play_note, spoiler
from clawshot.patch import hint_step, items, text
from clawshot.world import build_world

FAMILIES = {
    "Small Key (Forest Temple)": "SmallKey",
    "Small Key (Fire Temple)": "SmallKey",
    "Small Key (Thieves Hideout)": "HideoutSmallKey",
    "Boss Key (Forest Temple)": "BossKey",
    "Boss Key (Ganons Castle)": "GanonBossKey",
    "Map (Fire Temple)": "Map",
    "Compass (Fire Temple)": "Compass",
}
GENERIC = {
    "SmallKey": "Small Key",
    "HideoutSmallKey": "Small Key",
    "BossKey": "Boss Key",
    "GanonBossKey": "Boss Key",
    "Map": "Dungeon Map",
    "Compass": "Compass",
    "Item": "Bendy Tool",
}

HIDEOUT_KEY = "Small Key (Thieves Hideout)"
# What a hint calls each family's item: its own name, except the Fortress jail key, which players know by the
# Gerudo Fortress (round 29); the game's text for its shared actor is only the bare noun.
SHOWN = {item: item for item in FAMILIES} | {HIDEOUT_KEY: "Small Key (Gerudo Fortress)"}


def hint_seed(mode="all_anywhere", kind="random"):
    specs = {item: {"type": family} for item, family in FAMILIES.items()} | {"Bow": {"type": "Item"}}
    placements = {f"Check {i}": item for i, item in enumerate(specs)}
    locations = {name: {"type": "Chest", "rule": "True", "vanilla": item} for name, item in placements.items()}
    world = build_world(
        {
            "start": "Field",
            "goal": "True",
            "items": specs,
            "regions": [{"name": "Field", "area": "Field", "locations": locations}],
        }
    )
    selected = tuple(
        hints.Hint(f"Stone {i}", f"Hint{i}", kind, "Hyrule Field", name, item)
        for i, (name, item) in enumerate(placements.items())
    )
    settings = Settings(dungeon_items=mode, shuffle_hideout_keys=True, hints="mask")
    return Seed(world, 29, settings, placements, list(placements), [list(placements)], selected)


def legacy_hint_changes(romfs, seed, names):
    """The old reader's generic labels through the unchanged production hint renderer/writer."""
    lines = {hint.label: hints.text(hint, lambda item: names.get(item, item), marked=True) for hint in seed.hints}
    return text.hint_changes(romfs, lines, text.languages(romfs), without_mask=seed.settings.hints == "always")


def shown(parts):
    return " ".join(
        "".join(part if isinstance(part, str) else " " if part == text.PAGE_BREAK else "" for part in parts).split()
    )


@pytest.fixture
def synthetic_romfs(tmp_path, zsdic_pack):
    root = tmp_path / "romfs"
    (root / "Pack" / "Actor").mkdir(parents=True)
    (root / "Mals").mkdir()
    (root / zsdic.PACK_PATH).write_bytes(zsdic_pack)
    dictionaries = zsdic.Dictionaries.from_pack(zsdic_pack)
    table = items.load()
    pouch = {}
    for item, family in (FAMILIES | {"Bow": "Item"}).items():
        actor = table.actor(item)
        pouch[f"{actor}_Name"] = [GENERIC[family]]
        path = text.ACTOR_PACK.format(actor=actor)
        (root / path).write_bytes(dictionaries.compress(path, sarc.write({"Unrelated.bin": b"synthetic"})))
    archive = sarc.write(
        {
            census.GOSSIP_MESSAGES: msbt.write(
                msbt.Msbt({**{f"Hint{i}": ["Old rumor"] for i in range(8)}, "Untouched": ["Other rumor"]}, buckets=3)
            ),
            text.POUCH_TEXT: msbt.write(msbt.Msbt(pouch, buckets=3)),
            "Unrelated.bin": b"synthetic archive member",
        }
    )
    for language in ("USen", "EUde"):
        path = text.archive_path(language)
        (root / path).write_bytes(dictionaries.compress(path, archive))
    return root


@pytest.mark.parametrize("mode", ["own_dungeon", "anywhere", "all_anywhere"])
@pytest.mark.parametrize("kind", ["always", "sometimes", "random", "item"])
def test_item_bearing_hints_keep_each_dungeon_in_both_language_archives(synthetic_romfs, mode, kind):
    seed = hint_seed(mode, kind)
    names, changes = hint_step(synthetic_romfs, seed, items.load())
    assert {item: names[item] for item in FAMILIES} == SHOWN
    assert names["Bow"] == "Bendy Tool"
    dictionaries = zsdic.Dictionaries.from_romfs(synthetic_romfs)
    assert set(changes) == {text.archive_path(lang) for lang in ("USen", "EUde")}
    for path, transform in changes.items():
        source = dictionaries.decompress(path, (synthetic_romfs / path).read_bytes())
        before, after = sarc.read(source), sarc.read(transform(source))
        old, new = msbt.read(before[census.GOSSIP_MESSAGES]), msbt.read(after[census.GOSSIP_MESSAGES])
        for hint in seed.hints:
            line = shown(new.messages[hint.label])
            assert names[hint.item] in line, (path, hint, line)
            assert "Hideout" not in line, (path, hint, line)
            new.messages[hint.label] = old.messages[hint.label]
        assert new == old
        after[census.GOSSIP_MESSAGES] = before[census.GOSSIP_MESSAGES]
        assert after == before
    old_names = text.item_names(synthetic_romfs, [hint.item for hint in seed.hints], items.load())
    old_log, new_log = spoiler(seed, old_names), spoiler(seed, names)
    assert old_log["placements"] == new_log["placements"] == seed.placements
    for key in old_log.keys() - {"item_names", "hints"}:
        assert old_log[key] == new_log[key], key
    for old_hint, new_hint in zip(old_log["hints"], new_log["hints"], strict=True):
        assert {key: value for key, value in old_hint.items() if key != "text"} == {
            key: value for key, value in new_hint.items() if key != "text"
        }
    note = play_note(seed, new_log)
    assert all(label in note for label in SHOWN.values())
    assert "Thieves Hideout" not in note


def test_non_dungeon_hint_keeps_its_exact_old_name_and_archive_bytes(synthetic_romfs):
    full = hint_seed()
    seed = replace(full, hints=(full.hints[-1],))
    names, changes = hint_step(synthetic_romfs, seed, items.load())
    assert names == {"Bow": "Bendy Tool"}
    original = legacy_hint_changes(synthetic_romfs, seed, names)
    dictionaries = zsdic.Dictionaries.from_romfs(synthetic_romfs)
    for path in changes:
        source = dictionaries.decompress(path, (synthetic_romfs / path).read_bytes())
        assert changes[path](source) == original[path](source)
