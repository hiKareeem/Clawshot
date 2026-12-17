# Round 31 — Remember Checks and optionally reopen Tracker

**At the time of the original plan: built, not played.** See [Played results](#played-results)
for the later app check. App only: no generator, patch, pack, data or version change.

## Decisions and behaviour

- Kareem, 15 December 2026: remember the Checks choices, but make reopening the last tracked seed an
  app preference, **off by default**. He approved the proposed wording that day: **Reopen my last seed
  when Clawshot starts**. Help: “Tracker, Checks and OBS will follow the same seed, save folder and slot.
  Settings still starts on Recommended.” One row next to the startup update choice, separate from presets.
- **In logic for**, **Show**, **Hide finished areas** and folded areas follow the player across seeds.
  Review opens areas temporarily without changing the normal folds. Vanilla pick-ups stays browser-local.
- Turning reopening on remembers the current successful tracking selection, including **Use selected seed**.
  A later successful Track seed replaces it. An empty save field keeps following the seed's own Play saves;
  **Newest saved slot** stays automatic. Turning reopening off forgets the selection without stopping the
  current tracker. It never starts Play, selects a seed on Generate or restores the spoiler switch.
- This track chose a separate `tracker.json` beside `paths.json`: older versions reject new keys in the
  folder file. It stores the four choices and, only when enabled, tracking paths, slot choice and a check
  for a changed seed, not the settings string, rewards or spoiler consent. An unreadable file is left alone;
  the app explains that changes last only for this session.
- Reopening checks the exact spoiler file, even for raw folders and packs with the same seed number and
  settings. App outputs also need to pass the existing file check. This happens before Tracker looks for
  slots or reconciles hand marks with a save. A rejected folder cannot retire a mark. If the check fails, the app
  forgets the unusable selection and says once in Tracker: “Clawshot couldn't open your last seed, so choose
  a seed to track.” OBS waits at **Choose a seed in the app**. The round lead clarified that labelled OBS
  still shows the seed number when tracking, as before. No new warning, path, hash or settings appear there.
- Apply, **Use these settings in this version** and **Enter a shared seed** accept one matching pair of
  backticks or quotes, or a triple-backtick block with an optional language. The two fields keep line breaks.
  The same version, payload and option checks run after unwrapping. The generator CLI reads raw CS1 directly,
  not the app's versioned strings; it hasn't changed.

[Tracker](../../docs/tracker.md#obs-browser-source) previously instructed players to choose a seed after
restart. [The UI guide](../../docs/ui.md) described Tracker but did not impose that requirement. The app's
OBS restart help did, and now qualifies it. The [README](../../README.md) and [site](../../site/tracker.html)
reported the stable link, not mandatory reselection, so neither changed. No site publication.

## Proof

Before the change a headless Edge profile kept Adult and Open and in logic on reload at port 59216.
With a second app server at port 56095 the same profile had neither storage key and showed Either age and
All checks. The browser treated the new port as a different site.

Focused synthetic checks, dump variables unset, no player game found, one generator worker, BelowNormal and
windowless. Ruff format check and lint passed on all ten changed Python files. The first focused run showed
a blank extra warning ahead of the save warnings. The restart sentence now uses the idle status instead.
The pre-layout run passed **251 tests**, including moved, changed, unreadable and replaced outputs, a missing
save folder, turning reopening back off, an automatic versus pinned slot, wrapper variants, damaged payloads,
unknown options and a backtick inside a string. No OBS expectation changed.

```sh
uv run ruff format --check src/clawshot/app/{tracker_preferences,sharing,carryover,obs_words}.py src/clawshot/ui/{server,tracker}.py tests/{test_ui_remember,test_ui_sharing,test_tracker_logic_ui,test_tracker_options}.py
uv run ruff check src/clawshot/app/{tracker_preferences,sharing,carryover,obs_words}.py src/clawshot/ui/{server,tracker}.py tests/{test_ui_remember,test_ui_sharing,test_tracker_logic_ui,test_tracker_options}.py
CLAWSHOT_WORKERS=1 uv run --with pytest-xdist --with playwright pytest -n 2 -q \
  tests/test_ui_remember.py tests/test_tracker_http.py tests/test_tracker_logic_ui.py tests/test_tracker_options.py \
  tests/test_obs_controls.py tests/test_obs_projection.py tests/test_app_carryover.py tests/test_ui_sharing.py \
  tests/test_ui_presets.py tests/test_ui_browser.py::test_settings_import_reveals_errors_without_scrolling_on_success \
  tests/test_ui_browser.py::test_closed_shelf_explains_only_the_selected_ages_unmet_release \
  -k 'not test_shared_seed_replays_identical_output and not paired_shared_recipe_and_generation and not test_preset_and_explicit_compatibility_requests_write_identical_synthetic_seed_bytes'
```

Playwright opened the real app and OBS loopback pages on six starts with a temporary profile, private library,
updates disabled and invented folders and saves. OBS opened before the app page. The four choices survived a
change of seed, off stayed idle, on followed the pinned older slot in a custom folder, the missing seed warned
once and the next start did not repeat it. Unreadable preferences gave defaults and still allowed tracking.
The full OBS URL stayed the same; `obs.json` and `paths.json` stayed byte-identical. Backticks, an older
fenced string and a shared fenced string worked in the app. Reviewed the private driver screenshots
`settings.png`, `checks.png`, `reopen.png` and `missing.png` (link masked). No full suite, dump tier, seed
build, output comparison against main, packaged app, game or OBS Studio run. No claim of in-game acceptance.

After the round lead's screenshot review, the reopen sentence sits directly below **Track seed**.
The six-start headless check passed again with placement and recovery checks added to a private copy:
`position/missing.png` shows the sentence between the buttons and the spoiler checkbox, with 13 pixels
of space on each side. OBS still said **Choose a seed in the app**. Choosing another seed cleared the
sentence, put progress back beside the inventory and updated OBS. Reviewed `position/settings.png`,
`position/checks.png` and `position/reopen.png` too. **38 tests passed** after this move:

```sh
CLAWSHOT_WORKERS=1 uv run --with pytest-xdist pytest -n 2 -q tests/test_ui_remember.py \
  tests/test_tracker_logic_ui.py::test_obs_never_shows_warnings tests/test_tracker_options.py tests/test_obs_controls.py
```

### Review: replaced seeds and hand marks

Review found that a changed placement could pass the header check, and that checking after a save poll
could erase a mark belonging to a replacement. The remembered check now includes the SHA-256 of the very
bytes the tracker parsed. It doesn't change which marks belong to a seed. A failed reopen clears only
`last` in `tracker.json`, not the preference or Checks choices. Picking the seed by hand still lets a
save-confirmed check supersede a hand mark.

**165 focused tests passed** after this fix, with the same isolation as above. Ruff format check and
lint passed on the five affected Python files.

```sh
CLAWSHOT_WORKERS=1 uv run --with pytest-xdist pytest -n 2 -q tests/test_ui_remember.py \
  tests/test_tracker_http.py tests/test_tracker_marks.py tests/test_tracker_saves.py \
  tests/test_tracker_state.py tests/test_tracker_audit.py tests/test_tracker_logic.py \
  tests/test_tracker_name_wording.py::test_old_seed_updates_only_key_fallbacks_in_memory_and_preserves_marks_and_save_ids \
  tests/test_obs_controls.py tests/test_obs_projection.py
```

The clipboard-free **driver-v3** passed all ten starts. Reviewed `driver-v3/settings.png`,
`driver-v3/checks.png`, `driver-v3/reopen.png` and `driver-v3/missing.png` for the original cases.
`driver-v3/notes.png` shows both the marked and skipped checks after a normal restart. Swapping only
two placements in a raw folder and then a pack left Tracker, Checks and OBS idle in both cases.
`driver-v3/replacement.png` shows the warning after putting the marked seed back in place of another
one with a save that would retire its mark. The notes file and save stayed byte-identical. The synthetic
test also selected that seed by hand afterwards: the save retired the mark and the skip remained.
No game, build, dump tier or full suite was run for these review changes.

## Kareem's check — one row, about two minutes

Use a same-version seed with saved progress and working in-logic checks. No game start, packet or save edit.

1. With reopening off, track the seed. In Checks choose **Adult** and **Open checks**, hide finished areas
   and fold one open area. Close Clawshot and start it again. Tracker should wait for a seed; the two menus
   and checkbox should keep your choices. Track the same seed and check the fold.
2. Note the save folder and slot. Turn on **Reopen my last seed when Clawshot starts** in Settings and
   restart. Without picking a seed, check that Tracker and Checks are already following it with that save
   choice. Spoilers should be off and Settings on **Recommended**. If an OBS source is already set up, the
   same link should follow it. Leave reopening on or turn it off as preferred.

Keep both restarts; drop the optional OBS look first if short on time.

## Played results

**Reopen the last seed · 17 December 2026 · Longshot 4.1.0 · `891446a9` (after `f3dee6a3`).**
With reopening enabled, the player restarted Clawshot with a sample seed, a chosen save folder
and a specific slot. The checklist also asked whether **Open checks** and **Hide finished areas**
came back. The player reported “everything worked as expected” for [both app checks](r31-app-ux.md#played-results)
together. The saved choices and restart on Tracker were confirmed separately, not the appearance
of Checks after restarting. This did not cover every filter, folded areas or both restarts in the
earlier plan.
