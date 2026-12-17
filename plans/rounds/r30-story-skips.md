# Post-Gohma Great Deku Tree story

All planned hand rows are now **PLAYED PASS for 0.3.13**. Kareem accepted
the brief camera cuts as a cosmetic and closed that question.
Kareem asked to shorten the Emerald sequence. This record describes the
narrow cut and its now-complete hand coverage; release-gate status remains
separate. The existing [World switch](../../src/clawshot/app/settings.toml)
and `--skip-deku-tree-story`
are independent of Fast start's first meeting, Saria's bridge farewell and reward shuffle.

## Static trace (1.1.1, e0f3ccfa)

The reported sequence is not the call order in the supported files. `RSDB/EventSetting` maps
`KokiriForest_WarpFromInsideTheDekuTree` to `Dm_SY_BancChange_EscapeDungeon:Warp_Kokiri`.
Its first scene is **0080**, and **0095 precedes 0090**. File loading order alone cannot establish
execution order. The evidence here is the EVFL successor chain, not a reading of a player's log.

| Order | Native work and state | Decision |
|---|---|---|
| `Get_StoneOfForest:Boss_Win` → `Dm_Deku_BossOut` | Fade/put away, Event102 sets `Gohma_DefeatBoss`, remove projectiles, Event78 transitions to the death timeline. Cameras, boss/Link/Navi, heart and warp presentation, fade, effects and environment; no pouch add. Caller Event56 signals death, Event243 returns Link to `DefeatBoss`, resets Navi/camera, Event79 advances `DefeatBoss` → `GoToWarpPoint`, Event112 waits for actor creation. Event80 is a separate dream rematch path. | Keep all, including native BossOut history. |
| `BossArea_WarpIn` in the escape flow | Event18 selects the first/repeat prompt by `Get_StoneOfForest_IsCompleted_Exp`. Acceptance plays `Dm_Deku_0010` (white fade). Event9 checks completion again: false → Event7, child forest `WarpFromDekuTree` with the boot event above; true → Event11/10, `WarpFromDekuTree_2` with `Dm_Kokiri_0170`, **not** the reward. | Keep, including cancellation. |
| `Warp_Kokiri` → Event8 `Dm_Kokiri_0080` | Mido and the tree participate first. Link/Navi placed before the tree, white fade in, eight non-choice talks, choreography, sound and white fade out. No explicit progression write. | Replace this transition with its saved history. |
| Event315 `Dm_Kokiri_0095` → Event245 `Dm_Kokiri_0090` | Movie with synchronized narration, rumble and white fades, then the Ganondorf/horse flashback timeline with voice, camera, lighting, effects and white fades. No quest, item or explicit saved-data actions in these or their sub-timelines. | Replace each transition with its own saved history, in order. |
| Event2 `Dm_Kokiri_0130` | `ready` positions Link and Navi again, prepares prop/environment; C01 handles white fade. C01/C02/C04/C05 contain six Tree and one Navi non-choice talks. Later cuts present the reward, C08 requests Zelda Notes (Event109), grants (Event22), fades black, stops effects/audio and opens the important menu (Event52). | Replace just the seven terminal talk arms with one-frame waits. Retain every fork, join, camera, pose, wait, entry, grant and continuation. |
| Event3 `Dm_Kokiri_0140` | Voiced death/farewell timeline. Includes foliage shadow change and `Event_SetFoliageWitherForTimeline` from 0 to 1, additional traversal, leaf and actor effects, final black fade. This is **not** just talk. | Keep all; a history write alone is not evidence of live withering. |
| Caller Event83 onward | Camera, Event132 places Link near the path away from the tree (about 40.30, 113.55, −0.21; yaw −65), look lock/Navi, settle, fade in and Event131 walks to about 38.42, 113.17, 0.62. After join, Event1 sets `Get_StoneOfForest` Complete, Event4 starts `Goto_HyruleCastle` Step01 (Step02 with [legacy Kaepora](r30-owl-legacy-quest.md)), then Navi emotion, `NaviHint_Disp_FieldHint_01=false`, camera reset. | Keep the entire effective tail, including native completed-quest handling. |

**Button skip, static inference:** `EventSetting` and the inherited component lists give BossOut,
0095, 0090 and 0140 timeline/movie treatment, without `SkipSetting/DisableSkip`. These are the
native skip candidates, unlike the [original prologue](r4-fast-start.md). 0080 and 0130 are
`ObstacleHideEvent` flowcharts without `EventTriggerSkipAcceptStart`/`EventTriggerSkipEnd` regions;
advancing individual lines is not a whole-scene skip. No button prompt, availability on first viewing,
input timing or result is claimed from metadata alone. No new skip-button region is introduced.

## Reader and reward audit

- Read the saved Bool rows and BoolExp operands in `GameDataList.Product.110`. All six scene
  histories exist, default false, reset 8, save file 0. The three replaced `HavePlayedEvent.Dm_Kokiri_`
  suffixes are `0080`, `0095`, `0090` (hashes 197727775, 3394632331, 1197486216 respectively).
  **No downstream reader found for any of the three**. Checked exact scene names (including
  history-query arguments), little-endian history hashes and expression references in native
  event flows, logic, sequences, placements, actor packs, schedules, tables, settings and related
  AI/animation/environment data, plus Clawshot sources. The only outside EVFL references are
  the caller transitions; resource/animation names are not flag queries. This does not rule out
  engine-internal reads. Write all three true at the original call sites, never at New Game.
- In contrast, `HavePlayedEvent.Dm_Kokiri_0140` enables two child forest dynamic placements:
  tree and tunnel leaf drops, hashes 10474692353975598938 and 18153661672896592173. The tree
  actor logic `78e4` exposes `Dead`; no separate explicit death Bool write was found in these
  scenes. Do not infer how the engine restores the tree from the leaf flags. The retained
  `0140` history, withering, Forest completion and landing must also work after Continue.
- The [tracker](../../src/clawshot/data/tracker_logic.toml) reads `HavePlayedEvent.Dm_Deku_BossOut`
  (1484945036), not Emerald ownership. [World logic](../../src/clawshot/data/world/deku_tree.toml)
  uses `Defeat Queen Gohma` for both checks and the warp, and the closed-forest helper uses that
  event. `Gohma_DefeatBoss` also appears in room `865f`, Kokiri child `20f6` and `LinkSleepInBed`.
  None of these inputs or logic rules changes.
- `Step_Get_StoneOfForest` feeds the defeat threshold and completion expressions. Mido and Saria's
  child schedules use `Get_StoneOfForest_IsAfter_DefeatBoss_Exp`. Mido's separate
  `KokiriForest_Get_StoneOfForest_Completed_Event` invokes 0145 and writes
  `Get_StoneOfForest_Complete_Mido_TalkEnd` (Event69), also read in Saria placement logic `e163`.
  Mido's Talk Event205 writes `Npc_Kokiri_Saria_Child_WarpDone`; Saria logic `a766` also uses her
  bridge history. `Goto_HyruleCastle:KokiriForest_ArriveLostWood` still owns 0150/0155, subject
  to the independent Saria option. No follow-up is marked done early.
- [Separate sources](../../src/clawshot/data/locations.toml): `Deku Tree Queen Gohma Heart` is
  the **optional pickup** `InsideTheDekuTree_Static` hash 17948245526767051747. Room `865f`
  binds it separately from `Obj_WarpPoint_A_01` and references `InsideTheDekuTree_Heart_Container_Obtained`.
  No auto-collection on warping. `Queen Gohma` is 0130/Event22, called once on the first return:
  `GetPouchContentByActorName` → local Event53 → `GetPouchContent` Event0 adds one of the supplied
  actor. [Reward shuffle](../../src/clawshot/patch/rewards.py) edits the actor and Notes target;
  event models separately change the prop. No second get, replacement Emerald, completion guard
  or ownership test is added. Completion still follows the farewell; interruption before it
  remains an in-game risk, not a new claim of crash-safe delivery.

## Implementation and verification

[Two transforms](../../src/clawshot/patch/deku_tree_story.py) run last only when selected. They
check the ordered transition chain, scope to the first return, plain actors and terminal zero-choice
lines, and read back the written EVFL. The caller already has the Bool writer. No new event, pack
resource, preload, initial-value change, placement or logic override. Off omits the key from
`Settings.as_dict()` and therefore CS1 and the spoiler, and registers neither transform.

Precedents: [opening](r13-fast-start.md) audited state and kept the load/fade; [owls](r18-story.md)
kept the encounter and choices; [Door](r16-time.md) preserved genuine downstream story transitions;
[Saria](r19-scenes.md) distinguished a real grant from a get animation. Saria's optional skip is in
`scene_handoff`, not the always-on `saria_farewell` prop fix. Unlike that replacement this cut never
moves the gift out of its working scene. Possible failures are a white flash or stuck fade on the
shortened transition, silent camera holds, a cut-off pose, delayed streaming, or an incorrect grant,
menu, quest or follow-up. No play proof transfers from earlier options.

Focused `uv run --with pytest-xdist pytest -n 1 -q --tb=short -m "not dump"` with one generator
worker and no dump variables: **118 passed**. Files under `tests/`: `test_deku_tree_story.py`,
`test_app_carryover.py`, `test_writer_pairs.py`, `test_fast_start_kaepora.py`, plus
`test_app.py::test_schema_is_exhaustive_and_replay_preserves_values`,
`test_settings.py::test_print_settings_needs_no_dump_and_explicit_options_override_string` and
`test_dungeon_rewards.py::test_reward_swap_preserves_completion_and_presentation_bindings`.
Synthetic checks compare the whole edited graph including repeat travel, both Castle steps,
vanilla/moved reward and Notes, and reject drift. A [native delta test](../../tests/test_deku_tree_story.py)
and [four native writer intersections](../../tests/test_writer_pairs_dump.py) await the dump gate.
No Ruff, full suite, dump tests, seed builds, browser or game during the stream. **Release hold:**
compare complete off output for identical seed/settings against `1a30b6f2` (including spoiler and
play note), run gates and play the rows. Off byte identity is expected, not measured.

## Initial private hand-row plan — 12 minutes maximum

Longshot 4.x, game 1.1.1, isolated slot 3, no inventory/event/quest cheats. Record actual version,
revision, seed/settings, named expected items and before/after stock privately. Require runtime mod-load
receipts for `Event/EventFlow/Dm_SY_BancChange_EscapeDungeon.bfevfl.zs` and
`Event/EventFlow/Dm_Kokiri_0130.bfevfl.zs`, plus the pickup's changed placement when shuffled.
The initial library had **no pre-Gohma slot**. A later naturally played
watcher snapshot supplied the fresh-kill row without rewinding flags or
fabricating a fight. The older `child-deku-tree-gohma-beaten` source
remains useful only for the native-award return.

1. **First clear, 6 min.** Packet `story-first`: new private child save immediately before Queen
   Gohma with sword, shield and loaded Slingshot, first boss win/heart/warp still pending, bridge
   farewell not yet triggered. Closed forest; story skip, dungeon rewards, event models, BossHeart
   shuffle and Kaepora skip on, Saria farewell skip off. Use a moved non-Emerald award and a distinct
   identifiable unowned pickup. Beat her; normal outro and control, heart spot and warp both present.
   Decline the warp first: no award. Collect the floor item once, verify inventory, then accept.
   White fade → short silent camera sequence → correct reward presentation/get and menu once; no
   long story or dialogue prompts. Use the native skip if offered for 0140. Verify withered tree,
   control on the forest path, Forest complete and readable Castle quest. No bonus Emerald.
2. **Persistence and exit, 4 min.** Continue the same packet. Save, title, Continue; confirm both
   items, saved BossOut/tracker defeat, all five outside histories and Forest Complete, Castle Step02.
   Revisit the room (Teleport only for travel if needed): no second pickup or boss. Warp again:
   repeat arrival, no second award, no story. Check Mido's follow-up and the bridge farewell/exit
   remain available. Stop on any missing flag, stuck camera, extra grant or lost control.
3. **Vanilla award control, 2 min, drop first.** Packet `story-native`: fresh private copy of
   `child-deku-tree-gohma-beaten`, first return pending, no Emerald, story skip on, dungeon rewards,
   Kaepora and Saria skips off. Take the warp. Same short lead-in, one Emerald and menu, native
   farewell and control; check Forest Complete and normal Castle initialization. Do not count this
   row as a fresh kill or pickup check.

## Played first returns — Longshot 4.1.0, cinematics skipping off

Kareem played the private packets from `b500d3a86661414581c9ac7898251ce3bc5956f2`.

### Fresh kill and moved rewards

Kareem reported: “Great, everything worked as expected. Did not approach
Mido/Saria for the next cutscene, assuming that's part 2.”
The reported screenshot shows the Hammer at the floor pickup beside the
reward pickup and blue warp. This row starts before the boss dies, unlike
the native-award source.

The newest persisted forest-path save passes the complete moved-row proof
list: Gohma defeat and BossOut true; all five outside histories true;
Forest Complete; one Hammer and one Goron Ruby; no Kokiri Emerald; the
floor placement collected; Mido's follow-up still false.
Castle remains Complete, and both Saria histories were already true in
this row's natural source. Those pre-existing states do not prove a new
Castle initialization or first bridge farewell.

The earlier arrival save also qualifies, while the pre-warp autosave
has the Hammer but no outside award. The untouched staged baseline is
not a played save. Continuation preparation selects the last-written
qualified persisted save and records every candidate's times and hashes;
it does not assume that play overwrites the staged slot number.

### Native Emerald return

Kareem reported: “Same, a few flash cuts between the Deku Tree and Link
(first frame of each cutscene I think) then reward granted, final cutscene
skippable, saved again in the path before Mido/Saria.”

Both persisted copies pass the native-row proof list: Gohma defeat and
BossOut true; all five outside histories true; Forest Complete and Castle
Step01; one Kokiri Emerald, no Ruby or Hammer; the optional floor heart
and placement remain uncollected; Mido and both Saria histories remain
false. The most recent copy is selected for the separate exit row.

### Runtime proof and limits

The played logs match the intended InsideTheDekuTree starts and private
profiles: 172 RomFS files for the moved row, 131 for the native row.
Both contain explicit `mods:` load receipts for
`Event/EventFlow/Dm_SY_BancChange_EscapeDungeon.bfevfl.zs` and
`Event/EventFlow/Dm_Kokiri_0130.bfevfl.zs` from their own mods.
The moved row also loads its changed InsideTheDekuTree placement.
This is not borrowed load evidence from another profile.

**Rows 11 and 12: PLAYED PASS for the first-return rows as reported.**
The saved facts establish receipt and completion, not every transient
camera, live effect or menu frame independently. The native row explicitly
establishes that the retained final scene is skippable in this run.
The reported brief camera cuts are recorded as a cosmetic observation,
not a reported failure. No camera or timing code is changed by this record.

The continuation outcomes below complete the planned hand coverage.
Full default-off output identity and the release gates are separate and
are not claimed by these hand results.

### Camera-join interpretation

In both written arms, caller Event8, Event315 and Event245 are plain
history writes with unchanged successors. They do not enter 0080, 0095
or 0090, so those removed scenes' opening frames are not a supported
explanation. Event2 still enters the actual reward scene, 0130.

The two 0130 graphs have the same cameras, fades, waits, forks and joins;
normalizing the award actor, grant and Notes target removes their item
differences. Tree cuts C01/C02 and Link cuts C04/C05 retain native camera
operations such as Event144 and Event131, while the seven dialogue arms
are now one-frame waits. The retained shots also have longer waits and
animation arms: the files do not demonstrate literal one-frame shots.

**Inference:** Kareem's brief glimpses are likely those retained 0130
camera cuts without their dialogue, not heads of the bypassed stories.
Which frames he saw cannot be established without captured frames.
Row 11 has the same joins even though only row 12 called them out.

**Kareem's decision:** “Nah, keep the flash cuts.” Accepted cosmetic,
closed; no camera or timing change is requested. The static trace did not
establish a small demonstrably safe removal.

### Continuation preparation and subsequent play

The maintainer built and staged both continuations and booted each on
Longshot 4.1.0 with crash count zero: exit uses the native-award source
and 131 RomFS files; repeat uses the moved-award source and 172 files.
Those initial boots were not play; the results below supersede BOOT ONLY.

The operator budgets are three minutes for exit and four for repeat.
Debug Teleport reaches the dungeon entrance, not the boss room. The
world data describes five room transitions and two torch/fire-source
gates, plus Slingshot and shield gates, on a first traversal; that does
not prove which mechanisms need repeating in this already-cleared save.
Before play, the approximately two-minute walk was only an operator
estimate. Kareem subsequently reported “two drops, like 30 seconds, no
problem.” The four-minute row budget was ample in that run; no author-run
timing or boot was used to measure it.

## Played continuations — Longshot 4.1.0

Kareem played both continuations from the same frozen code and private
packet as the first-return rows.

**Row 21, exit: PLAYED PASS.** “Mido/Saria cutscene and Saria farewell both
play correctly, Made it to the Field.” The newest persisted save is in
HyruleField_Child, with 0145, Mido's completion flag, Saria's warp flag
and both 0150/0155 histories true. Forest remains Complete; the one
Emerald remains, with no Ruby or Hammer, and the optional floor heart
remains uncollected. Castle remains Step01. The owl histories were already
true in the source: reaching the Field does not prove a fresh first owl
meeting. The matched 131-file runtime log loads the own-profile
Goto_HyruleCastle and 0150/0155 flows.

**Row 22, repeat: PLAYED PASS.** “Gohma's room empty, hammer/ruby in
inventory, took the warp, landed in front of the Tree without any
cutscenes/repeats. Walk is two drops, like 30 seconds, no problem.”
The persisted forest save retains one Hammer and one Ruby, no Emerald,
the collected floor placement, Gohma/BossOut and all outside histories;
Forest and the previously completed Castle quest remain Complete.
Its matched 172-file runtime log loads the own-profile escape flow.
Mido/0145 are also complete in the end save; that saved fact is not used
to invent an additional narrated observation.

Together with rows 11/12, these finish the planned hand proof of the
current Deku Tree story skip: initial defeat/receipt, native award,
persistence, repeat arrival, preserved follow-up and exit.
The accepted camera cuts are not an outstanding fix.
