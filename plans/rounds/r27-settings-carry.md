# Round 27: saved settings and update carry-over

## Status and decision

The base feature is built and focused-file verified on 4 December 2026; Claude reports a 22/22 headless pass on `e26bab8f`. Kareem approved the wording and chose a button click rather than automatic last-used restoration. Claude requested report-value polish afterward; this revision uses control labels and readable values and has a separate headless-v2 driver. No in-game result is claimed.

Kareem's request, verbatim:

> We might want to look into saving presets, think that's something we can do? I keep needing to re-select everything with each update since the settings strings don't carry over.

Claude approved named user presets, explicit older-string carry-over, the conflict policy and release snapshots. Kareem's wording answer, verbatim: “1. Yes, perfect.” His automatic-last-used answer, verbatim: “2. No, a button click is fine.” Keep Recommended on startup; do not implement automatic last-used restore.

This change affects application preferences and form loading only. It adds no generator setting, changes no default, and does not change seed logic, placement, resources, output metadata, the CS1 encoding or the share-string format. Cross-version reuse of choices is not exact seed reproduction.

Claude confirmed that the supplied task brief is the whole round specification; there is no round overview. Assigned ownership covers app sharing/preferences, settings/preset schema and built-ins, the settings panel and its HTML/CSS, their tests, and one new settings-reference section. Existing entrance/pickup documentation, app setting-help metadata and all tracker files are outside this track.

## Confirmed baseline behavior

| Fact | Source |
| --- | --- |
| Import requires the installed `Clawshot-<version>` prefix; a mismatch produces “This string needs … Open that version of Clawshot to make the same seed.” | [sharing.py](../../src/clawshot/app/sharing.py), `import_settings` |
| Windows uses the Clawshot folder under roaming application data; macOS uses Application Support; Linux uses an absolute XDG config directory or the home config directory. The file is `paths.json`, outside the installation. | [preferences.py](../../src/clawshot/app/preferences.py), `user_preferences_path` |
| Preferences currently remember paths, seed-library roots and update-check consent/state, not settings. Writes use a temporary file and replacement under a lock. | [preferences.py](../../src/clawshot/app/preferences.py), `_valid_value`, `Preferences` |
| Startup always loads Recommended. The settings form is in-memory; it is not restored between launches. | [server.py](../../src/clawshot/ui/server.py), `Application.call`, GET schema; [app.js](../../src/clawshot/ui/static/app.js), startup |
| Defaults and Recommended are the two built-in presets. | [presets.toml](../../src/clawshot/app/presets.toml) |
| Unknown top-level form keys are rejected; values, held choices, logic overrides, dependencies and exclusions receive further validation. | [schema.py](../../src/clawshot/app/schema.py), `validate`; [settings.py](../../src/clawshot/settings.py), `validate_logic_overrides` |
| CS1 contains only overrides against the originating release's defaults. `CS1` alone contains no option values. Instantiating today's Settings from an old payload cannot recover old omitted defaults. | [fill.py](../../src/clawshot/generate/fill.py), `Settings.to_string`, `Settings.from_string` |

The tagged source confirms sparse CS1 behavior. Its defaults and the earlier-release fixture have now been checked with the tag's own code, as recorded below. The supplied 0.3.4 string is used only as a settings regression input; no seed information is inferred from it.

## Approved player behavior

### Named presets

- Keep Defaults and Recommended, with their existing values and behavior. Show saved presets beside them, after the built-ins, sorted by name.
- Add **Save these settings…**. It saves the currently validated form, including Advanced settings and inactive values, under a player-supplied name. It does not save a seed number, dump path, output path, placement or settings string.
- Names are trimmed Unicode text, 1–80 characters, compared case-insensitively for collisions. Defaults and Recommended are reserved. Render names as text, never HTML or filenames.
- A saved entry loads by its name. Selecting one replaces the form rather than merging into the previously selected preset. Show its carry-over report beneath the preset controls. A clean load needs only the one-line success message.
- Each saved entry has **Overwrite** and **Delete** actions, with confirmation. Built-ins have neither. Saving under an existing name offers the same overwrite confirmation; it never silently replaces it.
- Save and Overwrite are disabled while validation is pending, while the form is invalid, or while generation is running. Loading remains subject to the existing generation/editing safeguards.
- Deleting an entry does not reset the displayed form, delete a seed or change another entry. Cancel changes nothing. A failed persistent write must not display a success message.
- Loading/migrating never rewrites the stored original. Overwrite is the player's explicit acceptance of the current values and version.
- Retain Recommended startup. No automatic last-used setting, checkbox, implicit autosave or startup preference is implemented. Named presets address repeat selection without silently restoring experimental choices.

### Updating and loading a saved entry

1. Start from the current generator's Defaults, not Recommended and not the current form.
2. Interpret the source values using the source version/schema. Apply only explicitly declared rename/value migrations.
3. Retain every individually supported setting and list member. Ignore stale keys, unsupported values and retired controls individually, with a report for each loss. For a partly stale multi-selection, retain supported members; do not silently replace the entire selection. For a scalar that cannot carry, use its current default.
4. Treat `logic` overrides individually as well: retain supported explicit overrides, discard only unsupported ones with a report, and derive UI switches from the surviving canonical logic. Never store or replay two competing copies of a switch. Preserve existing explicit-false semantics.
5. List newly introduced controls absent from the saved schema, at current Defaults. A new choice within an existing multi-selection is not automatically selected. Preserve older default-valued choices when they remain supported, even if today's default differs.
6. Run the unchanged complete app validator. Do not greedily discard fields until a combination passes: the order of fields must not decide player intent. If supported values now conflict as a group, populate the retained form and report the validator's existing reason; disable generation, Save and Overwrite until corrected. No canonical/share string is published for an invalid form. This is not rejection of the whole preset: retained controls remain editable.
7. Display a short plain list of losses, renames and added controls. Keep it visible until another load or explicit dismissal; ordinary edits do not silently erase it. The report never includes a seed's rewards or locations beyond the player's own named exclusion settings.

**Approval includes the conflict policy above: keep supported choices visible for correction rather than guessing which dependent choice to reset.** All existing safety and beatability restrictions remain in force.

### Older settings strings

- Keep **Apply** and **Enter a shared seed** strictly exact-version, including their existing mismatch message. Neither silently migrates or starts generation.
- In Settings, a well-formed older-version prefix exposes **Use these settings in this version** beside the existing import controls. Show the seed-difference warning before the player presses it. Typing or pasting alone changes no controls.
- Pressing this separate action loads values through the same carry-over/report path as a saved preset. It leaves the current seed number unchanged. It produces a normal current-version share string only after full validation.
- A mismatch in Enter a shared seed keeps its refusal, with directions to Settings for reuse of choices; it does not treat the old seed number as a reproduced recipe.
- Use an application-only raw CS1 reader before current Settings construction, so one old unknown key cannot abort compatibility loading. The existing strict decoder, encoder, import and shared-seed routes remain unchanged. The reader validates the whole envelope/object, rejects malformed payloads and bounded-decompression overflow, then reports individual unsupported fields. This is a compatibility read path, not a new share format or writer.
- Ship compact source-default/schema snapshots for the repository's released CS1 versions. Obtain them from each release tag's own code in separate worktrees after execution is permitted; record tag/commit provenance. Deduplicate identical snapshots. Store only settings defaults and control identifiers, not copied implementation, world graphs or game data.
- Reconstruct old omitted Settings defaults before applying today's validation. Do not freeze the old world's derived logic or access rules into a current seed. New controls are identified from source control identifiers, not mistaken for every field absent from a sparse payload.
- For an older development version without a known release snapshot, allow its explicit CS1 values to carry, but explicitly identify missing source defaults as unknown. Use today's Defaults for omitted fields and label these “Not recorded in the source,” never falsely “Added since.” No network or runtime download is required.
- Malformed strings and unsupported encodings are refused without changing the form. Newer-version strings retain today's refusal; the new action is for older versions, not a downgrade promise.

## Approved public wording

Placeholders in braces are substituted, not displayed literally. Setting/choice/default names use existing presentation labels where available; unknown fields use their literal key. Values are displayed as text. Existing validation errors and existing exact-version refusal text stay unchanged.

| Surface | Exact wording |
| --- | --- |
| Preset area heading | `Presets` |
| Preset area help | `Save your choices to use again after an update. Presets do not include a seed number.` |
| Save action and dialog title | `Save these settings…` |
| Name input label | `Preset name` |
| Save dialog help | `Give these settings a name. Defaults and Recommended cannot be replaced.` |
| Save dialog buttons | `Save preset` · `Cancel` |
| Empty/long name | `Use a preset name from 1 to 80 characters.` |
| Reserved name | `Defaults and Recommended are built-in presets. Choose another name.` |
| Saved status | `Saved “{name}”.` |
| Load accessible name/help | `Load preset “{name}”` |
| Clean load status | `Loaded “{name}”.` |
| Saved-entry actions | `Overwrite` · `Delete` |
| Action accessible names | `Overwrite preset “{name}”` · `Delete preset “{name}”` |
| Overwrite dialog title | `Overwrite preset?` |
| Overwrite confirmation | `Replace “{name}” with the settings shown now?` |
| Overwrite buttons | `Overwrite preset` · `Cancel` |
| Overwritten status | `Updated “{name}”.` |
| Delete dialog title | `Delete preset?` |
| Delete confirmation | `Delete “{name}”? Your current settings and saved seeds will not change.` |
| Delete buttons | `Delete preset` · `Cancel` |
| Deleted status | `Deleted “{name}”.` |
| Missing entry after another edit | `This preset is no longer saved. Choose another preset or save these settings again.` |
| Failed preset write | `Your preset change could not be saved. Your saved presets have not changed. Try again.` |
| Unreadable preset entry, readable preferences | `Some saved presets could not be read. Your other presets and saved folders are still available.` |
| Older-string action | `Use these settings in this version` |
| Warning before that action | `The same seed number will make a different seed than the old version did.` |
| Shared-seed mismatch guidance | `To reuse only these settings, open Settings and choose “Use these settings in this version”.` |
| Successful compatibility import | `Settings carried over from Clawshot {version}.` |
| Carry-over report heading | `Settings carried over` |
| Switch and empty-value display words | `On` · `Off` · `None` |
| Nondefault internal value row | `{setting}: {value}.` |
| Report loss subsection | `Not carried over` |
| Removed/unknown option row | `{setting}: no longer available; ignored.` |
| Unsupported scalar row | `{setting}: {old value} is no longer allowed; using {default}.` |
| Unsupported list member row | `{setting}: {old value} is no longer allowed; removed from the selection.` |
| Unsupported logic override row | `{setting}: {old value} is no longer supported; override removed.` |
| Retired control row | `{setting}: no longer available; using {default}.` |
| Rename subsection | `Renamed` |
| Rename row | `{old setting} → {new setting}: {value}.` |
| Explicit value translation row | `{setting}: {old value} → {new value}.` |
| Rename collision row | `{old setting}: not carried over because {new setting} is already recorded.` |
| Added-control subsection | `Added since Clawshot {version}` |
| Added-control row | `{setting}: {default} (default).` |
| Unknown-source subsection | `Not recorded in the source` |
| Unknown-source warning | `The original defaults for Clawshot {version} are unknown. Settings not recorded in this string use this version’s defaults.` |
| Clean compatibility report | `All recorded settings carried over.` |
| Unresolved-combination heading | `Some settings need your attention` |
| Unresolved-combination instruction | `Your supported choices are shown below. Fix the settings error before generating or saving a preset.` |
| Invalid compatibility string | `These settings could not be read. Paste the whole Clawshot settings string.` |
| Oversize compatibility payload | `This settings string is too large to load.` |
| Dismiss report button | `Dismiss report` |

No new tooltips, placeholder text, automatic-last-used messages, or setting labels are planned. Existing setting help and validation errors remain the authority; error details accompany the combination instruction rather than being replaced by a vague success.

## Persistence and migration design

Claude's storage ruling: use a separate `presets.json` beside `paths.json`, under the same lock and atomic replacement pattern. Old releases never read this file. Its versioned container holds a list of records with `name`, `generator_version`, complete canonical Settings `values`, and `known_options` (the visible source control identifiers). Store JSON-native arrays, booleans and numbers; no CS1/share string or seed number. Saving captures canonical validated Settings, not UI-projected switches or effective generation output.

The complete values preserve choices that happened to equal an older default. `known_options` distinguishes a new UI switch backed by an existing logic object from one the player already had. Optional `logic_defaults` metadata records the originating defaults of those switches, without duplicating selected values: unchanged defaults never materialize extra overrides or change CS1, while a changed default can preserve the old supported choice during explicit carry-over. Release snapshots include the same metadata. The container version is independent of generator version and CS1.

Preset reading validates the container structurally, not against today's option schema. Stale-but-well-formed values remain loadable for reporting. Isolate a malformed saved entry rather than losing other presets; preserve unreadable originals during startup and later edits. Modify presets under the preferences lock and atomic replacement, leaving `paths.json` unchanged. Stage mutations so a failed write leaves both the prior saved collection and its success state unchanged. Never put preset data in an installation, game folder, seed output or pack.

The separate-file ruling supersedes the initial preference-key proposal: older Clawshot releases can still read and write their existing paths/preferences without touching new presets. The format permits a later automatic entry without a format revision, but none is created now.

Actual renames belong to one small application-only `RENAMES` table in [carryover.py](../../src/clawshot/app/carryover.py). Each row contains the source-version range, old dotted setting path, new dotted path and optional explicit old/new value pairs. No fuzzy matching, guessed equivalence or implicit boolean/number conversion. An explicitly present destination wins and the old key is reported. Rules apply once in declared order; ambiguous/cyclic declarations are rejected. Nested `logic` names use the same table. No released rename was identified, so the production table is empty; synthetic mappings exercise the mechanism and version boundaries.

Every real mapping requires a tagged source fixture demonstrating the old contract and a test of the destination value, source-version boundary, destination collision and report. Synthetic mappings test the mechanism without pretending an option was actually renamed. Existing preference-path rename handling is separate and unchanged.

## Implementation boundary

- New app-only carry-over module: raw compatibility reading, snapshot lookup, the one rename table, field filtering, structured reports and unchanged final `validate` call.
- [preferences.py](../../src/clawshot/app/preferences.py): structurally checked preset persistence and atomic CRUD. Retain the existing file/location and unrelated values.
- [schema.py](../../src/clawshot/app/schema.py): reuse its current defaults, metadata, types and override validation; extract helpers only where necessary to avoid a second policy. Do not weaken strict `validate` for ordinary callers.
- [sharing.py](../../src/clawshot/app/sharing.py): retain current functions' exact strict behavior. Compatibility lives behind a separate explicit operation.
- [server.py](../../src/clawshot/ui/server.py): Claude granted the import gap after line 31, GET schema lines 131–155, and new routes after line 192 for authenticated preset actions and compatibility loading. Existing strict import/shared-seed handling at lines 182–192 stays behavior-identical.
- [app.js](../../src/clawshot/ui/static/app.js), [index.html](../../src/clawshot/ui/static/index.html), and narrowly scoped existing CSS: preset actions, confirmations, explicit import action, plain accessible report. Use the existing request-revision guard to prevent a late response overwriting later edits.
- [settings reference](../../docs/settings.md): add exactly one new section for saved presets, update reports, exact replay versus reuse, startup behavior and the separate storage file. Leave existing entrance and world-pickup sections unchanged. Do not edit app setting-help metadata or tracker files. Kareem approved the proposed wording before implementation.
- Claude additionally granted one application-only [release.py](../../src/clawshot/ui/release.py) `EXTRA` entry for `settings_releases.json` and its archive regression. The released archive's actual snapshot bytes are loaded to carry the tagged fixture in that test. The seed-pack source whitelist and `resources.toml` are unchanged.
- Focused app/schema/sharing/persistence/UI tests; historical string and snapshot provenance. No generator, world, patch, pack, resource-list or version changes.

## Verification and unchanged-seed proof

The automated results below were obtained after the synthetic-only GAME CLOSED authorization and successful player-process queries. This track ran no full suite, real-dump generation, dump-tier test, headless driver or boot; Claude's separately reported headless result is credited below.

1. App/persistence cases: save all settings (including defaults, Advanced values and explicit-false overrides); independent Preferences/Application restart; overwrite/delete/cancel; duplicate/reserved/Unicode names; corrupt entry isolation; unrelated paths/consent/roots preserved; failed atomic write; deleting does not change the form or seed library. Startup remains Recommended and no auto-write occurs.
2. Carry-over cases: one removed key beside valid settings; invalid enum/integer/type with bool distinct from int; partially stale multi-selection; supported and unsupported nested logic siblings; retired setting; new control at default; changed historical default; renamed key/value and collision; dependency conflict without order-dependent resets; repeated loads do not mutate the source. Preserve existing disabled-option, exclusion and numbered-map restrictions.
3. Sharing cases: exact-version import and shared-seed behavior/error text unchanged; other-version strict routes still refuse and leave jobs idle; explicit older import succeeds and reports; malformed/bounded/unknown-source cases; no number/output/job mutation; the supplied literal 0.3.4 string stays accepted on its exact version and yields the same canonical CS1. Do not print decoded player choices in public records.
4. Historical oracle: 17 detached release-tag worktrees supplied their own Settings defaults and visible-control/boolean-default metadata, deduplicated into 8 snapshots. Tag/commit provenance is bundled with each version. The `v0.3.3` tag's own encoder and decoder produced and checked the committed earlier-release string fixture. Only the string and provenance are committed; its decoded oracle and collection script stay private. Tests also exercise bare `CS1` from `v0.1.1` and the supplied 0.3.4 string, including save/restart/load without changing its canonical bytes.
5. Byte proof: encoder/decoder/share code, generator/version/defaults and generation inputs are unchanged. Permanent tests compare direct Settings with save/restart/load and equivalent carried-over requests: identical canonical/share strings, complete synthetic output file sets/bytes, spoiler, play note and output digest. A separate two-case harness compares the unchanged baseline with this worktree on the same tiny synthetic world and private seed number, including every written file and the returned canonical settings. Existing [sharing output tests](../../tests/test_ui_sharing.py) and [settings behavior tests](../../tests/test_settings.py) also pass. Preference names, reports and CRUD never enter GenerationRequest or output. This proves application transparency, not identical seeds across generator versions.
6. Scoped checks and focused app/schema/sharing/persistence/transport callers ran with pytest-xdist `-n 2`, `CLAWSHOT_WORKERS=1`, BelowNormal, windowless, one run at a time, with dump variables unset. The source-only release extraction constructed Settings and encoded/decoded the fixture; it did not generate a seed or read a game dump.
7. The private headless-v2 driver uses the real no-open UI with temporary preferences and a temporary seed-library root in both process modes. It never discovers the player's seed library. It includes Claude's proven locator-options fix and checks readable report values in B4/B9, default internal omissions and retained nondefault internal detail rows. It has not been executed by this track.

A native seed remains governed by the unchanged [architecture contract](../01-architecture.md). Nothing here changes what logic counts or how any resource is written. Existing settings strings, share strings and already-built seeds remain untouched; choosing different settings is always an explicit player action.

## Acceptance and handoff

### Changed files

- `src/clawshot/app/`: `carryover.py`, `preset_store.py`, `preset_words.py`, `preferences.py`, `schema.py`, `settings_releases.json`.
- `src/clawshot/ui/`: `server.py`, `release.py`, `static/app.js`, `static/index.html`, `static/style.css`.
- `tests/`: `test_app_presets.py`, `test_app_carryover.py`, `test_ui_presets.py`, `test_ui_release.py`, `settings_carry_release.json`.
- [Settings reference](../../docs/settings.md): one new section only; this round record.

The original sharing functions, built-in presets, app setting-help metadata, tracker, generator, world, patchers, pack source whitelist, resource list and version are unchanged.

### Checks run

59 new test functions cover persistence, compatibility, transport, archive delivery and readable report values, including parameterized edge cases. Final selected results after report polish:

| Check | Result |
| --- | --- |
| `uv run ruff format --check` and `uv run ruff check`, 11 changed Python files | Pass |
| `py_compile`, 11 changed Python files and 4 private harness files | Pass |
| `node --check src/clawshot/ui/static/app.js` | Pass |
| Front-end version ordering: stable, pre-release, shortened, newer and malformed prefixes | 14 passed |
| PowerShell focused-launcher syntax | Pass |
| Focused app/schema/sharing/preferences/transport/archive callers, 14 files | 471 passed, 83.92 s |
| Unchanged baseline versus this worktree, all synthetic seed file bytes, Defaults and custom settings | 2 passed, 7.70 s |

The 14-file command was:

```sh
uv run --with pytest-xdist pytest -n 2 -q tests/test_app_presets.py tests/test_app_carryover.py tests/test_ui_presets.py tests/test_app_schema.py tests/test_settings.py tests/test_app.py tests/test_ui_sharing.py tests/test_ui.py tests/test_ui_first_run.py tests/test_ui_games.py tests/test_app_updates.py tests/test_ui_updates.py tests/test_app_library.py tests/test_ui_release.py
```

The private two-case parity harness used the same caps. Its unchanged baseline is `v0.3.4`,
`f8daa66a8eebd94af4c15965925e7d49a35ed747`; the complete synthetic file-name/byte dictionaries,
including spoiler and play note, matched. Permanent transport tests also compare direct, saved/restarted
and carried settings, canonical/share strings, output digest and every written synthetic file.

No assertion was weakened in the strict validator. Synthetic fixtures explicitly declare the logic flags
they exercise; malformed-byte coverage uses genuinely invalid UTF-8 rather than a runtime-specific nesting assumption.

### Unproven and remaining acceptance

- **Not run by this track:** full suites, dump-tier files, real-dump seeds, sweeps, native parity, browser/headless driver, game or boot. No resource-list entry was added.
- **Headless evidence:** Claude reports 22/22 passed on `e26bab8f`, using a private copy that forwards locator keyword options; the first run stopped at that driver-only issue. That is base-feature evidence, not a pass for this later report polish. Headless-v2 includes the fix and new B4/B9 expectations and remains unrun.
- Human UI acceptance: save, relaunch/update, load/report, overwrite and delete, about **5 minutes**; older-string warning/import and strict replay refusal, about **3 minutes**.
- In-game play rows: **none, 0 minutes** for this application-only change. No new runtime/resource behavior is introduced. This does not certify any game result; any later game check belongs to the maintainer on Longshot 3.2.0.

### Report-value polish decision

Claude requested this presentation-only follow-up after reviewing the base feature. Values now use the
control's own labels, On/Off for switches, None for empty selections, and item names for lists. The six
default-valued internal fields are omitted from report lists; nondefault internal values appear as plain
rows under the existing heading, without JSON-object/array suffixes or serialized notation. The approved
headings and loss/default message templates are unchanged. Settings, strings and generation inputs are untouched.

Seven new regression functions (12 cases) cover switch and choice labels, None for empty selections,
item names, omission of all six default internal fields, each retained nondefault internal field's
plain label, and readable loss reports. Headless-v2 B4/B9 assert the same values; B5 retains the
nondefault source detail after the conflict is corrected, while hiding the resolved conflict notice.
The driver is never run by this track; its locator-options fix comes from Claude's reported v1 pass.

## Stable OBS link proposal

The preset/report implementation is frozen at `30ddcca10b23317d7badb8298eb07db67d3285f9`.
The next, design-only task is recorded in [the stable OBS proposal](r27-stable-obs.md).
It includes source evidence, the proposed read-only boundary/default/fallback, exact wording,
and the tracker documentation replacement for coordinated ownership. No OBS code is included;
the new port, behavior and wording await approval.
