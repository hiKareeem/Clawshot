# Round 29 — adult trade items anywhere

## Status and plan

**Held; no public option, pool, logic, tracker or spoiler admission. Built, not played.**
The [round-27 close and next entry](r27-trade-anywhere.md#state-at-round-close) and
[round-26 record](r26-trade-anywhere.md) carry the historical evidence; they are not
repeated here. The accepted strip prototype is promoted first; the rejected expanded
Items grid and its probes are retired, not restaged.

Premise check: the inherited branch is 92 commits behind the round-start main, not 91.
The remaining stated blockers match the held record. The round-start main is
`53aee38f3be13646ad18c64f8e254c9c2d94694e`. The held branch was merged with
`--no-ff` and an Assisted-by trailer, without conflicts, at
`4d95caed621161648244bb177546ad174bcf35f6`. Its only `gifts.py` carryover
is the saved-Bool `add_flags` helper's documentation/formatting; no Great Fairy scene
function is changed by this track. This preserves the separate presentation work.

Order: merge; replace the grid with the accepted hidden-widget strip; migrate
callers and preservation/off-path tests; rebuild versioned private packets from this
code; deliver the guarded Longshot 3.2.0 driver; stage one combined Longshot 4 row
with the shared stager. Old private evidence stays immutable.

**Admission estimate [inference]: at least three further rounds after this one;
four to six is more realistic.** This round can qualify the combined presentation
and one exchange. Natural destination-family receipts and interruption/minigame
isolation, then hatch/Claim/presence acceptance, then complete option/pool/logic/
tracker/spoiler integration and off-output equality are separate prerequisites.
A failed row or rejected presence design increases that estimate. No release is
assigned and no elapsed-time deadline substitutes for evidence.

## File-level carryover

All paths below are repository-relative. Historical working data remains private.

| File(s) | Inherited change and round-29 disposition |
| --- | --- |
| `src/clawshot/formats/bffh.py` | Checked UIL206 sections, names, parts and relocation; retained for hidden required widgets, not a grid reflow. |
| `src/clawshot/formats/rstb.py` | Exact PouchTable allocation formula; retained unchanged. |
| `src/clawshot/pack/resources.toml` | Six inherited inputs: PouchTable/Common, Anju schedule, Lost Woods creation/nav/collision. No additional entry this round; no Lost Woods transform in the C packet. |
| `src/clawshot/patch/write.py` | Exact PouchTable sizing dispatch; retained unchanged. |
| `src/clawshot/patch/gifts.py` | `add_flags` Bool-only helper doc/format change, with seven binary baseline assertions; no scene edit. |
| `src/clawshot/patch/trade_selector.py` | Eleven independent actor rows, native child/Amiibo rows retained; replace expanded-grid transform with hidden bound parts and explicit disabled/no-input boundary. |
| `src/clawshot/patch/trade_checks.toml`, `trade_handins.py` | Stable independent source identities, refusal/admission/actual-input/once-only transactions; retain. |
| `src/clawshot/patch/trade_availability.py` | Anju schedule/preload and Granny/carpenter independent routes; retain. |
| `src/clawshot/patch/trade_receipts.py`, `trade_hatch.py` | Actual stock-transition receipts and native Pocket Egg hatch compatibility; retain, hatch play still owed. |
| `src/clawshot/patch/trade_claim.py` | First receipt starts the existing native timestamp once; native 72-hour/12/36/60 dialogue and final-once guards retained. |
| `src/clawshot/patch/trade_no_spoil.py` | Approved C delivery-only starts/loss routes closed; unrelated minigame timer paths preserved. |
| `src/clawshot/patch/trade_text.py`, `trade_text.toml` | Approved deadline-free USen/EUen spans with control tags retained; fourteen other locales unchanged. |
| `src/clawshot/patch/trade_presence.py` | Provisional Fado/enemy proposal retained but not extended, integrated or included in this round's packet. Kareem may reject it. |
| `tests/test_bffh.py`, `test_pouch_table_size.py` | Synthetic format/allocation oracles; extend the synthetic layout fixture only to name its template. |
| `tests/test_gifts.py` | Saved-Bool compatibility baselines; retain. |
| `tests/test_trade_selector.py`, `test_trade_selector_dump.py` | Replace mutable grid assertions with native geometry/flags/member isolation, real hidden bindings and disabled-output cases; migrate enabled builder calls. |
| `tests/test_trade_anju_availability.py`, `test_trade_availability.py`, `test_trade_availability_dump.py` | Independent schedule and route checks; retain. |
| `tests/test_trade_handins.py`, `test_trade_handins_dump.py` | Admission/refusal/input/once-only/native source oracles; retain. |
| `tests/test_trade_hatch.py`, `test_trade_hatch_dump.py` | Native grant/hatch composition; retain. |
| `tests/test_trade_claim.py`, `test_trade_claim_dump.py` | Receipt, duplicate/reacquisition, native wait and disabled layout checks; retain. |
| `tests/test_trade_no_spoil.py`, `test_trade_no_spoil_dump.py` | Closed starts/losses, native race isolation and disabled bytes; retain. |
| `tests/test_trade_presence.py`, `test_trade_presence_dump.py` | Provisional geometry/creation/off isolation; no new presence work. |
| `tests/test_trade_text.py` | English spans/control tags/locales/off bytes; retain. |
| `plans/rounds/r26-trade-anywhere.md`, `r27-trade-anywhere.md` | Historical records carried by the merge, unchanged. |
| `plans/rounds/r29-trade-anywhere.md` | This round's bounded evidence and remaining admission requirements. |

## Product boundary

Kareem selected C: Mushroom, Frog and Eye Drops do not spoil. Native minigame clocks
and the separate **72-game-hour Claim Check wait are never shortened**. No runtime
patch, new timer controller or public option is introduced.

**Provisional maintainer decision (Kareem may overturn):** label “Adult trade items
anywhere (experimental)”, default off. Help: “Find adult trade items in shuffled
locations. Choose one from the quick-select strip and show it to its recipient.
Mushroom, frog and eye drops do not spoil; Claim Check keeps its native three-day
wait.” Button names may be added only when the game itself shows that mapping.
The USen/EUen limit belongs in settings documentation at admission, not the help.
The option stays absent from both app and settings string until its rows are played.
The internal selector returns before reading native inputs when disabled; this is
not the complete 0.3.8 generated-output equality proof.

## Combined player row — Longshot 4.0.0, maximum 15 minutes

One private diagnostic row, not a shuffled adult-trade seed admission. Start only
through the shared stager after its review. A library-derived private save supplies
the explicitly edited all-eleven diagnostic stock; acquisition is not proved by it.
Do not reuse a player's save. Loading receipts and actual shots/results are required.
The diagnostic's native fortress-side Gerudo Valley entrance anchor is checked
against both its Banc placement and baked StartPos table. Its library baseline
preserves natural carpenter introduction/rescue state and the Claim timestamp.
Only eleven stock/history pairs and the saved map/position/yaw change; metadata,
placement flags and caption remain untouched. Maintainer-run Longshot 3.2.0 attempts
confirmed the initial world spawn; Save/Continue after an exchange remains unproven.

| Minutes | Action and required observation |
| --- | --- |
| 0–2 | Strip-select Saw, reopen Items, move ordinary visible focus and Back; repeat with Eye Drops. Native grid/no adult squares; no invisible-focus jam. Use an ordinary item. |
| 2–6.25 | Safe unpaused gameplay for 4:15; no delivery HUD/spoil notice. Mushroom, Frog and Eye Drops still independently selectable. Menus/dialogue do not count. |
| 6.25–8 | Show Broken Sword and then Saw to the carpenter. Real held models match each choice; wrong item gives no reward and takes nothing. |
| 8–10 | Decline Saw: no stock/reward change. Accept: only Saw consumed and the private diagnostic's five rupees paid once. Revisit/leave-return: no duplicate reward. |
| 10–13 | Save, quit to title, Continue in the same private run. Saw remains absent, five-rupee gain/check persists, other tokens remain; no second reward. Reopen Items after another trade selection and use an ordinary item. |
| 13–15 | Both-sort sweep of remaining diagnostic tokens and record PASS/FAIL/UNCLEAR, loading receipts and shots. No unexplained loss or duplicate. |

Drop the extra final both-sort sweep first if loading/travel overruns; mark it unplayed,
not passed. Never drop refusal, once-only, held-model or Continue observations to claim
this row passed. Stop on a wrong model, lost ingredient, repeated reward or stuck menu.
Native Pocket Egg conversion needs its native feedback and stock evidence; an unexplained
missing Egg is not a passing hatch.

Later rounds: natural receipt from every supported destination family, complete C loss
and minigame matrix, hatch, Claim first receipt/no-reset/full native wait/final once,
Lost Woods acceptance or rejection, full pack/NUP coverage, integration and complete
same-seed/settings 0.3.8 off-output/save-layout/resource-table equality. None is waived
by this diagnostic or its headless counterpart.

## Verification

- Scoped `uv run --frozen ruff format --check` and `ruff check`: **33 Python files clean**.
- Focused synthetic `uv run --frozen --with pytest-xdist pytest -n 2`: **174 passed
  in 3.55 seconds**, covering BFFH/PouchTable allocation, gift/fairy preservation,
  selector, Anju/routes, hand-ins, hatch, Claim, C loss paths, presence and wording.
  Fresh successful empty player census; BelowNormal, windowless, one Clawshot
  worker; dump variables and inherited pytest options unset.
- Product strip commit: `f50dfd89dfe3fe8df3b62ae77df7adcc77c77c71`.
- Four exact native selector nodes: **4 passed in 1.85 seconds**. They prove hidden
  parts/native-pane/member isolation, native PouchTable allocation, enabled folder
  size-table isolation and no written resources when disabled. The same windowless
  BelowNormal/two-worker/one-Clawshot-worker isolation applied; only this command
  received the three dump inputs.
- Private construction/driver scripts: scoped Ruff format/check **8 clean**;
  Python compilation **8 passed**, shell parse **1 passed**, PowerShell AST
  **3 passed**. Private helper/preparation tests: **16 passed in 1.29 seconds**
  with the same clear-player, windowless BelowNormal/two-worker isolation.
  These cover three-consecutive-odd ownership debounce/reset, immediate ABORT
  and query-error refusal, exact OCR/choice gates, fresh native-frame Continue
  proof, missing-ingredient rejection, exact reward/stock/check tuples, and
  relocated bundles with independent fresh save copies.
- One private chest-only seed was built through the current product generator,
  with the trade diagnostic composed before/after its existing bag compilation
  in the qualified order. **139 resource serialization/readbacks passed**;
  both UI resources are byte-identical to the accepted strip packet. The one
  merged size table loses/lowers no native key. Its four private save files
  match their pins; 25 documented field edits change 54 bytes, with no
  introduction/rescue, Claim timestamp, caption or unrelated save change.
- Shared Longshot 4 stager revision 3: the staged row's **139 resource pins and
  four baseline pins match** the packet. The actual prepared profile enables
  only the seed mod, disables Discord, selects slot 03, uses the approved
  account identifier and the persistent main-checkout interpreter. Staging
  executed no Longshot command. This is a profile/input proof, not a boot.
- Earlier guard refusals during maintainer runs executed no pytest/build and
  are not code failures. The first private lint pass printed eight style
  diagnostics; those were fixed before the clean checks and 16-case run.
- Later private driver-only synthetic cases: **36 passed for v2; 63 passed for v3**.
  These exercise protocol decisions, not game acceptance. The v3 revision also
  passed scoped Ruff format/check and Python compilation on six files, shell
  parsing on one entrypoint and PowerShell parsing on three scripts.

The runtime attempts below were maintainer-run. Full suite, broad dump sweep, all
other native trade test files, NUP/cache/full-pack checks, generation batches and
the complete 0.3.8 off-output comparison were **not run by this track this round**.
Historical proof is attributed only to the linked earlier records.

## Private handover and admission state

The versioned combined packet and headless driver are frozen. Old round-26/27
packets remain unchanged. The new packet is a private chest seed plus the bounded
trade diagnostic, not trade-item pool admission. No source dump, generated mod,
save, log or screenshot was added to this repository.

The Longshot 3.2.0 driver has one command and its own copied mod/library-derived
save. It is written to check Saw selection, post-selection Items Back, refusal, one
five-rupee exchange, repeat Talk, native Save/Title/Continue and another repeat Talk. It
requires actual loading receipts and fresh world/stock/check readings; it never
writes selection, inventory, story flags or the Claim stamp directly. Native
menu/Show/Save actions own all changes.
Unknown menus/choices stop as unclear. Rendered held models and visible focus
are human judgments. Area leave/re-entry is not headless-proven without a
qualified return route; it remains in the player's row.

The maintainer approved the unchanged prescribed loader plus an owned-run
watchdog: ABORT before launch and every driver input, immediate cancellation
on ABORT/query error, and foreign classification only after three consecutive
odd ownership readings. Inputs pause on an odd reading; a clean reading resets
the count. The small race in the external loader's own title presses is recorded
in the private README, not hidden as a per-press guarantee.

The maintainer reviewed and ran private copies of three driver versions. Earlier
versions and their copies remain immutable. These are automated diagnostic runs,
not Kareem's hands-on acceptance. The staged Longshot 4 profile/input checks above
do not establish a boot or player result.

## Automated attempts — Longshot 3.2.0

- **AUTOMATED v1 — UNCLEAR, footer reading.** After holding the quick-select strip,
  stepping to Saw and releasing, the world assignment was observed to change to
  Saw. The run opened Items but stopped because OCR joined a key glyph to the
  footer's Back label. Maintainer shot review identified the Items page; the driver
  had not recognised it.
- **AUTOMATED v2 — UNCLEAR, approach budget.** Bounded glyph tolerance recognised
  the Items page after Saw selection. The menu closed and the carpenter approach
  made progress on every step, but its twelve-pulse budget ended about 1.01 m from
  the pinned placement with prompt Empty. No carpenter interaction was reached.
- **AUTOMATED v3 — UNCLEAR, no Talk at the pinned anchor.** The extended,
  progress-guarded approach reached about 0.02 m from the pin with steady height
  and prompt Empty. Three readings without a new best distance stopped the arm.
  In the retained shot, maintainer review saw the carpenter roughly 6–8 m farther
  on near the cooking tripod, not at the pin. Reaching the anchor is not reaching
  a conversation or proving a hand-in.

### Carpenter placement finding

The native `Banc/GerudoValley/GerudoValley_Adult_Static.bcett.byml.zs` record
identifies the pin as `Npc_Hylia_012_Adult`, coincident with its referenced
`AnchorAction1`. The same actor references `AnchorAction2` about 13.5 m away
horizontally. Its approximately 13.56 m movement radius matches the anchors'
three-dimensional separation. A saved placement is therefore not sufficient
evidence of the live carpenter position.

These are configured movement/action anchors, **not proof of the active schedule,
time-of-day condition or live position**. The observed displacement is consistent
with movement, but the precise runtime cause cannot be established from this
offline evidence. The documented 3.2.0 interface supplies Link's position, not a
live actor-position query. No guessed second leg or v4 driver was supplied; the
approach remains with the player's row.

## State at round close

**Held, not released.** Built packet/product source head:
`f50dfd89dfe3fe8df3b62ae77df7adcc77c77c71`. This closeout changes documentation
only; it does not rebuild or alter the frozen packet or drivers.

**Staged row:** `TRADE-C-v1`, Longshot 4.0.0, **15 minutes maximum**, using the
combined checklist above. The player approaches the actual carpenter by sight.
Staging and the three automated UNCLEAR attempts are not a row pass.

**Unproven:** carpenter refusal, hand-in, once-only reward, held models and native
Save/Continue after the exchange; all trade runtime behaviour on Longshot 4 and
all by-hand acceptance. The broader natural-acquisition, C loss/minigame, hatch,
Claim and provisional Lost Woods rows, public integration and complete off-output
oracle also remain owed. No automated result substitutes for them.

**Next driver prerequisite:** a qualified live carpenter position, or a verified
fixture time/state at which he sits at the first anchor. Do not infer that state
from the placement, lighting or movement radius alone. Retain Talk as the only
interaction arrival and the existing safety guards; otherwise keep the approach
manual within the same 15-minute row.

The app/settings-string option stays absent until its rows are played. Claim's
native wait stays **72 game hours**, and the Lost Woods presence design remains
provisional and rejectable. No tests or game run were needed or performed for this
documentation-only closeout.
