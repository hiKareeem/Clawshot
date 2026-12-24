"""NPC lines that name a gift's item say the item the seed gives there (spec event-items 1.4, plan task 5.6).

``event_marks.toml`` holds BBender's hand-read marks (``plans/event-items.md``, "Hand-read marks", 2026-11-27): for
each line in scope, its check, and per language the characters naming the vanilla item as ``[start, length]`` in the
line's :func:`raw_text`, plus a :func:`fingerprint` of that text. When a check's item changes, each language's marked
characters are cut and the given item's name (:func:`clawshot.patch.text.item_name`, grammar tags included) is put
in, always the same form and with no grammar fixed around it (decision 5.6, BBender 2026-11-25). A language without
marks keeps its line (it names the item in an earlier box, or nowhere). The repository keeps no game text (AGENTS.md
rule 1): the marks are positions; ``tools/event_marks`` converts the reading sheets, kept outside, into them.

The Bowling bag-capacity lines use a full prize announcement instead: the unchanged marks and fingerprint
guard the native input, but no description of the original prize carries over.

A line whose text in the dump is not the one marked (its fingerprint differs: a game update changed it) is refused
with :class:`PatchError`, never guessed at.
"""

import hashlib
import tomllib
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass, replace
from itertools import chain
from pathlib import Path

from clawshot.formats import msbt, sarc, zsdic
from clawshot.formats.msbt import Part
from clawshot.patch import big_poes, fishing, talon, text
from clawshot.patch.plan import PatchError
from clawshot.patch.write import FileChanges
from clawshot.progressive import CHAINS
from clawshot.world import merchants

MARKS_TOML = Path(__file__).with_name("event_marks.toml")
FIELDS = {"check", "item", "file", "label", "marks"}
# A word with its declined forms: a grammar tag whose parameters are (u16 byte length, UTF-8 text) per form; "0"
# marks a form the language does not have. The game shows the first form; Polish and some German names are only this.
FORMS_TAG = (201, 10)
# The grammar tag a language puts before a name (its gender and number); it belongs to the word that follows.
GENDER_TAG = (201, 0)
FINGERPRINT_SIZE = 16  # hex digits of the sha256 of the raw text
_PRIZE_WORDING = {
    "CNzh": ("奖品：", "。"),
    "EUde": ("Gewinn: ", "."),
    "EUen": ("Prize: ", "."),
    "EUes": ("Premio: ", "."),
    "EUfr": ("Récompense : ", "."),
    "EUit": ("Premio: ", "."),
    "EUnl": ("Prijs: ", "."),
    "EUpl": ("Nagroda: ", "."),
    "EUru": ("Приз: ", "."),
    "JPja": ("賞品：", "。"),
    "KRko": ("상품: ", "."),
    "TWzh": ("獎品：", "。"),
    "USen": ("Prize: ", "."),
    "USes": ("Premio: ", "."),
    "USfr": ("Récompense : ", "."),
    "USpt": ("Prêmio: ", "."),
}

# Merchants whose first sale is a shuffled check and who return to their native sale afterwards (main's merchant
# sales: gifts.MERCHANT_SHOPS and gifts.GRANNY_CHECK). Both sales speak the same messages, so a renamed offer would
# keep naming the shuffled item on every repeat sale: their marks wait, like decision D's re-offers (Claude,
# 2026-11-28, rebase onto main; for BBender to confirm).
REPEAT_SALES = frozenset(merchants.PRICES)
# Talon's Cucco game (main's talon.py): with a moved prize, his first-prize lines (Talk_09_2, Talk_29) are main's
# neutral lines (its D26), and his repeat prize (Talk_11, Talk_56) and milk sale (Talk_57) still give milk. None of
# the five marked lines names the given item any more, so their marks wait (Claude, 2026-11-28, rebase onto main;
# for BBender to confirm; naming the item in the first-prize lines instead is a question for the maintainers).
WRITTEN_ELSEWHERE = frozenset({talon.CHECK})

Message = tuple[str, str]  # (message file in the archive, label)
Span = tuple[int, int]  # (start, length) in the raw text


@dataclass(frozen=True)
class Marks:
    fingerprint: str  # of the language's raw text the marks were read on
    spans: tuple[Span, ...]  # in the raw text, sorted, not overlapping


@dataclass(frozen=True)
class Line:
    check: str  # the check whose item the marked words name (a placement key; see tools/event_marks)
    item: str  # the vanilla item actor(s) the words name, "|" between a progressive pair (a record; not read)
    file: str  # "EventFlowMsg/<name>.msbt"
    label: str
    marks: Mapping[str, Marks]  # language -> its marks; a language without marks keeps its line
    template: str | None = None  # "prize" announces the given name without any of the original sentence


def _form(tag: msbt.Tag) -> str:
    """The word a declined-forms tag shows: its first form."""
    size = int.from_bytes(tag.params[:2], "little")
    return tag.params[2 : 2 + size].decode("utf-8")


def _is(part: Part, kind: tuple[int, int]) -> bool:
    return isinstance(part, msbt.Tag) and (part.group, part.type) == kind


def units(parts: Sequence[Part]) -> list[tuple[int, int, int]]:
    """(part index, start, end) in the raw text for each text part and each declined-forms tag (its first form's
    characters); other tags take no room."""
    out, at = [], 0
    for index, part in enumerate(parts):
        if isinstance(part, str):
            size = len(part)
        elif _is(part, FORMS_TAG):
            size = len(_form(part))
        else:
            continue
        out.append((index, at, at + size))
        at += size
    return out


def raw_text(parts: Sequence[Part]) -> str:
    """The line as the marks count it: its text parts as they are and each declined-forms tag as its first form (the
    word the game shows), other tags left out. Positions are Python string indices (code points)."""
    return "".join(
        part if isinstance(part, str) else _form(part)
        for part in parts
        if isinstance(part, str) or _is(part, FORMS_TAG)
    )


def _fingerprint(raw: str) -> str:
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:FINGERPRINT_SIZE]


def fingerprint(parts: Sequence[Part]) -> str:
    return _fingerprint(raw_text(parts))


def collapse(raw: str) -> tuple[str, list[int]]:
    """``raw`` with whitespace collapsed to single spaces and trimmed (the text the marks were read on), and for each
    of its characters the index in ``raw`` it comes from (a space: the first of its whitespace run)."""
    out: list[str] = []
    where: list[int] = []
    pending = -1
    for index, char in enumerate(raw):
        if char.isspace():
            if pending < 0:
                pending = index
            continue
        if pending >= 0 and out:
            out.append(" ")
            where.append(pending)
        pending = -1
        out.append(char)
        where.append(index)
    return "".join(out), where


def locate(raw: str, span: str, occurrence: int) -> Span | None:
    """The ``occurrence``-th (from 1) place of ``span`` in the collapsed ``raw``, as (start, length) in ``raw``."""
    collapsed, where = collapse(raw)
    at = -1
    for _ in range(occurrence):
        at = collapsed.find(span, at + 1)
        if at < 0:
            return None
    start, end = where[at], where[at + len(span) - 1] + 1
    return start, end - start


def apply_marks(parts: Sequence[Part], marks: Sequence[tuple[int, int, Sequence[Part]]]) -> list[Part]:
    """``parts`` with each (start, length, given) mark's raw-text characters replaced by ``given``, right to left.

    A text part loses the marked characters; a declined-forms tag touched by a mark goes whole. The gender tags
    (201/0) right before such a tag, or right before a mark that starts a text part, go too: they are the cut name's
    (the name as the item stores it), and ``given`` brings its own. Other tags inside a mark stay (a highlight around
    the name), and ``given`` goes where the mark's last character was, so it sits inside the name's highlight."""
    ordered = sorted(marks, key=lambda m: m[0], reverse=True)
    for (start, length, _), (next_start, *_rest) in zip(ordered[1:], ordered, strict=False):
        if start + length > next_start:
            raise PatchError(f"marks at {start} and {next_start} overlap")
    out = list(parts)
    for start, length, given in ordered:
        out = _cut(out, start, start + length, given)
    return msbt.normalized(out)


def _cut(parts: list[Part], start: int, end: int, given: Sequence[Part]) -> list[Part]:
    touched = [(index, s, e) for index, s, e in units(parts) if s < end and e > start]
    if end <= start or not touched or touched[0][1] > start or touched[-1][2] < end:
        raise PatchError(f"mark {start}+{end - start} is outside the line's text")
    last = touched[-1][0]
    drop: set[int] = set()
    first, first_start, _ = touched[0]
    heads = [index for index, _, _ in touched if not isinstance(parts[index], str)]
    if first_start == start:
        heads.append(first)  # the mark starts a name: the gender tags right before it are that name's
    for head in heads:
        if not isinstance(parts[head], str):
            drop.add(head)
        before = head - 1
        while before >= 0 and _is(parts[before], GENDER_TAG):
            drop.add(before)
            before -= 1
    spans = {index: (s, e) for index, s, e in touched}
    out: list[Part] = []
    for index, part in enumerate(parts):
        if index in spans and isinstance(part, str):
            s, e = spans[index]
            out.append(part[: max(0, start - s)])
            if index == last:
                out += [*given, part[end - s :]]
        elif index in drop:
            if index == last:
                out += list(given)
        else:
            out.append(part)
    return out


def _span(value: object) -> Span:
    if not (isinstance(value, list) and len(value) == 2 and all(type(v) is int for v in value)):
        raise PatchError(f"mark {value!r}: expected [start, length]")
    start, length = value
    if start < 0 or length < 1:
        raise PatchError(f"mark {value!r}: start must be >= 0 and length >= 1")
    return start, length


def loads(data: str) -> tuple[Line, ...]:
    out = []
    for entry in tomllib.loads(data).get("line", []):
        if entry.keys() - {"template"} != FIELDS or not all(
            isinstance(entry[k], str) and entry[k] for k in FIELDS - {"marks"}
        ):
            raise PatchError(f"event line {entry!r}: needs {sorted(FIELDS)}, each but marks a non-empty string")
        where = f"{entry['file']}:{entry['label']} ({entry['check']})"
        template = entry.get("template")
        if template is not None and template != "prize":
            raise PatchError(f"{where}: unsupported template {template!r}")
        if not isinstance(entry["marks"], dict) or not entry["marks"]:
            raise PatchError(f"{where}: marks must map languages to their marks")
        marks = {}
        for language, value in sorted(entry["marks"].items()):
            if set(value) != {"fingerprint", "at"} or not isinstance(value["fingerprint"], str):
                raise PatchError(f"{where} {language}: needs fingerprint and at")
            if len(value["fingerprint"]) != FINGERPRINT_SIZE or not isinstance(value["at"], list) or not value["at"]:
                raise PatchError(f"{where} {language}: a {FINGERPRINT_SIZE}-digit fingerprint and one mark or more")
            spans = tuple(sorted(_span(v) for v in value["at"]))
            if any(a + n > b for (a, n), (b, _) in zip(spans, spans[1:], strict=False)):
                raise PatchError(f"{where} {language}: marks overlap")
            marks[language] = Marks(value["fingerprint"], spans)
        out.append(Line(entry["check"], entry["item"], entry["file"], entry["label"], marks, template=template))
    keys = [(line.check, line.file, line.label) for line in out]
    if len(set(keys)) != len(keys):
        raise PatchError("an event line is listed twice for one check")
    return tuple(out)


def load(path: str | Path = MARKS_TOML) -> tuple[Line, ...]:
    return loads(Path(path).read_text(encoding="utf-8"))


# message -> (line, text key of the given item), for the lines of moved checks
Swaps = Mapping[Message, Sequence[tuple[Line, str]]]


def _validated_marks(language: str, parts: Sequence[Part], line: Line) -> Marks | None:
    mine = line.marks.get(language)
    if mine is None:
        return None
    raw = raw_text(parts)
    if (found := _fingerprint(raw)) != mine.fingerprint:
        raise PatchError(
            f"{line.file}:{line.label} {language}: the line is not the one marked (fingerprint {found}, marks "
            f"read on {mine.fingerprint}): a game update changed it; read its marks again"
        )
    if line.template == "prize":
        for start, length in mine.spans:
            if start + length > len(raw):
                raise PatchError(
                    f"{line.file}:{line.label} {language}: mark {start}+{length} is outside the line's text"
                )
    return mine


def edit_line(language: str, parts: Sequence[Part], swaps: Sequence[tuple[Line, Sequence[Part]]]) -> list[Part] | None:
    """Replace marked names (or announce the prize for a templated line), or return None when no swap marks
    anything in that language. A fingerprint that differs from the line's refuses it. The same words marked for two
    moved checks (a line said before either of two events) take the first swap's name."""
    marks: dict[Span, Sequence[Part]] = {}
    announcement = None
    for line, given in swaps:
        mine = _validated_marks(language, parts, line)
        if mine is None:
            continue
        if line.template == "prize":
            if (wording := _PRIZE_WORDING.get(language)) is None:
                raise PatchError(f"{line.file}:{line.label} {language}: no wording for the prize template")
            if announcement is None:
                prefix, suffix = wording
                announcement = msbt.normalized([prefix, *given, suffix])
        else:
            for span in mine.spans:
                marks.setdefault(span, given)
    if announcement is not None:
        return announcement
    return apply_marks(parts, [(start, length, given) for (start, length), given in marks.items()]) if marks else None


def archive_transform(language: str, swaps: Swaps, *, fishing_prize_any_size: bool = False) -> Callable[[bytes], bytes]:
    """``language``'s archive transform: update each marked line to name the given item."""

    def transform(data: bytes) -> bytes:
        files = sarc.read(data)
        pouch = msbt.read(files[text.POUCH_TEXT]) if swaps else None
        edits: dict[str, dict[str, list[Part]]] = {}
        for (file, label), pairs in sorted(swaps.items()):
            if file not in files or label not in (messages := msbt.read(files[file]).messages):
                raise PatchError(f"{file}:{label}: no such message in {language}")
            # Like hints, name a family in English. The actual tier is unknown until the grant runs.
            given = [(line, [key] if key in CHAINS else text.item_name(pouch, key)) for line, key in pairs]
            edited = edit_line(language, messages[label], given)
            if edited is not None:
                edits.setdefault(file, {})[label] = edited
        if fishing_prize_any_size and language in ("USen", "EUen"):
            file = fishing.MESSAGES
            if file not in files:
                raise PatchError(f"fishing text: missing {file} in {language}")
            originals = msbt.read(files[file]).messages
            prize_instructions = (
                (label, (expected, 0, length, prefix))
                for label, (expected, length, prefix) in fishing.KEEPER_LINES.items()
            )
            for label, (expected, start, length, given) in chain(prize_instructions, fishing.INTRO_LINES.items()):
                if label not in originals or fingerprint(originals[label]) != expected:
                    raise PatchError(f"fishing text: {file}:{label} {language} differs from its native fingerprint")
                native = originals[label]
                parts = edits.get(file, {}).get(label, native)
                if raw_text(parts)[: start + length] != raw_text(native)[: start + length]:
                    raise PatchError(f"fishing text: {file}:{label} {language} prize naming changed the instructions")
                edits.setdefault(file, {})[label] = apply_marks(parts, [(start, length, [given])])
        return text.edit_messages(edits)(data)

    return transform


def moved_lines(
    lines: Sequence[Line],
    placements: Mapping[str, str],
    vanilla: Mapping[str, str],
    actor: Callable[[str], str],
    *,
    location_actors: Mapping[str, str] | None = None,
) -> dict[Message, list[tuple[Line, str]]]:
    """Message -> (line, given actor or progressive family) for checks not giving their vanilla item
    (``actor``: native logic item -> grant actor; ``location_actors``: seed-local custom grant actors by check).
    :data:`REPEAT_SALES` and :data:`WRITTEN_ELSEWHERE` keep their native text."""
    out: dict[Message, list[tuple[Line, str]]] = {}
    for line in lines:
        item = placements.get(line.check)
        if item is None or item == vanilla.get(line.check) or line.check in REPEAT_SALES | WRITTEN_ELSEWHERE:
            continue
        given = (location_actors or {}).get(line.check) or (item if item in CHAINS else actor(item))
        out.setdefault((line.file, line.label), []).append((line, given))
    return out


def _text_key(romfs: Path, actor: str, dicts: zsdic.Dictionaries) -> str:
    """The actor's text key; an actor without a pack in the dump (a custom item) labels its texts by its name."""
    if not (romfs / text.ACTOR_PACK.format(actor=actor)).is_file():
        return actor
    return text.read_text_key(romfs, actor, dicts)


def native_inputs(actors: Iterable[str]) -> tuple[str, ...]:
    """Every romfs file :func:`changes` can read when a line names any of the item ``actors``, the dictionaries' pack
    included, so the app's working set (``clawshot.pack.source.working_files``) holds them: each actor's pack, whose
    text key the line names (an actor without one is labelled by its name, so a pack left out would change the text
    silently). The language archives are every ``Mals/*.Product.110.sarc.zs``, which the working set's patterns
    hold."""
    return (zsdic.PACK_PATH, *(text.ACTOR_PACK.format(actor=actor) for actor in sorted(set(actors))))


def _after_big_poe_count(language: str, swaps: Swaps, native: bytes, count: int) -> Swaps:
    """Compile the collector's marks after the known preceding count edit, never after an unchecked source change.

    Validate the native fingerprint first. The configured count transform then supplies the one exact expected
    fingerprint at write time. Its three-digit replacement leaves the original name spans valid; the marks data
    stays native and unchanged. Count editing still precedes naming, so an item's name may itself contain "500".
    """
    message = (big_poes.MESSAGES, "Talk_63")
    files = sarc.read(native)
    if message[0] not in files or message[1] not in (messages := msbt.read(files[message[0]]).messages):
        raise PatchError(f"{message[0]}:{message[1]}: no such message in {language}")
    parts = messages[message[1]]
    checked = [(line, key, _validated_marks(language, parts, line)) for line, key in swaps[message]]
    counted = msbt.read(sarc.read(big_poes.messages(native, count))[message[0]]).messages[message[1]]
    if len(raw_text(counted)) != len(raw_text(parts)):
        raise PatchError(f"{message[0]}:{message[1]} {language}: Big Poe count edit moved the name marks")
    expected = fingerprint(counted)
    compiled = dict(swaps)
    compiled[message] = [
        (
            replace(line, marks={**line.marks, language: replace(mine, fingerprint=expected)}) if mine else line,
            key,
        )
        for line, key, mine in checked
    ]
    return compiled


def changes(
    romfs: str | Path,
    moved: Mapping[Message, Sequence[tuple[Line, str]]],
    *,
    big_poe_count: int = 5,
    fishing_prize_any_size: bool = False,
) -> FileChanges:
    """Language archive transforms for moved names, guarded against native and unplanned preceding text changes."""
    if not moved and not fishing_prize_any_size:
        return {}
    romfs = Path(romfs)
    dicts = zsdic.Dictionaries.from_romfs(romfs)
    given = {a for pairs in moved.values() for _, a in pairs}
    keys = {a: a if a in CHAINS else _text_key(romfs, a, dicts) for a in sorted(given)}
    swaps = {message: [(line, keys[a]) for line, a in pairs] for message, pairs in sorted(moved.items())}
    present = set(text.languages(romfs))
    marked = {language for pairs in swaps.values() for line, _ in pairs for language in line.marks}
    if fishing_prize_any_size:
        marked.update(("USen", "EUen"))
    if missing := sorted(marked - present):
        raise PatchError(f"event line marks for languages the dump does not have: {missing}")
    transforms = {}
    for language in sorted(marked):
        path = text.archive_path(language)
        compiled = swaps
        if big_poe_count != 5 and any(
            language in line.marks for line, _ in swaps.get((big_poes.MESSAGES, "Talk_63"), ())
        ):
            native = dicts.decompress(path, (romfs / path).read_bytes())
            compiled = _after_big_poe_count(language, swaps, native, big_poe_count)
        transforms[path] = archive_transform(language, compiled, fishing_prize_any_size=fishing_prize_any_size)
    return transforms
