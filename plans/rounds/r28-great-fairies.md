# Great Fairy heart rewards — evidence close (#47)

## Status

**All ten targeted arms PASS, covering all six fountains.** Every runtime result below is **AUTOMATED on Longshot 3.2.0**, using **Clawshot v0.3.7**, tag `4e3247703455ebdb81ab60e6a690c28ac7ce5024`. These are not human acceptance results or Longshot 4 qualification. This track changes no product code, settings, placements or logic.

The [round 27 record](r27-fairy-heal.md) documents the repair shipped in 0.3.6. At this round's start, fixed-build runtime evidence covered only the summit. The additional visits now establish the selected heart-reward cases at the other five fountains; the current-release summit reference also passed.

## Coverage and fixtures

| Fountain / world reward check | Age | Handover family | Arms covered |
|---|---|---|---|
| Death Mountain summit / `DMT Great Fairy Reward` | Child | Din | Container reference |
| Hyrule Castle / `HC Great Fairy Reward` | Child | Ordinary | Container; ordinary Light Arrows control |
| Zora's Fountain / `ZF Great Fairy Reward` | Child | Ordinary | Noncompleting and completing Piece |
| Desert Colossus / `Colossus Great Fairy Reward` | Adult | Ordinary | Container |
| Death Mountain Crater / `DMC Great Fairy Reward` | Adult | Wisdom | Container; completing Piece |
| Ganondorf's Castle / `OGC Great Fairy Reward` | Adult | Courage | Container; completing Piece |

The six scene files are different. Read-only dump inspection found Power, Frore and Nayru call the same ordinary `Dm_SY_GetInEvent` entry; Wisdom, Courage and Din have distinct continuations. Wisdom retains magic-gauge presentation, Courage defense-gauge presentation, and Din its separate magic branch. Common entry identity is not scene-byte equality or proof that an unvisited scene works. The [repair](r27-fairy-heal.md) preserves these continuations around the native in-event award / `CheckHeart` pair.

Each visit used a fresh private library-derived baseline at its fountain mark, the proper age, Lullaby/instrument, an uncollected source, sufficient wallet/rupees and the required Din's Fire gate. These establish events from fixtures, not overworld traversal or logic reachability. The Zora baseline's documented sequence break is not a route proof.

The library baseline `adult-death-mountain-crater-great-fairy` actually stores the summit map `DeathMountainTrail_Adult`. The approved private-only correction to the Crater map and Wisdom sigil is **DELIBERATE edit, not naturally played**; the library original remains untouched. Both accepted Crater arms independently qualified their native Crater map line, first loaded screenshot and fresh position about 0.02 m from the sigil. A label or a prior arm's arrival was not accepted as proof.

## Results across v2–v6

All rows are AUTOMATED driver attempts targeting the build/tag above. Startup refusal rows explicitly contain no completed visit. Life/max-life use quarter-heart units. A successful Container or completing Piece ends at life/max-life 20/20; the noncompleting Piece and ordinary control end at 16/16. Each PASS also requires one local source rise/award, independently counted HUD hearts, farewell, event/loading end, runtime proof of the private patched flow loading, and a dated movement probe. A grant alone is not a control-return result.

| Packet | Arm / fountain | Award observed | Control returned after last text | Result / limit |
|---|---|---|---|---|
| v2 | SUMMIT-HEART / summit | Container; MaxLife 16→20 once | Yes: 7.75 s; stick moved 0.30 m | **PASS**; accepted reference |
| v2 | HC-HEART / Hyrule Castle | Container; MaxLife 16→20 once | Unmeasured; probe not reached | UNCLEAR: post-event card treated as modal |
| v3 | HC-HEART / Hyrule Castle | Container; MaxLife 16→20 once | Yes: 7.42 s; 0.30 m | **PASS**; card timing remains limited |
| v3 | HC-CONTROL / Hyrule Castle | Light Arrows acquired once; MaxLife 16 | Unmeasured | UNCLEAR: one A during a printing speech page; no second A |
| v3 | ZF-PIECE-1 / Zora's Fountain | Piece stock 0→1 once; MaxLife 16 | Yes: 8.02 s; 0.30 m | **PASS** |
| v3 | ZF-PIECE-4 / Zora's Fountain | Piece stock 3→0; MaxLife 16→20 once | Yes: 7.67 s; 0.30 m | **PASS** |
| v3 | COLOSSUS-HEART / Colossus | None; no notes sent | Not reached | UNCLEAR: adult ocarina prompt OCR |
| v3 | DMC-HEART / Crater | None; stopped before payment | Not reached | UNCLEAR: introductory page still printing at its A |
| v4 | COLOSSUS-HEART / Colossus | None; cold startup did not qualify | Not reached | UNCLEAR: 120-second loader timeout |
| v4 | DMC-HEART / Crater | None; launch refused | Not reached | UNCLEAR: previous owned process remained |
| v5 | COLOSSUS-HEART / Colossus | None; fee paid, pre-grant page not dismissed | Not reached | UNCLEAR: isolated full OCR matches never paired |
| v5 | DMC-HEART / Crater | Container; MaxLife 16→20 once | Yes: 9.92 s; 0.35 m | **PASS**; edited arrival qualified |
| v5 | DMC-PIECE-4 / Crater | None yet; stock 3, MaxLife 16 at undismissed caption | Not reached | UNCLEAR: get-message/caption OCR; no caption A |
| v5 | OGC-HEART / Ganondorf's Castle | None; no notes sent | Not reached | UNCLEAR: recorded ocarina letter misread |
| v6 | COLOSSUS-HEART / Colossus | Container; MaxLife 16→20 once | Yes: 8.17 s; 0.34 m | **PASS**; 283 s overall |
| v6 | DMC-PIECE-4 / Crater | Piece stock 3→0; MaxLife 16→20 once | Yes: 9.80 s; 0.35 m | **PASS**; 258 s; edited arrival qualified |
| v6 | OGC-HEART / Ganondorf's Castle | Container; MaxLife 16→20 once | Yes: 8.84 s; 0.34 m | **PASS**; 259 s |
| v6 | OGC-PIECE-4 / Ganondorf's Castle | Piece stock 3→0; MaxLife 16→20 once | Yes: 7.76 s; 0.34 m | **PASS**; 240 s |
| v6 | HC-CONTROL / Hyrule Castle | Light Arrows acquired once; MaxLife 16 | Yes: 15.55 s; 0.30 m | **PASS**; 229 s |

Unexecuted arms add no evidence: v2 stopped after its second arm; v3 did not reach the Crater Piece or either Courage arm; v4 stopped after its two startup attempts; v5 did not run the Courage Piece or ordinary control. Accepted earlier passes were not repeated in v6. The operator could review and run arms individually; the packet's combined command stops at its first non-pass.

The v5 Colossus song and fee succeeded. Its fully printed last pre-grant page consumed about 110 seconds: six complete OCR readings were separated by noise, so the required consecutive pair never authorized an A. The Crater Piece reached its gift scene; item-name OCR delayed its first get-message dismissal by about 52 seconds, then a persistent word-boundary misread prevented any full completing-caption match for another 48 seconds. No A was sent to that caption. The Container at the same fountain obtained consecutive full readings and completed its farewell, movement and observation tail in 265 seconds. These limits did not establish an undismissable completed dialog or recurrence of the released freeze.

The five v6 arms used 420-second caps, at most 35 minutes combined; every arm passed within its cap and confirmed its owned process gone. The loader remained 120 seconds. Original full screenshots were retained; a second cropped/scaled OCR channel independently matched whole written fairy/get pages. Two consecutive fresh complete readings and the one-A guard remained mandatory. Partial readings were never stitched or fuzzily promoted. Contradictory complete channels fail closed. The recorded ocarina alias requires both songbook and Cancel controls.

## Presentation findings

These are paraphrases of the recordings and supported game-file inspection, not copied game text. A correct generic get-item message does not make the following source-specific explanations correct.

| Fountain | Explanation still shown with the replacement | Observed pages / scope for repair |
|---|---|---|
| Summit | The Container is still described using spell/magic-consumption advice | `Dm_FairyFountain_Din_0006_01`, pages 0–2; native-effect explanation begins on page 1 |
| Hyrule Castle | The fairy claims to have strengthened Spin Attack and explains its charging vulnerability, despite the Container or ordinary reward | `Dm_FairyFountain_Power_0004`, pages 0–1; both reward types observed |
| Zora's Fountain | The Piece retains magic-use and return-to-recall-point instructions | `Dm_FairyFountain_Frore_0004_01`, pages 0–1; both Piece arms observed |
| Colossus | The Container retains claims about a temporary damage-prevention spell | `Dm_FairyFountain_Nayru_0004`, pages 0–2; effect claims on pages 1–2 observed |
| Crater | The fairy claims to have doubled magic capacity after either heart reward | `Dm_FairyFountain_Wisdom_0004`, pages 0–1; both accepted arms observed |
| Ganondorf's Castle | The fairy claims stronger bodily protection and reduced incoming damage after either heart reward | `Dm_fairyFountain_Courage_0004`, pages 0–1; both accepted arms observed; preserve the native label's lowercase spelling |

The v0.3.7 [settings documentation](../../docs/settings.md) already disclosed that descriptions of the original upgrades and sister gifts retain their text. The observations agree with that limitation, not a demonstrated new regression in 0.3.7. The search of v0.3.7's README/documentation found no corresponding explicit warning about the Spin Attack card.

### Spin Attack card: one measured interval

The ordinary Hyrule Castle control displayed `Msg_RotarySlash` after the farewell/event end. It was recognized from its exact Spin Attack title in the lower-left card geometry, never as permission to press A. It was visible over **5.719 seconds of sampled observations**, frames **13329–13668**, and absent from frame **13724**, **6.641 seconds after first recognition**. Two clear fresh frames confirmed clearance; **zero dismissal inputs** were sent. These are observation bounds, not an exact appearance-to-disappearance UI lifetime. The completed 20-second post-return tail and final raw image were clear.

This proves the wrong card is not heart-only: it also follows the ordinary replaced reward. Static inspection found the native Power flow's unconditional `Event35` ActionGuide request after its grant. Thus the unmodified first-grant path contains this guide request; no unmodified-fountain human result is claimed.

The accepted Hyrule Castle Container run also shows Spin Attack in its final screenshot. Its sampled receipt missed that late appearance, so **its own duration and clearance remain unmeasured**. Its movement PASS is not a card-clearance experiment. Neither Zora arm showed a card in captured samples/final images. The accepted Colossus, both Crater and both Courage arms completed their post-return observations with no card recognized and clear final classifications. The summit reference did not measure a post-event card lifetime.

## Preparation, cleanup and warm rule

A host GPU-driver update invalidated the installed runtime pipeline cache before v4. Its cold loader timed out, and a bridge-stop timeout skipped the original cleanup guard, leaving a process until the launch tool's deadline. This was a driver/startup failure, not fountain evidence. The repaired cleanup always performs its session-scoped process guard even after loader, bridge-stop or worker-shutdown errors; survivors are reported by PID, never silently left running. Every completed v5/v6 arm confirmed its own process gone.

The separate no-mod/no-save/no-input cold PREP **passed**: native log completion established 42,893 pipelines, 77.813 seconds to completion/first-present and 79.922 seconds including clean quit. Cache size changed from 1,919,218,896 to 1,346,260,613 bytes and modification time was newer than startup. These totals include cached pipelines, not necessarily newly compiled work. Cache metadata was read-only; no timestamp was forced.

Warm PREP completed in **19.266 seconds**, cleanly stopped in **24.047 seconds**, and reported no rebuild warning. Cache size and modification time stayed unchanged. Its frozen receipt correctly remains **UNCLEAR** under the original newer-than-start condition. The operator accepted its readiness evidence and ran the five unchanged arms directly; the receipt was not relabelled.

**Approved rule for a later packet:** require proved pipeline completion, successful first-present startup, clean stop and confirmed owned-process exit, plus either a newly written cache **or an already-valid cache evidenced by no rebuild lines in the startup log**. A missing/empty/incomplete or rebuilt-but-unwritten cache must not gain a warm exemption. Keep read-only before/after metadata and the literal reason in the receipt; no cache touching or forced recompilation. PREP remains explicit, never part of the combined reward visits. The launch tool's test profile owns its private user; an explicit user override is incompatible. The launch receipt's unused `private_user` field is not the authoritative runtime user location.

## Verification and limits

- Six private release builds were made individually after player-game checks; **2,471 shuffled placements** matched the stored inventory. No personal seed/save/profile was used. Library originals remained untouched.
- Initial qualification covered ten baselines, ten written-resource/fixture contracts, shell/PowerShell syntax and fifteen synthetic guard/award regressions. Later card/page/cleanup checks increased the final count to **68 passing private stdlib regressions**.
- Final no-launch qualification compiled seventeen private modules plus its qualifier, passed shell and three PowerShell syntax checks, and replayed **nine recorded-image OCR readings**. Two printing-prefix images stayed incomplete; three noisy finished-page pairs qualified only on their second fresh complete frame. The recorded ocarina screen also qualified. Dual-channel OCR measured 0.609–0.937 seconds per dialog image.
- **1,139 unchanged predecessor files** retained exact hashes, including release inputs and PREP. Private logs, images, saves, seeds, scripts and decoded words remain outside the repository.
- No product tests were added. No pytest, seed build, game or repository-wide formatting/lint gate was run for this documentation close. No game was started by the driver author; all runtime visits were operator-executed.
- Same-number 0.3.6/0.3.7 builds were **not comparable as built**, because placements changed. The optional isolated writer comparison was dropped; no byte-equivalence claim is made.
- No human acceptance, Longshot 4 fairy qualification, natural Crater arrival, whole-route proof, all-reward matrix at every fountain, all-language speech check or separate zero-magic Din branch is established.

## Next round

**Kareem's decision, 6 December 2026:** “Yeah we can tackle the Fairies next round”. Release **0.3.8 contains no fairy presentation repair** and lists the issue with a later-release fix planned. The planned direction, to be confirmed with him when that round starts, is to skip the fairy's explanation of her original gift and the Spin Attack card when the reward is shuffled.

### Proposed files and options — not implemented here

| Area | Proposed next-round change |
|---|---|
| [Gift flow writer](../../src/clawshot/patch/gifts.py) | Route shuffled fairy scenes around only the source-specific explanatory talk steps identified above and Power's guide request. Preserve the actual award, once-only source flag, `CheckHeart`, gauge continuations, recovery and farewell. The existing heart-wrapper cloning is not a presentation bypass. |
| [Event-line writer](../../src/clawshot/patch/event_lines.py) and [marks](../../src/clawshot/patch/event_marks.toml) | Review obsolete post-gift name-only rewrites when their talks become unreachable; retain still-used pre-gift naming. Existing fingerprint/tag-preserving span replacement does not remove false effect claims. Prefer approved flow skipping over inventing replacement localized speeches. |
| [Patch composition](../../src/clawshot/patch/__init__.py) | Integrate only if the new scene routing needs composition changes; no second writer convention or runtime-side patch. |
| [Heart-flow tests](../../tests/test_fairy_heal.py), [gift dump oracle](../../tests/test_gifts_dump.py), [event-line tests](../../tests/test_event_lines.py) | Exercise shuffled versus unshuffled paths, one award/source rise, preserved continuation and no unintended talk/guide bypass. Use synthetic fixtures plus focused real-dump oracles after approval. These tests were not changed or run in this track. |

**No new public option is proposed.** Use existing shuffle selection, without changing what seeds contain or what logic counts. Preserve the unshuffled native path. Do not silently expand the repair to sister advice, new wording or unrelated tutorials.

### Human check

The private, unstaged **ten-minute checklist** covers one fountain from each handover family on Longshot 4: Hyrule Castle, Crater, Ganondorf's Castle and the summit. Fresh isolated baselines and setup are prepared before its clock; no personal profiles or saves are used.

For the next-round text repair, check the correct replacement get message, absence of the source's obsolete explanation/card, correct healed hearts and maximum, farewell, walking/camera/pause, and no duplicate award. Observe at least 20 seconds after return for late cards; retain the exact runtime version and patched-file load evidence. Preserve the explicit edited-arrival qualification at Crater. The unshuffled native path also needs a regression control. No human-check row is completed by the AUTOMATED results above.

