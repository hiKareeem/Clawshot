"""Shared checked Hookshot and Longshot launching and the extracted pack's Make/Play entry point."""

import argparse
import csv
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from clawshot.pack import PackError, check_version, generate, tree_digest
from clawshot.pack.hookshot import (
    LAUNCHER_DATA,
    PLAIN_PROFILE_ADVICE,
    PROGRAMS,
    GameInfo,
    detect,
    game_folders,
    native_suffix,
)

RUNNING_GAME = "Hookshot or Longshot is already running. Quit it, then press Play."
NO_PLAY = "Play needs Windows or Linux. Open the seed folder and load romfs as a mod in your emulator."
OTHER_SYSTEM = (
    "This game folder holds the game for another system. "
    "Choose a Hookshot or Longshot game built on this computer, then press Play."
)
NOT_CHECKED = "Clawshot could not check running programs. Close Hookshot or Longshot and try Play again."
SAVE_OPTIONS = ("option.sav", "account.sav")
LONGSHOT_OPTIONS = "longshot_options.ini"
ONCE = "Options are copied only when Play creates this seed's save folder, never over its files."
PROFILE_BUILD_KEYS = ("game", "language", "licenses", "upscalers", "version", "streamline", "prepare_shaders")
PROFILE_CREATE_KEYS = ("v", "color")
# Named routing/load overrides only; preserve the player's sandbox, devices, tuning and unrelated variables.
# https://git.magicbean.dev/MagicBeanDev/Longshot/src/tag/v4.0.0/docs/dev/reference/switches.md
# Default profile/build routes and module/store overrides are in profiles.md and build.md in the same reference.
PROFILE_UNSET_SWITCHES = (
    "HOS_FS_OVERLAY",  # Legacy filesystem replacement, not this seed's mod.
    "HOS_ENV_FILE",  # An unrestricted switches file can replace the seed profile's switches.
    "HOS_MODS",  # Legacy mod-root selection.
    "HOS_HEADLESS",  # A player start must open its game window.
    "LONGSHOT_PROFILE",  # Another profile changes saves, settings and enabled mods.
    "LONGSHOT_PROFILE_DIR",  # Standalone default-profile override.
    "LONGSHOT_DEV_MODS",  # Additional unregistered mods.
    "LONGSHOT_SAFE_START",  # Suppresses the profile's selected mods.
    "LONGSHOT_GAME_MODULE",  # An alternate executable game module.
    "LONGSHOT_MOD_STORE",  # A different source-mod store.
    "LONGSHOT_BUILDER_CHANNEL",  # Handles of another run's builder connection.
    "LONGSHOT_BUILDS_DIR",  # Selects another folder of built games.
    "LONGSHOT_BUILDER_EXE",  # Selects another builder executable.
    "LONGSHOT_ROOT",  # Selects another tree for the builder's game.
)
BUILD_REQUIRED = "This Longshot version's plain game needs building or preparing. " + PLAIN_PROFILE_ADVICE


def profile_exit_refusal(code: int | None) -> str | None:
    """Map frontend status codes; duplicate starts return 123 only in text/JSON modes, not user mode."""
    if code in (None, 0):
        return None
    messages = {
        123: "This Longshot profile is already playing or building. Quit it, then press Play again.",
        121: "Longshot could not build or start this profile. Check its game log and the Longshot Launcher.",
        120: "This Longshot profile has no game copy. Choose your game in the Longshot Launcher, then press Play.",
    }
    return messages.get(code, f"Longshot stopped (exit {code}). Check its game log before trying again.")


def play_refusal(exe: Path | str | None = None, platform: str | None = None) -> str:
    """Why this computer cannot start the game, or "": no game build for it, or ``exe`` is another system's."""
    native = native_suffix(platform)
    if native is None:
        return NO_PLAY
    if exe is not None:
        path = Path(exe)
        linux_frontend = native == "" and path.name == "Longshot.x86_64"
        if not linux_frontend and path.suffix.lower() != native:
            return OTHER_SYSTEM
    return ""


def _windows_process_names() -> tuple[str, ...]:
    tasklist = Path(os.environ.get("SYSTEMROOT", r"C:\Windows")) / "System32/tasklist.exe"
    try:
        result = subprocess.run(
            [str(tasklist), "/FO", "CSV", "/NH"],
            capture_output=True,
            check=True,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
    except (OSError, subprocess.CalledProcessError) as error:
        raise PackError(NOT_CHECKED) from error
    rows = csv.reader(result.stdout.decode("utf-8", errors="replace").splitlines())
    return tuple(row[0] for row in rows if len(row) > 1)


def _linux_process_names(proc: Path = Path("/proc")) -> tuple[str, ...]:
    """The program file name of every process whose /proc/<pid>/exe link this user may read."""
    try:
        entries = sorted(entry for entry in proc.iterdir() if entry.name.isdigit())
    except OSError as error:
        raise PackError(NOT_CHECKED) from error
    names = []
    for entry in entries:
        try:
            target = os.readlink(entry / "exe")
        except OSError:
            continue  # a kernel thread, another user's process, or one that ended meanwhile
        # The kernel marks a program file replaced while it runs, as a rebuilt game is.
        names.append(Path(target.removesuffix(" (deleted)")).name)
    return tuple(names)


def running_process_names() -> tuple[str, ...]:
    """Read the process list without opening a console or adding a dependency."""
    if sys.platform == "win32":
        return _windows_process_names()
    if sys.platform.startswith("linux"):
        return _linux_process_names()
    return ()


def game_running(process_lister=None) -> bool:
    lister = running_process_names if process_lister is None else process_lister
    windows = {f"{program}.exe" for program in PROGRAMS.values()} | {"longshot-game.exe"}
    linux = {*PROGRAMS.values(), "Longshot", "longshot-game"}
    return any(name.casefold() in windows or name in linux for name in lister())


def configuration(root: Path) -> tuple[dict, Path, Path | None]:
    manifest = json.loads((root / "pack.json").read_text(encoding="utf-8-sig"))
    config = json.loads((root / "folders.json").read_text(encoding="utf-8-sig"))
    romfs = Path(config["romfs"]).resolve()
    check_version(romfs)
    # A pack set up before Longshot support names the game folder "hookshot"; "game" wins when both are there.
    chosen = config["game"] if "game" in config else config.get("hookshot")
    game = Path(chosen).resolve() if chosen else None
    for protected in (romfs, *(game_folders(game) if game else ())):
        if root.is_relative_to(protected) or protected.is_relative_to(root):
            raise PackError(f"extract the pack outside your game folders: {protected}")
    if manifest["format"] != 1:
        raise PackError(f"unsupported pack format: {manifest['format']}")
    return manifest, romfs, game


def verify(root: Path, manifest: dict) -> str:
    actual = tree_digest(root / "seed")
    expected = manifest["output_sha256"]
    if actual != expected:
        raise PackError(f"seed digest mismatch: {actual}, expected {expected}; do not play; report in help")
    return actual


def make(root: Path) -> None:
    manifest, romfs, _ = configuration(root)
    output = root / "seed"
    if not output.exists():
        generate(root, romfs, manifest["seed"], manifest["settings"], output)
    # Never rewrite an existing seed; it may be in use. A partial/modified one is a hard error.
    print(f"Verified seed {manifest['seed']}: {verify(root, manifest)}")
    print(
        "Read seed/play-note.md. Hookshot or Longshot: Play seed.bat. "
        "Emulator: docs/seed-pack.md (Emulator / console loading)."
    )


def check_mod_layout(root: Path, *, profile: bool = False) -> None:
    """Require exactly seed, using v2.0.13 discovery facts (host/mods.c), never linked folders. Longshot's readme (Mods)
    describes the same discovery: <name>/romfs, deeper layouts, folders starting with - or _ off."""
    mods = []

    def walk(folder: Path, depth: int) -> None:
        if folder.is_symlink() or folder.is_junction():
            raise PackError(f"The mod folder contains a link: {folder}. Use a normal folder and generate again.")
        if depth and any((folder / name).exists() for name in ("romfs", "exefs")):
            mods.append(folder)
            return
        if depth < 4:
            for child in sorted(folder.iterdir()):
                if profile and folder == root and child.name == "profile":
                    continue
                if child.name[0] not in ".-_" and child.is_dir():
                    walk(child, depth + 1)

    walk(root, 0)
    if mods != [root / "seed"] or not (root / "seed/romfs").is_dir():
        raise PackError(
            "The output must expose exactly one mod, seed/romfs. Generate a new seed in a fresh output folder."
        )


def player_user(installation: GameInfo) -> tuple[Path, Path | None]:
    """The user folder (save/<id>) and Longshot settings file of the player's own start of the chosen game.

    Facts only, read 2026-11-17, no code copied: Longshot reads longshot_options.ini from its --user folder, else
    beside the game (host/options_path.c). The Longshot Launcher starts every build with one --user folder
    (Core/MakeGameCommand.cs GamePlay.UserFolder, Core/Saves.cs SaveEnvironment.LongshotUser, Core/LauncherHome.cs
    PortableUser): on Windows a portable launcher's LongshotLauncher-data\\user, else %APPDATA%\\Longshot; on Linux
    ${XDG_DATA_HOME:-$HOME/.local/share}/longshot, $HOME being a portable AppImage's <AppImage>.home. Started by
    itself, Longshot keeps its saves in <game>/user on Windows and in that Linux folder (Longshot README, "Where the
    files go"). Hookshot: <game>/user, its hookshot_options.ini staying in the game folder. The build's system
    decides: Play starts only this computer's.
    """
    folder, home = installation.folder, installation.launcher
    if installation.game == "Hookshot":
        return folder / "user", None
    if installation.exe.suffix.lower() != ".exe":
        base = home if home is not None and home.name.endswith(".AppImage.home") else Path.home()
        user = Path(os.environ.get("XDG_DATA_HOME") or base / ".local/share") / "longshot"
    elif home is None:
        user = folder / "user"
    elif home.name.casefold() == LAUNCHER_DATA.casefold():
        user = home / "user"
    else:
        user = Path(os.environ.get("APPDATA") or Path.home() / "AppData/Roaming") / "Longshot"
    return user, (folder if home is None else user) / LONGSHOT_OPTIONS


def launch_plan(root: Path, game: Path) -> dict:
    """Read-only plan shared by pack Play and the UI; root contains exactly seed/romfs.

    ``game`` is the chosen game folder, Longshot Launcher folder or folder of builds; the plan starts the build it
    resolves to, in that build's folder, with this seed's own saves whichever game plays it.
    """
    root = Path(root).absolute()
    if not root.is_dir():
        raise PackError("The seed folder is missing. Generate a new seed, then try Play again.")
    if root.resolve() != root:
        raise PackError("The seed folder must not be a link. Use its real folder and generate again.")
    installation = detect(game)
    for protected in installation.folders:
        if root.is_relative_to(protected) or protected.is_relative_to(root):
            raise PackError(
                "Keep seed outputs outside your game and Longshot Launcher folders. "
                "Choose a new output folder and generate again."
            )
    if installation.reason:
        raise PackError(installation.reason)
    if installation.start_form == "profile":
        return _profile_plan(root, installation)
    if (root / "profile/mods/seed/romfs").is_dir():
        raise PackError(
            "This seed has moved to Longshot 4. To go back deliberately, delete this seed's profile folder "
            "(including its Longshot 4 saves). Its earlier saves in user are unchanged."
        )
    check_mod_layout(root)
    program = PROGRAMS[installation.game]
    user = root / "user"
    log = root / f"{program}_log.txt"
    if any(path.resolve() != path for path in (user, log, root / "seed")):
        raise PackError("The seed, saves or log path is a link. Generate a new seed in a fresh output folder.")
    player, settings = player_user(installation)
    return {
        "game": installation.game,
        "version": installation.version,
        "launch_target": installation.launch_target,
        "command": [str(installation.exe), "--user", str(user)],
        "cwd": str(installation.folder),
        # The folder launcher of each game starts bin/<program> with <PROGRAM>_NO_UPDATE_CHECK=1: Hookshot's game reads
        # it; Longshot's checks nothing at start (readme, "What Longshot connects to"), yet its v3.0.0-rc.2 launcher
        # still passes it, so Play passes exactly what that game's own launcher does.
        "environment": {f"{program.upper()}_NO_UPDATE_CHECK": "1", "HOS_MODS": str(root)},
        "unset_environment": ["HOS_FS_OVERLAY"],
        "mod": str(root / "seed"),
        "user": str(user),
        # Read only, by prepare_user when it creates user: the save/<id> folders and the options files, never slots.
        "player_user": str(player),
        "player_options": None if settings is None else str(settings),
        "log": str(log),
    }


def _real_tree(folder: Path, *, source_settings: bool = False) -> None:
    """Do not copy through, or hand the builder, a link into somebody else's files."""
    subject = "source Longshot settings" if source_settings else "seed profile"
    action = (
        "Check this folder in your current Longshot profile before Play."
        if source_settings
        else "Use a fresh output folder."
    )
    if folder.resolve() != folder:
        raise PackError(f"The {subject} contains a link: {folder}. {action}")
    for path in folder.rglob("*"):
        if path.is_symlink() or path.is_junction():
            raise PackError(f"The {subject} contains a link: {path}. {action}")


def _profile_record(path: Path) -> dict:
    try:
        record = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        raise PackError(
            f"Cannot read this Longshot profile: {path}. Keep its saves, restore a readable profile.json "
            "from a backup, then press Play again."
        ) from error
    if not isinstance(record, dict) or record.get("v", 1) != 1:
        raise PackError(f"Cannot read this Longshot profile: {path}. Check it in the Longshot Launcher.")
    return record


def _profile_plan(root: Path, installation: GameInfo) -> dict:
    check_mod_layout(root, profile=True)
    _real_tree(root / "seed")
    profile = root / "profile"
    source = installation.player_profile
    # A plain RomFS mod needs no manifest; its folder name is its local id (TESTED on 4.0.0).
    mod = profile / "mods/seed"
    digest = tree_digest(root / "seed/romfs")
    plan = {
        "game": installation.game,
        "version": installation.version,
        "launch_target": installation.launch_target,
        "start_form": "profile",
        "version_id": installation.version_id,
        "command": [str(installation.exe), "play", "--profile", str(profile), "--output", "user"],
        "info_command": [str(installation.exe), "info", "--profile", str(profile), "--output", "json"],
        "cwd": str(installation.folder),
        "environment": {},
        "unset_environment": list(PROFILE_UNSET_SWITCHES),
        "mod": str(mod),
        "user": str(profile / "saves"),
        "profile": str(profile),
        "player_profile": str(source),
        "player_user": str(source / "saves"),
        "player_options": None,
        "legacy_user": str(root / "user"),
        "source_seed": str(root / "seed"),
        "seed_sha256": tree_digest(root / "seed"),
        "romfs_sha256": digest,
        "log": str(installation.folder / "builds/default/diagnostics/logs/longshot_log.txt"),
    }
    if profile.exists() or profile.is_symlink():
        _check_profile(plan)
    return plan


def _check_profile(plan: dict) -> dict:
    profile = Path(plan["profile"])
    _real_tree(profile)
    if not (profile / "profile.json").is_file():
        raise PackError("The seed profile is incomplete. Keep its saves and use a fresh output folder.")
    if tree_digest(Path(plan["mod"]) / "romfs") != plan["romfs_sha256"]:
        raise PackError("The seed profile's mod differs from the verified seed. Play refused; no files were replaced.")
    if any(child.name != "romfs" for child in Path(plan["mod"]).iterdir()):
        raise PackError("The seed profile's mod differs from the verified seed. Play refused; no files were replaced.")
    record = _profile_record(profile / "profile.json")
    mods = record.get("mods")
    if not isinstance(mods, list) or not all(isinstance(entry, dict) for entry in mods):
        raise PackError("The seed profile's mod list is unreadable. Enable only this seed in its Longshot profile.")
    seed = [entry for entry in mods if entry.get("id") == "local/seed"]
    if len(seed) != 1 or seed[0].get("path") != "mods/seed" or seed[0].get("on", True) is not True:
        raise PackError("This seed is not enabled in its Longshot profile. Enable it, then press Play again.")
    if any(
        not isinstance(entry.get("id"), str)
        or (
            not entry["id"].startswith("system/") and entry["id"] != "local/seed" and entry.get("on", True) is not False
        )
        for entry in mods
    ):
        raise PackError("This seed's Longshot profile has another enabled mod. Enable only this seed, then press Play.")
    return record


def _prepare_profile_saves(plan: dict, profile: Path) -> dict:
    """One migration boundary: a seed's legacy progress, else options/account only.

    TESTED on 4.0.0: merely creating saves/save prevents the builder importing earlier ordinary progress.
    Copy account/options when available, never ordinary slots.
    """
    legacy = Path(plan["legacy_user"]) / "save"
    slots = tuple(legacy.glob("*/slot_[0-9][0-9]/progress.sav"))
    if slots:
        _real_tree(legacy)
        shutil.copytree(legacy, profile / "saves/save")
        return {
            "copied": ["seed saves"],
            "missing": [],
            "message": "This seed's earlier saves copied; originals kept. " + ONCE,
            "_migrated_accounts": sorted({slot.parent.parent.name for slot in slots}),
        }
    result = prepare_user(
        {
            "user": str(profile / "saves"),
            "player_user": plan["player_user"],
            "player_options": None,
        }
    )
    (profile / "saves/save").mkdir(parents=True, exist_ok=True)
    return result


def _replace_profile(path: Path, record: dict) -> None:
    """Replace atomically; a stopped earlier refresh must not block the next one."""
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(
            "w", encoding="utf-8", dir=path.parent, prefix=".clawshot-profile-", suffix=".tmp", delete=False
        ) as stream:
            temporary = Path(stream.name)
            json.dump(record, stream, indent=2)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def prepare_profile(plan: dict, *, marks_store=None) -> dict:
    """Prepare without starting a program. Publish once; later refresh only documented build-selection keys."""
    source_seed = Path(plan["source_seed"])
    if tree_digest(source_seed) != plan["seed_sha256"]:
        raise PackError("The seed changed after Play was planned. Play refused; generate a fresh seed.")
    profile = Path(plan["profile"])
    source = Path(plan["player_profile"])
    player = _profile_record(source / "profile.json")
    keys = {key: player[key] for key in PROFILE_BUILD_KEYS if key in player}
    keys["version"] = plan["version_id"]
    if isinstance(keys.get("game"), str):
        # Profile-relative inputs must still point at the same game after copying the profile elsewhere.
        keys["game"] = str((source / keys["game"]).resolve())
    if profile.exists() or profile.is_symlink():
        record = _check_profile(plan)
        refreshed = {key: value for key, value in record.items() if key not in PROFILE_BUILD_KEYS} | keys
        if refreshed != record:
            _replace_profile(profile / "profile.json", refreshed)
        return {"copied": [], "missing": [], "message": "Existing seed saves, settings and mod list kept. " + ONCE}
    staging = Path(tempfile.mkdtemp(prefix=".profile-", dir=profile.parent))
    try:
        shutil.copytree(source_seed / "romfs", staging / "mods/seed/romfs")
        if tree_digest(staging / "mods/seed/romfs") != plan["romfs_sha256"]:
            raise PackError("The seed changed while its profile was copied. Play refused.")
        result = _prepare_profile_saves(plan, staging)
        settings = source / "settings"
        if settings.is_dir():
            _real_tree(settings, source_settings=True)
            shutil.copytree(settings, staging / "settings")
            result["copied"].append("settings")
        system_mods = [
            {"id": entry["id"], "on": entry.get("on", True)}
            for entry in player.get("mods", [])
            if isinstance(entry, dict) and isinstance(entry.get("id"), str) and entry["id"].startswith("system/")
        ]
        record = (
            {key: player[key] for key in PROFILE_CREATE_KEYS if key in player}
            | keys
            | {
                "name": f"Clawshot {profile.parent.name}",
                "mods_recorded": 1,
                "mods": [*system_mods, {"id": "local/seed", "path": "mods/seed", "on": True}],
            }
        )
        (staging / "profile.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
        # Do not inherit a build's test switches; the player's optional system-mod switches are in profile.json.
        (staging / "longshot_env.txt").write_bytes(b"")
        accounts = result.pop("_migrated_accounts", ())
        if accounts:
            from clawshot.tracker.marks import MarkStore

            store = MarkStore() if marks_store is None else marks_store
            try:
                copied = store.copy_accounts(
                    plan["seed_sha256"], Path(plan["legacy_user"]) / "save", profile / "saves/save", accounts
                )
            except (OSError, ValueError) as error:
                raise PackError(
                    "Cannot copy this seed's manual tracker marks and skips. Check Clawshot's "
                    f"tracker-marks.json in its preferences folder, then press Play again: {error}"
                ) from error
            if copied:
                result["copied"].append("manual marks and skips")
                result["message"] += " Manual tracker marks and skips copied once."
        staging.rename(profile)
        if "settings" in result["copied"]:
            result["message"] += " Longshot settings copied once."
        return result
    finally:
        if staging.exists():
            shutil.rmtree(staging)


def _launch_environment(plan: dict) -> dict:
    unset = {key.upper() for key in plan["unset_environment"]}
    return {key: value for key, value in os.environ.items() if key.upper() not in unset} | plan["environment"]


def _check_profile_build(plan: dict, env: dict, runner=None) -> None:
    runner = subprocess.run if runner is None else runner
    flags = subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0
    try:
        result = runner(
            plan["info_command"],
            cwd=plan["cwd"],
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            stdin=subprocess.DEVNULL,
            creationflags=flags,
            timeout=30,
        )
    except (OSError, subprocess.SubprocessError) as error:
        raise PackError(f"Could not check the Longshot build. {BUILD_REQUIRED}") from error
    up_to_date = False
    for line in result.stdout.splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if not isinstance(event, dict):
            continue
        body = event.get("info", event)
        if isinstance(body, dict) and isinstance(body.get("build"), dict):
            up_to_date = body["build"].get("up_to_date") is True
    if result.returncode != 0 or not up_to_date:
        raise PackError(BUILD_REQUIRED)


def prepare_user(plan: dict) -> dict:
    """Initialize a fresh seed user with options/account and Longshot's settings file from the player's own user folder
    (``player_user``); never import progress or overwrite a seed file."""
    user = Path(plan["user"])
    try:
        user.mkdir()
    except FileExistsError:
        if not user.is_dir():
            raise PackError(f"The seed user path is not a folder: {user}") from None
        return {"copied": [], "missing": [], "message": "Existing seed saves and game options kept. " + ONCE}
    saves = Path(plan["player_user"]) / "save"
    accounts = [folder for folder in saves.iterdir() if folder.is_dir()] if saves.is_dir() else []
    source = max(accounts, key=lambda folder: (folder.stat().st_mtime_ns, folder.name), default=None)
    copies = {
        name: None if source is None else (source / name, user / "save" / source.name / name) for name in SAVE_OPTIONS
    }
    if plan["player_options"]:
        copies[LONGSHOT_OPTIONS] = (Path(plan["player_options"]), user / LONGSHOT_OPTIONS)
    copied, missing = [], []
    for name, pair in copies.items():
        if pair is None or not pair[0].is_file():
            missing.append(name)
            continue
        origin, destination = pair
        try:
            incoming = origin.open("rb")
        except FileNotFoundError:
            missing.append(name)
            continue
        with incoming:
            destination.parent.mkdir(parents=True, exist_ok=True)
            try:
                outgoing = destination.open("xb")
            except FileExistsError:
                continue
            try:
                with outgoing:
                    shutil.copyfileobj(incoming, outgoing)
            except BaseException:
                destination.unlink()
                raise
        copied.append(name)
    message = "Game options carried over: " + ", ".join(copied) + "." if copied else "No game options copied."
    if missing:
        message += " Source missing: " + ", ".join(missing) + "; skipped."
    return {"copied": copied, "missing": missing, "message": message + " " + ONCE}


def start_game(plan: dict, *, process_lister=None, runner=None) -> tuple[subprocess.Popen, dict]:
    """Execute a checked plan and return its process/options result; tests never invoke a real game."""
    if game_running(process_lister):
        raise PackError(RUNNING_GAME)
    if refusal := play_refusal(plan["command"][0]):
        raise PackError(refusal)
    if plan.get("start_form") == "profile":
        options = prepare_profile(plan)
        env = _launch_environment(plan)
        if game_running(process_lister):
            raise PackError(RUNNING_GAME)
        # Keep info last: no file changes or other process probes between this check and the frontend start.
        # play remains rebuild-capable if its inputs change afterwards, including a game-requested restart.
        flags = subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0
        _check_profile_build(plan, env, runner)
        # The game owns its shared build log. Never truncate it or redirect builder output over it.
        return subprocess.Popen(plan["command"], cwd=plan["cwd"], env=env, creationflags=flags), options
    options = prepare_user(plan)
    env = dict(os.environ, **plan["environment"])
    for key in plan["unset_environment"]:
        env.pop(key, None)
    with Path(plan["log"]).open("wb") as log:
        return subprocess.Popen(plan["command"], cwd=plan["cwd"], env=env, stderr=log), options


def play(root: Path, *, dry_run: bool = False) -> int:
    manifest, _, game = configuration(root)
    if game is None:
        raise PackError(
            "no Hookshot or Longshot folder configured; for emulator loading, follow docs/seed-pack.md "
            "(Emulator / console loading); do not run Play"
        )
    verify(root, manifest)
    plan = launch_plan(root, game)
    if dry_run:
        print(json.dumps(plan, indent=2))
        return 0
    print(f"Seed {manifest['seed']} in {plan['game']}; isolated saves: {plan['user']}; log: {plan['log']}", flush=True)
    process, options = start_game(plan)
    print(options["message"], flush=True)
    code = process.wait()
    if plan.get("start_form") == "profile" and (reason := profile_exit_refusal(code)):
        raise PackError(reason)
    return code


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("make", "play"))
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument(
        "--dry-run", action="store_true", help="Play: verify and print launch plan; start/write nothing"
    )
    args = parser.parse_args(argv)
    try:
        root = args.root.resolve()
        if args.action == "make":
            make(root)
            return 0
        return play(root, dry_run=args.dry_run or os.environ.get("CLAWSHOT_DRY_RUN") == "1")
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
