# Round 29 — Longshot 4 detection

Status: built, not played. Focused detection, caller, pack and headless Game-page checks pass.

## Scope and decisions

The orchestrator requested a detection-only repair for a report against Clawshot 0.3.8 and Launcher 2:
the launcher said its Stable v4.0.0 game was installed and ready, while Clawshot said the default version
was not built. The reporting player's files are unavailable. No real installation, profile, save or game
was read or started for this work.

The implementation follows the current launcher profile's explicit version ID. A missing or null version
uses the library default; an invalid selected ID is refused, not silently replaced. Missing/unreadable
profiles still prevent Play: choosing a version does not make the profile safe to copy. Both selected IDs
use the existing single-folder-name validation. An unused invalid default does not override a valid
explicit profile choice. No selection falls back just because another version is built.

Settings-directed `dataFolder` / `portableHome` candidates precede conventional data homes. When a
settings file directs the choice, its `currentProfile` selects the profile, rather than a stale library's
settings. The existing legacy and directly selected `bin` layouts retain their separate detection path.

The orchestrator expanded scope after Longshot 4.1's release to cover the documented Launcher 2.1 split:
the library record may be in the settings root while versions and profiles remain in the data root.
Detection keeps those paths separate. Precedence is explicit:

1. A settings-named `dataFolder`, otherwise `portableHome`, selects the data home. Its settings-root
   `library.json` wins over a retained data-root record.
2. With no named home, use the documented settings-root registry and its platform's data root:
   installed Windows separates launcher settings from `Longshot/data`; Linux separates `launcher`
   from its parent data directory.
3. Fall back to legacy data-root libraries. The documented new portable `Longshot/data` layout
   precedes the retained `LongshotLauncher-data` layout when both are present without a redirect.

The registry's position never relocates `versions` or `profiles` into the settings folder. No migration,
deletion or write is performed on an installation.

An unbuilt selection names the exact version folder checked. If another version has a frontend, game
binary and version line, the message names that folder and asks the player to choose it for their current
profile in the launcher. It never changes the player's choice. The Game page already displays the reason
as plain text, so no new UI control is needed. Profile contents and licence receipts are never printed.

The chosen library ID travels with detection into the start plan and seed profile preparation. Preparation
keeps that planned ID even if the player's profile changes between planning and preparation; a later
Play plan detects the current choice again. No other profile-preparation behavior changes. An explicit
ID is retained separately from the resolved folder name, so a linked version folder cannot rename it.

The orchestrator approved the README, contextual UI help, pack instructions and guide wording corrections.
Every pack's `READ ME FIRST.txt` differs from main only by the approved profile-first/no-silent-switch
wording and its line wrapping. Generated seed resources and placements do not change from this wording.
No generator settings, placements, generated RomFS, resource manifest, Longshot runtime, launcher code
or public option changed. Clawshot's start plan/preparation changes only the passed version ID.

## Evidence

### DOCUMENTED

Facts below are restated, not copied code. Public documentation was read on 8 December 2026; some pages
already describe Launcher 2.1 / Longshot 4.1, rather than the reporting player's 2.0 / 4.0.

- [Profiles, `profile.json` v1](https://git.magicbean.dev/MagicBeanDev/Longshot/src/branch/main/docs/dev/reference/profiles.md):
  the profile's `version` selects the version it plays; no version means the launcher's default.
  This documents profile-first selection, not an automatic fallback to some other built version.
- [Where Longshot keeps files, launcher settings and player data](https://git.magicbean.dev/MagicBeanDev/LongshotLauncher/src/branch/main/docs/paths.md):
  `library.json` records the default choice; versions have their own folders; a folder without its
  version record is not a complete installed version. Custom data paths and retained older portable
  and AppImage layouts are described. The **DOCUMENTED Launcher 2.1** settings root owns the library
  record; the data root owns versions and profiles. Synthetic tests exercise this split and retained
  2.0 data-root records. Both real-install 2.1 detection and the upgrade/coexistence case remain **UNTESTED**.
- [How the launcher calls the builder, Play](https://git.magicbean.dev/MagicBeanDev/LongshotLauncher/src/branch/main/docs/builder.md):
  Home, Versions and shortcut Play use the version's frontend with a profile folder.
- [Updates and saves, Where the files go](https://longshot.magicbean.dev/saves/#where-the-files-go):
  installed, portable and Linux data locations; a version's ordinary built game is in `builds/default`.
- [Advanced setup, command line](https://longshot.magicbean.dev/settings/advanced/#start-the-game-from-the-command-line):
  start the version frontend, not the inner game binary, and give it a profile.
- [Getting started](https://longshot.magicbean.dev/install/) and
  [Longshot 4.0 announcement](https://longshot.magicbean.dev/news/longshot-4-0-0/):
  launcher and game have separate version numbers; build before Play; Launcher 2 replaced the earlier launcher.

No Longshot source files were opened. Documentation links to source were not followed.

### OBSERVED — supplied by the orchestrator, not repeated here

A portable library had nine version folders: one built v4.0.0 game and eight frontend-only folders with no
build or version record. That installation's current profile named the same ID as the library default.
The player report and these layout facts support the failure hypotheses, but do not establish which
hypothesis affected the reporting player.

### Repository trace

- `pack/hookshot.py`: previously first library candidate and library default only.
- `app/paths.py::detect_game`: JSON projection, including the detection reason.
- `ui/static/app.js::detect`: displays that reason using `textContent` on Game.
- `pack/runtime.py::launch_plan` / `_profile_plan`: frontend, working directory and log all use the
  detected version folder; `prepare_profile` previously copied the source profile's version independently.
- `app/play.py`: uses the shared checked plan; no independent version selection.
- `tracker/seeds.py::save_folder`: follows the seed's `profile/saves` (or legacy `user`), not a library
  version folder. No tracker implementation change is needed.

### UNTESTED

No launcher, frontend or game was executed. The reporting player's layout and actual readiness remain
unknown. Linux/AppImage checks are synthetic, not native platform play. Launcher 2.1's separate
settings/data layout is DOCUMENTED and covered by invented trees, but UNTESTED on a real installation.
The exact Home-page selection on Launcher 2.0/2.1 still needs the human cross-check below. Full gates
and dump tests are not run by this track; the change touches neither formats nor census.

## Tests and verification

New synthetic edge cases cover both versions built, only the profile version built, only the default
built, neither built, missing/null profile version, two libraries with settings pointing to the second
(`dataFolder` and both `portableHome` forms), unreadable profile, and invalid/path-bearing profile IDs.
Existing missing-profile and malformed-profile cases remain in the focused file. New headless browser
cases use the real HTTP detector and Game page at narrow and desktop widths, checking both successful
profile-first selection and the unbuilt/alternative-folder message.

Eight added split-root cases cover Windows/Linux with 2.1 only, 2.0 only, coexisting different defaults,
and an old unbuilt default; two settings-named-home variants verify that profiles/versions are looked
up in the redirected data home even when only the settings root has a library.

Existing tests changed:

- `test_profile_repeated_play_refreshes_only_build_keys_and_preserves_seed_state`: its version assertion
  now requires the plan's chosen ID, not a newly edited source ID under an old plan; all other build-key
  refresh and state-preservation assertions are unchanged.
- `test_launcher2_missing_build_or_profile_is_actionable_not_legacy_fallback`: the `library-default`
  case removes the profile's explicit version so it actually exercises fallback-default validation.
  Its assertions and all other parameters are unchanged. An added case separately checks that a valid
  explicit profile choice does not depend on an unused malformed default ID.

After the final detection/plan/test edits, with a successful player-process query showing zero matching
game/frontend processes, windowless BelowNormal processes, `CLAWSHOT_WORKERS=1`, and all three dump
variables unset:

- `uv run ruff format --check src/clawshot/pack/hookshot.py src/clawshot/pack/runtime.py tests/test_pack_longshot4.py tests/test_ui_longshot_detection_browser.py`:
  four files already formatted.
- `uv run ruff check` on those same four files: passed.
- `uv run --with pytest-xdist --with playwright pytest -n 2` with the focused selection below:
  **273 passed, 1 skipped, 17.54 seconds**. This includes all 29 new detector cases and four headless
  Edge/Chromium Game-page cases. No full suite, dump tier, real-dump seed generation or game run was performed.

Focused selection: `test_pack_longshot4.py`, `test_pack_hookshot.py`, `test_pack_loader.py`,
`test_pack_options.py`, `test_pack.py`, `test_app_play.py`, `test_ui_games.py`, `test_ui_longshot_detection_browser.py`;
the two detection tests in `test_app.py`; the layout/save-folder and newest-profile/user tests in
`test_tracker_state.py`; the migrated-marks profile-preparation test in `test_tracker_saves.py`.

The four final screenshots were opened and inspected: checked and alternative folders wrap without
horizontal clipping; the built profile version is displayed correctly. The contextual help now gives the
same profile-first/no-silent-switch rule as the guides and pack template. An exact old-wording
`git grep` across `src`, `docs` and `tests` found no remaining copies or other-language variants.
The desktop help panel scrolls for the long diagnostic; the main detection result is fully shown.
Private screenshot names (not committed):

- `ui-shots/longshot-not-built-620.png`
- `ui-shots/longshot-not-built-1280.png`
- `ui-shots/longshot-built-620.png`
- `ui-shots/longshot-built-1280.png`

### Pack wording / written-seed proof

A private two-pack comparison used main's old template and this branch's template with otherwise
identical current source, seed/settings and the house's invented two-location world. It ran the real
generator and writer through the synthetic fixture, not a real dump. The reference seed's three written
files were byte-identical; manifests and seed digests matched. Among **333 archive members**, only
`READ ME FIRST.txt` differed. Normalized template text differed only by the approved wording; all other
text was identical. This isolates the template change, not every source/doc difference from a full
main-branch build. The branch also intentionally ships its changed detection/source/help files.
Both process checks (before focused pytest and before this comparison) found zero game processes.
Throwaway comparison/QA scripts were removed after their successful run.

## Changed files and lines

| File | Lines |
| --- | --- |
| `src/clawshot/pack/hookshot.py` | 67; 120–279; 370–371 |
| `src/clawshot/pack/runtime.py` | 305; 410 |
| `src/clawshot/app/inputs.toml` | 16 |
| `src/clawshot/ui/static/app.js` | 1195, comment only |
| `src/clawshot/pack/templates/READ ME FIRST.txt` | 37–38, wording/wrapping only |
| `README.md` | 41–44 |
| `docs/seed-pack.md` | 22–25; 82–83 |
| `docs/ui.md` | 57–58; 429–431 |
| `tests/test_pack_longshot4.py` | 129–281; 321–322; 431 |
| `tests/test_ui_longshot_detection_browser.py` | New file |
| `plans/rounds/r29-longshot-detect.md` | New round record |

## Three-minute maintainer checklist

Detection only: no seed packet, save baseline or slot is needed. Inputs: this branch's Clawshot build and
an existing Longshot 4 / Launcher 2 installation. Do not press the game's Play button for this row.

1. **One minute — establish the launcher's choice first.** In the launcher, note the current profile in
   the header and the version shown for its Home-page Play. On Versions, select that version and use
   **Open folder**. Confirm privately that its folder ID matches the current profile's `version`, or the
   library default if the profile names none. Do not publish profile contents or licence fields. This is
   the remaining Launcher 2.0-specific selection check; if they differ, stop and report the difference.
2. **One minute — detect the launcher folder.** In Clawshot, click **Game**, browse to the launcher
   folder and click **Detect**. With the current built version, expect `Longshot v4.0.0` (or the actual
   installed release), `Longshot 4 profile saves`, and the current profile's folder, without “not built
   yet”. Other frontend-only versions must not make this built selection fail.
3. **One minute — cross-check the data home.** Browse to the active data folder and click **Detect**
   again. Expect the same version and profile. If the current selection really is unbuilt, expect “This
   version is not built yet”, its checked version folder and, if another built game exists in that library,
   the other folder plus the instruction to choose it for the current profile. Do not change defaults,
   profiles, saves or files merely to manufacture this case.

Pass: the selected version and profile match the launcher's current choice, and both folder selections
agree. Failure text must name the actual checked folder, not silently start a different version.
This row does not prove game startup, save/continue or tracker play. No optional rows to drop.
