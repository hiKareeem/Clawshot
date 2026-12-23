# Seed packs

Packs are public test builds: share the zip, never a generated `seed` folder (that one holds game files).
Code is included, not hidden. No game files, decoded data, generated overlay, save or spoiler
is distributed; the zip records only the reference seed's SHA256 digest. `READ ME FIRST.txt` is the
player-facing summary (steps, known issues, the Discord link); this file has the details.

## Tester (Windows, Hookshot or Longshot)

1. Set up Hookshot or Longshot with your own legal dump of the supported game update (build `e0f3ccfa`).
   Longshot, the continuation of Hookshot (Longshot README, introduction), is built on your PC by the
   Longshot Launcher: <https://longshot.magicbean.dev/download> (project:
   <https://git.magicbean.dev/MagicBeanDev/Longshot>). Hookshot's GitHub repository has been offline since
   2026-11-13. Emulator players skip this step.
2. Install [uv](https://docs.astral.sh/uv/getting-started/installation/). Internet is needed for
   Python and locked dependencies on the first build.
3. Extract the zip into its **own new folder outside RomFS and your Hookshot or Longshot folders**, e.g.
   `C:\Clawshot\seed-8`. Extract every pack separately: its `user` or Longshot 4 `profile` folder is
   unique to that pack. Do not extract over an old pack.
4. Run `Make seed.bat`. It asks once for your **`.nup` or `.nx` file, or extracted RomFS folder** and an
   **optional** Hookshot or Longshot folder. For **Longshot 4 (Launcher 2)**, choose the launcher folder or
   its [data folder](https://longshot.magicbean.dev/saves/#where-the-files-go).
   Clawshot plays the Longshot 4 version your current launcher profile uses, or the launcher's default version when the profile names none. If that version is not built, Clawshot says so and does not switch to another one.
   For Hookshot or to stay on Longshot 3.x, choose
   the game's folder containing `bin`. A 3.x launcher folder also works: Play prefers its recorded default
   build, otherwise the newest.
   Leave it **empty for emulator loading**; Make needs no Hookshot or Longshot installation or executable.
   Enter paths without enclosing quotes. It stores your answers in this pack's `folders.json` (`romfs` and
   `game`; a `folders.json` from an older pack, which named the folder `hookshot`, is still read).
   It fingerprints resources inside either source before generating anything, then uses frozen dependencies
   and the included source/settings/seed. The complete output, including spoiler and play note, must match
   the reference digest. An existing seed is verified, **never regenerated or overwritten**.
5. After **Verified seed**, quit the game and wait for any Longshot start or build to finish. Run `Play seed.bat`.
   It checks the digest again. For Launcher 2, see [Longshot 4 Play](#longshot-4-play) below.
   **Hookshot and Longshot 3.x:** Play starts only the game in `bin`, from its game folder:
   `bin\hookshot.exe` with `HOOKSHOT_NO_UPDATE_CHECK=1`, or
   `bin\longshot.exe` with `LONGSHOT_NO_UPDATE_CHECK=1`; always with `HOS_FS_OVERLAY` cleared,
   `HOS_MODS=<pack>` (only `seed` is a mod) and `--user <pack>\user`.
   Hookshot needs a build that can load mods (tested on 2.0.13). Longshot v3.0.0-rc.2 passed
   the Windows app Play check on 2026-11-13: isolated saves/options, shuffled reward and reload.
   Later gameplay checks passed on Longshot 3.0.0 and **3.2.0**, including story-scene rewards on
   2026-11-25 ([played results](../plans/rounds/r22-scenes.md#v2-played-acceptance-and-withdrawn-equipment-intervention)).
   Not every item or route has been played.
   Packs share that checked starter. If Play says your game cannot load mods, update it and try again.
   Detection checks the game's binary for `HOS_MODS`, not version labels or log wording.
   No seed copy or link is made.
   Only Play requires the bin executable. If no game folder was saved, Play stops and points to the
   emulator steps below. A missing bin executable is a hard stop: the folder-root launcher ignores save
   isolation and is never used. Quit any running Hookshot or Longshot first; Play refuses while one runs.
   Start a **new game**; later plays continue this pack's saves. Only when Play creates the pack's `user` folder
   does it copy your game options in, never over a file already there: `option.sav` and `account.sav` (Invert
   Jump, camera, Ocarina controls) from the newest ID folder under `save` in the user folder your own start of
   that game uses, and for Longshot also `longshot_options.ini` (the in-game menu's choices and your controls),
   which Longshot 3.x reads from its `--user` folder. A 3.x launcher starts every build with the same user
   folder: a portable launcher's `LongshotLauncher-data\user`, an installed one's `%APPDATA%\Longshot`,
   or on Linux `$XDG_DATA_HOME/longshot` (`~/.local/share/longshot`). A Hookshot game folder uses its `user` folder; Hookshot's
   `hookshot_options.ini` stays in its game folder. A Longshot game folder chosen directly: `user` in it on Windows,
   `~/.local/share/longshot` on Linux, with `longshot_options.ini` from beside the game. Existing seed users are left
   alone; no `slot_NN` playthrough is copied or reset. Missing source files are skipped and reported in the Play
   result.
6. `seed/play-note.md` and `seed/spoiler.json` both reveal item locations; open them only if you want spoilers.
   For reports, attach only the whole log for your run. For Hookshot and Longshot 3.x that's
   `<pack>/hookshot_log.txt` or `<pack>/longshot_log.txt` (if the 3.x log is empty, look in the game
   folder). For Longshot 4 use the [shared build log](#longshot-4-play) below. Don't attach `pack.json`,
   saves, seed folders or your dump. On Discord, paste the settings string from `pack.json` inside single backticks.

Dungeon check labels include their map floor (`1F`, `2F`, `B1`, ...), from the game's map metadata,
not the old N64 room name or an estimated height. Some rooms span floors; each chest uses its own
map icon's floor. GTG and Ganon's Castle have stored floor metadata but no corresponding dungeon-floor
texture set; their labels are data-derived, not a newly verified pause-menu view.

Version/digest failure: stop and report the actual/expected fingerprints in help. Do not bypass the check.
To change stored paths, close the game, remove only this pack's `folders.json`, and run Make again.
A partial or altered `seed` folder is not repaired in place: extract the original zip into a **new** folder.
Keep the old folder and its saves. Avoid multiple simultaneous games using the same pack.
Do not add other mods inside this pack: Play requires exactly one discoverable mod, `seed\romfs`.
Hidden `.romfs-*` caches are not mods. Hookshot and Longshot 3 Play do not update or rebuild the game.
Longshot 4 has the build-check limit below.

### Longshot 4 Play

Clawshot plays the Longshot 4 version your current launcher profile uses, or the launcher's default version when the profile names none. If that version is not built, Clawshot says so and does not switch to another one.
It checks that the build is up to date with the version's
`Longshot.exe` (Linux: `Longshot` or `Longshot.x86_64`)
using `info --profile <absolute profile path> --output json`.
If refused, the plain game copy needs building or preparing. Longshot keeps a separate copy for
profiles with code mods; Clawshot needs the plain one.
In the Longshot Launcher, make a profile with no mods, choose this Longshot version for it, press Play once, close the game, keep that profile selected, then check again.
A seed never uses your launcher profile's extra mods, including the speedrun timer.
Wait for any start or build to finish and quit the game first; the launcher window itself may stay open.
Play starts the version's frontend, not the inner
game executable, with `play --profile <absolute profile path> --output user`
([Longshot advanced setup](https://longshot.magicbean.dev/settings/advanced/)).

The check happens immediately before starting, but is not a lock on the installed version. If a version or
build input changes between the check and start, or the game requests a restart with different build choices,
Longshot can still open its normal build window. Use the no-mods profile above to finish building before Play. Longshot's
ordinary logs, caches and recordings can also be written outside the seed profile.

- The first Play copies the verified `seed/romfs` into this pack's `profile/mods/seed/romfs` and explicitly
  enables it as the seed profile's only local mod. Every Play checks that copy against the verified seed and
  refuses a changed copy instead of replacing it.
- New saves live under `profile/saves/save/<uid>/slot_NN`. On first Play, Clawshot copies settings from the
  current Longshot profile. If this pack already has its own progress in `user/save`, it copies those saves
  into the new profile once and leaves `user` unchanged. That account's manual tracker marks and skips are
  copied too; the old and new tracker records are independent afterwards. For a new seed, it copies only
  `option.sav` and `account.sav` from the current profile when present, never its progress slots. Missing files
  are skipped and reported. The seed's save and settings files are kept. Its Longshot version, language, upscaler and game copy follow your current launcher profile each time you press Play.
  The seed profile's appearance and mod list are kept.
- **Runtime version:** each Play uses the Longshot 4 version your current launcher profile selects,
  or the launcher's default when the profile names none. A seed started on 4.0.0 follows a later
  selection too; it is not pinned to its first version. Keep the profile on 4.0.0 to stay there.
  An unbuilt choice is refused, not replaced by another built version. A player used **Play** to
  start, save and continue on Longshot 4.0.0. During development on Longshot 4.1.0, a player
  reported that pressing **Play** on a different seed switched Tracker, Checks and the OBS preview
  to it. Separate gameplay checks on 4.1.0 with game version 1.1.1 covered Dampé, Medigoron and
  the castle quest after skipping the owl introduction.
- **The move is one-way unless you delete the seed profile.** Once the pack has a Longshot 4 seed profile,
  Play on Longshot 3.x or Hookshot refuses. To go back deliberately, back up and delete this pack's `profile`
  folder yourself. That removes its Longshot 4 saves; the earlier `user` saves remain unchanged.
- **For the log:** in the launcher, use **Versions → Open folder** for this version, then open
  `builds/default/diagnostics/logs/longshot_log.txt`. This log belongs to the built version, not the seed:
  it is shared across profiles, and the build keeps five logs. Keep the one for your run before another start
  ([Longshot folder guide](https://longshot.magicbean.dev/saves/#where-the-files-go)).

On Longshot 4.0.0, a player made a new seed and used app **Play** to start, save and continue it; the tracker
followed the tested chests (2026-12-06, a Clawshot test build, not the published 0.3.8 download). The separate pack setup and manual-loading
workflows were not part of that hand check. Moving a Longshot 3 seed, including its manual marks and skips,
was tested by automated runs, not played by hand. Linux Play remains unplayed. Neither the
4.1.0 app launch nor the in-game checks covered this pack’s Play, migration or manual-loading steps.
Separately, seven short checks on Windows, Longshot 4.3.1 and game 1.1.1 used prepared, edited saves
on 23 December, not a whole seed. A whole seed on 4.3.1 has not been played, and Longshot 4.2
has not been tried. These visits do not establish every pack or manual-loading workflow.

### Hookshot manual mods route

Prefer **Play seed.bat**, which isolates saves. For manual loading, after Make succeeds and
Hookshot is closed, copy `seed\romfs` to `<Hookshot>\mods\Clawshot-seed-<number>\romfs`
(real folders, not links). Keep exactly one seed mod enabled; remove/disable other randomizer
mods before launching normally. The mods root itself is not a mod: it holds the named folder
which holds `romfs`. Names starting `.`, `-` or `_` are ignored.

**The normal Hookshot launcher uses the main save folder. Back up the entire playthrough
before a New Game: it overwrites that playthrough.** The pack's `user` folder does not isolate
this route. Disabling/removing the mod does not restore saves. Never replace files while the
game is running. Do not set `HOS_FS_OVERLAY`: on Hookshot 2.0.12 and later, it crashes
at startup with Clawshot's size table through that route. Confirm `mods: <file> <- <path>`
in the game log (first 200 files).

### Longshot manual mods route

Prefer **Play seed.bat**, which isolates saves. The following manual steps are for **Longshot 3.x**
and use your normal saves. This manual route has not been played with Clawshot. Facts are from the
Longshot README (*Mods*, *Where the files go*, *If something goes wrong*) and the Longshot Launcher
README (*Using it*, *Design decisions*).

1. Make succeeds; quit Longshot.
2. **Back up your saves:** use the user folder your normal Longshot start uses, not necessarily one
   inside the build folder. The launcher can use a shared user folder; a directly started game uses
   its own normal location. See [save-folder locations](ui.md#using-it).
3. Copy `seed\romfs` to `<game folder>\mods\Clawshot-seed-<number>\romfs` (real folders, not links).
   Use the game folder of the build you will start: the launcher's main **Play** starts its default build,
   and each build's **Open folder** shows its folder, the one holding `bin`. The final folder must contain
   overlay subfolders such as `Banc`, not another nested `romfs`.
4. Keep only this seed in `mods`. When two mods have the same file, the one whose folder name sorts last
   wins, and only one mod's size table is used; a folder whose name starts with `-` or `_` is off.
   Other mods are not supported with a seed. For example, Character Select replaces the same three files
   as every seed (`GameData/GameDataList.Product.110.byml.zs`, `Mals/EUen.Product.110.sarc.zs` and
   `Mals/USen.Product.110.sarc.zs`), whole: whichever mod sorts last wins those files, and the other mod's
   changes to them are lost, even while both mods show as on (reported by mooki000, #17).
5. Start a **New Game in an empty slot**.
6. While it is in `mods`, the seed applies to **every save slot**. Remove the `Clawshot-seed-<number>`
   folder before playing your normal saves; removing the mod does not undo changes to a save.

Never replace files while the game is running, and do not set `HOS_FS_OVERLAY`. The game folder's
`longshot_log.txt` holds the last run and names each mod and the files read from it: look for this seed's
folder there, plus the in-game result.

**Known cosmetic issue, by game:** on **Hookshot 2.1.0**, button icons in ordinary text show Switch
buttons instead of your controller's while a seed is loaded. Controls are unchanged. Do not delete the
seed's resource size table or change seed bytes to restore icons.
**Longshot v3.0.0-rc.2 kept Xbox prompts correctly** in the 2026-11-13 app check.
It merges button-prompt sizes into the mod's table (Longshot README, *Mods*).

### Longshot 4 manual mods route

Use a **separate profile** for the seed and back up any saves you intend to keep. Quit the game first.
In the [Longshot Launcher](https://longshot.magicbean.dev/saves/#profiles-and-the-saves-page), use the
profile menu's **Manage** to create and select a profile just for this seed. On its **Mods** page, choose
**Open mods folder**, then copy `seed/romfs` into `Clawshot-seed-<number>/romfs` inside that folder. Return
to **Mods** and explicitly enable the local seed mod; copying it into the folder does not switch it on.
Keep other mods off and start a **New Game** in that profile. The seed applies to that profile's slots;
switch back to your normal profile for normal play. Longshot 4 does not read the old `<game folder>/mods`.
See [Longshot's Mods guide](https://longshot.magicbean.dev/mods/). This manual route is not played with Clawshot.

### NUP input

Give the full `.nup` filename, not its containing folder. Make reads it **read-only** using
[a55uka's MIT NUP reader](https://github.com/a55uka/nup), shipped with its licence. No separate
extractor, keys or Hookshot or Longshot installation is needed. NUP compression needs the locked Python/zstd
dependencies, so uv may install those before the version check; no seed, game-file cache or saved
folder configuration is created until that check succeeds. Folder preflight still runs before uv.

The newest base/update package must contain a complete supported RomFS. Add-ons are not used;
incomplete or unsupported newer updates never fall back to an older package. Every resource read
is checked against its NUP SHA256. The same four-resource fingerprint is computed **from inside
the container**, not from its name or display-version metadata.
Declared files are capped at 512 MiB, above the largest supported dump member, before reading any payload.
Raw extents and Zstandard blocks are hashed incrementally; the file is assembled only after its size and SHA256
match. Zstandard decoding checks the complete frame and refuses expansion beyond the declared size.

### NX input

An `.nx` archive ([fab918's MIT NX format](https://github.com/fab918/nxformat)) is read the same way:
**read-only**, by a reader written from its specification and shipped with its licence, with the same
uv/zstd note as NUP. The newest base/update snapshot is used as a complete tree. Its Catalog,
Manifest and block-index hashes and every file read are checked; the fingerprint is computed from inside the archive.
Only archives that hold a `romfs/` tree (converted from a NUP or an extracted dump) can be read; one packed
from a decrypted NSP is refused with an explanation.
Clawshot accepts portable filesystem names (no Windows-invalid components or case-colliding siblings).
Mount metadata is limited to 256 MiB; decoded blocks and Zstandard windows to 1 MiB, stored blocks to 1 MiB + 64 KiB.
Oversized, dictionary-dependent or multi-frame blocks are refused rather than guessed.
Individual files are limited to 512 MiB, above the largest supported dump member. File hashes are checked
incrementally before joining decoded blocks, so invalid repeated-block expansion is bounded and refused.

After preflight, Make creates a unique `.romfs-*` working cache inside this extracted pack.
It contains only the generator's resource working set (placements, flows, messages, supported
item/shop packs and supporting tables/components), not the whole dump or ExeFS/models/textures/audio.
The cache is removed when generation finishes or fails. A force-terminated Make may leave its own
cache behind; keep it private like `seed` and use a fresh pack folder rather than repairing in place.
Never share any locally generated cache or overlay. The published zip contains neither.

### Dump folders

A dump folder may keep the game in `base/romfs` and its update in `updates/131072/romfs`.
Clawshot reads the newest update over the base without changing either. A base-only dump is
refused with the same base-game/update hint as a base-only `romfs`: include Version 1.1.1 (update v131072).
No working cache or seed is made before that check passes.


## Emulator / console loading

**Confirmed in play:** seed8 loads and plays on Lichii (Eden/yuzu family), 2026-11-09;
reviewer record `plans/playtest/answers.md`, R9-LICHII, main `d3e5c08`.
Install uv and extract the pack as above, then run **Make seed**, give your `.nup` or `.nx` filename or
RomFS folder and **leave the optional Hookshot or Longshot answer empty**. No Hookshot or Longshot
installation is needed. Wait for Verified seed, then follow the steps below instead of Play. Do not run
Play for this route.

1. **Back up this game's entire emulator save folder first.** Start a **New Game** for the seed:
   it takes over the emulator's save slots for this game. The pack's isolated `user` folder
   does not isolate emulator saves.
2. Copy the generated `seed\romfs` folder into
   `%APPDATA%\eden\load\0400486024DEC000\<mod name>\romfs`.
   The final folder must contain overlay subfolders such as `Banc`, not another nested `romfs`.
3. In the game's **Properties > Add-ons**, tick that mod, then launch the game in Lichii and start New Game.
4. To play normally, untick the mod in Add-ons. Restore your backed-up save if you want the pre-seed progress;
   disabling the mod alone does not restore saves.

For reports, name the emulator/version and attach only its own log, not `pack.json`;
no Hookshot or Longshot log is produced on this route. Paste the seed number and settings from `pack.json`
(inside single backticks on Discord).

Other conventional layouts are **untested with Clawshot**:

| Runtime | Generated overlay destination |
|---|---|
| Ryujinx | `mods/contents/0400486024dec000/<name>/romfs` |
| Atmosphere | `atmosphere/contents/0400486024DEC000/romfs` |

Only the Lichii path and loading result above are confirmed. Keep backups before trying another runtime.
Copy generated files locally from your own dump; never redistribute the overlay.

## Publisher

```sh
OOT_ROMFS="$DUMP" uv run python -m clawshot.pack --settings <CS1> --seed "$SEED" --out "$OUTPUT_ZIP"
```

`--romfs <path>` may replace `OOT_ROMFS`; either accepts a RomFS folder, a `.nup` or an `.nx` file. The publisher needs the read-only supported dump to compute
an oracle; testers do not need the publisher's dump. The zip destination must be new and outside both
repository and dump. No existing zip or seed folder is replaced.

The builder positively selects Clawshot `.py`/`.toml` source and launcher templates, root build metadata,
`uv.lock`, README, LICENSE, NOTICE and this guide. Plans, tests, `.git`, environments and generated files
are excluded. It generates a reference from **that exact source snapshot** in a disposable external
folder, hashes it, and discards it. Only `pack.json`'s digest survives, not filenames or resource bytes.
The zip uses fixed timestamps and sorted entries. No new dependency; the vendored reader's MIT licence is included.

RomFS has no NSO build-ID header. Preflight identifies the known `e0f3ccfa` dump by a SHA256 fingerprint
of four existing files (dictionary pack, GameDataList, EventSetting and child Kokiri Dynamic Banc),
not by trusting a folder name or the Hookshot or Longshot version. It is a supported-dump signature, not an
executable identity claim. A modified file elsewhere is caught if it changes the generated seed digest;
this is not a whole-dump integrity scanner.

The output digest is SHA256 over sorted relative UTF-8 paths, each followed by NUL and that file's raw
SHA256 digest. It includes every overlay file, `spoiler.json` and `play-note.md`, not timestamps or
absolute paths. Save/log files are outside the seed folder. Replay requires the included generator/data
and frozen dependency versions; `0.1.0` alone is not a unique source revision. A changed catalogue or
patch must be shipped in a newly built pack with a newly computed digest.

Before sharing a new pack, play it: Make must succeed, Play must open a new game with separate saves,
and the rewards must match the seed. Confirm the log reports `mods: <file> <- <path>` for that pack.
Dry-run verification uses `python -m clawshot.pack.runtime play --root <pack> --dry-run`:
it prints the checked command, environment, mod and log paths without starting anything, preparing
the seed's `user` or `profile` folder, or opening the log. `CLAWSHOT_DRY_RUN=1` also enables this through
the normal Play entry point.

### Maintaining the NUP working set

`src/clawshot/pack/resources.toml` is the single cache definition: exact files, resource-family
patterns, the supported item/shop pack template and fast-start component discovery. A patch that
reads another native resource adds its path there, not another extraction branch in Python.

```sh
CLAWSHOT_WORKERS=1 OOT_ROMFS=<romfs> OOT_NUP=<game.nup> uv run pytest tests/test_pack_nup_dump.py -m dump
```

Run under the project's gate lock, serially. The dump matrix generates and writes complete seeds
from the cache directory **alone**, then compares every output path and byte digest with a separate
full-RomFS generation. It covers each enabled shuffle kind, all forest modes/fast-start skips,
free travel, both hint modes, songs/prices/partial shops and (once present) all Door of Time modes.
Missing inputs fail by RomFS path; missing glob members also fail output equality. Re-run after
each integration/rebase so newly merged patch inputs cannot silently rely on the publisher's dump.
