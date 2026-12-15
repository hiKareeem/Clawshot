# Child King Zora — late diving win and River visits

The early status and checklists below predate the [played results](#played-results).

0.3.12, game 1.1.1 (e0f3ccfa), Longshot 4.1.0. **Built, not played.** The maintainer requested guards on the diving prize and late River visits from Water `Step06` onwards. This is an always-on event-flow fix for newly generated mods, not a new setting, placement rule, adult passage change or repair for an already regressed save.

## Diagnosis

Kareem reported walking past the moved King without a Fish and later finding him centred on return. Both autosaves were behind him; a warp song got Link out. The maintainer's comparison of save copies separates the events: the Letter hand-in recorded the demo and `Step07`; the first Fountain visit followed; then the first diving clear coincided with `Step05` **without** clearing the hand-in history. These are reported observations of the failure, not a play of the fix. The first visit and the later blocked return are not a single uninterrupted round trip.

Read-only evidence from the supported RomFS:

- `GameData/GameDataList.Product.110.byml.zs`: `Step_Get_StoneOfWater` is a saved enum (hash 1539965606). Raw 398436934 is `Ready`, 1558058783 is `Step05`, 3964422692 is `Step05_01`, 567736888 is `Step06`, 4001791015 is `Step07`. Order is the enum's declared order, not numeric hash order. `HavePlayedEvent.Dm_Zora_0010` (3214802046) and `MiniGame_Diving_Cleared` (1769277354) are separate saved Bools.
- The child King actor pack's ShowItem replacement and RSDB EventSetting dispatch the Letter bottle to `Get_StoneOfWater:StoneOfWater_ShowLetter`. Irregular side talk at Event233 does not deliver it. The normal Event240 → 66 plays `Dm_Zora_0010`; Event245 → 231 clears the display and empties the bottle, Event65 advances to `Step07`, Event151 shows progress. Acquiring, opening and showing the bottle are distinct. Reading it separately is not required.
- `Banc/ZoraDomain/ZoraDomain_Child_Dynamic.bcett.byml.zs` places player wall 14853753789178157158 only while `HavePlayedEvent.Dm_Zora_0010` is **false**. The static bank's child King 632227457298146066 references both AnchorAction1 (138394127448161647, centre) and AnchorAction2 (16745545258373930878, offset). RSDB Challenge and `Pack/AIScheduleParam.pack.zs` select the early Step01 family through `Step06`, including `Step05` (no explicit ActionType), versus explicit Action2 (3610578669) in both `Step07` schedules and their later inheritors. The loose child default also uses Action2. After-moving attention clients test Water after `Step06`. **Inference:** the early schedule restores the centre anchor on reload even with the wall absent. The cloth flag alone does not prove player collision. See [opening research](r20-open.md) and [adult passage](r27-king-zora.md).
- The Fountain child return actor 13059811545660206163 uses ordinary `Dm_SY_BancChangeArrive` and `ZoraDomain_FromZoraFountain`, behind the King. No first-Domain intro or King reset there. `Dm_Zora_0020` is **diving start**, via `MiniGame_Diving:MiniGame_Start` Event37. It checks the prior clear for presentation; it does not move the King or write Water. The decisive path is `FirstClear` Event21 (prize) → Event27 (Water callback) → Event36 (talk) → Event64 (saved clear). Gift shuffle can replace the prize; the callback is native, including with Gift off. No fast-start entry or Clawshot opening option creates the split state. Neither Sapphire ownership nor adult thaw controls the child passage.

## Guard and other writers

The only path through `StoneOfWater_ClearDivingGame` was Event293 (after `Step03`) → Event471 (after `Step03_Impa`) → Event45 (`Step05`, terminal). Both queries originally continued on true, so a **later** quest passed both. The second test already implies the first. Replace only Event293 with the existing `Get_StoneOfWater_IsAfter_Step05_01_Exp`, continuing on false (case 1). The true arm returns to the caller without a write. The original lower bound, `Step04` / `Step05` / `Step05_01` behavior, reward, dialogue and clear all remain native. No new diving event, GameData change or resource-list input. The patch refuses a changed diving entry, gate chain or writer. Output changes in `Event/EventFlow/Get_StoneOfWater.bfevfl.zs`; normal size-table handling applies.

Other writers checked against the flowcharts and [previous reader inventory](r20-open.md#early-writer-hazard-already-observed):

- First pre-move King talk dispatches Event107 → 72 → 85 using the diving, acquisition and reading records. It can write `Step04` (59), `Step05` (296), `Step05_01` (71) or `Step06` (109). The post-move schedule dispatches a different talk. **Inference:** after a rollback, first talk with diving cleared and the Letter acquired but unread explains a subsequent `Step05_01`. It is not a second dive path.
- `Dm_SY_Get` Event41 and `Dm_SY_Get_WithoutPlayer` Event7 call Letter acquisition (291 → 289 → 67 can write `Step05_01`). No ordinary second pickup after delivery was identified. `Dm_SY_LetterBottle` Event12 calls use only **not** after `Step05_01`, so re-reading cannot reach Event112's `Step06` from a moved state. Delivery itself writes `Step07`; it consumes the Letter. Jabu entry and Ruto/boss writes are `Step09` or later, not a route back to the early schedule. The Fountain area trigger advances exactly `Step07` to `Step08`.
- Guide Impa writes `Step01` (64) and sets `Get_StoneOfWater_MeetImpa` (297). The castle trigger requires Water exactly `Ready` and Fire complete (`HyruleCastle_Prefab_b02d`), not a post-delivery trigger.

## Late first visits — follow-up

**Both are possible in the data.** A shuffled Scale permits child Link to get the Letter and enter the Domain from Lake Hylia before ever entering the River. The Lake actors (child 4486507371090884890, adult 15232672249902024643) use `Dm_SY_BancChangeArrive_ZoraDomain_01`, with neither the Domain intro nor a Water write. Delivering the Letter there advances to `Step07` even without a River visit. The two first visits are independent of each other and of the return from the Fountain.

- **Child River owl:** open Dodongo's Cavern room 13 chest 12161709650443144121. Its open state, not the item, sets `DodongoCavern_NaviHelp_13_03` (`DodongoCavern_Level_Room_13_Prefab_e23f` nodes 0/1). Finish Fire and take the guide Impa talk while Water is Ready, then take the Lake route above. In `ZoraRiver_Child_Prefab_429a`, nodes 7/4 create the owl and area using that chest flag, 3/5 delete them on `HavePlayedEvent.Dm_ZoraRiver_0000`, and 1/6/2 request the talk on player contact. No Water cutoff. These graphs were checked against the supported files by hash. There is no corresponding adult owl actor. **Correction:** Event218 case 0 means MeetImpa **true**, not false. Only that case reaches Event80 (`Step02`). The owl skip changes the child demo, not this parent callback.
- **River → Domain:** [both ages' actors](r14-steps.md#step03-source-and-implemented-rule) select `Goto_ZoraDomain` while `HavePlayedEvent.Dm_Zora_0000` is false. After the Lake route, exit toward the waterfall and turn back, or make the first River entry after aging up. Event48 plays the intro, then Event46 selects Event44 (`Step03`, no guide) or Event45 (`Step03_Impa`, guide). An adult write would affect the same saved enum on returning to child. Adult passage logic is unchanged.
- Each guard runs **after** its native movie, before the MeetImpa switch. From `Step06` on, the owl returns and the intro goes straight to the shared Event551 → 554 graphics tail. Earlier steps retain the native branches. No change to the demo files or history flags. The intro adds `Event/EventFlow/Dm_SY_BancChangeArrive.bfevfl.zs` to the guard's outputs, composed before Master Sword, scene handoffs and Fast Fortress. The existing event-flow cache pattern covers both files.

## Logic

[Domain](../../src/clawshot/data/world/zoras_domain.toml) grants persistent `Deliver Letter` from child access with Ruto's Letter. The [remake override](../../src/clawshot/data/world/remake/adult_zoras_domain.toml) applies `is_adult or Deliver_Letter or zora_fountain == 'open'` **both** between Domain and behind-King and back. `zora_fountain` is a translated constant (`closed`); native generation does not offer the hypothetical open/fast modes. [Fountain](../../src/clawshot/data/world/zoras_fountain.toml) ↔ behind-King is free. Neither child override changes this. Fish gates Jabu, not either walk. Delivery counts as a bottle, so child Domain can supply Fish; reachability does not mean Link carried one. No warp is required. Search retains events rather than simulating a later loss, so it sees a way back even when an older mod can strand a player. A logic-only restriction would not stop the physical crossing. No world rule changed.

## Checks and hand row

The diving-only change passed 101 focused tests, including 46 synthetic Water cases. The follow-up extends the same four-file run with every Water step and both MeetImpa values for each first visit, the Lake-first sequence, isolation of unrelated entries and refusals for changed movies, branches, writers and continuations. The shared-file witness now includes the Domain guard; native composition remains for dump review.

Follow-up: scoped `uv run ruff format --check --diff` and `uv run ruff check` passed on all four changed Python files. After process preflight (no game), windowless BelowNormal, dump variables unset, `CLAWSHOT_WORKERS=1 uv run --with pytest-xdist pytest -n 1 -m "not dump"` on `tests/test_king_zora.py`, `tests/test_writer_pairs.py`, `tests/test_event_registration.py` and `tests/test_world_remake_zoras_domain.py`: **191 passed**, including 90 added cases. No dump tier, native transform run, full suite, seed, launcher, lock or game.

**Required hand row — 6 minutes.** Longshot 4.1.0, game 1.1.1, private `king-zora` guard-only packet, native prize. Stage a private slot 03 copy of the test library's `child-castle-great-fairy` (Water Ready, empty BottleA, 53 rupees) with the unread Letter in BottleA and its acquisition records, no Fish, diving uncleared, King and Fountain demos unplayed. Begin on the child Domain front side. Packet and copy not staged here.

1. Capture `mods: Event/EventFlow/Get_StoneOfWater.bfevfl.zs <- …`. Show the Letter from the front. Require the scoot, empty bottle and `Step07`.
2. Walk into the Fountain without feeding Jabu and back past the King. Note Water immediately before diving (`Step07` or `Step08`).
3. Win diving for the first time. Require the usable Silver Scale once, normal control, `MiniGame_Diving_Cleared` true and the same Water step.
4. Walk into the Fountain again, Save/Continue there, then walk back past the King and exit toward the River. The clear and item must persist. No warp, age change or movement cheats during the row. Map transition alone is not a pass. Drop a repeat minigame before either crossing.

**Late visits — 4 minutes, drop before the diving row.** Private `king-zora` packet with both guards, owl skip off. Use a separate copy of the same library slot, child, staged at the Field end of the River with the room 13 help flag and MeetImpa set, `Step07`, Letter demo played, both first-visit histories false and a playable Lullaby. Capture both mod-load lines. Trigger the owl, then enter the Domain through the waterfall. Require both first visits, no stuck fade or loss of control, Water still `Step07` after each, and passage on foot to the Fountain and back. Verify `Dm_ZoraRiver_0000` and `Dm_Zora_0000` histories persist and neither scene repeats. This does not play the adult or no-guide variants.

## Played results

**13 December 2026 · Longshot 4.1.0 · King Zora after diving.** Kareem tried winning the first
diving prize after delivering Ruto's Letter as a child. He started both versions from the same
save before delivering the Letter, with the same shuffled prize.

- Before the fix (`1a30b6f28d47d2cf33ebda06e4227f2cdc47f91a`), the King stayed aside immediately
  after diving. Only after the trip to the Fountain and back did he return to the centre and block the exit.
- With the fix (`ab7d4de88231d9d7c7fbe756d2f03b806a031a1e`), he stayed aside throughout, including
  Save/Continue. Link could walk past him on the way back.
- **Late River visit**, same fixed version: the King was already aside when the child arrived in the
  Domain and never moved back. This covered the route after meeting the guide, not an adult arrival
  or a visit without meeting the guide.

These visits did not cover every later quest step. The fix prevents a rollback in new seeds;
it does not repair an already blocked save.
