# Round 31: child Cucco trade admission

## Scope and admission

Kareem approved the Cucco redesign for the 0.3.14 lineup. This integrates the
[round-30 Cucco cutover](r30-trade-cucco.md) with shipped 0.3.13 behavior; it does not
admit an unplayed shuffle. See the [round overview](r31-overview.md).

The prior maintainer-provisional all-modes hold required the child hand rows to
pass. Kareem played both child rows successfully on 16 December 2026, and the
maintainer authorized the prepared child-only lift. Public choices are now
`off` (default) and `child`; child requires both Chest and Gift shuffle.
Adult and both-family requests remain refused at the shared settings boundary
until the separate Claim Check receipt fault is repaired and played.

Kareem, 16 December, answering whether the child-only choice should be selectable
in 0.3.14, off by default, verbatim:

> Yeah, enabled if Child Trade shuffle is enabled, or we can just bundle it with Adult Trade shuffle once that's figured out.

The maintainer initially chose the selectable child-only interpretation, rather
than holding it for the adult chain. Kareem then confirmed the release decision
on 16 December, verbatim:

> Ship the cucco please.

**Confirmed decision:** ship the child-only trade option in 0.3.14, off by
default. Waiting to bundle it with the adult chain is no longer the plan.
Direct Cucco receipt applies whenever child trade is selected; adult/both
remain refused until their separate blocker is repaired and played.

Private child packets use a test-only settings subclass that overrides only the
admission hook. The selected family remains set throughout every other constructor
check, including the Chest+Gift dependency. Pool preparation, source transactions,
selector, English text and output writers are the production path, not a private
implementation. The prior temporary-`off` helper is removed because it also skipped
the delivery-family check.

The admission branch integrates the reviewed held head `84b625dd` with the
prepared lift `c5ac4cd4` by a no-fast-forward merge, never a rebase.
The held native receipt oracle fixes are retained. The private path remains an
admission-only bypass for diagnostic packets; public child uses normal settings.

### Public child-only admission

The app offers **Off (native trade rewards)** and **Child trade items**, under
**Trade items anywhere (experimental)**. Child shuffles Cucco and Zelda's Letter,
not Weird Egg; each held item is selected in the RB quick-select strip.
API, CLI, carry-over and settings strings admit the same child mode and still
refuse adult/both. This does not admit the adult capability or Claim diagnostic.
Pool, native writers and game-text transforms are unchanged by the lift.

The static source-pack README is restored byte-for-byte to the reviewed held
template. Only a child-selected source pack appends a clearly marked child
override; off packs retain the original guidance bytes. Seed generation's off
path is unchanged, so the held **356-file** Defaults/Recommended OFF proof remains
the native whole-output evidence, not a newly repeated proof on the admission
head. Source archives themselves necessarily carry changed app/source code.

Prepared lift verification: **858 passed**, 40 focused synthetic/caller files,
`-n 2`, `CLAWSHOT_WORKERS=1`, BelowNormal/windowless, dump variables unset.
Ruff format-check and check passed **53 scoped Python files**. Viewed headless
screenshots `trade-items-child.png` and `trade-items-off.png` show the two-choice
control and its disabled off state. The browser case also proves that removing
Gift while child is selected is loudly refused, then recovers by explicitly
turning child off; no automatic downgrade is introduced.

Maintainer-approved row correction: the castle bribe's native
`Npc_Hylia_Soldier_009_Child_OpenTheGate` Bool has no save index
(`SaveFileIndex=-1`, default false). A missing save value is **not** a saved false.
The bribe passes on decline, ten-rupee payment and gate opening in one session.
After Continue, report the gate only; a closed gate is not failure, and the row
stops there. Readback proves the saved caught transition, earned Cucco and absent
Egg, not persistence of an unsaved native gate. This changes the checklist, not
the feature's scene or predicates.

## Integration invariants

- Preserve every shipped story, courtyard, Master Sword, King Zora, pedestal and
  compact-rupee-label change, including their writer-pair and composition oracles.
- Keep Cucco/Pocket Cucco pool tokens and exact-source text/grant/note scoping.
- Delete the reintroduced child/adult Egg receipt controllers and their tests;
  Cucco acquisition does not depend on a synchronous post-grant stock query.
- Keep the independent child sources, Letter admission/completion and native
  caught/fee/refusal conditions at the outer castle gate.
- Keep the separate unresolved Claim controller dormant; this integration does
  not claim to repair its delayed-stock failure.
- Keep trade off output byte-identical to the shipped main code with the same
  seed, settings and generator version. New packs are inputs, not unconditional
  output files.

The merge picked up a plan-only main advance to `fd03e78b`; product code and tests
are unchanged from the requested `89dab13b` control (0.3.13).

## Required proof

Focused synthetic checks run at two pytest workers; native input checks, complete
OFF two-tree comparison and packet preparation are separate maintainer-owned,
serialized steps. No game is started by this track.

`test_trade_admission.py` checks the retained delivery-family failures and compares
the held path with a constructor whose admission hook alone is lifted. Synthetic
pool equality and actual native grant/text byte equality are separate cases.
The native case belongs to the dump tier, not the focused synthetic run.

Child hand packets must prove direct chest Cucco use at the original castle step
and the caught-guard bribe. Existing Egg rows are not Cucco receipt proof. The
adult Pocket Cucco and Claim diagnostic rows remain separate and cannot admit
adult/both. The maintainer extends the layered fixture with the two declared
Cucco actor packs; this track does not copy those inputs.

Verification of the held integration:

- Focused synthetic/caller set: **847 passed, 1 skipped**, 39 files, `-n 2`,
  `CLAWSHOT_WORKERS=1`, BelowNormal/windowless, all dump variables unset.
  The skip was the optional Playwright module, not a native pass.
- Headless Chromium held-surface case, with Playwright enabled: **1 passed**.
  The viewed private screenshot `trade-held.png` shows no trade control and a
  clear refusal when an imported settings string requests child trade.
- Ruff format-check and check: **52 scoped Python files passed**.
- A fresh fail-closed process query and the run monitor saw no Longshot/Hookshot
  game or launcher process during either focused run.

Maintainer OFF comparison on the held head passed: **356 files identical** across
Defaults and Recommended, against main `fd03e78b`. The first native run reported
**53 passed, 3 failed**; packet preparation did not run. One parity witness
incorrectly tried to decompress an uncompressed PouchTable. The other two
compared bags-generated grant continuations as though they were vanilla actions.
The source trace explains the difference: the first Claim capture interposes its
stock guard on those edges; main's preceding Egg capture already interposed them.
Independent review accepted this explanation and the corrected oracle; the
maintainer's native rerun passed all **56 cases, 0 skipped**, including actual
private/public-path byte parity and both compiled native receipt-window walks.
The corrected oracle identifies untouched native events **by name**, keeps each
whole native event unchanged, and permits only named bags-generated grants to
enter the exact Claim guard, cloned original grant and original continuation.
Focused repair verification: **79 passed**, `-n 2`, with dump variables unset;
Ruff format-check/check passed for the three changed test files. This includes
44 compiled-flow execution cases across both shared flows/all three hand-over
sites, a lost-reward bag-edge negative case and native actor/action/next mutation
negatives. The maintainer's pinned-main control passed the two receipt cases;
the named first added companion is a **small Quiver**, not a Bomb Bag.
The repair changed no production writer or other `src` file.
Packet preparation and input verification passed; all four rows booted to their
maps on Longshot 4.1.0 with Skip cinematics off and crash zero.

Maintainer-approved bribe-row correction: the native paid-gate Bool is unsaved
(`SaveFileIndex=-1`), so a missing save value is not false. Decline, payment and
opening must work in-session. After Continue report only; closed is not failure
and the row stops there. Saved proof is caught0->1, earned Cucco and no Egg.

## Played results

**16 December 2026 · Longshot 4.1.0 · `84b625dd` (child option merged in `1c28f2f0`).**
The [child visits](#child-hand-results-16-december-2026) covered waking Talon with a chest Cucco
and paying the castle guard after capture. The player kept Zelda's Letter. The guard opened the
gate for 10 rupees. It was open on that Continue, not a promise for every reload.

In a separate **private adult Talon visit**, the player reported “Cucco picked up, Talon woken up,
normal pre-Epona scene.” Only autosaves support that visit. Adult trade is not available.

## Child hand results: 16 December 2026

Both rows are **PLAYED PASS**, accepted by Kareem on Longshot 4.1.0, no crash.

### Child chest Cucco and Talon

Kareem, verbatim:

> CUCCO-TALON: Excellent, all worked as expected, correct card, forgot to save after, but got to Talon and accepted teh cucco and left, gone after reload, still have letter.

Copied-save readback supports the chest receipt and native consumption:
an autosave in Kakariko holds Cucco stock 1/history true, the chest open,
Talon asleep and castle Step02_01 (`1619408863`). Two later castle saves hold
Cucco stock 0/history true, Talon awake and Step04 (`670458110`); Letter remains
1, Weird Egg stock 0/history false, rupees 30. The requested manual save after the
chest was skipped; the autosave supplies that receipt state. The played Talon
log rotated out: this row has Kareem's report and copied saves, but **no played
load-line proof**. The earlier boot check is separate evidence, not a substitute.

### Child Cucco and castle bribe

Kareem, verbatim:

> CUCCO-BRIBE: I didn't realize he needed you to get caught first, works great, refuses at first, got caught, paid 10 rupees, gate opens, still have items. Open after reload.

Copied castle saves show uncaught/30 rupees/Cucco 1, then caught/20 rupees/
Cucco 1, Letter 1, Egg 0, Talon still asleep. The played log contains modified
PouchTable, Common layout, GameData, GetPouchContent, castle flow and gate-soldier
load lines. The initial uncaught refusal, capture, ten-rupee payment and opening
are reported; explicitly declining the offered bribe was not separately reported.
**Gate OPEN after Save and Continue is observed, not required**: reload remains
report-only because the native paid-gate Bool has no save index.

### Remaining private adult rows

Status at the time of child admission, before the [private adult Talon visit](#played-results):

Adult Pocket Cucco/Talon and Claim Check receipt are **not played**. Neither
child result changes their requested evidence: adult still needs a direct chest
Pocket Cucco and native Talon wake; Claim remains a separate first-receipt
marker/save diagnostic, not a wait or final-reward acceptance. Adult/both stay
refused regardless of these child passes.

## Integrated admission verification

- **937 passed**, 42 focused synthetic/caller files, `-n 2`,
  `CLAWSHOT_WORKERS=1`, BelowNormal/windowless, dump variables unset.
- Whole-suite **collect-only: 10,588 tests**, exit zero. No full-suite execution;
  three pre-existing iterator-parametrization deprecation warnings remain.
- Ruff format-check/check: **55 scoped Python files passed**.
- Headless Chromium exercised actual off/child choices, dependency refusal and
  explicit recovery; viewed `trade-items-child.png` and `trade-items-off.png`.
- Source-pack tests verify OFF README bytes against the current template, and
  child output against that same prefix plus child-only guidance, including a
  synthetically rewritten template. No historical README hash is pinned.
  No native writer, pool or off serializer
  change is part of admission; no new native whole-output comparison or dump run
  was performed on this lift. The held 356-file and 56-case proofs remain the
  earlier native evidence.

Player-word follow-up: the app help is **262 characters**, below the 400-character
cap, and explicitly says that only the child chain is available and the adult
chain is not available yet. The headless help-panel assertion and scoped
settings/admission checks passed **88 cases** at `-n 2`; Ruff passed for the
changed UI test. The viewed child screenshot shows the actual help panel.
Whole-suite collect-only still reports **10,588 tests**, exit zero.

Lift review clarification: Child trade leaves the courtyard-shortening option
unused; the app help, CLI help and guide say so plainly. The guide distinguishes
native Egg/Letter sources when child trade is off from the directly shuffled
Cucco/Letter when it is on. Adult/both remain refused with the guidance:
"Choose Off or Child. Getting the Claim Check may not start the wait."
The 262-character child-availability help is provisional wording shown to Kareem,
not an additional verbatim wording approval.

Review-fix verification: **232 passed**, nine focused caller/test files at
`-n 2`, `CLAWSHOT_WORKERS=1`, BelowNormal/windowless, dump variables unset.
This includes Off/Child ZIP reads against both the current and a rewritten
template, every adult/both refusal route, courtyard policy and actual headless
help-panel checks. Changed app/CLI help remains below 400 characters.
Ruff format-check/check passed for seven Python files. The courtyard warning
screenshot was viewed. Whole-suite collect-only: **10,590 tests**, exit zero;
the same three unrelated iterator deprecation warnings remain. No native dump,
seed build, whole-output run or game was started for these review fixes.
