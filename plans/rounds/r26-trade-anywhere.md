# Round 26 — adult trade items anywhere (cs25h)

Branch `r26/trade-anywhere`, pinned early base
`4c4d92dc931541dd3e87bb6f5dd0473cd5ec2bd7` (`r25/batch-3`).
Round authority: `E:/OOTRemake/work/rounds/r26/_early.txt`, then round25 `_common.txt` and
[orchestration](../02-orchestration.md). No version bump, merge, rebase or push.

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
| 3 Timed items | Float expression/binding format probe proved; controller not implemented | Remote receipt, overlapping deadlines, native expiry/retry/save/load/age behavior; synthetic + native readbacks |
| 4 Claim wait | Read-only trace in parallel; not implemented | First successful receipt once, saved native time, no later reset and independent final check; synthetic + native readbacks |
| 5 Complete option integration | Provisional name/default/label approved; not implemented | Full supported pool/logic/tracker/spoiler, default-off validation and unchanged off path |

Steps1–2 have data implementation/readback proof; actual runtime behavior remains built,
not played. No runtime dependency is claimed. Step2 includes independent callers, Anju's
prerequisites/preload/schedule, native hatch receipt, provisional presence and derived journal.
Timed retry/delivery services belong to step3; steps3–5 remain unimplemented.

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

The gate remains held after batch4 passed; no pytest, seed build or boot until Claude posts
`LOCK RELEASED`. Presence/journal implementation and every new oracle remain unverified.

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
