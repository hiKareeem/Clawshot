"""One ordered source list for Checks, the stones and their quoted text. No change to the targets."""

import re

import pytest
from test_digging_text_composition import LANGUAGES
from test_digging_text_composition import text_fixture as text_fixture
from test_hint_dungeon_names import shown

from clawshot.census.hints import GOSSIP_MESSAGES
from clawshot.formats import msbt, sarc
from clawshot.generate import Seed, Settings, hints, names, play_note, spoiler
from clawshot.patch import hint_step, text
from clawshot.world import build_world

SPOT = "ZR Middle South Channel Green Rupee (1308828964686406569)"
LABEL = "ZR Middle South Channel Green Rupee 2"


def rupee_case(kind):
    world = build_world(
        {
            "start": "Zora River",
            "goal": "True",
            "items": {"Boomerang": {"type": "Item"}},
            "regions": [
                {
                    "name": "Zora River",
                    "area": "ZoraRiver",
                    "locations": {SPOT: {"type": "Rupee", "rule": "True", "vanilla": "Boomerang"}},
                }
            ],
        }
    )
    hint = hints.Hint("Stone", "SyntheticStone", kind, "Zora River", SPOT, "Boomerang")
    settings = Settings(shuffle=("Chest", "Rupee"), hints="mask")
    return Seed(world, 30, settings, {SPOT: "Boomerang"}, [SPOT], [[SPOT]], (hint,))


@pytest.mark.parametrize("kind", ["random", "always", "sometimes", "item"])
def test_only_the_stone_and_its_quotes_use_the_number_not_the_target(kind, text_fixture):
    root, archives, _, table, _ = text_fixture
    seed = rupee_case(kind)
    items, changes = hint_step(root, seed, table)
    log = spoiler(seed, items)
    [hint] = log["hints"]
    target = SPOT if kind != "item" else hints.area_name("Zora River")
    verb = "holds" if kind != "item" else "hides"
    old = f"They say {target} {verb} the {items['Boomerang']}."
    assert hint["text"] == old.replace(SPOT, LABEL)
    assert hint["location"] == SPOT and log["locations"][SPOT]["name"] == SPOT
    assert log["locations"][SPOT]["ids"] == ("1308828964686406569",)
    assert log["placements"] == seed.placements
    assert f"| {hint['text']} | {kind} | {SPOT} — " in play_note(seed, log)
    assert set(changes) == {text.archive_path(lang) for lang in LANGUAGES}
    for lang, source in archives.items():
        data = changes[text.archive_path(lang)](source)
        files = sarc.read(data)
        stones = msbt.read(files[GOSSIP_MESSAGES])
        message = stones.messages[hint["label"]]
        assert shown(message) == hint["text"], lang
        assert text.PAGE_BREAK not in message
        original = sarc.read(source)
        native = msbt.read(original[GOSSIP_MESSAGES])
        if kind == "item":
            # The same location can be the target of a region-only clue; even the archive bytes stay put.
            start, end = hints.FIELD_START, hints.FIELD_END
            words = f"They say {start}{target}{end} hides the {start}{items['Boomerang']}{end}."
            assert data == text.stone_lines_transform({hint["label"]: words})(source)
        stones.messages[hint["label"]] = native.messages[hint["label"]]
        files[GOSSIP_MESSAGES] = msbt.write(stones)
        assert files == original, lang


def test_all_numeric_catalogue_names_are_covered_and_fit_one_stone_page():
    # D26: every locale gets the same English wording. Stress it with the longest catalogue item alias.
    catalog = names.load()
    labels = names.rupee_labels()
    assert labels.keys() == {key for key, entry in catalog.items() if re.search(r"\(\d+\)$", entry.name)}
    assert len(set(labels.values())) == len(labels)
    reward = max(names.item_names().values(), key=len)
    for key, label in labels.items():
        assert catalog[key].name == key and not re.search(r"\(\d+\)$", label), key
        hint = hints.Hint("Stone", "SyntheticStone", "random", "Zora River", key, reward)
        parts = text.stone_line([], hints.text(hint, marked=True))
        assert shown(parts) == f"They say {label} holds the {reward}.", key
        rows = msbt.plain(parts).splitlines()
        assert text.PAGE_BREAK not in parts and len(rows) <= 2 and max(map(len, rows)) <= 60, rows
