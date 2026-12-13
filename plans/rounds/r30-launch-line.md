# Round 30 — read-only launch target

Kareem approved one read-only line beside Play: **Launches: profile name, Longshot version**.
The source profile is the Longshot launcher's current selection, not an assumed profile named
Clawshot. There is no picker or change to version selection, plain-build requirements or launch policy.

## Implementation

- The existing installation resolver retains the selected profile's display name, falling back to
  its resolved folder identity when that optional name is absent or invalid. Its launch-target
  property formats the profile and resolved build version, with a short not-ready/unknown hint.
- The Game detector and actual launch plan use that same property. The started-game snapshot keeps
  the actual plan's target rather than recomputing it from a later launcher selection.
- One paragraph appears beside the existing Play button. The read-only preview refreshes on showing
  the result, returning to the app and after a running game exits. Existing Detect and preview share
  readiness-state presentation. Edited paths discard stale responses. While a game is running,
  the line names its actual started target; the next target refreshes after it exits.
- The preview reads metadata only and does not remember paths, create profiles, read saves, build
  or start native programs. No Longshot installation is written.

The behavior is covered by synthetic unit/HTTP cases and screenshot-free headless browser cases:
Default 4.0 versus Clawshot 4.1, profile-version fallback to the library default, an unavailable plain
build, unknown metadata/name, a changed launcher selection and the actual running-plan snapshot.
Read-only cases compare the invented launcher trees before/after. Browser cases inspect the actual
Play surface at narrow and desktop widths; no screenshots are taken.

## Original launch-line verification

Before integrating the Linux frontend fix:

- Focused synthetic pytest: **275 passed, 1 skipped**, 57.74 seconds, `-n 2`, one Clawshot worker,
  BelowNormal, all dump variables and screenshot output unset. The skipped existing Linux process
  name test requires a synthetic symbolic-link `/proc`; it is not a launch-line failure.
- Eight touched Python files: `ruff format --check`, `ruff check` and explicit `ruff check --select
  F821` all passed. `node --check` passed for the shipped UI script.
- Sixteen new unit/HTTP/headless UI cases passed. The browser checked the actual one-line Play
  surface at 620 and 1280 pixels without taking a screenshot. Invented launcher trees stayed
  unchanged by detection/preview; actual-start testing used an injected runner, never an executable.

The selected files were `test_app_launch_line.py`, `test_ui_launch_line_browser.py`,
`test_pack_longshot4.py`, `test_pack_longshot_advice.py`, `test_pack_loader.py`,
`test_pack_options.py`, `test_pack.py`, `test_app_play.py`, `test_app.py`, `test_ui.py` and
`test_ui_longshot_detection_browser.py`. The legacy execution regression still checks every
pre-existing command/environment/save field exactly; additive display metadata is outside that
execution contract, with its own profile/version tests.

A fresh successful game-process query found no Longshot/Hookshot before pytest. No game/launcher
start, screenshot, native game-data read, real seed build, dump suite, full suite or Longshot
installation write occurred. The round record's relative link was checked statically.
The [UI guide](../../docs/ui.md) describes the line and refreshing the launcher selection.

## Linux integration verification

Rebased cleanly onto Linux fix `d9aa2008b199b1fdd0650679c46a582164862427`; there were no conflicts.
The [Linux fix record](r30-linux-frontend.md) contains the two failing-before regressions, complete
suffix audit and standalone verification. An additional launch-line unit case recreates the reported
Linux layout and asserts that the displayed target and Play command share the resolved
`Longshot.x86_64` installation and version, without modifying it.

After that last test edit, combined focused synthetic verification passed **354 tests, 1 skipped**
in 54.75 seconds across thirteen selected test files, including all 24 Linux regression cases and
17 launch-line unit/headless cases. The skip is the same host-inapplicable Linux process-name test.
All nine affected Python files passed Ruff format/lint and explicit F821; the shipped UI script
passed `node --check`. Runs used `-n 2`, one Clawshot worker, BelowNormal and fresh zero-game
preflights, with dump variables/screenshots unset and no lock.

No game, launcher, staging, real installation write, native game-data read or real seed build ran.
Forced-Linux fixtures on this host do not claim an observed native Linux launch.
