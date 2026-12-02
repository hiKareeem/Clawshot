# Round 25 — static hints (cs25e)

Branch `r25/hints`, base `0203456e40af39dbce0b59cefd177145ce978a0d`.
**Census only; implementation awaits Claude's giver selection.** No game launched, no product edits, no gates or seeds generated.

## Scope and evidence

Read the project contribution/rules/architecture/orchestration/world-format/decisions and round 25 index/overview, round 23 overview and round 24 overview/PR43 adoption. No earlier hints-specific round 23/24 track file exists in this worktree's round-file listing. Round 20's `r20-hints.md` supplies the existing altar trace and played history, not new acceptance.

Before native tracing, read sloperinaGZ's `docs/FINDINGS.md` local copy `E:/OOTRemake/work/refs/sloperina-FINDINGS.md`, section 1, especially GameData, saved/reset metadata, save files and useful name patterns. GPL facts only; no implementation copied. Used Clawshot's own version-aware EVFL, MSBT, SARC, BYML and dictionary readers. Python LSP unavailable (`lsp status`: only Markdown marksman configured).

Private research root: `E:/OOTRemake/work/r25-hints/`. Raw native messages/decoded objects remain there, never in this document. No live-playthrough placements read or disclosed.

All-16 below means these exact archives: `CNzh`, `EUde`, `EUen`, `EUes`, `EUfr`, `EUit`, `EUnl`, `EUpl`, `EUru`, `JPja`, `KRko`, `TWzh`, `USen`, `USes`, `USfr`, `USpt`, each at `Mals/<language>.Product.110.sarc.zs`. English generated hints in every archive follows existing D26; native dialogue otherwise retains its language.

## Existing writers: do not duplicate

- Skulltula House: `patch/gifts.py` reward previews, `Npc_SkullDad`, plus the freed sons' reward lines already corrected in round 20. Excluded. The census description that father lines name no reward describes native data, not generated output.
- Adult Sheik: `patch/text.py:sheik_hint_changes` already writes `EventFlowMsg/Npc_Hylia_Sheik_Adult.msbt:Talk_01,Talk_03` in every present language. Production selects sorted Hookshot/Progressive Hookshot sources (`patch/__init__.py:330–335`). No new writer proposed. Native `Talk` checks `IsGet.Item_Hookshot` at Event5; the pre-tool repeat selector Event20 can choose the two edited lines or unedited Talk_02. These are possible repeat hints, not every-talk guarantees. The placed actor is in `Market_Adult_Static`, Hash `2669233513522124871`; its schedule has a Forest-completed conditional and native `GoneSheik_And_Meet` still controls departure. No behavior change proposed.
- Ganondorf: existing `static_hint_changes` writes the Light Arrow area or truthful starting-item notice in all languages, bounded to two 35-character subtitle rows without pagination; excluded.

### Temple of Time altar: actual readable surface confirmed

The round 6 `Dm_TimeTemple_0020` lead is the Master Sword reveal, **not** the readable altar. Actual chain:

1. `Obj_TimeTemple_SpiritStoneBase_A_01`, placement Name `TempleOfTime_000`, both `Banc/Market/Market_{Child,Adult}_Static.bcett.byml.zs`; hashes `15955260055312345707` child and `433111495078071306` adult. No placement Presence flag. Dynamic `IsUseEventNameInstanceParam=true`, `EventNameFromInstanceParam=Check_SpiritStoneBase`.
2. `RSDB/EventSetting.Product.111.rstbl.byml.zs:Check_SpiritStoneBase` selects `DoorOfTime:Check_SpiritStoneBase`.
3. `DoorOfTime/Event172` calls `SignboardWood:CommonFloorSignCamera`; Event9 tests `DoorOfTime_IsAfter_Step04_Exp`, Event19 checks `Market_Child_TimeTempleDoor_Opened`, Event41 checks the first Navi-comment history. Both Event35 and Event36 show **the same** `EventFlowMsg/SignboardWood.msbt:TempleOfTime_000`. One path adds Navi's first-read remark, then saves its existing flag. The altar itself is readable repeatedly; no one-shot hint gate.
4. Native USen envelope: 3 rows, maximum 48 characters; no leading tags. Existing `_altar_line` uses atomic rows, at most 2/page, maximum 48. All 16 archives carry this label.

Current `static_hint_changes` (`text.py:478–525`) already lists **all nine placed dungeon rewards by region**, followed by the configured Door of Time and Rainbow Bridge conditions, whenever `dungeon_rewards` is on **or** `bridge != vanilla`. It covers closed/song_only/open Door wording, and vanilla/stones/medallions/rewards/tokens bridge modes, including zero. This is not missing altar support; no replacement writer proposed.

**Real conditional gap for Claude to select or leave:** with `dungeon_rewards=false`, `bridge=vanilla`, and `door_of_time=song_only` or `open`, the altar writer does not run. In particular open Door retains native song-required wording. An additive writer could cover only these otherwise-unhandled configurations; the existing writer must remain unchanged. This does not justify rewriting the altar for already-covered settings. The hint is reachable as either age whenever the Temple can be entered; it does not require song ownership just to read it.

Existing oracle `tests/test_static_hints_dump.py:test_altar_and_ganondorf_name_regions_not_checks_or_junk_in_every_language` asserts reward/condition output and restores just the edited labels, then compares the whole parsed MSBT and archive. This is existing coverage, not a test run this round.

## Dampé diary: feasible, needs two pages corrected

Native `Diary_Hylia_Dampe_Adult:Talk` is registered by the actor's default `AIScheduleParam`; no conditional schedule. Actor Hash `14183460808538011978` in `Banc/Graveyard/Graveyard_Adult_Dynamic.bcett.byml.zs`, no placement Presence or Dynamic gate. Adult era; the talk flow has no Forest-completion, race-completion, Hookshot-ownership or time-of-day check. Adult hut door Hash `9857402180820067604` has no instance restriction, unlike child door `11317197928420415449`, whose `CheckEventName` and indoor check both name `Npc_Hylia_Dampe_001_Child_CheckRestrictedDoor`. Physical hut access stays native (`diary_hut_doors.json`); no child diary edit proposed.

Exact reading chain: Event0 `InitTalk_Book` → Event9 checks `Diary_Hylia_Dampe_Child_Read`, then first/repeat Navi prompt (Event18/Event17/Event22); accepting its 2-choice prompt enters Event12. Depending on `GraveYard_DiggingHoleTour_Played`, Event1/Talk_01 or Event13/Talk_04 is first. Continue at Event2 → **Event14/Talk_02** → continue at Event5 → **Event27/Talk_03**. Both retain native choices; Talk_03 ends with the native single close choice and Event30's existing `NaviHelp_SageOfForest_Step02_2` write. Reading history changes the introduction only; the pages can be reread.

`HINT_GIVERS` currently lists only Talk_03. **Talk_02 also describes the native stretching treasure being taken into the grave**; editing Talk_03 alone leaves a contradictory vanilla tool clue. Proposed minimum: replace Talk_02 and Talk_03 with seed-derived Hookshot-family area information and truthful grave advice, preserving native flow/choices/state. Do not promise one particular progressive copy is always the first tier; identify the family/copy area, and handle starting inventory explicitly. No race/tool grant or gate edits.

Both labels exist in all 16 archives. Talk_02: 6 pages, at most 3 rows/page; USen maximum 53 columns. Talk_03: 5 pages, at most 3 rows/page across languages; USen maximum 48 columns, including one native 125% emphasis span. Proposed English D26 output: conservative **40 columns × 2 rows/page**, ordinary inherited opening style only, no enlarged native inline emphasis or dangling Japanese ruby. MSBT has no pixel-limit metadata: these are observed envelopes, not a measured renderer limit. Play acceptance remains required.

Private trace: `diary_altar_Diary_Hylia_Dampe_{Adult,Child}.txt`, `diary_altar_envelopes.json`, `diary_altar_placements.json`, `diary_altar_schedule_report.txt`. Every target label found in all 16 languages, zero missing files/labels in the read-only census.

## Public-doc equivalents (not remake access evidence)

- [OoTR Readme — Misc. Hints](https://wiki.ootrandomizer.com/index.php?title=Readme): adult diary reveals an area containing one Hookshot; altar reveals dungeon rewards/bridge/boss-key conditions; frogs log text previews the final ocarina-game reward; warp Yes/No text reveals the actual destination when warp destinations are shuffled. House/Ganondorf also documented, already excluded here.
- [OoTR Hints](https://wiki.ootrandomizer.com/index.php?title=Hints): song-location/item-area hint categories are possible analogues, not evidence of a dedicated Malon or Saria static hint.
- [SoH public changelog](https://www.shipofharkinian.com/changelog), Additional hint options: diary Hookshot, House token rewards, revealed/hidden shuffled warp destination, altar and Ganondorf toggles; later Warp Song Hints fix. This source establishes those features only, not the remake's native triggers. No OoTR/SoH code opened.

## Saria: technically feasible remote slot, product choice required

Native in-person Saria is a poor preview giver. `Npc_Kokiri_Saria_Child_SacredForestMeadow`, Hash `17308300580803265256` in `SacredForestMeadow_Child_Static`, has no placement Presence flag, but its schedule registers ordinary Talk only after `HavePlayedEvent.Dm_MelodyGet_Saria`: her own reward is already received. First talk: Talk_004 and the Talk_007 choice tree; repeat selector alternates Talk_024/025, then Talk_026/027 after `SariaAboutSacredForestMeadow_Child`. After Forest completion, Talk_028/029 plus Talk_030 is a once-per-stage exchange. These labels exist in all 16 archives, at most 3 rows/page and 52 columns. The Kokiri Forest actor is excluded because `patch/saria_farewell.py` replaces its schedule; no farewell files may change.

The repeatable remote surface is **`EventFlowMsg/Dm_SY_Ocarina.msbt:Talk_10`**. `Dm_SY_Ocarina:PlayOcarinaFree` Event14 melody case2 → Event100 → `Dm_SY_Ocarina_SariaSong:SariaSong`. Its Event0 child / Event46 adult shows the same opener on every successful call, not a once-only story hint. The user must have a usable ocarina and Saria's Song; native normal-song recognition/age permissions remain. The call is not taken when the NPC's requested song consumes the performance. `EventQueryPlayerIsAbleWarp=false` selects refusal branches instead; child after `SageOfForest_IsCompleted_Exp` gets the unavailable-Saria branch.

After Talk_10, native story/place/time selection continues. Child story labels: Talk_14/15/16/18/19/30/20/21/110; adult: Talk_26/25/22/24. Place selection uses `EventTalkSariaSongPlace` for Talk_31–92; time uses Talk_93/95/97/99/101. Saved story-step/read state controls new-stage topics; the saved reset9 topic flags' area-change reset interpretation is **[INFERENCE]**, not played evidence. A single story-line replacement would not guarantee a repeatable hint.

Talk_10 exists in all 16 archives: one page, at most 2 rows, maximum 49 columns. An added separate **40-column × 2-row page** after the opener is technically text-only and leaves the conversation running. **What should Saria reveal?** Naming her own song-location reward is redundant once she has given it, and no dedicated Saria static hint is established by the public docs read. Recommendation: defer unless Claude chooses a specific useful seed-derived fact. This is a new Clawshot product design, not OoTR parity.

Private evidence: `saria_warp_census.txt`, `saria_warp_flows.txt`, `saria_warp_refs.txt`, `saria_warp_width.tsv`, `saria_warp_sched.txt`; all under the private root. Native text remains external.

## Warp-song destinations: already correct, no gap

`Dm_SY_Ocarina:PlayOcarinaFree` Event14 dispatches these six calls to `:OcarinaWarp`. All labels are in **`EventFlowMsg/Dm_SY_Ocarina.msbt`** and all 16 archives:

| Song | Caller | Label | Native destination / start position |
|---|---|---|---|
| Minuet | Event77, melody6 | Talk_02 | Sacred Forest Meadow / ForestMinuet |
| Bolero | Event15, melody7 | Talk_03 | Death Mountain Crater / FireBolero |
| Serenade | Event16, melody8 | Talk_04 | Lake Hylia (`HyruleField` Banc) / WaterSerenade |
| Requiem | Event17, melody9 | Talk_05 | Desert Colossus / SpiritRequiem |
| Nocturne | Event18, melody10 | Talk_06 | Graveyard / ShadowNocturne |
| Prelude | Event20, melody11 | Talk_07 | Temple of Time (`Market` Banc) / LightPrelude |

`:OcarinaWarp` Event132 requires `Player_Event.EventQueryPlayerIsAbleWarp`; Event7's native SystemTextNPC talk asks the two-choice confirmation. On acceptance, Event33 chooses the child/adult Banc and reserves the named start position. Each message's destination is already a fixed, correct, localized string matching the fixed flow arguments, not an unresolved run-time field. Repeat: every permitted warp performance, both ages. A child Prelude story-return branch (after `Dm_DesertColossus_0030`, before `Dm_TimeTemple_0086/0087`) keeps the same initial confirmation. The six calls are the only callers; `WarpEvent` is Farore's Wind, not these songs.

Native envelope: one page, at most 2 rows; maximum 49 columns across languages, USen at most 34, CJK at most 29. European grammar/Japanese ruby tags remain native. No warp/destination shuffle is supported, so there is **no seed-dependent destination mismatch to repair**. Recommendation: no text change. An unrelated item hint on every warp would be new product scope, not destination parity.

## Malon: feasible song-check preview, not a documented dedicated OoTR hint

Recommended member **`EventFlowMsg/Npc_Hylia_Malon_Child.msbt`**, labels **Talk_12, Talk_04, Talk_05, Talk_06**. All four exist in all 16 archives. This is a Clawshot source-reward preview analogous to public-doc song-location hints; the public Misc. Hints list does not establish a dedicated Malon feature.

Child ranch placement: `Banc/HyruleField/HyruleField_Child_Static.bcett.byml.zs`, Hash `16230097737274633186`, Presence `Goto_HyruleCastle_IsAfter_Step03_02_Exp` (after Talon returns). `Component/AIScheduleParam/Npc_Hylia_Malon_Child` conditional C0 selects `Npc_Hylia_Malon_Child_C0_T` → `Npc_Hylia_Malon_Child:AfterTaronIsBack_Talk`. Schedule sings from 06:00, sleeps from 20:00. Song lesson additionally needs a usable ocarina. Castle/Market placements serve earlier quest phases, not the ranch lesson; adult Malon (Hash `14412290844336489598`) has many general/random/menu lines and no corresponding song-preview slot.

Ranch daytime path: Event66's singing branch → first Epona introduction → Event74 checks `HavePlayedEvent.Dm_MelodyGet_Epona`; Event79 checks `IsNpc_Hylia_Malon_Child_Talk_02_Played`; before the lesson and first invitation, **Event56 shows Talk_12**. Event71 saves that invitation's history; Event72 clears `Forbid_MelodyGet_Epona` (default true). The actor's ReplaceEventParam only admits `Get_EponaSong` while Forbid is false; its grant chain is `SubEvent_GetEponaSong:GetEponaSong_MelodyGet_Epona` → `Dm_MelodyGet_Epona/Event11`. The lesson resets Forbid at Event81.

Thus the invitation is a before-grant surface, but only once per save. Before the lesson, recent talk shows **Talk_06**; otherwise the native nonduplicating random selector shows **Talk_04 or Talk_05**. For a repeatable preview, edit all four. After the lesson, Talk_08/03/10 or Talk_38 contains no item-specific claim and stays untouched. Keep the invitation's ocarina/play-along instruction; a reward-only replacement would hide the actionable cue. No other Malon pre-lesson line names Epona's Song, so a Talk_12-only version is possible but not rereadable. The quest-log `ChallengeMsg/Info_Get_Epona:AfterGetEponaSong` still describes the native lesson; outside this static-dialogue scope, not silently fixed.

Observed envelopes (all-language maxima): Talk_12 = 1 page, 2 rows, Latin43/CJK36 columns; Talk_04 = 2 pages, 2 rows, Latin44/CJK36; Talk_05 = 1 page, 2 rows, Latin49/CJK36; Talk_06 = 2 pages, 3 rows, Latin54/CJK39. Default NPC talk, no choices or window override. Proposed generated text **40 × 2**, inherited leading voice/animation tags, highlighted item name. Malon's file has no `event_marks` entry or competing writer.

Evidence limits: singing/sleep action case interpretation and precedence when several conditional schedules match remain **[INFERENCE]**; native Forbid/first-invitation writes and message references are dump facts, not a played hint. The nondefault `IsMalonAppear_And_NearLonLon` schedule has no event entry, so reachability is not advertised as every possible story/schedule state.

## Frogs: feasible pre-first-win preview; existing PR43 wording stays

Member **`EventFlowMsg/MiniGame_FrogTenors.msbt`**, recommended minimum **Talk_23**. All target labels below exist in all 16 archives. This matches [OoTR Readme's Frogs Ocarina Game hint](https://wiki.ootrandomizer.com/index.php?title=Readme): preview the final minigame reward, not where a random unrelated item lies.

Child-only `Banc/ZoraRiver/ZoraRiver_Child_Static.bcett.byml.zs`; blue frog Hash `15999323896026353246`, no Presence. Other frogs depend on their song flags. The final game requires the six native song performances; only its text changes.

`MiniGame_FrogTenors:FrogMiniGame_Insectrepellent` Event252 checks first-clear count. Before the first win, **both native introduction paths show Talk_23**, Event145/Event27, before the native three-way or abbreviated offer. The reward source is **`ZR Frogs Ocarina Game`, Event161**. A win sets `MiniGame_FrogTenors_InsectRepellent` at Event151 and increments the clear count at Event251; future payouts/wording are separate native repeat paths. Talk_23 repeats until the first win; no save or offer changes needed.

An earlier preview could also use **Talk_11, Talk_12, Talk_13, Talk_14** from `Animal_Frog_Blue:Talk`, registration `Animal_Frog_Blue_D_T`: zero songs →11; some →13 on the same visit as the last song, otherwise12; all six before first game win →14; completed game →15 (leave15 unchanged). Whether the blue frog's talk affordance is actually available at that point is **[INFERENCE]**, not played, so the guaranteed native game-offer Talk_23 is the safer minimum. A remote/local normal ocarina performance must still satisfy native recognition.

**Already covered, do not duplicate:** PR43 `event_lines` replaces the native heart-prize noun in **Talk_19** for `ZR Frogs Ocarina Game`, with all-16 fingerprints/marks. It also rewrites **Talk_29, Talk_31, Talk_39, Talk_41, Talk_42** for the separate blue-rupee/repeat grants. These six labels are **off limits** to the new writer: production applies static hints before `event_lines`, whose native fingerprint check would reject an overlapping edit. The existing Talk_19 explanation is not guaranteed before the first attempt; Talk_23 supplies that real preview gap without replacing it.

Observed envelopes: Talk_23 = 1 page, 3 rows, Latin51/CJK34 columns; Talk_11 = 1 page, 3 rows, Latin54/CJK32; Talk_12 = 1 page, 2 rows, Latin49/CJK31; Talk_13 = 1 page, 3 rows, Latin50/CJK36; Talk_14 = 1 page, 2 rows, Latin46/CJK27. Plain NPC talk, leading voice tag, no style override. Proposed output **40 × 2**, inherited leading tag and closed item highlight.

Private Malon/frogs source: `malon_frogs_trace.py`, `malon_frogs_census.json` (version resolution, placements, schedule and registration identifiers, paths, widths, all-language label existence); all readers completed without a decode error. Raw text/caches stay outside the repository.

## Test/resource impact and approval boundary

No native inverse test currently targets either diary label or Saria's remote opener. Existing Sheik inverse is `tests/test_sheik_text_dump.py`; existing altar inverse is `tests/test_static_hints_dump.py`. Each selected new message file needs assertions of the actual seed-derived change, restoration of **each edited label**, then whole-MSBT/whole-archive comparison. No test may merely confirm an archive still parses.

`pack/resources.toml:29` already includes `Mals/*.Product.110.sarc.zs`, and these archives are already production outputs. New labels edited inside those archives add no loose resource. Do not add native research-only schedule/actor inputs to production; if implementation reads a new resource, declare it and run the pack oracle. The whole pack matrix belongs to the ordered full gate, not the prefreeze focus.

New frog coverage must also compose static text with `event_lines` for moved final-game and both repeat grants: the six marked labels must equal event-lines-only output; new preview labels must equal static-only output; every unrelated message must remain native. Existing `tests/test_event_lines_dump.py` covers the registered writer alone, not this composition.

## Census decision table — awaiting Claude's pick

| Giver | Feasibility / minimum new surface | Recommendation |
|---|---|---|
| Dampé's adult diary | Talk_02 **and** Talk_03, repeat reading; seed Hookshot-family area, truthful starting-inventory handling | Pick |
| Child ranch Malon | Talk_12 once before lesson; Talk_04/05/06 for repeats; preview Song from Malon reward while keeping play-along cue | Pick four labels if a repeat preview is wanted |
| Frogs | Talk_23 before every first-win attempt; optional earlier Talk_11–14; preview final Ocarina Game reward | Pick Talk_23 minimum; keep PR43 labels untouched |
| Saria | Remote Talk_10 on every successful call; local meadow talk only after own reward | Defer: needs a useful fact selected, not redundant own-reward preview |
| Six warp destinations | Native Talk_02–07 already name actual fixed destinations in every language | No gap; no change |
| Temple altar | Existing reward/Door/bridge writer complete when enabled; only standalone nondefault Door misses it | Consider only door-only gap; no duplicate writer |
| Adult Sheik / House / Ganondorf | Existing generated writers | Excluded / leave unchanged |

**Product question for Claude: which rows/labels should ship, and should the Malon/frog source previews name junk rewards as the existing House/sale previews do, or remain native for non-worthwhile rewards (D29)?** No new setting proposed; if one is requested it must default off/retain current behavior and work or refuse clearly for every offered value. Any approved diary clue must describe a copy/family, not promise a deterministic concrete progressive tier.

The reading packet is **planned, not staged**: one private seed, private copies of natural adult/child checkpoints near picked givers, candidate required/control optional, one row totalling at most 10 minutes on **Longshot 3.2.0**. Read inventory/story flags from the actual private copies first; keep any needed ocarina/songs in the prerequisites, never assume them from a filename. Two original backup collections were located but not copied or changed. This agent may dry-run launchers but never boot the game. Claude boot-checks before Kareem reads the lines. No grant/collection or whole playthrough is being requested.

### Census verification / status

- Read-only dictionary/flow/message/placement/schedule probes completed; the documented target labels exist across all 16 native archives, no missing-label or decode-error result. Native envelopes measured from parsed messages, not renderer pixels.
- Checked current writers and existing inverse-test coverage by source inspection; **no pytest, Ruff, full gates, sweep or seed generation run**, because this is still the required research/selection phase.
- No product source, resource list, settings, world logic, placements, flows, saved state, grants, windows, Saria farewell or existing writer changed.
- Not READY/FROZEN. **Waiting for Claude's giver/content pick before coding or staging.**

## Claude's provisional selection and implementation

Claude's reversible call (relayed in this conversation, 2026-11-30; Kareem may overturn): **YES** diary Talk_02/03; **YES** child ranch Malon Talk_12/04/05/06, retaining the ocarina/play-along cue; **YES** frog Talk_23; **YES** standalone song_only/open Door altar gap. **NO** Saria Talk_10 this round: later seed-fact design idea only. Warp confirmations and existing static writers stay unchanged.

Junk convention, exactly as main: **D29 filters location hints; source-bound reward previews name even junk, like the Skulltula House.** Malon/frog previews run only when their own source is shuffled, matching the House convention; no setting added.

Added `patch/text.py: giver_hint_changes`, with one additive production call after the existing static writer in `patch/__init__.py` (cross-file touch posted first). Diary selects one sorted Hookshot/Longshot/family source and names its region, never a promised concrete progressive tier; starting tools receive a truthful starting notice, slices with no tool receive no false grave claim. Malon retains the play-along instruction in all four pre-lesson labels. Frogs edit only Talk_23. The additive altar branch runs only where the old altar writer does not: rewards off, vanilla bridge, nondefault Door. All-16 English output, missing file/label refuses. New NPC pages validate 40 columns × 2 rows; new altar pages retain atomic native-envelope rows. Japanese leading ruby for replaced words is removed in this new writer only; voice/style remains.

`HINT_GIVERS` now includes both diary pages, Malon, frogs and the actual DoorOfTime altar flow with evidence comments. Existing census consumers were inspected before this exported tuple changed. `docs/settings.md` has additive built/not-played help. No old writer, PR43 marked line, flow, window, grant, save flag, item pool, logic or placement change.

### Focused verification

- First focus (-n2, CLAWSHOT_WORKERS=1, canonical OOT_ROMFS, OOT_NUP/OOT_DUMP unset): **32 passed** (27 existing hint/census/Sheik/static/event-lines cases plus 5 new cases); 12 new cases stopped before behavior on a fixture typo. Printed Settings fields/default logic: free_time_travel is a logic override, not a Settings constructor field. Corrected fixtures to `logic={free_time_travel: true}`.
- Cause-directed new-file run: **13 passed**, 4 native parameter cases exposed retained Japanese ruby on the new altar text. Printed exact native/changed label and tags: only `JPja`, `SignboardWood:TempleOfTime_000`, native initial ruby for its old title; `_altar_line` would copy it to every page. Added new-writer-only leading-tag filtering, without modifying `_altar_line` or the existing altar writer.
- Targeted four-case rerun: **4 passed / 9.80s**, testing both Door modes × major/junk previews in all 16 archives. Every edited label is asserted, restored to native, then the entire MSBT and SARC must be byte-identical. PR43 final-game/repeat composition and existing-altar non-overwrite cases passed in the preceding 13.
- Ruff scoped format check and lint: **PASS** after applying the formatter's printed three exact line-collapse suggestions through the edit tool.
- No full gate, sweep or runtime boot. No fill/destination/location/logic changes, so the placement sweep rule does not bind. Pack resource patterns already contain all Mals archives; no new input resource declared or needed.

### Reading-row preparation

Read 89 baseline checkpoint files (Bender's walk library plus original main backup collections), zero decode errors; no original changed. No natural child baseline in that set both owns all six frog songs and leaves the final frog game unfinished. A natural adult walk save does own all six with the frog game unstarted; plan to return to child **naturally at the pedestal**, not Debug age change. Malon's separate natural child ranch save has the invitation/lesson unfinished and Fairy Ocarina active. Exact inventory, stock, era and frog flags remain in private `reading_save_scan.json`; inventory preparation and time are included in the forthcoming row. Bender's library discloses an inherited debug Bow/quiver repair, irrelevant to this read-only route; no new save edit is proposed.

Packet staging/paired-main build, actual private-save readback, dry-run, commit head and FROZEN remain pending. These implementation results supersede the historical census-wait status above; this is **built, not played**.

## Staged receipt — READY (play-held), candidate boot PASS, ordered gate pending

Rebased onto current local main **`14fe56dcdb315d74920c376a1d2b917f52152ae6`** before final preparation; the incoming shops/entrances merges are docs-only. Rebased product head **`374cfcd8cb8d5acbf4aaa72b186676c0e7545de7`** replaces pre-rebase `aeb5b2540a`; source behavior unchanged by that rebase.

**Rebased focused run: 44 PASS / 38.83s**, `-n 2`, `CLAWSHOT_WORKERS=1`, canonical `OOT_ROMFS`; `OOT_NUP` and `OOT_DUMP` unset. Exact set: `test_giver_hints.py`, `test_giver_hints_dump.py`, `test_hints.py`, `test_hints_dump.py`, `test_hints_lines.py`, `test_sheik_text.py`, `test_sheik_text_dump.py`, `test_static_hints_dump.py`, `test_event_lines_dump.py`. This includes all 17 new cases together on the corrected writer, not just the earlier isolated reruns. No player process was printed by the pre-stage CIM probe.

Required working-set resolution on the declared read-only `work/rounds/r24/pr43-layered-bfb8596b`: **1306 indexed, 1304 required, 0 missing** (`work/r25-hints/fixture-resolution.json`). No resource-list addition; the gate's full pack matrix remains pending with the whole dump tier.

### HINT-01 — one reading row, two manual candidate launches, at most 10 minutes

Private packet: **`E:/OOTRemake/work/r25-hints/ingame/PLAY.md`**. Candidate required; control ships but no control reading is requested. Longshot **3.2.0** pinned, `HOS_FS_OVERLAY` cleared, exactly one generated mod per arm. No launchers contain `hookshot.exe`. No game boot by cs25e; Claude boot-checks separate scratch copies before Kareem runs the human arms.

| Part | Candidate launcher under private `ingame/` | Budget | Natural starting state / used items |
|---|---|---|---|
| A: Malon | `Read - MALON-candidate.bat` | 2 minutes | Bender's child ranch walk checkpoint; Fairy Ocarina stock1/active, first invitation and lesson unplayed. Read first/repeat cue, do not perform the lesson. |
| B: altar, diary, frogs | `Read - ADULT-candidate.bat` | 8 minutes | Bender's post-Water Lake walk checkpoint; adult, Forest awakening played, Shadow/Spirit not played. Master Sword, active Time Ocarina stock1, all six frog songs owned. Read altar/diary via Teleport; return to child naturally at the pedestal; play the six already-owned songs at the frog log, read and decline its first fly-game offer. |

The checklist budgets the six-song setup, two boots and dialogue; it stops at 10 minutes rather than silently extending. All six frog song flags and first-game win are initially false; count0. `FlogMinigame_Check` Event43/58/59/60/61/62 really checks **six** song flags, Storms included, before Event63 sets SongClear. No Debug age change, item hunting, combat, map/minimap inspection, race or fly-game win requested. Every distinct new sentence is read; identical Malon random-binding variants are statically covered, not falsely claimed individually played.

Human and bootcheck profiles: **8 copies from 2 natural progress payloads**, reopened at their actual destination paths. **0 new save edits**; all progress hashes equal their original baselines, originals unchanged. Source options copied from a read-only original backup; Bender's inherited adult Bow/quiver repair is disclosed and unused. Exact inventory/story/active-ocarina readbacks and provenance are private `reading-profiles.json`. Main controls use the identical baselines and recipe, optional for diagnosis only.

### Ordinary private seed / written-output proof

Private seed **25050001**, Chest+Gift, songs on song spots, standalone open Door, free-time-travel logic override, dungeon rewards off, vanilla bridge. Candidate from product head `374cfcd8`; control from immutable main export `14fe56dc`. Both ordinary production fills passed their normal generation oracle; no pins, pool modification, fabricated seed or placement adapter.

- **1332 checks, 26 spheres, 199 written resources per arm**; placement and sphere digests identical. Only counts/digests, never this seed's item placements, are recorded in the public round file.
- Delta: **16 Mals archives + the resource-size table**; exactly **128 message-label edits** (8 per language). Every changed message was restored to the control value for byte-identical whole-MSBT/archive inverse proof. All other written resources are byte-identical, including flows and scene/farewell output.
- Actual written English readback: new NPC lines at most **38 columns / 2 rows**, door-only altar at most **34 columns / 2 rows**, two cumulative condition pages. Full private expectations are in the checklist/build receipt; no runtime legibility is inferred.
- **8/8 real `cmd.exe` launcher dry-runs PASS** (four human and four bootcheck modes); every dry-run leaves progress bytes unchanged. Pinned executable/profile/mod-root arguments observed. **0 game launches.**

Machine receipt: `E:/OOTRemake/work/r25-hints/READING-READY.json`; arm builds `reading-{candidate,main}-build.json`; source/build/proof scripts and logs remain beside them for reproduction. No receipt or log is in a game folder.

This receipt-only child changes no tested product line or staged mod. **READY (play-held)**: reading staged/dry-run, not played. Claude's candidate boot result below does not establish in-game reading. **FROZEN head is posted on cs-r25 after committing this receipt; no gate lock taken.** Await Claude's GO and gate-order line; run no full gate or sweep before explicit ordered acquisition. No merge/push/version bump.

### Claude boot receipt and freeze direction

Claude reported **candidate boot-check PASS** on Longshot 3.2.0, headless with a tagged scratch user: crash0, fatal0, save mounted, 1 mod, **243 RomFS entries**. Receipt **`E:/OOTRemake/work/rounds/r25/bootcheck-hints.txt`** also contains the runtime's actual `Mals/USen.Product.110.sarc.zs <- ...hints-reading-candidate...` load line. This is Claude's boot evidence, not cs25e launching a game, and not Kareem reading any hint. No control boot result reported.

Claude put **HINT-01 on Kareem's page** and directed immediate freeze. Gate follows cs24d's once that reading result is in; Claude may choose a reduced text-only gate. **Wait for Claude's GO; do not choose a reduced scope or acquire from lock disappearance.** Gate-order file still had placeholder lines2–4 at receipt time. Packet files/profile payloads and product source remain unchanged.

## Main 0.3.1 integration — target 0.3.2, re-FROZEN

On Claude's MAIN MOVED direction, merged current local main **`be731122b0dae1cd4c3057fb0426a0b2d7b4aa28`** with **`--no-ff`**, merge head **`6e236881b9d115a19d7ddc9d2e83b31be88a3dc6`**. Clean automatic merge, including `docs/settings.md` and `patch/__init__.py`; no conflict resolutions or extra product edits. This incorporates the published **0.3.1 / v0.3.1**, r24's 109-source Rupee work and the other intervening main changes. This track now targets **0.3.2**; no independent version bump.

**Same nine-file focused set: 44 PASS / 26.67s** on that merge head, `-n 2`, `CLAWSHOT_WORKERS=1`, canonical `OOT_ROMFS=E:/Games/Hookshot/romfs`; `OOT_NUP` and `OOT_DUMP` unset. Pre-run player-process probe printed no non-bootcheck Longshot/Hookshot. Private output: **`E:/OOTRemake/work/r25-hints/focused-merge-be731122.log`**. This was the permitted focused run outside the lock, not the full gate.

Receipt-only child is posted as the updated FROZEN head on cs-r25. **Gate line3, behind cs25c**: **paired350 vs current main + one full gate on the frozen head**, only after Kareem's HINT-01 passes and Claude says **GO** (or explicitly posts CHANGE). No lock acquired; no paired sweep or full gate started. The earlier possible reduced-gate wording is superseded by this assigned scope.

**HINT-01 packet unchanged**, still built from `374cfcd8` vs `14fe56dc`; its dry-runs and Claude's boot receipt apply to that packet. No new reading result reported. Its earlier placement/sphere identity and 1304-input resolution are not presented as fresh proof for the merged baseline; the assigned comparison/full gate remain pending.

## Audit-main integration — re-FROZEN, one constrained focus only

Read Claude's **17:44 cs-r25** MAIN MOVED post and merged main **`fdf0307995685a53e2b42316bf244594204c5376`** with **`--no-ff`** at the frozen point: clean merge head **`78b158bb6f8671f7c15adc40f3364284f6b6a8db`**, no conflict resolutions or additional product changes. Still targets **0.3.2**.

Grep over the complete `tests/` tree (including fixture references) covered Dodongo/DC routes and checks, Din's Fire/actor spellings, Shadow Temple/Invisible Blades, Phantom Ganon/Forest Temple/blue warp, SFM/Sacred Forest Meadow and Kokiri Forest. **355 matching lines** retained in private `audit-main-test-references.log`; the nine-file hint focus has only two hits: diary's seed-region text assertion (`test_giver_hints_dump.py:86`, Kokiri Forest) and existing fairy prerequisite wording (`test_static_hints_dump.py:202`, Din's Fire). Neither asserts the withdrawn routes or broadened non-Chest receipt; no fixture edits.

Ran **one** unchanged nine-file focused set on that merge: **44 PASS / 29.92s**, `-n 2`, `CLAWSHOT_WORKERS=1`, canonical `OOT_ROMFS`, `OOT_NUP/OOT_DUMP` unset. Windowless subprocess launch and actual pytest-process state observed: **priority `0x4000` (BelowNormal), console window `None`**. Output: **`E:/OOTRemake/work/r25-hints/focused-merge-fdf03079.log`**. No rerun or additional QA stage.

Receipt-only child is the new FROZEN head posted on cs-r25. **Future paired350 baseline is `fdf03079`, not pre-audit main**: Claude reports audit placements moved in 294/300 seeds. No comparison result is inferred from the focused tests. **All staged HINT-01 packet files and original build-head labels remain unchanged** (`374cfcd8` candidate / `14fe56dc` control); no rebuild or relabel. Still no human reading result reported, no lock, generation batch, sweep, boot or full gate. Hold for Kareem's HINT-01 PASS and Claude's GO.

## HINT-01 load diagnosis — Gift-off harness correction

Claude's product CLI matrix isolates **Gift setup plus particular saved state**: pure Chest-only builds on main `fdf03079` and the batch head load MALON (Q0/Q1/Q4); Chest+Gift hangs MALON/ADULT (Q5/Q5A), while the same Gift output loads S-row. J1–J5 all failed MALON. S under G can also reload adult Hyrule Field after teleport/age travel; map identity and the earlier Door/free-travel theory are not the cause established by this evidence.

**My private builder was not CLI-equivalent.** `work/r25-hints/loading-diagnosis/build_arm.py` unconditionally called `gifts.seed_setup(...)` and passed `extra_steps=(step,)`, whereas product `__main__.py:290–294` guards both with Gift/GIFT_TYPES activation. B/G/I/J1–J5 therefore retained Gift setup despite their Chest-only settings strings. They are not valid Gift-off or exact Defaults controls. The prior inference that B ruled Gift out is withdrawn. The helper and historical reports now carry the correction; existing mod bytes, requested-setting records, seeds and build-head labels are untouched. No product CLI defect or fix is implied.

Correction/provenance: private `loading-diagnosis/builder-note.md`. These facts are Claude's measured results, not replayed checks. No tests, generation, agent game boot, saved-state edit or runtime change in this correction.

## Gift saved-schema investigation — static byte result

On Claude's GO, compared every Gift-added/changed schema hash and all 20 `patch_initial_values` targets against the six named immutable baselines. There are **five unique progress payloads**: the proposed owner-adult baseline is the original POE backup itself. Read raw section markers and every entry pair, preserving duplicates rather than trusting the reader's dictionary alone.

**No conflicting entry found.** All five share the native table layout: 33 sections, 11926 entries in identical key/type order, table end95704; no duplicate or cross-type hash and no missing/extra native saved entries. Every one of 306 pointed payloads per file fits its type/count/schema bounds. Gift adds only appended saved Bools: two in the contaminated Chest-only helper output, nine in CLI Chest+Gift; no retyping or unsaved-to-saved change. Every added Gift flag is absent in every save, not stored false. All20 initialization targets are present at identical offsets with identical values. No single equal-valued entry or Bool64 key uniquely separates both failed saves from all successful baselines.

This kills the proposed unique wrong-type/size/array/duplicate saved-entry collision, **not every possible state-dependent loader defect**. The next static suspect is the nine Gift-step EventFlow overrides plus message changes, interacting with saved state. Existing runs always co-vary these with the schema additions, so they do not isolate GameDataList from flows. No runtime fix is claimed.

**Continuation answer:** settings-sensitive continuation can stall for the actual observed saves (same MALON bytes load with CLI Chest-only, hang with Chest+Gift). Earlier-Clawshot origin alone is not the discriminator: S has the same walk origin/schema and loads. These imported-save cases neither establish every older-version save fails nor demonstrate a normal own-save/unchanged-seed reload failure. No blanket compatibility guarantee or debug-only exemption follows.

Private byte evidence and reproducible read-only script: `loading-diagnosis/gift-save-schema/REPORT.md`, `evidence.json`, `raw-table-*.tsv`, `gift_save_schema.py`. No tests, boots, generation, product changes or save edits. Merchant label correction: NPC044 is the carpet seller; NPC053 is Granny.

## HINT-01b restaged — owner backups, unchanged hinted mod

Claude authorized fresh-copy staging after loading the unchanged hinted candidate with Kareem's child Market backup (24s) and original adult Castle/POE backup (23s). Those are **source-pair** load results, not proof that the new launcher profiles have loaded. Exact new human/scratch profiles still await Claude's recheck before Kareem.

Private packet: `work/r25-hints/ingame/HINT-01b/PLAY.md` and `HINT-01b-READY.json`; launchers `Read - HINT-01b MALON-candidate.bat` and `Read - HINT-01b ADULT-candidate.bat`. Four fresh human/bootcheck profiles plus immutable baseline copies; each original account/option/caption/progress payload copied byte-for-byte, with source-before/source-after and destination readback hashes. Zero state edits. The existing `374cfcd8` hinted seed25050001 mod is referenced unchanged, not rebuilt or copied.

Save selectors use the actual captions/photographs, never slot numbers: child Hyrule Castle Town, Nov9 10:07, 5½/6 hearts; adult Inside Ganondorf's Castle, Nov16 13:22, 5/12 hearts. Child has not visited the ranch; native first entry clears the town-Malon state. Adult already played LACS/Prelude/first child return, holds all six frog songs and the Master Sword, and has no first frog win. No inventory/age cheats.

**4/4 actual launcher dry-runs PASS**, windowless BelowNormal, human and `bootcheck` branch for both launchers. Exact pinned executable/profile/single-mod paths printed; all 332 watched file entries unchanged, no runtime log created, no game boot. Evidence: private `HINT-01b/evidence/dry-runs.json`. Staged mod-tree digest unchanged before/after.

**Budget attribution corrected:** Claude's call for this now-spare HINT-01b was **A+B required, about12 minutes; frogs OPTIONAL**. No Kareem approval was relayed; cs25e's earlier “user approved the full14–22-minute route via form” sentence and01:15 post were incorrect and are withdrawn. Never treat a form answer as Kareem's approval unless Claude relays Kareem's words. HINT-01b stays staged/off his page; the primary original HINT-01 writable restage has its separate10-minute checklist. Debug Teleport/clock and owned Prelude remain legitimate travel aids; these are not timed-play results.

**Staged/dry-run, not played and not yet exact-profile load-checked.** Old failed walk-save launchers remain HOLD; their checklist now points to HINT-01b. No tests, generation, runtime/source fix, gate, sweep or agent boot. The two-job GO did not authorize the pending full gate: Kareem's reading PASS and Claude's separate ordered GO are still required.

## Root cause measured — read-only account replacement; original HINT-01 restored

Claude's controlled attribute loads supersede the Gift/save-value hypotheses above: **read-only `account.sav` × grown saved table**. Growing the table requests a 320-byte account rewrite; Longshot cannot replace a read-only account, leaves `<uid>/0.longshot-new` and `save-work/<uid>.journal`, and load never completes. Writable MALON with Q5 loads; writable ADULT with the unchanged hinted mod loads adult Field in25s. S-row with only account read-only hangs, while only slot files read-only loads. Receipts: private `loading-diagnosis/attr-test/results.json`, `bisect/log.txt`. This is Claude's measured diagnosis, not another agent boot.

**Provenance: inherited from the walk library, not an explicit protection step.** Source-library and baseline account/caption/progress files all have Windows attributes0x21; the original staging helper's `copy2`/`copytree` preserved R into playable copies. cs25e failed to clear inherited attributes. Future source protection is before/after hashes, never setting read-only; the historical staging helper now uses content-only copies.

The structural byte proof remains valid as **the saves are structurally fine**. Withdraw the saved-value, EventFlow/Mals and general old-Clawshot/different-settings product-compatibility diagnoses. No additional Gift costing, flag experiments, product fix or release claim. The actual discriminator here was filesystem writability, not the save bytes or a malformed schema.

**Original HINT-01 restaged, A2+B8 =10-minute budget:** `work/r25-hints/ingame/HINT-01-writable/PLAY.md`, `READY.json`, and `Read - MALON-candidate.bat` / `Read - ADULT-candidate.bat`. Four NEW human/bootcheck profiles reference the unchanged original candidate mod; every account/option/caption/progress byte equals the original baseline, and every copied file is writable. The actual launchers copy only into fresh profiles, run `attrib -r` recursively on the profile save folder after copying and on later launches, and refuse if clearing fails or account remains read-only.

**4/4 actual launcher copy-path/dry-runs PASS**, windowless BelowNormal. Each printed `Writable account confirmed` and the correct isolated profile/mod/executable; all copied files were checked writable, no content edits, no runtime log/journal/new replacement file created. Before/after hashes+attributes prove original sources, both baselines, all8 old profiles and candidate mod untouched. Old stuck profiles/launchers remain HOLD with evidence retained. HINT-01b remains staged **as a spare only, not on Kareem's page**; its longer budget is no longer the primary row.

**Staged, not exact-profile load-checked or read.** Claude must load-check the new profile bytes with the candidate before publication. No tests, generation or game boot by cs25e. Reading PASS and separate ordered GO still precede any full gate.

## Claude load PASS — reading pending, frogs optional

Claude reports **exact writable bootcheck-profile bytes + unchanged hinted candidate loaded** headless on Longshot3.2.0: Malon `HyruleField_Child`, child3/3 hearts, 24.6s; adult `HyruleField_Adult`, adult8/8 hearts, 22.3s. He checked every staged .sav writable and baseline-byte-identical, with no stuck `0.longshot-new`. Receipt: private `loading-diagnosis/hint01-writable-check/results.json`. This is Claude's runtime proof, not a repeated agent check.

The packet is now on Kareem's page per Claude. Primary PLAY matches his call: **A required2–3min; B required about7min (diary, Prelude, altar, pedestal); frogs OPTIONAL about5min more**, with allowance toward6 for native six-song preparation. If skipped, the frog line counts as **text-file checked only**, not read in game. The earlier “B8 including frogs” estimate is withdrawn. Load PASS does not establish any human hint-reading PASS.

Trace correction from Claude's `HOS_FS_TRACE=1`: the game rewrites account.sav at **every load**. Identical bytes give `Commit: 0 files` and continue even with read-only account; grown-table differing bytes give `Commit: 1 files ... result 0x2ee202`, followed by `journal replay pending` each second. The prior “native table does not request a write” explanation is incorrect; REPORT.md now records no-change versus differing commits.

**Documentation only; hold until Kareem's reading.** No tests, boots, source/mod/profile changes, generation, sweep or gate. HINT-01b remains spare/off his page; old stuck profiles remain HOLD.

## HINT-01 PLAYED PASS — 1 December 2026; combined gate handoff

Claude relayed Kareem's **HINT-01 reading PASS**, including the optional frogs actually read in game. He reported the Malon reward correct and repeating on another talk, the diary naming the seed's Hookshot-family area, a cleaner altar, the frog offer naming its actual reward, and everything looking good with no clipping. Private verbatim report/seed-specific values are retained only in `ingame/HINT-01-writable/PLAY.md` and `READY.json`; no private seed placements copied here. This is reading acceptance, not a reward-delivery or full-playthrough claim.

Kareem asked why Song of Storms was last: **no game requirement; the check counts all six flags in any order**. cs25e's ordering instruction was unnecessary and is removed. Frogs count as read in game, not merely text-file checked. No altar/reward writer change follows from Kareem's preference comment.

Frozen product receipt head remains **`d5f5440abf3242c068f9bb0a54a62d4042e8c551`** (tested product head `78b158bb`); later children are documentation only. The previously executed `git merge-tree --write-tree d5f5440abf3242c068f9bb0a54a62d4042e8c551 6d19b058c4fd8952d9c2b97f2344b52ce6047e8c` returned cleanly, no conflicts. No rebase/merge or staged candidate rebuild.

Changed-name/positional-step grep across `tests/`, the hint writer and hint census found only other tracks' `test_world_data.py`, `test_world_remake_adult_goron_city.py` and `test_songs_dump.py`; no owned hint test/fixture/guard hit for the five newly admitted checks, platform name or `extra_changes[-1]`. No own test change required; no tests run here.

**BATCH hints: READY yes** for Claude's combined night gate against main `6d19b058`; adds the selected diary, Malon, frog and standalone Door altar text. cs25e runs no boot, gate, sweep or generation batch.

## Batch-3 review S5 — area-slice diary correction, 1 December 2026

Claude requested this isolated gate fix after cs25j's S5 finding, on branch `r25/hint-slice-fix` from `4c4d92dc931541dd3e87bb6f5dd0473cd5ec2bd7`. No test-speed changes were committed, stashed or copied into this worktree.

When neither starting inventory nor modeled placements contains a Hookshot-family tool, a nonempty `settings.areas` now says **“No Hookshot upgrade is placed in the shuffled areas.”** The former whole-seed negative could falsely deny native chests outside the slice. Full-world wording and both positive branches remain unchanged. Scoped wording proposed by cs25e within Claude's approved alternatives; no location, pool, logic, flow, option/default or resource-list change.

Verification: `tests/test_giver_hints.py` **11 passed**, including the actual prepared Kokiri/Lost Woods/Deku Tree slice and both diary labels; pytest 1.97s, command wall 2.87s. `-n 2`, `CLAWSHOT_WORKERS=1`, BelowNormal/windowless; successful player query found zero games, all dump variables unset. Scoped Ruff format/lint both passed. Six synthetic complete message archives (negative, three starting tool names, placed family and Longshot) were byte-identical against the unchanged gate-base writer; this is not a native generated-seed-folder comparison. Receipts: `E:/OOTRemake/work/r25-hint-slice-fix/`.

**N1 clarification:** present-archive enumeration was intentional reuse of `text.languages()` and the existing text writers' convention, not a new missing-locale fallback or a completeness check. The “all 16” evidence above describes the complete canonical dump tested, not enforcement of a fixed archive set. A missing selected diary/member/label inside a present archive must raise; a wholly absent non-English archive is not checked by this step. No incomplete-dump support guarantee was intended, and this S5 fix does not change locale policy.

No gate, dump-tier rerun, seed generation or game boot for this fix. New slice wording is not played; full-world byte proof is synthetic only.
