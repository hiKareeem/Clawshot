# Round 27 — adult trade items anywhere

## Status and scope

Work in progress; internal C/hand-in adapters remain **built, file-tested, not played**.
The edited selector diagnostic has **10/11 adult cells focused and named headless**;
Claim Check focus, assignment and the held-up actor remain unplayed. See the latest
result and wording finding below. The round-26 branch was merged with `--no-ff` into
the round-27 base `34596dde8046f2d0c4e4912d879a41a03d2378b0`;
there were no conflicts. The prior head was `3927fbb20bb04a9b5b3d3bb1157bdfa125c7e4e0`.
The [round-26 record](r26-trade-anywhere.md) remains unchanged. This round follows the
maintainers' supplied early-start brief; its overview file was absent at start.

Kareem selected C on 2026-12-03: **“Agree with C, no need to make the player rush from
wherever.”** Mushroom, Frog and Eyedrops never spoil with adult trade shuffle enabled.
Actual hand-ins, once-only rewards and the independent Claim Check wait remain; minigames
keep their timers. This replaces round26's parallel-native-clock/pause/expiry invariant.
The parallel controller, earliest-deadline HUD, delivery licenses and old row T are dropped
from the current plan. The historical round-26 record is not rewritten.

The provisional option name/default/wording remain unchanged and unexposed. No pool, logic
or tracker admission is made by the selector diagnostic. The first game-facing gate is
the full selector, not C. No C packet may be staged before that selector row passes.

## Decision for Kareem

**Decision made by Kareem, 2026-12-03: C.** No loss from elapsed time, warping, sleeping,
dungeon entry, minigame timer takeover or changing age. Merely hiding the countdown is
insufficient. Accepted hand-ins still consume only their actual input; Claim's native
72-game-hour wait is separate.

The comparison below records the alternatives put before him, not three active plans.

| Design | Player-visible behavior and risk | Normal behavior retained | Build risk; delivery acceptance estimate |
|---|---|---|---|
| A — world clock | No live seconds HUD; world-time jumps may spoil several items and frozen world time extends them. | Actual hand-ins and licensed replacement ingredients. | High: choose allowances, cut over losses, deferred cleanup/feedback; 20 minutes. |
| B — one at a time | Normal countdown for one item; others wait for full time later. Proposed minigame takeover spoils the active delivery. | Active clock duration and pauses. | High: shared timer ownership, targeted loss and queue handoff; 20 minutes. |
| C — never spoil | No delivery HUD; keep all three through delays, warps, sleep and age changes. No delivery urgency remains. | Actual input hand-ins, once-only source rewards, Claim wait; minigame timers. | Lowest, not zero: disable all legacy trade loss routes without disabling minigames; 15 minutes. |

cs27e recommended C to avoid invisible waiting deadlines, surprising clock jumps and the
unresolved exact native pause interface; Kareem accepted C. Estimates cover delivery
acceptance only, not selector, Claim wait or Lost Woods. The selected delivery row is
15 minutes; revise the old three-row/30-minute budget rather than silently narrow it.

## Canonical starts: file and node evidence

Binary event resources have event nodes, not source lines. Citations below use their real
RomFS-relative file plus event ID; private decoded trace line numbers are supplemental
locators, not invented line numbers inside a binary. A fresh read-only canonical trace
was made this round. No native code or decoded game trees are included here.

All producer flow paths below are under `Event/EventFlow/` and end in `.bfevfl.zs`.
All three call `SubEvent_GetSwordBigGoron.bfevfl.zs`; their clock setup is an event action,
not an autonomous timer inside the NPC actor:

| Delivery | Producer grant and normal timer call | Replacement and retry timer call | Shared flow setup → wait → HUD → start |
|---|---|---|---|
| Odd Mushroom | `Npc_Hylia_017_Adult`: Event100 grants, Event25 takes Cojiro, Event123 forks to Event47 → `BigGoronTimer_Step04` | Event116 grants a literal Mushroom, Event27 forks to Event63 → same entry | Event24 sets countdown/14400 frames → Event89 waits 5 frames → Event53 shows HUD → Event29 starts |
| Eyeball Frog | `Npc_Zora_KingZora_adult`: Event131 grants, Event84 takes Prescription, Event97 forks to Event123 → `BigGoronTimer_Step09` | Event87 grants a literal Frog, Event19 forks to Event128 → same entry | Event30 sets countdown/9000 frames → Event90 waits 5 frames → Event52 shows HUD → Event37 starts |
| Eyedrops | `Npc_Hylia_045_Adult`: Event26 grants, Event105 tests Frog stock and Event21 takes it, Event7 forks to Event18 → `BigGoronTimer_Step10` | Event45 grants literal Eyedrops, Event23 forks to Event68 → same entry | Event38 sets countdown/12600 frames → Event91 waits 5 frames → Event54 shows HUD → Event48 starts |

Setup/start/HUD actions belong to `ChallengeSystemActor`:
`EventTriggerMiniGameTimerSetting`, `EventTriggerMiniGameTimerStart`,
`EventTriggerShowTimerUI`. These limits are respectively 240, 150 and 210 native seconds.
The common `BigGoronTimerStop` entry is Event50 stop → Event49 hide → Event51 autosave.
Removing the whole stop entry would also remove that save; replacing generic timer actions
would affect unrelated users. Neither is proposed.

Fresh private `delivery-trace-corrected.txt` locators: Mushroom 25–75 and 114–164;
Frog 266–326 and 329–352; Eyedrops 375–442; common setup/start 560–571 and wait
nodes 595–597. These are read-only canonical event parses, not an execution experiment.

## Native expiry and giver recovery

The retained native executable view is qualified by SHA256
`f90faf1719258ccc51b9f992d8f95beebcf9753799a5a36de76b2aa866d36ab1`.
Native references below are factual offsets, not copied instructions or runtime patches.

At timer type-0 expiry, native `0x32aee2c` calls challenge rollback `0x32af0d0`, resolves
one actor with `0x33a8d30`, requests the spoilage notice, then removes one copy with
`0x33a4fa0` (`0x32aee6c–0x32aeebc`). It does not keep a spoiled but usable ingredient.
The lookup scans the first trade-special pouch cell and its actor order; after the selector
split that retained cell contains child trade actors. It can therefore delete a child item,
not the delivery that expired. Marking all eleven cells as special still chooses by cell
order, not deadline. Retained expiry-target summary lines 6–39 establish this hazard.

The normal game's retries are separate grants, not another shuffled source reward:

| Giver | Native retry entry | Replacement | Additional recovery behavior that must not be confused with expiry |
|---|---|---|---|
| Grog | `SubEvent_GetSwordBigGoron_Step04Retry` | Event116: Mushroom | Event56 explicitly takes Mushroom on give-up; Event57 sets give-up; Event81 rolls stage back. Retry refusal writes schedule/cancel-delivery state; acceptance clears it. |
| King Zora | `SubEvent_GetSwordBigGoron_Step09Retry` | Event87: Frog | Event47 explicitly takes Frog on give-up, Event56 sets give-up, Event91 rolls to Step08_01; retry acceptance clears give-up and later writes Step09. |
| Lake scientist | `SubEvent_GetSwordBigGoron_Step09Retry` (native spelling) | Event45: Eyedrops | Event137 explicitly takes Eyedrops on give-up, Event123 sets give-up, Event184 rolls to Step09_01; retry acceptance clears give-up and later writes Step10. |

Expiry changes the aggregate challenge state, which the normal giver's conversation uses to
reach recovery; it does not directly award a replacement or complete another source check.

The stage rollback is now resolved, rather than inferred from a giver's dialogue:
native checks `IsAfter_Step09_Exp` → `Step09_01` (Eyedrops), otherwise
`IsAfter_Step08_Exp` → `Step08_01` (Frog), otherwise the third predicate → `Step03_03`
(Mushroom). The retained rollback body is `hud-expiry-sideeffects.txt:9–35,64–85`;
fresh `expiry-name-hashes.txt:2,6–11` resolves challenge/step hashes by the project's
native name-hash function. These are stage changes that reopen the giver's retry route,
not the giver actor being destroyed or a second source reward being created.
The independent adapters already bypass legacy caller stage writes. Reusing these bodies
unchanged is therefore not an independent retry service. Any chosen policy must preserve
No/wrong-item/failed-admission behavior and never grant the shuffled source reward twice.

## C implementation — focused file tests pass; not played

`patch/trade_no_spoil.py` builds six resource transforms only when `enabled=True`;
disabled output returns before reading the dump. This is an internal composition boundary,
not a newly exposed partial public setting. Compose after independent caller/availability
adapters. The complete option/pool/logic/tracker/spoiler cutover is still outstanding.

| Loss/start path | Native file/site | How C closes it |
|---|---|---|
| Initial/replacement delivery start | `SubEvent_GetSwordBigGoron.bfevfl.zs`, the three `BigGoronTimer_Step*` entries listed above | Each delivery-only entry immediately returns to its native producer continuation; no set/start/HUD action runs. |
| Hand-in stops another timer | Same flow, `BigGoronTimerStop` Event50→49→51 | Retain Event51 autosave, bypass only the delivery stop/hide. Global minigame actions are untouched. |
| Native per-frame expiry | Native `0x924c0` type selection and `0x32aee2c` expiry | Replace only `SubEvent_GetSwordBigGoron_TimerCountingStep` with proven Bool/NOT/AND `x AND NOT x`; native type0 cannot be selected even while a minigame counts. |
| Load/dungeon entry | `Sequence/OnLoadBancParam.module.ainb`, nodes86/87/103→90/91/121 | The same native type-selection condition excludes its trade branch. Native race type1 and Banc timer rules remain. |
| Warp song / Farore's Wind | `Dm_SY_Ocarina` Event80 / `WarpEvent` Event109 → shared `SubEvent_TimerCheck_Warp` | The trade-counting predicate is false, so neither cancellation nor the Event67/61 600-frame trade clamp runs. |
| Age change and cutscenes | Shared `SubEvent_TimerCheck_ToChild`, `_Demo`, `_Demo_CloseTimer`, `_Demo_DeleteItem`; `Dm_LostWood_0015` Event127 and `Dm_SY_BancChangeArrive` Events258/280 | The trade branch is false; race handling and non-trade scene work stay native. |
| Minigame takeover | `MiniGame_DampeRace` Event120, `MiniGame_Diving` Event159, `MiniGame_Fishing` Event29, `MiniGame_HitTarget` Events311/417/212/388, `MiniGame_HorseRace.110` Event323, `Minigame_HorsebackArchery` Event96, `Get_Epona` Event440 | Their shared TimerCheck no longer sees a trade delivery. Their timer start/stop APIs and race predicate are not patched. |
| Sleep | `LinkSleepInBed` Events87/99/254 → shared sleep check | False trade predicate skips cancellation. |
| Separate dream-world loss | `LinkSleepInBed` Event57 popup → Event175 aggregate removal | Both incoming edges are bypassed explicitly, even if the native dream-loss flag is true; its native false-reset remains. No dependence on an untraced true writer. |
| Giver give-up/removal/replacement | Grog Event56/116; Zora Event47/87; lab Event137/27/45 | Redirect obsolete take/replacement boundaries and retry/give-up entry roots to actual native chatter. Real input-taking source checks are unchanged. |

The BoolExp replacement changes no saved field, default, timestamp, timer value or save
offset. Its canonical original value-program hash is qualified before editing. The native
race condition stays byte-for-byte native. **Do not merely make the trade predicate false
while still starting the clock:** the native update would leave an unowned counting timer
and could later attribute it to a race.

No timed-receipt listener is installed for native givers, chests, floor pickups, shelves or
starting stock. C is source-independent: receipt never arms a delivery clock; the six
native giver callbacks all reach the closed shared entries. This does not itself admit
trade items to currently held source palettes/starting settings. Those full-feature
integration/admission checks must still be completed; the selector packet is not that proof.

### Givers when asked again

- Grog's obsolete retry/Giveup paths now lead to existing native Event31 chatter and its
  schedule-clear/keep-post tail, not Mushroom Event116 or the give-up take. The independent
  Cojiro hand-in remains the only first source reward.
- King Zora's retry/EyeballFrogFailed paths now use Event22's real before/after-Water split.
  Its old trade-stage branches go to the existing normal mask/equipment/chat route, not the
  free Frog. The before-Water dialogue, thaw/tunic work and real Prescription hand-in are
  not replaced with a forced post-Water scene.
- The laboratory's retry/CarryMedicine paths now lead to its existing research/Granny
  dialogue, not free Eyedrops or taking Eyedrops back. Normal diving/research and the real
  Frog hand-in remain. Existing flavor text is not newly translated by this component.

These are structural data cutovers, not a claim of played dialogue/camera behavior.
No retry route is assumed dead merely because caller stage writes were removed: later
journal completion can satisfy old “after step” predicates. The replacements and give-up
takes are explicitly unreachable from their entries/incoming edges instead.

### Additional canonical evidence this round

`loss-inventory.txt:1–17` scans 5,036 retained distinct AI/Logic/Sequence graphs and
qualifies the four matching graph resources against the current canonical bytes. The
aggregate remove node occurs only in PouchSystemActor's event root and OnLoadBancParam;
the deferred-request nodes occur in UISystemActor's event root and OnLoadBancParam.
Its active event-flow pass covers 901 resources (`:18–83`), including the six native
producer start calls, three give-up takes, three real delivery hand-ins, all five shared
aggregate removals, the separate bed removal, and the minigame/warp callers above.
This closes the earlier unidentified graph-caller gap for those indexed resources.

Fresh `timer-bridge-trace.txt:1–30` qualifies
`Pack/Actor/ChallengeSystemActor.pack.zs::AI/ChallangeSystemActor.event.root.ainb`,
SHA256 `788de5dc368edecfd771c79cc2fe5768df3e68b2353ec1c5c4791c21b2752459`.
Nodes33–43 set the shared timer values/direction, nodes44/45 start counting, nodes47/86
stop it, and nodes51–54 show/hide Timer_00. C does not edit that shared actor pack.
`c-cutover-trace.txt` qualifies the native counting expression and actual fallback
subgraphs/messages, including Zora's story writes; the new routes preserve his real
story split rather than blindly forcing those writes.

The old native type0 shared-cell hazard is avoided by **never selecting trade type0 and
never starting a delivery timer**, not by changing its dangerous actor lookup. Every
retained native slot stays intact. C adds no Float, deadline, license, ticker or HUD state.
The obsolete timed-receipt module/tests and mixed timed/Claim composition file are removed;
the Bool-only gift flag helper is restored. Its seven binary Bool baselines remain.
Claim now explicitly checks that co-owned ingredients and an unrelated minigame timer
survive its first receipt, without inventing obsolete per-delivery clock fields.

### Row C-delivery — 15 minutes, Longshot 3.2.0; not staged

**Do not stage or run this until the full selector row has passed.** It additionally needs
complete option integration, focused synthetic/native proof, supported destination
palettes and prepared isolated same-seed checkpoints. Use naturally obtained checkpoints,
not the edited selector stock as acquisition proof. If all prerequisites cannot be
prepared within this player-time budget, split the row explicitly rather than omit a family.

1. On prepared matched arms, acquire timed ingredients from the native giver, a chest,
   a floor pickup, a shelf purchase and New Game starting stock. No delivery countdown or
   spoil notice may appear; the new item must be separately selectable. The arms are
   needed because only three unique ingredients exist, not five extra pool copies.
2. On the co-owned-three checkpoint, leave normal gameplay running for over four minutes:
   longer than every old countdown. All three remain owned/selectable. Menu focus,
   Save/Continue and another pickup must not replace or consume one.
3. Use a warp song and Farore's Wind where normally allowed; sleep, change age and return
   adult, enter a dungeon and leave. No ingredient disappears and no spoil notice appears.
4. Start and finish a prepared short minigame (plus the running-race arm at its prepared
   boundary): its own countdown/result works, without losing an ingredient. Save/Continue.
5. Show each real input to its recipient: wrong item/No give nothing and consume nothing;
   Yes consumes only that input and gives its once-only assigned reward. Revisit each
   producer: normal chatter, no free ingredient and no second shuffled reward.

Retain changed-file loading evidence and stock/result observations for each arm. Claim's
first-receipt/72-hour/no-reset/final-once row remains a separate required check; no shortened
Claim wait is substituted here. This 15-minute estimate assumes prequalified short routes
and checkpoints, not a fresh trade-chain traversal.

## Independent Claim wait work

The inherited adapter already implements first successful receipt, explicit saved started
state, native timestamp zero, no duplicate/reacquisition reset, no Eyedrops reset, and the
native 12/36/60/72-hour waiting/final routes. Production evidence from the prior round is
14 synthetic plus 5 native passes, **not round-27 execution evidence**.

Round-27 write-only continuation: `trade_claim.build` now takes an internal `enabled=False`
boundary and returns before source reads when disabled, following the existing presence
adapter convention. Both existing native callers explicitly opt in. One synthetic edge case
requires the disabled adapter to work without a dump; one native folder case compares
effective GameDataList (including saved table layout/native UInt) and resource size table
bytes with native output when disabled. The Claim adapter still uses only saved Bool state
and the existing UInt. Both new disabled-boundary cases now pass in the post-release
focus below; the isolated folder still is not a complete generator option-off identity
proof. The unused Float helper was removed under C, not retained as a dependency.
Enabled receipt, native wait and timestamp-cutover assertions remain intact.

## Answers: selecting several items and the child/mask scope

The full selector does not borrow Amiibo. `trade_selector.py` removes the eleven adult
variants from the existing trade cell, retains its three child variants, and appends one
real actor-bound item cell per adult identity. **Count correction:** native `ItemArray`
has 24 bound cells and the changed table has 35, not 25→36. Pane names skip `_13`;
the largest suffix is not the count. The eleven new names are `_25` through `_35`.
All 35 parts fit a seven-by-five grid inside the original item area. The old Amiibo,
bottles, mask/equipment bindings and child trade cell remain, not renamed stand-ins.

The intended player action is to move focus to the wanted held item's icon, use the menu's
normal Assign/Select prompt, close the menu and use the assigned item/show-item control
near the NPC. It must be that actor, not the highest-priority other token. Button glyphs
follow the player's controller/remapping; no newly invented button or automatic hand-in.
Only current stock supplies an icon; unowned cells are expected to be empty rather than
showing a decorative owned token. Their actual visibility/focus behavior is **unplayed**.

File evidence covers eleven unique actor rows, preserved old bindings, expanded layout
parts, nonoverlapping geometry, archive/allocation readbacks and dynamic-count iteration
in the inspected native loop. Nobody has yet observed the full menu opening, focus across
the new cells, assignment and actual shown actor. The old two-token Amiibo-slot experiment
does not prove these. Failure of opening/navigation holds everything else.

### Child trade and masks — reading only

The remake saves each child actor separately: Weird Egg (`Item_WeirdEgg`), hatched child
Cucco (`Item_AlarmCucco`) and Zelda's Letter have their own current stock and acquisition
history. They nevertheless compete for the same native item cell; Letter has priority
over Cucco over Egg. The adult extension leaves these three together in that child cell.
Native hatching is an item conversion, not another randomized reward. Today's Clawshot
keeps Malon's Egg and Zelda's Letter at their native gifts and keeps the Cucco conversion;
`data/world/remake/gifts.toml` documents the child-chain hold. No child trade shuffle is
added here.

Masks are not eleven-item-style trade cells. Native `PouchTable` has an equipment cell
`Pa_HeadEquip_02`, special deal `Mask`, containing eight distinct mask actors, plus a
separate Amiibo equipment cell. The adult selector preserves that native equipment
selector and the per-mask stock identities. Shop shuffle leaves mask loans unchanged
([settings](../../docs/settings.md#what-enters-the-shuffle)); no mask shuffle is shipped.

One cell per child item could remove the selection occlusion, but would not initialize
the correct Egg hatch, wake Talon, deliver the Letter, open the mountain gate or satisfy
guard/story checks. The Letter's native soldier/movie consume-and-gate chain is recorded
in [child-trade evidence](r25-trade.md#natural-saves-what-exists-and-what-must-be-played-into-existence).
Likewise mask icons would not solve Happy Mask Shop loans, sale receipts, debt/payment,
return/reborrow rules, NPC reactions or their access logic. **Recommendation: a separate
child/mask track after adult selector acceptance**, not a silent expansion of this option.
This paragraph is research only; no child/mask code or policy is changed.

## First permitted test run — now completed

The preservation commit's last receipt-isolation edits needed verification. The following
coverage was queued before permission and is included in the post-release passing focus:

- `tests/test_trade_claim.py`: first successful receipt with co-owned ingredients and an
  unchanged minigame timer, failed/unrelated receipt, duplicate/reacquisition and disabled
  missing-dump boundary. The modified first receipt replaces the obsolete running-delivery
  field assertion; no C license/remaining state exists to test.
- `tests/test_trade_claim_dump.py`: both common-flow cases after native bag/hatch compilation,
  plus the disabled effective-byte/save-layout/size-table case. No timing component is imported.
- `tests/test_trade_no_spoil.py`: 14 authored cases for three delivery starts with the
  singleton running/stopped, autosave-preserving stop, an actual unrelated countdown,
  both values of the counting Bool, all giver retry/direct boundaries, and disabled inputs.
- `tests/test_trade_no_spoil_dump.py`: seven authored cases for native expression/save
  isolation, hatch/race and loss reachability, forced dream-loss paths, all three compiled
  giver first/repeat paths, and native disabled-folder bytes.
- `tests/test_gifts.py::test_add_flags_binary_matches_main_109d8cbc`: seven Bool-output
  baselines after removing the unused Float generalization.

The preservation commit's mixed timed/Claim tests are superseded by C, not silently
certified as passing. Their timing module is removed, and co-owned stock/minigame
preservation remains in the standalone Claim test. The active C/Claim cases and gift-flag/
hand-in/hatch callers have now passed; obsolete timed-policy assertions were not replayed.

## Lost Woods acceptance — not staged

The existing `trade_presence.build_presence` returns before any source read when disabled;
only enabled output moves Fado and her own stable anchor, keeps Grog/Fado present, and
suppresses the one overlapping adult hostile Skull Kid. The child gift and other two adult
Skull Kids remain unchanged. No new presence edits or public option wiring this round.

Retain `test_isolated_folder_keeps_native_lost_woods_bytes_when_disabled` for both enabled
and disabled native folder readbacks. It compares effective native Banc/module bytes with
the setting disabled. This is **not** the final full generated option-off seed/size-table/
save-layout identity oracle; that remains owed at complete integration.


### Row L — accept or refuse the visible change (10 minutes, Longshot 3.2.0)

Not a packet or boot request. After the timer choice, static/dump proof and a natural same-seed
checkpoint are ready, use an isolated adult save with access to the Lost Woods clearing where
Grog normally sits, Cojiro and Odd Potion selectable, both source checks open and their
assigned rewards admissible. Use no inventory/story edits to manufacture the result.

Walk from the clearing entrance to Grog, then around the clearing to Fado, about five metres
away rather than on the same interaction point. Both must stand on solid ground, remain
reachable, and have separate talk targets. The one hostile Skull Kid formerly overlapping
them must be absent. Walk to each other adult Skull Kid clearing: those enemies remain.
Show a wrong item and decline each offer: neither input consumed nor reward given. Accept
each real exchange: correct item alone consumed, one assigned reward, no actor/camera trap.
Leave/re-enter, Save/Continue, and revisit: no repeated source reward and both NPCs stay usable.
A separate option-off control must retain original positions/presence and enemy behavior.

Retain native changed-file loading lines plus the visible observations. **Kareem may refuse
moving Fado/removing the enemy even if all technical checks pass.** Refusal holds the presence
design for a new proposal; no automatic retain-positions fallback is implemented.
Row L is a separate ten-minute acceptance scope. Together with the inherited selector and
Claim rows plus the proposed delivery checks, it exceeds the inherited three-row/30-minute
budget. Repack or approve a revised budget before staging; do not drop selector observations
or shorten the native Claim wait to make the schedule appear satisfied.

## Selector-first diagnostic staged

The isolated `selector-first-v1` packet is UI-only, **not a generated seed**. Only the
PouchTable, full item layout archive and size table are written; no event, GameData, C or
hand-in adapter is included. Its 24→35 cell/readback/allocation proof is retained in the
private packet manifest. The private baseline is explicitly inventory-edited: eleven
StockNum values and eleven IsGet values, with all other bytes unchanged. Its account,
options and caption remain pinned to the natural adult Temple-of-Time source lineage.
This diagnostic is not proof of acquisition, hatching, timers or hand-ins.

Each template-derived `--live` launcher hash-checks all four baseline files, reserves a
never-existing run directory, copies into that directory and refuses a read-only account.
No earlier save/log/screenshot is deleted or reset. Headless and human profiles are separate;
only the headless launcher preserves Claude's explicit control transport. Both dry runs
returned zero without starting the game or changing profile containers; live launch remains
Claude's/Kareem's. Final launcher/readback receipts are retained outside the repository.

The boot request was posted before C implementation. It requires the **item screen open**,
not the title: `bootcheck-all11-01-item-screen-overview.png`, then focus shots
`bootcheck-all11-02-focus-pocket-egg.png` through
`bootcheck-all11-12-focus-claim-check.png`, inside the new run's `screenshots` directory.
The human row also checks child/Amiibo/mask/bottle panels, assignment, return to the world
and the actual shown actor without accepting a trade. Retain native resource-loading lines.
**No screenshots or successful menu opening are claimed yet.** A failed opening/focus
gate holds all C/play staging; do not mistake the file readback or dry launch for acceptance.

## Verification and handoff

The first pre-C scoped static pass covered 31 carried/edited Python files:
`ruff format --check`, `ruff check`, and `py_compile` all passed. This is historical to
the later C edits, not their verification. Final C static results are recorded below.

After the last C product/test edit, the scoped commands covered **30 Python files**:

- `uv run --frozen ruff format --check`: **pass**, 30 already formatted.
- `uv run --frozen ruff check`: **pass**.
- `uv run --frozen python -m py_compile`: **pass**.

New authored coverage totals **23 cases** (14 synthetic C, seven native C, two Claim
disabled-boundary edges), with the existing co-owned Claim receipt case updated. At that
first WIP checkpoint none had executed as pytest. Final selector launcher receipts show both safe dry
runs returned zero, source/baseline identity retained, and `game_started=false`.

At the first WIP checkpoint pytest count was **0**, not even collection, because permission
was held. No seed generation, compiled build, timing run, clock experiment or game launch.
The explicitly requested selector-only UI diagnostic was staged and dry-run, not booted.
C has no play packet.

No new resource-list entry is added by round-27 edits; the merge carries six earlier pack
inputs (selector table/layout, Anju schedule, Lost Woods creation/navigation/collision).
The shared dump fixture is not changed. These six added working-set inputs still need
the later complete pack/NUP integration check; no generation batch is authorized here.

Held: selector menu/focus/assignment/show acceptance; complete option/pool/logic/tracker/
spoiler integration; complete option-off seed/save-layout/size-table equality; all C/Claim/
Lost Woods play. Focused C/Claim execution is green below. **WIP, not merge-ready.**

## Post-release focused verification

Published main `f8daa66a8eebd94af4c15965925e7d49a35ed747` (0.3.4) was merged without
conflicts, never rebased. The release changes docs/version only relative to this track's
base. The resulting merge head is `bbaf9b235efc4eff951864f32502c9eec4ceff25`.
The maintainers released focused tests and supplied a serialized dump-turn ruling.

Synthetic focus: **114 passed in 2.62 seconds** (`synthetic-01` receipt):

```sh
uv run --frozen --with pytest-xdist==3.8.0 pytest -n 2 -vv --tb=long \
  tests/test_trade_no_spoil.py tests/test_trade_claim.py tests/test_gifts.py \
  tests/test_trade_handins.py tests/test_trade_hatch.py
```

The windowless runner cleared all dump variables and inherited pytest options, set
`CLAWSHOT_WORKERS=1`, and verified child priority `0x4000` (BelowNormal). Its fresh
`Get-CimInstance Win32_Process` query succeeded with an empty player list. This includes
all 14 C synthetic cases, standalone Claim receipt/wait cases, the seven Bool byte
baselines and the hand-in/hatch callers. No failing or skipped case is counted as a pass.

Native focus: **13 passed in 3.03 seconds** (`dump-01` receipt): all seven C cases plus
all six Claim cases, with no failures or skips.

```sh
uv run --frozen --with pytest-xdist==3.8.0 pytest -n 2 -vv --tb=long \
  tests/test_trade_no_spoil_dump.py tests/test_trade_claim_dump.py
```

Only that command's environment supplied `OOT_ROMFS`, `OOT_NUP` and the approved
layered `OOT_DUMP`; `CLAWSHOT_WORKERS=1`, priority `0x4000`, windowless child and a
new successful empty-player query were independently recorded. The ordered shared lock
was acquired with this branch/head in `owner.txt` after the preceding release; it was
released immediately after the passing result, inside the 15-minute cap. The next track
was explicitly handed the turn. Only the two named focused files ran; no unrelated dump
tests or generation batch ran.

The native readbacks prove C's saved-row/race-predicate isolation, closed delivery starts
and shared trade-loss routes, separate dream-loss closure, all three givers' first-versus-
retry boundaries, and option-off native resource/size-table bytes. Claim proves native
bag/hatch receipt composition, waiting-scene and 72-hour query preservation, unreachable
Eyedrops timestamp reset, unchanged native UInt, and disabled save-layout/size-table bytes.
These are data/graph proofs, **not in-game timer, menu, hand-in or save/reload observations**.

No seed build or boot was performed. The maintainer accepted the selector headless request
for after the last serialized turn; item-screen captures and player acceptance remain
pending. C has no staged play packet, and full option/seed integration remains held.

## Selector headless driver — written for maintainer review

The selector-first diagnostic now has a single scripted `SELECTOR-ALL11` arm. Its existing
UI-only mod and edited private baseline are copied into a dedicated, frozen driver bundle;
it does not build a seed, stage C, start a game or change any product source.
The prescribed loader owns the save/slot and test profile. Each invocation verifies pinned
hashes, makes a never-existing writable baseline copy, and keeps its arm/matrix and game
run inside the probe folder. Foreign-game/ABORT checks and owned-run exit cleanup cover
the scripted path; the explicit hold switch leaves the first co-owned pair for inspection.

The actual written layout gives a 7-by-5 grid. After anchoring on an OCR-read native item
name, the expected adult-cell path is right, right, right, down, then six left taps:
first four cells left-to-right on row three, followed by the seven bottom-row cells
right-to-left (zero-based). Every press retains a screenshot, full name/description OCR,
status and two flag samples. Path/name disagreement ends the arm as unclear, without
retrying. Only a read-confirmed assignment control permits one assignment from the first
co-owned pair, with named/hashed Enum readbacks and ten seconds of subsequent readings.

**Decision limit:** focus names can be read headless, but the existing pixel helper's menu
algorithm is qualified for the load-list border, not this item grid. Its raw output is not
a certified cursor position. A retained name, an unreadable name and a visually empty icon
are separate findings. A person must judge cursor movement, icons and rendered models
from the paired shots. The arm does not show an actor held up to an NPC or prove any
quest behavior. Estimated warm-run time is five to seven minutes; the maintainer reviews
and runs it. No runtime result or screenshot acceptance is claimed here.

## Maintainer headless observation and pause-safe revision

The maintainer's first selector run loaded the edited diagnostic fixture in 78 seconds.
PLUS opened Items. The overview showed all eleven adult items in their own cells, four
on the penultimate row and seven on the bottom row, with Fairy Bow initially focused.
The maintainer viewed that shot; this agent did not run the game. No trade-cell focus/name
or assignment observation was reached. The run stopped cleanly after the driver's paused
`oot` watch timed out: **driver limitation, not a selector failure**.

The separate second driver revision leaves the first frozen bundle unchanged. It samples
stocks/assignment before PLUS and after closing Items only. Inside Items it uses screenshots,
OCR and status; the eleven-cell serpentine and guarded optional assignment are unchanged.
The expected Fairy Bow-to-Pocket Egg prefix is right, right, down, down from the written
bindings. No keyboard-to-controller mapping is invented for the observed Select prompt.
Before any world-only watch, paired status reads must show the native game frame advancing;
the renderer's top-level play state/frame continues during pause and is not that oracle.
If Back leaves a paused submenu, the arm ends unclear without watching or retrying.
Menu focus/movement, assignment and rendered-model acceptance remain unproven.

## Exploratory selector follow-up

The maintainer's corrected second driver read pre-menu flags successfully, then stopped
on a vertical path/name mismatch. Viewed OCR/shots showed Fairy Bow, right to an unread
name, right to Hammer, then down to Fire Arrow. The runtime's native top and arrow groups
therefore do not follow the previously assumed rectangular cursor path. This is a cursor
model finding; no selector product code or quest behavior was changed to hide it.

The third driver starts from the maintainer's fixed copy, retaining nested `game.flags`
payload reads and replacement decoding of the malformed OCR prompt byte. It is strictly
exploratory: down five, left seven, up once, right seven. Every press records screenshot,
raw name-panel OCR and status, with no expected cells, name mismatch stop, route replanning
or assignment press. Repeated, missing and arbitrary names remain readings; changed
prompts/dialogs or a closed menu end the exploration. World-only flags follow menu closure.
The output includes a press-to-name-read table, including partial traces.

The maintainer schedules the new frozen driver for the next evening. No driver or game
was run by this agent. Reachability of every cell, assignment and visual/model acceptance
remain pending; the approved no-spoil component is still not a staged play packet.

## Selector exploration result — ten adult cells read headless

The maintainer reports **PASS on the second exploratory run** of his read-only copy.
His first run stopped on OCR reading Back with an extra trailing letter; his copy then
recognized known control-word prefixes. This agent changed no driver and ran no game.
The fixture was the **edited all-eleven save**, not items acquired through generation.

Ten adult items were focused and named headless: Specialty Eye Drops, Eyeball Frog,
Prescription, Broken Goron Sword, Poacher's Saw, Odd Poultice, Pocket Egg, Pocket Cucco,
Cojiro and Odd Mushroom. The viewed trace also shows clamping rather than wrapping at
the left end of the bottom row and the right end of the preceding trade row. Back closed
Items and the after-menu flags were read; no additional flag/persistence conclusion is
inferred here.

**Limits:** the Claim Check cell at row five, column seven was drawn but **not visited**.
No assign press occurred; assignment and the actual actor held up to an NPC remain
unplayed. Menu previews/names do not establish that held-up actor. No acquisition,
hatch, hand-in, C-loss-path or Claim-wait play proof is added. Full selector acceptance
and the C play packet remain held.

## FINDING — native delivery wording contradicts option C

The maintainer's focused Specialty Eye Drops screenshot still contains a spoilage
deadline in its description. This is native text in a UI-only selector packet, not a
failed runtime test of C: the no-spoil component is not in that packet. Under the
approved C policy, the following freshness deadlines and expiry-driven instructions
would mislead the player. **No game text, driver, mod, option or gameplay code changed.**

### Evidence scope and interpretation

Read-only census: each English archive has **540 MSBT members and 21,138 messages**.
All three items' twelve name/get/description keys were inspected; six description/get-
caption keys contain deadline language. Full reads of the seven relevant trader NPC
files, adult-trade Navi/subflow text, quest narration and global expiry/deadline sweeps
produced the inventory below. USen and EUen wording is identical for all listed keys.
The twelve relevant member key sets (1,579 keys) exist in all sixteen installed language
archives; this is **key coverage, not a translation-content audit**. Drafts below are
English only, not approved translations. Original decoded text stays outside the repo.

All source members below are inside `Mals/USen.Product.110.sarc.zs`, with the same
keys/wording in `Mals/EUen.Product.110.sarc.zs`. Member plus exact key identifies a line;
comma-separated keys are distinct messages, grouped only when the proposed clause is
the same. There are **58 item/NPC/Navi timing, urgency or recovery candidates**, plus
**11 adjacent quest/shared-UI keys**; not every candidate is a literal expiry promise.

This is a source inventory, **not per-message C reachability proof**. Legacy means the
wording concerns expiry, replacement, reclaim or interruption; it does not mean its
C dispatch was traced here. C must keep loss/refill/reclaim paths unreachable. Do not
use neutral wording to conceal a reachable loss or duplicate-grant bug, and do not
re-enable a branch to use these drafts. Pure urgency/context rows are called out so
Kareem can distinguish them from explicit false spoilage claims.

### Proposed wording — approval required

**QUESTION FOR KAREEM:** approve deadline-free descriptions that explicitly say the
three items will not spoil, with neutral delivery directions instead of expiry-driven
NPC/Navi/quest instructions? Recommendation: apply only C-reachable wording after
route qualification; leave proved-unreachable legacy strings native. Do not alter the
Claim Check wait or minigame prose. All drafts below remain unimplemented.

Drafts replace only the affected clause/line, not unrelated dialogue, choices, control
tags or gameplay branches. Legacy drafts are review alternatives, not a request to
patch dead strings or add replacement grants.

#### Item text

Member: `ActorMsg/PouchContent.msbt`.

| Message key(s) | Finding / context | Proposed C wording or disposition |
|---|---|---|
| `Item_OddMushroom_Caption`, `Item_OddMushroom_GetCaption` | Delivery/freshness claim or instruction: Freshness, speed and spoilage warning. | “A mushroom from the Lost Woods. Take it to Granny in Kakariko Village. It won't spoil.” |
| `Item_EyeballFrog_Caption`, `Item_EyeballFrog_GetCaption` | Delivery/freshness claim or instruction: Cold-storage deadline and rush delivery. | “An ingredient for eye drops. Take it to the Lakeside Laboratory at Lake Hylia. It won't spoil.” |
| `Item_EyeDrop_Caption`, `Item_EyeDrop_GetCaption` | Delivery/freshness claim or instruction: Freshness deadline and explicit spoilage warning. | “Eye drops for Biggoron's irritated eyes. Take them to him on Death Mountain. They won't spoil.” |

#### Grog

Member: `EventFlowMsg/Npc_Hylia_017_Adult.msbt`.

| Message key(s) | Finding / context | Proposed C wording or disposition |
|---|---|---|
| `Talk_02`, `Talk_27`, `Talk_110` | Delivery/freshness claim or instruction: Mushroom will rot unless delivered quickly. | “Take the mushroom to Granny in Kakariko Village.” |
| `Talk_28` | Delivery/freshness claim or instruction: A horse helps meet the implied delivery deadline. | “A horse can make the trip easier.” |
| `Talk_19` | Delivery/freshness claim or instruction: Return for replacement if it rots. | “It won't spoil on the way.” |
| `Talk_15`, `Talk_16`, `Talk_20`, `Talk_21`, `Talk_22` | Legacy expiry/replacement/interruption wording: Expired-delivery complaint/blame in retry context. | “Did you need anything else?” |
| `Talk_18`, `Talk_23` | Legacy expiry/replacement/interruption wording: Replacement supply with an order to travel faster. | “Granny in Kakariko Village is the one to ask.” |

#### King Zora

Member: `EventFlowMsg/Npc_Zora_KingZora_adult.msbt`.

| Message key(s) | Finding / context | Proposed C wording or disposition |
|---|---|---|
| `Talk_103`, `Talk_107`, `Talk_118`, `Talk_111`, `Talk_116`, `Talk_128`, `Talk_120`, `Talk_121` | Delivery/freshness claim or instruction: Freshness, rot or spoiled-frog deadline; repeated reminders. | “Take the eyeball frog to the scientist at the Lakeside Laboratory.” |
| `Talk_117` | Delivery/freshness claim or instruction: Spoilage used as a reason to defer collection. | “Come see me when you're ready.” |
| `Talk_127` | Delivery/freshness claim or instruction: Dawdling means missing a delivery deadline. | “Lake Hylia is a long way away. Plan your route.” |
| `Talk_129` | Context-only urgency/freshness: Delivery hurry instruction. | “The lakeside scientist can help.” |
| `Talk_106`, `Talk_126`, `Talk_109` | Legacy expiry/replacement/interruption wording: Spoiled-frog reaction or blame. | “Did you need something else?” |
| `Talk_110` | Legacy expiry/replacement/interruption wording: Replacement frog plus freshness deadline. | “The scientist at the Lakeside Laboratory is the one to ask.” |
| `Talk_112` | Legacy expiry/replacement/interruption wording: Rot warning coupled to taking the frog back. | “You can keep the frog until you're ready to deliver it.” |

#### Lakeside scientist

Member: `EventFlowMsg/Npc_Hylia_045_Adult.msbt`.

| Message key(s) | Finding / context | Proposed C wording or disposition |
|---|---|---|
| `Talk_115`, `Talk_132` | Delivery/freshness claim or instruction: Freshness urgency and increasing spoilage while waiting. | “Bring me the eyeball frog when you're ready to make the eye drops.” |
| `Talk_118` | Context-only urgency/freshness: Dawdling complaint while awaiting the frog. | “Show me the eyeball frog when you're ready.” |
| `Talk_108`, `Talk_114`, `Talk_135` | Delivery/freshness claim or instruction: Natural ingredients/no preservatives imply short shelf life. | “Take the specialty eye drops to Biggoron on Death Mountain.” |
| `Talk_122`, `Talk_131` | Delivery/freshness claim or instruction: Eye drops are going stale/spoiling during conversation. | “Biggoron needs those eye drops at the summit of Death Mountain.” |
| `Talk_130` | Delivery/freshness claim or instruction: Wrong-recipient instruction includes spoil deadline. | “Biggoron is the one who needs the eye drops. Take them to the summit of Death Mountain.” |
| `Talk_123` | Context-only urgency/freshness: Holding them back is presented as keeping them fresh. | “I'll keep the eye drops until you're ready.” |
| `Talk_113`, `Talk_136`, `Talk_137`, `Talk_126` | Context-only urgency/freshness: Mad dash, running/speed and get-moving delivery instructions. | “Take the eye drops to Biggoron on Death Mountain.” |
| `Talk_109`, `Talk_129`, `Talk_124` | Legacy expiry/replacement/interruption wording: Spoiled/late-delivery replacement-batch dialogue. | “Did you need something else?” |

#### Biggoron

Member: `EventFlowMsg/Npc_Goron_Biggoron_Adult.msbt`.

| Message key(s) | Finding / context | Proposed C wording or disposition |
|---|---|---|
| `Talk_209` | Delivery/freshness claim or instruction: Explicit expiry deadline, with stretched spelling. | “Please let me use those eye drops. My eyes are still itching!” |

#### Navi

Member: `EventFlowMsg/NaviChat.msbt`.

| Message key(s) | Finding / context | Proposed C wording or disposition |
|---|---|---|
| `Near_GetSwordBigGoron_006` | Delivery/freshness claim or instruction: Delivery hurry instruction. | “We can take our time with this delivery.” |
| `Near_GetSwordBigGoron_016` | Delivery/freshness claim or instruction: Quick-delivery instruction. | “Let's get this to the person who needs it.” |

#### Navi interruption

Member: `EventFlowMsg/SubEvent_GetSwordBigGoron.msbt`.

| Message key(s) | Finding / context | Proposed C wording or disposition |
|---|---|---|
| `Talk_62`, `Talk_68`, `Talk_64`, `Talk_67` | Legacy expiry/replacement/interruption wording: Urgent delivery / ruin from other activities, sleep, warp or age change. | “You can make this delivery later.” |

#### Quest log

Member: `ChallengeMsg/Info_SubEvent_GetSwordBigGoron.msbt`.

| Message key(s) | Finding / context | Proposed C wording or disposition |
|---|---|---|
| `Step04_NextAction` | Adjacent quest wording: Urgent next objective. | “Take the mushroom to Granny.” |
| `Step08_01`, `Step09` | Adjacent quest wording: Frog spoils quickly; hurry to Lake Hylia. | “Take the eyeball frog to the scientist at the Lakeside Laboratory.” |
| `Step09_NextAction` | Adjacent quest wording: Urgent next objective. | “Visit the lakeside scientist.” |
| `Step09_01`, `Step10` | Adjacent quest wording: Eye drops spoil quickly; hurry to Biggoron. | “Take the specialty eye drops to Biggoron.” |
| `Step10_NextAction` | Adjacent quest wording: Urgent next objective. | “Visit Biggoron.” |

#### Quest recovery

Member: `ChallengeMsg/Info_SubEvent_GetSwordBigGoron.msbt`.

| Message key(s) | Finding / context | Proposed C wording or disposition |
|---|---|---|
| `Step03_03_NextAction` | Adjacent recovery state: Request another mushroom after loss. | “Find an odd mushroom.” |
| `Step08_01_NextAction` | Adjacent recovery state: Request another frog after loss. | “Find an eyeball frog.” |
| `Step09_01_NextAction` | Adjacent recovery state: Request more eye drops after loss. | “Find the specialty eye drops.” |

#### Shared loss popup

Member: `LayoutMsg/SimpleInfo_00.msbt`.

| Message key(s) | Finding / context | Proposed C wording or disposition |
|---|---|---|
| `VanishExchangeItem` | Shared loss message: preserve: Generic spoiled-item notification; no rewrite recommended. | Keep native; C must not dispatch the shared expiry popup. |

### Deliberate exclusions and implementation boundary

- Item names and the three `_GetMessage` acquisition lines contain no timer claim.
  Prescription/poultice descriptions do not add a delivery deadline. No edits proposed.
- Granny (`EventFlowMsg/Npc_Hylia_053_Adult.msbt`) has no mushroom deadline statement.
  `Talk_1024` is concern about her son, not item expiry; `Talk_08`, `Talk_1007` and
  `Talk_1004` concern brewing. `Talk_1003` does not mention spoilage; its trigger must
  not be guessed from its wording. The master craftsman and Medigoron add no delivery
  expiry promise. Grog's unrelated refusal/reclaim choices are not fresh timing text.
- The scientist's `Talk_117` merely calls a frog fresh-looking; `Talk_128` is an eager
  hand-in request, not a spoilage promise. Biggoron's burning-eye pleas and Navi's
  `Near_GetSwordBigGoron_015` are need/concern, not an item expiry rule. Retain these
  unless Kareem separately wants broader dialogue changes.
- Biggoron's `Talk_205`, `Talk_310`, `Talk_311`, `Talk_319`, `Talk_300`, `Talk_304` and
  receipt `Talk_210`, plus quest `Step11` / `Step11_NextAction`, belong to the preserved
  Claim Check repair wait. No shortened or removed wait is proposed.
- `EventFlowMsg/SubEvent_GetSwordBigGoron.msbt` race messages `Talk_63`, `Talk_65`,
  `Talk_69` and their forfeit choices remain native; minigames retain their timers.
  The generic spoiled-item popup is inventoried above, not repurposed globally.

Any subsequently approved overrides must be gated by the existing adult-trade option,
leave option-off Mals bytes native, handle every supported locale and preserve message
control tags. No such transform, localization edit, new resource, packet, test run or
boot was made for this finding. Approval and all unplayed selector/quest rows remain open.
