"""Read-only dump proof for all Mals writers and the moved Wisdom gift's scene."""

from dataclasses import replace

import pytest
from test_digging_text_composition import (
    DAMPE_SITE,
    KEY_HINT,
    LANGUAGES,
    POE_CHECK,
    POE_SITE,
    WISDOM_CHECK,
    WISDOM_SITE,
    assert_composition,
    assert_directions,
    composition_seed,
    message_writers,
)
from test_hint_dungeon_names import shown

from clawshot.census import definitions
from clawshot.census.gifts import find_gifts, load_flowcharts, reachable
from clawshot.census.hints import GOSSIP_MESSAGES, stone_labels
from clawshot.formats import evfl, msbt, zsdic
from clawshot.patch import digging, event_lines, gifts, items, text

pytestmark = pytest.mark.dump


def assert_wisdom_gift(romfs, dictionaries, actor):
    files, charts = load_flowcharts(romfs, dictionaries)
    (change,) = gifts.plan({WISDOM_CHECK: actor}, find_gifts(charts, files), definitions.load(), gifts.load())
    (step,) = change.steps
    path = files[step.flow]
    raw = dictionaries.decompress(path, (romfs / path).read_bytes())
    before = charts[step.flow]
    after = evfl.read(gifts.file_changes([change], files)[path](raw)).flowchart
    index = {event.name: i for i, event in enumerate(before.events)}
    fork, talk = index["Event106"], index["Event34"]
    assert before.events[talk].params["MessageId"] == f"EventFlowMsg/{step.flow}:Dm_FairyFountain_Wisdom_0004"
    assert talk in reachable(before, before.entry_point("C16").main_event)
    assert after.events[fork] == replace(before.events[fork], forks=[i for i in before.events[fork].forks if i != talk])
    assert talk not in reachable(after, after.entry_point("C16").main_event)
    assert after.events[before.events[fork].join] == before.events[before.events[fork].join]
    # The same playable scene still reaches the pre-grant line whose text is checked below.
    message = f"{WISDOM_SITE[0].removesuffix('.msbt')}:{WISDOM_SITE[1]}"
    readers = {
        i for i, event in enumerate(before.events) if (getattr(event, "params", None) or {}).get("MessageId") == message
    }
    entries = [entry.name for entry in before.entry_points if reachable(before, entry.main_event) & readers]
    assert entries, message
    for entry in entries:
        old = reachable(before, before.entry_point(entry).main_event) & readers
        new = reachable(after, after.entry_point(entry).main_event) & readers
        assert new == old and all(after.events[i] == before.events[i] for i in new), entry
    grant = after.events[index[step.event]]
    assert grant.params[step.param] == actor != step.vanilla_item
    assert after.events[grant.next].params == {"GameDataName": change.flag, "Index": -1, "Value": True}


def test_digging_and_all_text_writers_preserve_edits_in_every_language(romfs):
    table = items.load()
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    stone, stone_label = next(iter(stone_labels().items()))
    seed = composition_seed(stone, stone_label)
    marks = event_lines.load()
    writers = message_writers(romfs, seed, table, marks, digging.changes(romfs, seed.placements, table))
    assert tuple(text.languages(romfs)) == LANGUAGES
    assert_wisdom_gift(romfs, dictionaries, table.actor(seed.placements[WISDOM_CHECK]))

    # Check the actual spoken reward names independently of the per-writer archive union.
    sites = {POE_SITE: POE_CHECK, DAMPE_SITE: digging.CHECK, WISDOM_SITE: WISDOM_CHECK}
    witnesses = {(line.file, line.label): line for line in marks if sites.get((line.file, line.label)) == line.check}
    assert witnesses.keys() == sites.keys()
    actor_keys = {
        actor: text.read_text_key(romfs, actor, dictionaries)
        for actor in sorted({table.actor(seed.placements[check]) for check in sites.values()})
    }
    for language in LANGUAGES:
        path = text.archive_path(language)
        native = dictionaries.decompress(path, (romfs / path).read_bytes())
        before, after = assert_composition(native, writers, language)
        assert_directions(before, after, language)
        assert shown(msbt.read(after[GOSSIP_MESSAGES]).messages[stone_label]) == KEY_HINT, language
        pouch = msbt.read(before[text.POUCH_TEXT])
        for (file, label), check in sites.items():
            original = msbt.read(before[file]).messages[label]
            edited = msbt.read(after[file]).messages[label]
            mark = witnesses[file, label].marks[language]
            key = actor_keys[table.actor(seed.placements[check])]
            reward_name = event_lines.raw_text(text.item_name(pouch, key))
            assert reward_name.strip(), (language, check)
            # Only this label consumes both the Poe count and reward-name writers, in that order.
            if (file, label) == POE_SITE:
                original = [part.replace("500", "100") if isinstance(part, str) else part for part in original]
            expected = event_lines.raw_text(original)
            for start, length in reversed(mark.spans):
                expected = expected[:start] + reward_name + expected[start + length :]
            assert event_lines.raw_text(edited) == expected, (language, file, label)
            assert edited != original, (language, file, label)
