# Great Fairy fees and defense display

## Decisions and scope

Built on the held [fairy-text repair](r29-fairy-text.md), starting at `89a9cfe5190acf31734c8ee8030beb8ccd9f421d`, not the later main. Its four hand rows were reported accepted by Kareem on 7 December. This branch's fixed-fee and cosmetic row was subsequently played on 8 December, as recorded below.

**Played product baseline:** `9ed4c17e73284b9cc084829c1a602aa7b8cbcb8a`. V3 has 132 passing no-game cases and an automated Longshot 3.2.0 pass. Kareem's fixed-10 Courage row on Longshot 4.0.0 is **PLAYED**, including the visible defense-outline check; acceptance is limited to that row. The integration branch now includes main and the coverage corrections below; their new verification and the release gate remain outstanding.

**Kareem, 7 December:** “Yeah same as the scrubs please”, answering whether to keep original fees by default or offer one chosen fixed fee. The option is public in the app beside scrub prices, CLI and CS1: `fairy_prices = vanilla|fixed`, default `vanilla`; `fairy_price = 0..1000`, initial fixed value 10. The earlier hidden/null-string proposal was withdrawn before verification or delivery; there is no private settings codec or tracker replay path.

**Provisional application scope, proposed by the orchestrator; Kareem may overturn:** fixed prices affect **all six fountains even without Gift shuffle**, unlike scrubs, whose fixed fees affect only shuffled one-time sales. This is centralized in `world/fairy_prices.py:prices`, shared by logic and the writer. An affordable policy can reuse that effective-price calculation; no third choice exists now. **Provisional zero policy, approved by the orchestrator:** retain the native offering choice and display 0; no scene bypass.

The fee option ships only after its three-minute hand row and a gate; the fixed-10 hand row is now accepted, while the gate remains outstanding. Default fields are omitted from seed JSON/CS1; vanilla registers no fee transforms and returns the original world spec. The separately committed cosmetic repair intentionally changes a shuffled non-defense Courage handover even with vanilla fees; it is not part of the fee no-op claim. The roughly nine-second post-farewell original animation stays intact.

## Native fee and payment evidence

Supported build `e0f3ccfa`, read-only native Clawshot EVFL/BYML/MSBT readers. Each flow below is `Event/EventFlow/Dm_FairyFountain_<suffix>.bfevfl.zs`. `GameData/GameDataList.Product.110.byml.zs` stores each named display variable in `Data.Int`.

| Fountain | Suffix | Fee | Display variable | Wallet comparison | Pay caller → continuation |
|---|---|---:|---|---|---|
| Death Mountain summit | Din | 25 | `GreatFairy_Price1` | `Event69` | `Event123` → `Event532` |
| Hyrule Castle | Power | 50 | `GreatFairy_Price2` | `Event14` | `Event29` → `Event188` |
| Zora's Fountain | Frore | 100 | `GreatFairy_Price3` | `Event17` | `Event24` → `Event189` |
| Death Mountain Crater | Wisdom | 200 | `GreatFairy_Price4` | `Event17` | `Event23` → `Event129` |
| Desert Colossus | Nayru | 300 | `GreatFairy_Price5` | `Event17` | `Event23` → `Event174` |
| Ganondorf's Castle | Courage | 500 | `GreatFairy_Price6` | `Event18` | `Event24` → `Event130` |

Total native first-gift fees: **1,175 rupees**. Every comparison is `PouchSystemActor:EventQueryHasRuppe(Value=fee)`. True case 0 calls `Pay(Value=-fee)`; false case 1 calls Din's `DontPay2`. Choice case 0 reaches the comparison; declining calls `DontPay1`. All six callers use Din's shared `Pay`: `Event120` calls `EventTriggerIncreaseRupee(Value=<argument>)`, then the existing 120-frame wait and display close. Fixed mode changes only six comparison values, six debit arguments and six display defaults; choices, refusal/shortfall edges, payment timing, grants, saved source flags, healing and scene exits stay native.

Every display row has `I32(DefaultValue)`, `ResetTypeValue=8`, `SaveFileIndex=-1`: **unsaved**, not restored from a slot. No price-variable name appears in the 914 decompressed event resources inspected. **[INFERENCE]** a fresh process loads patched defaults even with an existing library-derived save; the driver must establish this in game. No flow initializer or save edit is added to the feature.

## Existing logic

These are local gift rules, in addition to region/entrance/age/traversal requirements:

| Fountain | Existing local rule | Wallet term today |
|---|---|---|
| Summit, 25 | `can_play(Zeldas_Lullaby)` | None: starting capacity 200 |
| Hyrule Castle, 50 | `can_play(Zeldas_Lullaby) and Dins_Fire` | None: starting capacity 200 |
| Zora's Fountain, 100 | `can_play(Zeldas_Lullaby) and Dins_Fire` | None: starting capacity 200 |
| Crater, 200 | `can_play(Zeldas_Lullaby) and Dins_Fire` | None: starting capacity 200 |
| Colossus, 300 | `can_play(Zeldas_Lullaby) and Dins_Fire and Progressive_Wallet` | One upgrade: Adult capacity 500 |
| Ganondorf's Castle, 500 | `can_play(Zeldas_Lullaby) and Dins_Fire and Progressive_Wallet` | One upgrade: Adult capacity 500 |

Sources: existing `data/world/remake.toml` and per-area remake overrides. **No missing-wallet finding about released seeds:** both fees above 200 already require a wallet upgrade. These rules contain no rupee-source or spendable-balance predicate; the model assumes rupees can be replenished, as for shop/scrub wallet logic. It does not budget cumulative spending.

Fixed mode replaces only the fee clause, using the existing `shops.toml` wallet table: 0–200 needs no upgrade, 201–500 one, 501–1000 two. Lullaby, Din's Fire, entrances and traversal stay intact. `generate.prepare` applies this once for generation and tracker reconstruction; vanilla returns the original spec. No fill-algorithm change is made.

## Localized offers and directions

All **480 amount-bearing messages** (five per fountain in each of 16 languages) live in `EventFlowMsg/Dm_FairyFountain_Din.msbt`. Every amount is a number control for `GreatFairy_Price1..6`, not literal digits. Polish has 18 dependent grammar tags across 17 messages; Russian has 30. Keeping those controls and changing the unsaved variables retains native number-dependent grammar. Neither mode rewrites any MSBT for prices. English's native wording may still say “1 rupees”; translation/wording repairs were not requested.

Per fountain the five labels are first offer, three retries and shortfall. First offers are `Dm_FairyFountain_0009_01`, `0010`, `0011`, `0012`, `0013`, `0014`; retry families `0304_01..03` through `0309_01..03`; shortfalls `0601` through `0606`. The native choice remains “Make an offering” / “Don't offer anything”. Zero is therefore honest but awkward: the fairy still asks for an offering of 0. **The engine's accept path at zero balance is not played.**

The all-language research found no separate numeric fee in fairy hints, actor names, item descriptions or journey text. `ChallengeMsg/Info_Meet_GreatFairy.msbt` mentions offerings without numbers. Clawshot's six native directions do embed literal fees: one shared formatter updates fixed-mode spoiler/play-note and shuffled/unshuffled tracker directions without editing canonical `location_names.toml` or native-mode output.

## Cosmetic defense outline

Courage calls `Dm_SY_GetInEvent:GetInEvent_GreatFairyCourge` after its grant. Its native continuation reserves the defense HUD at `Event176`, then unconditionally calls `UISystemActor:EventBornHeartGaugeDefence(IsWaitEnd=True)` at `Event245`. Those are display operations, not the defense item grant. **[INFERENCE]** this explains the old-heart outline with a shuffled Container; the files do not explain why pause clears it.

For a non-defense replacement only, a guarded private wrapper copies three nodes: grant call → generic heart-gauge display → 100-frame wait → native `Event143`. It omits both the defense reservation and its consumer; retains the 30-frame wait, item-aware guide, effect/item cleanup fork and join, and the original scene continuation. Hearts still use exactly one native add/`CheckHeart` pair. Every native entry/node remains untouched; actual Double Defense retains the native path. No new external callee is introduced for ordinary replacements. Original C16 recovery/farewell and the C17 exit/animation remain unchanged. Omitting the HUD animation's own wait can shorten the earlier handover, not the post-farewell exit graph; exact runtime timing remains unproven.

## Verification history — before focused QA

Product code and focused tests are written; **not yet verified**. No pytest, seed build, game or launcher has run by this track. The player-session rule and subsequent evening embargo prohibit verification now. No unrun check is a pass.

After the actual evening **GAME CLOSED** instruction, not a clean inter-session gap, and then a fresh successful fail-closed process check: BelowNormal/windowless, `CLAWSHOT_WORKERS=1`, one focused run at a time, dump variables unset for synthetic:

- Scoped `uv run ruff format --check` and `uv run ruff check` on changed Python files.
- `uv run --with pytest-xdist pytest -n 2 tests/test_fairy_prices.py tests/test_fairy_prices_consumers.py tests/test_settings.py tests/test_shop_settings.py tests/test_app.py::test_schema_is_exhaustive_and_replay_preserves_values tests/test_tracker_logic.py tests/test_tracker_vanilla_rows.py`.
- `uv run --with pytest-xdist pytest -n 2 tests/test_fairy_defense.py tests/test_fairy_heal.py tests/test_gifts.py tests/test_bags.py`.
- Native: `uv run --with pytest-xdist pytest -n 2 tests/test_fairy_prices_dump.py tests/test_gifts_dump.py::test_dump_six_fairy_heart_grants_and_outer_preloads tests/test_gifts_dump.py::test_dump_fairy_presentation_preserves_every_other_scene_operation tests/test_gifts_dump.py::test_dump_each_changed_flow_round_trips_and_differs_only_where_intended tests/test_gifts_dump.py::test_dump_courage_non_defense_handover_omits_only_defense_hud_and_keeps_native_cleanup`, with the three approved dump variables set only on that command.
- Headless actual settings-surface check: fairy policy adjacent to scrub fee, default vanilla, fixed amount enabled without Gift shuffle, 0/1000 accepted and replayed, rejected out-of-range input, default restoration.

The new cases cover every fountain at 0/10/200/201/500/501/1000; all wallet boundaries, missing song/Din, unshuffled fees, unchanged entrances, stale payment/default contracts, all-language variable/grammar controls, public CLI/app/CS1 and tracker directions, and ordinary/Container/Piece/native-defense handovers. Existing recipe vectors retain the pre-feature encoder and the existing settings fixtures remain in the focused run.

Full synthetic/dump gates and sweeps are not authorized. Same-seed/settings whole-output comparison and the private fixed packet require the requested evening build permission. The private proof tool supplies separate baseline/off/fixed/compare commands; receipts must exist before any DRIVER READY claim.

## One hand row — another day, three minutes

**Ganondorf's Castle, fixed fee 10, Longshot 4.0.0.** One copied library-derived adult baseline starts at 500 rupees, Din's Fire/Lullaby owned, four hearts and the source gift uncollected. One stored private placement fixture is revalidated for beatability; it is not a newly refilled natural seed. Private account and slot 03 only; stage using the shared revision-3 stager. No player save or installed runtime folder is modified.

1. Summon once. Fairy must ask for **10**, not 500; accept the native offering choice.
2. Exactly **10** is taken: **500→490**. The Heart Container follows once and heals to five hearts.
3. Before pausing, watch for the reported false defense outline: none on the old four hearts or the new fifth. Then confirm farewell, walking/camera/pause and at least 20 seconds after control returns without a late card. Leave the original exit animation alone.

This sole row covers both fee and cosmetic acceptance and is not dropped while claiming either. Setup overruns stop the row. It does not qualify zero at zero balance, high-fee wallet limits, all six locations, languages, repeat/re-entry/reload persistence or a natural full run. No additional hand row is requested.

The copied operator driver is a single fixed-10 Courage visit on Longshot 3.2.0, at most seven minutes, distinct from this human Longshot 4 row. It must prove the exact mod load, resolved spoken amount, debit, one local grant/heal, farewell and post-control observation. No live result is claimed; its precursor's passes do not qualify the revised packet.

## Initial held commits and operator handoff

- Fee feature: `7263a7187efcddb421e1fe2bbe40097d1dca0115`.
- Separate cosmetic repair: `eec1eddcbfb8f400daaa6c1d55ea60734e6419b3`.
- Both are **written, not verified**, not release-ready. A fresh successful process query found a Longshot 4 launcher and game; verification stopped before Ruff, pytest or seed work. No automatic wait/retry was started. No merge, push, version bump or resource-table entry was made.
- New tests written: **114 parametrized cases** across the fee/consumer/native/cosmetic tests, including three added native Courage cases. Run: **0**. Existing caller tests and all gates are also unrun.

The private `run_qa.py` supplies fail-closed `format`, `lint`, `synthetic`, `cosmetic` and `native` stages, each invoked separately after a clean player-game check. It requests one worker, two pytest processes, BelowNormal/windowless execution and a 115-second total stage budget. It clears all dump variables except for `native`. No stage has run; a formatting stage is an edit, not verification.

**Default-off proof commands**, from the private proof folder, after the requested build permission, one command at a time:

```sh
python -I -B build_proofs.py --game-closed-authorized --head eec1eddcbfb8f400daaa6c1d55ea60734e6419b3 --stage baseline
python -I -B build_proofs.py --game-closed-authorized --head eec1eddcbfb8f400daaa6c1d55ea60734e6419b3 --stage off
python -I -B build_proofs.py --game-closed-authorized --head eec1eddcbfb8f400daaa6c1d55ea60734e6419b3 --stage compare
python -I -B build_proofs.py --game-closed-authorized --head eec1eddcbfb8f400daaa6c1d55ea60734e6419b3 --stage fixed
```

Use the installed project interpreter and the reviewed final product SHA if QA changes it. `baseline` uses the fairy-text parent. `off` and `compare` compare all paths and SHA-256s including both reports, using the same Chest-only first-dungeon slice. This is not a full-world or all-settings equivalence claim. The optional `--off-head 7263a7187efcddb421e1fe2bbe40097d1dca0115` comparison isolates the fee commit; it does not replace a final-head comparison. `fixed` validates all 431 stored private assignments and beatability before writing the single Courage packet. No build or comparison receipt exists yet.

Shared seams to review: CLI flags/overrides; app price metadata; generator defaults and Settings fields/validation/conditional serialization; `generate.prepare` import/price transform; spoiler description formatter; patch composition; tracker vanilla directions; the metadata-derived hidden-set expectation in `test_app.py`. All fee seams are inactive at vanilla defaults. The cosmetic commit changes the Courage source call and shared handover only for a non-defense replacement, plus its synthetic/native caller assertions. No unrelated source, public location definitions, language resources, fill algorithm or runtime code was edited.

| Shared file | Changed lines / blocks |
|---|---|
| `src/clawshot/__main__.py` | 178–182 flags; 278–279 overrides |
| `src/clawshot/app/settings.toml` | 365–385 fairy policy/amount metadata; public order comes from Settings |
| `src/clawshot/data/settings.toml` | 52–53 native defaults |
| `src/clawshot/generate/fill.py` | 202–203 fields; 337–340 validation; 401–404 default-omitting JSON/CS1 fields |
| `src/clawshot/generate/prepare.py` | 12 import; 87 shared fee compilation |
| `src/clawshot/generate/__init__.py` | 38 import; 275–277 fixed-fee directions |
| `src/clawshot/patch/__init__.py` | 490–493 fixed-only composition |
| `src/clawshot/tracker/logic.py` | 59 import; 521–525 unshuffled fixed-fee directions |
| `tests/test_app.py` | 5/14 imports; 119–123 metadata-derived hidden-set assertion |

The private `visits-v1` packet is **prepared, not DRIVER READY**. Its explicit qualifier refuses to proceed without an actual fixed build receipt; the old inputs/receipts cannot qualify it. It uses the unchanged accepted Courage save copy, frozen readers, exact literal-10 offer matching and 500→490 payment checks, and retains source/grant/heal/farewell/control guards and scoped cleanup. A foreign game is declared only after three consecutive odd runtime audits; a clean audit resets the streak. Launch still requires a clean zero-game query and query failures stop immediately. Three new driver-only debounce cases are written, not run. Screenshots support human outline review; the heart counter does not grade defense outlines.

After the fixed build, run `python -I -B visits-v1/qualify.py --game-closed-authorized --head <reviewed product SHA>` from the private proof folder. Only a successful real-input qualification permits `bash arm.sh OGC-HEART` from the visit folder and a DRIVER READY post. Staging the three-minute Longshot 4 row remains deferred. The separate temporary `serve_ui.py` isolates UI preferences for a future headless check; no server/browser has been started and no screenshots exist.

### Evening execution embargo

The orchestrator's 11:12 instruction supersedes the earlier clean-gap allowance: **no pytest, Ruff-with-tests, QA or build until the actual evening GAME CLOSED instruction, even if a process check is briefly clean**. Reading, writing and Git only. The private QA/UI/build/qualifier commands now require explicit `--game-closed-authorized` before any query, check or build; builds still need their separate GO. No watcher, timer or waiting loop is active. Everything remains written-not-verified; this is a deferral, not a pass.

The copied local loader already had strict prefix/blank-query refusal, but its runtime path still aborted on one foreign reading. It now reuses the packet's three-reading decision, holding title inputs and loaded-map promotion during the first two odd readings. The shared loader outside this private packet is untouched. Four loader regressions are written in addition to the three outer-guard cases; all seven are unrun.

## Focused QA authorization and result

On 7 December the orchestrator authorized **focused QA only** after the game closed: format/lint and this track's synthetic/native cases, at two pytest processes, one generator worker, BelowNormal and windowless, each command under two minutes. This was **not** permission for seed builds, off proofs, fixture extension, drivers, sweeps or staging. No such work ran. Every executed command had a fresh successful zero-game process check; the runner also stopped on an in-flight nonzero/failed query.

The first fee/caller run printed **302 passed, 11 failed** in 68.98 seconds. The failure payload showed the supported inline location's `type` and `vanilla` metadata disappearing when the fixed-fee rule replaced the whole mapping. The product helper now retains every old mapping field and replaces only `rule` and `source`. No fixture, assertion, location admission or native access rule was weakened. Existing new consumer tests caught this bug through app validation and generator/tracker reconstruction.

**Final checks, all after that one-line product fix:**

| Focused check | Result |
|---|---|
| Fee/settings/app-schema/tracker synthetic files | **313 passed**, 69.93 s |
| Cosmetic/fairy/gift/bag synthetic files | **108 passed**, 3.38 s |
| Native fee/localization and Courage callers | **17 passed**, 20.62 s |
| Ruff format check and lint, 16 changed Python files | **Passed**, 3.50 s total guarded stage |

Synthetic fee command: `uv run --with pytest-xdist pytest -n 2 -q tests/test_fairy_prices.py tests/test_fairy_prices_consumers.py tests/test_settings.py tests/test_shop_settings.py tests/test_app.py::test_schema_is_exhaustive_and_replay_preserves_values tests/test_app_schema.py tests/test_tracker_logic.py tests/test_tracker_vanilla_rows.py`. Cosmetic and native commands are the lists above, also with `-q`. Dump variables were absent for synthetic runs and set only on the native command.

These include all **114 newly written parametrized cases**, plus callers; every named numeric boundary (0/10/200/201/500/501/1000), missing Lullaby/Din, unshuffled pricing and existing-string vectors ran. Native coverage confirms all six guarded debit/check/default edits, 16-language number/grammar controls, unchanged unrelated flow operations, and the ordinary/Container/Piece Courage cleanup paths. The seven private driver guard cases remain **unrun**, outside this focused product QA. No actual settings-surface browser check was attempted in this restricted window.

**QA product commit:** `9ed4c17e73284b9cc084829c1a602aa7b8cbcb8a`, one semantic line in `world/fairy_prices.py` plus scoped Ruff formatting. The earlier separate cosmetic commit remains distinct. The initial seam line-number table predates formatting; the correction adds the old mapping expansion beside `rule`/`source`.

**Still restricted/unproven:** full gates, same-seed whole-output vanilla comparison, real fixed packet, private driver qualification/execution, staged row and human Longshot 4 result. The prepared packet/proof examples above still name the earlier unverified product pin; **replace that pin with the reviewed QA head before any separately authorized future build**. No fixture or driver was extended or run during this QA window. The one combined three-minute fixed-10 Courage/outline row remains for another day.

## Authorized serial build proof and no-game qualification

The orchestrator authorized three serial builds and their proofs on 7 December, under the shared exclusive gate lock and a ten-minute slot, followed by no-game preparation only. The lock was acquired atomically with an owner record, held for the three builds and comparison, then released. Each build used strict fresh/in-flight/post-build zero-game checks, one generator worker, BelowNormal and windowless execution. No product code changed.

| Build at the reviewed committed source | Build time | Result |
|---|---|---|
| Fairy-text parent `89a9cfe5190acf31734c8ee8030beb8ccd9f421d` | 33.69 s | Built |
| Default-off `9ed4c17e73284b9cc084829c1a602aa7b8cbcb8a` | 33.67 s | Built; entire 67-file output identical to parent |
| Fixed-10 private Courage packet at the same head | 164.72 s | Built; 284 RomFS files, all 431 stored natural placements equal, beatability passed |

The bounded Chest-only comparison includes `spoiler.json` and `play-note.md`, with identical stored settings strings, seed and generator identity; no report normalization. Added/missing/changed path sets were empty. Both complete seed trees hash to `e29ac2b10dc1e7609247c9bd5ee67c59c67357200e31a5f92e0d2726bdfce3a1`. This proves this specified first-dungeon recipe, **not** every setting/whole-world seed or an unchanged cosmetic path when a gift is shuffled. The actual fixed RomFS tree hashes to `2109f73d4002a7ba33b11551d0a0174163a18d209914cc8232f904e09a42b4e6`. Private build and comparison receipts retain every relative file hash.

**Offline driver qualification passed after the lock was released:** real packet hashes/settings/placements, the unchanged library-derived private save copy, written-text extraction, all six unsaved defaults at 10, the literal offer variable, wallet check 10 and payment −10. The written Courage route reaches the one native Heart Container add/heal pair and unchanged cleanup, without the defense reservation/animation. This is file evidence, not proof that a runtime loaded or charged it.

Two private preparation faults were diagnosed from printed values, with no unchanged retries:

- A blanket comparison of the entire shared native graph rejected the Broad recipe's already-existing bag/ocarina guards in six **non-fairy** nodes. The proof now compares all three original fairy entries, all **84** native events reachable from them and unchanged actor/operation bindings. Five synthetic corruption cases require rejection of changed cleanup, entry routing/preloads and actor operation/identity.
- Three final-observation regressions constructed an incomplete object with `__new__`, omitting the real constructor's visual-review state. The fixture now uses the real constructor and closes it; no runtime fallback or weakened assertion was added.

After the last private code fix: **91 synthetic self-checks passed**, **20 Python files compiled**, **13 frozen reader hashes matched**, shell syntax passed and three PowerShell scripts parsed. Real offline input/source inspection passed again. The no-launch receipt pins the actual committed source and all four input receipts. The prepared visit is one seven-minute Longshot 3.2.0 operator arm; the separate Longshot 4 checklist remains one three-minute human row for another day. False defense outlines still require human pre-pause inspection.

**Handoff limit:** no driver/PREP execution, game/launcher, bridge input, staging or full gate was started. The packet is ready for separate operator review/permission, not played. The old preparation pin/embargo status in the history above is superseded by this completed build and qualification record. Actual app-surface browser verification remains unrun.

## Operator offer observation and v2 reader repair

The operator ran the v1 copy on Longshot 3.2.0 and reported **UNCLEAR**, stopping before any offering confirmation. The final screenshot visibly showed the fixed **10** and the wallet still at **500**. This establishes the loaded offering text only; it does not establish the debit, reward, healing, defense outline or return to control. The operator also reported the existing three-minute human row staged and booting on Longshot 4.0.0 at `GanonCastle`, 284 files, crash count 0, and supplied its own player checklist. Booting is not acceptance.

The exact OCR samples showed the right-hand native decline control interleaved between two speech lines. The accepted fairy-text reader recognized both complete choice labels independently, whereas the added fixed-fee check required a contiguous complete price body. The private **v2** reader removes only both independently recognized native control labels before checking the entire literal written fee body; it never removes wallet digits or arbitrary words or joins partial channels. All identical native fee-text aliases are excluded from modal page-A fallback when a choice is missing.

The existing stable-choice guard was retained: two advancing fresh identical readings, or three recognized choices if footer OCR varies. Actual samples 35–37, replayed against the complete actual written-source context, reach the offering boundary only at sample 37. Offline tests intercept that boundary without input; wrong/missing fees or choices, wallet-number substitution, arbitrary inserted words, printing prefixes, stale/repeated/loading readings and partial-channel stitching cannot authorize it.

After the final private code edit, guarded no-game qualification passed **105 offline cases** including **14 new exact-recording/safety cases**, compiled **21 Python files**, matched **13 frozen readers**, parsed the shell and three PowerShell scripts, and rechecked real inputs/source. The original receipt continues to name its original build; copied receipt/report hashes and RomFS files are verified against it. No new seed build or product code change occurred; neither frozen v1 folder nor the operator-owned row was edited. The v2 live rerun, human row and full gate remain outstanding.

## V2 payment finding and native-wallet v3

The operator's second run confirmed one offering input, one local Heart Container/heal (`ONCE`, MaxLife 16→20, life 20), but the wallet fell **500→200** and stayed there. The old driver recorded `exact=false` without immediately failing. That is a driver verdict bug, not an accepted payment result.

**The fixture is inconsistent.** Wallet capacity uses the saved Int `PouchContentMaxNum.Rupee` (hash `0xe0010a50`), alongside the selector `CurrentExpansionActor_Rupee` and pouch ownership/stock. Native Small/Medium/Large capacities are 200/500/1000 ([native grant evidence](r13-item-grants.md)). The actual session baseline's numeric capacity remained **200**; only its selector/Medium ownership and balance were edited. The former manifest's `wallet_cap=500` was a hardcoded claim, not a read of that capacity field.

The actual loaded Courage flow checks 10 and calls shared `Din:Pay(Value=-10)`. The shared action consumes `Argument('Value')`, with no local default overriding it; the offering-to-gift traversal contains one scripted debit and no fixed −300. **Inference, not runtime-source proof:** `min(500−10, 200)=200` explains the observed result. Paying the original 500 from a 500 balance would leave zero under either capacity and could not validate the old wallet edit.

**The staged human row must be replaced before play.** V3 starts from the pinned library save, retains its native Small selector, numeric capacity 200 and every wallet field unchanged, and edits only the non-wallet fixture fields, including starting balance **150**. The expected debit is unambiguously **150→140**. Its live preflight will also check numeric capacity and wallet stocks before input. The operator must use a new row folder and update the checklist; the old staged row, saves and checklist were not edited here.

V3 records the first changed payment observation and immediately raises **FAIL** if its debit differs from 10; later extra charges or refunds also fail. Only fresh after-offering status or dated watch evidence is used; delayed status cannot overwrite newer watch proof. An already established FAIL survives failures while collecting final diagnostics or writing a receipt.

The farewell failure also occurred during printing: the crop contained an exact first sentence and an unfinished second line, while full-frame OCR mixed the speaker and split words. V3 permits an independently recognized prefix only to **wait**. Dismissal still requires two fresh advancing whole-page readings, retains the accepted standalone I/l rule, and resets on stale/repeated/backward/loading observations.

Actual offline OCR of the completed final screenshot exposed a further issue: the broader 2x crop omitted its final word. An independent 3x Bicubic body crop reads the complete native page exactly. The reader retains the broader crop, never combines incomplete channels or guesses missing words, rejects contradictory whole-page readings, and cannot promote a crop-only choice. The completed-image regression also exercises the production OCR caller.

**Final no-game verification after the last reader edit:** the guarded OCR stage passed in 1.42 seconds and qualification passed in 5.47 seconds. All **132 cases** passed: the previous 105 plus 11 payment, nine farewell and seven completed-image cases. Qualification compiled 26 Python files, verified 13 frozen readers, pinned four input receipts, checked the unchanged fixed-price packet and validated the native-wallet baseline (150 rupees, numeric capacity 200, Small selector and every wallet field unchanged). Both stages required fresh zero-game checks with the shared gate absent.

No product tests were rerun and no new product build was made for this private-driver repair. The repair itself started no game or staging; the subsequent automated visit below was run by the operator from a separate copy.

## Automated v3 visit — not human acceptance

**AUTOMATED PASS**, reported by the operator for the 7 December 22:42–22:46 run on Longshot 3.2.0, using a separate copy of the frozen v3 packet. One Courage fountain, fixed fee 10; this is **not PLAYED** evidence from Kareem.

| Observation | Automated result |
| --- | --- |
| Offering | Offer read; one offering input |
| Payment | 150→140; delta 10, `exact=True`, flag watch at frame 13009 |
| Local award | `ONCE`; MaxLife 16→20 at frame 11119; Life/MaxLife 9/16→20/20 |
| Farewell | Recognized and dismissed `Dm_FairyFountain_0403_03` |
| Exit and control | Event ended; control returned 7.5 seconds after the last text; stick moved Link 0.34 m |
| Post-event cards | None observed |

This automated run proves the fixed-10 visit at one fountain on Longshot 3.2.0, not other fees, fountains, languages or human acceptance. It did not establish the visible defense outline; the separate Longshot 4 human result below records that observation. The release gate remains required.

## Human fixed-10 row — PLAYED

**PLAYED**, Kareem, 8 December at approximately 09:22, Longshot **4.0.0**, row `OGC-FEE10-v2`, crash count **0**. One fountain: Courage at Ganon's Castle, fixed fee **10**, product `9ed4c17e73284b9cc084829c1a602aa7b8cbcb8a`.

Kareem's words:

> "asked for 10, took 10, got a heart, no card or outline, regained control."

This accepts the fixed-10 row and its cosmetic observation only; it does not extend the automated or human evidence to other settings.

Still unplayed: fixed fees other than 10, including the fee-0 offering prompt, and the other five fountains.
Random fees are also unplayed and are not implemented; the public modes remain `vanilla|fixed`.

This update records the reported result only. No tests, builds, game runs or staging were performed; further runs await authorization. The release gate remains outstanding.

## Batch integration coverage correction

The maintainer reported three synthetic-tier failures on merged tree `51c922a6` (7,372 passed): the new price factory lacked a writer declaration, and two historical-settings tests still expected no newly added controls. Main at `ccedd4bb` was merged into this branch as `9b2e084`, retaining both tracker imports (`fairy_prices`, then `load_spec`).

### Writer ownership and composition

`fairy_prices.changes` directly writes six fairy flows and `GameDataList`, **not message archives or actor registries**. Localized fee text reads the six unsaved `GreatFairy_Price` defaults. The registry now declares all seven direct files and the common writer's derived resource-size table, with named witnesses for all seven GameDataList peers and the gift writer on every fairy flow. The gift writer's shared `Dm_SY_GetInEvent` footprint also names its Courage-wrapper interaction with the existing scrub, model, bag and ocarina writers.

Coverage written:

- A public fixed-10 seed forces all six fairy rewards to Heart Containers, checks displayed-price defaults and check/debit operands, retains the repaired explanation forks and source setters, and verifies the Courage wrapper omits defense display while preserving native cleanup.
- The native flow/table composition recipe enables fixed fees and preserves earlier edits from every shared GameDataList writer.
- Synthetic fees 0, 10 and 1000 compose with every message writer across all 16 languages; a native counterpart verifies all localized price controls survive alongside hints and reward-name changes.
- A common-writer test retains the fee outputs, earlier hint edits and prior resource allocations.

### Carry-over classification

Both failures are **decided reporting behavior, not regressions**. `test_real_earlier_release_string_and_omitted_defaults_use_the_tagged_oracle` uses the 0.3.3 snapshot; `test_supplied_release_settings_remain_strict_and_survive_preset_restart` uses a supplied 0.3.4 string. Each now requires exactly these two added-default rows, in order, while retaining the other report and replay assertions:

- `Great Fairy prices: Vanilla prices (default).`
- `Fixed Great Fairy fee: 10 (default).`

The historical release snapshots remain untouched. The earlier new-control precedent is `e26bab8f`; exact supplied-report expectations were tightened in `10af96ff`. Published-tag snapshots record what those releases knew, so adding unreleased fairy controls to an old snapshot would incorrectly hide the additions.

### Registration, ordering and native inverse audit

| Audit | Finding and correction |
| --- | --- |
| Event registration | The broad recipe now enables fixed fairy prices and includes the fee module in its writer set. Price edits add no actor/action/query bindings. The Courage wrapper's changed call closure remains subject to the native registration oracle. |
| Step ordering | No dump test used literal `extra_changes[-1]`. The ocarina helper nevertheless rejected every unrelated later module. It now constrains only its actual actor registry and ocarina packs, and its normal fixture enables fixed-10 fees. Song/receipt adjacency and production step order are unchanged. |
| ActorInfo | Fees write no ActorInfo, GameActorInfo or PouchActorInfo rows. Existing row expectations and allowed row writers are unchanged; no actor-table exemption was added. |
| Whole-flow inverse | Existing fee dump tests restore both numeric flow operands before native equality and verify all six default rows. Gift inverse tests already account for the explanation forks and Courage wrapper; their direct gift transforms do not invoke the price step. Message inverses are unaffected because prices write no archives. No inverse exemption was needed. |
| Packed resources | The existing songs/prices recipe now enables fixed fairy fees of 201. Existing GameDataList and event-flow resource rules already cover the outputs; no resource manifest entry was added. |

The import-derived focus includes every app/UI test and follows local test-helper imports and the readers of the changed settings data. Its private manifest is refreshed after merging published main. Synthetic files are divided into eight-file chunks, native candidates into individual files, all with two pytest workers and one Clawshot worker. These new checks are **not yet run**: only an explicit maintainer **GO** authorizes verification; a lock-release post alone no longer does. Fresh zero-game checks and an absent shared lock remain required.

### Published 0.3.9 main and 0.3.8 recipes

Published main `9de2b5369671becdec721d45c04f0f7c1747e8a7` was merged with `--no-ff`, never rebased. Its Fortress-key warning, runtime help and published settings catalog are retained alongside both fairy controls. The fee documentation now states the limited fixed-10 Courage play result rather than calling every fixed-fee case unplayed. This held feature targets 0.3.10; no version bump was made here.

The new 0.3.8 record points to published tag `v0.3.8`, commit `4daf2e3a9c0645858b1890bb39dd6e1f7fe5eff5`, and the existing historical snapshot `f78c8d8a1b194076`. It correctly lacks both fairy controls and was not rewritten. Both original narrowed carry-over cases are preserved. Additional assertions use the real published default recipe `Clawshot-0.3.8:CS1`: the changed-defaults case requires exactly the same two additions, and a separate case simulates 0.3.10, rejects strict old-version import, requires an otherwise empty carry-over report, preserves canonical `CS1`, and checks saved-preset restart without repeated additions.

**Frozen pending GO, not verified:** no format/lint, synthetic/native tests, seed builds, drivers or games were run for these integration corrections. Every native candidate in the private focus manifest is still unrun, including the writer-pair, fee, registration, ocarina and packed-resource cases. The prior automated and human play evidence remains limited to its recorded product baseline; neither proves the newly merged tree or replaces the overnight gate.

The refreshed static focus lists **224 files**, with **86 native candidates**. All 86 remain unrun pending GO; the private manifest enumerates each file. New written cases comprise five synthetic cases (including the 0.3.8 default recipe) and two native composition cases. These are source counts, not collected or passed test results.
