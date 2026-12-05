"""Named player presets in presets.json beside paths.json; never in the checkout, a game folder or a seed.

Reads check structure only, never today's option schema, so stale-but-well-formed entries stay loadable for
carry-over reports. An unreadable entry is isolated and kept as stored through every change; an unreadable or
unknown container is never rewritten. Changes are staged and atomically replace the file under the preferences
lock: a failed write leaves the stored and the in-memory collection as they were. Nothing is written implicitly."""

import json
import math
import threading
import tomllib
from contextlib import suppress
from copy import deepcopy
from pathlib import Path
from tempfile import NamedTemporaryFile

from clawshot.app.paths import SOURCE_ROOT
from clawshot.app.preset_words import text

PRESETS_FILE = "presets.json"
FORMAT = 1  # the container's own version, independent of the generator version and CS1
NAME_LIMIT = 80
# Built-in labels (Defaults, Recommended) can never name a saved entry.
RESERVED = frozenset(
    info["label"].casefold()
    for info in tomllib.loads(Path(__file__).with_name("presets.toml").read_text(encoding="utf-8")).values()
)


class PresetExists(ValueError):
    """Saving would replace an entry; ``name`` is its stored spelling, for the overwrite confirmation."""

    def __init__(self, name: str):
        super().__init__(name)
        self.name = name


def _finite(number: str) -> float:
    value = float(number)
    if not math.isfinite(value):
        raise ValueError("non-finite number")
    return value


def _not_json(constant: str):
    raise ValueError(f"{constant} is not JSON")


def _read(path: Path) -> dict:
    """The stored container; FileNotFoundError when there is none, other OSError/ValueError when unreadable."""
    data = json.loads(path.read_text(encoding="utf-8"), parse_constant=_not_json, parse_float=_finite)
    if (
        not isinstance(data, dict)
        or type(data.get("format")) is not int
        or data["format"] != FORMAT
        or not isinstance(data.get("entries"), list)
    ):
        raise ValueError("unknown preset container")
    return data


def _key(name) -> str | None:
    """The collision key of a player-entered name, or None when no entry can have it."""
    if not isinstance(name, str):
        return None
    name = name.strip()
    return name.casefold() if 1 <= len(name) <= NAME_LIMIT else None


def _readable(entry) -> bool:
    """Structure only; unknown keys are retained and option values are not checked against any schema."""
    return (
        isinstance(entry, dict)
        and isinstance(name := entry.get("name"), str)
        and name == name.strip()
        and 1 <= len(name) <= NAME_LIMIT
        and name.casefold() not in RESERVED
        and isinstance(entry.get("generator_version"), str)
        and isinstance(entry.get("values"), dict)
        and isinstance(known := entry.get("known_options"), list)
        and all(isinstance(option, str) for option in known)
        and isinstance(defaults := entry.get("logic_defaults", {}), dict)
        and all(isinstance(key, str) and type(value) is bool for key, value in defaults.items())
    )


def _index(entries: list) -> tuple[dict[str, int], int]:
    """Positions of readable entries by collision key, and how many entries are isolated.

    The first readable spelling of a name wins; a later duplicate is isolated like any unreadable entry."""
    names = {}
    for position, entry in enumerate(entries):
        if _readable(entry):
            names.setdefault(entry["name"].casefold(), position)
    return names, len(entries) - len(names)


class PresetStore:
    """None explicitly means in memory only, like Preferences. ``lock`` is the preferences lock."""

    def __init__(self, path: Path | None, *, lock=None):
        self.lock = threading.RLock() if lock is None else lock
        self.path = Path(path).resolve() if path is not None else None
        if self.path is not None and self.path.is_relative_to(SOURCE_ROOT):
            raise ValueError("Clawshot's configuration folder must be outside its source folder.")
        self._data = {"format": FORMAT, "entries": []}
        self._writable = True
        if self.path is not None:
            try:
                self._data = _read(self.path)
            except FileNotFoundError:
                pass
            except (OSError, ValueError, RecursionError):
                self._writable = False  # keep the original: list nothing and refuse every change
        self._names, isolated = _index(self._data["entries"])
        self.warning = text("read_error") if isolated or not self._writable else ""

    def entries(self) -> list[dict]:
        """Readable entries' summaries, sorted by case-folded name."""
        with self.lock:
            entries = self._data["entries"]
            return [
                {"name": entries[position]["name"], "generator_version": entries[position]["generator_version"]}
                for _, position in sorted(self._names.items())
            ]

    def get(self, name: str) -> dict:
        with self.lock:
            return deepcopy(self._data["entries"][self._position(name)])

    def save(self, name: str, record: dict, *, overwrite: bool = False) -> dict:
        """Store ``record`` (generator_version, values, known_options) under the trimmed ``name``.

        A case-insensitive collision raises PresetExists unless ``overwrite``; ``overwrite`` of an entry that is
        no longer saved raises the missing-entry ValueError. Returns the stored record as a reload would read it."""
        key = _key(name)
        if key is None:
            raise ValueError(text("name_error"))
        if key in RESERVED:
            raise ValueError(text("reserved"))
        try:  # JSON-native and finite; tuples become lists so memory matches the next launch
            entry = json.loads(json.dumps(record | {"name": name.strip()}, allow_nan=False))
        except (TypeError, ValueError, RecursionError) as error:
            raise ValueError(text("write_error")) from error
        if not _readable(entry):
            raise ValueError(text("write_error"))
        with self.lock:
            entries = list(self._data["entries"])
            position = self._names.get(key)
            if position is None:
                if overwrite:
                    raise ValueError(text("missing"))
                entries.append(entry)
            elif overwrite:
                entries[position] = entry
            else:
                raise PresetExists(entries[position]["name"])
            self._replace(entries)
            return deepcopy(entry)

    def delete(self, name: str) -> None:
        with self.lock:
            position = self._position(name)
            entries = self._data["entries"]
            self._replace(entries[:position] + entries[position + 1 :])

    def _position(self, name) -> int:
        """A plain ValueError when absent: the server maps LookupError to an unknown endpoint."""
        position = self._names.get(_key(name))
        if position is None:
            raise ValueError(text("missing"))
        return position

    def _replace(self, entries: list) -> None:
        """Persist the staged entries with all other stored keys, then adopt them; a failure changes nothing."""
        if not self._writable:
            raise OSError(text("write_error"))
        data = self._data | {"entries": entries}
        if self.path is not None:
            self._write(data)
        self._data = data
        self._names, isolated = _index(entries)
        self.warning = text("read_error") if isolated else ""

    def _write(self, data: dict) -> None:
        temporary = None
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                newline="\n",
                dir=self.path.parent,
                prefix=".presets-",
                suffix=".tmp",
                delete=False,
            ) as stream:
                temporary = Path(stream.name)
                json.dump(data, stream, allow_nan=False, sort_keys=True, indent=2)
                stream.write("\n")
            temporary.replace(self.path)
            temporary = None
        except OSError as error:
            raise OSError(text("write_error")) from error
        finally:
            if temporary is not None:
                with suppress(OSError):
                    temporary.unlink(missing_ok=True)
