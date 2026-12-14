# Post-Gohma Great Deku Tree story

Built, **not played**. Kareem asked to shorten the Emerald sequence. The maintainer approved the
narrow cut below for testing, not release. **Kareem: approve the proposed `skip_deku_tree_story`
name, “Shorten the Great Deku Tree's story after Gohma (experimental)” and default off?**
The provisional [World switch](../../src/clawshot/app/settings.toml) and `--skip-deku-tree-story`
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

## Private hand rows — not staged, 12 minutes maximum

Longshot 4.x, game 1.1.1, isolated slot 3, no inventory/event/quest cheats. Record actual version,
revision, seed/settings, named expected items and before/after stock privately. Require runtime mod-load
receipts for `Event/EventFlow/Dm_SY_BancChange_EscapeDungeon.bfevfl.zs` and
`Event/EventFlow/Dm_Kokiri_0130.bfevfl.zs`, plus the pickup's changed placement when shuffled.
The library has **no pre-Gohma slot**. `child-deku-tree-gohma-beaten` is already at the blue warp;
it cannot prove the boss outro or that a fresh heart was collectible.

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
