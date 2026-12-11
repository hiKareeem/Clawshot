# Round 29 — hint names, Hookshot directions and Longshot recommendation

Branch `r29/hint-fixes`, base `4175ec0d` (0.3.11). Kareem approved the hint-name and Hookshot fixes on
10 December. Status: implemented and synthetically verified, **not played**.
No version bump, game run, native build or dump access.

## Fortress names and stable identities

The former Thieves' Hideout area is described as part of Gerudo Fortress, not a separate destination
or the Training Ground. Kareem chose the final wording on 10 December:

- `GERUDO_FORTRESS`: `Gerudo's Fortress` — outside, unchanged.
- `THIEVES_HIDEOUT`: `inside Gerudo's Fortress` — jails and kitchen.
- Keys and rings: `Small Key (Gerudo Fortress)` and `Small Key Ring (Gerudo Fortress)`.

**The two hint areas remain distinct.** `hints.choose` groups required-route and barren candidates by
raw area key. Giving both groups an identical display name could describe the Fortress as barren
while its other group is required. The implementation does not merge those groups or change what
logic counts. The approved labels preserve their visible distinction.

The item display catalog supplies the approved aliases, including actorless ring previews. Dungeon
hint qualifiers honor those aliases rather than restoring the old raw item name. Tracker missing-key
messages use its existing dungeon display-label table; logical key counts and item names stay unchanged.
The Checks renderer recognizes the inside heading when shortening a Fortress-prefixed check label.

Retained identities and reasons:

- `THIEVES_HIDEOUT` / `GERUDO_FORTRESS`, region names and world location keys: hint selection and
  source identity remain stable. No logic region, rule, actor hash or placement identifier is renamed.
- `Small Key (Thieves Hideout)` / `Small Key Ring (Thieves Hideout)`, their item types and alias counts:
  these remain logic/placement keys and may occur in existing settings or multiworld data.
- The internal `Thieves Hideout` dungeon/target alias still identifies `GerudoFortress`; only player
  labels change. The public `shuffle_hideout_keys` settings key is unchanged.

There is no separate naming-schema version switch. As in the Zora River rename covered by
[test_tracker_name_wording.py](../../tests/test_tracker_name_wording.py), new spoilers snapshot display
names in `locations` and `item_names`; the tracker reads an old spoiler's own labels without rewriting
it. Manual marks use stable location IDs, not those labels. Area headings come from the current world
index, independently of saved check labels. Outside location catalog labels are unchanged.

## One Hookshot source for both clues

[The shared selector](../../src/clawshot/generate/hints.py) walks the seed's stored beatability spheres
and chooses the first sphere containing a `Hookshot` or `Progressive Hookshot`. A tie uses the
lexicographically smallest **internal location ID**, never display names or placement insertion order.
Unshuffled copies remain eligible, as before.

[Sheik's composition step](../../src/clawshot/patch/__init__.py) passes only that chosen copy's display
name to the existing repeat/arrival renderer. [The diary](../../src/clawshot/patch/text.py) names the
same copy's area. Native flows, access, reward grants and other hint content are unchanged.

Maintainer-approved edge behavior:

- Starting Hookshot, Longshot or Progressive Hookshot keeps the existing diary starting notice and
  neutral Sheik directions.
- A placed non-progressive Longshot is not a Hookshot clue target.
- Copies present but absent from every sphere, including multiworld outputs with no local spheres,
  give neutral directions in both clues, not a false claim that no copy was placed.
- With no eligible copy placed, the diary retains its existing whole-world/slice absence wording.

This supersedes the earlier alphabetical-source rule in the historical Sheik/static-hint records.
No fill, search rule or placement transform is changed. One small synthetic seed was generated against
both sources with identical settings: its 12 placements and five spheres were byte-identical after
canonical JSON serialization. This is a synthetic map comparison, not a real-dump seed comparison.

## Same-label Longshot recommendation

[Detection](../../src/clawshot/pack/hookshot.py) still refuses an unbuilt selected version. It prefers a
built-default alternative with the same release label before the first other built-default version.
A launcher duplicate-name suffix such as ` #2` is ignored only for label comparison; prerelease suffixes
remain significant. With no known selected label, the first valid alternative remains the fallback.
A stamped-only copy is never offered, and the selected profile/version is never silently changed.

## Regression coverage written

- [Fortress names](../../tests/test_fortress_names.py): distinct hint areas; rendered item/random/required/
  barren text in both synthetic language archives; key/ring spoiler and note labels; actorless previews;
  old-versus-new saved labels and manual marks.
- [Headless Checks surface](../../tests/test_fortress_names_browser.py): 620/1280-wide displays of area and
  key/ring labels using the real tracker projection and an invented seed.
- [Hookshot source](../../tests/test_hookshot_source.py): 14 cases, including logic-derived early/late
  copies, display-name and internal-ID ordering, ties, starting tools, Longshot exclusion and missing spheres.
- [Rendered paired clues](../../tests/test_hookshot_clues.py): 10 cases covering the selected copy in
  diary, repeat and first-arrival text, neutral paths, ties and starting inventory.
- [Longshot pointer](../../tests/test_pack_longshot_advice.py): four same-release cases, including ` #2`
  and release candidates, plus the final-versus-prerelease fallback case.
- [Unreadable Fortress keys](../../tests/test_tracker_logic_inventory.py): player-facing missing-count
  label while the existing logical item still receives the found count.

Existing assertions updated only where the display contract changed: dungeon hint/play-note labels,
virtual-item display aliases, and the diary fixture that formerly selected an alphabetical Longshot.
The native dungeon-hint oracle's expected display map was aligned too; **it has not been run**.

## Verification status

Under one owned gate hold, after fresh zero-game checks for each run, using windowless BelowNormal
processes, `CLAWSHOT_WORKERS=1`, two pytest workers and all dump variables unset:

- **Released-baseline negative control:** 11 targeted cases failed on exact `4175ec0d` source in
  3.92 seconds. Printed payloads show the old Hideout labels, the diary's later Graveyard source and
  the older-version recommendation. These paired red/green runs happened after implementation edits
  were complete, not as an asserted pre-edit test execution.
- **Head:** 449 passed in 50.27 seconds across the focused tests and their callers. No skips or failures.
  This includes all 37 new cases and the headless browser cases. Both runner invocations verified the
  loaded source path; neither imported the held Longshot build-selector attempt.
- **Static:** scoped Ruff `format --check` and `check` passed on all 15 changed Python files.
- **Placement proof:** synthetic seed 29, 12 placements, five spheres, same settings and world on both
  sources. SHA256 of each identical placement/sphere JSON:
  `6411f20200a45a0708f2a928a98efb0ac3c3bafac9be911b1dc697d0db066dc1`.
- **Visual proof:** `620-fortress-names.png` and `1280-fortress-names.png` in the private screenshot
  artifacts were viewed. Both show separate outside/inside headings, the Fortress key/ring names and
  the ring's item detail without horizontal overflow. These are source checks, not packaged-release
  checks: the active development environment's installed metadata makes the header say `v0.3.10`;
  the source-checked runner loaded this worktree's code and assets.

Focused files: `test_fortress_names`, `test_fortress_names_browser`, `test_hookshot_source`,
`test_hookshot_clues`, `test_hint_dungeon_names`, `test_giver_hints`, `test_sheik_text`,
`test_item_display_names`, `test_progressive_presentation`, `test_tracker_name_wording`, `test_names`,
`test_digging_text_composition`, `test_key_bindings`, `test_tracker_logic_inventory`, `test_tracker_logic`,
`test_tracker_options`, `test_tracker_sources`, `test_tracker_silver_rupees`, `test_tracker_beans`,
`test_tracker_vanilla_rows`, `test_r22_tracker_reports`, `test_pack_longshot_advice`, `test_pack_longshot4`,
`test_app_play`, `test_ui_games` and `test_ui_longshot_detection_browser` (all under `tests/`).

The earlier gate refusal ran no tests and is not counted as negative-control evidence. No unchanged
failed head-test rerun was needed. Private throwaway runners are removed after proof; logs, synthetic
map JSON and screenshots remain private artifacts.

Native oracles were unrun at the initial focused handoff; the follow-up below adds native giver proof.
Whole-suite reruns, full allocation oracles, installer/release-artifact checks, real Longshot detection/Play
and game checks were not run by this track. No resources-list entry was added; in-game reading remains unproven.

Played acceptance still needs staged private reading checks: about three minutes for adult Sheik
arrival/repeat and diary agreement, and one minute for Fortress hint/key wording. Those estimates
exclude staging; no game packet or driver was prepared or run here. The one-minute wording row is
the first to drop if play time is constrained. Starting-tool and missing-sphere branches have synthetic
proof, not separate game acceptance.

## Changed files

- Source/data: [hint areas](../../src/clawshot/data/hints.toml),
  [item display aliases](../../src/clawshot/data/item_names.toml),
  [shared source selector](../../src/clawshot/generate/hints.py),
  [composition and hint labels](../../src/clawshot/patch/__init__.py),
  [diary and actorless previews](../../src/clawshot/patch/text.py),
  [tracker diagnostic labels](../../src/clawshot/tracker/logic.py),
  [tracker label prefixes](../../src/clawshot/ui/static/tracker.js),
  [Longshot pointer](../../src/clawshot/pack/hookshot.py).
- Player documentation: [settings](../../docs/settings.md), [UI names](../../docs/ui.md).
- New tests: [Fortress](../../tests/test_fortress_names.py),
  [browser](../../tests/test_fortress_names_browser.py),
  [source selection](../../tests/test_hookshot_source.py), [rendered clues](../../tests/test_hookshot_clues.py).
- Updated tests: [dungeon hint names](../../tests/test_hint_dungeon_names.py),
  [native oracle expectations — unrun](../../tests/test_hint_dungeon_names_dump.py),
  [diary fixture](../../tests/test_giver_hints.py),
  [item aliases](../../tests/test_item_display_names.py),
  [missing key counts](../../tests/test_tracker_logic_inventory.py),
  [Longshot alternatives](../../tests/test_pack_longshot_advice.py).
- This round record.

## Gate follow-up — reachable partial fixture and writer classification

The maintainer's full gate on `b1d98016` reported one synthetic failure against 7,455 passes and four
native failures against 1,126 passes. The synthetic failure was an undeclared composition wrapper.
All four native failures were the diary's neutral message where the fixture expected Kokiri Forest.

### Diagnosis before the fixture edit

The native fixture explicitly constructed `Seed(..., spheres=[])`; no reachability sweep ran there.
The approved missing-sphere branch therefore returned no source. A fresh search on that exact
three-placement fixture printed:

- Stored spheres: `[]`; selected source: `None`.
- `Search.collect_spheres(placements)`: `[['KF Kokiri Sword Chest']]`.
- Selected source with those actual spheres: `KF Kokiri Sword Chest`.
- Full-world goal met: `False`, as expected for the partial fixture.

This was not a failure to sweep partial placements or a need to grant missing items. The fixture
had omitted the reachable-sphere evidence altogether. Normal `generate` stores `check_beatable`'s
full reachability sweep; that sweep continues until no further placed check is reachable, not until
the goal first becomes true. A full generated seed with a reachable eligible copy includes it.
Starting tools and genuinely unreachable copies may still give neutral directions, intentionally.
Multiworld `from_placements` deliberately has no local spheres and retains the approved neutral policy.

### Correction and proof

- [The writer registry](../../tests/writer_pair_registry.py) classifies `hookshot_hint_step` as the
  existing `sheik_hint` producer, replacing the old direct-call key. Its file footprint, producer
  identity and composition witnesses are unchanged; it is not classified as a non-writing call.
- [The native fixture](../../tests/test_giver_hints_dump.py) now stores the real
  `Search(world).collect_spheres(placements)` result. It does not call `check_beatable`, because its
  deliberately partial placements cannot satisfy the whole-world goal. No diary, region, bounds,
  highlight, changed-label or inverse-native assertion was weakened.
- No product source or empty-sphere fallback changed.
- Under the authorized narrow hold after the preceding run released: **121 focused synthetic tests
  passed in 15.77 seconds**, including the complete writer registry classifier and the hint callers.
  **Seven native giver tests passed in 28.35 seconds**, including all four reported parameter cases,
  every present language archive, unchanged inverse-byte checks, bounded pages and preserved highlights.
- Ruff `format --check` and `check` passed on both changed Python files. Each run followed a fresh
  zero-game check; processes were windowless BelowNormal with two workers and `CLAWSHOT_WORKERS=1`.
  Dump variables were unset for synthetic work and supplied only to the one named native file.
- The owned narrow hold was released. No full gate rerun, game, seed build or release build was run.

The private diagnostic and focused logs are `partial-sphere-diagnosis.log`, `gate-repair-synthetic.log`
and `gate-repair-native.log`. These provide the native-fixture proof; in-game acceptance is still pending.
