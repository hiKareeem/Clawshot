# Round 30 — Short first Master Sword pull

## Scope and provisional decision

Base: `e37819352690a408e1abd4d398669c15c232df90`; branch `r30/first-pull`.
The round overview was absent at intake; the supplied round brief defines this track.
Research uses the supported build `e0f3ccfa`, read-only. Decoded resources and private
research outputs stay outside the repository. No runtime code or game launch.

**Provisional maintainer decision (12 December 2026; Kareem may overturn):**
`skip_first_master_sword_pull = false`, label **Short first Master Sword pull (experimental)**.
Approval covers name, default and wording; gameplay is not approved by static evidence.

A separate Boolean fits the existing Saria bridge handoff better than a `fast_start`
choice: this changes an actual later interaction, not New Game inventory/story defaults.
It must work with any opening preset and never imply starting adult, owning the sword,
completing Forest, or receiving Prelude. Keeping it outside the existing opening choices
also keeps all current presets and opening-settings strings unchanged.

## Premise corrections and previous failures

- First adult Sheik is **two** events, `Dm_TimeTemple_0050` and `_0055`.
  Neither grants a song. Prelude is the later `AllSage:Market_Adult_Field_GetLightPrelude`
  / `Dm_MelodyGet_Shine`, with a separate Forest-completion trigger.
- The pedestal item and Rauru's reward are separate sources. Sword shuffle changes the
  former; dungeon rewards change only the latter's nine-reward assignment.
- [Sword round 19](r19-sword.md#2026-11-20-played-failure-and-native-handoff-repair):
  replacing `DoorOfTime/Event115` with a normal get froze white before adult/Rauru.
  The actual get opens its dialog **before** adding the item. The white-faded boot
  handoff is not a safe dialog boundary merely because it waits 180 frames.
  The approved repair keeps the atomic, silent source receipt and its continuation.
- The same round's second-pull freeze was a different bug: `_0085` restored/waited for
  equipment with no valid sword request. Its played repair guards both creation and
  later restore/wait. A first-pull skip must not alter any repeat-travel movie.
- [Age round 10](r10-agetravel.md#item-1-first-adult-arrival) repaired invisible first
  Sheik under free travel. Presence must span **both** first-arrival events, not end
  after `_0050`. The existing expression uses `_0055` history or Forest completion.
- [Scene round 19](r19-scenes.md#mechanism-proposed-before-broad-edits) supplies the
  house pattern: replace the movie at its **ordinary caller boundary**, register an
  ordinary event with no scene animations/models, read effective grants after earlier
  item patches, retain source histories and resume the native caller tail.
  Merely inserting an item-get call into an animated event is not that pattern.

## Native sequence, re-read from the supported dump

No version-selector override applies to the six named movies or either caller below.
`DoorOfTime_Draw` checks `_0040` history: true pin 0 takes unchanged repeat travel;
false pin 1 starts the first-pull chain. The child pedestal attention module is
`Market_Child_Prefab_e700`, bound to pedestal Hash `1016238122178870176`, with Door
Step06 / AllSage Ready conditions. Door-opening settings patch that admission separately.

| Stage | Native caller and effects |
|---|---|
| Pull | `DoorOfTime/Event141` preloads SageRoom; `Event104` participates Player; `Event99` runs `_0030`; `Event97` reserves **child SageRoom**, boot `SageRoom_MeetGanondorf`. |
| Capture | That boot preloads SageRoom (`143`), plays `_0040` (`94`), waits 180 frames (`186`), atomically gives the pedestal item (`115`), calls the real era-equipment swap (`98`), writes `Sequence_IsChildhood=false` (`103`), reserves **adult SageRoom**, boot `SageRoom_MeetRauru` (`144`). |
| Rauru | That boot preloads Market Adult (`142`), plays `_0000` (`95`) and `_0005` (`101`), reserves **Market_Adult**, boot `Market_Adult_AllSage_Start` (`96`); its caller tail keeps `Recovery` (`102`) and Door Complete (`93`). |
| First adult arrival | `AllSage/Event9` plays `_0050`, `Event0` plays `_0055`; then `Event2` warps to the native final Temple position; `74` and `153` set the two native Bools; `1/18/19` complete Light, start AllSage and start Forest. |

All three scene changes use native `FadePattern=2`; no new destination is needed.
The final Market reservation and final Temple warp are distinct and both matter.
The outer arrival events are ordinary `FlowchartEvent` rows, whereas the movies have
animation/model/movie resources or timeline registrations. This is a RomFS event-data
boundary, not evidence of a need for Longshot-side code.

### Complete explicit grant/state ledger

| Source | Retain |
|---|---|
| `DoorOfTime/Event115` | Exactly one `Weapon_Sword_Master`, direct equip, no get event when sword shuffle is off. When on, its **effective** atomic replacement, no arbitrary direct equip and no dialog; bag/ownership adapters remain authoritative. |
| `Dm_TimeTemple_0030/Event117` | Display only, **not another sword grant**. Its sword caption is omitted with the movie, not turned into a pouch receipt. |
| `Dm_TimeTemple_0030/Event209` | Native Zelda Notes item request, target Master Sword, frame 678. It remains a presentation record, not a grant. |
| `Dm_SageRoom_0005/Event48` | Exactly one effective `GetPouchContentByActorName` reward: Light Medallion or the already-patched Rauru slot. No extra vanilla Light Medallion when moved. |
| `Dm_SageRoom_0005/Event432/433` | Effective reward Notes target (native frame 529) and Rauru NPC-talk count (frame 0). |
| `Dm_TimeTemple_0055/Event252/137` | `HrlField_HasEnteredFirstTime_Adult=true` and Sheik NPC-talk count, frame 0. No item/song add. |
| Six omitted movie transitions | Saved `HavePlayedEvent` Bools for `_0030`, `_0040`, `Dm_SageRoom_0000`, `_0005`, `_0050`, `_0055`. In particular `_0040` gates repeat pulls and `_0055` satisfies the free-travel first-Sheik condition. All six are native file-0 Bool rows, default false; no new saved field. |
| `AllSage/Event74/153` | `Market_Child_Firsttime_GotoAdult=true`; `HavePlayedEvent.NaviHint_Shield_Hylian=true`. |
| `AllSage/Event1/18/19` | `SageOfLight=Complete`, `AllSage=Step01`, `SageOfForest=Step01`, with native progress-action arguments. **Not** Forest Complete or Prelude learned. |
| `DoorOfTime/Event102/93` | Real HP/MP recovery, heart-gauge stabilization and waits; Door Complete. Do not infer either from inventory. |
| Era / equipment | Keep `ReplaceEquipmentForEraChange`, including current ownership guards and the native write timing, then the real childhood=false write. Never fake adult by setting story flags alone. |
| Maps / visits | No explicit map-item or visited-area grant in these six movie graphs, their Effect/Env subtimelines, or the listed serial caller envelopes. Preserve the **same three native Banc reservations**, rather than claim a direct Market hop preserves implicit arrival behavior. |
| Time / weather | No clock/calendar, day/night or persistent weather write in this sequence's audited nodes. Timeline Env files select cinematic palettes/wind/light only. Do not set noon, advance seven calendar years or clear unrelated Field-clock flags. |
| Music | Movies stop gameplay music, start their own scene/medal music and control/stop it; `_0055/Event55` resumes gameplay BGM. Omit unstarted movie music/effects; retain gameplay stop/resume at ordinary boundaries so the Temple soundscape returns, without hard-coding a substitute track. |

The three root timelines and all six Effect/Env subtimelines were decoded, not treated
as missing flowcharts. They contain scene animation, camera/voice/fade, lighting/wind,
effects, rumble and cinematic equipment operations, not additional pouch or challenge
writes. Native actor internals and runtime lifecycle are **not** proved by this audit.
Notes delivery cannot be played on Longshot, which does not connect to Nintendo's app.

### Actor and later-story boundaries

Adult pedestal Hash `7921822793324574197` stays bound to the existing return request.
Native `Market_Adult_Prefab_89da` gates it on Forest completion; free travel already
replaces that attention module without completing Forest. Temple Sheik Hash
`2669233513522124871`, presence group `6012439728933042438`, and later Prelude area
module `Market_Adult_Prefab_edc2` are unchanged. Setting the first-meeting history after
its retained effects preserves the existing free-travel expression, while native
Forest completion and `Market_Adult_GetLightPrelude` remain independent.

Door open/song-only admission, its repaired late child escape/moat order, and fast-start
clock/map initialization stay upstream and untouched. The new cut starts only after
native first-pull admission; it does not broaden logic or supply missing child items.

## Candidate designs and recommendation

| Candidate | Preserved grants/state | Risk / decision |
|---|---|---|
| Speech-only edits or an automatic native movie skip | Leave the state machine but rely on scene-internal skip behavior. | Still leaves long timelines/poses, or assumes unproved skip semantics for grants/parallel callbacks. Does not meet the clean bounded skip goal. Reject. |
| **Staged ordinary caller handoffs** | Keep native SageRoom child/adult/Market travel, atomic pedestal receipt, real equipment/age switch, native final warp/recovery/quest tails. Ordinary replacement events retain effective Rauru grant, Notes/counts and histories. | **Recommended.** Explicitly fade the ordinary Rauru get in before opening UI; never add a get at `Event115`. Fade and music lifecycle still need played proof. Preserve Notes request parameters rather than invent a second receipt or assert screenshots worked. |
| One-hop child pedestal → adult Market | Would have to transplant both sources, equipment, age, all histories/quests/Notes, recovery and final position into a new state machine. | Fewer loads, but removes both native SageRoom arrivals and changes grant context/order. Implicit map/lifecycle effects unproved; highest interaction risk with swordless travel. Reject for this track. |

Implementation must snapshot effective sources **after** reward/sword/item transforms,
leave the raw pedestal receipt in place, and redirect only the first-pull caller edges.
Off must add no transforms, files or serialized setting, and compare byte-for-byte with
the base output for the same seed/settings. No Longshot-side requirement was found.

## Built implementation

`patch/first_pull.py` compiles three ordinary, resource-free events: Pull (gameplay
music stop, native Notes request, history and white fade-out), Rauru (explicit
white fade-in **before** the effective normal reward get, Notes/count/history,
fade-out), and Arrival (Field flag, Sheik count/history, native gameplay-music
resume and fade-in). The other three omitted transitions become history writes
at their existing caller indices. All six native movie registrations remain
available to other callers; none starts along the shortened first-pull arm.

The pedestal receipt and era swap stay in place, including their wait/order and
bag guards. No get-window subflow is inserted there. All three native Banc
reservations, preload requests and final warp/recovery/quest tails remain.
The compiler consumes effective sources after sword/reward/event-model and
existing handoff transforms. Generated event rows follow the Saria ordinary-event
donor; caller and ancestor child-event declarations include the new events.
Synthetic fixtures are invented in code, not copied from the dump.

Approved shared additions are separate lines: the Settings field, Boolean check
and on-only serialization; defaults/catalog entry; CLI flag/mapping; app metadata;
pipeline composition; broad registration recipe and writer coverage. No fill
algorithm, pool, world rules, version, runtime or `pack/resources.toml` change.
All native inputs are already in the existing Event/RSDB working set.

## Verification and limits

Every pytest/build stage used a fresh CIM query (zero player-game processes),
windowless BelowNormal subprocesses, `CLAWSHOT_WORKERS=1`, and pytest `-n 2`
through `uv run --with pytest-xdist`. Synthetic stages unset all three dump
variables; the native stage alone set the supplied RomFS/NUP/layered-dump paths.

| Check | Observed result |
|---|---|
| Scoped Ruff format/check, nine changed Python files | Pass. Initial diagnostics were one long CLI-help line and three fixture-style findings; fixed from their printed locations. |
| `test_first_pull.py`, Settings/app schema, sword Settings, scene handoff, sword and event registration, synthetic tier | **272 passed**. |
| `test_first_pull_dump.py`, scene handoff dump, sword, native tier | **100 passed**. Includes real serialized receipts, both sword modes, all nine Rauru rewards, three Door modes, both equipment-write visibility models, ammo bag guards, unchanged Prelude graph, histories/quests/three map handoffs and repeat-source refusal. |
| Real headless Chromium Settings surface | **1 passed**: default Off, actual On/Off clicks and accepted settings; screenshot `first-pull-option-on.png` viewed. Initial harness click was intercepted by the printed first-run update-consent dialog; corrected by clicking its normal No control, not hiding the dialog or changing product UI. |
| Full output equality, Defaults, option off | Base `e3781935` versus this branch: **128 files compared, zero differing paths**, including **126 RomFS files**, spoiler and play note. Effective settings equal. The default-off key is absent from serialization. |
| Two private on builds, production `make_seed` / `write_seed` | Both accepted by the beatability oracle; **129** and **161** RomFS resources, respectively. Normal sword/native Rauru and swordless/free-travel/shuffled Rauru recipes. |
| Hand-input preflight | Three independent slot-3 baseline copies match all **9** original-file hashes; both complete packet trees match build receipts; off-output parity receipt passes. No game launch. |

The hand recipes intentionally use different Door settings. One proposed A recipe
used open Door, Chest-only shuffle and non-free travel; generation correctly refused
the existing adult-return-guarantee conflict, naming its missing assumed
Ocarina/Saria route. A therefore keeps closed Door and opens it with the library
save's actual three Stones/Time instrument/song. B uses open Door with free travel
already required by its Master Sword shuffle setting, exercising that supported
composition without replaying the Door-opening movie. No guarantee, logic rule or
save field was bypassed. This is not a controlled experiment comparing Door modes;
Door-opening/discovery scenes are outside the shortened-pull option.

**Not run at the original freeze:** whole synthetic/dump suites, NUP/cache-only
generation matrix, sweep, boot/headless game driver or human play. Subsequent
human observations are recorded below; the original automated counts are unchanged.
Focused native decoding is not proof of
runtime fades, scene sound, actor cleanup, UI lifecycle or saved-state timing.
Nintendo Notes screenshot delivery remains untestable on Longshot.
No existing failed played profile was resumed or repaired.

## Original hand rows — at most 14 minutes, skipper-on evidence only

Private hand packet: `hand-v1` (staged outside the repository; its README names
full private input paths, exact source hashes, one read-only preflight command
and load-proof requirements). It contains two private seed outputs and three
unchanged, independent library-save copies; **slot 3 throughout**. No launcher
is supplied: the maintainer stages the packets into fresh Longshot 4 profiles.

Baseline keys in the shared library:
`child-temple-of-time-entrance` for both first-pull arms, and
`adult-temple-of-time-entrance-forest-medallion` for the later-Prelude arm.
The first is child, Door Step05, all six histories false, real Impa send-off
played and neither sword nor Light/Prelude owned. The second is adult,
Forest Complete, first-pull histories true and Prelude unowned.
Their documented helper inventory/debug ancestry is not a new-seed playthrough.
No baseline field is edited. The closed-Door opening/discovery scenes are outside
this option; the shuffled-sword packet separately covers open Door/free travel.

| Row / packet | Minutes | Must see |
|---|---:|---|
| A1 / native sword and Rauru | 3 | Open Door normally, pull; short handoffs, one Rauru window, actual sword and Light reward, adult control/native finish position, pause map and gameplay music; no Prelude and no pre-Forest return. |
| A2 / same arm | 2 | Save/title/Continue and Temple re-entry retain adult/items; no replay or second reward. |
| B1 / shuffled sword and Rauru | 3 | Effective Rauru window once, assigned silent pedestal item once, no extra Light or unowned Master Sword, adult control and no Prelude. Private manifest names the exact diagnostic rewards. |
| B2 / same arm, free travel | 3 | Real child return and repeat adult pull before Forest; no white freeze, free sword or duplicate first-pull rewards; Save/Continue retains state. Native repeat movies are expected. |
| C1 / later-Forest baseline, A's mod | 3 | Native Prelude meeting/lesson and usable song once, not another first pull or either first-pull reward. |

The original ON-only priority dropped C1 first, then A2 if needed. The **OFF
replay plan below supersedes that priority**; C-OFF is not already certified.
Keep every row within its cap. Only teleport/clock tools, if needed;
no age/inventory/story cheats. Preserve exact runtime resource-load evidence
for DoorOfTime, AllSage, Clawshot_FirstPull and both event registries, **plus**
Kareem's visible/control/inventory observations and new private saved state.

The feature remains provisional and default-off on this branch. The original
played evidence below is qualified to Longshot's cinematic skipper **on**.
The later skipper-OFF acceptance records A and C on 4.1.0; the distinct standalone
B/B2 replay profile and the remaining checklist limits are not silently certified.

## Played observations and saved-state diagnosis — 12 December 2026, skipper on

**Configuration correction:** all A/B/C plays below inherited Longshot 4.0.0
`skip_cinematics=true`, as reported by the maintainer after staging. These remain
valid observations for Kareem's actual skipper-on configuration, **not** proof
with that developer setting off. In particular, the reported Prelude lesson is
not certification of an uninterrupted full native movie/lesson with the skipper
disabled. The later correction supersedes any broader interpretation below.

Kareem's corrected report is authoritative: **B did show the same two-line reward
window as A**. Link faces away instead of doing the usual raised-hands item-get
animation; Kareem accepts this presentation, as for the Letter/Lullaby handoffs.
The earlier missing-window interpretation is withdrawn. No presentation repair,
reward-specific fallback, extra grant or runtime change is justified.

| Row | Report and proof boundary |
|---|---|
| A, normal sword/native Rauru, closed Door/free travel off | Kareem passed the first pull: short white transitions through child/adult Sacred Realm, reward, adult Temple control and sword retained after Save/Continue. Copied adult slots 01/03 contain the six histories, native first-adult/Field flags and completed Door/Light with AllSage/Forest Step01. Temple leave/re-entry was not separately described. |
| B, shuffled sword/reward, open Door/free travel on | Kareem saw the assigned reward in the accepted two-line window, adult control, no Master Sword and no Sheik. Copied slots 00/03 and their byte-identical save-work counterparts corroborate the grant and story state below. |
| C, later Forest-complete baseline | Kareem passed the native Sheik/Prelude lesson and received Prelude. No independent C saved-state inspection is claimed here. |
| B2, child return and second adult pull | **Not played.** The new first-pull observations do not certify this previous swordless freeze path, return travel or repeat-source behavior. |

### Pedestal receipt: acquired, intentionally not equipped

Against B's unchanged library baseline, both copied adult slots show the pedestal
reward's ownership Bool changing false → true and stock 0 → 1. The current and
other-era shield fields both name the already-owned Hylian Shield; the new
child-only shield is **not auto-equipped**. The played Door flow's `Event115`
retains `Num=1`, `IsEquipDIrect=false` and `IsGetEvent=false`, as the sword-shuffle
source contract requires. A silent pedestal receipt is expected, independently
of the separate visible Rauru reward. The current adult weapon string is empty,
the other-era weapon is Kokiri Sword, and Master Sword ownership remains false
with stock 0. This is successful receipt, not a missing item or a free sword.

Both adult B slots have `Sequence_IsChildhood=false`; all six omitted-movie
histories true; `Market_Child_Firsttime_GotoAdult` and
`HrlField_HasEnteredFirstTime_Adult` true; Door/Light Complete and
AllSage/Forest Step01. The assigned Rauru reward has stock 1; its displaced native
reward remains absent. Prelude ownership, its scene history and
`Market_Adult_GetLightPrelude` remain false.

### Sheik: both observed outcomes are intentional

A has no free-travel Presence override. Native `Market_Adult_Prefab_7f43`
deletes Temple Sheik only when `Market_Adult_GetLightPrelude=true`; completing the
first meeting alone does not remove him. His persistence after A's Save/Continue
is therefore native, not a lost `_0055` history.

B's loaded adult placement **does** carry the existing free-travel Presence
expression: `not HavePlayedEvent.Dm_TimeTemple_0055 OR ForestComplete`. The
copied state is true history and Forest Step01, so this evaluates
`not true OR false = false`: Sheik is absent so early pedestal return is not
blocked. Forest completion restores eligibility for the separate Prelude scene;
its completion Bool then performs the native deletion. No flag should be forged
to make A and B look alike.

### Load evidence and remaining limits

The copied B log identifies **Longshot 4.0.0**, source `00e873e1`, and actual
staged-mod loads for both event registries (lines 145/146), GetPouchContent (753),
DoorOfTime (1441), Clawshot_FirstPull (1643), adult Market placement (4443) and
AllSage (4646). The loaded helper/shared-get files equal the original private
packet's bytes. A/B's Rauru helper and ordinary-event registrations differ in
their effective reward/Notes target, not in a shuffled-only silent grant path.
Both native rewards have nonempty get-message/caption data and the same normal
window dispatch. Existing automated receipt tests deliberately skip message
rendering and were never presentation proof; Kareem's corrected observation
supplies that evidence **with the runtime skipper on only**.

This diagnosis read only copied results, staged mod resources and native data.
No pytest, build, game launch, played-folder edit or save repair was performed.
The original code stays unchanged. **B2 remains unplayed**, and A/B/C now require
the skipper-off replays below. Unreported re-entry/music/map details are not
inferred from inventory flags.

## Minimal replay plan — `skip_cinematics=false`

The maintainer reports that the updated stager forces this setting off for new
rows. Keep the original ON profiles/results immutable. Use **new private staged
profiles**, the same frozen mod bytes, and fresh copies of the original library
baselines, **slot 3**. Do not use an ON-completed save for a first-pull replay.
Capture the effective `skip_cinematics=false` configuration and Longshot version
in each row's receipt, alongside actual resource loads and the observed result;
do not infer the setting from how short a scene looks. No rebuild, regenerated
seed, game launch or player-profile edit is needed from this track.

| Priority / row | Inputs | Minutes | Required skipper-off observation |
|---|---|---:|---|
| 1 / B-OFF | Existing shuffled-sword/reward packet; fresh child baseline, open Door/free travel on | 3 | First pull completes without the runtime Dm skipper: short native map handoffs, one accepted two-line Rauru window, silent pedestal credit, adult control, no free Master Sword or early Prelude, Sheik absent by the existing Presence condition. Read new private saves for exact stock/ownership and all six histories/quest tails. |
| 2 / B2-OFF, **new**, not a replay | Continue B-OFF's own fresh private profile | 3 | Real child return and second adult pull run their unchanged native movies without automatic skipping; no creation/restore wait freeze, free sword or duplicate first-pull reward. Save/Continue and check persistent age/receipts. This covers the earlier swordless repeat-pull hazard that has not been played in either configuration today. |
| 3 / A-OFF | Existing normal-sword/native-Rauru packet; fresh child baseline, closed Door/free travel off | 3 | Open the Door normally; its opening/discovery scenes may play. The first pull itself stays short, gives one accepted Rauru window and the real sword, returns adult control with native Sheik still present and no early Prelude. Inspect the new saved flags/receipts, not ON snapshots. |
| 4 / C-OFF | Existing normal-sword packet; fresh later-Forest-complete/Prelude-unowned baseline | 3 | Separate Sheik/Prelude scene and lesson complete with no runtime automatic skip, grant Prelude once and return control; no first-pull/Rauru/pedestal replay. This is a later-story compatibility check, not a full Forest playthrough. |

**Minimum request: four rows, at most 12 minutes**, each hard-capped at 3 minutes;
the estimates are unmeasured. A/B/C are configuration replays; B2 is previously
unplayed coverage. Stop an unfinished row as unclear rather than extend the cap.
No additional long native-control run, seed matrix or repeated inventory tour.
Do not drop C as already proved: its earlier ON pass could have depended on the
runtime's own lesson skipping. If time ends early, leave the unplayed OFF rows
explicitly unproved rather than treating ON as their substitute.

### What the ON passes still support

- Under Longshot 4.0.0 with its cinematic skipper enabled: Kareem's accepted
  two-line windows, first-pull control return, A's reported Save/Continue and
  C's reported Prelude acquisition remain valid. They are not withdrawn.
- Copied saves still prove the actual durable ownership/stock, adult state,
  six histories and quest steps reached under that configuration. B's pedestal
  item was acquired without auto-equipping; no Master Sword was fabricated.
- Native Sheik deletion and the packet's free-travel Presence expression still
  explain the observed A/B difference **given those saved flags**. They predict
  the intended OFF outcome; they do not prove that an OFF run reaches it.
- Resource-load evidence remains real load evidence. The independent static
  graph checks, synthetic/native data checks and byte-identical default-off
  output comparison are unaffected by a developer runtime setting.

### Claims not established by the ON plays

The ON passes do not isolate Clawshot as the sole reason the six long movies
were absent, prove that no unintended `Dm_*` event started, establish OFF fade,
camera, get-window/animation or event-wait behavior, or certify the full
uninterrupted Prelude lesson. They also supply no B2 evidence: it was not played.
The runtime's stated exclusion of map transitions and NPC dialogue does not make
these broader claims safe; the chain also contains movie/lesson contexts.
No skipper-off success, timing improvement attributable only to Clawshot, or
runtime-independent gameplay compatibility is claimed until the new rows land.

This update changes documentation only. No game, test, build or staging command
was run in response to the configuration correction.

## Successor on the current base

The successor starts from the recorded first-pull head and merges main `1a30b6f2`
with a merge commit and the assistance trailer, without conflicts. The first-pull
and later-Prelude A/B/C passes remain qualified to Longshot 4.0.0 with runtime Skip
cinematics ON. B's accepted two-line Rauru get is not a failure; OFF and B2 remain
unplayed. App, CLI and settings documentation now say that explicitly.

The separate pedestal-name repair retains the old atomic ownership timing; silence
is not a desired player-facing contract. This successor accepts the canonical Rauru
get or the exact qualified source-local pedestal getter, requiring the latter entry
to exist in the effective pouch flow. It copies that call, its actor, Notes target and
native completion history; it does not replace it with a generic get and lose the
extra source-attributed text. The pedestal compiler runs first. The shuffled/vanilla
pedestal × native/moved Rauru control and the actual compiler operation comparison
passed five synthetic cases; the getter-without-entry case refuses.

Writer auditing now declares the factory, four shared files, eleven base peer pairs,
the generated helper and the common writer's allocation table. The heart-scenes
recipe cannot witness the scene-gifts pair because that branch writes no analyzed
event table; fairy-receipts still requires it. Native profile execution is owed.

The OFF replay recipe uses four logical rows in three fresh profiles: B and B2
share one uninterrupted six-minute session; A and C each have three minutes. A new
row START resets the private baseline, so it must never separate B from B2.
The main-checkout interpreter and shared stager are required; boolean runtime
Skip cinematics false is checked explicitly, never inferred from duration.
The archival packets/baselines and old played profiles remain immutable. Their
earlier off proof was against the old base; a current-base whole-tree off proof is
still owed under the maintainer's lock. No new native run, build, staging or game
result is claimed by this successor work.

Final focused synthetic recheck: **220 cases passed**: 27 first-pull/writer/admission
cases, 117 scene/settings/registration/app callers, 71 sword/bag callers and five
cross-compiler cases including the four-way pedestal matrix. Scoped Ruff format
and lint passed. Each command used one worker and finished below two minutes.
Native marked cases, serial native profiles and current-base output parity were
not run. The file-only replay admission checks pins without staging or claiming
runtime evidence.

## Skipper-OFF A/C acceptance — Kareem, 15 December 2026

**A-OFF and C-OFF: PLAYED PASS**, Longshot 4.1.0, source `4f722ba1`,
with explicit `skip_cinematics=false` in each isolated profile. Frozen packets
and original baselines were reused. This is not a same-version comparison with
the earlier Longshot 4.0.0 skipper-on plays or a new merged-base seed build.

For A, Kareem reported: "Everything as expected, no Prelude, same on reload."
For C: "Prelude scene plays, usable, no extra scenes or repeat. Prelude works."
The actual lesson/usability, absence of extra scenes and A's reload are human
observations, not conclusions from inventory Bools.

Read all three published checkpoints and all three working-save counterparts per
arm; each published/working pair is byte-identical. A's earliest automatic slot is
still child, before either grant; it is not a failed adult result. The later adult
automatic and manual saves have Master Sword and Light reward stock one, both owned,
all six first-pull histories true, Door/Light Complete and AllSage/Forest Step01.
Prelude ownership, get, scene history and area completion remain false. The original
baseline had neither source reward and none of those first-pull histories.

C starts from the documented adult, Forest-complete library baseline, not a new
first pull or a played Forest clear. All its resulting checkpoints newly set
Prelude ownership/get, lesson history and the native Prelude-area completion flag.
Existing sword/reward stocks remain one and earlier first-pull histories remain
set. Song ownership uses the explicit Bool fields, not a nonexistent Int stock.
These are written-state corroboration; capped stock alone cannot count prior grants.

The A log loads both registries, `DoorOfTime`, `Clawshot_FirstPull` and `AllSage`;
its actual maps are child Market, child SageRoom, adult SageRoom and adult Market.
C loads the relevant `AllSage` caller and registries in adult Market. No overridden
file receipt is invented for its unchanged native lesson: Kareem's scene observation
and newly set native flags establish that part of the result.

Checklist limits:

- Exact durations, A's separate pause/map and Temple-music checks, and a deliberate
  pre-Forest pedestal-refusal interaction were not individually described.
- A's reload is explicitly reported; exact menu buttons and an independent
  cold-load trace are not claimed from the saved files.
- C's scene and usable song are explicitly passed; its optional Save/Title/Continue
  step was not reported.
- The standalone shuffled B/B2 OFF profile was not among these plays. The separate
  combined pedestal-notice packet already has its own played child/back repeat
  pass, not a retroactive run of this older standalone profile.
- Native merged writer profiles and current-base off-output parity remain owed.
  Other reward assignments, every opening combination and runtime independence
  are not certified by A/C.

Only this round record changed. No pytest, native test, build, staging, game or
gate lock was run while reading and recording the played evidence.
