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

Claude holds the batch3 gate lock. No track gate, sweep, generation batch, timing run or boot.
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
| 2 Independent hand-ins | Caller transactions:7 synthetic +11 native tests pass; availability/presence/hatch/journal still in progress | Every exchange refusal/acceptance/repeat/failed grant and exact input/once state; synthetic + native graph readbacks |
| 3 Timed items | Read-only trace in parallel; not implemented | Remote receipt, overlapping deadlines, native expiry/retry/save/load/age behavior; synthetic + native readbacks |
| 4 Claim wait | Read-only trace in parallel; not implemented | First successful receipt once, saved native time, no later reset and independent final check; synthetic + native readbacks |
| 5 Complete option integration | Provisional name/default/label approved; not implemented | Full supported pool/logic/tracker/spoiler, default-off validation and unchanged off path |

Step1's data implementation/readbacks are complete; actual runtime behavior remains built,
not played. No runtime dependency is claimed. Step2 caller primitives are proved, not its full
availability contract; steps3–5 remain unimplemented.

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
checkpoint is not justified. Whether timer rendering/update directly reads these saved
floats versus separate restored native state remains unproved.
