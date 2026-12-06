# Round 28 — Longshot 4 Play and tracker

## Plan and scope

- cs28a implements the [round scope](r28-overview.md): isolated per-seed profiles for Play and profile-aware tracker discovery; generation and patches are unchanged.
- Existing code uses only `HOS_MODS` and `<output>/user`; no contradictory premise was found. Legacy plans remain unchanged for the same legacy inputs.
- Kareem chose one profile per seed. The orchestrator chose `<output>/profile`, the version frontend, default-version precedence and one-time copying of that seed's earlier saves.
- Engineering choice (cs28a): publish a complete profile by rename; refuse changed copied mod files rather than repair them. Refresh only profile build-selection keys on subsequent Plays.
- Credit: **Goggles of Truth (Abyss)** showed the explicit profile-entry approach. Only the requested summary was consulted; no source or text copied.

## Longshot 4 evidence

Every Longshot 4 claim below is classified; automated Clawshot checks and human play are separate.

- **DOCUMENTED**: `HOS_MODS` was removed; profiles and `LONGSHOT_DEV_MODS` replace it. Detection uses the Launcher 2 library/frontend/built-game layout, not a search for those legacy bytes. [Removed switches](https://git.magicbean.dev/MagicBeanDev/Longshot/src/tag/v4.0.0/docs/dev/reference/switches.md#the-gone-switches).
- **TESTED** (orchestrator, 2026-12-06): the built version's frontend accepts `play --profile <absolute folder>`; its working directory is the version folder. An explicit enabled `local/<folder>` entry loads a plain RomFS mod, including in a previously inventoried profile. A hand-copied unlisted folder in an inventoried profile is disabled.
- **TESTED** (orchestrator): `info --profile <folder> --output json` returns `build.up_to_date`; matching the player's game, language, upscalers, licences and version avoided a rebuild and left launcher files and the original profile unchanged.
- **DOCUMENTED**: profile format keys include `v`, `color`, `game`, `language`, `licenses`, `upscalers`, `version`, `streamline` and `prepare_shaders`. The last two affect build/shader preparation and are included in Clawshot's refresh set. Relative `game` paths are relative to the source profile, so Clawshot resolves that path when making the independent profile. [Profile contract](https://git.magicbean.dev/MagicBeanDev/Longshot/src/tag/v4.0.0/docs/dev/reference/profiles.md).
- **OBSERVED**: the portable launcher uses `LongshotLauncher-data/library.json`, a default version under `versions/`, and `launcher-settings.json`'s `currentProfile`; the profile holds `profile.json`. The version's frontend is `Longshot.exe`, with its built game under `builds/default/`.
- **DOCUMENTED**: installed Windows data defaults to `%LOCALAPPDATA%/Longshot/data`; Linux data to `~/.local/share/longshot`; portable documented data to `Longshot/data` beside the launcher. These defaults are detection candidates, not live-tested installations. [Locations](https://longshot.magicbean.dev/saves/#where-the-files-go).
- **TESTED** (orchestrator, 2026-12-06): a profile with no `saves` folder imports earlier ordinary saves. A private profile holding only `saves/save/<uid>/account.sav` did not import them; later runs showed an empty `saves/save` directory alone also prevents the import. Preparation always creates that directory, with account/options copied if present. Missing options are skipped as before. This boundary is isolated in `_prepare_profile_saves`.
- **TESTED** (orchestrator): a private seed save written by 3.2.0 loaded on 4.0.0 with its seed as the only mod, reached its saved map and ran without a crash for 71 seconds. That run explicitly skipped the title; Clawshot Play does not set `start_slot` or skip-title settings.
- **TESTED** (orchestrator): game logs are shared by profiles of the version, at `builds/default/diagnostics/logs/longshot_log.txt`, with five retained. The app points to that live game log; it never truncates it as a capture file.
- **DOCUMENTED**: `--output user` permits the builder's player-facing windows and error boxes; `json` has no windows. Clawshot player starts use explicit `user`; only preflight uses `json`. Exit 123 means the profile is already playing/building, 121 a build/start failure, 120 no game copy. [Build command and output](https://git.magicbean.dev/MagicBeanDev/Longshot/src/tag/v4.0.0/docs/dev/reference/build.md).
- **DOCUMENTED**: inherited switches override a profile/build switches file. Clawshot removes inherited `HOS_` (filesystem/env-file and headless/scripted run controls) and `LONGSHOT_` (profile, development mods, build roots and executable module controls), plus the renderer's `RX_VK_MENU_SCRIPT`, `RX_VK_SHOTS` and `RX_VK_DUMP` test controls. SDL controller mappings and GPU tuning pass through. A new profile gets an empty `longshot_env.txt`: although a profile file cannot name paths, it can force headless/scripted run modes. Engineering choice (cs28a): do not silently inherit those into a player start, nor the build-folder fallback; tuning may be added deliberately to the seed's own file. Optional `system/*` switches, including Discord status, are copied from the player's current profile only at creation. [Switch precedence, file limits and run controls](https://git.magicbean.dev/MagicBeanDev/Longshot/src/tag/v4.0.0/docs/dev/reference/switches.md).
- **UNTESTED** in game: Clawshot app Play and the tracker following its live profile. Implementation and synthetic checks do not certify these.
- **TESTED** (orchestrator, 2026-12-06, private headless production-preparation driver): detection chose the real library default and profile interface; prepared build keys matched the source profile; `info` reported current and preflight passed. The run loaded `local/seed` with 215 RomFS files, mounted the private save directory and ran without a crash for 31 seconds. Only account/options remained, no slots; the copied mod still matched, and original launcher/profile files were unchanged. This proves preparation plus title boot, not the production windowed start.

## Engineering decisions

- **TESTED** boundary, orchestrator's call: missing account/options do not refuse Play; always create `saves/save` before starting. No ordinary progress or fabricated save bytes.
- **UNTESTED** in game, orchestrator's call: the upgrade is one-way. An output with a Longshot 4 profile refuses a legacy start, with instructions for deliberately deleting that profile (including its Longshot 4 saves); earlier `user` saves are untouched. No hiding, deletion or rewriting by Clawshot.
- **UNTESTED** in app play, orchestrator's call: an open launcher window does not block Play. Running game and version frontend/build do; the builder's documented status 123 handles profile-in-use refusal.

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

**TESTED** (synthetic, final follow-up): the raw tracker layout now recognizes a nested `seed` beside `profile/saves` even without a manifest or `user`, just as it already recognized a sibling `user`. Six cases cover choosing the output root, `seed`, or `spoiler.json`, before and after the first profile save. This changes no Play manifest requirement. After the last code edit, format/lint passed again and the five affected tracker/caller files below passed **98 tests** in 9.42 seconds, with fresh zero-game CIM checks and the same worker/priority/environment limits:

```sh
uv run --with pytest-xdist pytest -n 2 tests/test_tracker_state.py \
  tests/test_tracker_saves.py tests/test_tracker_http.py \
  tests/test_tracker_audit.py tests/test_tracker_logic.py
```

**TESTED** (headless Chrome, synthetic stub installation and injected runners): Game detected the profile route, Play prepared the seed profile and showed its save/shared-log paths, and changing the copied mod produced a visible refusal without another start. Zero JavaScript errors. Inspected private captures (not checked in): `game-longshot4.png`, `play-longshot4.png`, `play-mod-refused.png`. No game or launcher was started by cs28a.

The first lint attempt found a 121-character audit-help line; its printed diagnostic was fixed before the passing checks. The first browser harness used a string-evaluation wait rejected by the app's CSP; switching the harness to locator assertions fixed it without changing product code. Final captures used only an isolated synthetic catalog.

**NOT RUN:** full suite/gate (no GO), dump tests (no format/census change), native game/windowed frontend, interactive pack setup, or a generated native seed by cs28a. **UNTESTED** in game: production windowed Play, a new seed save and live tracker following; the maintainer checklist below remains required.

## Changed files

- Detection/app: `src/clawshot/pack/hookshot.py`, `src/clawshot/pack/runtime.py`, `src/clawshot/app/play.py`, `src/clawshot/app/paths.py`.
- Player wording/surface: `src/clawshot/app/inputs.toml` (four approved strings), `src/clawshot/ui/static/app.js`, `src/clawshot/ui/static/index.html`.
- Pack wording: `src/clawshot/pack/templates/Play seed.bat`, `src/clawshot/pack/templates/setup.ps1`, `src/clawshot/pack/templates/READ ME FIRST.txt`.
- Tracker: `src/clawshot/tracker/seeds.py`, `src/clawshot/tracker/saves.py`, `src/clawshot/tracker/audit.py` (two approved wording-only lines).
- Tests: `tests/test_pack_longshot4.py`, `tests/test_pack_loader.py`, `tests/test_ui_games.py`, `tests/test_tracker_saves.py`, `tests/test_tracker_state.py`.
- Docs/record: `README.md`, `docs/seed-pack.md`, `docs/ui.md`, `docs/tracker.md`, this file.

No generator, patch, release/version, resource-list or seed-content changes.

## Maintainer play checklist (about 10 minutes; not staged)

1. **UNTESTED** (2 min): with the game/frontend closed (the launcher window may remain open), choose a built Launcher 2 home on Game and Detect. View an existing unchanged seed and press Play. Expect the frontend's normal player UI, the seed mod enabled and the loading log naming this seed's profile mod path.
2. **UNTESTED** (4 min): start a new game, observe a known non-spoiler seed effect, save and quit. Confirm progress lives only in this output's `profile/saves`, and the original launcher profile/saves are unchanged.
3. **UNTESTED** (2 min): open Tracker with automatic saves and load/continue the seed. Save again; confirm the shown slot and inventory follow the profile, including an extended slot if used.
4. **UNTESTED** (2 min): quit and Play again. Confirm continued progress and retained seed settings; no rebuild and no repeated copy of ordinary progress. If upgrading an earlier seed, confirm its own copied legacy save loads and `<output>/user` remains unchanged.

## Player wording for maintainer review

The orchestrator approved editing only these four existing side-panel strings; show these to Kareem before merge.
**UNTESTED** in app play; these describe the implemented Longshot 4 route, not a played claim.

The orchestrator also approved two wording-only corrections in `tracker/audit.py`: its docstring and existing `--save-folder` help now describe the seed's own profile/user saves, newest save first. No option or default changed.

| Existing string | Before | After |
|---|---|---|
| runtime help | Only needed for Play. Choose a Hookshot or Longshot game folder (containing bin), or a Longshot Launcher folder: its recorded default build is preferred, otherwise the newest version. Emulator players can skip it. | Only needed for Play. For Longshot 4, build the game in the Longshot Launcher first, then choose its launcher folder or data folder. For Longshot 3 or Hookshot, choose the game folder containing bin; a Longshot 3 launcher folder works too. Emulator players can skip this. |
| runtime note | The game is bin/hookshot.exe or bin/longshot.exe on Windows, bin/hookshot or bin/longshot on Linux. Play keeps saves inside this seed's folder, whichever game you choose, and never touches your normal saves. | Play uses a built Longshot 4 default when the launcher also keeps Longshot 3. Choosing a Longshot 3 game folder itself still uses Longshot 3. Each seed keeps separate saves: profile/saves on Longshot 4, user on Longshot 3 or Hookshot. |
| play help | Start this seed in your chosen Hookshot or Longshot game with its own save folder. Only when Play creates that folder does it copy option.sav and account.sav, plus Longshot's longshot_options.ini, from the game's own user folder (a Longshot Launcher's shared one) if available, not your progress slots. It never overwrites the seed's files. | Play gives this seed separate saves. Longshot 4 copies your current Longshot settings only when it creates profile. If this seed already has Longshot 3 saves in user, it copies those once and leaves user unchanged; otherwise it carries over only your game options, not normal progress. Longshot 3 and Hookshot keep saves in user and copy game options only when that folder is created. |
| play note | Quit a running Hookshot or Longshot game before starting another seed. Play needs Windows or Linux and a game build that can load mods. | Wait for any Longshot start or build to finish and quit any running game before Play. Longshot 4 must be built in the Longshot Launcher first. Later Plays keep the seed's saves and settings. Play needs Windows or Linux. |
