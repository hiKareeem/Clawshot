"""Read-only NUP and NX input and a disposable, generator-only RomFS working set."""

import argparse
import hashlib
import json
import os
import struct
import sys
import tomllib
from contextlib import ExitStack, contextmanager
from pathlib import Path, PurePosixPath
from tempfile import NamedTemporaryFile, TemporaryDirectory

import zstandard

from clawshot.pack import VERSION_FILES, PackError, is_os_metadata
from clawshot.pack._nup import format as F
from clawshot.pack._nup.read import NupReader
from clawshot.pack._nx import read as nx

# A game's update has its own title ID: the base's plus 0x800. Both share the application ID (the upper bits).
APPLICATION_ID_MASK = ~0xFFF

SOURCE_INDEX = ".clawshot-source-names.jsonl"
CACHE_MARKER = ".clawshot-working-set"
INDEX_HEADER = b"CLAWshot source names v1\n"
MAX_INDEX_BYTES = 64 * 1024 * 1024
MAX_INDEX_NAMES = 1_000_000
MAX_INDEX_LINE = 16 * 1024
REBUILD_INDEX = (
    "This working set has no valid original RomFS filename index. "
    "Choose the original .nup/.nx or complete extracted dump and generate again; do not select the cache folder."
)


def _index_name(name: str) -> bool:
    try:
        name.encode("utf-8")
    except UnicodeError:
        return False
    path = PurePosixPath(name)
    return (
        bool(name)
        and not any(c in name for c in ("\\", ":", "\0", "\r", "\n"))
        and bool(path.parts)
        and not path.is_absolute()
        and ".." not in path.parts
        and path.as_posix() == name
    )


def _read_source_names(root: Path):
    index = root / SOURCE_INDEX
    try:
        with index.open("rb") as stream:
            if os.fstat(stream.fileno()).st_size > MAX_INDEX_BYTES:
                raise PackError(f"{REBUILD_INDEX} Index exceeds {MAX_INDEX_BYTES} bytes.")
            if stream.readline(MAX_INDEX_LINE + 1) != INDEX_HEADER:
                raise PackError(f"{REBUILD_INDEX} Unsupported index format.")
            digest, count, previous, consumed = hashlib.sha256(), 0, None, len(INDEX_HEADER)
            while line := stream.readline(MAX_INDEX_LINE + 1):
                consumed += len(line)
                if len(line) > MAX_INDEX_LINE or consumed > MAX_INDEX_BYTES:
                    raise PackError(f"{REBUILD_INDEX} Index size limit exceeded.")
                node = json.loads(line)
                if isinstance(node, dict):
                    if (
                        set(node) != {"count", "sha256"}
                        or type(node["count"]) is not int
                        or node["count"] != count
                        or node["sha256"] != digest.hexdigest()
                        or stream.read(1)
                    ):
                        raise PackError(f"{REBUILD_INDEX} Index checksum/count/trailer mismatch.")
                    return
                if not isinstance(node, str) or not _index_name(node) or (previous is not None and node <= previous):
                    raise PackError(f"{REBUILD_INDEX} Index names must be safe, sorted and unique.")
                count += 1
                if count > MAX_INDEX_NAMES:
                    raise PackError(f"{REBUILD_INDEX} Too many index names.")
                digest.update(line)
                previous = node
                yield node
    except PackError:
        raise
    except (OSError, ValueError) as error:
        raise PackError(f"{REBUILD_INDEX} {error}") from error
    raise PackError(f"{REBUILD_INDEX} Truncated index (no checksum trailer).")


def source_names(source):
    """Sorted original native filenames, including files intentionally omitted from a working set.

    The same index is accepted on a cache or on a pre-trimmed layered fixture. An unmarked folder remains the
    caller's claimed complete RomFS; an arbitrarily renamed partial folder cannot be distinguished from one.
    """
    root = getattr(source, "root", None)
    if root is not None:
        root = Path(root)
        if (root / SOURCE_INDEX).exists():
            yield from _read_source_names(root)
            return
        if (
            (root / CACHE_MARKER).exists()
            or root.name.startswith(".romfs-")
            or (root.name == "romfs" and root.parent.name.startswith(".romfs-"))
        ):
            raise PackError(REBUILD_INDEX)
    if isinstance(source, StackedRomfs):
        names = set()
        for layer in source.sources:
            names.update(source_names(layer))
        yield from sorted(names)
    else:
        yield from sorted(source.files)


def _source_roots(source):
    if root := getattr(source, "root", None):
        yield Path(root).resolve()
    for layer in getattr(source, "sources", ()):
        yield from _source_roots(layer)


def record_source_names(source, root: Path) -> dict:
    """Atomically write only original filenames to ``root``; no game payload is read or copied.

    Also used by fixture preparation: record_source_names(full_romfs_source, new_layered_fixture).
    """
    root = Path(root)
    if any(root.resolve().is_relative_to(origin) for origin in _source_roots(source)):
        raise PackError("The filename index must be written outside the read-only source.")
    root.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile("wb", dir=root, prefix=SOURCE_INDEX + ".", suffix=".tmp", delete=False) as stream:
        temporary = Path(stream.name)
        try:
            stream.write(INDEX_HEADER)
            digest, count, size = hashlib.sha256(), 0, len(INDEX_HEADER)
            for name in source_names(source):
                if not _index_name(name):
                    raise PackError(f"Invalid original RomFS filename {name!r}")
                line = (json.dumps(name, ensure_ascii=True) + "\n").encode("ascii")
                count += 1
                size += len(line)
                if count > MAX_INDEX_NAMES or len(line) > MAX_INDEX_LINE or size > MAX_INDEX_BYTES:
                    raise PackError("Original RomFS filename index exceeds its size limits.")
                stream.write(line)
                digest.update(line)
            info = {"count": count, "sha256": digest.hexdigest()}
            trailer = (json.dumps(info, sort_keys=True) + "\n").encode("ascii")
            if size + len(trailer) > MAX_INDEX_BYTES:
                raise PackError("Original RomFS filename index exceeds its size limit.")
            stream.write(trailer)
            stream.close()
            os.replace(temporary, root / SOURCE_INDEX)
        finally:
            stream.close()
            temporary.unlink(missing_ok=True)
    return info


def materialize_working_set(source, root: Path, spec: dict | None = None) -> dict:
    """The product's cache maker: selected payloads plus complete original filename provenance."""
    root = Path(root)
    if any(root.resolve().is_relative_to(origin) for origin in _source_roots(source)):
        raise PackError("The working set must be written outside the read-only source.")
    root.mkdir(parents=True, exist_ok=True)
    if any(root.iterdir()):
        raise PackError(f"The working-set destination must be empty: {root}")
    (root / CACHE_MARKER).write_text("1\n", encoding="ascii")
    wanted = working_files(source, resource_spec() if spec is None else spec)
    for relative in sorted(wanted):
        target = root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(source.read(relative))
    index = record_source_names(source, root)
    return {"selected_files": len(wanted), "source_names": index["count"], "index_sha256": index["sha256"]}


class NupRomfs:
    """Use the newest full base/update RomFS; never mix packages or fall back to an old build."""

    def __init__(self, path: Path):
        self.reader = NupReader(str(path))
        try:
            packages = [p for p in self.reader.packages if p.kind in (F.KIND_BASE, F.KIND_UPDATE)]
            if not packages or len({p.title_id & APPLICATION_ID_MASK for p in packages}) != 1:
                raise PackError("NUP must contain one game's base/update packages")
            newest = max(p.version for p in packages)
            packages = [p for p in packages if p.version == newest]
            if len(packages) != 1 or packages[0].romfs_dir == F.NO_DIR:
                raise PackError("NUP newest package must have one complete RomFS")
            self.package = packages[0]
            self.files = {}
            visited = set()
            stack = [(self.package.romfs_dir, "")]
            while stack:
                index, prefix = stack.pop()
                if index in visited:
                    raise PackError("NUP RomFS directory cycle or shared directory")
                visited.add(index)
                _, first, count = self.reader.dirs[index]
                names = set()
                for child in self.reader.children[first : first + count]:
                    is_dir = child < self.reader.dir_count
                    table = self.reader.dirs if is_dir else self.reader.files
                    entry = child if is_dir else child - self.reader.dir_count
                    if entry >= len(table):
                        raise PackError(f"NUP child index out of bounds: {child}")
                    name = table[entry][0].decode("utf-8")
                    if (
                        not name
                        or name in (".", "..")
                        or any(c in name for c in '/\\:<>"|?*\0')
                        or name.endswith((".", " "))
                        or name.casefold() in names
                    ):
                        raise PackError(f"unsafe or duplicate NUP member: {prefix}{name!r}")
                    names.add(name.casefold())
                    relative = prefix + name
                    if is_dir:
                        stack.append((entry, relative + "/"))
                    else:
                        self.files[relative] = entry
        except BaseException:
            self.reader.close()
            raise

    def has(self, relative: str) -> bool:
        return relative in self.files

    def close(self):
        self.reader.close()

    def read(self, relative: str) -> bytes:
        if relative not in self.files:
            raise PackError(f"NUP newest package is missing romfs/{relative}; a complete supported dump is required")
        return self.reader.read_file(self.files[relative])


class NxRomfs:
    """The newest base/update snapshot of an NX archive (fab918/nxformat). Each NX snapshot is a complete tree
    (``exefs/``, ``romfs/``, optional ``data/``; SPEC.md section 8), so the update snapshot is read on its own, never
    laid over the base. Only archives converted from a NUP or an extracted dump hold a ``romfs/`` tree: one packed
    from a decrypted NSP stores native NCAs, which Clawshot does not read."""

    def __init__(self, path: Path):
        self.archive = nx.NxArchive(path)
        try:
            games = [
                s
                for s in self.archive.snapshots
                if s.snapshot_type in (nx.SNAPSHOT_BASE, nx.SNAPSHOT_UPDATE, nx.SNAPSHOT_STANDALONE_UPDATE)
            ]
            if not games or len({s.application_id & APPLICATION_ID_MASK for s in games}) != 1:
                raise PackError("NX archive must contain one game's base/update snapshots")
            newest = max(s.version for s in games)
            games = [s for s in games if s.version == newest]
            if len(games) != 1:
                raise PackError("NX archive has more than one snapshot of its newest version")
            self.snapshot = games[0]
            tree = self.archive.tree(self.snapshot)
            self.files = {path[len("romfs/") :]: record for path, record in tree.items() if path.startswith("romfs/")}
            if not self.files:
                raise PackError(
                    "NX snapshot has no romfs/ tree (packed from a decrypted NSP?); convert the game from its NUP "
                    "or an extracted dump folder, or choose those directly"
                )
        except BaseException:
            self.archive.close()
            raise

    def has(self, relative: str) -> bool:
        return relative in self.files

    def close(self):
        self.archive.close()

    def read(self, relative: str) -> bytes:
        if relative not in self.files:
            raise PackError(f"NX newest snapshot is missing romfs/{relative}; a complete supported dump is required")
        return self.archive.read(self.files[relative])


class FolderRomfs:
    """One extracted RomFS folder. Its file index is built only when asked: a full dump holds ~190,000 files and
    listing them takes seconds, while the version check reads four."""

    def __init__(self, root: Path):
        self.root = root
        self._files = None

    @property
    def files(self) -> dict[str, Path]:
        if self._files is None:
            self._files = {
                relative.as_posix(): file
                for file in self.root.rglob("*")
                if file.is_file()
                and (relative := file.relative_to(self.root)).as_posix() not in (SOURCE_INDEX, CACHE_MARKER)
                and not any(is_os_metadata(p) for p in relative.parts)
            }
        return self._files

    def has(self, relative: str) -> bool:
        return relative in self._files if self._files is not None else (self.root / relative).is_file()

    def close(self):
        pass

    def read(self, relative: str) -> bytes:
        if not self.has(relative):
            raise PackError(f"romfs folder is missing {relative}: {self.root}")
        return (self.root / relative).read_bytes()


class StackedRomfs:
    """Layers oldest first; a newer layer's file shadows an older one's by path, as a console applies an update
    (NUP SPEC.md, "Update layering"). An update may hold the full tree or only its changed files."""

    def __init__(self, sources):
        self.sources = list(sources)

    @property
    def files(self) -> dict:
        merged = {}
        for source in self.sources:  # oldest first, so the newest copy wins
            merged.update(dict.fromkeys(source.files, source))
        return merged

    def has(self, relative: str) -> bool:
        return any(source.has(relative) for source in self.sources)

    def close(self):
        for source in self.sources:
            source.close()

    def read(self, relative: str) -> bytes:
        for source in reversed(self.sources):
            if source.has(relative):
                return source.read(relative)
        raise PackError(f"game files are missing romfs/{relative}; base and update must both be complete")


class LayeredRomfs(StackedRomfs):
    """A dump folder in the layout NUP packs from: ``base/romfs`` and optionally ``updates/<version>/romfs``.

    Lists of removed paths that some unpackers write are not read: for build e0f3ccfa they name only superseded
    ``.Product.100.`` files, which Clawshot never reads, and ``check_version`` rejects any other build.
    """

    def __init__(self, path: Path):
        layers = dump_layers(path)
        if layers is None:
            raise PackError(f"not a dump folder (no base/romfs): {path}")
        self.layers = layers
        self.root = path
        super().__init__(FolderRomfs(layer) for layer in layers)

    def read(self, relative: str) -> bytes:
        if not self.has(relative) and len(self.layers) == 1 and relative == VERSION_FILES[1]:
            # a base-only dump folder: say that the update is missing, as a plain romfs check would
            from clawshot.patch.write import PatchError, check_romfs

            try:
                check_romfs(self.layers[0])
            except PatchError as error:
                raise PackError(str(error)) from error
        return super().read(relative)


def dump_layers(path: Path) -> list[Path] | None:
    """``[base romfs, newest update romfs]`` (or only the base) for a dump folder, else None."""
    base = path / "base" / "romfs"
    if not base.is_dir():
        return None
    updates = path / "updates"
    versions = []
    if updates.is_dir():
        versions = [int(d.name) for d in updates.iterdir() if d.name.isdecimal() and (d / "romfs").is_dir()]
    if not versions:
        return [base]
    return [base, updates / str(max(versions)) / "romfs"]


@contextmanager
def _open_one(path: Path):
    if path.is_dir():
        yield LayeredRomfs(path) if dump_layers(path) is not None else FolderRomfs(path)
        return
    if path.suffix.lower() == ".nx":
        with open_nx(path) as source:
            yield source
        return
    with open_nup(path) as source:
        yield source


@contextmanager
def open_source(path: Path, update: Path | None = None):
    """A RomFS folder, a dump folder, a ``.nup`` or an ``.nx``, optionally with a separate update (a RomFS folder
    holding the update's files, or an update ``.nup`` or ``.nx``) laid over it, read through one
    ``files``/``has``/``read`` interface."""
    with ExitStack() as stack:
        base = stack.enter_context(_open_one(path))
        if update is None:
            yield base
            return
        yield StackedRomfs([base, stack.enter_context(_open_one(update))])


# GameDataList.Product.<n> names the game version; a dump keeps older lists beside newer ones.
GAME_VERSIONS = {110: "1.1.1", 100: "1.0.0"}


def game_version(source) -> str | None:
    """The official version the game files identify as (by file name only), or None if none is known."""
    for product, name in sorted(GAME_VERSIONS.items(), reverse=True):
        if source.has(f"GameData/GameDataList.Product.{product}.byml.zs"):
            return name
    return None


@contextmanager
def open_nup(path: Path):
    source = None
    try:
        source = NupRomfs(path)
        yield source
    except (F.NupError, struct.error, IndexError, UnicodeError, zstandard.ZstdError) as error:
        raise PackError(f"invalid NUP: {error}") from error
    finally:
        if source is not None:
            source.close()


@contextmanager
def open_nx(path: Path):
    source = None
    try:
        source = NxRomfs(path)
        yield source
    except (nx.NxError, struct.error, IndexError, UnicodeError, zstandard.ZstdError) as error:
        raise PackError(f"invalid NX archive: {error}") from error
    finally:
        if source is not None:
            source.close()


def fingerprint(read) -> str:
    hashes = "".join(hashlib.sha256(read(p)).hexdigest() + "\n" for p in VERSION_FILES)
    return hashlib.sha256(hashes.encode("ascii")).hexdigest()


def resource_spec() -> dict:
    return tomllib.loads(Path(__file__).with_name("resources.toml").read_text(encoding="utf-8"))


def working_files(source: "NupRomfs | NxRomfs | StackedRomfs | FolderRomfs", spec: dict) -> set[str]:
    """Resolve the one cache definition against the source's file index and the catalogues."""
    from fnmatch import fnmatchcase

    from clawshot.generate import tokens as token_policy
    from clawshot.patch import (
        event_lines,
        event_models,
        floor_keys,
        fortress,
        getitem,
        items,
        jail_keys,
        pickup_builder,
        saria_farewell,
        shops,
        songs,
        tokens,
    )

    actors = set(items.load().actors.values())
    slots = shops.load()
    actors.update(slot.owner for slot in slots)
    actors.update(slot.vanilla_item for slot in slots)
    wanted = set(spec["files"])
    wanted.update(spec["actor_pack"].format(actor=actor) for actor in actors)
    # Token shuffle reads the native enemy/token contracts, registries and each admitted reward's own pack.
    wanted.update(tokens.native_inputs(actor for actor, _ in token_policy.REWARDS.values()))
    # Scripted floor/jail keys retain native lifecycle packs and source-bound flow contracts.
    wanted.update(floor_keys.native_inputs())
    wanted.update(jail_keys.native_inputs())
    wanted.update(fortress.native_inputs())
    # Every seed's ocarina get model reads the ocarina packs, its donor and the animation files it names.
    wanted.update(getitem.native_inputs())
    # The song get effects read the ELink table, static, the song and donor packs and three actor tables; with the
    # song floor pickups (songs = anywhere with a Skulltula or floor kind) also the arrow donor.
    wanted.update(songs.native_inputs(pickups=True))
    # Every generated world pickup of the compatibility table (ocarinas, songs, single items) uses the
    # same resource-closure/cache contract, never source-dump writes; so do the native items' variants (plan 23.6),
    # built from the game's own floor packs; touch pickups also read the game rupee's Catch client (probe WP27 T3).
    wanted.update(
        pickup_builder.native_inputs([*pickup_builder.generated_actors(), *pickup_builder.variant_actors()], touch=True)
    )
    # The event-items steps (plans/event-items.md), for any item a grant can give: event containers and placed
    # objects (event_item_models on) read the container donor, each item's model pack and the placed objects' packs;
    # prize lines read the given item's pack for its text key; every seed's Saria farewell reads Saria's pack and
    # schedule. Their flows, placements and language archives are in the patterns below.
    given = sorted(set(items.load().actors.values()))
    wanted.update(event_models.native_inputs(given))
    wanted.update(event_lines.native_inputs(given))
    wanted.update(saria_farewell.native_inputs())
    wanted.update(path for path in source.files if any(fnmatchcase(path, pattern) for pattern in spec["patterns"]))
    return wanted


@contextmanager
def local_romfs(path: Path, parent: Path | None, update: Path | None = None):
    """A RomFS folder as given; for a ``.nup`` or ``.nx``, a base+update dump folder or a separate ``update``, a
    disposable working set of the files the generator reads, under ``parent`` (the system temporary folder when None).
    Never write under the source; remove only this invocation's disposable cache."""
    if update is None and path.is_dir() and dump_layers(path) is None:
        yield path
        return
    from clawshot.pack import check_version

    check_version(path, update)  # before creating even an empty cache
    with open_source(path, update) as source, TemporaryDirectory(prefix=".romfs-", dir=parent) as temporary:
        root = Path(temporary) / "romfs"
        materialize_working_set(source, root)
        yield root


def main(argv=None):
    parser = argparse.ArgumentParser(description="Check a RomFS folder, NUP or NX before configuration/generation.")
    parser.add_argument("path", type=Path)
    parser.add_argument("--expected", required=True)
    args = parser.parse_args(argv)
    from clawshot.pack import version_digest

    try:
        actual = version_digest(args.path)
        if actual != args.expected:
            raise PackError(f"dump fingerprint {actual}; expected {args.expected}; stop and report in help")
        print(f"Verified dump: {actual}")
        return 0
    except (OSError, ValueError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
