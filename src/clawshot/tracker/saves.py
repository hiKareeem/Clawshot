"""Which save to read, read safely while the game writes it, and a polling session for the UI.

Save layout (sloperina-FINDINGS.md section 1, "Save files"; plans/03-game-data.md section 6, ``MetaData``):
``slot_NN/progress.sav`` beside ``option.sav``/``account.sav``. Hookshot and Longshot keep them in
``<--user folder>/save/<account id>/``; emulators under ``nand/user/save/0000000000000000/<user id>/
0400486024DEC000/``. :func:`list_slots` finds slot folders anywhere a few levels under the chosen folder.

Which folder a seed's tracker reads when none is given: ``clawshot.tracker.seeds.save_folder``, the Longshot 4
profile's ``<root>/profile/saves`` or the ``<root>/user`` of Hookshot and Longshot 3.x, whichever holds the newest
save. :class:`TrackerSession` asks again on every poll: a tracker started before Play follows the saves Play makes.

Nothing here writes to a save folder: files are opened read-only, once per change of (path, mtime, size).
"""

import copy
import os
import re
import stat
import threading
from collections.abc import Callable
from pathlib import Path
from typing import Any

from clawshot import save as save_format
from clawshot.tracker import logic as tracker_logic
from clawshot.tracker import marks as tracker_marks
from clawshot.tracker import seeds as tracker_seeds
from clawshot.tracker import state as tracker_state
from clawshot.tracker.seeds import Seed, SeedError, load_seed

SLOT = re.compile(r"^slot_(\d{2})$")
PROGRESS = "progress.sav"
GAME_SAVE_ID = "0400486024dec000"  # the game's save-data folder in an emulator NAND (sloperina section 1)
_TITLE_FOLDER = re.compile(r"^[0-9a-fA-F]{16}$")
MAX_DEPTH = 8  # an emulator's nand/user/save/<zeros>/<user>/<game>/slot_NN from its data folder is 7 deep
MAX_FOLDERS = 5000  # stop walking a folder that is clearly not a save folder (a whole drive)
# Never saves, wherever they sit. Longshot 3.1's working copy beside ``save/``: the game writes there first and
# moves a finished save into ``save/`` (Longshot #607, v3.1.0; the v3.1.1 saves page: "Save tools copy only
# save/"). Checked on a copy of a 3.1.1 user folder (work/longshot-311/REPORT.md, "Saves"): reading it picked a
# working-copy slot over the newest real save. Longshot 4's ``modstore`` is not saves either (round 28; built, not
# played).
_NOT_SAVES = frozenset({"save-work", "modstore"})
MAX_SAVE_BYTES = 16 << 20
# Types whose entry value is a file offset rather than the value itself (clawshot.save: Bool, Int, Float, Enum and
# UInt are stored in the pair; Bool64bitKey's offset is checked by the reader).
_INLINE = {save_format.BOOL, save_format.INT, save_format.FLOAT, save_format.ENUM, save_format.UINT, save_format.BOOL64}


def _walk(folder: Path):
    """Slot folders under ``folder`` (itself included), never following links, depth- and size-bounded."""
    stack = [(folder, 0)]
    visited = 0
    while stack:
        current, depth = stack.pop()
        visited += 1
        if visited > MAX_FOLDERS:
            return
        if SLOT.match(current.name):
            yield current
            continue
        if depth >= MAX_DEPTH:
            continue
        try:
            entries = sorted(os.scandir(current), key=lambda e: e.name)
        except OSError:
            continue
        for entry in entries:
            if entry.name.startswith("."):
                continue
            try:
                if not entry.is_dir(follow_symlinks=False) or entry.is_junction():
                    continue
            except OSError:
                continue
            # In an emulator NAND, other games' 16-digit save folders sit beside this game's one; the all-zero
            # system folder above them is kept (sloperina section 1's path). _NOT_SAVES is skipped at any depth.
            name = entry.name.lower()
            if name in _NOT_SAVES or (_TITLE_FOLDER.match(name) and name not in (GAME_SAVE_ID, "0" * 16)):
                continue
            stack.append((Path(entry.path), depth + 1))


def list_slots(folder: str | Path) -> list[dict[str, Any]]:
    """Every ``slot_NN/progress.sav`` under ``folder``, newest first (by the file's mtime, then id).

    Each entry: ``id`` (``slot_NN``, or the folder path relative to ``folder`` when two accounts share a number),
    ``name`` (``slot_NN``), ``number``, ``path`` (of ``progress.sav``), ``mtime_ns`` and ``size``."""
    folder = Path(folder)
    if not folder.is_dir():
        return []
    found = []
    for slot in _walk(folder):
        progress = slot / PROGRESS
        try:
            info = progress.lstat()
        except OSError:
            continue
        if not stat.S_ISREG(info.st_mode):
            continue
        found.append((slot, progress, info))
    names = [slot.name for slot, _, _ in found]
    entries = []
    for slot, progress, info in found:
        relative = slot.relative_to(folder).as_posix() if slot != folder else slot.name
        entries.append(
            {
                "id": slot.name if names.count(slot.name) == 1 else relative,
                "name": slot.name,
                "number": int(SLOT.match(slot.name).group(1)),
                "path": str(progress),
                "mtime_ns": info.st_mtime_ns,
                "size": info.st_size,
            }
        )
    entries.sort(key=lambda e: (-e["mtime_ns"], e["id"]))
    return entries


def choose_slot(slots: list[dict[str, Any]], slot: str | int | None) -> dict[str, Any] | None:
    """The newest slot, or the one ``slot`` names (an id, ``slot_NN`` or the number NN); None when absent."""
    if not slots:
        return None
    if slot is None:
        return slots[0]
    if isinstance(slot, int):
        matches = [s for s in slots if s["number"] == slot]
    else:
        matches = [s for s in slots if s["id"] == slot] or [s for s in slots if s["name"] == slot]
    return matches[0] if len(matches) == 1 else None


def read_complete(data: bytes) -> save_format.Save:
    """Parse ``progress.sav`` bytes and refuse anything a half-written file could be.

    Beyond ``clawshot.save.read`` (magic, table bounds, known sections, the Bool64bitKey list's end): the entry table
    must hold entries, the Bool, Int and Bool64bitKey sections must be there with values, and every offset-valued
    entry (strings, arrays, binaries) must point inside the file, so a header-only or truncated copy never replaces
    a good read."""
    if len(data) > MAX_SAVE_BYTES:
        raise save_format.SaveError(f"{len(data)} bytes, larger than any game save")
    parsed = save_format.read(data)
    for section in (save_format.BOOL, save_format.INT):
        if not parsed.entries.get(section):
            raise save_format.SaveError(f"no {save_format.TYPES[section]} entries: an incomplete save")
    if parsed.save_type is None:
        raise save_format.SaveError("no Bool64bitKey list: an incomplete save")
    for section, entries in parsed.entries.items():
        if section in _INLINE:
            continue
        for value in entries.values():
            if not save_format.HEADER_SIZE <= value < len(data):
                kind = save_format.TYPES[section]
                raise save_format.SaveError(f"a {kind} entry points at 0x{value:x}, past the 0x{len(data):x}-byte file")
    return parsed


def _marks_key(progress_path: str) -> str:
    """The save folder holding a slot's folder (``<save>/<profile>/slot_NN/progress.sav`` -> ``<save>/<profile>``).
    The remake writes each save to the next slot of that folder (seed 212067047, BBender's play on Longshot 3.0.0,
    2026-11-20: slots 05, 01, 00, 02, 03, 04 in six minutes), so a playthrough's marks belong to the folder, not to
    one slot."""
    return str(Path(progress_path).parent.parent)


class TrackerSession:
    """The UI's tracker: one seed, one save folder, the newest (or chosen) slot. Thread-safe.

    ``configure(seed_path, save_folder=None, slot=None, show_locations=False)`` loads the seed and returns
    :meth:`snapshot`. ``snapshot()`` re-reads the save only when its (path, mtime, size) changed; a save that does not
    read completely keeps the previous good state, marked ``status: "stale"`` with a warning.

    Without a ``save_folder`` the seed's own is used and chosen again on every poll
    (:func:`clawshot.tracker.seeds.save_folder`): a tracker started before Play follows the saves Play creates, and
    reads whichever of the seed's Longshot 4 profile and ``user`` folder holds the newest save. One given is kept.

    Snapshot: ``status`` (``unconfigured``, ``error``, ``no_save_folder``, ``waiting``, ``ok``, ``stale``),
    ``state`` (``clawshot.tracker.state.build_state``'s dict, or None), ``slots`` (:func:`list_slots`),
    ``selected_slot`` (an id or None), ``save_folder``, ``seed_path``, ``show_locations``, ``revision`` (grows
    whenever ``state`` changes) and ``warnings``.

    Manual marks (``clawshot.tracker.marks``) apply to the save folder of the last complete read (every slot in it,
    :func:`_marks_key`): :meth:`mark` and
    :meth:`clear_marks` change them, and a check the save now reads as collected or not loses its mark (D8)."""

    def __init__(self, marks: tracker_marks.MarkStore | None = None) -> None:
        self._lock = threading.RLock()
        self._mark_store = marks  # created on first use: tracker-marks.json beside the preferences
        self._seed_id: str | None = None
        self._parsed: save_format.Save | None = None  # the save behind _state, for rebuilding after a mark change
        self._marks_folder: str | None = None  # its save folder: the marks' key (see _marks_key)
        self._configured = False
        self._seed_path: str | None = None
        self._seed: Seed | None = None
        self._logic: tracker_logic.SeedLogic | None = None  # built once per loaded seed
        self._error: str | None = None
        self._given: Path | None = None  # given to configure; None: the seed's own, chosen again on every poll
        self._folder: Path | None = None  # the save folder of the last poll
        self._slot: str | int | None = None
        self._show = False
        self._revision = 0
        self._state: dict[str, Any] | None = None
        self._state_slot: str | None = None
        self._read: tuple[str, int, int] | None = None  # (path, mtime_ns, size) of the save behind _state
        self._bad: tuple[tuple[str, int, int], str] | None = None  # last refused file signature and why

    def configure(
        self,
        seed_path: str | Path,
        save_folder: str | Path | None = None,
        slot: str | int | None = None,
        show_locations: bool = False,
        *,
        check_seed: Callable[[Seed | None], None] | None = None,
    ) -> dict[str, Any]:
        """A check may reject the seed (None on read failure) before any session change or save poll."""
        with self._lock:
            try:
                seed = load_seed(seed_path, resolve_saves=False)
            except (SeedError, OSError) as error:
                seed, message = None, str(error)
            else:
                message = None
            if check_seed is not None:
                check_seed(seed)
            self._configured = True
            self._seed_path = str(seed_path)
            self._slot = slot
            self._show = bool(show_locations)
            self._state = self._read = self._bad = self._state_slot = self._logic = None
            self._parsed = self._marks_folder = None
            self._seed, self._error = seed, message
            self._seed_id = tracker_marks.seed_identity(seed) if seed is not None else None
            given = save_folder if save_folder not in (None, "") else None
            self._given = Path(given).expanduser() if given else None
            self._folder = None
            self._revision += 1
            return self.snapshot()

    def snapshot(self) -> dict[str, Any]:
        with self._lock:
            return copy.deepcopy(self._poll())

    def _base(self, status: str, slots: list[dict[str, Any]], selected: str | None, warnings: list[str]) -> dict:
        return {
            "status": status,
            "state": self._state,
            "slots": slots,
            "selected_slot": selected,
            "save_folder": str(self._folder) if self._folder else None,
            "seed_path": self._seed_path,
            "show_locations": self._show,
            "revision": self._revision,
            "warnings": warnings,
        }

    def _set_state(self, state: dict[str, Any], slot: str | None) -> None:
        if state != self._state or slot != self._state_slot:
            self._state, self._state_slot = state, slot
            self._revision += 1

    def _store(self) -> tracker_marks.MarkStore:
        if self._mark_store is None:
            self._mark_store = tracker_marks.MarkStore()
        return self._mark_store

    def _build(self, parsed: save_format.Save | None, marks_folder: str | None = None) -> dict[str, Any]:
        if self._logic is None:
            self._logic = tracker_logic.SeedLogic(tracker_logic.load_world(self._seed))
        store = self._store() if marks_folder is not None else None
        marked = store.marks(self._seed_id, marks_folder) if store is not None else frozenset()
        skipped = (
            store.marks(self._seed_id, marks_folder, table=tracker_marks.SKIPS) if store is not None else frozenset()
        )
        state = tracker_state.build_state(
            self._seed, parsed, show_locations=self._show, logic=self._logic, marks=marked, skips=skipped
        )
        if store is not None:
            confirmed = [
                check["id"]
                for check in tracker_state.every_check(state)
                if check["id"] in marked and not check.get("markable")  # collected, or an accepted "not" (D4)
            ]
            if confirmed:
                try:
                    store.drop(self._seed_id, marks_folder, confirmed)
                except OSError as error:
                    state["warnings"].append(
                        f"{tracker_marks.WARNING_PREFIX} could not be updated ({type(error).__name__}); the save's "
                        "state is shown, and the marks file is unchanged."
                    )
            if store.warning:
                state["warnings"].append(store.warning)
        return state

    def _marks_target(self) -> str:
        """The save folder marks apply to; refuses when no seed and save slot are read."""
        if self._seed is None or self._seed_id is None:
            raise ValueError("Load a seed before marking checks.")
        if self._marks_folder is None or self._parsed is None or self._state is None:
            raise ValueError("Choose a save slot, and save in the game once, before marking checks.")
        return self._marks_folder

    def mark(self, check: str, marked: bool) -> dict[str, Any]:
        """Mark a check whose save state is unknown (or read by a provisional track flag as not collected) as done
        by hand, or unmark it (D8; spec tracker-auto-checks D4)."""
        with self._lock:
            slot = self._marks_target()
            entry = next((c for c in tracker_state.every_check(self._state) if c["id"] == check), None)
            if entry is None:
                raise ValueError(f"No check {check!r} in this seed.")
            if not entry.get("markable"):
                raise ValueError(f"{entry['label']}: the save already says whether it is collected.")
            self._store().set(self._seed_id, slot, check, marked)
            self._set_state(self._build(self._parsed, slot), self._state_slot)
            return self.snapshot()

    def skip(self, check: str, skipped: bool) -> dict[str, Any]:
        """Skip a check the save reads as not collected (``skippable``), so it leaves the open list, or take the skip
        back. A save read never drops a skip (round 21, plans/rounds/r21-tracker.md)."""
        with self._lock:
            slot = self._marks_target()
            entry = next((c for c in tracker_state.every_check(self._state) if c["id"] == check), None)
            if entry is None:
                raise ValueError(f"No check {check!r} in this seed.")
            if skipped and not entry.get("skippable"):
                raise ValueError(f"{entry['label']}: only a check the save reads as not collected can be skipped.")
            self._store().set(self._seed_id, slot, check, skipped, table=tracker_marks.SKIPS)
            self._set_state(self._build(self._parsed, slot), self._state_slot)
            return self.snapshot()

    def clear_marks(self) -> dict[str, Any]:
        """Remove every mark and skip of this seed and save folder."""
        with self._lock:
            slot = self._marks_target()
            self._store().clear(self._seed_id, slot)
            self._set_state(self._build(self._parsed, slot), self._state_slot)
            return self.snapshot()

    def _no_save(self) -> None:
        """Show the seed with every save value unknown (built once, not on every poll)."""
        if self._state is None or self._state_slot is not None:
            self._read = self._parsed = self._marks_folder = None
            self._set_state(self._build(None), None)

    def _poll(self) -> dict[str, Any]:
        if not self._configured:
            return self._base("unconfigured", [], None, [])
        if self._seed is None:
            return self._base("error", [], None, [self._error or "No seed loaded."])
        if self._given is None:  # the seed's own, chosen again: Play may have made the other one since
            self._folder, slots = tracker_seeds.save_folder(self._seed.root, self._seed.layout)
        else:
            self._folder, slots = self._given, list_slots(self._given)
        if self._folder is None:
            self._no_save()
            return self._base("no_save_folder", [], None, ["Choose the folder your game saves in."])
        chosen = choose_slot(slots, self._slot)
        if chosen is None:
            if self._read is not None and self._slot is None and Path(self._read[0]).parent.is_dir():
                # The newest save vanished mid-write (written by replacing the file); keep what was read from it.
                warning = "The save is being written; showing the last complete read."
                return self._base("stale", slots, self._state_slot, [warning])
            if self._slot is not None and slots:
                warning = f"No single save slot matches {self._slot!r}."
            elif not self._folder.is_dir():
                warning = f"The save folder does not exist yet: {self._folder}"
            else:
                warning = "No save in this folder yet: save in the game to start tracking."
            self._no_save()
            return self._base("waiting", slots, None, [warning])
        signature = (chosen["path"], chosen["mtime_ns"], chosen["size"])
        if signature == self._read:
            return self._base("ok", slots, chosen["id"], [])
        if self._bad is not None and self._bad[0] == signature:
            return self._stale(slots, chosen, self._bad[1])
        try:
            with open(chosen["path"], "rb") as stream:
                data = stream.read(MAX_SAVE_BYTES + 1)
            after = os.stat(chosen["path"])
        except OSError as error:
            return self._stale(slots, chosen, f"the save could not be read ({error.strerror or error})")
        if (after.st_mtime_ns, after.st_size, len(data)) != (chosen["mtime_ns"], chosen["size"], chosen["size"]):
            return self._stale(slots, chosen, "the save changed while it was read")
        try:
            parsed = read_complete(data)
        except save_format.SaveError as error:
            self._bad = (signature, str(error))
            return self._stale(slots, chosen, str(error))
        marks_folder = _marks_key(chosen["path"])
        if marks_folder != self._marks_folder:
            # Play may have copied legacy marks with another MarkStore, including from a separate pack process.
            self._store().reload()
        self._read, self._bad = signature, None
        self._parsed, self._marks_folder = parsed, marks_folder
        self._set_state(self._build(parsed, self._marks_folder), chosen["id"])
        return self._base("ok", slots, chosen["id"], [])

    def _stale(self, slots: list[dict[str, Any]], chosen: dict[str, Any], why: str) -> dict[str, Any]:
        """Keep the last complete read (``stale``), or show the seed alone until one exists (``waiting``)."""
        if self._read is None:
            self._no_save()
            return self._base("waiting", slots, chosen["id"], [f"{chosen['id']}: {why}; waiting for a complete save."])
        return self._base("stale", slots, self._state_slot, [f"{chosen['id']}: {why}; showing the last complete read."])
