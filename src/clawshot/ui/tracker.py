"""Small HTTP-facing tracker controller; saves and icon parsing live in the headless package."""

import hashlib
import json
import threading
from pathlib import Path

from clawshot.app.library import inspect_seed
from clawshot.app.paths import absolute_path
from clawshot.app.tracker_preferences import TrackerPreferences
from clawshot.generate.names import rupee_labels
from clawshot.tracker.icons import IconCache, icon_id
from clawshot.tracker.saves import TrackerSession
from clawshot.ui.obs_projection import project_obs

# Presentation only: the generic dungeon actors already have runtime-decodable UI/Tex/Icon files.
DUNGEON_ICONS = {
    "small_key": "Item_Dungeon_SmallKey",
    "boss_key": "Item_Dungeon_BossKey",
    "map": "Item_Dungeon_Map",
    "compass": "Item_Dungeon_Compass",
}


def _label_rupees(state):
    """Only reorder the matching slots in the app's snapshot copy, before Checks sorts by priority."""
    labels = rupee_labels()
    for group in ("areas", "vanilla_areas"):
        for area in state.get(group, ()):
            checks = area.get("checks", ())
            slots = [i for i, row in enumerate(checks) if row.get("id") in labels]
            if not slots:
                continue
            by_id = {checks[i]["id"]: checks[i] for i in slots}
            ordered = (key for key in labels if key in by_id)
            for index, key in zip(slots, ordered, strict=True):
                row = by_id[key]
                row["label"] = labels[key]
                checks[index] = row


class TrackerController:
    def __init__(self, app=None):
        self.session = TrackerSession()
        self.lock = threading.RLock()
        self.source = ""
        self.update = ""  # the remembered separate update, "" when the dump holds it
        self.icons = None
        self.icon_warning = ""
        self.allowed_icons = set()
        self.preferences = TrackerPreferences(app.preferences.path if app else None)
        self.selection = None
        self.reopen_warning = ""
        if self.preferences.last:
            self._reopen(app, self.preferences.last)

    def _reopen(self, app, last):
        try:
            self.configure(app, last, reopening=True)
        except (OSError, ValueError, RecursionError):
            self.session = TrackerSession()
            self.allowed_icons.clear()
            self.selection = None
            self.preferences.remember(None)
            self.reopen_warning = "Clawshot couldn't open your last seed, so choose a seed to track."

    def choices(self):
        with self.lock:
            return {
                "checks": self.preferences.checks,
                "reopen": self.preferences.reopen,
                "warning": self.preferences.warning,
                "reopen_warning": self.reopen_warning,
                "selection": self.selection and {key: self.selection[key] for key in ("seed", "save_folder", "slot")},
            }

    def configure(self, app, body, *, reopening=False, before_switch=None):
        show_locations = body.get("show_locations", False)
        if type(show_locations) is not bool or (show_locations and body.get("confirmed") is not True):
            raise ValueError("Confirm that showing spoilers reveals unvisited rewards and entrance connections.")
        seed = body.get("seed")
        if seed is None:
            result = app.result_for({})
            if not result:
                raise ValueError("Choose a seed output folder, or choose a seed in My seeds first.")
            seed = result["output"]
        seed = absolute_path(seed, "Seed output", allow_links=True)
        folder = body.get("save_folder")
        if folder is not None:
            folder = absolute_path(folder, "Save folder", allow_links=True)
            if not folder.is_dir():
                raise ValueError("Choose an existing save folder.")
        slot = body.get("slot")
        if slot is not None and (not isinstance(slot, str) or not slot):
            raise ValueError("Choose a listed save slot, or newest slot.")
        selection = None

        def check_seed(loaded):
            # Use the same parsed bytes for validation and tracking. A poll can retire hand marks.
            nonlocal selection
            if before_switch is not None:
                before_switch(loaded)
            if loaded is None:
                if reopening:
                    raise ValueError("The tracked seed could not be loaded.")
                return  # Manual Track seed reports the reader's error in the usual way.
            metadata = loaded.metadata
            identity = [loaded.layout, loaded.spoiler_sha256, metadata["output_sha256"]]
            selection = {
                "seed": str(loaded.root if loaded.layout == "ui" else seed),
                "save_folder": str(folder) if folder else None,
                "slot": slot,  # None follows newest; never pin the slot the poll happened to find.
                "identity": hashlib.sha256(json.dumps(identity).encode()).hexdigest(),
            }
            if not reopening:
                return
            if selection != body:
                raise ValueError("The tracked seed has changed.")
            if loaded.layout == "ui":
                entry = inspect_seed(loaded.root)
                if not entry["playable"] or any(
                    entry[key] != metadata[key] for key in ("seed", "settings_string", "output_sha256")
                ):
                    raise ValueError("The seed doesn't match its information file.")

        with self.lock:
            data = self.session.configure(
                seed, save_folder=folder, slot=slot, show_locations=show_locations, check_seed=check_seed
            )
            saved = app.preferences.snapshot()
            source, update = saved.get("dump", ""), saved.get("update", "")
            if (source, update) != (self.source, self.update):
                self.source, self.update, self.icons, self.icon_warning = source, update, None, ""
            self.reopen_warning = ""
            if data["state"] is not None:
                self.selection = selection
                if not reopening:
                    self.preferences.remember(selection)
            return self.snapshot() | {"preferences_warning": self.preferences.warning}

    def snapshot(self, *, obs=False):
        with self.lock:
            data = self.session.snapshot()
            state = data.get("state")
            self.allowed_icons = set()
            if (state or {}).get("dungeons"):
                state["dungeon_icons"] = dict(DUNGEON_ICONS)
                self.allowed_icons.update(DUNGEON_ICONS.values())
            for group in ("items", "songs", "rewards"):
                for cell in (state or {}).get(group, []):
                    actor = cell.get("icon")
                    if actor and icon_id(actor) is not None:
                        self.allowed_icons.add(actor)
                    else:
                        cell["icon"] = None  # No file exists for songs/rewards: ordinary text fallback, not an error.
            identity = (state or {}).get("identity", {})
            if identity.get("status") == "consistent":
                data.setdefault("warnings", []).append(
                    "Save flag layout is consistent, but this does not prove seed identity."
                )
            if self.icon_warning:
                data.setdefault("warnings", []).append(self.icon_warning)
            if obs:
                # OBS is permanently spoiler-free even while the app's explicit spoiler mode is enabled.
                data["show_locations"] = False
                if state is not None:
                    state["show_locations"] = False
                    state.pop("logic", None)  # in-logic and manual marks stay in the app tab (D13)
                    state.pop("vanilla_areas", None)  # so do the vanilla pick-ups (D19, 8.7)
                    state.pop("entrances", None)
                for area in (state or {}).get("areas", []):
                    area.pop("checks", None)
                    area.pop("marked", None)
                    area.pop("skipped", None)
                    area.pop("in_logic", None)
                    area.pop("restock", None)
                data.pop("save_folder", None)
                data.pop("slots", None)
                data.pop("save_path", None)
                # No warnings at all in OBS (seed identity, read problems, marks file): they stay in the app.
                data["warnings"] = []
                if state is not None:
                    state["warnings"] = []
            elif state is not None:
                _label_rupees(state)
            return data

    def mark(self, body):
        """Mark a check the save cannot read as done by hand, or skip a check it reads as not collected
        (``kind: "skip"``), or take either back (POST ``tracker-mark``)."""
        check, marked, kind = body.get("check"), body.get("marked"), body.get("kind", "done")
        if not isinstance(check, str) or not check or type(marked) is not bool:
            raise ValueError("Name a check and whether it is marked done.")
        if kind not in ("done", "skip"):
            raise ValueError("A mark's kind is done or skip.")
        with self.lock:
            (self.session.skip if kind == "skip" else self.session.mark)(check, marked)
            return self.snapshot()

    def clear_marks(self, body):
        """Remove every manual mark of this seed and save folder (POST ``tracker-clear-marks``, after confirmation)."""
        if body.get("confirmed") is not True:
            raise ValueError("Confirm clearing every manual mark of this seed and save folder.")
        with self.lock:
            self.session.clear_marks()
            return self.snapshot()

    def icon(self, actor):
        with self.lock:
            if actor not in self.allowed_icons or not self.source:
                return None
            if self.icons is None:
                self.icons = IconCache(Path(self.source), update=Path(self.update) if self.update else None)
            path = self.icons.get(actor)
            if path is None:
                self.icon_warning = "Some local icons are unavailable; text labels remain complete."
                return None
            return path.read_bytes()

    def obs_snapshot(self):
        """The persistent read credential gets a positive whitelist, never the app's broad snapshot."""
        return project_obs(self.snapshot(obs=True))


def call(app, method, route, body):
    if method == "POST" and route == "tracker-preferences":
        with app.tracker.lock:
            app.tracker.preferences.change(body, app.tracker.selection)
            return {"warning": app.tracker.preferences.warning}
    if method == "POST" and route == "tracker-configure":
        return app.tracker.configure(app, body)
    if method == "POST" and route == "tracker-mark":
        return app.tracker.mark(body)
    if method == "POST" and route == "tracker-clear-marks":
        return app.tracker.clear_marks(body)
    if method == "GET" and route == "tracker":
        return app.tracker.snapshot()
    if method == "POST" and route == "tracker-browse":
        if app.chooser is None:
            raise ValueError("Path dialogs are disabled in --no-open; paste a path instead.")
        kind = body.get("kind")
        if kind not in ("seed", "save"):
            raise ValueError("Choose a seed or save folder.")
        path = app.chooser("tracker-" + kind, None)
        if path is not None:
            path = absolute_path(str(path), "Selected folder", allow_links=True)
            if not path.is_dir():
                raise ValueError("Choose an existing folder.")
        return {"path": str(path) if path is not None else None}
    raise LookupError("Unknown tracker endpoint")
