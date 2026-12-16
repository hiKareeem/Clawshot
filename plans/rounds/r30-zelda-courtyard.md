# Round 30 — short Zelda courtyard sequence

## Scope and decision

Research target: supported build `e0f3ccfa`, normal child courtyard arrival through Impa's Field send-off. Keep the Egg, Talon and guards, both original check identities, the assigned rewards, and the existing logic route. No starting rewards, stealth removal, runtime changes or version bump.

**Provisional maintainer decision, 12 December 2026 (Kareem may overturn):** `skip_zelda_courtyard = false`; label **Skip Zelda and Impa sequence (experimental)**. Help: complete the normal courtyard arrival with its two assigned checks and Impa's Field send-off; does not skip Egg/Talon/guards or grant starting items. The implementation must stay easy to move between settings surfaces.

**Played status:** Z1–Z3 **PLAYED PASS with `skip_cinematics=false`**, Kareem,
15 December 2026, Longshot 4.1.0. The earlier 12 December Longshot 4.0.0 skipper-on
passes remain valid historical evidence. The new OFF observations and checklist
limits are recorded below; they do not certify every runtime or reward assignment.
Optional Z4/Z5 remain unplayed. The option remains provisional and default off.

Premise corrections:

- Zelda's Letter is currently fixed, not shuffled (the established trade-item policy). Its stable check is still retained; never manufacture a second Letter or release it into the pool.
- `Met Child Zelda` already means the completed lesson **and accepted Field send-off**, not initial contact. No new event or reachability shortcut is required for this duration-only replacement.
- The round overview was absent at the starting revision. The supplied round brief and shared rules govern this track.

## Earlier attempts

[Round 18's withdrawal](r18-story.md#023-withdrawal-after-the-experimental-opt-in-play): native Skip wrappers around linear speech retained the choices and grants, but Kareem saw Skip overlap Conversation Log and a fade around one box rather than a speech. This failed the feature goal, not an observed item-loss bug. `skippable_story=true` remains refused; this proposal does not revive that setting or reuse its mechanism.

Design commit `763cfcfb` proposed **startup** precompletion: spent Egg, starting Letter and Impa's actual assignment, bypassed Talon/guards, new pool/search/source accounting, compensation for the suppressed Field owl, and post-Gohma rewind guards. It was design only. Those broader policy and logic changes are unnecessary for a skip that starts at the real courtyard trigger.

[Round 14 story](r14-story.md#native-trace), [quest steps](r14-steps.md#decision-refuse-unpaired-advanced-logic-settings), and [round 25 security](r25-qol.md#c--child-courtyard-security-not-child-zelda-skip) distinguish successful story completion from stealth suppression. Neither the old unpaired `skip_child_zelda` logic flag nor disabling courtyard guards implements this task.

## Fresh native trace

Static, read-only decoding of the current supported RomFS; game-derived trees and research scripts remain outside the repository. Active-flow lookup confirms the unversioned files below are effective. An external, unmodified AINB decoder was used only for research; no decoder code or decoded tree enters this repository.

### Trigger, cinematic chain and rewards

- `Banc/HyruleCastle/HyruleCastle_Static.bcett.byml.zs`: requester Hash `9854201107877740182` names `HyruleCastle_Goto_HyruleCastle_MeetZelda`. `HyruleCastle_Prefab_941f` nodes 2/3 require exact castle `Step04` and Player contact; node 5 deletes its area at castle `Complete`.
- That registered event invokes `Goto_HyruleCastle:Goto_HyruleCastle_MeetZelda`, before any scene context. Native entry begins `Event157`, participation `Event138`, rolling/fade/unequip/camera and anchor setup, then `Event216`.
- Native order: `Dm_HrlCastle_0030` → Zelda's talked flag (`Event53`) → `0035` → movie `0045` → `0050` → `0060` → castle `Complete` (`Event30`) → Door `Step01` (`Event32`). `0040` is not the requested movie: `0045` has a movie-synchronized timeline and the normal parent flow.
- **HC Zeldas Letter:** `Dm_HrlCastle_0050/Event59`, `Dm_SY_GetInEvent:GetInEvent_Zeldaletter`, effective `ActorName`. The nested grant is `Dm_SY_GetInEvent/Event124`, one actual pouch add. Letter remains fixed today; read the effective source rather than hard-code its vanilla reward.
- Door `Step01` assigns Impa's challenge schedule. Its talk calls `DoorOfTime:Step01_Npc_Hylia_Impa_Child_Talk`, then `Dm_MelodyGet_Zelda`.
- **Song from Impa:** `Dm_MelodyGet_Zelda/Event111`, `GetPouchContent:GetPouchContentByActorName`, effective assigned `ActorName`. `Event188` also records the native Notes talk count. A shuffled reward must not implicitly learn Lullaby or create an extra ocarina.
- The separate after-lesson talk offers escort. Acceptance reaches `DoorOfTime/Event124` (the AreaOut alternative uses `Event131`), reserving `HyruleField_Child` with boot event `HyruleField_DoorOfTime_SendOff` and native start identifier `DoorOfTime_MeetImpa_EndPos`.
- That boot event runs `DoorOfTime:DoorOfTime_SendOff`: participation `Event65` → `Dm_HrlField_0020` (`Event10`) → close dialog `Event91` → Door `Step02` (`Event7`) → Fire `KakarikoVillageNpc` (`Event62`). Existing Clawshot composition restores missing arrival state, clears the first-light override, recounts stones and guards Fire progress; retain that effective tail, not a second implementation.
- Field movie `Dm_HrlField_0020/Event2` places Player at approximately `(1.01, 150.14, 64.90)`, yaw 0. Later Player actions turn/look and use non-animation-driven poses, not another position warp. Reusing the native warp preserves the send-off position without running its speech or Impa departure animation.

### Effects that must survive, and effects deliberately not invented

| Domain | Native effect / preserved contract |
|---|---|
| Items/checks | Letter source once; Impa source once, each with its effective assigned actor and normal pouch grant semantics, including heart healing. Neither check moves to another region or becomes a starting item. |
| Castle / Door quests | Castle `Complete`, then native forced Door `Step01`, followed by effective send-off `Step02` and its existing forward-only/recount behavior. Never set Door `Complete` to imitate completion. |
| Fire quest | Keep effective `Event62` and its existing guard. Do not open Kakariko's gate, consume the Letter, award a shield discount or complete Fire/Water/Forest. |
| Histories | Credit the five omitted castle events `0030/0035/0045/0050/0060`, the Impa lesson, and the Field send-off only as their replacement completes. The enclosing courtyard event retains its engine lifecycle. Do not credit the later escape, moat, Song of Time, first adult arrival or Prelude. |
| NPC / Notes | Retain Zelda's actual `Event53` talked action; preserve lesson `Event188` Notes count. Challenge schedules change through the original quest writes. Do not forge later optional Zelda conversations or Water's Impa meeting. |
| Optional dialogue state | `0050`'s lore-repeat helper cycles `Hylia_Zelda_ThatsallTalk_Int` 0–3 according to optional answers. There is no unique successful-route final value; bypassing those optional repeat conversations leaves it unchanged. This is not quest completion or a reward. |
| Position / map | Keep the native castle-to-Field reservation and reproduce the Field movie's Player warp. No location banner/map-visit write occurs in the replaced meeting/lesson/send-off graphs. The actual approach, castle/owl visit and Field arrival remain their existing routes; no unvisited map is pre-unlocked. |
| Time of day | No `EventTrigger_SetTime` occurs in the replaced scenes. Preserve time instead of forcing noon (noon's setter belongs to the later escape). Existing send-off tail supplies A=`HyruleField_ArriveEntrance`, S=send-off history and clears `HyruleField_ChangeENV` when needed. Do not touch the first-adult hold. |
| Music / presentation | `0030` starts its own scene BGM and the lesson stops in-game BGM/starts a finale jingle. These cinematic-only requests are omitted with their scene contexts. Field's normal music/clock behavior must be observed after the retained transfer. Timeline nickname cards, voices, camera, wind/cloud overrides and poses are presentation, not explicit quest/data writers; their engine-managed UI behavior is not established by static decoding. |

The native castle/lesson/send-off history fields and Zelda's talked flag are saved Bools with default false, reset 8, save-file 0. The lore-repeat counter is a saved Int with initial 0. Quest enum spellings were checked against the current GameDataList, not inferred from the N64 game.

## Candidate designs and recommendation

| Design | Items, flags and placement | Risk / decision |
|---|---|---|
| A — caller-boundary replacement at actual courtyard arrival | Two short ordinary item grants from effective source nodes; retain native castle/Door writes, talked/Notes effects, scene histories, native escort transfer and effective send-off tail; reproduce Field placement. No starting state or logic changes. | **Selected.** Proven Saria-style normal-event boundary, not a get injected into a cinematic fork. Must verify registry preloads, distinct source-once handling, boot fade/control, music, clock and reload in game. No Longshot-side code identified. |
| B — shorten each native scene in place | Same two checks and native outer quest/transfer chain; surgical presentation cuts across two timelines, movie, dialogue graphs, lesson and send-off. | More cuts and parallel animation/resource contexts. The withdrawn speech skip already shows that nominal Skip support is not the desired experience. Can still hang poses or leave fades/music active; not preferred. |
| C — startup precompletion, as in `763cfcfb` | Starting Letter and actual Impa item; castle/send-off/time state from New Game, spent Egg, Talon/ranch state, source accounting, post-Gohma/Field-owl compensation. | Changes route, logic, pool provenance and native initialization; exceeds this task's named courtyard boundary. Requires separate product approval. Not implemented. |

### Separate Boolean versus `fast_start`

A `fast_start` choice fits the UI grouping of story conveniences, but existing choices are primarily New Game defaults/flow edits, and adding this one requires seed-specific effective gift grants. `skip_saria_farewell` is the closer independent-Boolean precedent: actual source arrival, optional whole-scene handoff, no initial-state precompletion. Prefer the approved Boolean now. Keep the patch builder independent of its setting name and call it from one composition point so a later switch to a `fast_start` choice remains mechanical, without changing the grant or logic contract.

### Composition boundaries

- `intro`, house `saria`, Mido/tree and forest-exit choices retain their own meaning. No new initial GameData merge or conflict with Kaepora's castle `Step02`: the skip runs later at actual `Step04`.
- Kaepora on/off and Saria farewell on/off must compose; do not suppress additional owls, alter Field banner defaults or consume RNG.
- All Door modes retain A/S gating. `open` is not permission to open before send-off; `song_only` still needs its song/instrument; `closed` retains its normal stones, Time Ocarina and song. The skip supplies the actual send-off, not an exception.
- Keep `Met Child Zelda`, `Time Flows`, Saria's source prerequisites and the rejected legacy `skip_child_zelda` logic override unchanged. No placement, pool, check identity or source reachability changes are intended.

## Implementation and verification

`patch/zelda_courtyard.py` composes after ordinary scene handoffs. It reads effective
source rewards, uses the existing ordinary-grant compiler with independent Letter/Impa
source guards, keeps Zelda's talked action, and returns through the native escort
reservation. The Field boot replaces only its movie transition with the native Player
warp and completed-send-off history, then rejoins the already composed clock/recount/
Fire tail. No item-get window runs inside that arrival boot.

The courtyard track proposed this boundary and independent Boolean; the maintainer
approved both provisionally. The builder has no dependency on the public option name.
`Settings.as_dict()` omits the new field when false, preserving existing serialized output.
The new option has CLI on/off forms, CS1 replay and an app control. Legacy
`skippable_story=true` and the unpaired logic-only `skip_child_zelda=true` remain refused.

| Check after the final source edit | Observed result |
|---|---|
| Scoped `uv run ruff format --check` and `uv run ruff check` on the seven touched Python files | Both passed |
| `uv run --with pytest-xdist pytest -n 2 -q --maxfail=1 -m "not dump" tests/test_zelda_courtyard.py tests/test_settings.py tests/test_app_schema.py tests/test_event_registration.py tests/test_scene_handoff.py` | 196 passed |
| `uv run --with pytest-xdist pytest -n 2 -q --maxfail=1 tests/test_zelda_courtyard_dump.py tests/test_scene_handoff_dump.py`, with the three native-input variables set only for this command | 142 passed |
| Whole disabled output versus archived main `e37819352690a408e1abd4d398669c15c232df90`, same private recipe and settings | 199 files byte-identical; zero added, removed or changed, including compressed RomFS, spoiler and play note |
| Enabled versus disabled output, same private recipe | Placements and spheres identical; one helper added, two caller flows/two event registries/size table changed; only spoiler settings provenance differs outside RomFS |
| Explicit diagnostic song exchange, admitted through production placement replay and checked by the beatability search before writing | 240 shuffled checks retained; 24 beatable spheres; 200 output files |
| Actual headless Edge Settings surface, isolated preferences and empty private seed roots | Off initially; explicit On button selects On; both screenshots inspected |
| Private headless driver Python/shell/JSON syntax and staged input copies | Passed; driver itself not run |

Every pytest/seed stage used a fresh successful player-process query with zero games,
`CLAWSHOT_WORKERS=1`, windowless processes and BelowNormal priority. Runs were sequential
within this track. No full synthetic suite, full dump gate, NUP matrix or seed sweep was run.
No game, launcher, headless runtime or viewer was started.

The first synthetic run stopped at a printed EVFL serialization error: its invented
position used a Python list instead of `evfl.FloatArray`. The fixture and its comparison
were corrected; native decoding/compilation and the replacement synthetic run passed.
Scoped lint also required an explicit non-strict zip for the native-prefix comparison.
The first browser probe clicked the switch container rather than its explicit On button;
the printed control state and native click-handler code identified that probe error.
The corrected explicit-button probe passed without a product change.

Screenshots, relative to the private evidence packet: `ui/courtyard-off.png` and
`ui/courtyard-on.png`. Decoded research, saves, logs, generated outputs and proof manifests
remain private, not in this repository.

### Shared additions

- `generate/fill.py`: Boolean field, validation and enabled-only serialization.
- `data/settings.toml`: default false; `app/settings.toml`: approved label/help.
- `__main__.py`: explicit on/off option and mapping.
- `patch/__init__.py`: one optional composition point.
- `tests/test_event_registration.py`: enable the option in its existing broad recipe.
- `docs/settings.md`: provisional, default-off help written before the played acceptance below.

**No `pack/resources.toml` entry was added.** Existing event-flow patterns and event tables
already cover every production input. New tests are synthetic plus supported-dump
caller/grant/registration oracles, not extracted fixtures.

## Played acceptance — Kareem, 12 December 2026, runtime skipper ON

The maintainer relayed **Z1–Z3 PLAYED PASS**. Both supplied runtime logs identify
**Longshot 4.0.0, source `00e873e1`**, and start from the isolated courtyard slot 3.
The maintainer subsequently established that every staged arm inherited
**`skip_cinematics=true`**, also Kareem's actual play configuration. Longshot's developer
setting automatically shortens `Dm_*` cinematics after a fade-in grace period, while
leaving map-transition events, ordinary NPC dialogue and the title screen alone.
The existing passes are therefore configuration-qualified, not withdrawn and not
evidence of behavior with that developer setting off. No game, launcher or viewer
was started by this track.

Both fresh arms used the library baseline named `child-castle-courtyard-zelda`,
copied privately, **slot 3**. Its pre-play qualification showed child castle Step04,
Door NotReady, all meeting/Letter/lesson/send-off histories false, Fairy stock 1,
Time stock 0, and the tested song flags false. No save edit was used.

| Row | Planned minutes | Named private input | Played status and reported evidence with `skip_cinematics=true` |
|---|---:|---|---|
| Z1 | 2 | `candidate-on`, pristine courtyard baseline, slot 3 | **PLAYED PASS.** Kareem reported all scenes/dialogue skipped, Letter and Lullaby granted, and arrival outside at the usual Impa send-off location: “Wow, this is perfect”. |
| Z2 | 2 | `assigned-song`, separate pristine baseline, slot 3 | **PLAYED PASS.** Kareem reported the same shortcut with Letter and Requiem. The result save confirms Requiem owned and Lullaby absent. |
| Z3 | 3 | Z2's isolated result, same packet/profile | **PLAYED PASS.** Kareem confirmed everything remained after Save/Continue, no repeats, and time passing after the skip. The log also records Market entry and return to Hyrule Field. |
| Z4, optional | 2 | Z2/Z3's result, same packet | **NOT PLAYED.** Closed Door refusal without its normal requirements. |
| Z5, optional | 3 | Z1's result, same packet | **NOT PLAYED.** Kakariko guard's Letter acceptance, consumption and gate opening. |

The original cap was 12 minutes, each row 1–3 minutes; Z4 then Z5 were the first
optional drops. These are planning estimates, not measured play durations or a measured
arrival-to-control time. The assigned-song arm is the disclosed reciprocal exchange
between two song sources, not a claim about ordinary seed RNG or a player's seed.
No check or pool item was removed.

### Runtime loading proof

Read-only inspection of the supplied logs found each changed resource loaded from its
own isolated staged mod, not merely a native file with the same name:

- Native-assignment arm, `longshot_log.1.txt`: event registries at lines 145–146,
  `Goto_HyruleCastle` at 940, `Clawshot_ZeldaCourtyard` at 1258 and `DoorOfTime` at 1259.
  Map records show castle at 1232 and child Field at 2121.
- Other-song arm, `longshot_log.txt`: registries at 145–146, `Goto_HyruleCastle` at 945,
  `DoorOfTime` at 1208 and `Clawshot_ZeldaCourtyard` at 1286. Map records show castle at
  1186, child Field at 1764, child Market at 3217 and child Field again at 3465.

Both headers identify the runtime version at line 3. Logs, saves and private path
manifests remain outside the repository; no decoded game/save data is committed.

### Saved-state checks

Read all six supplied `progress.sav` snapshots: the native arm's slot 3 in `save` and
`save-work`, and the other-song arm's slots 0 and 3 in both directories. They represent
three distinct file contents. Each saved/working counterpart is byte-identical, and
every snapshot has the expected post-send-off story state.

| Saved field | Native-assignment arm | Other-song arm |
|---|---|---|
| `Step_Goto_HyruleCastle` | Complete | Complete |
| `Step_DoorOfTime` | Step02 | Step02 |
| `Step_Get_StoneOfFire` | KakarikoVillageNpc | KakarikoVillageNpc |
| `IsGet.Item_ZeldaLetter` / Letter stock | true / 1 | true / 1 |
| `IsGet.Item_Melody_ZeldaLullaby` | true | false |
| `IsGet.Item_Melody_SpiritRequiem` | false | true |
| `HyruleField_ArriveEntrance` / send-off history | true / true | true / true |
| `HyruleField_ChangeENV` / first-adult hold | false / false | false / false |
| Fairy / Time ocarina stock | 1 / 0 | 1 / 0 |
| `Npc_Hylia_Soldier_003_GateOpen` | false | false |

All six snapshots also retain child age, the enclosing courtyard event history, all
five castle scene histories, the Impa lesson history and Zelda's talked flag as true.
The Letter remains an actual one-stock item; the other-song arm has no bonus Lullaby.
These save reads support the played persistence report, not an independent measurement
of how many get windows appeared or how fast the sequence completed.

### What the ON passes support

The observed absence of long scenes/dialogue, both tested reward assignments, the
return to the Field with control, Save/Continue persistence, no repeats and advancing
time remain valid **with the runtime skipper on**. The loaded-file evidence, Market
out-and-back log and all saved-state checks above remain evidence from that same
configuration; they are not invalidated by learning the setting value.

They do **not** isolate which presentation shortening came from Clawshot versus
Longshot, nor prove that an otherwise visible `Dm_*` event, animation wait or fade
would complete correctly when Longshot does not auto-skip it. The runtime setting's
ordinary-dialogue exception does not remove this confound: dialogue inside the
`Dm_*` story events can still be part of the automatically skipped event. Do not
advertise standalone OFF-config scene/lesson/send-off correctness from these plays.

The static patch dispatches its ordinary `Clawshot_ZeldaCourtyard` helper at the real
arrival and replaces the Field movie transition with the native warp/state tail.
The native graph/grant tests and disabled-output identity proof remain unchanged.
**[INFERENCE]** This design should not need Longshot's cinematic skipper, but neither
those static tests nor the ON-config gameplay establishes its OFF-config runtime behavior.

### Minimal replay with `skip_cinematics=false` — 7 minutes

This is the pre-play replay plan. The later OFF acceptance below supersedes its
unplayed status and the earlier missing music/song-response reports, not its
remaining measurements or optional checks.

Replay only the two reward arms and the other-song arm's continuation, not the long
native sequence, another ON control or optional Z4/Z5. No new seed, placement, save edit
or product code is needed. The stager now forces the developer setting off for new rows.

Before each fresh row, the maintainer must verify the **effective**
`skip_cinematics=false` in that isolated staged profile and retain its configuration
evidence alongside the new log. Keep Longshot 4.0.0/source `00e873e1` and the existing
packet contents pinned for a runtime-setting-only comparison; record any unavoidable
runtime/source difference rather than silently treating it as the same comparison.
Do not change Kareem's real play configuration.

Z1-OFF and Z2-OFF each restart from a separate pristine copy of the original courtyard
baseline, **slot 3**, not a post-play save whose completed histories would bypass the
test. Z3-OFF uses only the new Z2-OFF result and keeps the runtime setting false through
Save/Continue. Use ordinary get-window dismissal, not manual cinematic Skip.

| Replay row | Minutes | Input | Required OFF-config observation |
|---|---:|---|---|
| Z1-OFF | 2 | Unchanged `candidate-on` packet; pristine courtyard baseline, slot 3 | Actual courtyard arrival, Letter and Lullaby once, no long Zelda/movie/dialogue/lesson/send-off sequence, usual Field position and returned movement. Record actual arrival-to-control time. |
| Z2-OFF | 2 | Unchanged `assigned-song` packet; separate pristine baseline, slot 3 | Same short arrival with Letter and Requiem, no bonus Lullaby, correct Field position/control. Check the learned song and its note response, declining the warp. |
| Z3-OFF | 3 | New Z2-OFF isolated result/profile | Save/title/Continue with the developer setting still false; items persist and no gets/story repeat. Market out/back, Field clock advance, normal daytime music and pause-map opening. Record each observation separately. |

These are bounded, unmeasured estimates; total 7 minutes, each row 1–3 minutes. If a row
does not finish within its cap, retain the actual observation and the uncompleted checks;
do not count them as passed or retry unchanged. Z4/Z5 stay optional and unplayed.

For OFF acceptance, retain fresh `mods:` loading proof for both callers, the helper and
event registries; the old ON logs cannot certify the new run. Read the new isolated
result saves for the same castle/Door/Fire steps, A/S/hold flags, source histories,
one-stock Letter and correct song/no bonus song documented above. Saved flags alone
do not prove the developer setting was false or the visual sequence was skipped.
No OFF row is staged or played by this track yet. The frozen 3.2.0 driver is unchanged
and is not an OFF-config Longshot 4 test.

### Remaining limits

Z4/Z5 remain unplayed, not failures. Field music, pause-map opening and an actual
played Requiem note response were not separately described in the relayed observations;
do not infer those individual confirmations from the overall Z1–Z3 pass. The reported
clock advance is Kareem's observation, independently consistent with the saved A/S and
cleared hold flags. Other Door modes, missing-ocarina states, non-song Impa replacements,
later story continuations and nickname UI internals retain their previously stated
static/native coverage rather than new human-play claims.

The separate guarded `headless-v1` driver remains **unrun**. It is still a Longshot
3.2.0 diagnostic, not the source of these Longshot 4.0.0 played results. The post-play
update changes only this round record: no product code, defaults, version, generated
packet or frozen driver was changed; no pytest, build, gate or game run was repeated.
The feature stays default off, with merge/release decisions left to the maintainer.

## Successor integration and OFF replay handoff

A successor from `bf79f052` merged main `1a30b6f2` with `--no-ff`, retaining both
sides without conflicts. This brings in the 0.3.12 source and its Light Arrow
Cutscene guard; it does not rebuild or retroactively qualify the old played packet.
The app help and settings guide now state the actual evidence: both reward arms and
Save/Continue passed with Longshot's cinematic skipper **on**; skipper-off is unplayed.
No courtyard writer, source guard, pool, logic, default or serialization was changed
by the takeover.

The three OFF checks remain 2 + 2 + 3 minutes. The replay recipe uses the original
hash-pinned packets and pristine private baseline. It stages two isolated profiles:
Z1 independently, and Z2 followed by Z3 in the same five-minute session. Starting
a shared-stager row again resets its baseline, so Z3 must not get another START.
The recipe uses the main checkout interpreter, refuses altered packet/baseline/source
pins and requires explicit boolean `skip_cinematics=false` in each staged profile.
Its offline refusal tests use synthetic files only.

No OFF profile was staged, no old ON profile was edited, and no native/dump test,
seed build, gate, game or full-suite run was performed by the takeover. Native
integration of the new main composition and a current-base whole-tree off comparison
remain for a separately authorized turn. The OFF replay of old frozen bytes cannot
stand in for those checks. Optional Z4/Z5 and the played-evidence limits above remain
unchanged.

Post-merge focused verification: **233 synthetic cases passed** with one worker,
including the courtyard, settings/CLI, app schema, event registration, scene handoff,
Light Arrow Cutscene guard and 11 private replay-admission cases. The scoped Ruff
format check and lint both passed. Read-only input admission passed for both original
200-file packet trees, the pristine baseline and source/recipe pins; staged-profile
admission remains pending because no OFF row has been staged. Dependency setup first
exceeded its 110-second cap; the successful run used cached xdist over the existing
unsynced project dependencies and completed in 84 seconds. No game or build was part
of that run.

## Courtyard/trade exclusion and writer audit

Review found two integration gaps: the courtyard producer was missing from the writer
audit, and skipping the Letter movie bypassed child trade's admission/completion.
The maintainer chose the smaller release rule, not a transaction transplant:
**the courtyard skip has no effect with child or both trade families enabled**.
The native courtyard and trade Letter transaction remain intact. Adult-only trade and
trade off keep the skip. Proper child-trade/skip composition is deferred.

The public composition seam reads `shuffle_trade_items` directly, with absent meaning
`off` on this base; that is the independent trade branch's setting name. It imports no
trade code and adds no setting, output key or fallback grant. The helper is omitted
before any courtyard resource read. Synthetic cases cover child/both exclusion,
all four trade modes with the skip disabled, and real reward/escort execution for
off, adult and the base settings class.

The writer registry now declares the producer, both caller files, both event tables,
every shared peer, the generated helper and the common writer's derived size-table
allocation. Both native serial-writer profiles include the courtyard in production
order; the helper's common-writer sizing/preserved-allocation case is synthetic.
The native profiles are updated but remain **unrun** in this handoff. CLI help now has
the same played-skipper-on/unplayed-skipper-off scope as the app and settings guide,
plus the child-trade no-effect warning. No transaction splice or trade-source edit
was made, and no joint skip/child-trade gameplay pass is claimed.

After the last source edit: **185 focused synthetic cases passed** with one worker
in 73.52 seconds, including all writer-pair audit checks, the ten new policy/allocation
cases, courtyard/source-once checks, both early Door-mode controls and the corrected
standalone review controls. Scoped format and lint passed; actual CLI `--help` displayed
the qualified status and no-effect warning; read-only frozen-input admission passed.
The new allocation test initially correctly refused its own output path inside the
synthetic romfs; the corrected test uses a separate temporary output root. Two existing
pytest warnings about iterator-valued parametrization remain unrelated. No native,
dump, seed, staging, gate or game command was run.

The heart-scenes native profile has both split story gifts as Heart Pieces, so its
scene-gift writer has no analyzed-event-table edit and cannot witness the
`scene_gifts` / `zelda_courtyard` pair. Only that profile excludes the pair; the
fairy-receipts profile still requires it. This corrects the witness selection,
not either writer or the deferred child-trade rule.
After this metadata edit, all **9 writer-audit synthetic tests passed in 1.33 seconds**
with one worker; scoped format and lint passed. The native profiles remain unrun.

## Skipper-OFF acceptance — Kareem, 15 December 2026

**Z1-OFF and Z2/Z3-OFF: PLAYED PASS**, Longshot 4.1.0, source `4f722ba1`.
Both isolated staged profiles explicitly retain `skip_cinematics=false`; the
maintainer also reports that setting during play. These reuse the frozen packets
and pristine baselines, not a rebuilt merged-base seed. The earlier ON plays used
4.0.0, so this is a new qualified runtime result, not a same-version timing experiment.

Kareem called Z1 "Perfect, this'll be so nice to have." For Z2/Z3 he reported the
assigned warp song playing after the Field arrival, declining its warp, reloading
with both rewards retained, and normal music and day/night cycling after the
Market load. These are human observations; save flags do not prove usable notes,
audible music, an advancing clock or a reload.

Read-only copies of the three published checkpoints and their three working-save
counterparts match byte-for-byte in each pair. Against the original baseline,
both arms have Letter stock one, child age, Castle Complete, Door Step02, Fire's
Kakariko NPC step, Field arrival and the courtyard/lesson/send-off histories.
The native-assignment arm owns only its expected song; the alternative arm owns
its assigned song without the native bonus. Fairy Ocarina stock remains one,
Time Ocarina zero, the Field environment hold is clear and the Kakariko gate is
still closed. These prove written source/story state, not how many windows played.

Actual mod-load receipts identify both registries, `Goto_HyruleCastle`,
`DoorOfTime` and `Clawshot_ZeldaCourtyard` in each new log. The second log also
records Field, Market and Field again. The first checkpoint is at the native
Field send-off X/Z; no invented starting reward or early adult progress is inferred.

Checklist limits:

- Arrival-to-control durations and exact movie/control intervals were not timed.
- The reported song play, declined warp, reload, music and day/night cycle close
  those earlier missing observations for this row; they do not establish a measured
  30-second clock sample.
- Pause-map opening, the exact Save/Title menu path and a deliberate courtyard
  revisit to test another reward request were not separately described. Saved
  one-stock rewards/history guards alone cannot prove those interactions.
- Optional Z4/Z5, other Door modes, missing instruments, other reward kinds and
  child-trade composition are not new played coverage. Child/both trade still
  disables this skip by policy.
- Native merged writer profiles and current-base whole-tree disabled-output parity
  remain owed; the old frozen-packet plays do not replace them.

This update changes the round record only. No product/default/help change, pytest,
native test, build, staging, game or lock action accompanied the read-only evidence.
