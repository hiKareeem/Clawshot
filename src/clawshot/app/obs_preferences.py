"""The stable OBS link's preferences in obs.json beside paths.json, and the profile's OS-held ownership lock.

obs.json holds only the preferred loopback port, a 256-bit OBS-only read token and the OBS appearance choices:
never the app's own token, a seed, a save, a game path or generated output. Released versions never read it. A
missing file means first use; an unreadable or unknown file is kept exactly as stored until the player confirms a
reset. Nothing is written implicitly: a write is staged and atomically replaces the file, and a failed write leaves
the stored and the adopted values as they were. Only the window holding the profile's ownership lock writes it."""

import base64
import json
import os
import secrets
from contextlib import suppress
from copy import deepcopy
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Self

from clawshot.app.obs_words import text
from clawshot.app.paths import SOURCE_ROOT
from clawshot.app.updates import _lock_reservation as try_lock

OBS_FILE = "obs.json"
OWNER_FILE = "obs.lock"  # held by the OS for this preferences profile, never deleted or cleaned up
FORMAT = 1  # the container's own version, independent of the app and generator versions
DEFAULT_PORT = 27345
PORTS = range(1024, 65536)
TOKEN_BYTES = 32
# The OBS page's sections in drawing order (tracker.js TRACKER_SECTIONS) and its dungeon-name modes.
TRACKER_SECTIONS = ("dungeons", "collection", "items", "songs", "rewards", "areas")
NAME_MODES = ("full", "short", "none")
COLUMNS = ("", *(str(count) for count in range(1, 9)))  # "" is Auto: 4 with item labels, 6 without
DEFAULT_LAYOUT = {
    "transparent": False,
    "icons": True,
    "labels": False,
    "columns": "",
    "names": "short",
    "sections": ["dungeons", "collection", "items", "rewards"],
}
KEYS = frozenset({"format", "port", "token", "layout"})
NEW, READY, UNREADABLE = "new", "ready", "unreadable"


def valid_port(value) -> int:
    if type(value) is not int or value not in PORTS:
        raise ValueError(text("invalid_port"))
    return value


def valid_layout(value) -> dict:
    """An exact copy of a complete appearance, or ValueError: no partial layouts, coercion or unknown names."""
    if type(value) is not dict or set(value) != set(DEFAULT_LAYOUT):
        raise ValueError(text("write_error"))
    sections = value["sections"]
    if (
        any(type(value[key]) is not bool for key in ("transparent", "icons", "labels"))
        or type(value["columns"]) is not str
        or value["columns"] not in COLUMNS
        or type(value["names"]) is not str
        or value["names"] not in NAME_MODES
        or type(sections) is not list
        or not all(type(name) is str for name in sections)
        or not sections
        or sections != [name for name in TRACKER_SECTIONS if name in sections]  # known, once each, drawing order
    ):
        raise ValueError(text("write_error"))
    return deepcopy(value)


def new_token() -> str:
    return secrets.token_urlsafe(TOKEN_BYTES)


def valid_token(value) -> bool:
    """Exactly what new_token makes: the canonical unpadded URL-safe Base64 of 32 bytes."""
    if type(value) is not str or not value.isascii() or len(value) != 43:
        return False
    try:
        raw = base64.urlsafe_b64decode(value + "=")
    except ValueError:
        return False
    return len(raw) == TOKEN_BYTES and base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=") == value


def read(path: Path) -> dict:
    """The stored preferences; FileNotFoundError when there are none, other OSError/ValueError when unreadable."""
    data = json.loads(path.read_text(encoding="utf-8"))
    if (
        type(data) is not dict
        or set(data) != KEYS
        or type(data["format"]) is not int
        or data["format"] != FORMAT
        or type(data["port"]) is not int
        or data["port"] not in PORTS
        or not valid_token(data["token"])
    ):
        raise ValueError("unknown OBS preferences")
    return data | {"layout": valid_layout(data["layout"])}


def write(path: Path, data: dict) -> None:
    temporary = None
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            newline="\n",
            dir=path.parent,
            prefix=".obs-",
            suffix=".tmp",
            delete=False,
        ) as stream:
            temporary = Path(stream.name)
            json.dump(data, stream, sort_keys=True, indent=2)
            stream.write("\n")
        temporary.replace(path)
        temporary = None
    except OSError as error:
        raise OSError(text("write_error")) from error
    finally:
        if temporary is not None:
            with suppress(OSError):
                temporary.unlink(missing_ok=True)


class OwnerLock:
    """This process manages the profile's stable OBS link while it holds the lock. Never waits; the OS releases it
    when the stream closes or the process exits, so a stale file never blocks the next owner."""

    def __init__(self, stream):
        self.stream = stream

    @classmethod
    def acquire(cls, path: Path) -> Self | None:
        """The held lock, or None while another window (or another manager in this process) holds it."""
        path.parent.mkdir(parents=True, exist_ok=True)
        stream = os.fdopen(os.open(path, os.O_RDWR | os.O_CREAT, 0o600), "r+b", buffering=0)
        try:
            if try_lock(stream):
                return cls(stream)
        except BaseException:
            stream.close()
            raise
        stream.close()
        return None

    def release(self) -> None:
        try:
            if os.name == "nt":
                import msvcrt

                # Windows may unlock a closed handle's range only later; unlock now so a restart can own it at once.
                with suppress(OSError):
                    self.stream.seek(0)
                    msvcrt.locking(self.stream.fileno(), msvcrt.LK_UNLCK, 1)
        finally:
            self.stream.close()


class ObsPreferences:
    """None explicitly means in memory only, like Preferences: nothing is read or written and the values adopted by
    ``save`` last for this process."""

    def __init__(self, path: Path | None):
        self.path = Path(path).resolve() if path is not None else None
        if self.path is not None and self.path.is_relative_to(SOURCE_ROOT):
            raise ValueError("Clawshot's configuration folder must be outside its source folder.")
        self._adopt(NEW, DEFAULT_PORT, None, DEFAULT_LAYOUT)

    @property
    def owner_path(self) -> Path:
        return self.path.with_name(OWNER_FILE)

    def load(self) -> None:
        """Adopt the stored file; never writes. An unreadable file is reported and kept as stored."""
        if self.path is None:
            return
        try:
            data = read(self.path)
        except FileNotFoundError:
            self._adopt(NEW, DEFAULT_PORT, None, DEFAULT_LAYOUT)
        except (OSError, ValueError, RecursionError):
            self._adopt(UNREADABLE, DEFAULT_PORT, None, DEFAULT_LAYOUT)
        else:
            self._adopt(READY, data["port"], data["token"], data["layout"])

    def save(self, port: int, token: str, layout: dict) -> None:
        """Persist complete preferences, then adopt them; OSError(write_error) changes nothing."""
        data = {"format": FORMAT, "port": port, "token": token, "layout": deepcopy(layout)}
        if self.path is not None:
            write(self.path, data)
        self._adopt(READY, port, token, layout)

    def _adopt(self, status, port, token, layout) -> None:
        self.status, self.port, self.token, self.layout = status, port, token, deepcopy(layout)
