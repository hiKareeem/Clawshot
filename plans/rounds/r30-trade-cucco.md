# Trade Cucco cutover

Historical round-30 snapshot. The [round-31 integration](r31-trade-cucco.md)
restores the public all-modes hold and prepares a separate child-only admission
lift; the development-branch admission described below is not the current policy.

## Scope and decisions — 15 December 2026

This branch starts at the frozen trade-anywhere head `33e0732b`. It does not alter
that branch or its 0.3.13 union input. Kareem excluded trade-anywhere from 0.3.13;
this work does not remove the release's separate refusal of the setting.

Kareem chose **Cucco and Pocket Cucco instead of the Eggs**. The selected child
family contributes Cucco and Zelda's Letter; selected adult contributes ten tokens,
starting with Pocket Cucco. Malon and adult Anju keep their shuffled check rewards,
not native Eggs in addition. There are no extra hatch copies. Off and unselected
families retain native source policy. The setting remains default off; only child
is admitted on this development branch, pending its own played acceptance. Adult
and both are refused until Claim Check receipt is repaired and played.

The maintainer explicitly rejected a trade-pool version marker and private-folder
compatibility code: this is unreleased work, not a released format migration. None
was added. Stable check names and native input bindings still identify the original
Egg sources; those are not the enabled pool tokens.

Related evidence: [earlier trade work](r30-trade-anywhere.md),
[played adult strip](r29-trade-anywhere.md), [native policy](../../src/clawshot/data/trade.toml).

## Why the Egg receipt design was removed

The native Malon control passed: Egg stock1/Step03 became Egg0/Cucco1/Step03_02 at
the castle location trigger in daylight. No new-morning requirement was demonstrated.
The chest arm really awarded Egg1, but its immediate post-grant pouch query returned
absent; the initializer and even its quest-step guard were never reached. The
modified files were present in the played runtime logs. All copied C snapshots kept
Step02_01 and the area history false.

That disproves the synchronous grant/readback assumption. Queued mutation versus a
stale query result remains unproven; it is not a lost Egg award or an established
wrong-cell query. Removing the two Egg initializers avoids relying on that path for
either Cucco. Claim Check alone still uses it and remains an independent blocker.
The general report that all adult items could be selected/used did not certify each
non-native receipt, particularly Claim Check's first timestamp and native wait.

## Implementation

- `generate/trade.py` replaces effective selected-source pool identities, not only
  their descriptive table. Base world data is not globally renamed.
- `data/trade.toml` supplies canonical actor mappings for Chicken/Item_AlarmCucco and
  Pocket Cucco/Item_PocketCucco only in their selected families. Native source grant
  validation still expects the original Egg actor in the unmodified input file.
- `patch/trade_hatch.py` and its two Egg capture compositions were deleted. Shared
  commit identifiers now belong to `trade_receipts`; Claim's existing controller is
  otherwise unchanged. No receipt repair or diagnostic instrument was added here.
- `trade_child` retains independent source state, Letter admission/completion,
  forward-only story progress and owl compatibility. Its hatch guard/initializer-only
  expression were removed. Malon's old Step03 grant write remains bypassed; adult
  caller handling already bypasses Anju's native StartSubEvent write too.
- Child/both modifies **only Soldier009/Event6's history operand**, from
  IsGet.Item_WeirdEgg to IsGet.Item_AlarmCucco. Been-caught, ten-rupee fee, refusal,
  choices and scene remain native. The failed Egg row had been-caught=false, which
  already explains its refused bribe despite true Egg history.
- Selected child routes require Cucco castle access, not an Egg that is assumed to
  hatch. Talon's native movie advances Step04, later than the Step03_02 threshold
  for ranch Malon/Epona presence; no fake hatch-stage write is necessary. Instrument,
  day, skip-child-Zelda and other unselected rules are retained.
- Adult Talon/Anju rules require Pocket Cucco, retaining real wake/departure/Epona
  prerequisites. Other recipients retain their actual input and access requirements.
- Spoiler/hints/play note display the scoped Cucco name; OFF's existing trade-order
  note is retained verbatim. The existing tracker independently counts each owned or
  acquired trade actor; a synthetic Cucco+Pocket Cucco+Letter case proves no Egg
  history or scalar-tier replacement is required. No legacy tracker path was added.
- Source-pack documentation now distinguishes default native order from the held
  experimental strip. This is documentation in the source pack, not a seed payload
  rewrite. The accepted strip, hidden bindings and nonempty native cell23 remain.

### English game text — approved by Kareem

**Kareem approved all four strings on 15 December 2026:** “Yeah that wording looks great.”
Only an **effectively shuffled Cucco source's** USen/EUen get message and
inventory caption are changed. Fingerprinted part-local edits preserve all message
controls; unshuffled source labels and other archives stay unchanged.
Existing loud-crow get captions are not rewritten. Authored strings live in
[trade_text.toml](../../src/clawshot/patch/trade_text.toml).

| Native label | Enabled family | Source fingerprint |
|---|---|---|
| Item_AlarmCucco_GetMessage | child | 61c231a926c841f9 |
| Item_AlarmCucco_Caption | child | fa9a88a1d3f82a21 |
| Item_PocketCucco_GetMessage | adult | 6376de158e7a4f64 |
| Item_PocketCucco_Caption | adult | d3712f09f022ccd0 |

Both supported English archives have the same four input fingerprints. Native text
bodies are not stored here; synthetic fixtures contain invented dialogue and tags.

### Working-set inputs

`pack/resources.toml` adds:

- `Pack/Actor/Item_AlarmCucco.pack.zs`
- `Pack/Actor/Item_PocketCucco.pack.zs`

Both exist in the supported RomFS and both were absent from the layered dump fixture
at this check. The maintainer will extend that fixture before a later dump GO. No
fixture copy was made on this track. Existing event/Mals patterns cover the new gate
writer and English archives.

## Initial cutover verification on `d6a37136`

Focused synthetic, dump variables unset, CLAWSHOT_WORKERS=1, BelowNormal/windowless:

```sh
uv run --with pytest-xdist pytest -n 1 -m 'not dump' -q --maxfail=5 \
  tests/test_trade_settings.py tests/test_trade_child.py \
  tests/test_trade_child_chest.py tests/test_trade_child_owl.py \
  tests/test_trade_claim.py tests/test_trade_text.py tests/test_tracker_trade.py \
  tests/test_trade_selector.py tests/test_trade_handins.py tests/test_trade_no_spoil.py \
  tests/test_trade_availability.py tests/test_trade_anju_availability.py \
  tests/test_item_display_names.py tests/test_fairy_prices_composition.py \
  tests/test_digging_text_composition.py tests/test_writer_pairs.py \
  tests/test_key_bindings.py tests/test_event_registration.py \
  tests/test_ui_trade_items.py tests/test_generate.py
```

**406 passed, 1 optional UI skip, 70.11 seconds.** The UI dependency was absent in
that environment; supplying it for the actual headless surface gave:

```sh
uv run --with pytest-xdist --with playwright pytest -n 1 -q -rs tests/test_ui_trade_items.py
```

**1 passed, 27.73 seconds.** Installed Edge ran headlessly; both/off screenshot
artifacts `trade-items-both.png` and `trade-items-off.png` were viewed, not committed.
No game, native viewer or visible browser was launched.

`uv run ruff check` and `uv run ruff format --check` on the 23 changed Python files:
**PASS** (23 formatted). Import sorting/formatting was completed before the tests.

Coverage includes selected source pool counts, inactive-family source identity,
small/large compiled chest delivery with immediate and deferred visibility, direct
Cucco/Talon at Step02_01, independent Malon reward, Letter preservation, failed and
other-item gets, both owl orders, caught/uncaught gate history and fee preservation,
English partial-family untouched bytes, changed fingerprint refusal, tracker
co-ownership, generated names/hints/note and shared writer declarations. Both Cucco
text families also compose with every existing message writer and fixed fairy
prices0/10/1000 without losing any locale's price controls.

**NOT run:** whole suite/gate, dump tier, folder/NUP generation, a seed build, a
fresh OFF two-tree comparison, staging, boot or in-game Cucco acceptance. Earlier
OFF identity at the frozen parent does not substitute for the new branch's future
two-tree check. Source/format green is not a played claim.

## First Cucco packet — proposed, not prepared

Longshot4.1.0, game1.1.1, private copies and actual loading receipts. Use actual named
chest-open Bools; never re-close a chest, preload the tested reward, or fake story
completion. The adult row drops first if travel/opening cannot fit.

| Row | Cap | Required proof |
|---|---:|---|
| Child chest Cucco -> Talon | 4m | Closed chest really grants Cucco, no Egg, castle still Step02_01 after the get. Skip Malon; show Cucco to Talon, see native wake/Step04, preserve Letter and menu Save. |
| Child bribe | 4m | Earned Cucco history, no Egg history: no-caught refuses. Climb entrance ivy, drop onto the inner road and run directly into spotting Soldier011 at[13,114,-64.5]; let capture return Link to the entrance. Budget45s, stop at60s rather than edit a flag. Decline does not charge; accepting costs10 and opens the road gate in-session. Save/Continue and report the gate only: it is native unsaved state, so closed is not failure; stop there. Saved proof is caught0->1, earned Cucco and no Egg. |
| Adult chest Pocket Cucco -> Talon | 5m | Natural adult Market checkpoint, both Talon flags false and neither Pocket item ever owned. Real walk, Storms opener, both Redead kills, closed chest get, Kakariko house wake, menu Save. Details below. |

### Adult opener and baseline qualification

Read-only natural save facts: Biggoron=Ready and Epona=Ready via the Enum accessor,
not the Int accessor; Crowed/Leave false; both Pocket stocks0 and IsGet false;
Master Sword1, Time Ocarina1, Storms acquired, bombs10 with small Bomb Bag1, Hammer0,
seven full hearts. Native house placement and default bed-sleep schedule predict
Talon asleep; that has not been visually observed on this row.

The chosen closed source is **Kak Redead Grotto Chest**, hash5755485285664292988;
its named IsTreasureBoxOpen Bool is false. It is ordinary native purple currency,
not a dungeon key or a separately pinned scripted reward. A private recipe can swap
the one Pocket Cucco token into it without pinning additional placements, then must
rerun beatability. Two nearer vanilla Kakariko checkpoints already opened it.

The remake's actual cover is Land_Kokiri_HidingHoleCover_A_01,
hash14656437530366949192 at[163,156,27], in Hyrule Field beside the Kakariko stairs.
[The override](../../src/clawshot/data/world/remake/child_kakariko.toml#L51) requires
Storms. Native cover -> ocarina module -> ReplaceEventParam binds
GimmickFlow_Common/HidingHoleCoverDisappearStrom_Disappear: Event105 requests
recommended melody5, Event106 checks it, Event28 signals removal. Dm_SY_Ocarina
Event45/case5 reaches the Item_Melody_StormSong grant, identifying that number
independently of the actor's spelling. The cover's declared Bool64 actor bit is
unset; do not replace it with an invented named open flag or infer lifetime/reset
semantics from the bit alone. Visibly open the cover with Storms before entering.

Unplayed route budget: Market -> Hyrule Field -> leaf hole1m45; play Storms/enter30s;
kill both Redeads with the Master Sword, get/save1m; leave/climb Kakariko stairs and
enter Talon's house45s; show Pocket Cucco/wake/save45s. Total4m45, hard5m stop. The
fight and travel are not omitted, and this is not a staged Kakariko start.

## Claim diagnostic and admission boundary

A separate private maintainer recipe is **written, not prepared or played**. It
does not implement a product repair. It uses the same
qualified natural adult copy (Claim stock0/IsGet false) and closed Redead chest for
one first Claim receipt. Private saved markers observe flow/commit entry, pre/post
stock branch, initializer entry, timestamp write and started-flag write. Add a read
at an existing waited get-dialog completion boundary, not a blind delay. Compare
saved stock and the native UInt timestamp after get and after Continue; record actual
mod loading. No Biggoron trip or three-day wait belongs in this <=5m diagnostic.
It only diagnoses first receipt; it does not qualify the whole Claim chain.

**Child-only has no Claim dependency or receipt capture.** It can be considered
separately after its own played Cucco/Letter/bribe, native-file and OFF identity
acceptance. Preloaded Letter use is not new remote receipt proof. Any future release
admission allows only off/child while adult/both are still explicitly refused;
this branch does not change 0.3.13's all-trade hold or claim played admission.

## Admission and effective-source boundaries

The follow-up refuses adult/both at the same shared settings-construction boundary
as the release hold. CLI occurrences and carry-over are checked before an enabled
request could be overwritten or filtered away; the app offers only off/child.
The dormant adult policy and writer tests use explicit test-only held settings,
not a product decoder bypass.

Enabled-family Eggs are rejected both as external placements and as explicit pool
overrides, before normalization could hide an invalid override. Unselected
families retain their native policy.

Native preparation passes only effectively shuffled trade checks to the trade
writer. A zero-check area slice emits no trade payload. Partial child sources do
not clone or rewrite an unshuffled Malon source; adult fallbacks keep their native
actor rather than substituting a Pocket Cucco. Acquired wording is selected only
by the exact Cucco source, not by another shuffled check in the same family.

**Approved by Kareem on 15 December 2026:** Anju's selected check displays as
**Cucco Lady's Adult Gift** in spoiler, play note, hints and tracker. Its stable
key remains `Kak Anju as Adult`; off, child-only and unshuffled Anju retain the
native label. This was approved with the four acquired-message strings above.

### Follow-up verification

After the final code and assertion edits, scoped Ruff lint and format check passed
on **19 Python files**. The focused set above, with the review controls, app
carry-over, hint text, dungeon-hint naming and location-name callers, ran with
Playwright supplied: **541 passed in 58.10 seconds**, `-n 1`, dump variables unset,
workers1, BelowNormal/windowless. The child-only and off headless screenshots
`trade-items-child.png` and `trade-items-off.png` were viewed.

The first run stopped at five stale carry-over expectations after495 passes:
the historical reports correctly included the newly exposed trade choice's default.
All six directly affected assertions now include that line; the tagged release
snapshots and supplied historical string remain unchanged. The aimed rerun passed.

Controls exercise API, CS1, form, CLI, repeated CLI followed by off, CS1 overridden
by off, and historical carry-over refusal; plando and both generator/external pool
overrides; no-trade slices, exact-source English bytes, unshuffled native Anju
fallback, Letter-only compilation, and neutral check labels through spoiler,
play note, generated game hint and tracker.

No full suite, dump tier, seed/native build, fresh OFF two-tree comparison, staging,
boot or play was run for this follow-up. No new working-set input was added beyond
the two previously listed packs; native and played acceptance remain outstanding.

### Gate-time follow-up — written, verification deferred

The note and native writer now share the same effective-family predicate. A
zero-source slice retains the native trade-slot note without a strip/direct-Cucco
promise. A partial family mentions direct Cucco acquisition only when its exact
Egg-source check is shuffled; child-only source slices do not advertise adult
selection or Claim's changed controller.

The native combined fixture supplies all `trade.flags("both")` rewards, not only
the two child checks. Unknown tracker trade modes are rejected as a clear
`SeedError` before native indexing or generator policy resolution.

Authored zero-source note, partial-family/starter and malformed tracker metadata
cases were added; the item-alias caller assertion was updated for its world with
no native trade source. **No checks were run after these writing-only edits:**
the maintainer's release gate prohibits even focused pytest. The prior541-pass
record applies to `46915476`, not to this follow-up. Focused synthetic/static
verification and any native qualification wait for explicit permission.

### Private Claim recipe status

The observation-only recipe and deterministic synthetic cases are written outside
the repository. It requires a pool-conserving forced Claim placement and unchanged
natural-baseline hashes before certifying output, with both common receipt flows
configured for observation when the maintainer runs it.
Existing waited message/end callbacks record whether receipt entry was already
seen; no after-grant observation window or guessed delay is assumed.

No private diagnostic test, offline preflight, native preparation, staging, boot or
play ran during the gate. These and the pending follow-up checks must precede any
READY claim. The native timestamp is read as saved UInt; missing is not zero.
Added marker instructions may perturb timing, so success on an instrumented path
would not alone qualify an uninstrumented controller, three-day wait or final reward.

### Post-gate focused verification — 15 December 2026

After the final code/test edits, **576 public synthetic/caller cases passed** at
`-n 1`, workers1, BelowNormal/windowless, with all three dump variables unset. This
includes the zero-source note, exact-starter partial notes, malformed tracker
mode, actual app/preset/import/share/generation refusal routes, start inventory,
Claim, hints, writer audit, and headless child/off Settings. Both screenshots
`trade-items-child.png` and `trade-items-off.png` were viewed.

The private observation and pool-exchange cases separately passed **17 cases** at
one worker with no native input. Scoped Ruff lint/format passed **20 public and 6
private Python files**. Both PowerShell recipes passed AST syntax parsing only;
neither was executed.

The runner checked player processes before each focused run and would terminate
its own test tree if the release-chain lock appeared. No interruption occurred.
No full suite, dump, new OFF two-tree comparison, native/seed build, packet PREPARE,
staging, boot or play ran. The combined native fixture fix remains dump-unverified.

The release assembly hold now defers the private read-only native preflight until
publication; only then can the recipe become READY. Adult/both remain refused and
no child hand admission or Claim repair is claimed. All five wording strings are
Kareem-approved; the two prior working-set additions remain maintainer-owned.

