# Round 30 — Linux Longshot frontend detection

## Report and scope

A Linux player's directory listing showed a version frontend named `Longshot.x86_64`, alongside
an unsuffixed `builds/default/longshot-game` and its version file. Clawshot 0.3.11 called that
version unbuilt. The listing supplies filenames, not executable contents or an in-game pass.

The cause matches the source: the frontend search omitted `.x86_64`; the plain/custom game checks
also incorrectly inherited the frontend's suffix. The requested source audit found one additional
direct blocker: the native-start platform guard rejected `.x86_64` even on Linux.

## Fix

- Linux frontend preference: `Longshot`, `Longshot.x86_64`, then the existing `.exe` inspection
  fallback. Windows keeps its existing `.exe`, then unsuffixed preference.
- Plain and custom game checks use the platform's **game** suffix, independent of frontend name:
  unsuffixed on Linux, `.exe` on Windows. Unknown-platform inspection retains the Windows fallback;
  unsupported-platform launch refusal is unchanged.
- The start guard accepts the exact Linux frontend name `Longshot.x86_64` on Linux. Windows and
  foreign/compound filename refusal controls remain intact.
- Play's command uses the detector's resolved frontend. The launch-line branch uses that same
  installation/plan resolution; no separate frontend lookup is added to the display.

The complete requested search was inspected. `player_user` already classifies non-`.exe` paths
as Linux, so it needs no change. Legacy `bin` lookup and binary/platform helpers are unrelated to
this version-frontend layout and remain unchanged. No staging, game/launcher start, real
installation write, native game-data read, version bump or gate lock is required.

## Regression coverage

Synthetic fixtures reproduce the reported version ID and filenames, using small stand-ins rather
than game binaries. Their test version string is deliberately synthetic. The two primary regression
cases must fail on archived `e37819352690a408e1abd4d398669c15c232df90` source before the fixed-source
checks pass: detection/Play command, and native-start admission. The archive is private and is not
vendored into the repository.

The layout-case matrix covers full, no-build, custom-only and missing-version-file states on forced
Linux and Windows. This mirrors the optional shell script's four cases without running its
hard-coded main-checkout detector against the wrong source. Additional checks cover frontend order,
platform-independent game naming, wrong-OS/compound names and read-only file hashes. The existing
cross-platform layout test now explicitly forces the platform matching its synthetic binary suffix.

## Verification

- **Red proof:** the two primary regressions both failed against the pristine archived `e3781935`
  implementation, as expected: the reported layout was marked unbuilt and the start guard called
  the Linux frontend another system's binary. The test process printed and checked its archived
  source path; this is not a mocked failure.
- **Fixed source:** 333 passed, 1 skipped in 33.77 seconds across ten focused synthetic test files.
  The existing Linux process-name test's synthetic symbolic-link `/proc` is skipped on this host.
  All 24 new Linux/layout/preflight cases passed.
- Ruff format, lint and explicit F821 passed for all four touched Python files after the last
  source/test edit. Pytest used `-n 2`, one Clawshot worker and BelowNormal priority, dump variables
  unset, with fresh successful zero-game process checks before both phases. No lock was acquired.
- The requested first git-only launch-line rebase had no conflict. Its final rebase is refreshed
  onto the verified fix before the combined resolver/display checks and handoff.

No game/launcher start, staging, real installation write, dump/native game-data read, real seed
build or version bump occurred. A synthetic plan/guard pass is not an observed Linux game launch;
no such launch is attempted here.
