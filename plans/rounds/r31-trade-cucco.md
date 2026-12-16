# Round 31: held Cucco trade integration

## Scope and admission

Kareem approved the Cucco redesign for the 0.3.14 lineup. This integrates the
[round-30 Cucco cutover](r30-trade-cucco.md) with shipped 0.3.13 behavior; it does not
admit an unplayed shuffle. See the [round overview](r31-overview.md).

**Maintainer-provisional decision, not a Kareem admission decision:** keep the
public all-modes hold until Kareem's child rows pass. `off` remains the only public
value; API, CLI, app, carry-over and shared settings refuse child, adult and both.
Adult/both additionally remain blocked by the separate Claim Check receipt fault.

Private child packets use a test-only settings subclass that overrides only the
admission hook. The selected family remains set throughout every other constructor
check, including the Chest+Gift dependency. Pool preparation, source transactions,
selector, English text and output writers are the production path, not a private
implementation. The prior temporary-`off` helper is removed because it also skipped
the delivery-family check.

A separate `r31/trade-cucco-admit` branch prepares **one** child-only admission
commit on top of the held integration: default off, adult and both still refused.
That commit must be reviewed and must not be merged before the child rows pass.
If the test-only path cannot remain admission-only, the alternative is to keep the
whole feature branch off main until played; widening the private exception needs a
new maintainer decision.

### Prepared admission branch only

On `r31/trade-cucco-admit`, the single prepared lift admits child, default off,
and shows only off/child in the app. Adult/both still fail the shared admission
guard. Its parity tests use the actual public child constructor, without a test
bypass. No pool, native writer or game-text transformation changes belong to this
lift. This is not permission to merge it: the held branch remains all-modes off
until the child hand rows pass and the maintainer admits the separate commit.

The held head `f762fb36` restores main's ZIP `READ ME FIRST` native-slot advice;
only the prepared lift carries the Cucco option paragraph. Review of the held
runtime found no blockers. The template correction passed all **15 pack caller
cases** at `-n 2`.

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
This explanation awaits the independent review and native rerun, not a game claim.
The corrected oracle identifies untouched native events **by name**, keeps each
whole native event unchanged, and permits only named bags-generated grants to
enter the exact Claim guard, cloned original grant and original continuation.
Focused repair verification: **79 passed**, `-n 2`, with dump variables unset;
Ruff format-check/check passed for the three changed test files. This includes
44 compiled-flow execution cases across both shared flows/all three hand-over
sites, a lost-reward bag-edge negative case and native actor/action/next mutation
negatives. The native cases additionally walk actual compiled bag/capture windows
to the original continuation; those native walks have not run here.
No production writer or other `src` file is changed by this repair.
The corrected native parity and packet preparation remain maintainer-owned.
No new Cucco boot or played acceptance is claimed.

Maintainer-approved bribe-row correction: the native paid-gate Bool is unsaved
(`SaveFileIndex=-1`), so a missing save value is not false. Decline, payment and
opening must work in-session. After Continue report only; closed is not failure
and the row stops there. Saved proof is caught0->1, earned Cucco and no Egg.
