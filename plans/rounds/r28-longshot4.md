# Round 28 — Longshot 4 Play and tracker

## Plan and scope

- cs28a implements the [round scope](r28-overview.md): isolated per-seed profiles for Play and profile-aware tracker discovery; generation and patches are unchanged.
- At round start the code used only `HOS_MODS` and `<output>/user`. Legacy direct-game plan dictionaries remain unchanged; the intended differences are mixed-home default precedence, recognition of running frontends and the one-way profile upgrade refusal.
- Kareem chose one profile per seed. The orchestrator chose `<output>/profile`, the version frontend, default-version precedence and one-time copying of that seed's earlier saves.
- Engineering choice (cs28a): publish a complete profile by rename; refuse changed copied mod files rather than repair them. Refresh only profile build-selection keys on subsequent Plays.
- Credit: **Goggles of Truth (Abyss)** showed the explicit profile-entry approach. Only the requested summary was consulted; no source or text copied.

## Longshot 4 evidence

Every Longshot 4 claim below is classified; automated Clawshot checks and human play are separate.

- **DOCUMENTED**: `HOS_MODS` was removed; profiles and `LONGSHOT_DEV_MODS` replace it. Detection uses the Launcher 2 library/frontend/built-game layout, not a search for those legacy bytes. [Removed switches](https://git.magicbean.dev/MagicBeanDev/Longshot/src/tag/v4.0.0/docs/dev/reference/switches.md#the-gone-switches).
- **TESTED** (orchestrator, 2026-12-06): the built version's frontend accepts `play --profile <absolute folder>`; its working directory is the version folder. An explicit enabled `local/<folder>` entry loads a plain RomFS mod, including in a previously inventoried profile. A hand-copied unlisted folder in an inventoried profile is disabled.
- **TESTED** (orchestrator): `info --profile <folder> --output json` returns `build.up_to_date`; matching the player's game, language, upscalers, licences and version avoided a rebuild and left launcher files and the original profile unchanged.
- **DOCUMENTED**: profile format keys include `v`, `color`, `game`, `language`, `licenses`, `upscalers`, `version`, `streamline` and `prepare_shaders`. `v` and cosmetic `color` are copied only at creation. Subsequent refresh covers the other listed keys. `language` remains a compatibility key: the profile guide calls it non-build, while the build guide's fast-check stamp includes it; preflight remains the oracle. Relative `game` paths resolve against the source profile. [Profiles](https://git.magicbean.dev/MagicBeanDev/Longshot/src/tag/v4.0.0/docs/dev/reference/profiles.md), [build checks](https://git.magicbean.dev/MagicBeanDev/Longshot/src/tag/v4.0.0/docs/dev/reference/build.md).
- **OBSERVED**: the portable launcher uses `LongshotLauncher-data/library.json`, a default version under `versions/`, and `launcher-settings.json`'s `currentProfile`; the profile holds `profile.json`. The version's frontend is `Longshot.exe`, with its built game under `builds/default/`.
- **DOCUMENTED**: installed Windows data defaults to `%LOCALAPPDATA%/Longshot/data`; Linux data to `~/.local/share/longshot`; portable documented data to `Longshot/data` beside the launcher. These defaults are detection candidates, not live-tested installations. [Locations](https://longshot.magicbean.dev/saves/#where-the-files-go).
- **TESTED** (orchestrator, 2026-12-06): a profile with no `saves` folder imports earlier ordinary saves. A private profile holding only `saves/save/<uid>/account.sav` did not import them; later runs showed an empty `saves/save` directory alone also prevents the import. Preparation always creates that directory, with account/options copied if present. Missing options are skipped as before. This boundary is isolated in `_prepare_profile_saves`.
- **TESTED** (orchestrator): a private seed save written by 3.2.0 loaded on 4.0.0 with its seed as the only mod, reached its saved map and ran without a crash for 71 seconds. That run explicitly skipped the title; Clawshot Play does not set `start_slot` or skip-title settings.
- **TESTED** (orchestrator): game logs are shared by profiles of the version, at `builds/default/diagnostics/logs/longshot_log.txt`, with five retained. The app points to that live game log; it never truncates it as a capture file.
- **DOCUMENTED**: `--output user` permits player-facing windows/error boxes; `json` has no windows. Player starts use explicit `user`; preflight uses `json`. In user mode a duplicate profile start focuses the existing window and exits 0. Status 123 reports profile-in-use only in text/JSON/recomplauncher modes; the refusal mapping is retained if returned, not claimed as the user-mode guarantee. Status 121 is build/start failure and 120 no game copy. [Build command and output](https://git.magicbean.dev/MagicBeanDev/Longshot/src/tag/v4.0.0/docs/dev/reference/build.md).
- **DOCUMENTED**: inherited switches override profile/build switch files. Only named routing/load overrides are removed, with individual reasons in `pack/runtime.py`: `HOS_FS_OVERLAY`, `HOS_ENV_FILE`, `HOS_MODS`, `HOS_HEADLESS`, `LONGSHOT_PROFILE`, `LONGSHOT_PROFILE_DIR`, `LONGSHOT_DEV_MODS`, `LONGSHOT_SAFE_START`, `LONGSHOT_GAME_MODULE`, `LONGSHOT_MOD_STORE`, `LONGSHOT_BUILDER_CHANNEL`, `LONGSHOT_BUILDS_DIR`, `LONGSHOT_BUILDER_EXE`, `LONGSHOT_ROOT`. All other inherited variables pass through, including `HOS_SANDBOX`, SDL controller mappings and tuning. [Switch contracts](https://git.magicbean.dev/MagicBeanDev/Longshot/src/tag/v4.0.0/docs/dev/reference/switches.md), [profile routing](https://git.magicbean.dev/MagicBeanDev/Longshot/src/tag/v4.0.0/docs/dev/reference/profiles.md), [builder overrides](https://git.magicbean.dev/MagicBeanDev/Longshot/src/tag/v4.0.0/docs/dev/reference/build.md).
- **DOCUMENTED**: a profile switch file cannot name paths, but can force scripted/headless modes. Engineering choice (cs28a): create an empty `longshot_env.txt` rather than silently inherit those modes or the build-folder fallback. Tuning can be added deliberately to the seed's file. Optional `system/*` switches, including Discord status, copy from the source profile only at creation. [File limits and precedence](https://git.magicbean.dev/MagicBeanDev/Longshot/src/tag/v4.0.0/docs/dev/reference/switches.md).
- **UNTESTED** in game: Clawshot app Play and the tracker following its live profile. Implementation and synthetic checks do not certify these.
- **TESTED** (orchestrator, 2026-12-06, private headless production-preparation driver): detection chose the real library default and profile interface; prepared build keys matched the source profile; `info` reported current and preflight passed. The run loaded `local/seed` with 215 RomFS files, mounted the private save directory and ran without a crash for 31 seconds. Only account/options remained, no slots; the copied mod still matched, and original launcher/profile files were unchanged. This proves preparation plus title boot, not the production windowed start.

## Engineering decisions

- **TESTED** boundary, orchestrator's call: missing account/options do not refuse Play; always create `saves/save` before starting. No ordinary progress or fabricated save bytes.
- **UNTESTED** in game, orchestrator's call: the upgrade is one-way. An output with a Longshot 4 profile refuses a legacy start, with instructions for deliberately deleting that profile (including its Longshot 4 saves); earlier `user` saves are untouched. No hiding, deletion or rewriting by Clawshot.
- **UNTESTED** in app play, orchestrator's call: an open launcher window does not block Play. A running game or version frontend/build does. The duplicate-profile behavior of explicit `--output user` is the documented focus-existing-window behavior, not a guaranteed 123 refusal.
- **DOCUMENTED**, accepted residual (orchestrator, 2026-12-06): keep `play --profile`, not the untested `game` form. All preparation and running-process checks precede `info`; stale info refuses, and successful info is the last operation before spawning the frontend. No atomic no-rebuild guarantee is claimed: changing the version/build inputs between calls, or a game-requested restart with different choices, can invoke Longshot's ordinary visible builder. [Play and restarts](https://git.magicbean.dev/MagicBeanDev/Longshot/src/tag/v4.0.0/docs/dev/reference/build.md).
- **DOCUMENTED**: the runtime also owns shared build logs/caches and profile-external recordings. Clawshot does not modify the player's launcher/profile/save files; this does not promise that a normal Longshot process writes only inside the seed. [Profile storage](https://git.magicbean.dev/MagicBeanDev/Longshot/src/tag/v4.0.0/docs/dev/reference/profiles.md).
- **UNTESTED** in game, orchestrator's call: when copying the seed's own legacy saves, snapshot both manual marks and skips once before publishing the new profile. The verified seed digest and exact account-folder paths identify the namespaces without ambiguity. Existing profiles never copy again; the old namespace stays independent. cs28a's implementation reloads a watching tracker's marks cache on a namespace change. A failed marks write leaves the new profile unpublished and legacy saves unchanged.

## Verification

**TESTED** (synthetic, cs28a, primary integration): `uv run ruff format --check` passed (766 files) and `uv run ruff check` passed. The focused command below passed **314 tests, 1 skipped**, in 30.41 seconds. Fresh fail-closed Windows process checks preceded the run; children ran windowless at BelowNormal priority, `CLAWSHOT_WORKERS=1`, with all three dump variables unset.

```sh
uv run --with pytest-xdist pytest -n 2 \
  tests/test_pack_hookshot.py tests/test_pack_loader.py tests/test_pack_options.py \
  tests/test_pack_longshot4.py tests/test_pack.py tests/test_app.py tests/test_app_play.py \
  tests/test_ui_games.py tests/test_ui.py tests/test_tracker_saves.py \
  tests/test_tracker_state.py tests/test_tracker_http.py tests/test_tracker_audit.py
```

**TESTED** (synthetic): 36 new test functions (27 in the new runtime test file, two HTTP/Player functions, five save-discovery/session functions and two seed-layout functions), with parametrized cases covering Windows/Linux layouts, current profile and default selection, missing builds, integrity/refusal paths, profile creation and repeated Play, settings/save copy-once, migration, empty saves, inherited switches, frontend exits and running-process races. Full legacy plan dictionaries remain equal for the same inputs. Extended save slots 12/98/99 are included; working copies and mod storage are excluded.

**TESTED** (synthetic, initial tracker follow-up): the raw tracker layout now recognizes a nested `seed` beside `profile/saves` even without a manifest or `user`, just as it already recognized a sibling `user`. Six cases cover choosing the output root, `seed`, or `spoiler.json`, before and after the first profile save. This changes no Play manifest requirement. After that code edit, format/lint passed again and the five affected tracker/caller files below passed **98 tests** in 9.42 seconds, with fresh zero-game CIM checks and the same worker/priority/environment limits:

```sh
uv run --with pytest-xdist pytest -n 2 tests/test_tracker_state.py \
  tests/test_tracker_saves.py tests/test_tracker_http.py \
  tests/test_tracker_audit.py tests/test_tracker_logic.py
```

**TESTED** (headless Chrome, synthetic stub installation and injected runners): Game detected the profile route, Play prepared the seed profile and showed its save/shared-log paths, and changing the copied mod produced a visible refusal without another start. Zero JavaScript errors. Inspected private captures (not checked in): `game-longshot4.png`, `play-longshot4.png`, `play-mod-refused.png`. No game or launcher was started by cs28a.

**NOT RUN:** full suite/gate (no GO), dump tests (no format/census change), actual Linux-host execution, native game/windowed frontend, interactive pack setup, or a generated native seed by cs28a. **UNTESTED** in game: production windowed Play, a new seed save and live tracker following; the maintainer checklist below remains required.

## Changed files

- Detection/app: `src/clawshot/pack/hookshot.py`, `src/clawshot/pack/runtime.py`, `src/clawshot/app/play.py`, `src/clawshot/app/paths.py`.
- Player wording/surface: `src/clawshot/app/inputs.toml` (four approved strings), `src/clawshot/ui/static/app.js`, `src/clawshot/ui/static/index.html`.
- Pack wording: `src/clawshot/pack/templates/Play seed.bat`, `src/clawshot/pack/templates/setup.ps1`, `src/clawshot/pack/templates/READ ME FIRST.txt`.
- Tracker: `src/clawshot/tracker/seeds.py`, `src/clawshot/tracker/saves.py`, `src/clawshot/tracker/marks.py`, `src/clawshot/tracker/audit.py` (two approved wording-only lines).
- Tests: `tests/test_pack_longshot4.py`, `tests/test_pack_loader.py`, `tests/test_ui_games.py`, `tests/test_tracker_saves.py`, `tests/test_tracker_state.py`, `tests/test_tracker_marks.py`.
- Docs/record: `README.md`, `docs/seed-pack.md`, `docs/ui.md`, `docs/tracker.md`, this file.

No generator, patch, release/version, resource-list or seed-content changes.

## Maintainer play checklist (about 10 minutes; not staged)

1. **UNTESTED** (2 min): with the game/frontend closed (the launcher window may remain open), choose a built Launcher 2 home on Game and Detect. View an existing unchanged seed and press Play. Expect the frontend's normal player UI, the seed mod enabled and the loading log naming this seed's profile mod path.
2. **UNTESTED** (4 min): start a new game, observe a known non-spoiler seed effect, save and quit. Confirm progress lives only in this output's `profile/saves`, and the original launcher profile/saves are unchanged.
3. **UNTESTED** (2 min): open Tracker with automatic saves and load/continue the seed. Save again; confirm the shown slot and inventory follow the profile, including an extended slot if used.
4. **UNTESTED** (2 min): quit and Play again. Confirm continued progress and retained seed settings; no rebuild and no repeated copy of ordinary progress. If upgrading an earlier seed, confirm its own copied legacy save loads and `<output>/user` remains unchanged.

## Player wording for maintainer review

The orchestrator authorized changes to these four existing side-panel strings.
**UNTESTED** in app play; these describe the implemented Longshot 4 route, not a played claim.

The orchestrator also approved two wording-only corrections in `tracker/audit.py`: its docstring and existing `--save-folder` help now describe the seed's own profile/user saves, newest save first. No option or default changed.

| Existing string | Before | After |
|---|---|---|
| runtime help | Only needed for Play. Choose a Hookshot or Longshot game folder (containing bin), or a Longshot Launcher folder: its recorded default build is preferred, otherwise the newest version. Emulator players can skip it. | Only needed for Play. For Longshot 4, build the game in the Longshot Launcher first, then choose its launcher folder or data folder. For Longshot 3 or Hookshot, choose the game folder containing bin; a Longshot 3 launcher folder works too. Emulator players can skip this. |
| runtime note | The game is bin/hookshot.exe or bin/longshot.exe on Windows, bin/hookshot or bin/longshot on Linux. Play keeps saves inside this seed's folder, whichever game you choose, and never touches your normal saves. | Play uses a built Longshot 4 default when the launcher also keeps Longshot 3. Choosing a Longshot 3 game folder itself still uses Longshot 3. Each seed keeps separate saves: profile/saves on Longshot 4, user on Longshot 3 or Hookshot. |
| play help | Start this seed in your chosen Hookshot or Longshot game with its own save folder. Only when Play creates that folder does it copy option.sav and account.sav, plus Longshot's longshot_options.ini, from the game's own user folder (a Longshot Launcher's shared one) if available, not your progress slots. It never overwrites the seed's files. | Play gives this seed separate saves. Longshot 4 copies your current Longshot settings only when it creates profile. If this seed already has Longshot 3 saves in user, it copies those once and leaves user unchanged; otherwise it carries over only your game options, not normal progress. Longshot 3 and Hookshot keep saves in user and copy game options only when that folder is created. |
| play note | Quit a running Hookshot or Longshot game before starting another seed. Play needs Windows or Linux and a game build that can load mods. | Wait for any Longshot start or build to finish and quit any running game before Play. Longshot 4 must be built in the Longshot Launcher first. Later Plays keep the seed's saves and settings. Play needs Windows or Linux. |

## Review follow-up dispositions

| Finding | Disposition |
|---|---|
| B1, environment security | Fixed: exact named routing/load overrides only; sandbox, SDL and every other inherited variable survive. |
| S1, interrupted refresh | Fixed: unique same-directory temporary file, flushed before atomic replacement; own failed temporary file cleaned, unrelated abandoned files untouched. |
| S2, cosmetic refresh | Fixed: `v` and `color` are creation-only; expected refresh keys in tests are independent of implementation constants. |
| S3, builder race | Left as an explicitly accepted residual by the orchestrator: preserve the tested `play --profile` route and immediate info check; no atomic lock or untested alternate command. |
| S4, malformed JSON | Fixed: filename and backup/retry action, without parser jargon or destructive repair; source-settings link refusal names the source rather than suggesting another output. |
| S5, Linux fixtures | Fixed: fixtures select native binary suffixes, with a simulated Linux frontend-start case. Actual Linux-host execution is not claimed. |
| S6, migrated marks | Fixed: snapshot both tables for each migrated seed account before publication; unchanged source namespaces and no later recopy. Existing trackers reload on the save-namespace switch. |

**UNTESTED** in game: these follow-up changes still require the maintainer's frozen-head driver and windowed play checklist. No new game run by cs28a.

### Follow-up verification

**TESTED** (synthetic, cs28a, after the last product/test edit): format check passed for 766 files and Ruff lint passed. The focused command below passed **386 tests, 1 skipped**, in **34.12 seconds**. A fresh fail-closed CIM check reported zero matching player processes. The run used windowless BelowNormal children, `CLAWSHOT_WORKERS=1`, two pytest workers and no dump variables.

```sh
uv run --with pytest-xdist pytest -n 2 \
  tests/test_pack_hookshot.py tests/test_pack_loader.py tests/test_pack_options.py \
  tests/test_pack_longshot4.py tests/test_pack.py tests/test_app.py tests/test_app_play.py \
  tests/test_ui_games.py tests/test_ui.py tests/test_tracker_saves.py \
  tests/test_tracker_state.py tests/test_tracker_http.py tests/test_tracker_audit.py \
  tests/test_tracker_marks.py tests/test_tracker_logic.py
```

**TESTED**: eleven added test functions (eighteen parametrized cases) cover abandoned refresh files, partial-write/replace failures and retry, malformed profile/library/settings JSON including invalid UTF-8, simulated Linux startup, once-only marks/skips snapshots, failed migration publication, per-seed/account separation, unreadable preferences and a live tracker namespace/cache switch. Existing tests now independently assert creation-only cosmetics and the complete inherited-environment contract, including sandbox and SDL preservation. No test starts a real frontend.

**TESTED** (headless Chrome): the real Play button showed the malformed seed-profile refusal in the global alert, with the filename and backup action. The corrupted bytes were retained; no frontend was started and no JavaScript errors occurred. Inspected private capture (not checked in): `play-profile-json-refused.png`. The harness used the real consent control and alert, not DOM/state injection, after another zero-game CIM check.

Follow-up files: `src/clawshot/pack/hookshot.py`, `src/clawshot/pack/runtime.py`, `src/clawshot/tracker/marks.py`, `src/clawshot/tracker/saves.py`; `tests/test_pack_longshot4.py`, `tests/test_tracker_marks.py`, `tests/test_tracker_saves.py`, `tests/test_ui_games.py`; `docs/seed-pack.md`, `docs/ui.md`, `docs/tracker.md`; this record. The earlier approved `tracker/audit.py` wording and four side-panel strings are retained unchanged by this follow-up.

**UNTESTED** in game: the follow-up's migrated tracker marks/skips still need the maintainer's upgrade/replay check alongside the existing 2/4/2/2-minute play rows. Full/dump gates and an actual Linux host were not run. No resources-list entry was added.
