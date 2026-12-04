# Round 27: saved settings and update carry-over

## Status and decision

Design proposal by cs27h, 4 December 2026, for maintainer approval. No product implementation is included.

Kareem's request, verbatim:

> We might want to look into saving presets, think that's something we can do? I keep needing to re-select everything with each update since the settings strings don't carry over.

**Approval requested: named user presets, explicit older-string carry-over, and the complete wording below. Recommendation: retain Recommended on startup; do not add automatic last-used restore in this change.**

This proposal changes application preferences and form loading only. It adds no generator setting, changes no default, and does not change seed logic, placement, resources, output metadata, the CS1 encoding or the share-string format. Cross-version reuse of choices is not exact seed reproduction.

Claude confirmed that the supplied task brief is the whole round specification; there is no round overview. Assigned ownership covers app sharing/preferences, settings/preset schema and built-ins, the settings panel and its HTML/CSS, their tests, and one new settings-reference section. Existing entrance/pickup documentation, app setting-help metadata and all tracker files are outside this track.

## Confirmed current behavior

| Fact | Source |
| --- | --- |
| Import requires the installed `Clawshot-<version>` prefix; a mismatch produces “This string needs … Open that version of Clawshot to make the same seed.” | [sharing.py](../../src/clawshot/app/sharing.py), `import_settings` |
| Windows uses the Clawshot folder under roaming application data; macOS uses Application Support; Linux uses an absolute XDG config directory or the home config directory. The file is `paths.json`, outside the installation. | [preferences.py](../../src/clawshot/app/preferences.py), `user_preferences_path` |
| Preferences currently remember paths, seed-library roots and update-check consent/state, not settings. Writes use a temporary file and replacement under a lock. | [preferences.py](../../src/clawshot/app/preferences.py), `_valid_value`, `Preferences` |
| Startup always loads Recommended. The settings form is in-memory; it is not restored between launches. | [server.py](../../src/clawshot/ui/server.py), `Application.call`, GET schema; [app.js](../../src/clawshot/ui/static/app.js), startup |
| Defaults and Recommended are the two built-in presets. | [presets.toml](../../src/clawshot/app/presets.toml) |
| Unknown top-level form keys are rejected; values, held choices, logic overrides, dependencies and exclusions receive further validation. | [schema.py](../../src/clawshot/app/schema.py), `validate`; [settings.py](../../src/clawshot/settings.py), `validate_logic_overrides` |
| CS1 contains only overrides against the originating release's defaults. `CS1` alone contains no option values. Instantiating today's Settings from an old payload cannot recover old omitted defaults. | [fill.py](../../src/clawshot/generate/fill.py), `Settings.to_string`, `Settings.from_string` |

The local `v0.3.3` tag has the same sparse-CS1 design, confirmed by source inspection. Its code has not been executed. The supplied 0.3.4 string has not been decoded or imported during this proposal stage; it will be a regression input, not a source of seed information.

## Proposed player behavior

### Named presets

- Keep Defaults and Recommended, with their existing values and behavior. Show saved presets beside them, after the built-ins, sorted by name.
- Add **Save these settings…**. It saves the currently validated form, including Advanced settings and inactive values, under a player-supplied name. It does not save a seed number, dump path, output path, placement or settings string.
- Names are trimmed Unicode text, 1–80 characters, compared case-insensitively for collisions. Defaults and Recommended are reserved. Render names as text, never HTML or filenames.
- A saved entry loads by its name. Selecting one replaces the form rather than merging into the previously selected preset. Show its carry-over report beneath the preset controls. A clean load needs only the one-line success message.
- Each saved entry has **Overwrite** and **Delete** actions, with confirmation. Built-ins have neither. Saving under an existing name offers the same overwrite confirmation; it never silently replaces it.
- Save and Overwrite are disabled while validation is pending, while the form is invalid, or while generation is running. Loading remains subject to the existing generation/editing safeguards.
- Deleting an entry does not reset the displayed form, delete a seed or change another entry. Cancel changes nothing. A failed persistent write must not display a success message.
- Loading/migrating never rewrites the stored original. Overwrite is the player's explicit acceptance of the current values and version.
- Retain today's Recommended startup. No automatic last-used setting, checkbox, implicit autosave, or startup preference is proposed. Named presets address repeat selection without silently restoring experimental choices.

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

## Exact new public wording proposed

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
| Entire preferences unreadable | `Saved preferences could not be read. Choose your folders again; saved presets are unavailable.` |
| Older-string action | `Use these settings in this version` |
| Warning before that action | `The same seed number will make a different seed than the old version did.` |
| Shared-seed mismatch guidance | `To reuse only these settings, open Settings and choose “Use these settings in this version”.` |
| Successful compatibility import | `Settings carried over from Clawshot {version}.` |
| Carry-over report heading | `Settings carried over` |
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

Proposed preference key: `settings_presets`. Its versioned container holds a list of records with `name`, `generator_version`, complete canonical Settings `values`, and `known_options` (the visible source control identifiers). Store JSON-native arrays, booleans and numbers; no CS1/share string or seed number. Saving captures canonical validated Settings, not UI-projected switches or effective generation output.

The complete values preserve choices that happened to equal an older default. `known_options` distinguishes a new UI switch backed by an existing logic object from one the player already had. The container version is independent of generator version and CS1.

Preference reading must validate the container structurally, not against today's option schema. Stale-but-well-formed values must remain loadable for reporting. Isolate a malformed saved entry rather than losing all paths/consent/presets; do not silently rewrite or delete unreadable originals during startup. Modify presets under the existing preference lock and atomic replacement, preserving unrelated preferences. Stage mutations so a failed write leaves both the prior saved collection and its success state unchanged. Never put preset data in an installation, game folder, seed output or pack.

Forward-update support only: existing releases reject unknown preference keys. Opening an older Clawshot against a newer `paths.json` can reject that file and a later save can replace it. This change cannot make already-released applications understand the new key. Document the downgrade limitation; do not claim bidirectional compatibility or move storage to a second convention without approval.

Declare actual renames in one small application-only `RENAMES` table in a new carry-over module. Each row contains the source-version range, old dotted setting path, new dotted path and optional explicit old/new value pairs. No fuzzy matching, guessed equivalence or implicit boolean/number conversion. A destination already explicitly present wins, and the old key is reported. Rules are applied once, in declared order, before current-schema filtering; reject ambiguous/cyclic declarations in tests. Nested `logic` names use the same table, not a second migration mechanism. Ship no invented production rename: begin with an empty table if historical review finds none needed.

Every real mapping requires a tagged source fixture demonstrating the old contract and a test of the destination value, source-version boundary, destination collision and report. Synthetic mappings test the mechanism without pretending an option was actually renamed. Existing preference-path rename handling is separate and unchanged.

## Intended implementation boundary after approval

- New app-only carry-over module: raw compatibility reading, snapshot lookup, the one rename table, field filtering, structured reports and unchanged final `validate` call.
- [preferences.py](../../src/clawshot/app/preferences.py): structurally checked preset persistence and atomic CRUD. Retain the existing file/location and unrelated values.
- [schema.py](../../src/clawshot/app/schema.py): reuse its current defaults, metadata, types and override validation; extract helpers only where necessary to avoid a second policy. Do not weaken strict `validate` for ordinary callers.
- [sharing.py](../../src/clawshot/app/sharing.py): retain current functions' exact strict behavior. Compatibility lives behind a separate explicit operation.
- [server.py](../../src/clawshot/ui/server.py): authenticated preset save/load/overwrite/delete and older-string carry-over operations; schema lists user presets without making a stale entry block startup. This file was not included in assigned ownership: request the import gap after line 31, the GET schema block at lines 131–155, and new route insertion after line 192 before implementation. Existing strict import/shared-seed handling at lines 182–192 stays behavior-identical.
- [app.js](../../src/clawshot/ui/static/app.js), [index.html](../../src/clawshot/ui/static/index.html), and narrowly scoped existing CSS: preset actions, confirmations, explicit import action, plain accessible report. Use the existing request-revision guard to prevent a late response overwriting later edits.
- [settings reference](../../docs/settings.md): add exactly one new section for saved presets, update reports, exact replay versus reuse, startup behavior and downgrade limitation. Leave existing entrance and world-pickup sections unchanged. Do not edit app setting-help metadata or tracker files. No player documentation changes before wording approval.
- Focused app/schema/sharing/persistence/UI tests; historical string and snapshot provenance. No generator, world, patch, pack, resource-list or version changes.

## Verification plan and unchanged-seed proof

These are planned checks, not reported passes. Do not execute application imports, pytest, generation, browsers or boots while the player's game/stream gate is active.

1. App/persistence cases: save all settings (including defaults, Advanced values and explicit-false overrides); independent Preferences/Application restart; overwrite/delete/cancel; duplicate/reserved/Unicode names; corrupt entry isolation; unrelated paths/consent/roots preserved; failed atomic write; deleting does not change the form or seed library. Startup remains Recommended and no auto-write occurs.
2. Carry-over cases: one removed key beside valid settings; invalid enum/integer/type with bool distinct from int; partially stale multi-selection; supported and unsupported nested logic siblings; retired setting; new control at default; changed historical default; renamed key/value and collision; dependency conflict without order-dependent resets; repeated loads do not mutate the source. Preserve existing disabled-option, exclusion and numbered-map restrictions.
3. Sharing cases: exact-version import and shared-seed behavior/error text unchanged; other-version strict routes still refuse and leave jobs idle; explicit older import succeeds and reports; malformed/bounded/unknown-source cases; no number/output/job mutation; the supplied literal 0.3.4 string stays accepted on its exact version and yields the same canonical CS1. Do not print decoded player choices in public records.
4. Historical oracle: create a separate worktree at `v0.3.3`; use that tag's own decoder/defaults on an actual release-format string. Keep the decoded oracle and extraction script private. Commit only the allowed settings-string fixture, provenance and purpose-written assertions, not a decoded dump. Also exercise bare `CS1`, because it catches the missing-default problem that a dense example can hide. Validate snapshots against each tagged source contract after execution is allowed.
5. Byte proof: preserve encoder/decoder/share code, generator/version/defaults and generation inputs. Use golden CS1/share strings captured from the unchanged baseline. At the same version, compare a direct Settings request with save/restart/load and with the equivalent carried-over validated request: identical canonical CS1, complete synthetic output file sets/bytes, spoiler, play note and output digest. Compare baseline versus changed worktree on the same tiny synthetic world and private seed number, not merely two runs of new code. Reuse [sharing output tests](../../tests/test_ui_sharing.py) and [settings behavior tests](../../tests/test_settings.py). Preference names, reports and CRUD must never enter GenerationRequest or output. This proves application transparency, not identical seeds across generator versions.
6. After the last implementation edit, run scoped Ruff format/check and the affected app/schema/sharing tests plus directly affected preference and transport callers. After GAME CLOSED and a successful player-process query, use one windowless BelowNormal focused run with pytest-xdist `-n 2`, `CLAWSHOT_WORKERS=1`, and dump variables unset. No full suite, native/dump test, seed batch or gate is authorized by this proposal. Any required real-dump parity check needs a separate GO and ordered lock turn.
7. After the same gate opens, use an isolated headless Chromium session with temporary preferences to exercise the actual preset UI, report, keyboard focus, cancellation and older-string action. View the resulting screenshots and record their paths outside this public document. No game launch or game-folder write.

A native seed remains governed by the unchanged [architecture contract](../01-architecture.md). Nothing here changes what logic counts or how any resource is written. Existing settings strings, share strings and already-built seeds remain untouched; choosing different settings is always an explicit player action.

## Acceptance and current evidence

- Product code changed: **0 files**. Tests written: **0**. Tests run: **0**. No pytest collection, clawshot imports, seed generation, dump processing, browser, boot or game execution.
- Evidence obtained: source inspection of the linked implementation/tests and local release-tag source. No compatibility/import/output-equality pass is claimed yet.
- All wording, automatic-last-used policy, persistence behavior and conflict handling above are proposed by cs27h, not attributed to Kareem as decisions. **Implementation waits for approval.**
- UI acceptance after implementation: save, relaunch/update, load/report, overwrite and delete, about 5 minutes; older-string warning/import and strict replay refusal, about 3 minutes. Kareem reviews the words before shipping.
- In-game play rows: none required by this application-only design; no new game resource or runtime behavior is introduced. This is not a claim of game validation. Any later requested game parity check belongs to the maintainer on Longshot 3.2.0 and requires separate authorization.
