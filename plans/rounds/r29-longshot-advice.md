# Round 29 — Longshot plain-build advice

## Scope and decision

Kareem approved correct instructions for 0.3.11 on 10 December. Clawshot building the plain game itself
is later work. This branch starts at `e0410ec0ffa65e435f815754723207f00619b1f3`, independently of the
withdrawn recorded-build attempt `4a3bff6364b17ad718f8d43b04c2df59a628c502`; that attempt must not merge.
No version bump, build-selection change, profile-preparation change or automatic build is included.

## Evidence

**DOCUMENTED:** [Longshot build reference, Where things are](https://git.magicbean.dev/MagicBeanDev/Longshot/src/branch/main/docs/dev/reference/build.md)
distinguishes a version's ordinary `builds/default` game from `builds/<stamp>`, which serves a profile's
code mods. [Profiles, The build: the mods stamp](https://git.magicbean.dev/MagicBeanDev/Longshot/src/branch/main/docs/dev/reference/profiles.md#the-build-the-mods-stamp)
explains the profile-dependent choice. A completed code-mod stamp does not establish that a plain
seed profile can play. `version.json.build` is not used as the seed's build selector.

**OBSERVED, supplied by the maintainer:** a launcher profile with code mods built a stamped 4.1.0
copy only. A new launcher profile without mods, selecting 4.1.0 and played once, created another
version entry with a default build. Released Clawshot 0.3.10 then detected that selected entry without
a refusal. These observations were not repeated for this branch and do not establish that this
branch's new messages or Play work on a real install.

## Behavior

- The existing default-build check remains authoritative. A completed stamped copy never makes a
  seed playable or becomes an alternative built-game recommendation.
- If the plain game is missing or incomplete and another complete build exists in that version,
  or the selected profile lists extra mods, explain the separate code-mod copy and plain-copy need.
  Built-in `system/` entries alone do not constitute extra mods; seed preparation already retains
  those built-ins. An extra mod entry triggers the advice even if its toggle is off.
- Give the same instruction in detection, the preflight refusal, help and guides:

  In the Longshot Launcher, make a profile with no mods, choose this Longshot version for it, press Play once, close the game, keep that profile selected, then check again.

- Keep the ordinary unbuilt-game advice when there is no extra-mod or completed-stamp context.
  A missing frontend with an otherwise complete plain build also retains that ordinary advice.
- Show the version label from the completed stamp or optional `version.json.name` when the missing
  default cannot supply it. These are display metadata only; optional unreadable metadata is ignored.
  Name the checked default folder and offer another version only if its own default game is built.
- A seed never uses the launcher profile's extra mods, including the speedrun timer. This is wording
  about existing behavior, not a change to inheritance, saves, version selection or the start plan.
- No advice copies were found in `app/settings.toml`; the runtime inputs live in `app/inputs.toml`.
  The only READ ME FIRST template found is the English pack template.

## Changed files

- [Detection and shared instruction](../../src/clawshot/pack/hookshot.py).
- [Preflight refusal wording only](../../src/clawshot/pack/runtime.py).
- [Runtime input and Play help](../../src/clawshot/app/inputs.toml).
- [Bundled READ ME FIRST](../../src/clawshot/pack/templates/READ%20ME%20FIRST.txt).
- [README](../../README.md), [seed-pack guide](../../docs/seed-pack.md), [UI guide](../../docs/ui.md).
- [New synthetic regressions](../../tests/test_pack_longshot_advice.py): eight cases covering stamp-only
  copies with and without profile mods; mod context without a stamp; coexistence with a default;
  ordinary unbuilt cases including built-ins only; alternatives with and without a plain game.
- [Existing caller assertions](../../tests/test_pack_longshot4.py):
  `test_launcher2_missing_build_or_profile_is_actionable_not_legacy_fallback` now expects plain-profile
  instructions for missing game/version files in its extra-mod profile fixture; missing-frontend
  advice is unchanged. `test_preflight_refuses_stale_missing_or_failed_builds_without_start` checks
  the new no-mods-profile actions instead of the superseded generic launcher-preparation wording.

## Verification boundary

The new regressions were authored before product edits, but **were not executed failing-first**:
Kareem was playing and the explicit restriction prohibited pytest. Verification is limited to scoped
Ruff formatting/lint. No functional pass or baseline failure is claimed.

**UNRUN:** `test_pack_longshot_advice.py`, `test_pack_longshot4.py`, and caller/UI checks, including
`test_app_play.py`, `test_ui_games.py`, `test_ui_longshot_detection_browser.py` and detection tests in
`test_app.py`. The maintainer runs focused tests after play ends. No pytest, seed generation, build,
launcher, game, browser driver or real-install inspection was performed for this branch.

**UNTESTED:** the new Game-page rendering, new refusal messages and their real-install workflow.
The maintainer's already-observed no-mods-profile cure is evidence for the instructions, not a played
acceptance of this branch. No additional game run is requested during the current play session.
