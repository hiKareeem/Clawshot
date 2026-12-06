"""Save discovery and the polling session, on synthetic save folders written by the tests."""

import json
import os
import struct
import threading
from pathlib import Path

import pytest
from test_pack_longshot4 import launcher4
from test_tracker_state import build_save, make_seed
from test_tracker_state import places as places

from clawshot import save
from clawshot.pack import runtime, tree_digest
from clawshot.tracker import TrackerSession, choose_slot, list_slots, read_complete
from clawshot.tracker import marks as tracker_marks
from clawshot.tracker import saves as tracker_saves

ACCOUNT = "0123456789abcdef0123456789abcdef"
SECOND = 1_000_000_000


def write_slot(folder, number, data, mtime):
    slot = folder / f"slot_{number:02d}"
    slot.mkdir(parents=True, exist_ok=True)
    path = slot / "progress.sav"
    path.write_bytes(data)
    os.utime(path, ns=(mtime, mtime))
    return path


def chest(opened: bool) -> bytes:
    return build_save({"IsTreasureBoxOpen.123": opened})


def collected(snapshot):
    return {c["id"]: c["collected"] for a in snapshot["state"]["areas"] for c in a["checks"]}["Test Chest"]


def test_slots_in_runtime_and_emulator_layouts(tmp_path):
    user = tmp_path / "user" / "save" / ACCOUNT
    write_slot(user, 0, b"a", 5 * SECOND)
    write_slot(user, 2, b"b", 9 * SECOND)
    write_slot(user, 1, b"c", 7 * SECOND)
    (user / "slot_03").mkdir()  # an empty slot folder is not a save
    slots = list_slots(tmp_path / "user")
    top = dict(slots[0], path=None)
    assert top == {"id": "slot_02", "name": "slot_02", "number": 2, "path": None, "mtime_ns": 9 * SECOND, "size": 1}
    assert choose_slot(slots, None)["id"] == "slot_02"
    assert choose_slot(slots, 1)["id"] == choose_slot(slots, "slot_01")["id"] == "slot_01"
    assert choose_slot(slots, 4) is None and choose_slot([], None) is None

    nand = tmp_path / "eden" / "nand" / "user" / "save" / ("0" * 16) / ("AB" * 16)
    write_slot(nand / "0400486024DEC000", 1, b"game", 3 * SECOND)
    write_slot(nand / "0100000000010000", 0, b"other game", 8 * SECOND)
    assert [s["id"] for s in list_slots(tmp_path / "eden")] == ["slot_01"]

    write_slot(tmp_path / "user" / "save" / ("f" * 32), 1, b"second account", 1 * SECOND)
    both = list_slots(tmp_path / "user")
    ids = [s["id"] for s in both]
    assert f"save/{ACCOUNT}/slot_01" in ids and f"save/{'f' * 32}/slot_01" in ids and "slot_02" in ids
    assert choose_slot(both, 1) is None  # two accounts share the number: the id must be given
    assert choose_slot(both, f"save/{'f' * 32}/slot_01")["size"] == len(b"second account")
    assert list_slots(tmp_path / "missing") == []


# Longshot 3.1.x keeps a working copy in user/save-work/<account>/ beside user/save/ (work/longshot-311/REPORT.md,
# "Saves": pointed at the user folder, the reader chose save-work's slot_05 and no slot resolved by name).
def test_longshot_working_copy_is_never_a_slot_and_the_3_0_layout_reads_the_same(tmp_path):
    def layout(root):
        save_folder = root / "user" / "save" / ACCOUNT
        write_slot(save_folder, 1, b"newest real", 9 * SECOND)
        write_slot(save_folder, 5, b"older real", 4 * SECOND)
        return root / "user"

    def view(slots):
        return [(s["id"], s["number"], s["mtime_ns"], s["size"]) for s in slots]

    v300 = layout(tmp_path / "300")  # Longshot 3.0.0 / Hookshot: save/ only
    v311 = layout(tmp_path / "311")
    work = v311 / "save-work" / ACCOUNT  # the working copy: same slots, written later, plus a slot save/ lacks
    for number in (1, 5, 7):
        write_slot(work, number, b"working copy", 20 * SECOND)
    (v311 / "save-work" / f"{ACCOUNT}.lock").write_bytes(b"")

    expected = [("slot_01", 1, 9 * SECOND, len(b"newest real")), ("slot_05", 5, 4 * SECOND, len(b"older real"))]
    assert view(list_slots(v300)) == view(list_slots(v311)) == expected
    slots = list_slots(v311)
    assert all("save-work" not in s["path"] for s in slots)
    assert choose_slot(slots, None)["id"] == "slot_01"
    assert choose_slot(slots, "slot_05")["size"] == choose_slot(slots, 5)["size"] == len(b"older real")
    assert choose_slot(slots, "slot_07") is None  # only the working copy has it
    assert view(list_slots(v311 / "save")) == expected  # pointed at save/ itself: unchanged


# Longshot 4 plays in the seed's own profile: saves in profile/saves/<account>/ or profile/saves/save/<account>/,
# slots 00..99 (round 28; built, not played).
@pytest.mark.parametrize("relative", [f"profile/saves/{ACCOUNT}", f"profile/saves/save/{ACCOUNT}"])
def test_profile_saves_in_both_layouts_and_slots_up_to_99(tmp_path, relative):
    saves, account = tmp_path / "profile" / "saves", tmp_path / relative
    for slot, when in ((99, 4), (12, 9), (98, 6)):
        write_slot(account, slot, b"saved", when * SECOND)
    (account / "option.sav").write_bytes(b"")  # the options beside the slots are not a save either
    assert [(s["id"], s["number"], s["mtime_ns"]) for s in list_slots(saves)] == [
        ("slot_12", 12, 9 * SECOND),
        ("slot_98", 98, 6 * SECOND),
        ("slot_99", 99, 4 * SECOND),
    ]


# A Longshot 4 profile's ``modstore``, like Longshot 3.1's working copy, is never a slot, whatever is in it and
# however new.
def test_modstore_and_working_copy_are_never_slots_even_when_newer(tmp_path):
    saves = tmp_path / "profile" / "saves"
    real = write_slot(saves / "save" / ACCOUNT, 5, b"real", 4 * SECOND)
    for name in ("save-work", "modstore"):
        write_slot(saves / name / ACCOUNT, 5, b"copy", 9 * SECOND)
    only = list_slots(saves)
    assert [(s["id"], s["mtime_ns"], s["size"]) for s in only] == [("slot_05", 4 * SECOND, len(b"real"))]
    assert Path(only[0]["path"]) == real


def test_read_complete_refuses_partial_files():
    good = build_save({"IsTreasureBoxOpen.123": True})
    assert read_complete(good).flag("IsTreasureBoxOpen.123") is True
    header_only = struct.pack("<III", save.MAGIC, 1, save.HEADER_SIZE).ljust(save.HEADER_SIZE, b"\0")
    for partial, message in (
        (header_only, "no Bool entries"),
        (good[: save.HEADER_SIZE], "entry table ends"),
        (good[:-8], "runs past the end"),
        (b"\0" * len(good), "magic"),
    ):
        with pytest.raises(save.SaveError, match=message):
            read_complete(partial)
    pointing = build_save(extra={16: {7: 10**6}})  # a String64 entry's offset past the end of the file
    with pytest.raises(save.SaveError, match="past the"):
        read_complete(pointing)
    assert read_complete(build_save(extra={16: {7: save.HEADER_SIZE}})) is not None


def test_session_reads_on_change_and_keeps_the_last_good_state(tmp_path, places, monkeypatch):
    root = make_seed(tmp_path)
    folder = root / "user" / "save" / ACCOUNT
    path = write_slot(folder, 0, chest(False), 10 * SECOND)
    reads = []
    real = tracker_saves.read_complete
    monkeypatch.setattr(tracker_saves, "read_complete", lambda data: reads.append(len(data)) or real(data))

    session = TrackerSession()
    first = session.configure(root)
    assert (first["status"], first["selected_slot"], first["save_folder"]) == ("ok", "slot_00", str(root / "user"))
    assert collected(first) is False and len(reads) == 1
    again = session.snapshot()
    assert again["revision"] == first["revision"] and len(reads) == 1  # unchanged file: not read again

    write_slot(folder, 0, chest(True), 11 * SECOND)
    opened = session.snapshot()
    assert (opened["status"], collected(opened), len(reads)) == ("ok", True, 2)
    assert opened["revision"] > first["revision"]

    header_only = struct.pack("<III", save.MAGIC, 1, save.HEADER_SIZE).ljust(save.HEADER_SIZE, b"\0")
    for number, partial in enumerate((header_only, chest(False)[:-8]), 12):
        write_slot(folder, 0, partial, number * SECOND)
        stale = session.snapshot()
        assert stale["status"] == "stale" and collected(stale) is True  # the last complete read stays
        assert stale["revision"] == opened["revision"] and "last complete read" in stale["warnings"][0]
        assert session.snapshot()["revision"] == opened["revision"]  # the same bad file is not re-read
    reads_before = len(reads)
    session.snapshot()
    assert len(reads) == reads_before

    write_slot(folder, 0, chest(False), 20 * SECOND)
    recovered = session.snapshot()
    assert (recovered["status"], collected(recovered)) == ("ok", False)

    path.unlink()  # replaced by the game: briefly missing
    vanished = session.snapshot()
    assert vanished["status"] == "stale" and collected(vanished) is False


def test_session_slot_override_newest_and_waiting(tmp_path, places):
    root = make_seed(tmp_path)
    folder = root / "user" / "save" / ACCOUNT
    session = TrackerSession()
    waiting = session.configure(root)
    assert waiting["status"] == "waiting" and waiting["state"] is not None and waiting["selected_slot"] is None
    assert collected(waiting) is None

    write_slot(folder, 1, chest(True), 5 * SECOND)
    write_slot(folder, 2, chest(False), 6 * SECOND)
    assert session.snapshot()["selected_slot"] == "slot_02"
    pinned = session.configure(root, slot=1)
    assert (pinned["selected_slot"], collected(pinned)) == ("slot_01", True)
    write_slot(folder, 2, chest(False), 9 * SECOND)
    assert session.snapshot()["selected_slot"] == "slot_01"
    missing = session.configure(root, slot="slot_07")
    assert missing["status"] == "waiting" and "slot_07" in missing["warnings"][0]

    elsewhere = tmp_path / "picked"
    write_slot(elsewhere, 3, chest(True), 4 * SECOND)
    picked = session.configure(root, save_folder=elsewhere)
    assert (picked["save_folder"], picked["selected_slot"], collected(picked)) == (str(elsewhere), "slot_03", True)


def test_session_follows_the_saves_play_creates_in_the_profile_after_it_was_configured(tmp_path, places):
    root = make_seed(tmp_path)
    saves = root / "profile" / "saves"
    session = TrackerSession()
    before = session.configure(root)  # tracked before the first Play on Longshot 4
    assert (before["status"], before["save_folder"]) == ("waiting", str(root / "user"))
    assert "does not exist yet" in before["warnings"][0]

    saves.mkdir(parents=True)  # Play made the profile's saves folder; nothing is saved yet
    created = session.snapshot()
    assert (created["status"], created["save_folder"]) == ("waiting", str(saves))
    assert "No save in this folder yet" in created["warnings"][0]

    write_slot(saves / "save" / ACCOUNT, 99, chest(True), 10 * SECOND)
    saved = session.snapshot()
    assert (saved["status"], saved["save_folder"], saved["selected_slot"]) == ("ok", str(saves), "slot_99")
    assert collected(saved) is True


def test_session_reads_whichever_of_the_profile_and_the_user_folder_holds_the_newest_save(tmp_path, places):
    root = make_seed(tmp_path)
    user, saves = root / "user", root / "profile" / "saves"
    write_slot(user / "save" / ACCOUNT, 0, chest(False), 10 * SECOND)  # played on Longshot 3.x
    session = TrackerSession()
    on_3x = session.configure(root)
    assert (on_3x["save_folder"], on_3x["selected_slot"]) == (str(user), "slot_00")
    (saves / "save").mkdir(parents=True)  # Play on Longshot 4 made the profile's folders: empty so far
    assert session.snapshot()["save_folder"] == str(user)

    write_slot(saves / "save" / ACCOUNT, 0, chest(True), 12 * SECOND)  # saved on Longshot 4 since
    on_4 = session.snapshot()
    assert (on_4["save_folder"], on_4["selected_slot"], collected(on_4)) == (str(saves), "slot_00", True)
    write_slot(user / "save" / ACCOUNT, 1, chest(False), 13 * SECOND)  # back on 3.x, newer: read again
    back = session.snapshot()
    assert (back["save_folder"], back["selected_slot"], collected(back)) == (str(user), "slot_01", False)


def test_session_keeps_the_save_folder_it_was_given(tmp_path, places):
    root = make_seed(tmp_path)
    user, saves = root / "user", root / "profile" / "saves"
    write_slot(user / "save" / ACCOUNT, 1, chest(False), 10 * SECOND)
    write_slot(saves / "save" / ACCOUNT, 1, chest(True), 12 * SECOND)  # newer, in the folder not chosen
    session = TrackerSession()
    kept = session.configure(root, save_folder=user)
    assert (kept["save_folder"], kept["selected_slot"], collected(kept)) == (str(user), "slot_01", False)
    write_slot(saves / "save" / ACCOUNT, 2, chest(True), 20 * SECOND)
    still = session.snapshot()
    assert (still["save_folder"], still["selected_slot"], collected(still)) == (str(user), "slot_01", False)


def test_session_states_without_seed_or_folder(tmp_path, places):
    session = TrackerSession()
    assert session.snapshot()["status"] == "unconfigured"
    broken = session.configure(tmp_path / "nothing-here")
    assert broken["status"] == "error" and broken["state"] is None and "does not exist" in broken["warnings"][0]
    raw = make_seed(tmp_path, layout="raw", name="raw")  # <raw>/seed/spoiler.json, no manifest and no user folder
    loose = session.configure(raw / "seed")
    assert loose["status"] == "no_save_folder" and loose["state"]["seed"]["layout"] == "raw"


def test_session_never_writes_and_is_thread_safe(tmp_path, places):
    root = make_seed(tmp_path)
    folder = root / "user" / "save" / ACCOUNT
    path = write_slot(folder, 0, chest(True), 10 * SECOND)
    before = sorted(p.relative_to(root) for p in root.rglob("*")), path.read_bytes(), path.stat().st_mtime_ns
    session = TrackerSession()
    session.configure(root, show_locations=True)
    results = []

    def poll():
        for _ in range(20):
            results.append(session.snapshot())

    threads = [threading.Thread(target=poll) for _ in range(4)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    assert len({(r["revision"], r["status"]) for r in results}) == 1
    assert all(r["show_locations"] and r["state"]["show_locations"] for r in results)
    results[0]["state"]["areas"].clear()  # a caller's copy, not the session's
    assert session.snapshot()["state"]["areas"]
    after = sorted(p.relative_to(root) for p in root.rglob("*")), path.read_bytes(), path.stat().st_mtime_ns
    assert after == before


def test_tracker_keeps_independent_migrated_marks_and_skips_without_restarting(tmp_path, places):
    root = make_seed(tmp_path)
    resource = root / "seed/romfs/Synthetic"
    resource.parent.mkdir(parents=True)
    resource.write_bytes(b"invented mod file")
    manifest = root / "clawshot-seed.json"
    record = json.loads(manifest.read_text())
    record["output_sha256"] = tree_digest(root / "seed")
    manifest.write_text(json.dumps(record))
    legacy = root / "user/save" / ACCOUNT
    write_slot(legacy, 0, chest(False), 10 * SECOND)
    store = tracker_marks.MarkStore(tmp_path / "prefs/tracker-marks.json")
    identity = record["output_sha256"]
    store.set(identity, str(legacy), "Test Shop Item", True)
    store.set(identity, str(legacy), "Test Chest", True, table=tracker_marks.SKIPS)
    session = TrackerSession(marks=store)
    assert session.configure(root)["status"] == "ok"

    home = launcher4(tmp_path)
    plan = runtime.launch_plan(root, home.launcher)
    # A pack process has another store instance; the already-open tracker must discard its old cache.
    runtime.prepare_profile(plan, marks_store=tracker_marks.MarkStore(store.path))
    migrated = session.snapshot()
    entries = {check["id"]: check for area in migrated["state"]["areas"] for check in area["checks"]}
    assert migrated["save_folder"] == str(root / "profile/saves")
    assert entries["Test Shop Item"]["marked"] is True
    assert entries["Test Chest"]["skipped"] is True

    session.mark("Test Shop Item", False)
    session.skip("Test Chest", False)
    runtime.prepare_profile(plan, marks_store=tracker_marks.MarkStore(store.path))
    fresh = tracker_marks.MarkStore(store.path)
    target = str(root / "profile/saves/save" / ACCOUNT)
    assert fresh.marks(identity, str(legacy)) == {"Test Shop Item"}
    assert fresh.marks(identity, str(legacy), table=tracker_marks.SKIPS) == {"Test Chest"}
    assert fresh.marks(identity, target) == fresh.marks(identity, target, table=tracker_marks.SKIPS) == set()
