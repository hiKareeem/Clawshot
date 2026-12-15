"""Read-only Hookshot and Longshot installation detection; never probe by starting the game."""

import json
import mmap
import re
import sys
from dataclasses import dataclass
from pathlib import Path

# A game folder keeps the game in bin; the program of the same name at the folder's root is a launcher, never the game.
# Hookshot readme: "In a game folder, hookshot is the launcher and the game itself is bin/hookshot". Longshot readme
# (Running the game from the command line): "The built game is bin\longshot.exe on Windows and bin/longshot in a
# packaged Linux game folder." Each writes <program>_version.txt (version=...) beside bin (Hookshot v2.1.0 and
# Longshot v3.0.0-rc.2 folders, read-only, 2026-11-13).
PROGRAMS = {"Hookshot": "hookshot", "Longshot": "longshot"}
# Longshot Launcher readme (Installing; Environment and command line): a portable launcher keeps its data in
# LongshotLauncher-data beside it, an installed one (%LOCALAPPDATA%\Programs\LongshotLauncher) in
# %LOCALAPPDATA%\LongshotLauncher, on Linux ~/.local/share/longshot/launcher or a portable AppImage's <AppImage>.home.
# That home holds builds.json, whose builds name their folders; a portable launcher builds into builds/<version>
# (a portable v1 launcher's home, read-only, 2026-11-13), an installed one into ~/Games/Longshot/<version> (readme,
# Planned next).
# Longshot Launcher README (What it does; Design decisions) says Play starts the default build. Its format-1
# builds.json records that choice as builds[].default=true beside folder/version (portable v1, read-only, 2026-11-13).
LAUNCHER_DATA = "LongshotLauncher-data"
LINUX_LAUNCHER_DATA = ".local/share/longshot/launcher"
REGISTRY = "builds.json"
RELEASE = re.compile(r"v?(\d+)\.(\d+)\.(\d+)(?:-rc\.(\d+))?")
PLAIN_PROFILE_ADVICE = (
    "In the Longshot Launcher, make a profile with no mods, choose this Longshot version for it, "
    "press Play once, close the game, keep that profile selected, then check again."
)


def native_suffix(platform: str | None = None) -> str | None:
    """The suffix of a game binary this computer can start ("" on Linux); None where neither game has a build."""
    platform = sys.platform if platform is None else platform
    if platform == "win32":
        return ".exe"
    return "" if platform.startswith("linux") else None


def game_binary(game: str, platform: str | None = None) -> str:
    """The binary a missing game folder should hold, relative to it: this computer's, else the Windows one."""
    suffix = native_suffix(platform)
    return f"bin/{PROGRAMS[game]}{'.exe' if suffix is None else suffix}"


def version_key(label: str | None) -> tuple:
    """Order of version labels: vX.Y.Z above its own vX.Y.Z-rc.N, every number compared as a number; a label that is
    not a release (a nightly) below every release, by its numbers."""
    if label and (match := RELEASE.fullmatch(label.strip())):
        major, minor, patch, candidate = match.groups()
        return 1, (int(major), int(minor), int(patch), candidate is None, int(candidate or 0))
    return 0, tuple(int(number) for number in re.findall(r"\d+", label or ""))


@dataclass(frozen=True)
class GameInfo:
    game: str  # "Hookshot" or "Longshot"
    selected_folder: Path  # what the player chose: a game folder, a Longshot Launcher folder or a folder of builds
    launcher: Path | None  # the Longshot Launcher data folder the build was found through
    folder: Path  # the game folder Play starts the game in
    exe: Path
    version: str | None
    romfs: Path | None
    nups: tuple[Path, ...]
    supports_mods: bool
    reason: str
    start_form: str = "legacy"  # legacy bin/<game> --user, or version frontend play --profile
    player_profile: Path | None = None
    version_id: str | None = None  # Launcher 2 library id, not the release label or a resolved folder's name
    profile_name: str | None = None

    @property
    def launch_target(self) -> str:
        target = f"{self.game} {self.version or 'version unknown'}"
        if self.profile_name:
            target = f"{self.profile_name}, {target}"
        hint = ""
        if self.reason:
            hint = " — not ready; Detect on Game."
        elif not self.version:
            hint = " — Detect on Game for the version."
        return f"Launches: {target}{hint}"

    @property
    def folders(self) -> tuple[Path, ...]:
        """Every folder this choice stands for; seed outputs stay outside all of them."""
        return tuple(
            dict.fromkeys(
                p for p in (self.selected_folder, self.launcher, self.folder, self.player_profile) if p is not None
            )
        )


def _binary(folder: Path) -> tuple[str, Path] | None:
    """The game in a folder's bin. A folder holds one platform's build; this computer's is looked for first."""
    suffixes = ("", ".exe") if native_suffix() == "" else (".exe", "")
    for suffix in suffixes:
        for game, program in PROGRAMS.items():
            if (path := folder / f"bin/{program}{suffix}").is_file():
                return game, path
    return None


def _version(folder: Path, game: str) -> str | None:
    version_file = folder / f"{PROGRAMS[game]}_version.txt"
    if not version_file.is_file():
        return None
    lines = version_file.read_text(encoding="utf-8-sig").splitlines()
    version = next((line.partition("=")[2].strip() for line in lines if line.startswith("version=")), None)
    if version is None and len(lines) == 1 and "=" not in lines[0]:
        version = lines[0].strip()
    return version or None


def _object(path: Path) -> dict:
    try:
        record = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        raise ValueError(
            f"Cannot read Longshot file: {path}. Restore a readable copy from a backup, then check again in Clawshot."
        ) from error
    if not isinstance(record, dict):
        raise ValueError(
            f"Cannot read Longshot file: {path}. Restore a JSON object from a backup, then check again in Clawshot."
        )
    return record


def _child_name(value, what: str) -> str:
    if not isinstance(value, str) or not value or value in (".", "..") or any(c in value for c in "/\\:"):
        raise ValueError(f"The Longshot Launcher has no usable {what}. Open it and check again.")
    return value


def _has_profile_data(folder: Path) -> bool:
    return (folder / "versions").is_dir() or (folder / "profiles").is_dir()


def _profile_location(selected: Path) -> tuple[Path, Path, Path] | None:
    """Launcher data, library record and current profile; no binaries or saves read.

    DOCUMENTED: Launcher paths.md puts library.json in launcher settings and versions/profiles in data.
    https://git.magicbean.dev/MagicBeanDev/LongshotLauncher/src/branch/main/docs/paths.md
    Settings-directed homes win. Otherwise the documented settings-root registry wins over legacy
    data-root registries; the documented portable data layout precedes the retained older portable layout.
    A directly chosen legacy bin/ build stays pinned.
    """
    if _binary(selected):
        return None
    layouts = [
        (selected / "launcher", selected),
        (selected / "Longshot/data", selected / "Longshot/data"),
        (selected / LAUNCHER_DATA, selected / LAUNCHER_DATA),
        (selected, selected),
    ]
    if selected.parent.name.casefold() == "programs" and (selected / "LongshotLauncher.exe").is_file():
        local = selected.parent.parent
        layouts.insert(0, (local / "LongshotLauncher", local / "Longshot/data"))
    elif selected.name.casefold() == "longshotlauncher":
        layouts.insert(0, (selected, selected.parent / "Longshot/data"))
    if selected.name.casefold() == "data" and selected.parent.name.casefold() == "longshot":
        layouts.insert(0, (selected.parent.parent / "LongshotLauncher", selected))
    if selected.name.casefold() == "launcher":
        layouts.insert(0, (selected, selected.parent))
    if selected.is_dir():
        for home in sorted(selected.glob("*.AppImage.home")):
            data = home / ".local/share/longshot"
            layouts.append((data / "launcher", data))
            layouts.append((home, home))
    data = selected / ".local/share/longshot"
    layouts.append((data / "launcher", data))
    choice = None
    for settings_root in dict.fromkeys(root for root, _ in layouts):
        settings_file = settings_root / "launcher-settings.json"
        if not settings_file.is_file():
            continue
        try:
            settings = _object(settings_file)
        except ValueError:
            continue  # An active layout's unreadable settings are reported below, not used to redirect.
        for key in ("dataFolder", "portableHome"):
            value = settings.get(key)
            if not isinstance(value, str) or not value.strip():
                continue
            home = (settings_root / value).resolve()
            # Retain both observed forms: an explicit data directory, or a portable root containing data/.
            homes = (home, home / "data")
            data = next(
                (
                    folder
                    for folder in homes
                    if any((folder / name).exists() for name in ("library.json", "versions", "profiles"))
                ),
                home,
            )
            library = settings_root / "library.json"
            if not library.is_file():
                library = data / "library.json"
            if library.is_file():
                choice = data, library, settings_root
                break
        if choice is not None:
            break
    if choice is None:
        # A separate settings-root registry is the documented current format, even if an old data registry survives.
        for root, data in layouts:
            if root != data and (library := root / "library.json").is_file():
                # Also accept versions/profiles inside launcher/ (#50), but never displace a partial data tree.
                if not _has_profile_data(data) and _has_profile_data(root):
                    data = root
                choice = data, library, root
                break
    if choice is None:
        choice = next(
            ((data, data / "library.json", root) for root, data in layouts if (data / "library.json").is_file()),
            None,
        )
    if choice is None:
        return None
    data, library, settings_root = choice
    settings_file = settings_root / "launcher-settings.json"
    if not settings_file.is_file():
        settings_file = data / "launcher-settings.json"
    settings = _object(settings_file) if settings_file.is_file() else {}
    profile = _child_name(settings.get("currentProfile", "default"), "current profile")
    return data.resolve(), library.resolve(), (data / "profiles" / profile).resolve()


def _profile_game_binary(build: Path) -> Path:
    suffix = native_suffix()
    return build / f"longshot-game{'.exe' if suffix is None else suffix}"


def _profile_build(version_folder: Path) -> tuple[Path, str | None, bool]:
    """The version's frontend, label and whether its default game has been built."""
    suffixes = ("", ".x86_64", ".exe") if native_suffix() == "" else (".exe", "")
    exe = next(
        (
            version_folder / f"Longshot{suffix}"
            for suffix in suffixes
            if (version_folder / f"Longshot{suffix}").is_file()
        ),
        version_folder / f"Longshot{suffixes[0]}",
    )
    build = version_folder / "builds/default"
    binary = _profile_game_binary(build)
    version = _version(build, "Longshot")
    return exe, version, exe.is_file() and binary.is_file() and bool(version)


def _profile_installation(selected: Path, location: tuple[Path, Path, Path]) -> GameInfo:
    data, library_file, profile = location
    library = _object(library_file)
    record = _object(profile / "profile.json") if (profile / "profile.json").is_file() else None
    # DOCUMENTED: Profiles reference, profile.json v1: version is this profile's choice; none means library default.
    # https://git.magicbean.dev/MagicBeanDev/Longshot/src/branch/main/docs/dev/reference/profiles.md
    choice = record.get("version") if record is not None else None
    version_id = (
        _child_name(choice, "profile version")
        if choice is not None
        else _child_name(library.get("default"), "default version")
    )
    version_folder = (data / "versions" / version_id).resolve()
    exe, version, built = _profile_build(version_folder)
    reason = ""
    if not built:
        needs_plain = not version or not _profile_game_binary(version_folder / "builds/default").is_file()
        has_other_build = False
        if needs_plain:
            for build in _subfolders(version_folder / "builds"):
                if build.name == "default" or not _profile_game_binary(build).is_file():
                    continue
                try:
                    label = _version(build, "Longshot")
                except (OSError, UnicodeError):
                    continue
                if label:
                    has_other_build = True
                    version = version or label
                    break
        if not version and (version_folder / "version.json").is_file():
            try:
                name = _object(version_folder / "version.json").get("name")
            except (OSError, ValueError):
                name = None  # Optional display metadata must not replace the plain-build check.
            if isinstance(name, str) and name.strip():
                version = name.strip()
        mods = record.get("mods", []) if record is not None else []
        has_mods = isinstance(mods, list) and any(
            isinstance(mod, dict) and isinstance(mod.get("id"), str) and not mod["id"].startswith("system/")
            for mod in mods
        )
        if needs_plain and (has_other_build or has_mods):
            reason = (
                f"{version or 'This version'} is not built yet for Clawshot. "
                "Longshot keeps a separate copy for profiles with code mods. Clawshot needs the plain copy. "
                f"{PLAIN_PROFILE_ADVICE} "
            )
        else:
            reason = (
                "Build the game in the Longshot Launcher, then check again. "
                f"{version or 'This version'} is not built yet. "
            )
        reason += f"Clawshot looked at {version_folder / 'builds/default'}."
        alternative = None
        selected_label = re.sub(r" #\d+$", "", version or "")
        for other in _subfolders(data / "versions"):
            if other.resolve() == version_folder:
                continue
            try:
                _, other_version, other_built = _profile_build(other)
            except (OSError, UnicodeError):
                continue  # An unreadable alternative cannot be offered as a built game.
            if other_built:
                same_label = bool(selected_label) and re.sub(r" #\d+$", "", other_version or "") == selected_label
                if alternative is None or same_label:
                    alternative = (other, other_version)
                if same_label or not selected_label:
                    break
        if alternative is not None:
            other, other_version = alternative
            reason += (
                f" A built game was found in {other} ({other_version}): choose that version "
                "for your current profile in the Longshot Launcher, then check again."
            )
    elif record is None:
        reason = "Open the Longshot Launcher and choose your current profile, then check again."
    elif record.get("v", 1) != 1 or not isinstance(record.get("game"), str) or not record["game"].strip():
        reason = "Check your current profile's game copy in the Longshot Launcher, then check again."
    profile_name = record.get("name") if record is not None else None
    profile_name = profile_name.strip() if isinstance(profile_name, str) else ""
    return GameInfo(
        "Longshot",
        selected,
        data,
        version_folder,
        exe,
        version,
        None,
        (),
        not reason,
        reason,
        "profile",
        profile,
        version_id,
        profile_name=profile_name or profile.name,
    )


def _launcher_data(folder: Path) -> Path | None:
    """The Longshot Launcher home a chosen folder means: itself, the portable program's, the installed program's,
    ~/.local/share/longshot's, or a portable AppImage's (picked, or the folder holding it)."""
    candidates = [folder, folder / LAUNCHER_DATA, folder / "launcher", folder / LINUX_LAUNCHER_DATA]
    if folder.is_dir():
        for home in sorted(folder.glob("*.AppImage.home")):
            candidates += [home, home / LINUX_LAUNCHER_DATA]
    if folder.parent.name.casefold() == "programs" and (folder / "LongshotLauncher.exe").is_file():
        candidates.append(folder.parent.parent / "LongshotLauncher")
    return next((path for path in candidates if (path / REGISTRY).is_file() or (path / "builds").is_dir()), None)


def _subfolders(folder: Path) -> list[Path]:
    return sorted(child for child in folder.iterdir() if child.is_dir()) if folder.is_dir() else []


def _launcher_builds(data: Path) -> dict[Path, tuple[str | None, bool]]:
    """Listed/scanned build folders with version and the launcher's recorded default flag."""
    builds = {}
    try:
        registry = json.loads((data / REGISTRY).read_text(encoding="utf-8-sig"))
    except (OSError, UnicodeError, ValueError):
        registry = {}
    entries = registry.get("builds") if isinstance(registry, dict) else None
    for entry in entries if isinstance(entries, list) else ():
        folder = entry.get("folder") if isinstance(entry, dict) else None
        if isinstance(folder, str) and folder.strip():
            version = entry.get("version")
            builds.setdefault(
                (data / folder).resolve(),
                (version if isinstance(version, str) else None, entry.get("default") is True),
            )
    for folder in _subfolders(data / "builds"):
        builds.setdefault(folder.resolve(), (None, False))
    return builds


def _choose_build(builds: dict[Path, tuple[str | None, bool]]) -> tuple[Path, str | None] | None:
    """Prefer an available recorded default, otherwise choose by numeric version."""
    found = []
    for folder, (listed, preferred) in builds.items():
        binary = _binary(folder)
        if binary is None or binary[0] != "Longshot":
            continue
        try:
            label = _version(folder, "Longshot") or listed
        except (OSError, UnicodeError):
            label = listed
        found.append((preferred, version_key(label or folder.name), str(folder), folder, listed))
    if not found:
        return None
    *_, folder, listed = max(found)
    return folder, listed


def _locate(selected: Path) -> tuple[Path | None, Path, str | None]:
    """(launcher home or None, game folder, the launcher's version label) for a chosen folder."""
    if _binary(selected):
        return None, selected, None
    data = _launcher_data(selected)
    builds = _launcher_builds(data) if data else {folder: (None, False) for folder in _subfolders(selected)}
    chosen = _choose_build(builds)
    return (data, *chosen) if chosen else (data, selected, None)


def game_folders(folder: Path | str) -> tuple[Path, ...]:
    """The chosen folder, a Longshot Launcher home it means and the build Play would start, without reading binaries."""
    selected = Path(folder).resolve()
    try:
        if location := _profile_location(selected):
            return _profile_installation(selected, location).folders
        data, build, _ = _locate(selected)
    except OSError:
        return (selected,)
    return tuple(dict.fromkeys(path for path in (selected, data, build) if path is not None))


def _guess(folder: Path) -> str:
    """The game a folder without a binary was meant for: from its version file or folder-root launcher."""
    for game, program in PROGRAMS.items():
        if any((folder / name).exists() for name in (f"{program}_version.txt", program, f"{program}.exe")):
            return game
    return "Longshot"


def detect(folder: Path | str) -> GameInfo:
    """Inspect a chosen folder without starting anything.

    Legacy bin/ builds require HOS_MODS. Launcher 2 uses the current profile's version (otherwise the library default)
    and the profile start interface instead; the inner game's HOS_MODS bytes do not admit or refuse that layout.
    """
    selected = Path(folder).resolve()
    launcher, game_folder, listed = None, selected, None
    game = "Longshot"
    exe = selected / game_binary(game)
    version = None
    nups = ()
    supported = False
    reason = ""
    try:
        if location := _profile_location(selected):
            return _profile_installation(selected, location)
        launcher, game_folder, listed = _locate(selected)
        found = _binary(game_folder)
        if found:
            game, exe = found
        else:
            game = "Longshot" if launcher else _guess(selected)
            exe = game_folder / game_binary(game)
        version = _version(game_folder, game) or listed
        if game_folder.is_dir():
            nups = tuple(sorted(p for p in game_folder.iterdir() if p.is_file() and p.suffix.lower() == ".nup"))
        if found is None and launcher is not None:
            reason = (
                f"The Longshot Launcher folder {launcher} has no Longshot build. "
                "Build the game there, then check again."
            )
        elif found is None:
            reason = (
                f"Missing {exe}; never use the folder-root launcher. Choose the Hookshot or Longshot folder containing "
                "bin, or the Longshot Launcher folder."
            )
        else:
            with exe.open("rb") as stream:
                if exe.stat().st_size:
                    with mmap.mmap(stream.fileno(), 0, access=mmap.ACCESS_READ) as image:
                        supported = image.find(b"HOS_MODS\0") >= 0
            if not supported:
                reason = f"This {game} build cannot load mods. Update {game}, then run Play again."
    except (OSError, UnicodeError, ValueError) as error:
        reason = f"Cannot inspect the {game} folder: {error}"
    romfs = game_folder / "romfs"
    return GameInfo(
        game, selected, launcher, game_folder, exe, version, romfs if romfs.is_dir() else None, nups, supported, reason
    )
