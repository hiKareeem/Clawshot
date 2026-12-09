"""Read-only native fee operands and all-language interpolation; no copied game fixtures."""

from copy import deepcopy

import pytest
from test_digging_text_composition import LANGUAGES, assert_composition, composition_seed, message_writers
from test_fairy_prices_composition import assert_fee_operands, fixed_seed, number_control

from clawshot.census.hints import stone_labels
from clawshot.formats import byml, evfl, msbt, sarc, zsdic
from clawshot.generate import Settings
from clawshot.patch import digging, event_lines, fairy_prices, items, text
from clawshot.patch.gamedata import GAME_DATA_LIST
from clawshot.save import murmur3_32
from clawshot.world.fairy_prices import catalog


@pytest.fixture(scope="module")
def dictionaries(romfs):
    return zsdic.Dictionaries.from_romfs(romfs)


@pytest.mark.dump
@pytest.mark.parametrize("price", [0, 10, 200, 201, 500, 501, 1000])
def test_dump_every_fairy_changes_only_display_default_comparison_and_debit(romfs, dictionaries, price):
    transforms = fairy_prices.changes(Settings(fairy_prices="fixed", fairy_price=price))
    assert not any(path.startswith("Mals/") for path in transforms)
    for site in catalog()["fountain"].values():
        path = f"Event/EventFlow/{site['flow']}.bfevfl.zs"
        raw = dictionaries.decompress(path, (romfs / path).read_bytes())
        native = evfl.read(raw)
        changed = evfl.read(transforms[path](raw))
        index = {e.name: e for e in changed.flowchart.events}
        assert index[site["check"]].params == {"Value": price}
        assert index[site["pay"]].params == {"Value": -price}
        index[site["check"]].params["Value"] = site["price"]
        index[site["pay"]].params["Value"] = -site["price"]
        assert changed == native  # Every choice, shortfall, payment wait, grant and scene exit stays native.
    raw = dictionaries.decompress(GAME_DATA_LIST, (romfs / GAME_DATA_LIST).read_bytes())
    native = byml.read(raw)
    changed = byml.read(transforms[GAME_DATA_LIST](raw))
    expected = deepcopy(native)
    rows = {int(row["Hash"]): row for row in expected["Data"]["Int"]}
    for site in catalog()["fountain"].values():
        row = rows[murmur3_32(site["variable"].encode())]
        assert int(row["SaveFileIndex"]) == -1
        row["DefaultValue"] = byml.I32(price)
    assert byml.same(changed, expected)
    assert fairy_prices.changes(Settings()) == {}


@pytest.mark.dump
def test_dump_all_six_price_variables_drive_all_sixteen_languages_without_rewriting_grammar(romfs, dictionaries):
    languages = text.languages(romfs)
    assert len(languages) == 16
    member = "EventFlowMsg/Dm_FairyFountain_Din.msbt"
    grammar = {}
    for language in languages:
        path = text.archive_path(language)
        archive = sarc.read(dictionaries.decompress(path, (romfs / path).read_bytes()))
        messages = msbt.read(archive[member]).messages
        for site in catalog()["fountain"].values():
            payload = b"\x11\x00" + site["variable"].encode() + b"\xff\xff\x00"
            matches = [parts for parts in messages.values() if msbt.Tag(2, 1, payload) in parts]
            assert len(matches) == 5, (language, site["variable"])
            assert all(parts.count(msbt.Tag(2, 1, payload)) == 1 for parts in matches)
        grammar[language] = sum(
            isinstance(part, msbt.Tag) and (part.group, part.type) == (201, 6)
            for parts in messages.values()
            for part in parts
            if any(isinstance(p, msbt.Tag) and p.group == 2 and b"GreatFairy_Price" in p.params for p in parts)
        )
    assert grammar["EUpl"] == 18
    assert grammar["EUru"] == 30


@pytest.mark.dump
def test_dump_fees_and_all_message_writers_preserve_localized_price_controls(romfs, dictionaries):
    table = items.load()
    stone, label = next(iter(stone_labels().items()))
    seed = fixed_seed(composition_seed(stone, label), 10)
    fees = fairy_prices.changes(seed.settings)
    writers = message_writers(
        romfs, seed, table, event_lines.load(), digging.changes(romfs, seed.placements, table)
    )
    assert_fee_operands(
        lambda path: fees[path](dictionaries.decompress(path, (romfs / path).read_bytes())), 10
    )
    assert tuple(text.languages(romfs)) == LANGUAGES
    member = "EventFlowMsg/Dm_FairyFountain_Din.msbt"
    for language in LANGUAGES:
        path = text.archive_path(language)
        before, after = assert_composition(
            dictionaries.decompress(path, (romfs / path).read_bytes()), writers, language
        )
        native = msbt.read(before[member]).messages
        written = msbt.read(after[member]).messages
        for site in catalog()["fountain"].values():
            control = number_control(site["variable"])
            labels = [label for label, parts in native.items() if control in parts]
            assert len(labels) == 5, (language, site["variable"])
            for label in labels:
                assert written[label] == native[label], (language, site["variable"], label)
