# Round 29 — Fortress guard rewards

Status: built, file-tested and **PLAYED on Longshot 4.0.0**: one paired row shows a net 20-rupee loss on released code, absent with the repair. Pickup attribution and the stream fault's cause remain unproven.
Trigger: **a played report on Longshot 4.0.0**. Mechanisms only; no player's recipe, saves or output.

## Native contract

**DECODED**, supported dump build `e0f3ccfa`, read-only individual-file decoding:

| Source | Resting actor Hash | Event actor Hash | Carpenter |
|---|---:|---:|---|
| `Obj_Dungeon_SmallKey_GerudoFortress_01` | 14727159573379044362 | 5126034700935231136 | `Npc_Hylia_013_Adult` |
| `Obj_Dungeon_SmallKey_GerudoFortress_02` | 5303541637929200213 | 12946017077004046962 | `Npc_Hylia_014_Adult` |
| `Obj_Dungeon_SmallKey_GerudoFortress_03` | 1406667554698159711 | 7337789119684854050 | `Npc_Hylia_015_Adult` |
| `Obj_Dungeon_SmallKey_GerudoFortress_04` | 10731814783987785199 | 18396961731144479654 | `Npc_Hylia_016_Adult` |

- `Banc/GerudoFortress/GerudoFortress_Adult_Static.bcett.byml.zs` binds both placed
  forms to each cell's level group. The event forms are named `SmallKeyForEvent_01`–`04`;
  they are **not unlinked copies**. Each has a Presence condition naming that carpenter's
  `GerudoFortress_DestroyGerudoThief_*` flag. Resting actors have no Presence field;
  their creation is controlled by the level module. The resting source 01 and its guard
  have the same native floor height. The event copies start below their respective floors.
- `SageOfSpirit_RescueCarpenter:GerudoThiefDropKey` receives the explicit actor/instance
  pair from Event167–170, not a guessed suffix-to-torch mapping. Event158 participates
  that key; Event160 invokes `EventWarpToActorIncludedRayCheck` on the guard's position.
  The pickup performer raycasts and warps the key. Event164 sends the **guard**, not
  the key, its death signal. Event387 writes the guard-destroyed flag. The flow does
  not write the four source-collected flags.
- Cell restoration modules are `GerudoFortress_Common_Level_CarpenterSet_01_7087`,
  `_02_328b`, `_03_0f43`, `_04_1b17` (`Logic/*.logic.module.ainb`). Their key creation
  reads guard-destroyed and source-not-collected. They have no key-Dead-to-collected
  writer. Guard death is not proof of reward collection.
- Each source root `Obj_Dungeon_SmallKey_GerudoFortress_0N.root.ainb` has a Leave
  branch checking `QueryDeathIsDead`, then reason **10/PickedUp**, before writing
  `IsGet_SmallKey_GerudoFortress.SmallKey0N = true`. No map-entry or guard-dead-only
  write was found in this path. Source 01's root is resident in
  `Pack/AI.Global.Product.111.pack.zs`; 02–04 also carry their roots in their own actor
  packs. Their blackboard defaults select the respective source suffix.
- The [round 18 correction](r18-keys.md#played-correction-and-once-only-repair--2026-11-19)
  mentions an unfiltered Dead listener for the **Well**, not for the Fortress.
  `jail_keys.retarget_pack` changes only canonical identity and pouch grant, retains
  the native Large get policy and forces repeat/full-pouch get events. It does not
  introduce a guard-dead or arrival writer. Its source root remains native.
- `fortress.py`'s separate **Rescue one** arrival writer deliberately sets the skipped
  sources 01–03 collected only while carpenter-helped is zero. It does not run for
  normal Fortress. It is not a pickup lifecycle repair.

## Candidate causes and exposure

| Candidate | Evidence / current limit |
|---|---|
| (a) Once-only repair or room-entry retirement marks an untaken reward | **DECODED:** not the normal-mode adapter's behavior. Fortress root requires reason10; its level listeners do not write collection. Separate Rescue one bootstrap is described above. |
| (b) Source 01 inaccessible or event copy unlinked | **DECODED:** both forms are linked, resting height matches the guard, event copy is explicitly warped. **INFERRED:** those facts do not certify collision/accessibility in game. |
| (c) All four guards dead, cells still locked | **DECODED:** defeat counting/dialogue differs with earlier defeats; no source-collected writer or key-grant retirement branch was found in that flow. A locked cell is not its source completion flag. |
| (d) Source 01 replacement differs | **DECODED:** 02–04 inherit 01 and embed its native actor parameter member. Retargeting 01 changes that same path only in pack 01; sibling packs retain conflicting original bytes. This is a definite emitted-resource bug. Runtime cache selection remains **INFERRED**. |
| (e) Longshot 4 versus 3 | **INFERRED:** unresolved. Dump data alone cannot establish runtime-specific actor cleanup or resident-resource behavior. No runtime source was opened. |

**PLAYED:** a reward was not seen or paid in a played report on Longshot 4.0.0.
**INFERRED working account:** a conflicting source identity/pouch produces an unseen or
wrong pickup on a revisit; the native reason10 completion then sets the source flag
without the intended payout. The conflict is decoded; that precise runtime sequence
is not reproduced yet. A room-entry/guard-Dead retirement writer is not the fix.

### Exposure

**DECODED:** only own native Fortress keys and Rupees (20) are admitted at these sources;
no arbitrary required items. In the old adapter, native-key assignments leave the source
pack unchanged, even when its inherited source 01 is replaced elsewhere.

**INFERRED, conditional on first-loaded shared-member reuse:**

- A sibling pack first supplies the **native** 01 parent. A replaced source 01 then
  has native identity/pouch bytes against its rupee registry; a real key in 02–04
  still inherits the native key. This predicts a lost replacement alongside a surviving
  real key, not that every mixed seed must lose a key.
- Pack 01 first supplies its **modified** parent. Native 02–04 leaves inherit that
  rupee identity/pouch instead of their real key; those required keys are exposed.
  Replaced 02–04 leaves override both fields themselves. Real source 01 is not exposed
  to **this collision**, because no pack then modifies the 01 parent.
- Guard fight order matters only insofar as it changes resource loading. No requirement
  to defeat all four guards, open a cell, or save before the bad pickup was decoded.
  Loader read lines from parallel threads do not establish cache publication order.
- A false collected flag suppresses restoration on later loads. If saved, reloading
  cannot recover that source merely by loading the correct pack; an earlier save
  would be needed. Losing one of the four required keys can block the final rescues.
  Neither runtime key loss nor a particular invisible-pickup path is yet played.

### Smallest collision-free cutover

When source 01 is replaced, inline its **native** parent layer into the 02–04 leaves,
reparent them to the native generic small key, and remove their embedded 01 actor
parameter member. Their effective native parameters are checked equal before any
reward retargeting. This preserves their own roots, source Bools, physics, model, AS,
event performer and actual reward; no actor/source identity is renamed.

**Yes: the fix must now write packs it previously left native**, including a real-key
source 04, whenever source 01 is replaced. When 01 stays a real key, the old independent
leaf edits are already collision-free and native siblings stay byte-identical.
No Banc, event flow, location, logic, pool, placement or option changes; no new resource
allowlist entries. The existing pickup-only writer and uncollected restoration remain
native, rather than being replaced by a new retirement rule.

Regressions cover **all 16 native/replaced combinations and all 24 pack permutations**,
resolving the emitted family together, including unchanged packs, and checking each
real key's exact native components/pouch and each replacement's red-rupee bundle.
Real-dump cases also compare canonical identity against the emitted registry.

## Source 04 presentation (separate finding; unchanged)

**DECODED:** a real key at source 04 retains canonical `Item_Dungeon_SmallKey`, native
Large get type, repeat-get policy and the native
`PouchContent_PickUpItem_EnableWarp` performer. `Dm_SY_Get` normally presents the native
get window and requests reason10 completion after the item-get path. It can choose
`Dm_SY_Get_WithoutPlayer` when player state/camera space prevents the normal pose;
that flow still opens the get window and pushes its own reward. A small-key award also
has a native HUD-counter display path. No source04-specific message suppression was
found. This is file evidence, not proof of which branch a played session took.
No presentation change is proposed without a maintainer decision.

## Verification and play preparation

Native research used read-only, individual-file decoding. Checks and private builds used
one generator worker, BelowNormal/windowless processes, fresh game-process checks and
the assigned owned-lock windows. No game, launcher, headless driver, sweep or full gate.

The approved library includes an adult, Step01, before-last-guard baseline: guard013
alive, source01 uncollected, the other three defeated/collected, three rescues and zero
held keys. Its natural `slot_03` is the input for rows A and B, copied independently.
The round-18 once-only fixture's `slot_02` has guard016 already defeated/source04
uncollected. That supports a separate no-combat recovery/grant check, not the 013 fight.
No save flags, age, currency or inventory are edited.

### Initial hand-row checklists (not completion claims)

The orchestrator rejected diagnostic preload flows/actor placements: test the actual
product, not a forced-order private variant. Both rows use the same private recipe
with source 01 replaced and native source 04. The logs establish **observed read order**,
not a claim that parallel resource publication was forced.

These were the requested checklists. Only the bounded results reported below are
established by tonight's play; do not infer completion of every listed step.

| Row | Cap | Input | Steps and pass rule |
|---|---:|---|---|
| A — fixed reward | 5 min | Candidate packet; independent pre-013 `slot_03` copy | Beat the last guard in the lower central cell, carpenter013. See the key-shaped floor reward. Leave it, step out and return: it must remain. Take it: red-rupee message and wallet +20, no added key. Leave/return: no reward and no second +20. Save and Continue: reward still gone, payout retained. |
| B — current fault | 3 min | Base `ccedd4bb` packet, same recipe; independent copy of the same save | Beat the same guard; report floor model, message and exact wallet/key deltas. Revisit once if absent. A normal reward is **not reproduced in this order**, not a failed fix. Do not silently retry to obtain a bad order. |

Total cap eight minutes. Drop B first if play time is constrained; A is the required
repair row. The orchestrator captures each row's Longshot log and actual observation.
No headless guard-fight driver is written. The separate source04 post-defeat fixture
can show restored real-key grant/recovery without combat, but cannot certify the fight.
Exact private packet folders, approved baseline paths and SHA256s are in the private
row checklist; only those copies are staged.

Off-output oracle after merging main: maintainer approval is **main
`9de2b5369671becdec721d45c04f0f7c1747e8a7` versus final candidate**, same seed and
recipe, option off, complete output tree including spoiler/play note, no normalization.
The earlier `ccedd4bb` base remains the current-fault diagnostic only. Comparing its
0.3.8 generator against the merged 0.3.9 generator would mix unrelated release changes
into the off oracle. This unshipped repair targets 0.3.10; no version bump is made here.

## Verification results

The runner invoked `python -m pytest` inside uv's `--with pytest-xdist` environment,
with `CLAWSHOT_WORKERS=1` and `-n 2`. Only dump invocations received the three approved
dump variables. The final test-only change materializes the two parameter iterators
as tuples; the product and built artifacts did not change afterward.

| Check | Observed result |
|---|---|
| `ruff format --check` and `ruff check`, `jail_keys.py` and its test file, after the last edit | 2 files formatted; lint passed |
| Synthetic jail, key-family and patch callers | 62 passed, 5.44 s |
| Native jail adapters and 16-case joint-resolution matrix | 17 passed, 16.00 s |
| Native shared-registry writer consumers | 3 passed, 66.90 s |
| Final jail-only synthetic rerun, collection deprecation treated as error | 25 passed, 1.05 s |
| Final jail-only dump rerun, collection deprecation treated as error | 17 passed, 15.69 s |
| Option-off whole output tree, seed 290013, approved main versus candidate | **129 files byte-identical**, including spoiler and play note; no normalization |
| Option-on full-world seed, native preparation/fill/beatability/writer | 182 shuffled checks, 26 spheres, 132 resources |
| Controlled current/fixed diagnostic packets | 6 / 7 resources; real-key 04's pack is newly written by the fix |

The first run's two parameter-iterator deprecation warnings were corrected; the final
42 jail cases passed with that warning category promoted to an error. No full synthetic
suite, whole dump tier, sweep, game or headless driver was run by this track.

The controlled current packet's three replacement pouches are identical field-for-field.
Their resolved actor components differ only in the native per-source AI reference and
source-specific pouch reference. Joint resolution of the current family detects conflicting
bytes under the 01 actor parameter path. The fixed family resolves together, and the
actual option-on seed's written packs plus native jail fallbacks expose one consistent
01 definition aligned with the registry. No runtime first-wins or invisible-pickup claim
is promoted from inference by these file checks.

**Option off:** exactly the approved baseline output; no additional Fortress files,
pool changes or access-rule changes. **Option on, 01 replaced:** the repair also writes
02–04 packs that previously could have stayed native, preserving their own actual rewards.
Product code changed only in [jail_keys.py](../../src/clawshot/patch/jail_keys.py).
The [test file](../../tests/test_jail_keys.py) adds 16 synthetic and 16 native matrix
cases and updates the existing inverse oracle. No `resources.toml` entry was added.

**Maintainer decision after the 8 December rows:** the app help and README Known issue warnings remain.
An ordinary-path pass does not retire the warning when the control also passes.
Any future replacement is a separate documentation commit, with old/new wording
approved first, and must state that seeds made before the fix are not repaired.

## Played follow-up — 8 December 2026

**PLAYED by Kareem on Longshot 4.0.0; private test-save readings reported by the maintainer:**

| Row | Build | Guard death flags | Source collection flags | Rupees | Scope |
|---|---|---|---|---|---|
| `FORTRESS-GUARD-FIX-v1` | `881c7d5886dd5772a004e99721c07e01a554629e` | `.XXX` → `XXXX` | `.XXX` → `XXXX` | 29 → 49 | Ordinary guard013 reward passed |
| `FORTRESS-GUARD-NOW-v1` | main `9de2b5369671becdec721d45c04f0f7c1747e8a7` | `.XXX` → `XXXX` | `.XXX` → `XXXX` | 29 → 49 | Same ordinary outcome; fault **not reproduced** |

The guard vector runs 013–016; the source vector runs 01–04. Kareem's reported fixed-row
result: **“Guard drops the key that picks up as a red rupee.”**
The reported control outcome was the same. Thus the repair did not break this ordinary
pickup, but these rows do **not** demonstrate a cure for the reported loss.
Untaken recovery, leave/return, Continue, real-key 04 credit and an adverse cache order
are not separately established by this report. No pack-read order was supplied with it.
The head is a gate-batch **candidate**, not grounds to remove the Known issue warning.

### Could the control have reproduced?

**DECODED:** the initial test save had the other guards defeated and their sources
already collected. The cell modules suppress the corresponding live guards and resting
rewards. Their event-copy creation also depends on the guard having been alive in that
module's current lifetime. Consequently the row did not demand another sibling reward
through a new fight or an untaken restoration before testing 01.

**INFERRED:** sibling-pack inactivity is a plausible reason the control stayed correct.
It is **not** decoded proof that those packs were never loaded: the Banc and event
bindings still name them, and actor creation gates do not specify runtime parameter
preloading/cache policy. In particular, no *mod* line for an unchanged 04 pack cannot
establish that its native pack was absent.

The files therefore do not show that row B **could never** reproduce. It could expose
the collision only if competing member bytes were loaded/reused in the relevant actor
context; the staged state neither guaranteed that prerequisite nor proved it impossible.
It was an ordinary-path check, not a reliable reproducer. The proposed same-session
explanation remains inferred, and the precise missing-payout account is still unproved.

## Discriminating pair design (before play)

Before these rows were played, no reproducer was established. The following was the
design for a probe of the decoded shared-member mechanism, not a guarantee of a
particular runtime result. The actual evidence and limits are recorded below.

Use the approved round-18 once-only fixture's **slot_02**, selected alone: guard016
already defeated, source04 **uncollected**, guards013–015 alive and their sources
uncollected, no keys held/found. Its 04 resting reward can be restored without a fight.
Copy the slot independently for each arm; exclude the profile's later, collected slot.
No new defeat/source flags or baseline edits are needed.

Reuse the played diagnostic packets: 01 is a red rupee, 04 is a real key.
Each arm has a **5 minute 30 second cap** and only **one new fight, guard013**:

1. Start a fresh runtime session at the restored source04 room. See its key-shaped
   reward and **leave it untaken**. This demands a live sibling reward, unlike the
   already-collected baseline used in rows A/B. Do not reopen the cell or collect 04 yet.
2. In the same session, walk to the lower central guard013; beat that guard only.
   No teleport, title/Continue, room-reset workaround or runtime restart between the
   two rewards. The other living guards are not fought.
3. Take 01, or make one hall revisit if it is unseen. Expected correct grant:
   **+20 rupees and no key**. Record model/message and immediate counters.
4. Return to 04 and take it. Expected correct grant: **+1 Fortress held/found key,
   no further rupees**. Do not spend the key; menu-save at the end.

The design originally requested an intermediate checkpoint. Each played row used
**one menu save at the end and no retained middle save**. Per-pickup reports do not
independently establish intermediate saved balances or flags.

| Arm | Input | Interpretation |
|---|---|---|
| C — current control, first | Current packet, fresh selected-slot copy | Under the inferred shared-cache account, 01 or real-key 04 should misgrant according to which definition is reused. A no-credit collected source, a wrong-item grant and an untaken/missing source are distinct observations; record them separately. |
| D — fixed, only if C discriminates | Candidate packet, independent identical slot copy, same sequence | Both source-specific grants must be correct. A normal result alone, without an adverse control result, does not establish the cure. |

Observed load lines and the visible restored 04 are evidence, not a forced cache
publication order or guaranteed resource retention across halls. If **both** current
grants are correct, stop: not reproduced; the simple shared-cache explanation remains
insufficient for this sequence. Do not retry unchanged or silently choose another order.
This probes live resource overlap, not a replay of all four guard defeats.

The pair required no new seed build or edited flag-state baseline. Product code and
the earlier file proofs are unchanged. The following play record supersedes its
pending status; no test, build, driver or game was run to write this record.

## Played paired follow-up — 9 December 2026

**PLAYED by Kareem on Longshot 4.0.0**, with save readings and row-hash comparison
reported by the maintainer:

- `FORTRESS-TWO-REWARDS-NOW-v1`: released `9de2b536` / v0.3.9 code, 10:08–10:14.
- `FORTRESS-TWO-REWARDS-FIX-v1`: `881c7d58` code, 10:48–10:52.
- **One pair, one gameplay order:** 04 lying untaken → beat guard013 → take 01 → take 04.
  Each row used the identical selected round-18 `slot_02` baseline and one menu save
  at the end. There was **no middle save**.

The maintainer's hash comparison found the baselines identical, code differing in
`jail_keys.py` only, and seed files differing in the SmallKey02 and 03 packs, the added
04 pack and the size table. This comparison was reported, not rerun for this record.

| Saved state | IsGet01–04 | CurrentRupee | Fortress SmallKeyNum | SmallKeyTotalNum |
|---|---|---:|---:|---:|
| Shared baseline | `....` | 148 | 0 | 0 |
| NOW autosave, 10:12:32 | `....` | 148 | 0 | 0 |
| NOW final menu save, 10:14:33 | `X..X` | 148 | 1 | 1 |
| FIX autosave, 10:50:41 | `....` | 148 | 0 | 0 |
| FIX final menu save, 10:52:53 | `X..X` | 168 | 1 | 1 |

The baseline had only guard016 defeated; both pre-pickup autosaves had guards013 and
016 defeated. Those autosaves precede either recorded collection; they are not S1.

Kareem's subsequent words, verbatim:
**“I remember the rupee counter incrementing but didn't check it on the menu screen.
FIX: everything as expected.”** The first sentence refers to **NOW** and remains on
record; it must not be rewritten as an observation that its counter never rose.

Three retained FIX pictures show **“You got a red rupee!”** with a key model at the
lower central cell, the pause menu reading **168/500**, and **“You found a small key!”**.
The FIX final saved state matches the predicted combined result.

**Bounded PLAYED result:** a **net 20-rupee loss on released code that the fix does not
show**, in this one pair and this one order on Longshot 4.0.0. This is not attribution
of that loss to either pickup. There is no independently retained intermediate save:
neither “01 never paid” nor “04 removed it” is established, and final totals alone
cannot allocate the individual grants.

**INFERRED:** compatibility with the earlier stream fault and with the decoded
shared-member conflict. The same runtime cause as the stream fault is **not proven**;
cache publication/load order was not forced or established by this pair.
Do not promote the prior source-specific working account to a played mechanism.
No all-orders, all-combinations, repeat/reload or universal-cure claim follows.

No product change or new run accompanies this record. The app help and README
Known issue wording is unchanged; any replacement still requires separate approval.
