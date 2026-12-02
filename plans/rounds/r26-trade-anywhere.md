# Round 26 — adult trade items anywhere (cs25h)

Branch `r26/trade-anywhere`, pinned early base
`4c4d92dc931541dd3e87bb6f5dd0473cd5ec2bd7` (`r25/batch-3`).
Round authority: `E:/OOTRemake/work/rounds/r26/_early.txt`, then round25 `_common.txt` and
[orchestration](../02-orchestration.md). No version bump, rebase or push. Claude subsequently
authorized merging published main before a gate; `109d8cbc` has been merged without conflicts.

## Request and inherited evidence

Kareem, relayed by Claude:

> Adult trade shuffle, not sure if the test means it's open, but if we can continue that as well as the dungeon entrances, that'd be cool

Continue [r25 trade-anywhere](r25-trade-anywhere.md), section G step3 onward. TR-A1/A2
proved only independently selecting co-owned Saw/Broken Sword and the real Saw exchange,
including No and no repeat after reload. The proof borrowed the empty Amiibo item cell;
it did **not** preserve all native slots or implement all eleven identities, delivery clocks,
Claim wait initialization, or a complete shuffled seed. Those limits remain.

The original r25 packet and build-head labels stay untouched. New research and output belong
under `E:/OOTRemake/work/r26-trade-anywhere/`, never in Git or either game installation.

## PLAN posted before product code

1. Full eleven-item RomFS selector preserving every native item and mask slot.
2. Every native exchange independently once-only, consuming its actual input only on acceptance.
3. Receipt, parallel native delivery clocks, expiry, retry, save/load and age handling.
4. Claim Check first successful receipt starts its native 72-game-hour wait once.
5. Pool, logic, tracker, spoiler and ONE provisional default-off option.

Each implementation step needs synthetic tests and native dump readbacks **before the next**.
If a step demonstrably requires runtime code, stop that step, record the failed data-only
mechanism and missing interface, post a QUESTION, and continue genuinely independent steps.
A missing convenience API or one unindexed timer is not proof of runtime necessity.

Four read-only traces cover selector/layout bounds; parallel clocks/hatch; all hand-ins,
refusals and actor presence; and committed receipt/Claim wait. Only the main agent writes
product code, runs pytest or builds a private seed.

## Product decisions and shared ownership

- Native producers may replace an expired remotely found timed item; never a second shuffled reward.
- Claim Check wait starts on its first successful receipt once, with explicit saved started state;
  Eyedrops is not an additional prerequisite and cannot reset that wait.
- **Provisional option approved by Claude (Kareem may change it):** `adult_trade_shuffle=False`,
  label “Adult trade items anywhere (experimental)”. No default seed change.
- Additive setting fields/validation/serialization, app setting, CLI option, feature item/world
  TOML rows and pack inputs are pre-approved; post exact edited lines afterward. Stay out of
  entrances blocks `fill.py:250-253`, `app/settings.toml:83-94`, `__main__.py:130-135`.
- D14 remains: no runtime/exefs instruction patches, upstream implementation or game boot.
- Other shared-file edits and non-additive writer edits still need an exact-line QUESTION.
  New trade writer/data/tests and this round file are the intended local ownership; shared
  integration points will be named after native feasibility is established.

## Required invariants

- All eleven native adult identities remain separately owned and addressable by current stock.
  Preserve child Cucco/Letter, Amiibo, bottles, equipment and all mask/item cells.
- Display, focus, assignment, shown actor and native ShowItem dispatch agree. A decorative
  extra icon or forced action is not a selector. Consuming one actor cannot substitute another.
- Check completion is separate from stock, acquisition history, delivery licenses and quest stage.
  A failed grant, wrong actor, No or repeat neither consumes input nor awards/completes a check.
- Retain actual hand-in prerequisites, safe native scene boundaries and unique source IDs.
  Grog/Fado presence cannot leave their native overlapping interaction anchors simultaneously active.
- Native Mushroom/Frog/Eyedrops clocks are 240/150/210 seconds; Odd Potion is untimed.
  Parallel pickups retain independent deadlines and native pause/interruption/expiry behavior.
  No wall-time replacement, untimed queue or restarting another item's countdown.
- Save/load, age changes, retries, duplicates and first-receipt initialization must be coherent.
  Claim's first timestamp and started Bool cannot be inferred from owned output or scalar stage.
- No partial public `anywhere` option, reduced pool or hidden runtime dependency.

## Checks and load restrictions

Before **every** pytest or private single-seed build: query Win32 processes through PowerShell
`Get-CimInstance Win32_Process`. A longshot/hookshot command line without `bootcheck`, or
failed/blank query, means reading/writing only. Focused pytest: `-n 2`,
`CLAWSHOT_WORKERS=1`, BelowNormal, windowless; one run at a time. Keep whole dump files out
of focus unless explicitly required. Dump inputs are command-local:

- `OOT_ROMFS=E:/Games/Hookshot/romfs`
- `OOT_NUP=E:/Games/Hookshot/The Legend of Zelda Ocarina of Time [0400486024DEC000][v131072].nup`
- `OOT_DUMP=E:/OOTRemake/work/rounds/r25/layered-dump`

Claude released the lock at20:54 after publishing0.3.2. Focused checks may resume under
the limits above; no gate, sweep, generation batch, timing run or boot without his GO.
At `GATE START`, finish the run in hand and start only reading/writing until `LOCK RELEASED`.
No `r15-play` or personal Documents seed reads. Game dump is read-only; no game-derived
fixtures/code/assets in the repository; synthetic fixtures are constructed in tests.

## Play budget and staging contract

At most **three rows of ten minutes**, proposed after the actual built scope is known.
No row is staged merely to depict an unimplemented behavior. Each new `--live` invocation
hash-checks a pinned natural baseline, copies it into a **new** run/profile folder, clears
read-only, refuses a read-only account, and preserves all earlier evidence. No one-start lock.
A follow-on checkpoint is pinned from the previous played run, not a silently edited baseline.

Once code/readbacks are ready, build one private seed at a time with `CLAWSHOT_WORKERS=1`;
request Claude's boot using `BOOT REQUEST trade: <packet>, <baseline>, <expected result>`.
Never start the game. Every new behavior remains **built, not played** until Kareem plays it.

## Progress ledger

| Step | Current state | Completion evidence required |
|---|---|---|
| 1 Full selector | Data implementation and folder write proved:24 synthetic +4 native tests; built, not played | Menu-open boot and actual all-token focus/assignment/show checks; option-off seed equality at final integration |
| 2 Independent hand-ins | Data adapters proved:39 synthetic +23 native cases across focused runs; built, not played | Kareem's exchange/presence/hatch/journal play; setting-off seed/native-byte proof at final integration |
| 3 Timed items | Receipt state proved:22 synthetic +7 native; exact tick/pause interface unresolved; no controller | Native-equivalent per-frame delta/gate/order, per-item expiry/retry/save/load/age behavior and HUD arbitration |
| 4 Claim wait | Internal adapter proved:14 synthetic +5 native cases; built, not played; commit isolation pending | Played first receipt/wait/reload/final reward; clean component commit without held Float-helper dependency |
| 5 Complete option integration | Provisional name/default/label approved; not implemented | Full supported pool/logic/tracker/spoiler, default-off validation and unchanged off path |

Steps1–2 have data implementation/readback proof; actual runtime behavior remains built,
not played. No runtime dependency is claimed. Step2 includes independent callers, Anju's
prerequisites/preload/schedule, native hatch receipt, provisional presence and derived journal.
Timed retry/delivery services belong to held step3. Step4's internal Claim adapter now has
synthetic/native proof; step5 remains unimplemented. No incomplete option is exposed.

## Native selector trace and first implementation

New files: `formats/bffh.py` reads UIL206 BFFH sections/name maps and pane transforms;
`patch/trade_selector.py` extends the real item layout and table, with synthetic and native
readback tests. No public setting or generator integration is enabled yet.

- The full layout is **not** an eleven-name BYML-only edit. Native `PaItemMenu_00.buil`
  contains 36 panes and 25 parts; the editor produces 47 panes/36 parts and adds item panes
  25–35. It preserves all old pane/part indices, child trade cell, Amiibo, masks, bottles and
  other inventory cells. Thirty-five item parts reflow inside the original item-area bounds.
- BFFH/BFSI headers, file-relative offsets, name/value/hash maps, 68-byte pane records,
  simple 112-byte parts instances, subtree ends and 32-byte hash trailers were decoded.
  Name keys use **CityHash64**, independently matching native RootPane and item pane hashes.
  The entire original StringPool, including binary animation payloads, is preserved.
  Pointer relocation excludes pane POD fields and name hashes that can resemble offsets.
- Source member SHA256 `7d04acbd9673fa0ead4737b467b9401caafbf6197f0b79ea3d00a11ccfaae7ea`
  is qualified before editing opaque records. Native 13356-byte layout expands to 17601
  bytes. Actual widget use remains **built, not played** until the new full-layout row.
- Bounded native disassembly, not a database: `f78780–f78804` reads ItemArray's dynamic
  count and allocates count×8 widget pointers; `f78b7c–f78b84` loops against that count.
  This disproves a fixed24 bound **in that loop**, not every possible runtime navigation limit.
- Native archive frame size is **9927489**, not the compact SARC rewrite's 2481217.
  The extended compact archive still fits the native **9931664** allocation and the existing
  shrink-only prebuilt-file contract. No `.blarc` formula is invented.
- PouchTable retains all variants, split into independent rows: **14412→14972** bytes.
  Four measured native struct sizes: `PouchButtonParam`168, `PouchItemParam`80, root472,
  MenuDoF80. Measurement: external `native_type_sizes.py` uses Capstone5.0.6 to inspect only
  the corresponding TypeInfo size-getter bodies in the decompressed native main view and
  prints their returned sizes. No game code, opcode bytes or disassembly is copied here.
  Native arrays use eight-byte pointers. Source counts:67 buttons,170 actor records,2DoFs;
  the editor adds11 buttons and loses no actor records. The equation
  `align32(raw)+4992+472+176*buttons+88*actors+88*DoFs` matches **46824** natively and gives
  **49304** for the extended table. Allocation remains built, not load-verified.
- **Shared sizing approved by Claude:** exact-path dispatch `patch/write.py:169-170` and
  `formats/rstb.py` PouchTable helper. No existing type, writer ordering or getitem/gifts
  behavior changes. Unknown schema raises `RstbError`, translated to `PatchError` at the
  existing writer boundary. No guessed size. Explicit option-off seed equality remains a
  final integration condition; the option has not been exposed yet.
- Pre-approved `pack/resources.toml:19-20` additions were posted: the PouchTable and
  `UI/Layout2Archive/Common.Product.100.Nin_Ounce_NVN2.blarc.zs`. Both are **new working-set
  inputs** and must be included in a later gate fixture; the shared batch3 fixture is untouched.

One scout's `read :asm` unexpectedly started a full Ghidra analysis despite the instruction
against it. Parent explicitly stopped unit `e89fea55-4387-4dd3-85d4-b569116cd7e1` using
`omp ps stop`; observed result **exited**. No further database opens are used.

## Native grant and clock evidence: do not overclaim

Bounded read-only follow-up found AddPouch's returned Bool is discarded by the native
`OneShotAddOrRemovePouchContent` action; its AINB node exposes no output. Action completion,
already-owned output, IsGet history, display-history and message-target fields are **not**
generic grant receipts. IsGet can be set before later grant processing fails.

This is **not yet a runtime blocker**: preflighting the **resolved** reward with
`EventQueryCanAddToPorch`, rejecting case2 without consuming input and placing take/done
inside the accepted case0/1 branch remains a credible data-only mechanism. Ordinary
stock partial overflow is accepted natively; zero stock delta is not automatically failure.
Special effects, progressive resolution and source-specific capacity rules still require
proof. No unsupported generic output-ownership guard has been implemented.

The Sequence MainUpdate/native frame-step vocabulary is a lead, not a completed parallel
clock. A proposed one-second checkpoint/reset design was rejected: menu/state changes could
lose subsecond ticks and refresh delivery time. Native pause equivalence, exact persistence,
safe immediate expiry and native countdown presentation remain required; no silent narrowing,
wall clock or delayed-until-next-Banc expiry is accepted.

## Focused proof receipts

- `selector-synthetic01.json`: **12 passed in1.11s**, `test_bffh.py` and
  `test_trade_selector.py`. Covers transformed-field byte isolation, moved offsets/sections,
  new pane/parts/hash maps and native-slot/variant preservation with synthetic fixtures.
- `selector-native01.json`: **2 passed in1.96s**. Every `.buil` member of canonical Common
  supports transform→readback→exact inverse. Repacked full selector preserves every other
  member and existing binding; appended parts point to the right panes, all35 item rectangles
  are distinct/non-overlapping and the archive stays within its native size/allocation.
- Before each run, fresh PowerShell process query returned `ok=true, players=[]`.
  Both runs used `-n2`, `CLAWSHOT_WORKERS=1`, priority`0x4000` and `CREATE_NO_WINDOW`;
  receipts/logs are under the external r26 work directory. Scoped Ruff format/check passed.
- Allocation focus: **12 synthetic +1 native passed**; the native entry matched46824 and
  the extended table measured49304. Folder fixture initially printed missing Plan constructor
  arguments; fixed to `Plan([], [], [])`. Narrow `selector-folder02.json` then **1 passed
  in2.68s**: exactly two UI resources plus the size table, with only the PouchTable entry
  changed. No unchanged rerun or rerun of already-passing nodes.
- Claude's load condition remains: BOOT REQUEST must **open the item menu on this seed**,
  not merely reach the title. Selection, assignment, actual shown actor and allocation safety
  remain unplayed. Explicit `adult_trade_shuffle=False` seed equality is a final integration
  condition before FROZEN, not a claim from these private data oracles.

## Step2 caller transactions and gate hold

`trade_checks.toml` names all11 source identities, their real inputs, native grant/take
sites, every accept/refusal variant and all24 native caller-stage writes. `trade_handins.py`
builds **only caller/once-state edits**; it is not public option integration or complete
independent NPC availability.

- Accepted paths preflight the actual assigned native actor with `EventQueryCanAddToPorch`
  (native chest oracle:0/1 admit,2 rejects), require current real input and not-done state,
  then retain native hand-over ordering. Direct grant/take entry edges are guarded too.
- Completion is written immediately after the real input take, or after a successful
  non-consuming grant (Egg offer/final sword). Claim Check is kept; shipped knife-take
  skips stay. Output ownership/IsGet is **not** used as grant acknowledgement.
- All native scalar progress writes in these nine callers are explicitly enumerated and
  bypassed, including wrong-show/refusal/retry writes. Their compatibility readers,
  schedules, hatch, delivery services and journal still need the separate adapter.
- `handin-callers01.json`: **18 passed in5.03s** (7 synthetic execution regressions +
  9 canonical caller oracles + saved-state metadata + isolated folder write). Native
  grants/takes are guarded, presentation parameters/callees remain native apart from the
  actual assigned reward, and no enumerated stage write remains reachable.
- No claimed general success callback: source/destination capability restrictions remain;
  native admission evidence is for the supported static assigned actor. Runtime behavior
  remains built, not played.

Claude posted **GATE START**, `r25/batch-4` `84a7a370`, during that last in-flight run.
It finished; **no new pytest, seed/cargo build, timing run or boot** starts until explicit
`LOCK RELEASED`. Reading, tracing and writing continue. Held measurements: availability/
hatch verification, native clock/presentation/save-load probes, explicit option-off/base
seed comparison, private packets and menu-open boot.

Gate-safe canonical metadata reading corrected an earlier scout assumption: **76 Float
fields are saved in file0**, including `MiniGame_TimerValue` and `MiniGame_TimerValueLimit`.
`NonStruct` is scalar versus Struct, **not** synonymous with unsaved. The native shortcut
counter is unsaved, but that says nothing about newly added saved Float fields. A lossy Int
checkpoint is not justified. Subsequent bounded reading below confirms native update and
presentation use those saved floats; a complete parallel controller remains unproved.

## Gate-safe interface findings and pending spatial proposal

- Canonical `GameDataActor` actor-pack event root matches retained cache SHA
  `805a1e1125405d827bbe7c3ebe9c17b3ebd1829e8948d1be20859310c6f8c3a8`.
  It provides name/index/value-keyed Bool and Float getters/setters, named Float copy,
  named Float comparison, and addition from another Float field. The named-add branch
  does **not** multiply by the supplied literal; dynamic subtraction cannot be assumed.
  These are interface facts, not a complete clock.
- Bounded native reading located the actual timer updater: it reads and writes saved
  `MiniGame_TimerValue`, subtracts its native step rate in countdown mode, clamps at zero,
  derives the digit fields and clears counting on the limit. The presentation actions
  refresh `Timer_00` from GameData, not an unavailable opaque setter. Full pause/interruption
  equivalence and a safe parallel controller remain unproved. No runtime dependency claimed.
- Canonical `Dm_SY_GetInEvent` closes two old route unknowns:
  `GetInEvent_NotTurn` reaches `GetPouchContentByActorName_ForGetInEvent`;
  `GetInEvent_DemoNotLookAtTurnOff` reaches `GetPouchContentByActorName`.
  Direct adds elsewhere in that file still require two-file receipt coverage.
- Exact receipt proposal: capture each non-stacking token's current-stock Bool immediately
  before a commit and initialize only a **0→1 acquisition delta** immediately after.
  An unrelated grant with an already-held uninitialized token is **not** a receipt.
  Scope/reentrancy and every commit-family hook still require implementation/proof.
- Native assignment fields are **age-specific**:
  `PlayerStatus.AssignableItem.Adult` and `.Child`. The native setter's selector labels
  are Adult/Child; the old inference that these were unnamed X/Y/R buttons is not evidence.
  Assignment-only Grog creation is insufficient by itself: an expired remotely licensed
  Mushroom must remain recoverable without owning Cojiro.

**Proposed by cs25h; provisionally approved by Claude, not Kareem:** spatially separate Fado and her own
`AnchorAction1`, preserving both stable Hashes, on a grounded interior point of the same
native navigation polygon that already contains Fado. Read-only BPHNM interpretation reuses
the private audit's documented face/edge/vertex layout, not game code. Candidate interior
is about5.35m from Grog and3.08m from the navigation boundary; no static/dynamic placement
lies within1.5m/2m respectively. No native anchor exists locally to provide this separation.
The navmesh alone is **not full collision proof**. Subsequent native compound reading
below resolves the floor offset and static body clearance. Directly reachable Fado-get warp
nodes use actor-relative offsets, not a fixed Lost Woods world coordinate; approach,
camera and external helper/runtime behavior still require play.
No relocation has been applied yet; see the provisional acceptance boundary below.

The native hostile Skull Kid's creation complements the original NPC window. Leaving that
reader on an abandoned scalar would create a new overlap; availability work must account for
its real presence as well, not merely enable both NPCs.

## Gate-safe availability and hatch drafts (not verified)

`trade_availability.py` and its synthetic/native oracles are written but **not run**.
The first two conversation adapters use independent source-check state: Granny's completed
Mushroom exchange opens her native Blue Potion shop without requiring Fado; Carpenter's
post-Saw talk no longer reads aggregate trade progress. This is not all NPC availability.

`trade_hatch.py` and its synthetic/native oracles are also written but **not run**.
The candidate wraps the four native pouch commits in `GetPouchContent` and
`Dm_SY_GetInEvent`. A control-flow branch captures whether Pocket Egg was owned before
that commit, with no shared scratch Bool. Only a new current-stock 0→1 transition may
start the native hatch challenge, and only while its real native stage is not past Ready.
It does not infer any source-check completion or open another get window. The original
commit parameters and continuation remain native. Source coverage, composition and runtime
timer activation still need proof; these drafts are not a completed receipt controller.

Anju/Talon trace correction: the Cucco exchange really requires Talon's wake/departure
story, including Epona. Preserve the native saved wake and departure Bools; do not replace
that prerequisite with possession or source-check completion. The native scalar must retain
its hatch compatibility role; bypassing caller-stage writes does not justify deleting the
engine's hatch transitions. Pocket Cucco is produced by native Egg conversion, distinct from
the child Alarm Cucco.

Bounded canonical Player event-root reading also resolves the hatch selection query:
`EventQueryPlayerCheckSelectedItem` compares the current age's selected item. Codes31/34
(the two Eggs) return0, Claim Check44 returns1, and other items return2. Thus the native
hatch's case0 reassignment does not replace a co-owned selected Cojiro or another adult
trade token. This is interface evidence, not played proof of the full selector.
The retained decoded root was qualified against canonical SHA256
`4634073f626e4968d5d1ff901b98005c605c4a9de7784df352c964951c8cbe4e`.
No native code or disassembly is stored here.

All new checks, folder/seed builds and menu-open boots remain held for `LOCK RELEASED`.
Fado relocation has Claude's provisional engineering approval, not Kareem's acceptance.

Native collision follow-up for the pending spatial decision: the canonical Lost Woods adult
compound has no unknown decoded shape types. Its embedded terrain has622 sections, each
independently checked against its native BVH envelope by the private audit's own decoder.
All player-hitting static layers, including both Smooth and Rough variants, give a single
terrain floor and no ceiling at the original two NPC positions and the candidate interior.
Preserving Fado's original origin-to-collision-floor offset gives the new placement height;
using the navigation polygon's average height would not preserve that offset.
Conservative surface-AABB checks find no player-hitting static surface in a1.5m horizontal
half-width box from0.25m to2.5m above the candidate floor. Dynamic actors and actual camera/
hand-over execution remain unplayed.

Format interpretation was cross-checked with the
[public collision reference](https://github.com/PracticeROM/sloperina/blob/master/docs/COLLISION.md).
Its decoder was used unmodified only under the external research directory; no third-party
decoder or native geometry was copied into this repository. No relocation has been applied.

Anju availability draft now also replaces offer/Cojiro schedule conditions and four flow
gates with source-check or Talon-story conditions. Native hatch expressions remain untouched.
Its three new conditions are unsaved BoolExp rows over the actual saved source/wake/departure
Bools; no duplicate Talon progress state is introduced. The additive pre-approved shared
input at `pack/resources.toml:22` names Anju's loose AIScheduleParam and was posted exactly.
This third new input is not in the held batch4 fixture. All these drafts still await QA.

The Anju draft also replaces only her NPC-specific Pocket Cucco preload range with
not-Cojiro-check-done; its old Ready..Step02 window would otherwise exclude a valid shown
Cucco. The native global hatch-stage expressions are still preserved. Other source NPC
packs have no conditional preload on their actual hand-in input; Grog's Mushroom preload
is a separate retry/flavour reader for the later delivery controller.

Common-flow composition constraint found during gate-safe reading: `bags.patch_flow`
wraps original `GetPouchContent/Event0`, while its hand-over adapter wraps compiled direct
grants. Cloning that original commit before bag compilation would bypass first-bag effects.
The hatch draft therefore requires composition **after** bag/source compilation, keeps
literal non-Egg capacity grants untouched, and also wraps potentially Egg-granting compiled
commits. Regressions for both capacity and compiled-Egg paths plus native bag-composition
oracles are written, not run. No shared writer-order edit has been made.

Presence implementation lead: the same canonical Lost Woods module already has an
unconditional AnchorAction1 creation input and an empty query slice. Reusing that native
default-input form for Grog/Fado, clearing only their old query dependencies, and disabling
the one colocated hostile Skull Kid would avoid comparator-class/string/output surgery.
This is proposed by cs25h and provisionally approved by Claude, not applied or verified.
The child gift and other two adult Skull Kids remain untouched.

## Provisional, awaiting Kareem

Claude's form answers and subsequent clarification are **his provisional engineering calls
for the private r26 branch, not Kareem's approval**:

- Only with `adult_trade_shuffle` on: relocate Fado and her own anchor to the grounded
  same-polygon interior; keep Grog and Fado both present; suppress only the colocated hostile
  adult Skull Kid. Preserve the child gift and the other two adult Skull Kids.
- With the setting off, these adapters make no Lost Woods edits; the affected Lost Woods
  files must be byte-identical to native. This requires an explicit off-path oracle.
- Moving an NPC and removing an enemy are visible world changes. **Kareem must accept them
  after seeing them in play**. A data readback, boot or Claude's call does not establish that.
- Retain-positions fallback: keep both native anchors and investigate mutually exclusive,
  player-selected creation. It must preserve remote-expiry retry without requiring Cojiro
  ownership, avoid forced exchange order, and keep NPCs alive through hand-over scenes.
  That alternative is written up, not an implemented or certified fallback.
- Native journal completion requires **all eleven independent source-check flags**.
  No check completion is inferred from journal state.

These decisions were made during the batch4 hold; the later release and focused proof are
recorded below.

### Single delivery countdown — provisional, awaiting Kareem

Claude's subsequent engineering call for this private branch is **not Kareem's approval**:
the one native HUD countdown shows the earliest remaining active delivery deadline; ties
use Mushroom, then Frog, then Eyedrops. Other active clocks continue unseen, without
restarting or queueing their time. Each expiry must retain that item's native consequence
and affect that item alone.

Name the shown item only through existing UI data, if supported, without new layout work.
Do not research a three-timer layout now. The retained alternative is all three clocks
visible simultaneously; it is not implemented, researched further or accepted.
This visible arbitration policy needs Kareem's played acceptance.

### Proposed row T — two timed items (10 minutes; not staged)

This is one of at most three eventual play rows. Stage it only after the clock code and
readbacks pass and a private seed/save made under that seed are ready; no unimplemented
behavior is presented as a playable packet.

1. As adult, collect the row's remote Mushroom: its240-second countdown shows.
2. Within60 seconds of active play, collect the remote Frog. Open the real selector to
   show both items owned. Frog's150-second deadline is now earlier, so its clock shows;
   Mushroom's original deadline must not restart.
3. Let Frog run out first without warping or turning child. Frog gets its own native
   expiry consequence and cannot be handed in; Mushroom stays held and unaffected.
   The HUD switches to Mushroom's remaining original time, not a fresh240 seconds.
4. Verify Mushroom remains separately selectable while its remaining clock continues.
   Let it expire too and confirm its own expiry, with no second shuffled source reward.

Record which timer is shown, both inventory states, the first item's expiry feedback and
the second clock's remaining time. Existing native pause behavior still applies; opening
the selector must not refresh either deadline. Kareem decides whether unseen later
deadlines are acceptable. Exact checks/baseline are pinned only when the implemented
private packet is built; this proposal is not a BOOT REQUEST.

## Provisional implementation written during hold

`trade_presence.py` is now written, not executed. Its disabled path returns no changes
before reading any sources. Enabled output touches only the Lost Woods static Banc
(Fado and her own anchor translations) and its qualified creation module (persistent
Grog/Fado, only the colocated hostile disabled). Stable actor Hashes, rotations, links,
the other actors and the module's node classes/indices remain unchanged.

Coordinates are not copied into code: a closed reader takes the interior centroid of the
qualified native polygon, then preserves Fado's native origin-to-terrain-floor offset at
that new point. Unknown sources, unsupported terrain or ambiguous/missing floors fail;
navigation height is not a guessed fallback. Synthetic fixtures construct geometry by
code. Native actor/byte-isolation and enabled/disabled folder oracles are written, not run.

`pack/resources.toml:23-25` adds the qualified creation module, native navigation and native
collision inputs; exact lines were posted. With UI19-20 and Anju22, there are **six new
working-set inputs**. The held release fixture remains untouched.

The caller draft now commits the saved source Bool, evaluates a derived unsaved AND of
all eleven source Bools, and only then completes the native journal when all are true.
It cannot complete a source from journal/stock/history. Native branch-execution and saved
metadata oracles were updated for this contract; they have not run since this change.
The earlier18-pass receipt belongs to the pre-journal checkpoint, not these current edits.

No public option has been exposed. Final setting-to-writer gating, full off-seed size-table
equality and the setting-off native Lost Woods oracle remain integration requirements,
not claims from a disabled helper or an unrun folder test. Kareem's visible-world acceptance
and every new verification/build/boot remain outstanding under the held lock.

## Further gate-safe clock interfaces (not a controller)

A new read-only lifetime trace finds the global FormalSequence → Main → MainUpdate chain,
and the sibling `UpdateShortCutOpenHoldFrameCounter.module.ainb` supplies a native per-frame
Float update: `SeqQueryGetGameFrameStepRate` feeds `SeqExecuteAddNonStructGameDataFloat`.
The parent qualified all five reported canonical Sequence resources against their SHA-named
retained decodes, and read the actual FormalScene SequenceRef. The global hook is no longer
an unlocated vocabulary lead.

MainUpdate is only Main's None-request branch; menus, events, game-over and Banc transitions
have distinct branches. Native GamePause requests are reference-counted. Their equivalence
to the native timer updater's pause gate, cross-system update order, exact expiry and HUD
ownership remain unproved. This is not a working parallel controller or a runtime blocker.
Arithmetic/root-ABI tracing continues read-only; no step3 implementation or probe has run.

The arithmetic trace finds a native EXB-bound integer negate between a named getter and
adder, and native Float arithmetic feeding action inputs. Per-parameter expressions and
graph-only action roots are existing mechanisms; lack of a convenience Float-subtract EVFL
command is not evidence of a runtime requirement. GameDataActor and Player root sources
were already qualified against their canonical SHA-named decodes.

EXB/AINB serialization, new root dispatch across callers, frame-order/pause matching and
countdown HUD ownership still require implementation/proof. The research read the external
decoder's format facts; no GPL decoder or native instruction stream was copied into this
repository. No clock candidate was executed during the hold.

## Post-release focused adapter proof

After Claude's explicit20:54 `LOCK RELEASED`, `handin-adapters-synthetic01.json` records
**39 passed**. `handin-adapters-native01.json` records19 passes plus four presence setup
errors: a plain `.ainb` was incorrectly sent to the `.zs` decompressor. Source/test reads
were corrected; `handin-presence-native02.json` passed geometry, creation-byte isolation
and disabled-folder readback, while its enabled folder exposed the missing AINB size formula.

No formula was invented and no shared writer was changed. The presence builder now returns
the same-size creation module through the existing qualified `BuiltFile` path, preserving
its measured native allocation just like the Door of Time modules. Only the Banc uses an
ordinary transform. `handin-presence-folder03.json` then passed both enabled and disabled
folder cases. Across the focused runs, **23 distinct native cases passed**. Passing cases
were not replayed wholesale; changed folder consumers alone were rechecked.

Every run had a fresh successful Win32 query with `players=[]`, `-n2`,
`CLAWSHOT_WORKERS=1`, BelowNormal`0x4000` and a windowless child. Scoped Ruff format/check
passed after fixing its printed loop-variable shadowing diagnostic. The source allocations,
graph/metadata readbacks and folder outputs are proved, not actual game behavior.
Kareem's acceptance of the provisional visible world change remains outstanding.

## Post-release arithmetic format probe (not a clock)

The external `expression_float_proof.py` constructs a wholly synthetic116-byte EXB v3
Float-negation expression from the [documented format](https://epd.zeldamods.org/wiki/AINB).
The existing, unmodified research-only decoder reads it as Float input→negate→Float output;
its independent writer reproduces the bytes exactly. The first comparison printed an
empty-table offset/trailing-NUL difference; the corrected layout places the empty parameter
region after the signature count and has no unnecessary string-pool byte.

An in-memory canonical shortcut-counter probe then inserts that expression and binds node25's
`SeqExecuteAddNonStructGameDataFloat.Value` to it. Independent decoding shows34 nodes and one
Float expression. The entire decoded tree equals the retained native tree after accounting
for precisely that input binding and the new expression. The native GameDataActor Int-negate
program separately confirms the same four-instruction shape and four-byte scratch/output
sizes; no native instruction stream or external decoder code is copied into the repository.

This closes arithmetic serialization and typed-input binding **at the format level only**.
It does not prove execution, pause equivalence, frame ordering, receipt initialization,
expiry, save/load/age handling or HUD ownership. No clock implementation, seed, timing run
or boot was produced. Those remaining interfaces are being traced independently.

## Approved saved-scalar helper and compatibility

Claude's private-branch engineering approval covers one private helper beside `add_flags`,
supporting only Bool and Float. `gifts.py:1022-1059` now shares the existing collision checks,
reset8/save0 metadata and save-table growth; `add_flags` retains its signature and delegates
with Bool. Float defaults use `byml.F32(0.0)`. No UInt support or additional UInt is introduced.

Before editing, canonical `MiniGame_TimerValue` confirmed the saved Float shape: F32 default,
U32 hash, I32 reset8 and save-file0. Both save tables use one eight-byte key/value pair for
that entry, matching `save.py`'s physical `<II` reader. Native computed/recorded entry-table
ends agree at95704 for progress.sav and106216 for AllData; removing that Float from the
in-memory count changes each by exactly8. These are read-only metadata checks, not played
proof of a new field.

The helper remains **uncommitted pending the same-commit option-off proof Claude required**.
`saved-scalars-synthetic01.json` passed12 cases; `saved-scalars-maincallers01.json` passed the
additional pinned-main batch of nine real gift-flag inputs. Seven binary baselines cover
main109d8cbc's Bool output; Float typing/layout, cross-type collisions and UInt rejection
also passed. Each run had a fresh successful player query, `-n2`, workers1, BelowNormal and
a windowless child. Scoped Ruff format/check passed.
No public option or default output change is enabled by this helper. The explicit
setting-to-writer GameDataList/save-layout off-path proof is still owed; an unchanged
disabled helper alone does not prove it.

**Save compatibility:** the eventual option-on seed adds saved entries and therefore changes
its save layout. Start a new game or use a save made under that seed, as with existing added
flags. No migration of native/other-seed saves is promised. The option-off layout must remain
byte-identical to main.

## Native Claim timestamp references and overlapping waits

Reuse the existing saved UInt `GetSwordBigGoron_ElapsedTime` (default0, reset8, save0), plus
the separately saved first-receipt-started Bool; do not add a redundant UInt.
All literal references in the901 indexed native event-flow resources were accounted for:
640 retained parsed charts, plus direct canonical reads of the261 previously uncached files
(no additional references). The two matching charts independently equal canonical parses:
`Dm_DeathMtTrail_0050` SHA256`b7520c9c5a52c77c8c9ce8da3eec8505f61659febfcb0c206a4555d4e7f59d55`;
Biggoron SHA256`d613f721b248ed8912247b974648a99ea28da782c50e258b9b0b5108262fe46f`.

| Native flow | Access | Nodes | Condition |
|---|---|---|---|
| `Dm_DeathMtTrail_0050` | Sole explicit timestamp writer, `EventTriggerSetDayTimeStruct` | Event63 | Native C09, after Eyedrops hand-over |
| `Npc_Goron_Biggoron_Adult` | `EventQueryCheckElapsedTime` readers | Event82, Event71, Event115, Event116 | 72 game hours |
| `Npc_Goron_Biggoron_Adult` | Same reader | Event120, Event136 | 60 game hours, dialogue |
| `Npc_Goron_Biggoron_Adult` | Same reader | Event121, Event140 | 36 game hours, dialogue |
| `Npc_Goron_Biggoron_Adult` | Same reader | Event114, Event141 | 12 game hours, dialogue |

The canonical GameDataActor graph implements the writer at command-root71→
`OneShotGameDataSetDayTimeStruct` node72, and the readers at root73→
`QueryGameDataCheckElapsedTime` node74. These are generic name-bound operations, not extra
Claim-specific writes.

**Required option-on cutover, not yet implemented or played:** first successful Claim
receipt stamps this native UInt once and sets the saved started Bool. Bypass native Event63
with the option on so a later Eyedrops hand-over cannot start or reset a second wait; leave
it native with the option off. Guard Claim availability with current Claim stock, started
state, the native72-hour query and the independent final-check state.
If Claim was found remotely before Eyedrops, the player sees the same remaining native
Biggoron wait and its12/36/60-hour dialogue, counted from that first Claim receipt. A later
Eyedrops hand-over neither adds another72 hours nor restarts the clock. If that hand-over
does not award Claim, it does not begin a wait; the later real Claim receipt does.

## Timed receipt component proof (not the complete controller)

`trade_receipts.py` centralizes the existing stock-transition capture; hatch now uses the
same primitive, preserving its native actions and continuations. `trade_timing.py` adds
three independent saved remaining Floats and Licensed/Active/Expired Bools, initialized
only by a real0→1 stock transition after the compiled native grant. Active is written last.
Native durations are14400/9000/12600 frame units, respectively240/150/210 seconds.
Duplicates, failed grants and unrelated grants cannot initialize or restart a deadline.

`timed-receipts-synthetic01.json`: **22 passed**, including all existing hatch regressions
plus timed/co-owned/failed/duplicate/compiled-continuation cases. `timed-receipts-native01.json`:
**7 passed**, proving canonical bag→hatch→timed composition preserves native grant params,
actor bindings and return paths; the three Float rows match the native saved Float schema.
Nine Bools plus three Floats add96 bytes to each save table. Existing UInt rows and every
other GameData group remain unchanged. Both runs had fresh `players=[]`, `-n2`, workers1,
BelowNormal and windowless children. Scoped Ruff passed after removing its printed unused
Mapping import.

These adapters are internal and uncommitted with the saved-scalar helper pending its
required actual option-off proof. No clock ticker, per-item expiry/retry, HUD arbitration,
complete option, private seed or boot is claimed by this component.

## Native producer retry routing (research, not implemented)

The retained native producer charts have separate retry entry points and literal replacement
grants; they do not need to reuse a shuffled source reward:

| Producer flow | Native retry entry | Reachable nodes | Replacement grant |
|---|---|---:|---|
| `Npc_Hylia_017_Adult` | `SubEvent_GetSwordBigGoron_Step04Retry` | 51 | `Event116`, Mushroom |
| `Npc_Zora_KingZora_adult` | `SubEvent_GetSwordBigGoron_Step09Retry` | 23 | `Event87`, Frog |
| `Npc_Hylia_045_Adult` | `SubEvent_GetSwordBigGoron_Step09Retry` | 30 | `Event45`, Eyedrops |

Read-only graph traversal found singleton timer calls and legacy challenge-stage writes in
these bodies. King Zora also removes Frog at `Event47`; the laboratory removes Eyedrops at
`Event137`. A replacement adapter must account for those operations, not merely redirect
normal talk into the old body. Whether expiry retains or removes each actor is still being
traced; no stock-zero assumption or completed retry behavior is claimed.

The three actual AIScheduleParam references resolve through the 2380-row native
`RSDB/EventSetting.Product.111.rstbl.byml.zs`, not loose EventSetting files. Their manual
OnPlayerTalk settings select the same producer flow's `Talk` entry; King Zora's conditional
setting selects `IrregularTalk`. All use `NPCTalkNoPause`. These are routing facts, not proof
that a Main.None-only clock ticks during every native unpaused conversation.

Proposed by cs25h: gate a separate replacement service on that item's saved license and
expiry state while retaining real NPC prerequisites and leaving source-check completion
untouched. Do not expose this route until per-item expiry, native timer-call cutover, refusal
and co-owned-item preservation are proved. No new registry row, retry implementation,
playable packet or runtime dependency is asserted by this research.

## Clock candidate rejection and missing interface

Static traces against qualified ELF SHA256
`f90faf1719258ccc51b9f992d8f95beebcf9753799a5a36de76b2aa866d36ab1`
reject a Sequence-only pause gate: `Custom_Sequence` covers four pause columns,
`Custom_TimerMgr` eighteen. Copying the former would keep delivery clocks running through
fourteen conditions in which native delivery time is paused. TimerMgr additionally has an
alternate event-state-3 pause path. `NPCTalkNoPause` alone does not certify that path.

The native step comes from TimeMgr's base rate and Default-group slow-down rate; pause does
not zero that rate. The Sequence frame-step query publishes a supplied Float, but the
producer of that argument, dispatcher system0's identity and Sequence/TimerMgr update order
remain unresolved. No exposed query reading the complete TimerMgr pause gate was found.
This rejects the proposed gate; it does **not** prove every RomFS-only mechanism impossible.

Using the singleton timer's changing value as a metronome also remains uncertified:
zero-clamping loses part of the expiry tick, receipt/update ordering is unknown, native
minigames share the timer, and its trade expiry performs the wrong shared-cell lookup.
No one-second checkpoints, wall clock or countdown restart substitute is accepted.

Missing interface: a proven exact native elapsed-frame delta together with the complete
TimerMgr pause gate and receipt/update ordering, callable from the global data controller.
Step3 is held on that interface, not marked implemented or declared runtime-only.
A QUESTION is posted; D14 remains unchanged. Step4's first-receipt native day-time stamp
and wait are independent of this per-frame delivery-clock blocker and can proceed.

## Per-item expiry interface evidence (not a controller)

Native trade expiry removes one actor, after challenge rollback and popup request; it does
not retain spoiled stock. Its actor-name lookup searches the first pouch cell marked
`SwordBigGoronChallenge`. After the selector split that is the retained child cell, so the
old lookup could remove a child trade item instead. Marking every new cell would still
choose by cell order rather than the expired deadline.

The named EVFL pouch removal uses the same native remove function and affects only that
actor. Native assignment fallback runs only if the removed actor is the current age's
assigned item. Setting unsaved String64 `UI_SimpleInfoActorName` and requesting
`EventTriggerRequestOpenVanishExchangeItemSimpleInfo` bypasses the lookup for the existing
spoilage popup. Actual display remains unplayed; busy-window dropping is possible.

All old lookup callers require cutover: native timer expiry, Banc loads that disallow timer
counting, trade TimerCheck variants, and bed sleep. Warp/demo/child transitions also use
these helpers. Native stage rollback cannot represent independent item expiry. A Sequence
module's ability to invoke the AI removal node is unproved; an EVFL bridge is needed unless
that ABI is established. No controller or silent narrowing of native interruption behavior
is claimed. External `rate-proof-*` and `expiry-target-*` artifacts retain the static traces;
no native instruction stream or decoded game tree is copied into the repository.

## Independent Claim wait draft and verification hold

Proposed implementation by cs25h, following the approved first-receipt policy:
`trade_claim.py` wraps the compiled common pouch commits after bag/hatch/timed receipt
composition. A current-stock0→1 Claim transition reaches an explicit saved-started guard;
only its false branch calls native `EventTriggerSetDayTimeStruct` for the existing UInt
and then marks started. Timestamp zero is valid; neither stock nor that value substitutes
for the started Bool. Duplicate or later reacquisition must not reset it.

The draft bypasses the old Eyedrops-scene `Event63` writer. Biggoron's own final-check Bool
replaces his two journal-completion conversation predicates; receipt-started waiting talk enters
the existing native subtree without requiring Eyedrops or old trade-stage progression.
The shown-Claim entry requires current stock and started state. Direct final-grant edges
also require stock, started, native72-hour eligibility and not-done state. The native
12/36/60/72-hour readers, scene actions and reward wrapper remain in place; the caller
transaction retains Claim and owns source completion. No additional UInt is introduced.

`tests/test_trade_claim.py` and `tests/test_trade_claim_dump.py` are authored, **not run**.
These are uncommitted internal drafts, not an enabled generator feature.
Scoped Ruff format/check passed. The attempted synthetic run did not launch pytest:
its fresh successful Win32 query returned two `longshot.exe` processes, PIDs46420 and15260,
with null command lines. The conservative player-game rule therefore held all execution.
No pass count, native readback, save/load result, seed, packet or boot is claimed for this
draft. Verify it only after a fresh permitted player check; do not bypass the hold with a
standalone execution oracle.

Step3 remains held on the exact tick/pause interface. Complete option/pool/logic/tracker/
spoiler integration cannot be exposed while that behavior is missing. Shared saved-scalar
helper commit approval still requires the actual option-off output/layout proof in the
same commit. No incomplete option or unproved private seed is substituted for that proof.

## Two cheaper clock alternatives requested by Claude

Claude's reply to the23:18 QUESTION: he knows of no RomFS interface for the exact native
elapsed-frame delta plus complete pause gate, and none is recorded in the maintainers'
notes. **Step3 stays held; do not pursue clock experiments. Continue independent step4.**
He requested the two cheapest designs avoiding that interface and their visible differences.
The following are cs25h's proposals, not Claude's selection or Kareem's approval. Neither is
implemented. The existing provisional earliest-deadline/no-queue policy is not silently changed.

### A. Saved game-time deadlines, checked at safe event boundaries

Use the same native day/time stamp and elapsed-time query as Claim, with a **separate**
saved start stamp for each timed item and its existing explicit receipt/license/expiry
state. Never share or overwrite Claim's UInt. Receipt stamps once per new delivery;
hand-in/retry and existing safe interruption hooks check the elapsed game-time threshold.
Named actor removal and native spoilage feedback replace the aggregate trade lookup.
No per-frame delta or TimerMgr pause query is needed. This is cheaper than a new frame
controller because it reuses demonstrated native timestamp/query operations and receipt hooks.

What the player sees differ:

- Deliveries follow the world clock, not240/150/210 seconds of native timer progression.
  Where game time freezes, their deadlines freeze; clock advances/skips count toward them.
  Sleep, Sun's Song or other clock changes could therefore exhaust a delivery immediately.
- Menus, scenes and time-rate changes follow the day/time clock's rules, not the complete
  native delivery pause gate. No fixed conversion preserves native durations in every context;
  game-time allowances need a maintainer decision, not an invented seconds-to-hours constant.
- The cheapest version has **no live seconds countdown**: pickup/item text states the
  game-time allowance and the existing world clock is the reference. It does not claim the
  provisional earliest-deadline native HUD. All three deadlines can nevertheless coexist.
- A token can remain visibly carried after its deadline until the next safe check; the
  hand-in guard rejects it before accepting/consuming it as a valid delivery. Spoilage
  cleanup/feedback is deferred, unlike immediate native timer expiry while standing idle.

Costs/limits: new saved timestamp fields require separate approval; the approved Bool/Float
helper does not support UInt. Native warp/child/dungeon/sleep invalidations still need explicit
per-item cutover. A time jump can expire several items together; the existing one-slot deferred
popup is insufficient to guarantee feedback for each. This is a behavioral redesign, not a
native-equivalent clock or a certified implementation.

### B. One native countdown, serialized deliveries

Keep exactly one delivery active on the native TimerMgr; other co-owned timed items are
explicitly **waiting, not counting down**. A receipt never preempts/restarts the active item.
After its accepted hand-in or expiry, activate the first waiting item in fixed
Mushroom/Frog/Eyedrops order and give it its full native duration. Saved per-item state
distinguishes waiting, active and expired. This avoids deriving a parallel elapsed-frame
delta or reconstructing the native pause gate: the one active countdown uses them directly.

What the player sees differ:

- The active item's240/150/210-second duration and timer pauses can remain native. Waiting
  items get extra carrying time: with Mushroom active, a newly collected Frog waits and
  later starts a fresh150 seconds rather than running unseen from its receipt.
- The HUD shows the active delivery, **not** the earliest deadline among parallel clocks.
  This deliberately replaces the provisional no-queue policy with serialized service.
  It does not restrict ownership or consume another token to make room.
- Unrelated minigames need the same singleton: the proposed ownership rule cancels/spoils
  the active delivery before handing them the timer and defers waiting deliveries until
  it is free. That cancellation is a visible policy change, not a claimed native guarantee.
- Native warp/child/dungeon/sleep invalidations must still be applied per item; waiting
  must not silently make carried ingredients immune to those losses.

Costs/limits: the native type0 expiry **cannot** be left armed against the split selector's
aggregate lookup. A qualified data-only suppression/cutover to the named expiry service is
still required, as is singleton ownership across native minigames. Existing traces identify
conditional expiry processing, but no safe change to that gate is certified; merely queueing
items does not fix it. Expiry notification/service and queue handoff may wait for a safe data
callback rather than occur on the exact native update frame. These are implementation risks
to qualify after a product decision, not permission to experiment during the hold.

**Decision boundary:** both cheap alternatives visibly change delivery behavior; neither is
a drop-in implementation of the required parallel native clocks. No unchanged-behavior
RomFS alternative has been established. Claude can take these concrete differences to Kareem;
this is not a claim that every possible RomFS mechanism is impossible. Keep step3, its HUD
and packet staging held until a policy is chosen or a qualifying interface is supplied.

## Claim proof completed before the23:45 gate

A later fresh player preflight returned `players=[]`, permitting the queued focused runs:

- `claim-wait-synthetic02.json`: **14 passed in1.03s**. Receipt failure/unrelated output,
  first receipt at timestamp0, duplicate/reacquisition, current stock/start/72-hour guards,
  assigned final reward once without Eyedrops, retained Claim, native waiting/done talk,
  and the later Eyedrops-scene non-reset path.
- `claim-wait-native01.json`: **5 passed in2.77s**. Canonical bag→hatch→timed→Claim
  composition for both common flows, native Biggoron scenes/elapsed readers, unreachable
  Eyedrops timestamp writer, and saved Bool metadata/native UInt preservation.

Each run independently obtained a successful empty player query and used `-n2`, workers1,
BelowNormal`0x4000` and a windowless child. Both finished before Claude's gate notice.
The earlier player-game hold is historical, not a failed or skipped test counted as passing.
No new game run, seed or boot was performed; actual behavior remains built, not played.

Claim production code uses the existing Bool flag API, not the private Float helper.
That proof included tests composing with the uncommitted timed-receipt component. During
the gate, the standalone Claim tests were isolated from that dependency; mixed-component
coverage moved to `test_trade_receipt_composition.py`, retained with the private timing draft.
Those test edits await verification. Do not commit the held Float helper to satisfy a test
dependency; its actual option-off output/layout proof remains owed in the same commit.

## Gate hold23:45 — r26/batch-1

Claude announced `GATE START / LOCK HELD` on `r26/batch-1` `800a4598`, followed by his
headless shop probe. Until his explicit `LOCK RELEASED`, start **no pytest, seed build,
compiled build, timing run or boot**. There was no verification run in flight at the notice.
Reading, tracing and writing continue; no clock experiments are authorized.

Waiting: remaining focused verification after clean Claim test-dependency isolation,
the actual option-off saved-layout proof, private packet builds and all boots.
Step3/HUD/expiry implementation additionally waits on the separate timer-policy/interface
decision; ending this gate alone does not release that hold. Full option integration and
FROZEN/BOOT REQUEST delivery remain dependent on that missing behavior.

### Gate-safe Claim commit isolation

Production code is unchanged after the14+5 proof. The Claim test fixture now exposes its
synthetic input graph for reuse, while standalone tests compose only hatch→Claim and check
that the existing native timer values are not reset. The separate composition file retains
the bag→hatch→timed→Claim native cases and adds a real co-owned-running-delivery receipt
regression. No coverage is dropped to hide the uncommitted Float-helper dependency.
No pytest, formatter/lint, build, timing run or boot ran for these gate-time edits.

After explicit release and fresh player checks, the narrow pending verification is:

- Scoped Ruff for the changed Claim tests and new composition file.
- The three standalone receipt test functions (first success, failed/unrelated, duplicate/
  reacquisition), plus the new co-owned delivery composition regression.
- The two native common-flow cases without timing and the two moved mixed-component cases.
  The unchanged native scene, timestamp-cutover and saved-metadata cases retain their
  pre-gate results; do not replay them merely for a new receipt label.

Then a clean Claim commit can contain `trade_claim.py`, shared `trade_receipts.py`, the
already-proved hatch extraction, and standalone Claim tests. Keep the timing component,
mixed-component tests and saved-Float helper uncommitted until their separate integration/
same-commit approval conditions are met. No public setting or play packet is exposed here.

## Remaining play proposals — not staged

Together with existing rowT, these are the only three proposed rows: **S10min, C10min,
T10min; maximum30 minutes total**. They certify built surfaces only once the required
integrated seed and natural checkpoints exist. None is a packet or BOOT REQUEST.
The timer-policy hold may change or prevent staging; do not manufacture a checkpoint to
make a row appear ready.

### Row S — actual selector and independent hand-in (10 minutes)

Prerequisites for staging: one pinned private seed; a naturally acquired, same-seed adult
checkpoint with all eleven tokens co-owned, the Saw check still open and its assigned reward
admissible. Preparing this checkpoint depends on a supported delivery policy; the current
unimplemented clocks cannot be presented as working. Preserve the ordinary child trade
cell, bottle/equipment/mask slots and every old pane in the packet's native readback.

1. Open the item menu, not merely the title. Focus and assign each of the eleven actual
   tokens, checking icon/name and the resulting assigned actor. Check the retained native
   cells as well. Record any focus trap, overlap or wrong-actor substitution.
2. At the Valley carpenter, show Broken Sword: no Saw consumption, reward or check completion.
   Select Saw, decline the native offer: still no consumption or award.
3. Accept with Saw selected: exactly Saw is consumed and the pinned assigned reward is given.
   Broken Sword and every other token remain independently selectable. Show Saw again if
   still selectable; otherwise talk/re-enter normally: no second source reward.
4. Save and Continue; verify the independent check stays done and retained stock/selection
   is coherent. Record the changed-file loading evidence plus the inventory/result.

The setup must provide the real accepted/refused paths and finish within10 minutes.
If all eleven co-owned tokens cannot be naturally staged under the chosen policy, this
row is not ready; do not substitute edited inventory or call the two-token r25 proof full.

### Row C — first Claim receipt, independent wait and final reward (10 minutes)

Prerequisites for staging: a pinned private seed with a reachable remote Claim source,
no Claim/start state yet, final check open, and a later uncompleted Eyedrops source check
whose assigned reward is admissible and **not Claim**. The natural checkpoint must have
the required access/items without editing source flags, started state or the native stamp.
Qualify an allowed native clock control that can advance the real72-game-hour wait within
this budget before staging; changing Claim's stamp directly is not a clock control.
If that control cannot be qualified, do not stage a pretend shortened wait.

1. Collect the actual remote Claim. Save; retained same-seed evidence must show the first
   native timestamp and explicit started Bool, not merely Claim stock. Show Claim to
   Biggoron before maturity: native waiting dialogue, no final reward.
2. Advance part of the native wait using only the qualified clock control. Accept the
   later Eyedrops hand-in and its assigned non-Claim reward. Save; the original Claim
   timestamp must be unchanged and no fresh72-hour wait introduced.
3. Reach72 elapsed game hours from the first Claim receipt, without editing that stamp.
   Show Claim: get the pinned final reward once while keeping Claim. The final check
   must not require other adult-trade source checks to be complete.
4. Save and Continue, show/talk again: no second final reward. Retain loading-log and
   actual reward evidence, plus the read-only before/after timestamp comparison.

RowC's later Eyedrops interaction cannot be staged with an unimplemented delivery policy.
Receipt/no-reset/eligibility is the assertion; this row does not certify parallel clocks,
and no delay, missing timer or untouched expiry is silently accepted as native behavior.

All launches retain the existing staging contract: hash-check the pinned natural baseline,
copy into a new run/profile each time, clear read-only, preserve earlier evidence, and take
follow-on checkpoints from the played run. No game or personal seed folder is touched by
these proposals. Exact seed/source labels and paths are pinned only when implementation,
gate release and staging prerequisites are actually satisfied.
