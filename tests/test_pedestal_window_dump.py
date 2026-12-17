"""Native resource qualification; never a gameplay or cold-load claim."""

import pytest

from clawshot.formats import evfl, msbt, sarc, zsdic
from clawshot.generate.rewards import catalog
from clawshot.patch import event_lines, items, keys, master_sword, rewards, text
from clawshot.patch import pedestal_window as window

pytestmark = pytest.mark.dump


@pytest.mark.parametrize("selected_reward", [None, "Item_Stone_Fire", "Item_Stone_Water"])
def test_native_source_local_receipt_keeps_grants_original_gets_and_all_locale_messages(romfs, selected_reward):
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    table = items.load()
    actor = table.actor("Deku Shield")
    prior = [{master_sword.DOOR: master_sword.pedestal_transform(actor)}]
    slot = next(slot for slot in catalog()["slots"].values() if slot["flow"] == window.SOURCE)
    rauru_actor = slot["actor"]
    if selected_reward is not None:
        rauru_actor = selected_reward
        prior.append({keys.flow_path(window.SOURCE): rewards.transform(slot, rauru_actor)})

    def read(path):
        content = dictionaries.decompress(path, (romfs / path).read_bytes())
        for step in prior:
            if path in step:
                content = step[path](content)
        return content

    changes = window.changes(romfs, {master_sword.PEDESTAL: "Deku Shield"}, table, prior_changes=prior)
    assert master_sword.DOOR not in changes
    source_path, pouch_path = keys.flow_path(window.SOURCE), keys.flow_path(keys.POUCH)
    before = evfl.read(read(source_path)).flowchart
    after = evfl.read(changes[source_path](read(source_path))).flowchart
    for old, new in zip(before.events, after.events, strict=True):
        if old.name == "Event48":
            assert new.params == old.params == {"ActorName": rauru_actor}
            assert new.flowchart == old.flowchart == keys.POUCH
            assert new.entry_point == window.ENTRY
            assert new.next == old.next
        else:
            assert old == new
    old_pouch, new_pouch = (
        evfl.read(read(pouch_path)).flowchart,
        evfl.read(changes[pouch_path](read(pouch_path))).flowchart,
    )
    assert new_pouch.events[: len(old_pouch.events)] == old_pouch.events
    assert new_pouch.entry_points[: len(old_pouch.entry_points)] == old_pouch.entry_points
    key = text.read_text_key(romfs, actor, dictionaries)
    assert set(text.languages(romfs)) == set(window.HEADERS)
    for language in text.languages(romfs):
        path = text.archive_path(language)
        before_files, after_files = sarc.read(read(path)), sarc.read(changes[path](read(path)))
        old_messages, new_messages = msbt.read(before_files[window.MESSAGES]), msbt.read(after_files[window.MESSAGES])
        assert {label: new_messages.messages[label] for label in old_messages.messages} == old_messages.messages
        name = event_lines.raw_text(text.item_name(msbt.read(before_files[text.POUCH_TEXT]), key))
        rendered = new_messages.messages[window.LABEL][len(old_messages.messages["GetMessage"]) + 1 :]
        assert name.replace(" ", "") in msbt.plain(rendered).replace(" ", "").replace("\n", "")
        for part in rendered:
            if isinstance(part, str):
                assert len(part.split("\n")) <= window.ROWS
                assert all(window.get_text.cells(row) <= window.WIDTH for row in part.split("\n"))
