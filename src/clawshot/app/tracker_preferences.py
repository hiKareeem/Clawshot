"""Tracker-only choices beside paths.json. Access is serialized by the tracker controller."""

import json
import re
from contextlib import suppress
from pathlib import Path
from tempfile import NamedTemporaryFile


def _checks(value):
    return (
        isinstance(value, dict)
        and set(value) == {"age", "show", "hide_finished", "collapsed"}
        and value["age"] in ("either", "save", "child", "adult")
        and value["show"] in ("all", "open", "logic")
        and type(value["hide_finished"]) is bool
        and isinstance(value["collapsed"], list)
        and all(isinstance(name, str) and name for name in value["collapsed"])
    )


def _selection(value):
    return (
        isinstance(value, dict)
        and set(value) == {"seed", "save_folder", "slot", "identity"}
        and isinstance(value["seed"], str)
        and all(value[key] is None or isinstance(value[key], str) for key in ("save_folder", "slot"))
        and isinstance(value["identity"], str)
        and re.fullmatch("[0-9a-f]{64}", value["identity"])
    )


class TrackerPreferences:
    def __init__(self, paths: Path | None):
        self.path = paths.with_name("tracker.json") if paths else None
        self.checks = {"age": "either", "show": "all", "hide_finished": False, "collapsed": []}
        self.reopen = False
        self.last = None
        self.warning = ""
        if self.path is None:
            return
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
            if (
                not isinstance(data, dict)
                or set(data) != {"checks", "reopen", "last"}
                or not _checks(data["checks"])
                or type(data["reopen"]) is not bool
                or (data["last"] is not None and not (data["reopen"] and _selection(data["last"])))
            ):
                raise ValueError("Invalid tracker preferences")
            self.checks, self.reopen, self.last = data["checks"], data["reopen"], data["last"]
        except FileNotFoundError:
            pass
        except (OSError, ValueError, RecursionError):
            self.warning = "Clawshot couldn't read tracker.json, so changes will last only until you close the app."
            self.path = None  # Do not overwrite an unreadable or newer file.

    def change(self, body, selection):
        if set(body) == {"checks"} and _checks(body["checks"]):
            self.checks = body["checks"]
        elif set(body) == {"reopen"} and type(body["reopen"]) is bool:
            self.reopen = body["reopen"]
            self.last = selection if self.reopen else None
        else:
            raise ValueError("Choose valid tracker preferences.")
        self._save()

    def remember(self, selection):
        if self.reopen and self.last != selection:
            self.last = selection
            self._save()

    def _save(self):
        if self.path is None:
            return
        temporary = None
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with NamedTemporaryFile("w", encoding="utf-8", dir=self.path.parent, prefix=".tracker-", delete=False) as f:
                temporary = Path(f.name)
                json.dump(
                    {"checks": self.checks, "reopen": self.reopen, "last": self.last}, f, indent=2, sort_keys=True
                )
                f.write("\n")
            temporary.replace(self.path)
            temporary = None
            self.warning = ""
        except OSError:
            self.warning = "Clawshot couldn't save your tracker preferences for next time."
        finally:
            if temporary is not None:
                with suppress(OSError):
                    temporary.unlink(missing_ok=True)
