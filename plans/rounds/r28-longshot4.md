# Round 28 — Longshot 4 Play and tracker

**Status:** shipped in [Clawshot 0.3.8](https://github.com/hiKareeem/Clawshot/releases/tag/v0.3.8).
Windows new-seed Play, save/Continue and tracker checks are **PLAYED** on Longshot 4.0.0 with a private
test build. Migration and the release boot are **AUTOMATED**, not human acceptance; Linux Play and the
remaining human checks are **PENDING**. See [Played results](#played-results) for code and receipt scopes.

## Plan and scope

- Implementation follows the [round scope](r28-overview.md): isolated per-seed profiles for Play and profile-aware tracker discovery; generation and patches are unchanged.
- At round start the code used only `HOS_MODS` and `<output>/user`. Legacy direct-game plan dictionaries remain unchanged; the intended differences are mixed-home default precedence, recognition of running frontends and the one-way profile upgrade refusal.
- Kareem chose one profile per seed. The orchestrator chose `<output>/profile`, the version frontend, default-version precedence and one-time copying of that seed's earlier saves.
- Engineering choice: publish a complete profile by rename; refuse changed copied mod files rather than repair them. Refresh only profile build-selection keys on subsequent Plays.
- Credit: **Goggles of Truth (Abyss)** showed the explicit profile-entry approach. Only the requested summary was consulted; no source or text copied.

## Implementation evidence before player checks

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
- **DOCUMENTED**: a profile switch file cannot name paths, but can force scripted/headless modes. Engineering choice: create an empty `longshot_env.txt` rather than silently inherit those modes or the build-folder fallback. Tuning can be added deliberately to the seed's file. Optional `system/*` switches, including Discord status, copy from the source profile only at creation. [File limits and precedence](https://git.magicbean.dev/MagicBeanDev/Longshot/src/tag/v4.0.0/docs/dev/reference/switches.md).
- **UNTESTED at implementation freeze**: app Play and the tracker following its live profile. The later Windows results below supersede this pre-play status only for the cases actually exercised.
- **TESTED** (automated, 2026-12-06, private headless production-preparation driver): detection chose the real library default and profile interface; prepared build keys matched the source profile; `info` reported current and preflight passed. The run loaded the seed mod, mounted the private save directory and ran without a crash for 31 seconds. Only account/options remained, no slots; the copied mod still matched, and original launcher/profile files were unchanged. This proved preparation plus title boot, not the production windowed start.

## Engineering decisions

- **TESTED** boundary, orchestrator's call: missing account/options do not refuse Play; always create `saves/save` before starting. No ordinary progress or fabricated save bytes.
- **UNTESTED** in game, orchestrator's call: the upgrade is one-way. An output with a Longshot 4 profile refuses a legacy start, with instructions for deliberately deleting that profile (including its Longshot 4 saves); earlier `user` saves are untouched. No hiding, deletion or rewriting by Clawshot.
- **UNTESTED** in app play, orchestrator's call: an open launcher window does not block Play. A running game or version frontend/build does. The duplicate-profile behavior of explicit `--output user` is the documented focus-existing-window behavior, not a guaranteed 123 refusal.
- **DOCUMENTED**, accepted residual (orchestrator, 2026-12-06): keep `play --profile`, not the untested `game` form. All preparation and running-process checks precede `info`; stale info refuses, and successful info is the last operation before spawning the frontend. No atomic no-rebuild guarantee is claimed: changing the version/build inputs between calls, or a game-requested restart with different choices, can invoke Longshot's ordinary visible builder. [Play and restarts](https://git.magicbean.dev/MagicBeanDev/Longshot/src/tag/v4.0.0/docs/dev/reference/build.md).
- **DOCUMENTED**: the runtime also owns shared build logs/caches and profile-external recordings. Clawshot does not modify the player's launcher/profile/save files; this does not promise that a normal Longshot process writes only inside the seed. [Profile storage](https://git.magicbean.dev/MagicBeanDev/Longshot/src/tag/v4.0.0/docs/dev/reference/profiles.md).
- **AUTOMATED**, not hand-played: copying a seed's own legacy saves snapshots both manual marks and skips once before publishing the new profile. The verified seed digest and exact account-folder paths identify the namespaces without ambiguity. Existing profiles never copy again; the old namespace stays independent. The tracker reloads its marks cache on a namespace change. A failed marks write leaves the new profile unpublished and legacy saves unchanged. The later production migration receipt is recorded below.

## Verification before player checks

These are historical implementation checks, not new executions for this closure or the release gate.

**TESTED** (synthetic, primary integration): `uv run ruff format --check` passed (766 files) and `uv run ruff check` passed. The focused command below passed **314 tests, 1 skipped**, in 30.41 seconds. Fresh fail-closed Windows process checks preceded the run; children ran windowless at BelowNormal priority, `CLAWSHOT_WORKERS=1`, with all three dump variables unset.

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

**TESTED** (headless Chrome, synthetic stub installation and injected runners): Game detected the profile route, Play prepared the seed profile and showed its save/shared-log paths, and changing the copied mod produced a visible refusal without another start. Zero JavaScript errors. Inspected private captures (not checked in): `game-longshot4.png`, `play-longshot4.png`, `play-mod-refused.png`. These checks started no game or launcher.

**NOT RUN for the implementation handoff:** full suite/gate, dump tests, actual Linux-host execution, native game/windowed frontend, interactive pack setup or a generated native seed. Subsequent human checks and automated game runs are recorded separately below; these exclusions are not the published release's gate results.

## Changed files

- Detection/app: `src/clawshot/pack/hookshot.py`, `src/clawshot/pack/runtime.py`, `src/clawshot/app/play.py`, `src/clawshot/app/paths.py`.
- Player wording/surface: `src/clawshot/app/inputs.toml` (four approved strings), `src/clawshot/ui/static/app.js`, `src/clawshot/ui/static/index.html`.
- Pack wording: `src/clawshot/pack/templates/Play seed.bat`, `src/clawshot/pack/templates/setup.ps1`, `src/clawshot/pack/templates/READ ME FIRST.txt`.
- Tracker: `src/clawshot/tracker/seeds.py`, `src/clawshot/tracker/saves.py`, `src/clawshot/tracker/marks.py`, `src/clawshot/tracker/audit.py` (two approved wording-only lines).
- Tests: `tests/test_pack_longshot4.py`, `tests/test_pack_loader.py`, `tests/test_ui_games.py`, `tests/test_tracker_saves.py`, `tests/test_tracker_state.py`, `tests/test_tracker_marks.py`.
- Docs/record: `README.md`, `docs/seed-pack.md`, `docs/ui.md`, `docs/tracker.md`, this file.

No generator, patch, release/version, resource-list or seed-content changes.

## Original maintainer play checklist

This is the pre-play scope, not the current status. The later results below identify which parts were
actually exercised; optional migration and extended-slot cases are not implied by the new-seed checks.

1. **UNTESTED** (2 min): with the game/frontend closed (the launcher window may remain open), choose a built Launcher 2 home on Game and Detect. View an existing unchanged seed and press Play. Expect the frontend's normal player UI, the seed mod enabled and the loading log naming this seed's profile mod path.
2. **UNTESTED** (4 min): start a new game, observe a known non-spoiler seed effect, save and quit. Confirm progress lives only in this output's `profile/saves`, and the original launcher profile/saves are unchanged.
3. **UNTESTED** (2 min): open Tracker with automatic saves and load/continue the seed. Save again; confirm the shown slot and inventory follow the profile, including an extended slot if used.
4. **UNTESTED** (2 min): quit and Play again. Confirm continued progress and retained seed settings; no rebuild and no repeated copy of ordinary progress. If upgrading an earlier seed, confirm its own copied legacy save loads and `<output>/user` remains unchanged.

## Player wording for maintainer review

The orchestrator authorized changes to these four existing side-panel strings.
The strings describe the implemented route. The later Windows player checks and still-pending cases are distinguished in Played results below.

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

The follow-up's pre-play checks are recorded below. Later production migration and human new-seed checks are recorded in Played results; they do not certify every workflow or platform.

### Follow-up verification

**TESTED** (synthetic, after the last product/test edit): format check passed for 766 files and Ruff lint passed. The focused command below passed **386 tests, 1 skipped**, in **34.12 seconds**. A fresh fail-closed CIM check reported zero matching player processes. The run used windowless BelowNormal children, `CLAWSHOT_WORKERS=1`, two pytest workers and no dump variables.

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

**PENDING** human acceptance: migration of an already-played Longshot 3 seed, the return-to-3 refusal and Linux Play. Production migration and release boot evidence are **AUTOMATED**, not substitutes for those human checks. No resources-list entry was added.

## Played results

All dated receipts below are from **2026-12-06**. Sources are the release-preparation played ledger and
its maintainer receipts: the **15:12** new-seed report, **18:52** driver/preparation retest, **14:25**
production migration and **19:46 “0.3.8 PUBLISHED”** release-chain record. No private artifacts or seed
contents are reproduced here.

Code keys:

- **Private test build**: `f24ea8cacd3b04cf8643cbb1779d38cd7c025e43`, whose app still displayed 0.3.7.
  It is included in the released history; it was not the published 0.3.8 download.
- **Release**: `4daf2e3a9c0645858b1890bb39dd6e1f7fe5eff5`, tag `v0.3.8`.
- A **PENDING** row names the released implementation, not a head on which that case was played.

| Check and operator | What was seen and its limit | Longshot build | Code | Receipt | Status |
|---|---|---|---|---|---|
| Kareem — Game detection | Game recognised the built runtime. | 4.0.0, Windows | Private test build | 15:12 report, check 1 | PLAYED |
| Kareem — new seed start and save | After the unsuccessful first start recorded below, another start loaded normally and a new game saved. | 4.0.0, Windows | Private test build | 15:12 report, check 2 | PLAYED |
| Kareem — Play again, Continue and tracker | Play continued the seed's save; Checks and the tracker followed the tested chests after saving. This is not every source, item or slot. | 4.0.0, Windows | Private test build | 15:12 report, check 3 | PLAYED |
| Kareem — launcher-preparation refusal after a graphics driver update | Play asked him to open the Longshot Launcher and build, then try Play again. He opened the launcher and started the normal game there once, which let Longshot finish preparing; he closed it, and Play then worked. Clawshot started no build. | 4.0.0, Windows | Private test build | 18:52 report and preparation reading | PLAYED |
| Kareem — first-start GPU device loss and later retest | The first start on NVIDIA 621.24 ended before title with GPU device loss. It did not repeat in four starts on 621.47: one normal-profile launcher start and three seed starts. Cause not established. | 4.0.0, Windows | Private test build for seed starts; normal-profile launcher control | 15:12 crash reading; 18:52 retest and log readings | PLAYED |
| Automated run — production migration and second preparation | Copied the seed's own 3.2.0 saves, current Longshot profile settings, manual marks and skips once. A second preparation changed no profile files; the original user folder remained unchanged. The tracker followed the profile saves and copied marks/skips. | 3.2.0 save → 4.0.0 | Private test build | 14:25 production migration receipt | AUTOMATED |
| Automated run — migrated save load | The copied 3.2.0 save loaded on 4.0.0 without a crash. Title bypass was a test-only shortcut, not Clawshot Play behavior. No human migration play is claimed. | 4.0.0, headless | Private test build | 14:25 production migration receipt | AUTOMATED |
| Automated run — published release boot | Reached a mounted save through the release code's own prepared profile on 4.0.0; no crash or fatal error was recorded and the player's files were unchanged. This was a boot check, not a windowed gameplay or Continue check of the release download. | 4.0.0, headless | Release | 19:46 “0.3.8 PUBLISHED” release-chain receipt | AUTOMATED |
| Human migration from Longshot 3 | No hand-play acceptance of the save/settings/marks/skips move; the evidence above remains automated only. | 3.2.0 → 4.0.0, not hand-played | Release implementation; no played head | Played ledger, migration pending row | PENDING |
| Human return-to-3 refusal | No hand-play check of the refusal or deliberate profile removal; earlier user saves are not rewritten by the implementation. | Longshot 3, not played for this case | Release implementation; no played head | Played ledger, return-refusal pending row | PENDING |
| Linux Play | No native Linux Play acceptance. Synthetic binary-name/layout cases do not establish Linux gameplay. | Linux, not played | Release implementation; no Linux run head | Played ledger, Linux pending row | PENDING |

No pytest, seed build, browser driver or game was run for this record-only closure.
