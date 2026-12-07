"""Read-only native text proof: only Gossip Stone messages and their display overlay change."""

from dataclasses import replace

import pytest
from test_hint_dungeon_names import FAMILIES, hint_seed, legacy_hint_changes, shown

from clawshot.census import hints as census
from clawshot.formats import msbt, rstb, sarc, zsdic
from clawshot.patch import hint_step, items, text

pytestmark = pytest.mark.dump


@pytest.mark.parametrize("mask", ["mask", "always"])
def test_native_dungeon_qualifiers_reach_every_language_without_other_resource_edits(romfs, mask):
    full = hint_seed()
    labels = list(census.stone_labels().items())
    seed = replace(
        full,
        settings=replace(full.settings, hints=mask),
        hints=tuple(replace(hint, stone=labels[i][0], label=labels[i][1]) for i, hint in enumerate(full.hints)),
    )
    table = items.load()
    old_names = text.item_names(romfs, [hint.item for hint in seed.hints], table)
    names, repaired = hint_step(romfs, seed, table)
    original = legacy_hint_changes(romfs, seed, old_names)
    assert set(repaired) == set(original)
    assert {item: names[item] for item in FAMILIES} == {item: item for item in FAMILIES}
    assert names["Bow"] == old_names["Bow"]
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    allocation = rstb.read(dictionaries.decompress(rstb.TABLE_PATH, (romfs / rstb.TABLE_PATH).read_bytes()))
    archives = {text.archive_path(language) for language in text.languages(romfs)}
    changed, size_changes = [], []
    for path in repaired:
        source = dictionaries.decompress(path, (romfs / path).read_bytes())
        old_bytes, new_bytes = original[path](source), repaired[path](source)
        if path not in archives:
            assert new_bytes == old_bytes, path  # the Mask-of-Truth gate is not part of this repair
            continue
        assert old_bytes != new_bytes, path
        changed.append(path)
        before, after = sarc.read(old_bytes), sarc.read(new_bytes)
        old, new = msbt.read(before[census.GOSSIP_MESSAGES]), msbt.read(after[census.GOSSIP_MESSAGES])
        for hint in seed.hints:
            line = shown(new.messages[hint.label])
            assert names[hint.item] in line, (path, hint, line)
            new.messages[hint.label] = old.messages[hint.label]
        assert new == old, path
        after[census.GOSSIP_MESSAGES] = before[census.GOSSIP_MESSAGES]
        assert after == before, path
        native_entry = allocation.get(path)
        assert native_entry is not None, path
        old_entry = max(native_entry, rstb.required_size(path, len(old_bytes)))
        new_entry = max(native_entry, rstb.required_size(path, len(new_bytes)))
        if old_entry != new_entry:
            size_changes.append((path, old_entry, new_entry))
    assert set(changed) == archives
    print(
        f"{mask}: {len(changed)} language archives differ only in GossipStone messages; "
        f"allocation deltas={size_changes}"
    )
