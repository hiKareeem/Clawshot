# Round 30 — trade items anywhere

## Status and corrected foundation

Research and implementation in progress; **not a released shuffle**. Base
`e37819352690a408e1abd4d398669c15c232df90`. The approved round-29 foundation was
merged without rebasing at `004ac1d`; its product strip implementation is
`f50dfd89dfe3fe8df3b62ae77df7adcc77c77c71`.

The original round brief stopped at round 25 and was corrected by the orchestrator
on 12 December. The [round-27 record](r27-trade-anywhere.md) and
[round-29 record](r29-trade-anywhere.md) supersede that incomplete history:

- Kareem rejected extra visible Items-grid squares. Keep the native grid and use
  the accepted **quick-select strip**, including By Type and Recently Selected.
  Hidden, real actor-bound widgets support the strip; they are not extra visible
  squares and do not borrow Hammer, Hookshot, Amiibo, bottle or mask cells.
- Kareem chose **C: adult ingredients never spoil** and confirmed on 12 December
  that the no-timer behavior was played and worked. This replaces the historical
  countdown proposal; do not re-derive clocks or implement a timer controller.
- Deadline-free wording follows the approved C design, **USen and EUen only**.
  Other languages keep their native wording; this limit must be disclosed.
- Native Egg conversions and Claim Check's separate **72-game-hour wait** remain.

The merge had two additive conflicts: retain main's counted-list allocation API
and add the inherited PouchTable allocation function; retain both writer sizing
paths. No format policy was discarded. The round overview was absent at entry;
the supplied corrected brief governs this track.

## Evidence ledger: played is not the same as integrated

| Surface | Evidence | What it does not establish |
| --- | --- | --- |
| Two native trade tokens and carpenter | Round 25, Kareem, Longshot 3.2.0: Saw/Broken Sword independent selection, No/Yes, only Saw consumed, five rupees once and no repeat after reload. | That diagnostic borrowed Amiibo; it is not the full selector or shuffle. |
| Full adult quick-select strip | Kareem's Longshot 4 report, 7 December: By Type with Broken Goron Sword selected, “Perfect, this is very cool.” On 12 December he confirmed holding all adult trade items and selecting/using any of them. Reports relayed by the orchestrator; not rerun here. | Do not infer every recipient, natural source family, interruption or Claim wait from the general strip/use report. |
| Independent exchanges, hatch and Claim | Inherited product modules and synthetic/native file tests recorded in rounds 26–29. | File proof is not a new runtime result. All checks are still absent from the public pool. |
| No-spoil C | Kareem, 12 December: “we tested without timers and that worked, don't want to re-derive it.” | This settles no-spoil, not the new source shuffle, child hatch or Claim Check wait. No new clock investigation is required. |
| Carpenter approach | Round-29 automation selected Saw and closed Items, but did not reach Talk. Native actor has two action anchors and moves; the saved placement is not his live position. | No new carpenter behavior failure is inferred. Approach the visible NPC for hand checks; do not drive to the old pin. |
| Child independent strip / remote Egg hatch / guard | No played result yet. | Adult selection does not certify child conversions, age behavior or the early-game story. |
| Claim first receipt, full wait and final reward | Adapter exists; native timestamp and once-state have file tests. | First remote receipt, no reset, natural elapsed wait, non-sword final reward and retained Claim Check remain owed in game. |
| Lost Woods independent NPCs | Inherited grounded Fado/anchor relocation and one overlapping adult hostile Skull Kid suppression, with file tests. Kareem approved both changes on 12 December. | Approval is not a new played approach/hand-in result. Keep the presence adapter separable and compose it for adult/both only. |

A runtime skipper setting was not supplied with the adult report. Do not invent its
value or attribute scene shortening to Clawshot. New packets require explicit
effective `skip_cinematics=false`, actual loading evidence and private slot-3 saves.

## All fourteen identities and their independent use

Native sources: `UI/Pouch/PouchTable/PouchTable.game__ui__PouchTable.bgyml`,
`RSDB/PouchActorInfo.Product.111.rstbl.byml.zs`, `GameData/GameDataList.Product.110.byml.zs`,
the corresponding actor packs, `RSDB/EventSetting.Product.111.rstbl.byml.zs`, and
`Event/EventFlow/<flow>.bfevfl.zs`. These are identifiers, not bundled game data.
Fresh read-only research resolved 640 active flowcharts from the native version map.

All fourteen have distinct saved ownership history and current stock. History is
not live stock, source completion, hatch completion or permission to hand an item
in. All currently share `Pa_ItemIcon_23`; native priority hides earlier items.
The child Cucco's native pouch spelling is `Pouch_AlarmCoucco`.

| Item / native actor | Native source or conversion | Actual use and what naïve shuffle breaks |
| --- | --- | --- |
| Weird Egg / `Item_WeirdEgg` | Malon: `Goto_HyruleCastle/Event35`. | Native hatch takes Egg at Event55, grants Cucco at Event20. Remote receipt must start the real hatch without falsely completing Malon, Talon or Zelda; Letter/native adult priority otherwise hides it. |
| Child Cucco / `Item_AlarmCucco` | Egg conversion, **not a pool reward/check**. | Talon's show-item row resolves `HyruleCastle_Taron_WakeUp` to `Goto_HyruleCastle_AfterWakeUpTalon`; `Dm_HrlCastle_0020/Event69` consumes Cucco, Event121 advances castle Step04, Event134 sets `Talon_AfterWakeUp`. Native quest dispatch and selectable Cucco must work even if Letter was found first. |
| Zelda's Letter / `Item_ZeldaLetter` | Courtyard `Dm_HrlCastle_0050/Event59`. | Kakariko guard's own Letter show-item event opens the gate and consumes Letter, not another held token. Early Letter cannot imply castle completion, Talon awake, Impa's song or Malon returning to the ranch. |
| Pocket Egg / `Item_PocketEgg` | Anju `Npc_Hylia_049_Adult/Event264`. | Actual first stock transition starts native hatch compatibility; source completion is independent. Remote Egg must not restart another quest or be mistaken for Pocket Cucco. |
| Pocket Cucco / `Item_PocketCucco` | Native Pocket Egg conversion, **not another pool reward**. | Wakes adult Talon without consumption; Anju's separate Event234 reward takes it at Event77. Retain Talon/Epona conditions; owning Cojiro is not their completion. |
| Cojiro / `Item_CojiroCucco` | Anju Event234. | Show real Cojiro to Grog; `Npc_Hylia_017_Adult/Event25` takes it. Native Grog presence is tied to scalar trade progress and otherwise hides the recipient. |
| Odd Mushroom / `Item_OddMushroom` | Grog Event100 (Event116 was retry). | Granny takes it at `Npc_Hylia_053_Adult/Event54`; independent Mushroom exchange unlocks her shop. C removes delivery loss/retry grants, not the real hand-in or minigame clocks. |
| Odd Potion / `Item_OddPowder` | Granny Event167. | Fado takes it at `Npc_Kokiri_Fado_Adult/Event63`. It was never a timed ingredient; native Fado/Grog presence windows and almost coincident anchors prevent independent exchanges without the presence adapter. |
| Poacher's Saw / `Item_PoacherSaw` | Fado Event123. | Carpenter takes it at `Npc_Hylia_012_Adult/Event51`, reward Event58. Keep the real Fortress introduction/reaction prerequisite; remove only aggregate trade progress. His live position is not the saved placement pin. |
| Broken Goron Sword / `Item_BrokenSword` | Carpenter Event58. | Biggoron takes it at `Npc_Goron_Biggoron_Adult/Event26`, reward Event232. This is not the broken Giant's Knife equipment actor. |
| Prescription / `Item_Prescription` | Biggoron Event232. | King Zora takes it at `Npc_Zora_KingZora_adult/Event84`; retain thaw/access and his required post-Water conversation. A remote Prescription does not complete earlier trades. |
| Eyeball Frog / `Item_EyeballFrog` | King Zora Event131 (Event87 was retry). | Scientist takes actual Frog at `Npc_Hylia_045_Adult/Event21`. C prevents spoilage and obsolete replacement farming; the unrelated diving game retains its timer/result. |
| Eyedrops / `Item_EyeDrop` | Scientist Event26 (Event45 was retry). | Biggoron's movie `Dm_DeathMtTrail_0050/Event58` takes them, Event21 gives its assigned reward. That exchange must not initialize/reset a different remotely found Claim Check's wait. |
| Claim Check / `Item_ClaimCheck` | Eyedrops movie Event21. | First successful receipt initializes the native timestamp once and saved started Bool. Biggoron's final Event123 requires actual Claim Check, elapsed 72 game hours and his own uncompleted check. Native Claim Check is retained after the final reward; native Knife takes stay skipped. |

There are **twelve native source rewards**: two child and ten adult. Both Cuccos
remain hatch conversions, not extra copies introduced to balance the pool.
Biggoron's final reward already exists as a shuffled Gift check; it is not an
additional trade-item copy or a reason to infer earlier exchanges.

### Child hatch, Talon and the later Mask Shop

Fresh native reads establish the child hatch callback is
`Goto_HyruleCastle:Step03_01_Npc_Navi_StepStart`: it performs the Egg conversion,
updates selected Cucco where needed and writes Step03_02. The native Challenge
row attaches Navi at Step03_01. The castle hatch-stop graph writes
`HyruleCastle_StopWeirdEggHatchTimer` from eight sensor areas; it is not a general
persisted countdown interface. Remote acquisition needs the native hatch entry
conditions, not a fabricated number of seconds or a forced conversion on pickup.

Talon is a real saved event (`Talon_AfterWakeUp`), not historical Egg ownership.
Malon's Egg grant, showing her Cucco, waking Talon, her ranch song and Talon's ranch
game must be separated when the Egg moves. No early Letter shortcut should satisfy
these. Preserve the physical castle/Talon route and native animation/consume order.

The Kakariko guard's `ShowItem_ZeldaLetter` row is disabled once
`Npc_Hylia_Soldier_003_GateOpen` is true. His flow and `Dm_Kakariko_0010` set that
saved gate; `Npc_Hylia_Soldier_003/Event57` consumes the real Letter. Event129
calls the Fire quest's Letter tail. That tail must not roll later story progress
back when the Letter is delivered out of native order.

The Letter is **not shown a second time at the Mask Shop**. The actual salesman is
`Npc_Hylia_023_Shop_Child`, not the Bazaar's `Npc_Hylia_018_Shop_Child`.
`HappyMaskShop_HasMask_Keaton` reads the saved guard gate plus mask loan stock;
subsequent native loan/sale/debt progression is separate. The original logic's
Letter-history plus Gate Open route must remain available after consumption;
current Letter stock must not be required again. Masks themselves are not shuffled
or moved into trade entries. Bazaar shield-sale gate references are not Mask Shop
admission evidence.

## Selector design: the same strip, no borrowed slots

Extend `patch/trade_selector.py`'s accepted hidden-widget technique to all enabled
identities, preserving each native actor, pouch actor and age flags. Add one real
hidden actor-bound row per identity released from the shared native cell. Remove
only those variants from that cell. Child-only keeps all native adult variants;
adult-only keeps all native child variants. Both keeps Weird Egg as the native
cell's singleton and adds thirteen hidden singleton bindings; no native cell
may be left actorless during screen initialization.

The visible native pane geometry, navigation, equipment, bottles, masks and Amiibo
stay unchanged. Both strip sorts must enumerate each owned enabled token exactly
once. A token's row, displayed icon/name, assigned enum and actual shown actor must
agree. Consuming/hatching one token changes only that identity's selection/stock;
another owned token and ordinary item use must survive menu reopening and Continue.

This is **RomFS-only feasible by the inherited adult implementation**; the child
extension and full-capacity/age/consumption cases still require their own proof.
Do not revive the rejected visible grid, reinterpret left/right menu navigation as
variant cycling, or substitute an event that forces selection for player input.
No Longshot code is currently indicated by the corrected design.

## Independent transactions, receipts and no-spoil C

Reuse `trade_handins`, `trade_availability`, `trade_receipts`, `trade_hatch`,
`trade_claim`, `trade_no_spoil`, `trade_text` and the approved presence adapter.
The table `trade_checks.toml` identifies native sources by flow/event, never by
route order or actor placement index.

- Require actual live input, native age/story/access and an uncompleted source.
  Wrong item, refusal and failed reward admission neither consume input nor mark
  completion. Commit once-state after the actual successful grant/consume path.
- Pocket hatch is compatibility state, not a global substitute for check progress.
  Child hatch must likewise not overwrite later castle/Talon state on duplication.
- Receipt captures run after compiled bag/grant edits and use successful 0-to-1
  stock changes. A duplicate, failed grant or reload does not initialize a hatch
  or reset Claim's wait. No new normal get window inside a native scene.
- C closes the three delivery starts, trade-only stops, native trade-counting
  predicate, dream/warp/sleep/age/load loss paths and obsolete giver retries.
  It does **not** remove shared minigame timers, Egg hatch or Claim's elapsed wait.
- Claim's first actual receipt owns its timestamp. Eyedrops receipt/hand-in does
  not stand in for that receipt; final reward completion is independent of sword
  ownership. Retain Claim Check after the sword.

The earlier parallel-clock investigation and timer-preserving help were withdrawn
when the brief was corrected. They are not prerequisites or alternative shipped
policies under C.

## Provisional public choice and logic effects

This track recommends **one choice**, not two independent booleans:
`shuffle_trade_items = "off" | "child" | "adult" | "both"`, default **off**.
Label: **Trade items anywhere (experimental)**.
Provisionally approved help: “Shuffle child, adult, or both trade chains. Choose
each held item from the quick-select strip. Eggs hatch normally. Adult ingredients
do not spoil; Claim Check keeps its native three-day wait.” Requires Chest plus
Gift (including the effective expanded gift kinds). The orchestrator approved this
choice/name/default/help/dependency provisionally on 12 December; Kareem may
overturn provisional product calls. Native hatch cardinality is also approved:
two child and ten adult source rewards, not extra copies of either hatched Cucco.

The choice lets child qualify independently without claiming adult acceptance.
Nothing becomes release-ready until its corresponding rows pass. Do not expose an
adult/both mode that silently holds its ingredients or leaves recipients inaccessible.

Logic changes, enabled family only:

1. Release exactly that family's native sources and item palette. Unselected
   family remains native. Retain all counts and hatch conversions.
2. Child: retain the native Egg-or-Cucco hatch/use route and the actual Talon-wake
   access rules, without inventing a Cucco pool copy. Forward-only native scene
   writes and the Castle-only Malon source preserve the later Talon/ranch route.
   Letter opens only its own guard gate; Mask Shop access follows the saved gate,
   not continued Letter ownership or possession of another trade item.
3. Adult: replace native-chain `* Access` implications with actual input and real
   recipient access. Preserve Epona/Talon, carpenter introduction and King Zora
   thaw/post-Water conversation. Granny's sale follows her own Mushroom exchange.
4. C makes adult ingredients persistent; no predecessor/recovery-license or timed
   travel guarantee may be inferred for them. Retain native Claim wait as renewable
   elapsed time, without treating it as earlier exchanges completed.
5. Tracker must use per-item stock and per-check completion for independent trade
   checks. Highest acquired trade tier is neither current stock nor collected
   source; consumed input may still explain an already completed check.
6. Off returns before trade source reads/transforms and omits the new choice from
   effective settings serialization. Show complete generated-folder identity with
   the same seed/settings against the base, not just native UI equality.

Enabled seeds gain independent early-game and trade-chain placements and may have
new spheres/dependencies. The beatability search must reject actual self-locks;
it cannot justify native story branches or menu access not implemented in the mod.
No unrelated fill algorithm, preset, default contents or version change is proposed.

## Implementation written; acceptance pending

- Family-scoped table rows and hidden strip widgets; no ordinary slot borrowed.
- Two child and ten adult source rewards, independently recorded by saved source
  flags; tracker completion reads those flags rather than a highest trade tier.
- Child receipt, hatch and actual Cucco/Letter hand-ins; forward-only castle,
  Talon, escape and Fire-intro scene writes. Letter admission is checked before
  its scene can advance the surrounding castle story.
- Castle Malon has a dedicated actor/schedule and reachable source-flow closure.
  The native Ranch actor, flow and original castle hatch/Cucco bindings remain
  unchanged; late acquisition cannot make an unclaimed Malon source disappear.
- Adult no-spoil C, actual-input exchanges, independent first Claim receipt,
  native wait and approved, separable Lost Woods presence adapter.
- Three previously held timed-item actor mappings are scoped to adult/both.
  The default actor table and unrelated palettes are not expanded.

The working-set manifest adds the following native inputs. All five exist in the
canonical RomFS and are absent from both layers of the current gate fixture; the
fixture must be extended before a packed-source gate:

- `Pack/Actor/Npc_Hylia_Malon_Child.pack.zs`
- `Component/AIScheduleParam/Npc_Hylia_Malon_Child.game__component__AIScheduleParam.bgyml`
- `Pack/Actor/Item_OddMushroom.pack.zs`
- `Pack/Actor/Item_EyeballFrog.pack.zs`
- `Pack/Actor/Item_EyeDrop.pack.zs`

## Planned checks and player budget

After final edits: scoped Ruff; focused synthetic state/selector/settings/world/
tracker tests and their callers; focused native source/transform/allocation/event
registration oracles; complete off-folder byte comparison. Synthetic inputs never
come from decoded game data. Tests/builds require the fresh fail-closed player
process check and constrained windowless BelowNormal execution from the brief.
No full suite, sweep or broad dump gate without a separate GO.

Proposed Longshot 4.x packet, **not yet staged**, private library baselines, slot 3,
effective runtime skipper off. Each row is 1–3 minutes; total at most 15:

| Row | Minutes | Required observation |
| --- | ---: | --- |
| Child receipt/strip/hatch | 3 | Real remote Egg with earlier Letter; both strip sorts and ordinary Items; normal native Egg-to-Cucco conversion without losing Letter. |
| Talon/late Malon source | 2 | Prepared native hatch-complete baseline is explicitly not receipt/interval proof. Real Cucco wakes Talon; unclaimed Castle Malon source remains and grants once afterwards. |
| Zelda source/capacity | 2 | Fourteen-held private diagnostic, unchanged grid, and real native Zelda source despite already owning a remote Letter; no extra get window or story rewind. |
| Letter/Mask Shop/reload | 2 | Before Talon, show real Letter to guard; consume only Letter, open gate, use Mask Shop and retain access after same-process Save/Continue without Letter stock. |
| Actual carpenter exchange/reload | 2 | Find live carpenter; wrong item/refusal leave Saw intact; real Saw-to-Broken-Sword exchange and saved once-state. |
| Approved Lost Woods presence | 1 | Both recipients approachable, Fado moved and only the overlapping hostile absent; report only the actual exchanges observed. |
| Claim after sword/native wait | 3 | Actually receive Claim after pre-owned sword, early refusal, ordinary three-day wait, one final reward and retained Claim. Persistence only if observed within budget. |

The child packet is built and independently qualified: four private library
baselines, slot 3, planned **3 + 2 + 2 + 2 = 9 minutes**. Save-table/opaque-byte
preservation, exact stock, age, source-flag absence, unopened guard and sleeping
Talon were checked. New source flags are initialized by the mod, never inserted
into an old save. Adult baseline designs remain reserved, not built or played.
Nothing is staged. No agent launcher; the maintainer uses the shared stager and
owns bootcheck and every game launch.

Drop the Lost Woods row first if Zelda needs a third minute, then the adult
carpenter row if accepting child-only. Dropped/unperformed adult rows keep that
family unaccepted. Stop UNCLEAR at the budget rather than extending it. This
packet does not cover the full natural-source, interruption/recovery, later-mask,
Ranch minigame/song or other-age matrix; no unobserved result is a played pass.

## Verification so far

Fresh read-only canonical flow/pouch/layout/graph probes completed successfully;
two cached native graph decodes were used only after SHA-256 equality with the
current dump. No game or real save was opened or modified. Native-menu analysis
confirmed dynamic table-count iteration; it is supporting evidence, not a reason
to revive the rejected grid. The managed native analysis handle was closed without
saving. No runtime/executable instruction or game resource was patched.

Final focused native selection: **28 passed in 47.75 seconds**. Focused synthetic
tests and callers: **406 passed in 54.99 seconds**. Both used two xdist workers,
one Clawshot worker, BelowNormal/windowless execution, fresh fail-closed process
checks and the shared gate lock; Discord system mods were off. No full gate.

The native composition oracle exposed two inherited integration gaps: rewired
King Zora retries needed their actual reachable sub-flow dependency lists, and
Anju's schedule could not use an unmeasured general AISchedule size formula.
Retry metadata is rebuilt. Anju now follows the existing Mido pattern: verify a
non-growing shape-preserving rewrite and retain its measured native allocation.
The complete composed private-folder oracle now passes. No delivery-clock policy
was re-derived or changed.

The shipped headless Chromium UI lifecycle test passed: **one passed in 17.19
seconds**. It imports the versioned canonical default string, enables Gifts,
replays child/adult/both/off, checks canonical serialization and displayed share
strings, then disables Gifts and verifies the dependent control is inactive.
Private screenshot artifact names are `screenshots/trade-items-both.png` and
`screenshots/trade-items-off.png`; both were inspected. This is app UI proof,
not an in-game strip render or a played trade.

Off-output comparison passed against the exact base `e3781935`: seed 30, identical
Chest+Gift settings, open forest, songs anywhere, the Kokiri/Lost Woods/Deku Tree
slice and Gohma goal. Both production fills passed beatability and wrote **86
files**. Complete relative-path and SHA-256 comparison, including spoiler and
play note: **zero missing, added or changed files**. This is one scoped control,
not a sweep of every settings combination.

Scoped Ruff formatting/lint passed on 25 repository Python files and five private
helpers; the later UI fixture and private builder edits also passed scoped Ruff.
All four touched TOML files, both private PowerShell files and bounded shell
wrappers passed static parsing. No full synthetic suite or broad packed-source
gate was run.

One private both-family canary is built: **217 files, 24 beatability spheres**.
Its controlled permutation starts from a production-valid fill; pool cardinality,
location/tier/stock screens and the final beatability search remain enforced.
The first candidate displaced an early Hookshot behind a native Longshot gate;
the search rejected it before writing. The corrected cycle keeps that tool early.
No product rule, screen, source count or clock was relaxed to admit the packet.

The four child baselines passed independent read-only qualification against
the generated-file hashes, native save schema and recorded byte edits. Their
preparation uses the first Talon's stable actor Hash, preserves the receipt
baseline's original bridge position and sets Sun's Song through its native
`IsGet` flag only (songs have no stock cell). The 14-owned Zelda baseline is a
capacity diagnostic, not an extra-pool-copy or acquisition claim.

No game, launcher, headless runtime, staging or player acceptance is claimed.
The runtime `mods:` load proof, child hatch/Talon/Letter/source behaviours,
Claim wait after sword and live carpenter position still require their hand
rows. The feature remains default-off and branch-only pending those results.

## Integration after the 0.3.12 release

Main `1a30b6f2` (0.3.12 plus site) was merged without rebasing. Trade remains a
0.3.13 feature; the previously built private packet is not regenerated or newly
qualified by this merge.

The 12 December 18:38 gate returned `rc=2` after pytest interrupted on its first
failure, not because the CLI rejected its arguments. The composed-folder test
sent Anju's AI schedule through the generic writer, which correctly refused its
unmeasured resource-size formula. That failure was already repaired before the
initial freeze: remove the schedule from generic file changes and emit a
validated, non-growing `BuiltFile` with its native allocation. The later native
28-test receipt above is the successful rerun; its log replaced the earlier
capture. The earlier King Zora dependency failure was a different attempt.

Synthetic writer regressions now exercise the real schedule builder and folder
writer without a game dump: preserved allocation and event bodies on success,
and rejection of missing, undersized or growing allocations. Post-merge checks
are constrained to focused single-worker synthetic tests while streaming; no
new dump, seed, timing, game or gate-lock result is claimed.

Post-merge verification: **292 passed in 71.69 seconds**, using `-n 1` and one
Clawshot worker, BelowNormal/windowless, with all three dump variables unset.
This includes the four new synthetic allocation cases, Anju route tests, trade
settings/tracker tests and gift/settings/schema callers. Scoped Ruff formatting
and lint checks passed for five files. No new off-output comparison against the
updated main was run; the historical two-tree comparison above remains scoped
to its original base.

## Queued GO: 0.3.12 control, native tier and rebuilt child packet

**Plan only.** Wait for an explicit GAME CLOSED and the authorized queue turn.
No test, seed, resource extraction, staging or lock acquisition is authorized by
this plan itself. Keep the accepted product/regression head `2775abb1` and compare
against **main `1a30b6f2`**, not the historical 0.3.11 control.

Before the turn, prepare a fresh private batch script containing the commands
below. `W` denotes this track's existing private artifact root, supplied outside
this public document; `P` is `.venv/Scripts/python.exe` from this worktree. All
paths below are relative to those roots. Refuse existing output directories.
Do not overwrite packet v1, earlier logs, proofs or extracted source trees.
Acquire the shared lock only through `locked.sh`, using the existing
`locked_step.sh` wrapper with a fresh `main0312-v2` receipt label. Refresh its
legacy queue-line wording if the renewed GO assigns a different line. The
wrapper's 900-second bound applies to the complete batch, not each command.
Post LOCK HELD/RELEASED with the verdict last; never remove another holder's lock
or wait in a retry loop.

Every pytest or seed command below goes through `guarded_run.py`: fresh,
fail-closed CIM check, windowless BelowNormal, `CLAWSHOT_WORKERS=1`, stop only our
owned process tree if a game appears. Export `HOS_SYSTEM_MODS_OFF=discord`.
Use the canonical **1.1.1** RomFS/NUP and current layered fixture through that
helper's `--dump` environment; the five added fixture inputs are already present.
No exported dump variables outside guarded native commands. No game, launcher,
bootcheck, profile writes or staging by this track.

### 1. Off identity against the exact released source

Run sequentially inside the guarded lock payload (`set -euo pipefail`):

```bash
P=.venv/Scripts/python.exe
export HOS_SYSTEM_MODS_OFF=discord
R="$W/qualification-main0312-v2"
K="$W/packet-v2"
test ! -e "$R" && test ! -e "$K"
mkdir "$R" "$K"
mkdir "$R/main-source"
git archive 1a30b6f2 | tar -x -C "$R/main-source"
"$P" "$W/guarded_run.py" --dump --log "$W/logs/off-main0312-v2.log" -- \
  uv run --frozen python "$W/build_seed.py" \
  --repo "$R/main-source" --case off --out "$R/off-main"
"$P" "$W/guarded_run.py" --dump --log "$W/logs/off-branch0312-v2.log" -- \
  uv run --frozen python "$W/build_seed.py" \
  --case off --out "$R/off-branch"
"$P" "$W/guarded_run.py" --log "$W/logs/off-compare0312-v2.log" -- \
  uv run --frozen python -c \
  'import sys; from pathlib import Path; sys.path.insert(0, sys.argv.pop(1)); import compare_off as c; c.ROOT=Path(sys.argv.pop(1)); c.main()' \
  "$W" "$R" --base "$R/off-main" --branch "$R/off-branch"
```

The existing helper imports each requested source tree explicitly. Both builds
use seed 30, identical Chest+Gift settings and the same scoped world/goal, with
trade off; both generator versions must be 0.3.12. Require real fill/beatability
success and `byte_identical: true`, equal file counts, and empty
`missing`/`added`/`changed`, including spoiler and play-note bytes. File count is
measured anew, not pinned to the older 86-file result. The comparison's root is
redirected to the new qualification folder so the historical receipt survives.

### 2. Focused native tier

```bash
"$P" "$W/guarded_run.py" --dump --log "$W/logs/native-main0312-v2.log" -- \
  uv run --frozen --with pytest-xdist pytest -n 2 --maxfail=1 -m dump \
  tests/test_trade_dump.py tests/test_trade_selector_dump.py \
  tests/test_trade_hatch_dump.py tests/test_trade_claim_dump.py
```

Expected: **28 collected, 28 passed**, no skip/error; use a lower worker cap if
the renewed GO requires it. This includes actual composed-folder writing,
source cardinality, event dependency/service metadata, native grid/strip bounds,
hatch and Claim receipt oracles. It is not the entire dump suite. In particular,
the Anju schedule must write with its retained native allocation, without a new
generic formula. A first failure ends the batch: preserve its values and log,
diagnose, and obtain permission for any changed-scope rerun; never retry unchanged.

### 3. Rebuild and qualify the child-first hand packet

```bash
"$P" "$W/guarded_run.py" --dump --log "$W/logs/packet-v2-seed.log" -- \
  uv run --frozen python "$W/build_seed.py" --case both --out "$K/seed"
"$P" "$W/guarded_run.py" --dump --log "$W/logs/packet-v2-saves.log" -- \
  uv run --frozen python "$W/prepare_saves.py" \
  --family child --seed "$K/seed" --out "$K/baselines"
"$P" "$W/guarded_run.py" --log "$W/logs/packet-v2-proof.log" -- \
  uv run --frozen python -c \
  'import sys; from pathlib import Path; sys.path.insert(0, sys.argv[1]); import verify_packet as v; v.PACKET=Path(sys.argv[2]); v.ROOT=v.PACKET; v.main()' \
  "$W" "$K"
```

Require the new seed proof's exact file hashes, positive beatability spheres,
production pool/tier/stock checks and all four independent slot-3 baseline
proofs. Retain the existing stock/age, wallet, source-flag absence, sleeping
Talon, closed guard and byte-preservation checks. Record actual new file/sphere
counts rather than assuming the older 217/24 result. The verifier's packet and
report roots are redirected in memory; frozen v1 helpers/artifacts are untouched.

After these pass, copy the existing four child checklists into packet v2.
Create its README and a v2 copy of the shared-stager wrapper: change every
v1 name/output reference, point at the new packet/proof, and retain the
fail-closed game/hold guards. Parse the PowerShell wrapper without executing
it. Inspect the new proofs and checklist inputs before posting DRIVER READY;
then freeze v2. The maintainer alone stages, verifies Longshot 4.x really uses
the **1.1.1** base, checks native `mods:` load evidence, launches and plays.
Do not reuse the earlier wrong-base evening rows as 1.1.1 acceptance.

This rebuild covers the existing **four child rows: 3 + 2 + 2 + 2 = 9 minutes**
from the table above. Adult carpenter/presence/Claim designs remain reserved,
not independently rebuilt/qualified by these commands; adult/both acceptance
remains outstanding. Built/qualified still means **not played**.

### Budget and readings

Estimates below are **[INFERENCE]**, not a timing run or a promise.

| Stage | Estimated machine time | Required reading |
| --- | ---: | --- |
| Off control, branch and full-folder hash comparison | 2–4 min | Same settings/version; every generated byte identical |
| Four-file native tier | 1–2 min | 28 pass; no skips; real folder composition succeeds |
| One canary, four save copies and independent qualification | 2–4 min | Hash/beatability and all four baseline proofs pass |
| Packet notes, wrapper parse and proof review | 1–2 min | Fresh v2 inputs; slot 3; nine-minute child checklist |

Total estimated **6–12 minutes**, hard cap **15 minutes** for the lock turn.
If time or player activity ends it, stop cleanly, release only our lock and post
exactly which stages passed versus remain unrun. No full suite, sweep, repeated
seed batch or game is included. Publication requires the actual later hand
results, not these machine checks.

### Completed 0.3.12 control and native turn

Validated product/regression head `cab10ef1b4` against exact released source
`1a30b6f2`: **87 files on each side, zero missing/added/changed files, every
byte identical** with trade off. Both real scoped seed-30 fills passed
beatability in two spheres. The complete folders, including spoiler/play-note,
were hashed independently; the historical 0.3.11 receipt was not overwritten.

The four-file native tier passed **28/28 in 25.67 seconds**, eight pytest workers,
three Clawshot workers, windowless BelowNormal and fresh fail-closed process
checks. The authorized turn completed in 155.74 seconds with exit zero and
released its own lock; the final process reading was all zero.

This turn deliberately did **not** rebuild the canary or child packet, stage a
row, start a game, or implement/build the separately proposed Master Sword
presentation fix. Packet v1 remains built on the older base; a 0.3.12 packet
rebuild and the outstanding played acceptance remain unclaimed.

### Song at the newly shuffled Letter source

The first rebuilt child-packet baseline failed before any controlled placement
permutation: a song container inherited the Letter prop's shared receive-flow
rename, then effect insertion demanded a bind/join in that cleanup-only flow.
The native Letter actor in `Dm_SY_GetInEvent` has only `Event335`,
`EventGoOffstageForUser`, with `IsSleepXLink=true`; its caller owns the display.

An exact `1a30b6f2` control with the same private seed number and full-world
Chest+Gift, open forest and songs-anywhere settings, with only trade shuffle
removed, **passed: 191 RomFS resources and 17 beatability spheres**. Its song uses
an ordinary receipt, not the Letter prop. This control does not reproduce a
0.3.12 real-seed failure; child/both trade admits the previously held source.
The partial failed packet remains untouched.

The repair recognizes only a referenced flowchart actor whose sole declared
action is offstage and which has no queries: retain its rename/cleanup without
restarting an effect it is putting to sleep. Unreferenced placeholders, display
or mixed-action actors still require their bind/join; normal caller and timeline
emission are unchanged. Synthetic regression cases cover these distinctions.
A native composed child-Letter/song case checks the courtyard emits `GetDemo`
while its shared cleanup differs only by the inherited actor rename.

After the repair, focused checks passed: **66 synthetic/caller cases** in
`test_event_models.py`, `test_settings_event_items.py` and `test_trade_child.py`;
**19 native cases** in `test_event_models_dump.py` and `test_trade_dump.py`.
Scoped Ruff formatting and lint passed. No full suite or game run was made.
The full-world off control on this branch matches exact main `1a30b6f2`:
**193/193 actual folder files byte-identical**, no missing, added or changed
files, with 17 beatability spheres on each control.

The repaired baseline passed preparation, exposing a separate private-packet
fixture problem: its old unrestricted currency-donor choices and displaced
chest rewards could break reachability after controlled swaps. A new private
builder requires a moved reward's new home to be collectible without that
reward and preserves the original displaced chest rewards too. It retains
pool cardinality, production placement/tier/stock screens and both preflight
and final beatability checks; no product logic or fill rules were relaxed.
Failed private attempts were not written or staged. The corrected fresh
child canary passed and wrote **217 actual files, 22 beatability spheres**.
The old packet and partial failed rebuild remain untouched.

The fresh child packet based on implementation `b4666752ba` is now independently
qualified: all **217 actual seed files** match the build hashes, **22 beatability
spheres**, four private child baselines in slot 3, **3+2+2+2 = 9 minutes**.
The oracle checks each row's intended stock, absent new source flags, original
save bytes and reversible edits; the private library is unchanged. A provenance
receipt pins the implementation and hashes the helper/checklist/proof inputs.
The packet is **unstaged and unplayed**, for Longshot 4.x and game 1.1.1.
Adult coverage, the wider interruption/age matrix and visual song/get effects
are not certified by this private-packet qualification.

### Runtime boot rejection

The maintainer's subsequent Longshot 4.1.0 / game 1.1.1 boot checks crashed on
all four child rows before a map was entered. **The packet is unplayable; offline
qualification is not runtime admission and the earlier hand-ready status is
withdrawn.** No row may be offered for hand acceptance until its map boots.

Read-only inspection identifies the ordinary title movie `Dm_Title_0005.webm`,
not a trade get scene. Its native duration is 99.117 seconds at 60 fps; the
runtime's 99 decoded pictures do not describe the clip's full length. Different
row banks and actors were requested before the same failure: Kokiri Forest for
the receipt row, Hyrule Castle for the other three. The runtime copies of all
four progress files remain byte-identical to their prepared originals.
The guard's progress names Kakariko Village while its caption and pre-map bank
load name Hyrule Castle; its final spawn is not established by the save edit.

A concrete selector difference remains unproven as the crash cause:
`both` creates an empty actor list in native trade cell `Pa_ItemIcon_23`, unlike
native data or the played adult selector. The broader row/binding count is also
different. The trace does not uniquely identify a faulty game actor or function;
the last actor loaded is not by itself causal evidence.

Six private, hash-isolated boot-only controls are built: native selector pair,
nonempty table alone, matching nonempty table/layout pair, adult selector pair,
original library progress with the full seed, and zero mod files with the
prepared progress. Assembly checks exact file/save deltas, retained allocations,
14 unique trade identities for the nonempty candidates and unchanged frozen
inputs. Scoped Ruff passed. No fill, product patch, pytest, staging or game was
run for this investigation. The proposed adaptive checks begin with the native
selector pair and then the single-table candidate; only the maintainer boots
them. These diagnostics do not select a product fix or admit any hand row.

### Proven empty-cell fix and real-seed impact

The maintainer booted all three receipt-baseline controls on Longshot 4.1.0:
native selector pair, nonempty table alone with the old archive, and the matching
nonempty table/thirteen-binding archive. All reached Kokiri Forest with no crash.
The empty native trade cell is the established startup defect; the fixed product
uses the matched third shape: Egg in native cell 23 and thirteen hidden bindings,
retaining the tested pane names 25–35, 37 and 38. Every trade actor still appears
exactly once; no other native inventory cell is borrowed or changed.

**This was reachable by real player seeds, not only the hand-packet permutation.**
`make_seed` unconditionally composes `trade.build` for the selected mode, which
constructs the selector before considering any source reward placement. Thus
every affected `shuffle_trade_items=both` seed emitted the same actorless cell
and would crash players at this startup boundary on the tested runtime.
`off`, `child` and `adult` did not produce this empty cell. Trade-anywhere remains
an unreleased branch feature targeting 0.3.13; this is not a claim that published
0.3.12 exposed the option or that released players encountered it.

Synthetic and native regressions require every PouchTable actor-bearing row to
remain nonempty; the composed child/adult folder checks the real emitted table
as well. The fixed full four-row packet must be rebuilt and all four maps booted
by the maintainer before any hand admission. The three diagnostic receipt boots
do not certify the other baselines, child interactions or the full adult chain.

After the last code edit: scoped Ruff passed on four repository Python files
and the private comparison script. Focused synthetic selector/layout/settings
checks passed **58 cases in 9.98 seconds**; native selector and composed trade
folder checks passed **19 cases in 46.32 seconds**, using two pytest workers,
one Clawshot worker and fresh zero-game checks. The product's emitted PouchTable
and Common archive are both **byte-identical to the maintainer-booted B03 pair**.
No new standalone seed, full suite, full off two-tree comparison, game or staging
was run for this fix. Disabled/no-resource output remains covered by the focused
tests. Full v4 generation and four-row map admission remain maintainer work.

## Child hand results and native hatch correction

Kareem played the fourth child packet on Longshot 4.1.0/game 1.1.1. Talon used
Cucco while retaining Letter and Malon gave the assigned blue rupee; Zelda gave
her assigned blue rupee while the other child items remained; the guard took
Letter, retained Egg, opened the Mask Shop and survived reload. These are played
results for those interactions, not acceptance of every child receipt path.

The receipt row is **not a proved Egg-from-chest receipt**. Its original natural
walk checkpoint already has all four Mido `IsTreasureBoxOpen.<Hash>` Bools true:
the library's helper chests had been opened. The baseline has no Egg ownership
and stock zero. Copied published and working progress files are byte-identical
to that prepared baseline, so no saved after-state identifies another Egg source.
An absent actor Hash in `Bool64bitKey` is not an ordinary-chest closed-state
oracle. The already-open boxes are expected source state, not a trade mass-open
defect; choosing that acquisition row was a packet qualification error.

### Native hatch area, not a day-cycle requirement

Native `Banc/HyruleCastle/HyruleCastle_Static.bcett.byml.zs` binds Area
`4190489777303842820` and EventRequestActor `1546061575272787760` to
`Logic/HyruleCastle_Prefab_ee1b.logic.module.ainb`. Nodes 2, 4 and 5 combine
Player sensor contact with exactly `Goto_HyruleCastle` Step03. The request is
`GotoHyruleCastle_Egghatch_Areaboot`; native EventSetting maps it to
`Goto_HyruleCastle:Step03_01_Npc_Navi_StepStart`. That callback calls EggHatch:
Event55 takes Weird Egg, Event20 grants child Cucco, Event88 writes Step03_02.
This native area route contains no Sun's Song/night predicate. The private row's
day-cycle instruction was wrong; existing item logic and public Egg wording did
not impose one.

The shuffled Malon source had retained its native unconditional Step03 write
even when its reward was no longer an Egg. Native conversion assumes that quest
step implies a real Egg and had no stock guard. Consequently, a hatch animation
could not prove independent Egg acquisition; the unsaved hand report cannot
identify which path ran.

The approved correction removes Malon-source hatch initialization. Only a
successful first real Egg receipt initializes the native path. Both the native
callback and EggHatch entry require live Egg stock, before any conversion or
castle progress. Native area selection, animations, consume order and time
behavior remain unchanged; an empty request neither creates Cucco nor advances
Step03_02. Other held items and independently completed sources remain intact.

### Malon's ranch song follows hatch progress

Native `HyruleField_Child_Static` Malon (`16230097737274633186`), Epona and Talon
placements use `Goto_HyruleCastle_IsAfter_Step03_02_Exp`, not
`Talon_AfterWakeUp` or Zelda. Malon's native schedule selects the ranch C0 row
after that step, with day activity from 06:00 and sleep from 20:00. C0_T dispatches
`Npc_Hylia_Malon_Child:AfterTaronIsBack_Talk`; Event56/71/72 perform her teaching
talk and clear `Forbid_MelodyGet_Epona`. The inherited flow entry's name is not a
Talon-wake condition.

The existing child/Ocarina/day plus Egg-or-Cucco castle-access rule remains a
sufficient reachability abstraction for the real native hatch route when Egg
is shuffled. No new Zelda, castle-Malon reward or Talon-wake requirement is
added; the inaccurate Talon-wake comment/provenance is corrected. Early remote
Letter still does not advance the castle or substitute for Egg hatching.

Replacement hand inputs use an explicitly false native named chest-open Bool
at **Kak Open Grotto Chest** (`12902291359202819102`), never a cleared flag.
The positive receipt row is three minutes; a separate two-minute negative row
claims Malon's non-Egg reward with no Egg/Cucco, walks the native castle trigger,
and requires no Cucco or hatch progress. Their private setup is disclosed and
their maps must boot before hands. No new seed, dump tier, lock or game is run
while waiting for GAME CLOSED; these replacement rows are not yet built/played.

After the hatch edit, scoped Ruff passed on six Python files; Python/TOML and four
private PowerShell wrappers parsed cleanly. Read-only baseline admission accepted
the genuinely closed Kakariko candidate and rejected both an already-open Mido
Bool and a missing named Bool. No save was edited by these checks.

The focused synthetic run used one pytest worker, one Clawshot worker,
BelowNormal/windowless execution and a fresh successful zero-game query:
**85 passed, one failed in 16.16 seconds**. All twelve new hatch/source/ranch
cases passed. The failure exposed existing trade-factory registry debt:
`trade.build` and `trade.actor_table` were absent from the shared writer audit.
The approved registry correction is a separate commit from this hatch change.
Native composition/dump tests, new packet generation, off-folder recomparison,
staging, boots and the replacement hands are not run for this correction yet.

### Separate writer-registry correction

The hatch repair is isolated in `fe606de425`. A separate approved test-only
correction declares `trade.build`, the read-only `trade.actor_table`, the full
trade resource footprint and the common writer's derived allocation table.
It names explicit shared peers rather than inheriting another producer's
coverage. The two Bancs have real Skulltula/token writers; navigation/collision
inputs remain read-only donors, not falsely declared outputs.

Native witnesses now include trade in actor-registry row unions, message-label
unions, and Banc actor preservation. A third flow recipe includes normal trade
transforms before compilation and receipt captures after common grant writers.
The two native-source recipes explicitly delegate trade pairs to that recipe;
none is waived globally. Four source-flow ownership exclusions have native
child/adult/both checks for external-gift ownership of selected trade sources.
A separate native footprint oracle checks every actual
direct/new resource, and the emitted allocation test checks final RSTB entries.

After the final registry/witness edit, scoped Ruff and six repository Python AST
checks passed. The complete synthetic writer audit plus all twelve new cases
passed **21/21 in 3.24 seconds**, at one pytest worker and one Clawshot worker,
BelowNormal/windowless after a fresh zero-game query. No dump/native fixture,
new seed, full off-output comparison, staging, boot or replacement hand was run.
The new native witnesses remain pending the next approved native gate.

Expected integration conflicts with the parallel `king_zora` and Master-get
registrations are additive audit metadata, not a reason to drop either writer:
`FILES` (ActorInfo/GameActorInfo and any shared flow), `COMPOSITION_TESTS`,
`PRODUCER_CALLS`, `NON_WRITING_CALLS`, `PRODUCER_WRITERS`, `SINGLE_TARGETS`,
`DERIVED_FILES` and `FILE_COMPOSITION_TESTS`. On this branch their section
anchors are lines 8, 394, 1690, 1754, 1793, 1859, 1889 and 1904 respectively.
The source-classification change replaces the old direct `items.load` reader
with `trade.actor_table`; keep the classification matching the merged caller.
Any formerly single-target file that gains a peer must move into the shared
footprint and name a real pair witness. No new resource-manifest input is added
by the hatch or registry corrections.

### Follow-up: fixture readers and Granny's shared transaction flow

The two public key-chest synthetic variants now bind their invented empty actor
table at `trade.actor_table`, the actual public seed reader, without bypassing
its table check or the key/bag receipt assertions. Real trade-OFF loading is
unchanged.

Granny's `Npc_Hylia_053_Adult` is shared, not trade-only: the independent Blue
Potion sale at Event12 remains an external gift, while trade owns the Odd
Mushroom hand-in at Event167 and its local conversation routing. Both writers
are declared per file. The native composition recipe requires both actual
writers in that file, preserves the sale and hand-in grants, checks the native
Mushroom debit and both reward continuations; a pair seen elsewhere cannot
satisfy it. Trade receipts now run immediately after bags and before both
ocarina stages, matching production.

The private hand recipe's failed Egg lookup was not a missing forced placement:
its caller omitted `gifts.seed_setup`, leaving the literal `Gift` input alias
unexpanded while the child source checks are NPCs. The replacement caller
retains the same restricted spec, effective settings and gift patch step as
the app/CLI for both fill and controlled replay. Read-only preflight checks
child source admission, exact family pool cardinality and the original named
closed-chest Bool before creating a packet or filling.

These corrections add no product writer, resource input, game rule, setting or
version change. The new native Granny witness and replacement hands remain
unplayed; no dump-tier result or new native off-identity comparison is claimed.

### Granny accepted transaction order

The first follow-up witness inverted the transaction: arbitrary graph reach
from debit back to grant rejected the native reward-first path and could accept
a synthetic input-lost/no-reward path. The replacement requires the grant to
dominate the debit and the debit to dominate completion from the accepted
choice. Its graph includes brewing's fork join, which the generic edit-
preservation snapshot deliberately omits.

Static tracing of the native 1.1.1 Granny caller with the real trade transform
shows accepted Event78, brewing/join Event177, reward Event167, live-input query
Event60, debit Event54, then the new saved completion. With one Mushroom and
room for the assigned Boomerang, the caller trace ends with Mushroom0 and
Boomerang1. The pre-grant hand-over helper has no Pouch actions or nested calls.
Thus this caller does not have the counterfactual debit-first ordering; this
is static event-flow evidence, not an in-game result.

Two executable synthetic order controls check the oracle against actual
inventory/completion effects: reward-first succeeds; debit-first loses its
reward and must be rejected. The production transformer still pins event
sites, not every possible future caller's ordering, so no claim is made about
a different native graph. This repair changes only tests and this record;
the full native shared-writer test is unrun; hand rows remain unplayed.

## Played chest Egg receipt and the Step03 bridge

Kareem's receipt re-row acquired the actual Egg from the genuinely closed
Kakariko grotto chest, but walking the native castle hatch area without first
claiming Malon did not hatch it. The copied post-get autosave, not the unchanged
manual baseline slot, confirms Egg1/owned, Cucco0, Letter1, chest open, Malon's
source unclaimed and `Step_Goto_HyruleCastle=Step02_01`. The area requires exact
Step03. Actor-key bits are not a persisted contact-history oracle.

The independent Malon-no-Egg row passed: the blue rupee was granted once, no
Egg/Cucco appeared, the area did not hatch, Talon could not wake and Letter
remained. That guard/source result remains played evidence.

The shipped ordinary and default-content chest paths both contain a valid
pre-stock capture, the cloned real grant, the post-stock check and the child
initializer. Their next decision is the old
`Goto_HyruleCastle_IsAfter_Step02_01_Exp` surrogate. Its true branch grants the
Egg but skips Step03, exactly the persisted failure shape; its false branch
advances Step03. Thus the early-stage guard is the supported explanation, not a
missing non-Malon adapter. **Inference boundary:** the runtime expression result
itself was not sampled, so static routing is not a recording of engine queries.

The maintainer approved an explicit native-enum before-Step03 predicate, with
equality excluded, on the real first 0-to-1 Egg receipt. Step03 and later are
preserved. The stock-transition capture, Malon's independent source, native
area/live-Egg guard and no-clock design stay unchanged. The predicate is
unsaved; no new inventory identity, public option or resource input is added.

[Compiled chest cases](../../tests/test_trade_child_chest.py) run serialized
key, bag, hatch-receipt and ocarina composition through both chest sizes before
applying the exact native area step gate and live-Egg conversion. Coverage
includes every earlier/equal/later castle phase, duplicates, failed/non-Egg
grants and a Malon-without-Egg check followed by a remote real Egg. The old
tests' injected started Bool and direct hatch-entry call did not prove that
bridge and are not counted as its runtime acceptance.

Only the three-minute receipt row is repeated next, from its original
Egg0/Cucco0, closed-chest private baseline; the old Egg-owned played save is not
a new-receipt baseline. The one-time Malon guard row is not repeated. Require
map boot, actual chest receipt, hatch without Malon or clock workarounds,
Letter retention and same-process persistence. New code and private recipes
remain built-not-played until that row passes; no new native off-identity
comparison or release gate is claimed here.

## Kaepora and child trade coexistence

The union review found that Kaepora's fast-start writer changes
`Dm_SY_BancChange_EscapeDungeon/Event4` from `Goto_HyruleCastle:Step01` to Step02
before the child progress transform. Requiring only the native Step01 caused
`child progress boundary differs` for Kaepora with child or both trade, independently
of the courtyard option. This is a synthetic build failure, not a played crash.

The child writer now admits exactly those two targets at that exact quest/event
boundary. It retains the effective action and guards against that action's own
target: Step02 uses `Clawshot.Trade.ChildBefore.Goto_HyruleCastle.Step02`, not the
Step01 predicate. Other actor, operation, quest, event and target checks remain
fail-closed. Later castle progress cannot rewind. The Step02 predicate already
exists; no new GameData, settings, resource input or registration is added.
Natural Step01 retains its previous guard, and trade OFF retains the existing
natural/Kaepora output byte-for-byte in the synthetic control.

No owl merge or test branch was needed: the current trade branch's
`owl_skips.advance_skipped_field_quest` function is AST-identical to `e14cdb07`.
Tests run the real fast-start factory before the real child transform, in the
production order, without bringing in the owl presentation changes.

[The new cases](../../tests/test_trade_child_owl.py) cover 120 combinations of
Kaepora off/on, trade off/child/both, every synthetic castle phase and strict or
inclusive before comparison; eight real Egg-receipt/Deku-return orderings;
and six malformed or unaudited boundary negatives. Egg-first and return-first
both reach Step03 without a later return rewinding it or retiring Malon's check.
These are serialized execution tests, not native engine observations.

Verification after the final code edit:

```sh
uv run --frozen ruff format --check src/clawshot/patch/trade_child.py tests/test_trade_child_owl.py
uv run --frozen ruff check src/clawshot/patch/trade_child.py tests/test_trade_child_owl.py
uv run --frozen --with pytest-xdist pytest -n 1 -m 'not dump' tests/test_trade_child_owl.py tests/test_trade_child.py tests/test_trade_child_chest.py tests/test_trade_hatch.py tests/test_trade_settings.py tests/test_owl_skips.py -q -x
```

Both scoped Ruff checks passed; **239 synthetic tests passed in 19.11 seconds**,
including all 134 new cases and the receipt/progress callers. One worker,
BelowNormal/windowless, successful fresh process query under rule 5a, dump
variables unset. No dump tier, full union seed, native output comparison,
packet build, staging or game run was performed.

### Courtyard Letter transaction seam

The original two protections are `trade_child.letter_admission(actual_reward)`
on `Goto_HyruleCastle/Event31`, and `source_transform(CHECKS[1], actual_reward)`
on `Dm_HrlCastle_0050/Event59`. The latter commits the independent source Bool
`Clawshot.Trade.CheckDone.Dm_HrlCastle_0050.Event59` after the successful grant.
Copying the reward actor or grant event does not copy that transaction.

A shortened courtyard must retain or factor the child transaction, not decide
from movie history: a completed Letter skips only that grant and continues
Impa; an incomplete Letter checks the actual reward's capacity before any
story/history retirement; cases 0/1 grant, case 2 aborts without completion;
the successful grant writes the exact source Bool before the Impa tail.
This preserves independent retries, including history-only and done-only states.

The existing `letter_admission` is pinned to the original movie site, not an
arbitrary helper chart. Do not substitute `trade_handins._admission` with one
shared rejection tail: already done must continue Impa while capacity rejection
must abort. Do not use `_complete_after`, which also advances the adult Biggoron
quest. A reusable courtyard adapter must preserve the child's Boolean-only
completion and separate admission tails. No courtyard code changed here.

## Fairy-price every-message fixture repair

The rehearsal's three fixed-price cases loaded native trade-caption marks into
invented message archives. On `162bf092` alone the same three cases failed one
step earlier: the shared every-message helper omitted the registered trade
writer entirely. Neither failure is an OFF product leak. The all-writers helper
deliberately invokes `trade_text.changes()` independently of its seed settings;
production composes it only through the enabled adult no-spoil adapter, and
trade OFF returns before that adapter reads any archive.

The test-only repair adds the registered producer, its existing authored
`SyntheticDelivery/DeliveryNote` surface and the English-only composition scope
to the shared fixture. Both synthetic callers explicitly select those authored
marks with a function-scoped monkeypatch, restored after each case. The real
archive transform and independent per-message composition oracle still run;
fixed-price number and grammar controls must remain byte-identical. Native
message fingerprints, missing-label errors and production code are unchanged.

Read-only inspection of the supported native archives found
`ActorMsg/PouchContent.msbt:Item_EyeDrop_Caption` in all 16 locales. Every native
trade mark matched its fingerprint in both approved English archives.
The existing [working-set manifest](../../src/clawshot/pack/resources.toml)
includes complete `Mals/*.Product.110.sarc.zs` resources; this is not a new loose
input. No NUP extraction/cache build or folder-versus-NUP comparison was run.

The test search covered every-message helper callers, writer-pair audits, key
bindings and hint/gift text composition. Final focused command:

```sh
uv run --frozen --with pytest-xdist pytest -n 1 -m 'not dump' tests/test_fairy_prices_composition.py tests/test_digging_text_composition.py tests/test_trade_text.py tests/test_trade_settings.py tests/test_writer_pairs.py tests/test_key_bindings.py tests/test_giver_hints.py tests/test_hint_dungeon_names.py tests/test_event_lines.py -q -x
```

**129 passed in 30.59 seconds**, including prices 0, 10 and 1000 across all
16 authored archives. Scoped Ruff format/check passed for both changed test
files. One worker, BelowNormal/windowless, fresh successful process query and
all dump variables unset. The native-only writer-pair, digging-composition and
fairy-price dump files were inspected but not run. No dump-tier tests, seed
build, staging, boot or game run; no product/settings/resources/version change.

## Native hatch control and receipt observation: boot only

The maintainer reports both new private rows reached their maps on Longshot
4.1.0 with Skip cinematics off and no crash:

| Row | Boot map | RomFS files loaded |
|---|---|---|
| Native Egg control, trade off | Hyrule Castle, child | 191 |
| Instrumented chest receipt | Kakariko Village, child | 205 |

Both boot logs attribute GameDataList, GetPouchContent, Dm_SY_GetInEvent and
Goto_HyruleCastle to the mod. This is **BOOT ONLY**, not a played receipt,
initializer or hatch result. Child/both remains held. No morning requirement
has been established; the earlier morning premise was unverified, not a
maintainer fact or a native-file finding.

Each row still requests a pause-menu Save immediately after the get and
another past the native area. The maintainer's stable-write watcher retains
the entire private save folder after every write, including all autosaves:
the player need not remain paused for a capture command. The maintainer will
supply the immutable played saves and actual runtime logs for diagnosis.

The packet-only observer and compiled chest callers passed **95 synthetic
cases at one worker**. Scoped Ruff, six Python syntax parses, two PowerShell
syntax parses and the read-only immutable-input preflight passed. No native
build, staging or game was run by this track for that handoff; preparation,
settings application and these boot observations belong to the maintainer.
