"""English-only no-spoil clauses and family-scoped Cucco acquisition wording.

The marks contain source fingerprints and character spans, never native message text.
Edits stay within text parts: voice, colour, page, choice and dynamic-field tags survive.
"""

import hashlib
import tomllib
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from pathlib import Path

from clawshot.formats import msbt, sarc
from clawshot.patch import text
from clawshot.patch.plan import PatchError
from clawshot.patch.write import FileChanges

MARKS = Path(__file__).with_name("trade_text.toml")
LANGUAGES = ("USen", "EUen")


@dataclass(frozen=True)
class Edit:
    part: int
    start: int
    length: int
    text: str


@dataclass(frozen=True)
class Line:
    file: str
    label: str
    fingerprint: str
    edits: tuple[Edit, ...]


def fingerprint(parts: list[msbt.Part]) -> str:
    """Pin text and every tag, including boundaries used by the part-local marks."""
    return hashlib.sha256(msbt.encode_text(parts)).hexdigest()[:16]


def load(*, family: str | None = None) -> tuple[Line, ...]:
    data = tomllib.loads(MARKS.read_text(encoding="utf-8"))
    return tuple(
        Line(
            row["file"],
            row["label"],
            row["fingerprint"],
            tuple(Edit(*edit["at"], edit["with"]) for edit in row["replace"]),
        )
        for row in data["line"]
        if row.get("family") == family
    )


def archive_transform(lines: Sequence[Line]) -> Callable[[bytes], bytes]:
    def transform(data: bytes) -> bytes:
        files = sarc.read(data)
        documents: dict[str, msbt.Msbt] = {}
        edits: dict[str, dict[str, list[msbt.Part]]] = {}
        for line in lines:
            if line.file not in files:
                raise PatchError(f"trade text: missing {line.file}")
            if line.file not in documents:
                documents[line.file] = msbt.read(files[line.file])
            document = documents[line.file]
            if line.label not in document.messages:
                raise PatchError(f"trade text: missing {line.file}:{line.label}")
            original = document.messages[line.label]
            actual = fingerprint(original)
            if actual != line.fingerprint:
                raise PatchError(f"trade text: changed {line.file}:{line.label}, fingerprint {actual}")
            parts = list(original)
            previous = None
            for edit in sorted(line.edits, key=lambda edit: (edit.part, edit.start), reverse=True):
                if not 0 <= edit.part < len(parts) or not isinstance(parts[edit.part], str):
                    raise PatchError(f"trade text: mark targets a tag or missing part in {line.file}:{line.label}")
                part = parts[edit.part]
                end = edit.start + edit.length
                if not 0 <= edit.start < end <= len(part) or (
                    previous is not None and previous[0] == edit.part and end > previous[1]
                ):
                    raise PatchError(f"trade text: invalid/overlapping span in {line.file}:{line.label}")
                parts[edit.part] = part[: edit.start] + edit.text + part[end:]
                previous = (edit.part, edit.start)
            edits.setdefault(line.file, {})[line.label] = parts
        return text.edit_messages(edits)(data)

    return transform


def changes(*, family: str | None = None) -> FileChanges:
    """Only the two English archives; the caller gates no-spoil or one selected Cucco family."""
    transform = archive_transform(load() if family is None else load(family=family))
    return {text.archive_path(language): transform for language in LANGUAGES}
