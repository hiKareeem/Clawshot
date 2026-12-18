"""Fee operands and localized number controls survive every real message writer."""

from dataclasses import replace
from shutil import copytree

import pytest
import test_trade_text as trade_fixture
from test_digging_text_composition import LANGUAGES, assert_composition, message_writers
from test_digging_text_composition import text_fixture as text_fixture
from test_fairy_prices import fee_chart

from clawshot.formats import byml, evfl, msbt, rstb, sarc, zsdic
from clawshot.generate import prepare
from clawshot.patch import digging, fairy_prices, text, trade_text
from clawshot.patch.gamedata import GAME_DATA_LIST
from clawshot.patch.plan import Plan
from clawshot.patch.write import write
from clawshot.save import murmur3_32
from clawshot.world.fairy_prices import catalog
from clawshot.world.load import load_spec

PRICE_MESSAGES = "EventFlowMsg/Dm_FairyFountain_Din.msbt"


def number_control(variable):
    return msbt.Tag(2, 1, b"\x11\x00" + variable.encode() + b"\xff\xff\x00")


def fixed_seed(seed, price):
    settings, world = prepare(
        load_spec(), replace(seed.settings, fairy_prices="fixed", fairy_price=price), seed=seed.seed
    )
    return replace(seed, settings=settings, world=world)


def assert_fee_operands(read, price):
    rows = {int(row["Hash"]): row for row in byml.read(read(GAME_DATA_LIST))["Data"]["Int"]}
    for name, site in catalog()["fountain"].items():
        row = rows[murmur3_32(site["variable"].encode())]
        assert row["DefaultValue"] == byml.I32(price), name
        assert row["SaveFileIndex"] == byml.I32(-1), name
        path = f"Event/EventFlow/{site['flow']}.bfevfl.zs"
        events = {event.name: event for event in evfl.read(read(path)).flowchart.events}
        assert events[site["check"]].params["Value"] == price, name
        assert events[site["pay"]].params["Value"] == -price, name


@pytest.fixture(scope="module")
def fee_text_fixture(text_fixture, tmp_path_factory):
    source, archives, marks, table, seed = text_fixture
    root = tmp_path_factory.mktemp("fairy-fee-text") / "romfs"
    copytree(source, root)
    dictionaries = zsdic.Dictionaries.from_romfs(root)
    rows = [
        {
            "Hash": byml.U32(murmur3_32(site["variable"].encode())),
            "DefaultValue": byml.I32(site["price"]),
            "ResetTypeValue": byml.I32(8),
            "SaveFileIndex": byml.I32(-1),
        }
        for site in catalog()["fountain"].values()
    ]
    files = {GAME_DATA_LIST: byml.write({"Data": {"Int": rows, "Bool": []}})}
    for site in catalog()["fountain"].values():
        path = f"Event/EventFlow/{site['flow']}.bfevfl.zs"
        files[path] = evfl.write(evfl.EventFlowFile(site["flow"], flowchart=fee_chart(site)))
    for language, archive in archives.items():
        members = sarc.read(archive)
        # Invented dialogue, real number/grammar control shapes; never copied game text.
        messages = {
            f"Synthetic_{site['variable']}_{variant}": [
                f"An invented offer in {language}: ",
                number_control(site["variable"]),
                msbt.Tag(201, 6, b"\x00\x00"),
                ".",
            ]
            for site in catalog()["fountain"].values()
            for variant in range(5)
        }
        members[PRICE_MESSAGES] = msbt.write(msbt.Msbt(messages, buckets=7))
        members["EventFlowMsg/SyntheticCuccos.msbt"] = msbt.write(
            msbt.Msbt(
                {label: trade_fixture.original() for label in ("ChildGet", "ChildCaption", "AdultGet", "AdultCaption")},
                buckets=3,
            )
        )
        files[text.archive_path(language)] = sarc.write(members)
    for path, data in files.items():
        target = root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(dictionaries.compress(path, data))
    return root, files, dictionaries, marks, table, seed


@pytest.mark.parametrize("price", [0, 10, 1000])
def test_fee_defaults_and_every_message_writer_preserve_all_language_price_controls(
    fee_text_fixture, monkeypatch, price
):
    def trade_marks(*, family=None):
        if family is None:
            return (trade_fixture.line(),)
        labels = ("ChildGet", "ChildCaption") if family == "child" else ("AdultGet", "AdultCaption")
        parts = trade_fixture.original()
        return tuple(
            trade_text.Line(
                "EventFlowMsg/SyntheticCuccos.msbt",
                label,
                trade_text.fingerprint(parts),
                (trade_text.Edit(5, 0, len(parts[5]) - 1, f" {family} acquired"),),
            )
            for label in labels
        )

    monkeypatch.setattr(trade_text, "load", trade_marks)
    root, files, _, marks, table, original_seed = fee_text_fixture
    seed = fixed_seed(original_seed, price)
    fees = fairy_prices.changes(seed.settings)
    writers = message_writers(root, seed, table, marks, digging.instruction_changes(root))
    for path, original in tuple(writers["trade"].items()):
        transforms = (original, trade_text.changes(family="child")[path], trade_text.changes(family="adult")[path])

        def combined(data, transforms=transforms):
            for transform in transforms:
                data = transform(data)
            return data

        writers["trade"][path] = combined
    assert_fee_operands(lambda path: fees[path](files[path]), price)
    for language in LANGUAGES:
        before, after = assert_composition(files[text.archive_path(language)], writers, language)
        assert after[PRICE_MESSAGES] == before[PRICE_MESSAGES], language
        messages = msbt.read(after[PRICE_MESSAGES]).messages
        for site in catalog()["fountain"].values():
            control = number_control(site["variable"])
            uses = [parts for parts in messages.values() if control in parts]
            assert len(uses) == 5, (language, site["variable"])
            assert all(parts.count(control) == 1 for parts in uses), (language, site["variable"])
            assert all(msbt.Tag(201, 6, b"\x00\x00") in parts for parts in uses), language


def test_common_writer_preserves_fee_outputs_prior_message_edits_and_allocations(fee_text_fixture, tmp_path):
    source, files, _, _, table, original_seed = fee_text_fixture
    root = tmp_path / "romfs"
    copytree(source, root)
    dictionaries = zsdic.Dictionaries.from_romfs(root)
    seed = fixed_seed(original_seed, 10)
    prior_changes = text.static_hint_changes(root, seed, table)
    fees = fairy_prices.changes(seed.settings)
    paths = prior_changes.keys() | fees.keys()
    original = rstb.ResourceSizeTable(names={"UnrelatedNamedEntry": 12345})
    original.set("Unrelated.bin", 7000)
    for path in paths:
        original.set(path, rstb.required_size(path, len(files[path])))
    ample = text.archive_path("USen")
    original.set(ample, 1 << 20)
    target = root / rstb.TABLE_PATH
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(dictionaries.compress(rstb.TABLE_PATH, rstb.write(original)))
    earlier, combined = tmp_path / "earlier", tmp_path / "combined"
    write(Plan([], [], []), root, earlier, extra_changes=(prior_changes,))
    write(Plan([], [], []), root, combined, extra_changes=(prior_changes, fees))

    def read(path, output=combined):
        return dictionaries.decompress(path, (output / "romfs" / path).read_bytes())

    before = rstb.read(read(rstb.TABLE_PATH, earlier))
    after = rstb.read(read(rstb.TABLE_PATH))
    assert after.names == before.names == original.names
    for key, size in before.hashes.items():
        assert after.hashes[key] >= size, hex(key)
    assert after.get("Unrelated.bin") == 7000
    assert after.get(ample) >= 1 << 20
    for path in paths:
        assert after.get(path) >= rstb.required_size(path, len(read(path))), path
    for language in LANGUAGES:
        path = text.archive_path(language)
        assert read(path) == read(path, earlier) == prior_changes[path](files[path]), language
    assert_fee_operands(read, 10)
