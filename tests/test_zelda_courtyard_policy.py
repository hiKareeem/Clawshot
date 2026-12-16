"""Public composition policy: child trade keeps its native transaction, not a copied grant."""

from types import SimpleNamespace

import pytest
from test_scene_handoff import state
from test_zelda_courtyard import compiled as compiled
from test_zelda_courtyard import execute

from clawshot.formats import evfl, rstb, zsdic
from clawshot.generate import Settings
from clawshot.patch import _courtyard_handoff, keys
from clawshot.patch import zelda_courtyard as courtyard
from clawshot.patch.plan import Plan
from clawshot.patch.write import write


class UnreadableRoot:
    def __fspath__(self):
        raise AssertionError("An inactive courtyard must not read or compile any source")


@pytest.mark.parametrize("mode", ["child", "both"])
def test_child_trade_setting_omits_the_handoff_without_reading_sources(mode):
    settings = SimpleNamespace(skip_zelda_courtyard=True, shuffle_trade_items=mode)
    assert _courtyard_handoff(UnreadableRoot(), settings, ()) is None


@pytest.mark.parametrize("mode", ["off", "child", "adult", "both"])
def test_disabled_courtyard_remains_inert_for_every_trade_mode(mode):
    settings = SimpleNamespace(skip_zelda_courtyard=False, shuffle_trade_items=mode)
    assert _courtyard_handoff(UnreadableRoot(), settings, ()) is None


@pytest.mark.parametrize("mode", ["off", "adult", "base"])
def test_off_adult_and_the_base_without_trade_keep_both_courtyard_rewards(compiled, mode):
    root, originals, _, _ = compiled
    settings = (
        Settings(skip_zelda_courtyard=True)
        if mode == "base"
        else SimpleNamespace(skip_zelda_courtyard=True, shuffle_trade_items=mode)
    )
    handoff = _courtyard_handoff(root, settings, ())
    assert handoff is not None
    charts = {name: document.flowchart for name, document in originals.items()}
    for name in ("Goto_HyruleCastle", "DoorOfTime"):
        path = keys.flow_path(name)
        charts[name] = evfl.read(handoff.changes[path]((root / path).read_bytes())).flowchart
    charts[courtyard.FLOW] = evfl.read(handoff.new_files[courtyard.PATH].data).flowchart
    current = state(child=True)
    execute(charts, {}, "Goto_HyruleCastle", courtyard.ENTRY, current)
    assert [actor for actor, _, _ in current["grants"]] == ["Item_ZeldaLetter", "Item_Boomerang"]
    assert current["Step_Goto_HyruleCastle"] == "Complete"
    assert current["transfer"]["BootEventName"] == "HyruleField_DoorOfTime_SendOff"
    assert not current.get(courtyard.SENDOFF, False)


def test_common_writer_sizes_helper_and_preserves_prior_allocations(
    compiled, zsdic_pack, monkeypatch, tmp_path_factory
):
    root, _, _, build = compiled
    handoff, _ = build()
    dictionaries = zsdic.Dictionaries.from_pack(zsdic_pack)
    monkeypatch.setattr(zsdic.Dictionaries, "from_romfs", lambda _: dictionaries)
    original = rstb.ResourceSizeTable(names={"UnrelatedNamedEntry": 12345})
    original.set("Unrelated/File.bfevfl", 1 << 20)
    table_path = root / rstb.TABLE_PATH
    table_path.parent.mkdir(parents=True)
    table_path.write_bytes(dictionaries.compress(rstb.TABLE_PATH, rstb.write(original)))
    out = tmp_path_factory.mktemp("courtyard-written")
    write(Plan([], [], []), root, out, new_files=handoff.new_files)
    written_helper = dictionaries.decompress(courtyard.PATH, (out / "romfs" / courtyard.PATH).read_bytes())
    assert written_helper == handoff.new_files[courtyard.PATH].data
    table = rstb.read(dictionaries.decompress(rstb.TABLE_PATH, (out / "romfs" / rstb.TABLE_PATH).read_bytes()))
    assert table.get(courtyard.PATH) == rstb.required_size(courtyard.PATH, len(written_helper))
    assert table.names == original.names
    for crc, size in original.hashes.items():
        assert table.hashes[crc] == size
