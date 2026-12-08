# Great Fairy reward explanations

## Decision and scope
**Provisional decision:** the orchestrator chose **A** on 7 December 2026; Kareem may overturn it when he reviews the options. The repair this round is approved; the method is not yet confirmed by Kareem. No new option or placement/logic change is introduced.

**Question for Kareem: confirm A, or choose B/C below?** B remains a localized talk substitution at the same isolated explanation branch, without changing the grant, gauge, recovery or farewell routing.

| Method | What the player sees | Failure risk | Build risk | Hand play |
|---|---|---|---|---|
| A — recommended, provisional | Correct item-get, preserved gauge/heal scene and farewell; no original-gift explanation or Spin Attack card | A wrong scene edge could strand the farewell or recovery | Small, guarded flow edit; no translated wording | 10 minutes, four families |
| B — alternative | Correct item-get, a short neutral fairy line, preserved recovery/farewell; no Spin Attack card | Unapproved wording or poor translations; scene timing still needs checking | Larger message edit across languages; explanation branch can be retained instead of removed | 10 minutes, four families |
| C — card only | Existing original-gift speech remains; no Spin Attack card | Still tells the player the shuffled reward has the native gift's effects | Smallest edit, but does not repair the reported speech | 3 minutes at Hyrule Castle |

No sister advice, unrelated tutorial, new wording or public option is in scope. No user-facing release line is written before method confirmation. This changes newly generated shuffled-fairy output, not existing saves or seeds.

## Starting evidence and plan

The branch starts at `53aee38f3be13646ad18c64f8e254c9c2d94694e` (0.3.8 and round records). The [round 28 record](r28-great-fairies.md#next-round) and [heart repair](r27-fairy-heal.md) are the baseline.

Read-only inspection of all six native scene flows confirms a material implementation detail: the obsolete explanation is a terminal talk branch inside the C16 parallel fork, not a sequential step whose `next` can be bypassed. Remove only that branch from its fork; keep its sibling animation branches and join. Hyrule Castle also requests the Spin Attack guide after its C15-01 grant; disconnect only that terminal request while retaining the inserted once-only source flag. The shared handover wrappers stay unchanged except for the existing heart repair.

Planned gift-writer touch points: new private `_fairy_presentation` helper and its first-grant call from `patch_flowchart`; no trade-item functions. Remove obsolete post-gift name-mark entries, retaining Wisdom's pre-gift name mark. Synthetic and focused dump tests cover six scenes, both heart kinds and ordinary rewards, preserved branches/joins, source flags, recovery and farewell, and unchanged unshuffled transforms.

## Flow families

| Fountain | Scene suffix | First grant / shared handover | Explanation talk / C16 fork |
|---|---|---|---|
| Hyrule Castle | Power | `Event141` / `GetInEvent_Demo_NotLookatObjectEntry` | `Event33` / `Event126` |
| Zora's Fountain | Frore | `Event174` / same ordinary entry | `Event31` / `Event126` |
| Desert Colossus | Nayru | `Event163` / same ordinary entry | `Event34` / `Event109` |
| Death Mountain summit | Din | `Event212` / `GetInEvent_GreatFairyDin` | `Event44` / `Event206` |
| Death Mountain Crater | Wisdom | `Event144` / `GetInEvent_GreatFairyWisdom` | `Event34` / `Event106` |
| Ganondorf's Castle | Courage | `Event144` / `GetInEvent_GreatFairyCourge` | `Event34` / `Event116` |

The ordinary family shares the exact callee entry, not scene bytes. Wisdom retains the double-magic gauge continuation, Courage the defense gauge continuation, and Din the `GreatFairy_HasNoMPOnDinDemo` branch and native gauge continuation. Each scene's C16 explanation fork and recovery/farewell remain independently traced; a shared wrapper is not evidence of scene equality. Native Power `Event35` calls `ActionGuide:OpenActionGuideSceenForce` with guide type 5 after its grant.

Tracing the summon entry (`EntryPoint0`) as well as the named cinematic entry shows the recovery shared by all six scenes. Their repeat/recovery calls are Power `Event21`, Frore `Event16`, Nayru/Wisdom `Event14`, Courage `Event15`, and Din's local `Event111`, all targeting Din's `RecoverSequence`. The shared Din sequence calls `TriForcePoint:Recover` at `Event30`/`Event89`; the common routine retains its HP/MP heal and heart-gauge stabilization wait. Only the isolated C16 talk fork arm is removed; the join, remaining cut sequence and farewell stay native.

## Verification and acceptance

The provisional repair is built. No game has been started by this track. It remains **built, not played** until Kareem confirms the method and completes the Longshot 4 rows. Automated Longshot 3.2.0 visits, if run by the operator, are separate evidence and do not qualify Longshot 4 or human acceptance.

Focused checks after the final code/test edit, each using two pytest workers and one generator worker, BelowNormal priority, hidden windows and a fresh successful player-game process check:

- Synthetic/caller command: `uv run --with pytest-xdist pytest -n 2 tests/test_fairy_heal.py tests/test_event_lines.py tests/test_gifts.py tests/test_bags.py tests/test_event_models.py tests/test_gift_display.py tests/test_gifts_display.py` — **181 passed**.
- Dump command: `uv run --with pytest-xdist pytest -n 2 tests/test_gifts_dump.py::test_dump_six_fairy_heart_grants_and_outer_preloads tests/test_gifts_dump.py::test_dump_fairy_presentation_preserves_every_other_scene_operation tests/test_gifts_dump.py::test_dump_gift_shuffle_moves_great_fairies_through_their_new_flags tests/test_gifts_dump.py::test_dump_each_changed_flow_round_trips_and_differs_only_where_intended tests/test_event_lines_dump.py` — **9 passed**, using the supported read-only dump. Dump variables were unset for the synthetic run.
- `uv run ruff format --check` and `uv run ruff check`, each scoped to the four changed Python files — **passed**.
- Full synthetic suite, full dump gate and seed sweep — **not run**; no full-gate permission requested.

New coverage includes six shuffled scenes with each of an ordinary item, Container and Piece; six unmoved scene selections; four changed presentation contracts; retained pre-gift naming; and real-dump scene differences, untouched parallel siblings/joins, source setters, recovery/farewell and timeline equality. Existing heart-wrapper tests prove the native add/`CheckHeart` pair and unchanged shared continuations. The complete gift-flow intended-difference oracle passed too.

Initial synthetic failures printed a missing `Index` in the invented query; native query payloads confirmed the fixture omission. Initial dump comparison failures were printed and traced to other fountains' existing source-flag reads inside Din's shared advice flow; the oracle now includes those explicitly declared rules. No product behavior was changed to satisfy either assertion.

## Unshuffled output comparison

The same seed and settings were independently built using the round-start 0.3.8 source and the provisional repair. **All 67 output files were byte-identical**, with no added, missing or changed files (65 RomFS files plus the two seed reports). This uses the existing three-area first-dungeon test slice, Chest shuffle only, with all six fairy rewards unshuffled. It is not a full-world fill or an all-settings equivalence claim. Both outputs used the same three areas, Gohma goal, and disabled cheap-shield setting; no placements were forced.

The first full-world comparison attempt hit its bounded tool deadline before writing output; its process exited. An empty shuffle was then refused by the existing progressive-item policy. The admitted test slice above is the completed comparison; neither failed setup is counted as evidence.

## State at round close

**Built product head:** `108d506791fceca89e2bf56209675907bcc0d20c`; subsequent commits change this evidence record only. Method A remains provisional pending Kareem's confirmation. Four full natural seeds were rebuilt individually from the prior round's pinned recipes on that head. Every shuffled placement matched its stored inventory: **1,724 of 1,724** across the four outputs. Each build used one worker, BelowNormal priority, hidden windows and fresh fail-closed game-process checks. An earlier attempt was stopped by the guard when an operator-run game appeared; that interrupted attempt is not a completed build.

All four handover families and the native Hyrule Castle control now have an accepted **AUTOMATED PASS on Longshot 3.2.0**. The first Ganondorf's Castle and summit attempts remain separate UNCLEAR results, as does PREP.

Four replacement Longshot 4 rows are staged using the shared stager, revision 3, from the main checkout's interpreter. Each has its own copied seed, writable library-derived baseline, slot 03, pinned hashes and fresh-save reset on every start. Staging executed no runtime command and wrote nothing into an installed launcher or existing player profile. Staging and profile boots alone do not qualify a fountain scene or replace hand acceptance.

The operator's initial four profile boots did **not** load their saves: the native save list reported no usable slot record, and no map line followed. The stager had accepted descriptive baseline-folder names as account IDs. Those initial profiles remain untouched and retired; they establish no fountain behavior. Replacement profiles use byte-identical baseline copies under a canonical 32-hex account ID. The shared stager now rejects invalid account-folder names before writes. An independent check verified all four replacement seed/baseline pairings, source/copy/staged hashes, product commit and slot; the Hyrule baseline's historical “control” label is not a different reward fixture.

| Hand row | Minutes | Acceptance focus |
|---|---|---|
| `HC-HEART-v2` — Hyrule Castle / ordinary family | 2 | Correct Container get and heal; no original Spin Attack explanation/card |
| `DMC-HEART-v2` — Crater / Wisdom | 2 | Correct get/heal, retained magic-gauge continuation; no doubled-magic claim |
| `OGC-HEART-v2` — Ganondorf's Castle / Courage | 2 | Correct get/heal, retained defense gauge; no original protection claim |
| `SUMMIT-HEART-v2` — summit / Din | 4 | Correct get/heal, no spell explanation; includes 2 minutes for Save/Continue and repeat summon |

All four require the farewell, usable walking/camera/pause and at least **20 seconds after control returns** watching for a late card. Checklists require closing both game and launcher first. Setup overruns stop the clock; unknown pages are not permission for blind A presses. The Crater baseline remains an explicitly **deliberate edited arrival, not naturally played**. The summit uses the existing-magic fixture and does not qualify Din's separate no-magic branch.

The optional duplicate native-control human visit is dropped first and is not staged; it belongs in the headless matrix. Do not drop a family to claim a complete check. The four-family budget is **10 minutes total**, not four independently expandable sessions. No hand row has been played.

**Still unproven at close:** Kareem's hands and method confirmation; Longshot 4 fairy behavior; repeat visits, leaving/re-entry and saved once-only persistence; Din's zero-magic case; natural Crater arrival; all reward/language combinations. The ONCE grade proves one local award during a measured visit, not a second visit or reload. PREP remains UNCLEAR under the first driver; the revised warm rule has offline coverage but no reported live PREP pass. The original frozen drivers and their receipts stay unchanged.

## Headless driver handoff

The private driver is copied from the accepted round-28 v6 packet; its predecessor is untouched. Four shuffled Container arms cover ordinary/Power, Wisdom, Courage and Din. A fifth arm is a genuinely unshuffled Hyrule Castle control, not the prior shuffled Light Arrows control. Its effective Power flow and fairy text are native; its ordinary shared get entry is unchanged. The unshuffled output comparison above supplies its private packet.

Final no-launch qualification passed **71 stdlib regression cases**, compilation of **19 driver scripts**, verification of **13 frozen reader files** against the product commit, shell syntax and three PowerShell syntax checks, five pinned baseline contracts, and all five real written-source contracts. It launched no game and issued no live bridge or process-query command. The packet was frozen with 3,938 file hashes before handoff.

The driver retains v6's complete-page/two-fresh-frame reading rule, independent dialog-crop channel, one-A guard, exact payment, one measured source rise/local award, HUD/live-heart agreement, farewell, event/loading end, dated movement and at least 20 seconds of post-control observation. Shuffled obsolete speeches are detection-only and cannot authorize dismissal; a recognized shuffled guide card fails, including in the tail/final image. The native control requires its original explanation and Spin Attack card, with two fresh clear frames proving automatic clearance and no card-dismissal input.

PREP is explicit and separate: **10 minutes maximum**, plus five visits at **7 minutes maximum each**, for **45 minutes total**. Its warm-cache rule accepts proved pipeline completion, first present, clean stop and confirmed exit with either a fresh nonempty cache or a preexisting nonempty unchanged cache and **no rebuild logged**. Synthetic missing/empty/rebuilt/incomplete/unclean cases cannot use that exemption. Before/after metadata and the literal decision are retained; the driver never touches the installed cache.

**Acceptance boundary:** the automated visits below are distinct from human acceptance. Remaining gaps are listed in [State at round close](#state-at-round-close); a successful boot alone is not a fairy presentation pass.

No public option, runtime code, patch-composition edit or pack resource entry was added. The user-facing release line remains withheld pending Kareem's method confirmation.

## Operator PREP result and next-driver rule

**7 December 2026, Longshot 3.2.0, operator-run PREP: UNCLEAR.** First present was reached, but the frozen driver did not qualify startup because the warm launch logged no pipeline-completion/title proof. Its cache assessment did qualify the unchanged warm cache: **1,346,260,613 bytes**, unchanged size and modification time, no rebuild lines, and a clean stop. This is not a PREP pass.

The operator accepted readiness separately from that unchanged-cache evidence and two recent Longshot 3.2.0 shop visits, then started the five visits directly. This override neither relabels PREP nor establishes any fountain result. The frozen driver and its receipts remain untouched.

**Approved by the orchestrator for the next driver version:** a preexisting nonempty cache with unchanged size/mtime and no rebuild logged may qualify startup from first present plus clean stop and confirmed owned-process exit, without a pipeline-completion line. Missing/empty caches, rebuilds without the required fresh cache, explicit incomplete startup and unclean/unconfirmed exits remain ineligible. The revision is implemented only in the new second driver below; the first frozen packet and its UNCLEAR result remain unchanged.

## Automated visits on the provisional repair

**AUTOMATED on Longshot 3.2.0**, operator-run against product commit `108d506791fceca89e2bf56209675907bcc0d20c`. Attempts are kept separate. These results are not Kareem's play or Longshot 4 fairy qualification.

| Arm / attempt | Total seconds | Award / payment | Control after last text | Result |
|---|---|---|---|---|
| Hyrule Castle shuffled Container | 230 | MaxLife 16→20; exact 50 fee | 8.05 s; farewell dismissed | PASS |
| Crater shuffled Container | 232 | MaxLife 16→20; exact 200 fee | 7.86 s | PASS |
| Ganondorf's Castle, attempt 1 | 199 | MaxLife 16→20 proved | Not established | UNCLEAR: three mid-typing farewell readings; no blind input |
| Ganondorf's Castle, attempt 2 | 244 | MaxLife 16→20; exact 500 fee | 7.89 s | PASS; no post-event card observed, observation complete |
| Hyrule Castle native control | 238 | Native magic flag 0→1; exact 50 fee | 15.22 s | PASS; native Spin Attack card observed |
| Summit shuffled Container, attempt 1 / first driver | 383 | No award reached | Not reached | UNCLEAR: driver whole-page reading limit |
| Summit shuffled Container, attempt 2 / second driver | 240 | MaxLife 16→20; exact 25 fee (78→53) | 8.38 s | PASS; one get page, ONCE grade, no post-event cards, observation complete |

The operator viewed the first Ganondorf's Castle attempt's ordinary farewell image: no obsolete explanation or card. That observation does not establish control return for that attempt. The native control's lower-left `Msg_RotarySlash` card was visible over **5.593 seconds of sampled observations**, frames **13163–13499**; this is not an exact full UI lifetime.

The first summit attempt held its fully drawn pre-grant `Dm_FairyFountain_Din_0001_01`, page 2, with its continue arrow. Both OCR channels read the leading standalone first-person `I` as `l`; whole-page completion remained empty across 250 samples. Samples 76–79 preserve a partial last word followed by three complete cropped readings. This is a driver reading limitation, not a demonstrated game fault; that attempt reached no award.

The separate second-driver summit run passed on 7 December, **02:53:40–02:57:40**, after the operator's copy passed its 77-case qualification. MaxLife rose at frame **11302**; farewell `Dm_FairyFountain_0403_03` was dismissed before the measured return of control. This completes the selected four-family automated presentation coverage on 3.2.0, not human acceptance or repeat-visit qualification.

## Second driver: narrow OCR and warm-start qualification

The second private packet copies the frozen first driver without changing its product, seeds, baselines, presses or timing. Only whole-page comparison equates the complete normalized one-letter words `i` and `l`, symmetrically. There is no inside-word substitution, other-letter correction, fuzzy matching, prefix completion or stitched reading. Recognition windows, choices and ocarina controls remain exact.

The regression built from recorded summit samples **76–79** keeps the partial final word incomplete at 76. Samples 77 and 78 are the first fresh complete pair; the independent crop at 78 qualifies despite its noisy full-frame channel. A repeated frame still cannot complete a pair. Raw OCR words remain intact in evidence.

The other families were also exposed: Power's `Dm_FairyFountain_Power_0002_01` page **1**, Wisdom's `Dm_FairyFountain_Wisdom_0002_01` page **1**, and Courage's `Dm_fairyFountain_Courage_0002_01` page **3** each contain standalone `I`. Their accepted earlier attempts remain passes, not retroactively failed runs. The native Power control also has standalone `I` in that pre-gift page, its original explanation page 0 and two Navi pages. Din's reported page 2 and following page 3 are exposed too. Shared Din advice/repeat pages appear in every OCR inventory; inventory presence is not execution proof. No audited written page contains standalone `l`.

Warm PREP now accepts the approved first-present/clean-stop/confirmed-exit evidence without a completion line only when the nonempty cache is unchanged and no rebuild or explicit incomplete work is logged. It retains `pipelines.complete=false` and no completion count when none was proved. Cold/fresh-cache startup still needs completion proof.

After the final script edits, offline qualification passed **77 stdlib cases**, compilation of **20 scripts**, verification of **13 frozen readers**, shell/PowerShell syntax and **five unchanged real written-input contracts**. This includes the recorded-sample replay, symmetric one-letter boundaries, negative inside-word/other-letter cases, stale-frame refusal, a warm start with no completion/title line, and preserved failure gates for missing/empty/changed/rebuilt/incomplete caches and bad launch/stop/exit evidence. No game, live bridge/process query, pytest or seed build ran during that qualification. It preceded the separate summit-only operator rerun above, whose seven-minute cap was unchanged.

The second packet is frozen with **3,942 file hashes**. All **3,938** pinned files in the first packet were verified unchanged, and the copied seeds, baselines and reader snapshots are byte-identical. Its subsequent summit PASS is a separate attempt; neither offline qualification nor that rerun relabels the original summit or PREP attempt.

## Played results

**PLAYED, Kareem, 7 December 2026, Longshot 4.0.0, the four staged rows, on product head
`108d506791fceca89e2bf56209675907bcc0d20c`** (merged to main in `ccedd4bb`). He had approved the
method the same morning ("if a is working, sounds good"). This replaces "built, not played" and
"No hand row has been played" above for these four rows only.

| Hand row | What he reported |
|---|---|
| `HC-HEART-v2` | "anim but no explanation, looks good": the Heart Container was handed over with its animation and without the original gift's explanation. |
| `DMC-HEART-v2` | "Looks good". The arrival was the edited one described above, so the natural route to that fountain stays unplayed. |
| `OGC-HEART-v2` | The reward and handover were accepted. The Double Defense border was drawn over the first four hearts but not over the new Heart Container, and was gone after a pause: "Not a big deal". This cosmetic fault is **open**; nothing in this repair addresses it. |
| `SUMMIT-HEART-v2` | "Perfect, no repeat on second visit, just the heal and hint text sending to HC Fairy". The second visit is the one played repeat. |

Still unplayed: Zora's Fountain and Desert Colossus with this repair, the natural Crater arrival, the
summit without magic, other rewards and both Piece of Heart transitions, other languages, and
leaving, re-entering or reloading at any fountain other than the summit's one repeat visit.
