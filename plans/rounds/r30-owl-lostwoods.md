# Later Kaepora presentation cuts

## Scope and release baseline

Base: published 0.3.12 plus its site update (`1a30b6f2`). The first commit
removed the Lost Woods arrival/departure presentation. Kareem then approved the
same treatment for the eight remaining scene files, continuing the same series.
The existing `fast_start` choice `kaepora` remains default-off. No new option,
initial preset, logic rule, version or runtime dependency is introduced.

**Published 0.3.12's other later-owl edits were speech-only. This series now
supersedes that policy for all nine files**, not just Lost Woods. The earlier
complete-removal experiment did not ship and is not a dependency. See the
[original conservative audit](r18-story.md#kaepora-audit-and-safe-extension).

## Native trace

`Dm_LostWood_0000` serves Kokiri and Goron arrivals through ten local camera cuts.
Its fourteen omitted speech nodes left the 270-frame arrival wait, animated
shots and flight-away presentation intact. Both child Woods placement files have
no owl; the flow creates its own performer. The separate post-song `_0010`
encounter is already preset skipped by the existing setting and is unchanged.

`Dm_SY_BancChangeArrive` keeps both later-Woods history guards and its
post-courtyard prerequisite. Event names, RSDB bindings, entry names and actor
binding parameters stay native. End-of-event history remains on that native
lifecycle rather than being pre-granted.

The six other forced files have no saved-data, item, quest or clock write in
their own graphs, except Castle's native map/location banner. Their remaining
queries choose dialogue/camera variants, not different saved rewards. The
existing per-map introduction/banner flows are not patched.

### Per-flow removal and retention

Counts below are the read-only native graph/retained-node census, not a claim
that native outputs were built or run. All discarded forced-scene nodes are
audited against presentation-only operations or local calls. All original actor
descriptors and entry names survive; no actor is synthesized.

| Flow | Removed | Kept |
|---|---|---|
| `Dm_LostWood_0000` | 161 camera, dialogue, animation, movement, wait, scene-music and cut-control nodes | Kokiri `Event51` camera return. Goron `Event316` ducking release → `Event287` required arrival fade-in → `Event52` camera return. Local cut entries return directly. |
| `Dm_HrlCastle_0000` | 98 presentation/cut nodes, including owl arrival/departure, forced movement, scene wind start and cinematic environment sound | `Event84`/`104` balanced ducking around `Event13` **native Hyrule Castle map/banner**; `Event64` wagon and `Event81` owl retirement; `Event51` wind reset; terminal `Event53` camera return. No forged map flag. |
| `Dm_HrlField_0030` (Kakariko) | 81 speech, camera, animation, wait, temporary hiding and scene-music/cut nodes | `Event71` terrain recenter, `Event5` native overworld BGM, terminal `Event15` camera return. |
| `Dm_HrlField_0040` (Gerudo approach) | 84 speech/camera/animation/wait and scene-music nodes; includes the 120-frame keep-camera hold and presentation-only quest/history queries | `Event85` terrain recenter and terminal `Event79` native overworld BGM. No camera keep/hold is issued. Valley's separate title/map flow remains untouched. |
| `Dm_HrlField_0050` (Lake entrance) | 105 speech, camera/raycast/distance positioning, animation, scene-music and cut nodes | `Event103`/`104` native Bonooru/Pierre participation; `Event97` overworld BGM; terminal `Event21` camera return. The talk-to ride owl is separate. |
| `Dm_ZoraRiver_0000` | 73 speech, camera, animation, positioning, scene-music/listener setup and cut nodes | `Event71` bean-seller participation; `Event77` owl sound-mode restore; `Event75` normal listener; `Event24` overworld BGM; terminal `Event0` camera return. Parent quest condition unchanged. |
| `Dm_ZoraRiver_0005` | 63 speech, camera, animation, positioning, scene-music and cut nodes | `Event22` bean-seller participation; `Event30` owl sound-mode restore; `Event21` overworld BGM; terminal `Event60` camera return. |
| `Npc_Kaepora_DeathMountainTrail` | Thirteen owl non-choice talks, local mask/Lens speeches `Event17`/`21`/`38`, turn `Event37`, decline animation `Event54`, confrontation/nod call `Event0`; shared mask messages/camera/wait wrapper | Both shortened yes/no offers; every original query/return and saved write (`Event7`, `9`, `19`, `48`, `50`); native initialization/talk/mask/Amiibo state; `Event24` Cucco reset/lottery/clock check; `Event53` preload; `Event8` fade; `Event5` flight; `Event45` **Kakariko** reservation; voluntary Near balloon. |
| `Npc_Kaepora_LakeHylia` | Ten non-choice talks, confrontation/nod calls `Event0`/`39`, decline animations `Event31`/`40`; shared DMT mask presentation through its now-shortened callee | Both shortened yes/no offers; all queries; `Event35`/`37` before-talk writes; `Event15` player participation; `Event30` **actor-ready loading wait**; `Event2` fade; all flight sound/ducking commands; `Event19`/`29` transitions; voluntary Near balloon and stateful DMT mask entry. |

Goron arrival must still fade in: its caller arrives faded out. Camera reset is
terminal, so local cut entries cannot inherit another arrival fade. Castle's
map banner is deliberately kept, not replaced with a Boolean. Native normal
overworld BGM and world/participant cleanup are retained; cinematic BGM starts,
stops, shots and holding waits disappear together.

`Get_StoneOfWater` is not edited. Its native owl continuation uses Boolean case
0 = **true** to reach the `Step02` operation; false has no edge and leaves the
step unchanged. The hand row starts at Step01. No quest writer or late-step guard is changed here.
The first-Field clock/music presets and the released Deku-return repair are
unchanged.

### NPC state without shared camera setup

The generic mask/initialization calls contain real state, so dropping the whole
call would lose flags. No shared flow is patched:

- Ordinary initialization retains the native sleeping/woke/posture gates before
  calling `InitTalk:Sub_InitTalk_Npc` with the existing NPC binding and
  no-turn/no-greeting parameters. Native controller checks, speaker/terror
  handling, HaveTalked, RecentTalk and model-LOD handling remain; player/Navi
  posing, talk-camera setup and its interpolation wait do not. All four native
  posture results, including result 3, must reach initialization and its flag writes.
- A local mask-state entry uses native `NpcCommon:CheckEquipmentMask`, with the
  original four result branches and return values. Initialization remains after
  that check, not before a flag-sensitive query.
- The ordinary-mask, Truth-mask and Amiibo paths retain the native armor checks
  and the appropriate force-mask/force-Amiibo flag writes. Messages, turns and
  the wrapper's one-frame wait are omitted. Existing actor bindings are reused;
  only supported action/query names are appended.
- Presentation-only confrontation calls are removed from both graph edges and
  each entry's callee metadata. Stateful external calls remain.

Native dialogue-selection/availability branches are not replaced with new
unconditional travel access. Presentation waits disappear; actor-readiness and
transport/minigame waits are not mistaken for disposable presentation.

### Flights and destinations

`Dm_DeathMtTrail_0030`/`0035` and `Dm_LakeHrl_0010`/`0011` are not modified.
Their actual flight cameras/animations stay: the player chose to travel.
DMT still reserves `KakarikoVillage_Child`, `FromMountainTrail`, with its native
landing event. Lake still uses its native Hyrule Field / Market-approach landing,
not a new destination inside Market. Decline, first/repeat, special flags and
native load/fade/audio sequences stay on their original branches.

## Review corrections and current verification

Review blocked `d381ad55`: native `InitTalk` Event100 sends posture results
**0, 1, 2 and 3** to Event99, but the replacement and its fake reference model
both omitted result 3. The production dispatch now includes all four.

The guessed schedule eligibility model and its self-confirming six-case test
were removed. The replacement oracle reads the actual native `InitTalk` flow,
normalizes query parameters, case labels and destination queries, and compares
that graph directly with the synthetic replacement. Its input domains come from
the native cases, not from the replacement or a copied native fixture. All
sixteen raw result combinations run through both Talk and Mask_All, checking
HaveTalked/RecentTalk and absence of presentation.

The synthetic Boolean model was also corrected to **0=true, 1=false**. The
repeat-offer fixture's labels now use that convention. River test expectations
and hand rows 6/11 were swapped: true reaches the native Step02 operation;
false leaves the step unchanged. No `Step_Get_StoneOfWater` writer is edited;
late River progression protection is separate work.

After the final source edit:

- Focused synthetic tests, `-n 2 -m "not dump"` on `test_owl_skips.py` and
  `test_owl_presentation.py`: **60 passed**. The six guessed schedule cases are
  replaced by the actual-flow oracle below, not re-pinned.
- Authorized focused native tests, `-n 2 -m dump`: **10 passed** — all nine
  original scene parameters plus the new native-derived schedule oracle.
  Native scene transformations and read-back contracts now ran successfully.
- Scoped Ruff format/check: **passed**, both touched Python files.
- Fresh player checks returned `foreign=0 mine=0 all=0` before each test run.
  Runs were serial, BelowNormal, windowless, `CLAWSHOT_WORKERS=1`. Synthetic
  dump variables were unset; native variables were set only on its command.
- The earlier read-only node/declaration audit and presentation-callee metadata
  regression remain part of the series.

At source freeze, the author had not run a seed/installable-mod build, compiled
build, full gate, timing, boot or game, and had taken no lock. A maintainer later
built and staged the narrow treatment/control packet recorded below. No new
resource entry, setting/default change or version bump was made.

Off behavior is covered at transform selection and synthetic behavior, not by
full seed byte comparison. Native graph/oracle tests alone do not prove runtime
presentation or saved-history completion. The played result below supersedes
that unplayed status only for the stated Goron-side Woods case.

## Original broader hand checklist

The original **OWL-PRESENTATION** source/checklist bundle covers the remaining
scene branches below. It was not itself a generated mod. The newer narrow
**OWL-ROUTE-V3** treatment/control packet supplied the played Goron-side result;
it does not establish that every original row was played. Do not use the old
complete-removal experimental mod.

Use Longshot 4.1.0, supported game 1.1.1, `skip_cinematics=false`, only the repaired
mod, private baseline copies and slot 3. Stage actual pre-trigger positions,
prerequisites and fresh target histories before hand time. Field checkpoint
copies are not themselves ready-made pre-entry fixtures. Castle must start in
Market before its first entry, not at post-scene Malon.

**Every row is capped at one minute: nine core minutes, thirteen minutes with
all optional rows. If row 1 fails, stop the entire packet immediately.**
Stop an individual row as unclear if its staging or full native flight cannot
fit its cap; never silently spend extra time.

| Order | Row | Must see within its minute |
|---|---|---|
| 1 | Lost Woods — Kokiri | No intro/outro, dialogue or forced walk; normal control/camera/map/music. Leave/re-enter without a repeat. **Failure stops all rows.** |
| 2 | Castle first arrival + re-entry | Enter from actual Market; native Castle map/banner works without the owl movie. Return to Market and enter again: no crash or replay. |
| 3 | Kakariko approach | No owl movie; normal world/control/music and history completion. |
| 4 | Gerudo approach | No owl movie or camera hold; normal music. Walk far enough for the separate Valley title/map trigger. |
| 5 | Lake entrance | No entrance owl movie; native Lake title/map still works. Not the ride owl. |
| 6 | Zora first, MeetImpa=true | No owl movie; from the first-encounter Step01 baseline, native continuation reaches Step02. No stuck quest or black screen. |
| 7 | Zora second | No owl movie; normal river camera, listener/audio and control. |
| 8 | Summit ride | Short yes/no; decline, talk again, accept. Native flight remains and lands in Kakariko. |
| 9 | Lake ride | Short yes/no; decline, talk again, accept. Native flight remains to the Market approach. |
| 10 | Optional Woods — Goron | No owl movie; required arrival fade opens and control/history finish normally. |
| 11 | Optional Zora first, MeetImpa=false | No owl movie; existing quest step stays unchanged. |
| 12 | Optional mask/Lens ride interaction | No shared mask camera/speech delay; state remains usable and the native offer/decline path works. Stager checks private flags afterward. |
| 13 | Optional Lake repeat ride | Short repeat offer; decline/accept and native repeat travel still work. |

Drop optional rows first in this order: **12, 13, 10, 11**. Their skipped branches
then remain synthetic/static-only, not hand-proven. Drop no core row without
marking its scene unplayed.

The stager captures the appropriate mod-load line for each flow and private
saved histories/state after each arm. Setup, loading/shaders and prerequisite
story scenes are outside the hand timer. Runtime cinematic auto-skip ON is not
evidence for this OFF packet.


## Played result — Goron-side Lost Woods, 14 December 2026

**PLAYED PASS**, reported by Kareem through the maintainer, on Longshot 4.1.0:
the treatment used **`e14cdb07f3d71b1b7804428a68a4422d2fa0b003`** and the
control used main **`1a30b6f28d47d2cf33ebda06e4227f2cdc47f91a`**.
Both arms used existing `kaepora`, isolated private slot-3 copies of the same
natural child Goron City checkpoint, and the route-v3 checklist prescribed
`skip_cinematics=false`. The checkpoint already held Din's Fire and full magic,
with the wall closed and both later Woods encounters unplayed. No item, stock,
quest, position, age, wall or owl-history flag was edited.

| Arm | Reported observation | Result |
|---|---|---|
| Treatment, row 30 | **Corrected report:** lit Deku Stick fire ignited the wall's Bomb Flowers and opened the wall, not Din's Fire. Crossing into Lost Woods showed no owl at all; returning through the tunnel showed no owl. | PASS for the Goron-side presentation removal and repeat approach; child stick ignition PLAYED. |
| Main control, row 31 | **Opener unreported.** Arrival and fly-away presentation remained, with no dialogue. | Expected legacy contrast. |

Rows 21/22 were **BLOCKED**, not failures or passes: their earlier checkpoint
could not open the wall. The Bracelet-only/flower-carry recipe was withdrawn:
the child wall's flowers cannot be picked up. Route-v3 prescribed Din's Fire,
but Kareem used lit Deku Stick fire in the treatment. The control opener is
unreported; the treatment/control code pair stayed unchanged.

This is a reported hand result, not an automated game run by the author.
No independent private saved-flag/log read-back was performed for this record.
Save/Continue was not explicitly reported and remains unconfirmed. Kokiri-side
arrival, the other forced scenes, ride-offer branches, masks and quest-side
effects are not newly certified by this pair. Child stick ignition of the wall
flowers is now played, rather than an open logic question.
