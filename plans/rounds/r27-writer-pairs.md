# Round 27 — writer composition coverage

Inventory baseline: `34596dde8046f2d0c4e4912d879a41a03d2378b0`. Released main was merged before verification.
Tests and the guard precede the separately authorized pedestal fix; no option or placement policy changes.
Design proposed by openai-codex/gpt-6.1-sol for the maintainer's writer-pairs track.

## Inventory method

A writer is a separately registered transform family, including the chest plan, extra Gift setup supplied by
callers, prebuilt `fast_files`, and new-file producers. Shared helpers are not separate writers. A unit is an
MSBT label, EVFL event/entry point, actor Hash, registry row (and field where necessary), or pack member.
All message members below live inside `Mals/<language>.Product.110.sarc.zs`; therefore different message
members still share a physical game file. Pair counts must include that outer-container sharing.

COVERED means an existing test deliberately activates both edits and checks their survival on shared bytes.
Merely selecting two settings, placing items without writing files, random placements that might not move the
relevant check, and stand-in rows do not establish that regression contract. Such weaker coverage is not
silently counted as a composition test. No execution claim follows from reading a test.

`write.write` patches the chest tree first, then passes current decompressed bytes through `extra_changes` in
registration order. `fast_start_files` are native-based, separately prebuilt outputs: a duplicate physical path
is refused, not composed (`write.py`, `write`). New paths are refused if already native or otherwise occupied.
Resource-size entries are centralized in this writer, not independent feature overwrites.

## Message writers

All thirteen families below compose on the bytes passed to their transform. Several obtain wording or marks
from native archives during construction; that is not a native-archive replacement at application time.

| ID | Step | Unit selector within language archive | Activation |
|---|---|---|---|
| M01 | `gifts.skulltula_hint_changes` | `Npc_SkullDad` reward-preview labels and the five freed sons' advice labels; complete selectors in [the prior audit](r27-big-poe-lines.md#reverse-inventory--every-text-step-against-the-marks) | Gift/NPC shuffle selects a 10–50-token House reward |
| M02 | `custom_items` | `ActorMsg/PouchContent.msbt`: `Item_Clawshot_*` additions and selected native `*_GetMessage` labels | Nothing/foreign placement or `possessive_text` API option |
| M03 | `text.dampe_refusal_changes` | `Npc_Hylia_Dampe_002`: new `ClawshotNoEscapeTool` | Every seed |
| M04 | `talon.changes` | `Npc_Hylia_Talon_Child`: `Talk_29`, `Talk_09_2`, `Talk_28` | Talon's first prize differs from Bottle with Milk |
| M05 | `big_poes.changes` | `Npc_Hylia_048_BottleShop`: `Talk_59`, `Talk_62`, `Talk_63`, `Talk_64` | `big_poe_count != 5` |
| M06 | `text.scrub_hint_changes` | `Enemy_Event`: new `Clawshot_Scrub_{HF,DMC,Stick,Nut}` | Selected shuffled one-time Scrub sales |
| M07 | `text.static_hint_changes` | Signboard altar; gated-fairy `Talk_00/01/02`; Ganondorf Light Arrow clue | Shuffled rewards/non-vanilla bridge; selected gated Fairy; placed or starting Light Arrows |
| M08 | `text.giver_hint_changes` | Dampé diary; Malon invitation; frogs `Talk_23`; Door-only altar | Diary always; selected Malon/frog gifts; early Door with native rewards and bridge |
| M09 | `event_lines.changes` | Moved checks' marked `(MSBT member,label)` sites, excluding repeat sales and Talon | Moved marked reward; full site table in [the prior audit](r27-big-poe-lines.md#forward-inventory--every-marked-file-and-label) |
| M10 | `hint_step` / `text.hint_changes` | `GossipStone`: seed-selected stone labels | Generated stone hints; `hints=always` also edits its flow |
| M11 | `text.sheik_hint_changes` | `Npc_Hylia_Sheik_Adult`: `Talk_01`, `Talk_03` | Every seed |
| M12 | `trials.changes` | `Dm_InsideGanonCastle_0003`: `...Text_002_b`, also `...Text_001_b` at zero | `trials_count != 6` |
| M13 | `keys` / `key_text.changes` | `Dm_SY_Get`: new `Clawshot_<family>_<target>_{GetMessage,GetCaption}` | Named remote dungeon-item grants |

Every unordered pair of M01–M13 shares the outer archive: **78 pairs**. Both activation predicates in the table
must hold. There is one active same-label pair, **M05/M09**, on collector `Talk_63`, already COVERED by
`tests/test_big_poe_lines_dump.py::test_collector_count_and_non_bottle_reward_name_compose_in_every_language`.
The other 77 pairs share only different units. Of those, M08/M09 also share the frog MSBT member, with
`Talk_23` disjoint from the six marked labels; COVERED by
`tests/test_giver_hints_dump.py::test_frog_preview_composes_with_pr43_final_and_repeat_reward_names`.
M07/M08's altar selectors are mutually exclusive, not a reachable same-label collision; their co-active,
label-disjoint branch is COVERED by
`tests/test_giver_hints_dump.py::test_new_writer_never_overwrites_existing_altar_coverage`.
M04/M09's Talon label overlap is unreachable because the marked writer excludes that entire check; it can
still coexist with moved marks elsewhere in the archive. All remaining message pairs are listed in the
expanded aggregate table below.

## Coverage status

The new native compositions and synthetic guard pass. COVERED/UNCOVERED in the inventory describes evidence
available **before this track**; the N-series witnesses below close those gaps. Native files are read-only
inputs, transformations remain in memory, and no in-game receipt is claimed.

## Aggregate inventory

Counting convention: unique unordered **registered writer-family pairs**, not one count per language,
actor copy or repeated file. Same-unit takes priority if any co-active unit is shared. API-only custom/receive
steps and legacy gift transforms are included and distinguished from normal solo settings below. Read-only
donor dependencies do not become write/write collisions. One deliberate witness establishes COVERED; it does
not establish every language, placement, file or setting branch. Partial/stand-in-only evidence is UNCOVERED.

| Classification | COVERED by existing deliberate witness | UNCOVERED | Total |
|---|---:|---:|---:|
| Same unit | 5 | 9 | 14 |
| Same file, different units only | 35 | 197 | 232 |
| Total | 40 | 206 | 246 |

The complete executable footprint inventory and exact test nodes are in
[the test-only declaration](../../tests/writer_pair_registry.py): `FILES`, `EXCLUSIVE_FILE_PAIRS`,
`SAME_UNIT_PAIRS`, `BASELINE_TESTS` and `COMPOSITION_TESTS`. Every unordered pair in each `FILES` row, except
its explicit per-file exclusion, is inventoried. Overlaps across rows are deduplicated for the counts above.
The expanded pair table below gives every pair separately. Native Banc memberships were read with
single-process census reads, filtered through source definitions and prepared admission rules; no seed was
built. The census found 586 source records. In particular, fixed Deku/Dodongo entrances are not counted as
writers: only the admitted Forest/Fire swap edits entrance routes.

### Composition styles

- **Current:** ordinary transforms parse and edit the bytes supplied by the common writer; sorted row
  insertions preserve unrelated rows. Native reads during construction supply names, donors or contracts,
  not replacement archives. `tokens` must precede all registry inserters because it checks the native ID list.
- **Prior snapshot, refuse drift:** `scene_handoff`, `progressive_bonus`, and `ocarina` build from native bytes
  passed through all declared `prior_changes`, then reject a different write-time input. `keys` and
  `progressive` append against the prior flow/table shape and refuse incompatible indices. None silently
  replaces an earlier edit with a native copy.
- **Native snapshot, refuse drift:** jail-key existing packs and ocarina receipt flows reject an unexpected
  predecessor. Their current native files have no conflicting earlier writer.
- **Separate prebuilt outputs:** Door stage modules, the bridge module and Mido's schedule are native-based,
  but `write.write` refuses a shared path with any transform or new file. They do not silently win by order.
- **Exclusive writers:** exactly one of song/ocarina/world pickup builders owns the static effect clones.
  Talon is excluded from marked reward naming; the two altar writers own mutually exclusive altar branches.
  Native Saria's Fairy receipt excludes moved Saria scene/prop edits; a shuffled Darunia source excludes its
  unshuffled progressive-bonus wrapper. These are exclusions, not missing composition tests.

### Release candidate identified by tracing

**Raised question — pedestal first-bag handling (proposed by this track; disposition below).**
With Master Sword shuffle, Chest shuffle and free time travel, a pedestal reward of `Deku Stick (1)` or
`Deku Nuts (5)` is admitted by `swords.pedestal_items`. `master_sword.pedestal_transform` puts its literal actor
on `DoorOfTime/Event115`. The bag writer visits only `GetPouchContent`, `Dm_SY_GetInEvent` and gift-flow grants;
no standard gift step edits this Door event. The pedestal therefore bypasses that guard.
**[INFERENCE]** Based on the documented first-bag failure for unguarded pouch grants, first sticks/nuts here
may be unusable when the relevant bag is absent. Native new games already own an empty Nut Bag, so the
missing-nut-bag case is a counterfactual guard control, not a claimed normal-new-game failure. No game result
is claimed; implementation and acceptance limits follow below.

### Test-node key

- **E1**: `tests/test_big_poe_lines_dump.py::test_collector_count_and_non_bottle_reward_name_compose_in_every_language`.
- **E2**: `tests/test_custom_token_composition.py::test_both_producers_packs_and_placements_are_written_and_the_dump_is_untouched`.
- **E3**: `tests/test_dampe_safety.py::test_first_race_repair_preserves_the_no_tool_refusal`.
- **E4**: `tests/test_door_dump.py::test_song_only_native_output_keeps_play_once_and_all_other_story_paths`.
- **E5**: `tests/test_door_story.py::test_darunia_fire_guard_composes_in_either_order[True]`.
- **E6**: `tests/test_door_story.py::test_dump_gift_edits_preserve_door_progress_in_production_order`.
- **E7**: `tests/test_event_models.py::test_the_grant_still_names_the_real_item_after_the_gift_patch_and_the_rename_compose`.
- **E8**: `tests/test_fast_fortress.py::test_dump_focused_seed_composes_the_writer_after_every_other_writer_of_its_flows`.
- **E9**: `tests/test_giver_hints_dump.py::test_frog_preview_composes_with_pr43_final_and_repeat_reward_names`.
- **E10**: `tests/test_giver_hints_dump.py::test_new_writer_never_overwrites_existing_altar_coverage`.
- **E11**: `tests/test_key_bindings.py::test_public_seed_preserves_named_key_credit_and_first_weapon_bag[Obj_TBox_A_01]`.
- **E12**: `tests/test_longshot_vines.py::test_common_writer_keeps_chest_and_other_dynamic_edits`.
- **E13**: `tests/test_master_sword.py::test_era_never_creates_ownership_or_equips_an_unowned_adult_blade`.
- **E14**: `tests/test_ocarina_song_drops_dump.py::test_dump_the_large_gets_generated_pickups_and_token_drops_compose_in_one_written_registry`.
- **E15**: `tests/test_pickup_builder.py::test_build_composes_with_the_song_step_and_leaves_static_to_it`.
- **E16**: `tests/test_pickup_builder.py::test_dump_single_item_pickups_write_with_the_ocarina_pickups`.
- **E17**: `tests/test_scene_handoff_dump.py::test_each_lesson_and_farewell_really_grants_effective_reward_once[*]`.
- **E18**: `tests/test_scene_handoff_dump.py::test_each_lesson_and_farewell_really_grants_effective_reward_once[moved-storm]`.
- **E19**: `tests/test_scene_handoff_dump.py::test_staged_target_callers_never_enter_pose_or_cinematic_context`.
- **E20**: `tests/test_scrub_shields.py::test_bag_guards_compose_in_either_order[False]`.
- **E21**: `tests/test_settings_forest_dump.py::test_forest_defaults_compose_with_new_saved_gift_flag`.
- **E22**: `tests/test_songs.py::test_event_users_and_song_users_go_into_one_table_in_either_order`.
- **E23**: `tests/test_songs_composition.py::test_every_edit_lands_in_order_and_the_song_step_runs_last`.
- **E24**: `tests/test_static_hints_dump.py::test_scrub_offers_distinguish_shared_heart_sellers_and_keep_purchase_gates`.
- **E25**: `tests/test_t1a_receipt.py::test_fairy_after_time_keeps_saved_and_live_time_through_cleanup_and_autosave`.
- **E26**: `tests/test_talon_dump.py::test_flow_after_the_gift_swap_drops_only_the_prop_beat_and_recap_line`.
- **E27**: `tests/test_tokens_dump.py::test_custom_chest_items_and_token_pickups_write_one_valid_set_of_tables`.
- **N1** (new, passed): `tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits`.
- **N2** (new, passed): `tests/test_writer_pairs_dump.py::test_banc_writers_preserve_every_other_actors_native_edit`.
- **N3** (new, passed): `tests/test_writer_pairs_dump.py::test_event_song_and_both_pickup_effect_users_survive_in_one_native_table`.
- **N4** (new, passed): `tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units`.
- **N5** (new, passed): `tests/test_writer_pairs_dump.py::test_legacy_darunia_gift_and_prop_keep_the_source_once_guards`.
- **N6** (new, passed): `tests/test_writer_pairs_dump.py::test_public_generation_passes_nondefault_poe_count_to_the_moved_reward_writer`.
- **N7** (new, passed): `tests/test_writer_pairs_dump.py::test_public_handoff_preserves_darunias_once_tail_and_the_started_storm_song`.
- **N8** (new, passed): `tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows`.

### Every shared-file writer pair

Activation is the conjunction of both writer predicates in the step inventory. Both use Current style unless
one is explicitly listed under the snapshot styles above. The same-unit column identifies a write/write unit,
not a donor read. File lists are ROMFS-relative; `Mals` means every present language archive.

| Writers | Unit class | Existing composition witness | New composition witness | Shared files |
|---|---|---|---|---|
| `age` / `door` | Different units | COVERED E4 | N4 | `GameDataList` |
| `age` / `flags` | Different units | UNCOVERED | N4 | `GameDataList` |
| `age` / `gamedata` | Different units | UNCOVERED | N4 | `GameDataList` |
| `age` / `gifts` | Different units | UNCOVERED | N4 | `GameDataList` |
| `age` / `mido_schedule` | Different units | UNCOVERED | N4 | `GameDataList` |
| `age` / `reward_bridge` | Different units | UNCOVERED | N4 | `GameDataList` |
| `bags` / `custom_items` | Different units | UNCOVERED | N4 | `GetPouchContent` |
| `bags` / `event_models` | Different units | UNCOVERED | N4 | `Dm_SY_GetInEvent` |
| `bags` / `keys` | Same unit | COVERED E11 | N4 | `GetPouchContent` |
| `bags` / `ocarina` | Same unit | UNCOVERED | N4 | `Dm_SY_GetInEvent`, `GetPouchContent` |
| `bags` / `progressive` | Same unit | UNCOVERED | N4 | `GetPouchContent` |
| `bags` / `progressive_bonus` | Different units | UNCOVERED | N4 | `GetPouchContent` |
| `bags` / `scene_gifts` | Different units | UNCOVERED | N4 | `GetPouchContent` |
| `bags` / `scene_handoff` | Different units | COVERED E17 | N4 | `GetPouchContent` |
| `bags` / `scrubs` | Different units | COVERED E20 | N4 | `Dm_SY_GetInEvent` |
| `big_poes` / `custom_items` | Different units | UNCOVERED | N1 | `Mals` |
| `big_poes` / `dampe_refusal` | Different units | UNCOVERED | N1 | `Mals` |
| `big_poes` / `event_lines` | Same unit | COVERED E1 | N6 | `Mals` |
| `big_poes` / `gifts` | Different units | UNCOVERED | N4 | `Npc_Hylia_048_BottleShop`, `Mals` |
| `big_poes` / `giver_hint` | Different units | UNCOVERED | N1 | `Mals` |
| `big_poes` / `gossip_hint` | Different units | UNCOVERED | N1 | `Mals` |
| `big_poes` / `keys` | Different units | UNCOVERED | N1 | `Mals` |
| `big_poes` / `scrub_hint` | Different units | UNCOVERED | N1 | `Mals` |
| `big_poes` / `sheik_hint` | Different units | UNCOVERED | N1 | `Mals` |
| `big_poes` / `static_hint` | Different units | UNCOVERED | N1 | `Mals` |
| `big_poes` / `talon` | Different units | UNCOVERED | N1 | `Mals` |
| `big_poes` / `trials` | Different units | UNCOVERED | N1 | `Mals` |
| `chests` / `drops` | Different units | UNCOVERED | N2 | `Banc/DodongoCavern/DodongoCavern_Static.bcett.byml.zs`, `Banc/FireTemple/FireTemple_Static.bcett.byml.zs`, `Banc/ForestTemple/ForestTemple_Static.bcett.byml.zs`, `Banc/InsideJabuJabuBelly/InsideJabuJabuBelly_Static.bcett.byml.zs`, `Banc/InsideTheDekuTree/InsideTheDekuTree_Static.bcett.byml.zs`, `Banc/ShadowTemple/ShadowTemple_Static.bcett.byml.zs`, `Banc/SpiritTemple/SpiritTemple_Static.bcett.byml.zs`, `Banc/WaterTemple/WaterTemple_Static.bcett.byml.zs` |
| `chests` / `entrances` | Different units | UNCOVERED | N2 | `Banc/DeathMountainCrater/DeathMountainCrater_Adult_Static.bcett.byml.zs`, `Banc/DeathMountainCrater/DeathMountainCrater_Child_Static.bcett.byml.zs`, `Banc/FireTemple/FireTemple_Static.bcett.byml.zs`, `Banc/ForestTemple/ForestTemple_Static.bcett.byml.zs`, `Banc/SacredForestMeadow/SacredForestMeadow_Adult_Static.bcett.byml.zs`, `Banc/SacredForestMeadow/SacredForestMeadow_Child_Static.bcett.byml.zs` |
| `chests` / `floor_keys` | Different units | UNCOVERED | N2 | `Banc/BottomOfTheWell/BottomOfTheWell_Static.bcett.byml.zs` |
| `chests` / `freestanding` | Different units | UNCOVERED | N2 | `Banc/DeathMountainCrater/DeathMountainCrater_Adult_Static.bcett.byml.zs`, `Banc/DeathMountainCrater/DeathMountainCrater_Child_Static.bcett.byml.zs`, `Banc/DesertColossus/DesertColossus_Adult_Static.bcett.byml.zs`, `Banc/DesertColossus/DesertColossus_Child_Static.bcett.byml.zs`, `Banc/GerudoValley/GerudoValley_Adult_Static.bcett.byml.zs`, `Banc/GerudoValley/GerudoValley_Child_Static.bcett.byml.zs`, `Banc/Graveyard/Graveyard_Adult_Static.bcett.byml.zs`, `Banc/Graveyard/Graveyard_Child_Static.bcett.byml.zs`, `Banc/HyruleField/HyruleField_Adult_Static.bcett.byml.zs`, `Banc/HyruleField/HyruleField_Child_Static.bcett.byml.zs` |
| `chests` / `longshot_vines` | Different units | COVERED E12 | N2 | `Banc/HyruleField/HyruleField_Adult_Dynamic.bcett.byml.zs`, `Banc/HyruleField/HyruleField_Child_Dynamic.bcett.byml.zs` |
| `chests` / `rupees` | Different units | UNCOVERED | N2 | `Banc/DeathMountainCrater/DeathMountainCrater_Adult_Dynamic.bcett.byml.zs`, `Banc/DeathMountainCrater/DeathMountainCrater_Child_Dynamic.bcett.byml.zs`, `Banc/DeathMountainTrail/DeathMountainTrail_Adult_Dynamic.bcett.byml.zs`, `Banc/DeathMountainTrail/DeathMountainTrail_Child_Dynamic.bcett.byml.zs`, `Banc/Graveyard/Graveyard_Adult_Dynamic.bcett.byml.zs`, `Banc/HyruleField/HyruleField_Adult_Dynamic.bcett.byml.zs`, `Banc/HyruleField/HyruleField_Child_Dynamic.bcett.byml.zs`, `Banc/HyruleField/HyruleField_Child_Static.bcett.byml.zs`, `Banc/KokiriForest/KokiriForest_Adult_Dynamic.bcett.byml.zs`, `Banc/KokiriForest/KokiriForest_Child_Dynamic.bcett.byml.zs`, `Banc/ZoraFountain/ZoraFountain_Adult_Dynamic.bcett.byml.zs`, `Banc/ZoraRiver/ZoraRiver_Adult_Dynamic.bcett.byml.zs`, `Banc/ZoraRiver/ZoraRiver_Child_Dynamic.bcett.byml.zs` |
| `chests` / `saria_farewell` | Different units | UNCOVERED | N2 | `Banc/KokiriForest/KokiriForest_Child_Static.bcett.byml.zs` |
| `chests` / `shops` | Different units | UNCOVERED | N2 | `Banc/GoronCity/GoronCity_Adult_Static.bcett.byml.zs`, `Banc/GoronCity/GoronCity_Child_Static.bcett.byml.zs`, `Banc/KokiriForest/KokiriForest_Adult_Static.bcett.byml.zs`, `Banc/KokiriForest/KokiriForest_Child_Static.bcett.byml.zs`, `Banc/ZoraDomain/ZoraDomain_Child_Static.bcett.byml.zs` |
| `chests` / `talon` | Different units | UNCOVERED | N2 | `Banc/HyruleField/HyruleField_Child_Static.bcett.byml.zs` |
| `chests` / `tokens` | Different units | COVERED E2 | N2 | `Banc/BottomOfTheWell/BottomOfTheWell_Static.bcett.byml.zs`, `Banc/DeathMountainCrater/DeathMountainCrater_Child_Static.bcett.byml.zs`, `Banc/DesertColossus/DesertColossus_Adult_Static.bcett.byml.zs`, `Banc/DesertColossus/DesertColossus_Child_Static.bcett.byml.zs`, `Banc/DodongoCavern/DodongoCavern_Static.bcett.byml.zs`, `Banc/FireTemple/FireTemple_Static.bcett.byml.zs`, `Banc/ForestTemple/ForestTemple_Static.bcett.byml.zs`, `Banc/GerudoFortress/GerudoFortress_Adult_Static.bcett.byml.zs`, `Banc/GerudoValley/GerudoValley_Adult_Static.bcett.byml.zs`, `Banc/GerudoValley/GerudoValley_Child_Static.bcett.byml.zs`, `Banc/GoronCity/GoronCity_Adult_Static.bcett.byml.zs`, `Banc/GoronCity/GoronCity_Child_Static.bcett.byml.zs`, `Banc/Graveyard/Graveyard_Adult_Static.bcett.byml.zs`, `Banc/Graveyard/Graveyard_Child_Static.bcett.byml.zs`, `Banc/HountedWasteland/HountedWasteland_Adult_Static.bcett.byml.zs`, `Banc/HountedWasteland/HountedWasteland_Child_Static.bcett.byml.zs`, `Banc/HyruleField/HyruleField_Adult_Static.bcett.byml.zs`, `Banc/HyruleField/HyruleField_Child_Static.bcett.byml.zs`, `Banc/IceCavern/IceCavern_Static.bcett.byml.zs`, `Banc/InsideJabuJabuBelly/InsideJabuJabuBelly_Static.bcett.byml.zs`, `Banc/InsideTheDekuTree/InsideTheDekuTree_Static.bcett.byml.zs`, `Banc/KokiriForest/KokiriForest_Adult_Static.bcett.byml.zs`, `Banc/KokiriForest/KokiriForest_Child_Static.bcett.byml.zs`, `Banc/SacredForestMeadow/SacredForestMeadow_Adult_Static.bcett.byml.zs`, `Banc/ShadowTemple/ShadowTemple_Static.bcett.byml.zs`, `Banc/SpiritTemple/SpiritTemple_Static.bcett.byml.zs`, `Banc/WaterTemple/WaterTemple_Static.bcett.byml.zs` |
| `custom_items` / `dampe_refusal` | Different units | UNCOVERED | N1 | `Mals` |
| `custom_items` / `event_lines` | Different units | UNCOVERED | N1 | `Mals` |
| `custom_items` / `event_models` | Different units | UNCOVERED | N8 | `ActorInfo`, `GameActorInfo` |
| `custom_items` / `floor_keys` | Different units | UNCOVERED | N8 | `ActorInfo`, `GameActorInfo`, `PouchActorInfo` |
| `custom_items` / `getitem` | Different units | COVERED E23 | N8 | `ActorInfo` |
| `custom_items` / `gifts` | Different units | UNCOVERED | N1 | `Mals` |
| `custom_items` / `giver_hint` | Different units | UNCOVERED | N1 | `Mals` |
| `custom_items` / `gossip_hint` | Different units | UNCOVERED | N1 | `Mals` |
| `custom_items` / `jail_keys` | Different units | UNCOVERED | N8 | `ActorInfo`, `PouchActorInfo` |
| `custom_items` / `keys` | Different units | UNCOVERED | N4 | `GetPouchContent`, `Mals` |
| `custom_items` / `large_get` | Different units | COVERED E27 | N8 | `PouchActorInfo` |
| `custom_items` / `ocarina` | Different units | UNCOVERED | N4 | `GetPouchContent` |
| `custom_items` / `ocarina_pickups` | Different units | UNCOVERED | N8 | `ActorInfo`, `GameActorInfo`, `PouchActorInfo` |
| `custom_items` / `progressive` | Different units | UNCOVERED | N4 | `GetPouchContent` |
| `custom_items` / `progressive_bonus` | Different units | UNCOVERED | N4 | `GetPouchContent` |
| `custom_items` / `saria_farewell` | Different units | COVERED E27 | N8 | `ActorInfo`, `GameActorInfo` |
| `custom_items` / `scene_gifts` | Different units | UNCOVERED | N4 | `GetPouchContent` |
| `custom_items` / `scene_handoff` | Different units | UNCOVERED | N4 | `GetPouchContent` |
| `custom_items` / `scrub_hint` | Different units | UNCOVERED | N1 | `Mals` |
| `custom_items` / `sheik_hint` | Different units | UNCOVERED | N1 | `Mals` |
| `custom_items` / `songs` | Different units | COVERED E23 | N8 | `ActorInfo`, `GameActorInfo`, `PouchActorInfo` |
| `custom_items` / `static_hint` | Different units | UNCOVERED | N1 | `Mals` |
| `custom_items` / `talon` | Different units | UNCOVERED | N1 | `Mals` |
| `custom_items` / `tokens` | Different units | COVERED E23 | N8 | `ActorInfo`, `GameActorInfo`, `PouchActorInfo` |
| `custom_items` / `trials` | Different units | UNCOVERED | N1 | `Mals` |
| `custom_items` / `world_pickups` | Different units | UNCOVERED | N8 | `ActorInfo`, `GameActorInfo`, `PouchActorInfo` |
| `dampe_first_race` / `dampe_safety` | Different units | COVERED E3 | N4 | `MiniGame_DampeRace` |
| `dampe_refusal` / `event_lines` | Different units | UNCOVERED | N1 | `Mals` |
| `dampe_refusal` / `gifts` | Different units | UNCOVERED | N1 | `Mals` |
| `dampe_refusal` / `giver_hint` | Different units | UNCOVERED | N1 | `Mals` |
| `dampe_refusal` / `gossip_hint` | Different units | UNCOVERED | N1 | `Mals` |
| `dampe_refusal` / `keys` | Different units | UNCOVERED | N1 | `Mals` |
| `dampe_refusal` / `scrub_hint` | Different units | UNCOVERED | N1 | `Mals` |
| `dampe_refusal` / `sheik_hint` | Different units | UNCOVERED | N1 | `Mals` |
| `dampe_refusal` / `static_hint` | Different units | UNCOVERED | N1 | `Mals` |
| `dampe_refusal` / `talon` | Different units | UNCOVERED | N1 | `Mals` |
| `dampe_refusal` / `trials` | Different units | UNCOVERED | N1 | `Mals` |
| `darunia` / `door` | Different units | COVERED E5 | N4 | `DoorOfTime` |
| `darunia` / `event_models` | Different units | UNCOVERED | N5 | `Dm_Goron_0030` |
| `darunia` / `gifts` | Same unit | UNCOVERED | N5 | `Dm_Goron_0030` |
| `darunia` / `master_sword` | Different units | UNCOVERED | N4 | `DoorOfTime` |
| `darunia` / `progressive_bonus` | Same unit | UNCOVERED | N7 | `Dm_Goron_0030` |
| `darunia` / `scene_handoff` | Different units | UNCOVERED | N4 | `DoorOfTime` |
| `door` / `flags` | Different units | UNCOVERED | N4 | `GameDataList` |
| `door` / `gamedata` | Different units | UNCOVERED | N4 | `GameDataList` |
| `door` / `gifts` | Different units | UNCOVERED | N4 | `Goto_HyruleCastle`, `GameDataList` |
| `door` / `master_sword` | Different units | UNCOVERED | N4 | `DoorOfTime` |
| `door` / `mido_schedule` | Different units | UNCOVERED | N4 | `GameDataList` |
| `door` / `reward_bridge` | Different units | UNCOVERED | N4 | `GameDataList` |
| `door` / `saria_farewell` | Different units | COVERED E6 | N4 | `Goto_HyruleCastle` |
| `door` / `scene_handoff` | Different units | COVERED E6 | N4 | `DoorOfTime`, `Goto_HyruleCastle` |
| `door` / `shops` | Different units | UNCOVERED | N2 | `Banc/Market/Market_Child_Static.bcett.byml.zs` |
| `door` / `tokens` | Different units | UNCOVERED | N2 | `Banc/Market/Market_Child_Static.bcett.byml.zs` |
| `drops` / `entrances` | Different units | UNCOVERED | N2 | `Banc/FireTemple/FireTemple_Static.bcett.byml.zs`, `Banc/ForestTemple/ForestTemple_Static.bcett.byml.zs` |
| `drops` / `tokens` | Different units | UNCOVERED | N2 | `Banc/DodongoCavern/DodongoCavern_Static.bcett.byml.zs`, `Banc/FireTemple/FireTemple_Static.bcett.byml.zs`, `Banc/ForestTemple/ForestTemple_Static.bcett.byml.zs`, `Banc/InsideJabuJabuBelly/InsideJabuJabuBelly_Static.bcett.byml.zs`, `Banc/InsideTheDekuTree/InsideTheDekuTree_Static.bcett.byml.zs`, `Banc/ShadowTemple/ShadowTemple_Static.bcett.byml.zs`, `Banc/SpiritTemple/SpiritTemple_Static.bcett.byml.zs`, `Banc/WaterTemple/WaterTemple_Static.bcett.byml.zs` |
| `entrances` / `freestanding` | Different units | UNCOVERED | N2 | `Banc/DeathMountainCrater/DeathMountainCrater_Adult_Static.bcett.byml.zs`, `Banc/DeathMountainCrater/DeathMountainCrater_Child_Static.bcett.byml.zs` |
| `entrances` / `tokens` | Different units | UNCOVERED | N2 | `Banc/DeathMountainCrater/DeathMountainCrater_Child_Static.bcett.byml.zs`, `Banc/FireTemple/FireTemple_Static.bcett.byml.zs`, `Banc/ForestTemple/ForestTemple_Static.bcett.byml.zs`, `Banc/SacredForestMeadow/SacredForestMeadow_Adult_Static.bcett.byml.zs` |
| `equipment` / `master_sword` | Same unit | COVERED E13 | N4 | `ReplaceEquipmentForEraChange` |
| `event_lines` / `gifts` | Different units | UNCOVERED | N1 | `Mals` |
| `event_lines` / `giver_hint` | Different units | COVERED E9 | N1 | `Mals` |
| `event_lines` / `gossip_hint` | Different units | UNCOVERED | N1 | `Mals` |
| `event_lines` / `keys` | Different units | UNCOVERED | N1 | `Mals` |
| `event_lines` / `scrub_hint` | Different units | UNCOVERED | N1 | `Mals` |
| `event_lines` / `sheik_hint` | Different units | UNCOVERED | N1 | `Mals` |
| `event_lines` / `static_hint` | Different units | UNCOVERED | N1 | `Mals` |
| `event_lines` / `talon` | Different units | UNCOVERED | N1 | `Mals` |
| `event_lines` / `trials` | Different units | UNCOVERED | N1 | `Mals` |
| `event_models` / `floor_keys` | Different units | UNCOVERED | N8 | `ActorInfo`, `GameActorInfo` |
| `event_models` / `getitem` | Different units | UNCOVERED | N8 | `ActorInfo` |
| `event_models` / `gifts` | Different units | COVERED E7 | N4 | `Dm_Kokiri_0155`, `Dm_MelodyGet_Time`, `Dm_Goron_0030`, `Dm_HrlCastle_0050`, `Dm_LostWood_0040`, `Dm_DeathMtTrail_0050`, `Npc_Goron_Biggoron_Adult`, `Dm_TimeTemple_0130` |
| `event_models` / `jail_keys` | Different units | UNCOVERED | N8 | `ActorInfo` |
| `event_models` / `ocarina` | Different units | UNCOVERED | N4 | `Dm_MelodyGet_Time`, `Dm_SY_GetInEvent` |
| `event_models` / `ocarina_pickups` | Different units | UNCOVERED | N3 | `ActorInfo`, `GameActorInfo`, `ELink` |
| `event_models` / `rewards` | Different units | UNCOVERED | N4 | `Dm_SageRoom_0005`, `Dm_Kokiri_0130`, `Dm_DeathMtTrail_0025`, `Dm_ZoraFountain_0030`, `Dm_Awake_Forest_Get.110`, `Dm_Awake_Fire_Get.110`, `Dm_Awake_Water_Get.110`, `Dm_Awake_Shadow_Get.110`, `Dm_Awake_Spirit_Get.110` |
| `event_models` / `saria_farewell` | Different units | UNCOVERED | N8 | `Dm_Kokiri_0155`, `Dm_Kokiri_0150`, `ActorInfo`, `GameActorInfo` |
| `event_models` / `scene_gifts` | Different units | UNCOVERED | N4 | `Dm_Kokiri_0155`, `Dm_MelodyGet_Time` |
| `event_models` / `scrubs` | Different units | UNCOVERED | N4 | `Dm_SY_GetInEvent` |
| `event_models` / `songs` | Different units | COVERED E22 | N3 | `ActorInfo`, `GameActorInfo`, `ELink` |
| `event_models` / `tokens` | Different units | UNCOVERED | N8 | `ActorInfo`, `GameActorInfo` |
| `event_models` / `world_pickups` | Different units | UNCOVERED | N3 | `ActorInfo`, `GameActorInfo`, `ELink` |
| `flags` / `gamedata` | Different units | UNCOVERED | N4 | `GameDataList` |
| `flags` / `gifts` | Same unit | UNCOVERED | N4 | `GameDataList` |
| `flags` / `mido_schedule` | Different units | UNCOVERED | N4 | `GameDataList` |
| `flags` / `reward_bridge` | Different units | UNCOVERED | N4 | `GameDataList` |
| `floor_keys` / `getitem` | Different units | UNCOVERED | N8 | `ActorInfo` |
| `floor_keys` / `jail_keys` | Different units | UNCOVERED | N8 | `ActorInfo`, `PouchActorInfo` |
| `floor_keys` / `large_get` | Different units | UNCOVERED | N8 | `PouchActorInfo` |
| `floor_keys` / `ocarina_pickups` | Different units | UNCOVERED | N8 | `ActorInfo`, `GameActorInfo`, `PouchActorInfo` |
| `floor_keys` / `saria_farewell` | Different units | UNCOVERED | N8 | `ActorInfo`, `GameActorInfo` |
| `floor_keys` / `songs` | Different units | UNCOVERED | N8 | `ActorInfo`, `GameActorInfo`, `PouchActorInfo` |
| `floor_keys` / `tokens` | Different units | UNCOVERED | N2 | `ActorInfo`, `GameActorInfo`, `PouchActorInfo`, `Banc/BottomOfTheWell/BottomOfTheWell_Static.bcett.byml.zs` |
| `floor_keys` / `world_pickups` | Different units | UNCOVERED | N8 | `ActorInfo`, `GameActorInfo`, `PouchActorInfo` |
| `fortress` / `master_sword` | Different units | COVERED E8 | N4 | `Dm_SY_BancChangeArrive` |
| `fortress` / `scene_handoff` | Different units | COVERED E8 | N4 | `Dm_SY_BancChangeArrive` |
| `freestanding` / `rupees` | Different units | UNCOVERED | N2 | `Banc/HyruleField/HyruleField_Child_Static.bcett.byml.zs` |
| `freestanding` / `shops` | Different units | UNCOVERED | N2 | `Banc/KakarikoVillage/KakarikoVillage_Adult_Alternative_Static.bcett.byml.zs`, `Banc/KakarikoVillage/KakarikoVillage_Adult_Static.bcett.byml.zs` |
| `freestanding` / `talon` | Different units | UNCOVERED | N2 | `Banc/HyruleField/HyruleField_Child_Static.bcett.byml.zs` |
| `freestanding` / `tokens` | Different units | UNCOVERED | N2 | `Banc/DeathMountainCrater/DeathMountainCrater_Child_Static.bcett.byml.zs`, `Banc/DeathMountainTrail/DeathMountainTrail_Adult_Static.bcett.byml.zs`, `Banc/DeathMountainTrail/DeathMountainTrail_Child_Static.bcett.byml.zs`, `Banc/DesertColossus/DesertColossus_Adult_Static.bcett.byml.zs`, `Banc/DesertColossus/DesertColossus_Child_Static.bcett.byml.zs`, `Banc/GerudoValley/GerudoValley_Adult_Static.bcett.byml.zs`, `Banc/GerudoValley/GerudoValley_Child_Static.bcett.byml.zs`, `Banc/Graveyard/Graveyard_Adult_Static.bcett.byml.zs`, `Banc/Graveyard/Graveyard_Child_Static.bcett.byml.zs`, `Banc/HyruleField/HyruleField_Adult_Static.bcett.byml.zs`, `Banc/HyruleField/HyruleField_Child_Static.bcett.byml.zs`, `Banc/KakarikoVillage/KakarikoVillage_Adult_Alternative_Static.bcett.byml.zs`, `Banc/KakarikoVillage/KakarikoVillage_Adult_Static.bcett.byml.zs`, `Banc/KakarikoVillage/KakarikoVillage_Child_Static.bcett.byml.zs`, `Banc/ZoraFountain/ZoraFountain_Adult_Static.bcett.byml.zs`, `Banc/ZoraRiver/ZoraRiver_Adult_Static.bcett.byml.zs`, `Banc/ZoraRiver/ZoraRiver_Child_Static.bcett.byml.zs` |
| `gamedata` / `gifts` | Different units | COVERED E21 | N4 | `GameDataList` |
| `gamedata` / `mido_schedule` | Different units | UNCOVERED | N4 | `GameDataList` |
| `gamedata` / `reward_bridge` | Different units | UNCOVERED | N4 | `GameDataList` |
| `getitem` / `jail_keys` | Different units | UNCOVERED | N8 | `ActorInfo` |
| `getitem` / `ocarina_pickups` | Different units | UNCOVERED | N8 | `ActorInfo` |
| `getitem` / `saria_farewell` | Different units | UNCOVERED | N8 | `ActorInfo` |
| `getitem` / `songs` | Different units | COVERED E23 | N8 | `ActorInfo` |
| `getitem` / `tokens` | Different units | COVERED E23 | N8 | `ActorInfo` |
| `getitem` / `world_pickups` | Different units | UNCOVERED | N8 | `ActorInfo` |
| `gifts` / `giver_hint` | Different units | UNCOVERED | N1 | `Mals` |
| `gifts` / `gossip_hint` | Different units | UNCOVERED | N1 | `Mals` |
| `gifts` / `keys` | Different units | UNCOVERED | N4 | `Mals`, `GameAnalyzedEventInfo` |
| `gifts` / `mido_schedule` | Different units | UNCOVERED | N4 | `GameDataList` |
| `gifts` / `ocarina` | Same unit | UNCOVERED | N4 | `Dm_MelodyGet_Time` |
| `gifts` / `progressive` | Different units | UNCOVERED | N4 | `GameAnalyzedEventInfo` |
| `gifts` / `receive_event` | Different units | UNCOVERED | N4 | `GameAnalyzedEventInfo` |
| `gifts` / `reward_bridge` | Different units | UNCOVERED | N4 | `GameDataList` |
| `gifts` / `saria_farewell` | Different units | UNCOVERED | N4 | `Goto_HyruleCastle`, `Dm_Kokiri_0155` |
| `gifts` / `scene_gifts` | Same unit | UNCOVERED | N4 | `Dm_Kokiri_0155`, `Dm_MelodyGet_Time`, `GameAnalyzedEventInfo` |
| `gifts` / `scene_handoff` | Different units | COVERED E18 | N4 | `Goto_HyruleCastle`, `Npc_Hylia_009_Adult`, `GameAnalyzedEventInfo` |
| `gifts` / `scrub_hint` | Different units | UNCOVERED | N1 | `Mals` |
| `gifts` / `sheik_hint` | Different units | UNCOVERED | N1 | `Mals` |
| `gifts` / `skull_kid` | Different units | UNCOVERED | N4 | `Npc_SkullKid_Child_02` |
| `gifts` / `start_items` | Same unit | UNCOVERED | N7 | `Npc_Hylia_009_Adult` |
| `gifts` / `static_hint` | Different units | UNCOVERED | N1 | `Mals` |
| `gifts` / `talon` | Different units | COVERED E26 | N4 | `Minigame_FindOutCucco`, `Mals` |
| `gifts` / `trials` | Different units | UNCOVERED | N1 | `Mals` |
| `giver_hint` / `gossip_hint` | Different units | UNCOVERED | N1 | `Mals` |
| `giver_hint` / `keys` | Different units | UNCOVERED | N1 | `Mals` |
| `giver_hint` / `scrub_hint` | Different units | UNCOVERED | N1 | `Mals` |
| `giver_hint` / `sheik_hint` | Different units | UNCOVERED | N1 | `Mals` |
| `giver_hint` / `static_hint` | Different units | COVERED E10 | N1 | `Mals` |
| `giver_hint` / `talon` | Different units | UNCOVERED | N1 | `Mals` |
| `giver_hint` / `trials` | Different units | UNCOVERED | N1 | `Mals` |
| `gossip_hint` / `keys` | Different units | UNCOVERED | N1 | `Mals` |
| `gossip_hint` / `scrub_hint` | Different units | UNCOVERED | N1 | `Mals` |
| `gossip_hint` / `sheik_hint` | Different units | UNCOVERED | N1 | `Mals` |
| `gossip_hint` / `static_hint` | Different units | UNCOVERED | N1 | `Mals` |
| `gossip_hint` / `talon` | Different units | UNCOVERED | N1 | `Mals` |
| `gossip_hint` / `trials` | Different units | UNCOVERED | N1 | `Mals` |
| `jail_keys` / `large_get` | Different units | UNCOVERED | N8 | `PouchActorInfo` |
| `jail_keys` / `ocarina_pickups` | Different units | UNCOVERED | N8 | `ActorInfo`, `PouchActorInfo` |
| `jail_keys` / `saria_farewell` | Different units | UNCOVERED | N8 | `ActorInfo` |
| `jail_keys` / `songs` | Different units | UNCOVERED | N8 | `ActorInfo`, `PouchActorInfo` |
| `jail_keys` / `tokens` | Different units | UNCOVERED | N8 | `ActorInfo`, `PouchActorInfo` |
| `jail_keys` / `world_pickups` | Different units | UNCOVERED | N8 | `ActorInfo`, `PouchActorInfo` |
| `keys` / `ocarina` | Different units | UNCOVERED | N4 | `GetPouchContent` |
| `keys` / `progressive` | Different units | UNCOVERED | N4 | `GetPouchContent`, `EventSetting`, `GameAnalyzedEventInfo` |
| `keys` / `progressive_bonus` | Different units | UNCOVERED | N4 | `GetPouchContent` |
| `keys` / `receive_event` | Different units | UNCOVERED | N4 | `EventSetting`, `GameAnalyzedEventInfo` |
| `keys` / `scene_gifts` | Different units | UNCOVERED | N4 | `GetPouchContent`, `GameAnalyzedEventInfo` |
| `keys` / `scene_handoff` | Different units | UNCOVERED | N4 | `GetPouchContent`, `EventSetting`, `GameAnalyzedEventInfo` |
| `keys` / `scrub_hint` | Different units | UNCOVERED | N1 | `Mals` |
| `keys` / `sheik_hint` | Different units | UNCOVERED | N1 | `Mals` |
| `keys` / `static_hint` | Different units | UNCOVERED | N1 | `Mals` |
| `keys` / `talon` | Different units | UNCOVERED | N1 | `Mals` |
| `keys` / `trials` | Different units | UNCOVERED | N1 | `Mals` |
| `large_get` / `ocarina_pickups` | Different units | COVERED E14 | N8 | `PouchActorInfo` |
| `large_get` / `songs` | Different units | COVERED E14 | N8 | `PouchActorInfo` |
| `large_get` / `tokens` | Different units | COVERED E14 | N8 | `PouchActorInfo` |
| `large_get` / `world_pickups` | Different units | UNCOVERED | N8 | `PouchActorInfo` |
| `longshot_vines` / `rupees` | Different units | UNCOVERED | N2 | `Banc/HyruleField/HyruleField_Adult_Dynamic.bcett.byml.zs`, `Banc/HyruleField/HyruleField_Child_Dynamic.bcett.byml.zs` |
| `master_sword` / `reward_bridge` | Different units | UNCOVERED | N4 | `AllSage` |
| `master_sword` / `scene_handoff` | Different units | UNCOVERED | N4 | `DoorOfTime`, `AllSage`, `Dm_SY_BancChangeArrive` |
| `mido_schedule` / `reward_bridge` | Different units | UNCOVERED | N4 | `GameDataList` |
| `ocarina` / `ocarina_receipt` | Same unit | COVERED E25 | N4 | `Dm_SY_Get`, `Dm_SY_Get_WithoutPlayer` |
| `ocarina` / `progressive` | Different units | UNCOVERED | N4 | `GetPouchContent` |
| `ocarina` / `progressive_bonus` | Different units | UNCOVERED | N4 | `GetPouchContent` |
| `ocarina` / `saria_farewell` | Different units | UNCOVERED | N4 | `Dm_Kokiri_0155` |
| `ocarina` / `scene_gifts` | Different units | UNCOVERED | N4 | `Dm_MelodyGet_Time`, `GetPouchContent` |
| `ocarina` / `scene_handoff` | Different units | COVERED E19 | N4 | `GetPouchContent` |
| `ocarina` / `scrubs` | Same unit | UNCOVERED | N4 | `Dm_SY_GetInEvent` |
| `ocarina_pickups` / `saria_farewell` | Different units | UNCOVERED | N8 | `ActorInfo`, `GameActorInfo` |
| `ocarina_pickups` / `songs` | Different units | COVERED E14 | N3 | `ActorInfo`, `GameActorInfo`, `PouchActorInfo`, `ELink` |
| `ocarina_pickups` / `tokens` | Different units | COVERED E14 | N8 | `ActorInfo`, `GameActorInfo`, `PouchActorInfo` |
| `ocarina_pickups` / `world_pickups` | Different units | COVERED E16 | N3 | `ActorInfo`, `GameActorInfo`, `PouchActorInfo`, `ELink` |
| `progressive` / `progressive_bonus` | Different units | UNCOVERED | N4 | `GetPouchContent` |
| `progressive` / `receive_event` | Different units | UNCOVERED | N4 | `EventSetting`, `GameAnalyzedEventInfo` |
| `progressive` / `scene_gifts` | Different units | UNCOVERED | N4 | `GetPouchContent`, `GameAnalyzedEventInfo` |
| `progressive` / `scene_handoff` | Different units | UNCOVERED | N4 | `GetPouchContent`, `EventSetting`, `GameAnalyzedEventInfo` |
| `progressive_bonus` / `scene_gifts` | Different units | UNCOVERED | N4 | `GetPouchContent` |
| `progressive_bonus` / `scene_handoff` | Different units | UNCOVERED | N4 | `GetPouchContent` |
| `receive_event` / `scene_gifts` | Different units | UNCOVERED | N4 | `GameAnalyzedEventInfo` |
| `receive_event` / `scene_handoff` | Different units | UNCOVERED | N4 | `EventSetting`, `GameAnalyzedEventInfo` |
| `reward_bridge` / `scene_handoff` | Different units | UNCOVERED | N4 | `AllSage` |
| `rupees` / `talon` | Different units | UNCOVERED | N2 | `Banc/HyruleField/HyruleField_Child_Static.bcett.byml.zs` |
| `rupees` / `tokens` | Different units | UNCOVERED | N2 | `Banc/HyruleField/HyruleField_Child_Static.bcett.byml.zs` |
| `saria_farewell` / `scene_gifts` | Different units | UNCOVERED | N4 | `Dm_Kokiri_0155` |
| `saria_farewell` / `scene_handoff` | Different units | UNCOVERED | N4 | `Goto_HyruleCastle` |
| `saria_farewell` / `shops` | Different units | UNCOVERED | N2 | `Banc/KokiriForest/KokiriForest_Child_Static.bcett.byml.zs` |
| `saria_farewell` / `songs` | Different units | UNCOVERED | N8 | `ActorInfo`, `GameActorInfo` |
| `saria_farewell` / `tokens` | Different units | COVERED E27 | N2 | `ActorInfo`, `GameActorInfo`, `Banc/KokiriForest/KokiriForest_Child_Static.bcett.byml.zs` |
| `saria_farewell` / `world_pickups` | Different units | UNCOVERED | N8 | `ActorInfo`, `GameActorInfo` |
| `scene_gifts` / `scene_handoff` | Different units | UNCOVERED | N4 | `GetPouchContent`, `GameAnalyzedEventInfo` |
| `scene_handoff` / `start_items` | Different units | UNCOVERED | N4 | `Npc_Hylia_009_Adult` |
| `scrub_hint` / `scrubs` | Same unit | COVERED E24 | N4 | `Enemy_Scrub_Business_Common` |
| `scrub_hint` / `sheik_hint` | Different units | UNCOVERED | N1 | `Mals` |
| `scrub_hint` / `static_hint` | Different units | UNCOVERED | N1 | `Mals` |
| `scrub_hint` / `talon` | Different units | UNCOVERED | N1 | `Mals` |
| `scrub_hint` / `trials` | Different units | UNCOVERED | N1 | `Mals` |
| `sheik_hint` / `static_hint` | Different units | UNCOVERED | N1 | `Mals` |
| `sheik_hint` / `talon` | Different units | UNCOVERED | N1 | `Mals` |
| `sheik_hint` / `trials` | Different units | UNCOVERED | N1 | `Mals` |
| `shops` / `tokens` | Different units | UNCOVERED | N2 | `Banc/GoronCity/GoronCity_Adult_Static.bcett.byml.zs`, `Banc/GoronCity/GoronCity_Child_Static.bcett.byml.zs`, `Banc/KakarikoVillage/KakarikoVillage_Adult_Alternative_Static.bcett.byml.zs`, `Banc/KakarikoVillage/KakarikoVillage_Adult_Static.bcett.byml.zs`, `Banc/KokiriForest/KokiriForest_Adult_Static.bcett.byml.zs`, `Banc/KokiriForest/KokiriForest_Child_Static.bcett.byml.zs`, `Banc/Market/Market_Child_Static.bcett.byml.zs`, `Banc/ZoraDomain/ZoraDomain_Adult_Alternative_Static.bcett.byml.zs`, `Banc/ZoraDomain/ZoraDomain_Adult_Static.bcett.byml.zs` |
| `songs` / `tokens` | Different units | COVERED E23 | N8 | `ActorInfo`, `GameActorInfo`, `PouchActorInfo` |
| `songs` / `world_pickups` | Different units | COVERED E15 | N3 | `ActorInfo`, `GameActorInfo`, `PouchActorInfo`, `ELink` |
| `static_hint` / `talon` | Different units | UNCOVERED | N1 | `Mals` |
| `static_hint` / `trials` | Different units | UNCOVERED | N1 | `Mals` |
| `talon` / `tokens` | Different units | UNCOVERED | N2 | `Banc/HyruleField/HyruleField_Child_Static.bcett.byml.zs` |
| `talon` / `trials` | Different units | UNCOVERED | N1 | `Mals` |
| `tokens` / `world_pickups` | Different units | UNCOVERED | N8 | `ActorInfo`, `GameActorInfo`, `PouchActorInfo` |

## Complete writer activation and unit inventory

Each canonical writer name below is the same identifier used by the pair table and test declaration.
File paths for every shared target are enumerated in `FILES`; complete native Banc target lists follow below.
M01–M13 refer to the message-unit table above, including their enclosing physical archive.

| Writer | Activation | Edited unit(s) |
|---|---|---|
| `age` | logic.free_time_travel=True | Market adult Sheik AI group; new Clawshot.TempleSheik.Presence BoolExp |
| `bags` | Every seed; shared positive grants, after source-specific edits | GetPouchContent/Event0 incoming edges/entries; all shared hand-over positive grants; literal source grants handled inside gifts |
| `big_poes` | big_poe_count differs from 5 | Collector seven threshold Value fields and Event42 history continuation; M05 messages |
| `bombs` | logic.bombs_without_bracelet=True | Item_Bomb pack ActorParam LiftableRef and new private Clawshot_BagBomb LiftableParam member |
| `chests` | Chest shuffle; changed reward or compiled source grant | Census chest Hash: Dynamic drop/substitute/get-event fields; every physical copy |
| `custom_items` | Public API: Nothing/foreign placements or possessive_text | Three registries insert Item_Clawshot_* rows; new packs; GetPouchContent DefaultGetMessage continuation; M02 messages |
| `dampe_first_race` | Every seed | MiniGame_DampeRace tier queries, prize guards and Result entry |
| `dampe_refusal` | Every seed | M03 message addition |
| `dampe_safety` | Every seed | MiniGame_DampeRace Event109.next and Ready/Start entry gates |
| `darunia` | Every seed | Get_StoneOfFire progress guards, DoorOfTime/Event62, movie Event127.next/Event130.next |
| `door` | Every seed for order repair; song_only/open or shuffled rewards enable extra flow/state edits; open edits Banc | DoorOfTime entries/E7/story switches; castle Event218 and adult-to-child arrival; early Saria/Zelda story guards; GameData reaction/expressions; open-door draw group and prebuilt stage modules |
| `drops` | BossHeart shuffle | Boss-heart Hash Gyaml/Y; retain native AI/group membership |
| `entrances` | dungeon_entrances=paired and the Forest/Fire map is nonidentity; Deku/Dodongo stay fixed | Forest/Fire outer/inner actor Hash Dynamic route fields and front GameBancParam units; no blue-warp rewrite |
| `equipment` | Every seed | ReplaceEquipmentForEraChange child-sword candidate branches and appended ownership checks |
| `event_lines` | Moved marked gift, excluding repeat sales and Talon | M09 native-fingerprinted marks; the collector compiles the exact post-count raw-text fingerprint |
| `event_models` | event_item_models or event_models API filter, with a moved prop check | Prop actor/clip or bind event/entry edits; two placed-prop model members/rows; container rows/new packs; ELink *_Event users |
| `flags` | Custom-item flags or receive_event flag | GameData Bool additions plus the four cumulative save-layout MetaData fields |
| `floor_keys` | Released dungeon keys and a moved Well source; the Shadow adapter remains unselected in normal seeds | Well floor-key Hash Gyaml and three registry rows; new source actor pack (Shadow API also has reveal actor rename) |
| `fortress` | gerudo_fortress=fast | BancChangeArrive three Fortress entry points and Dm_Gerudo_0000 arrival; retain predecessor flow edits |
| `freestanding` | Freestanding shuffle at admitted saved heart-piece sources | Saved heart-piece Hash Gyaml and generated-body Y lift, not source wiring |
| `gamedata` | Every seed: always values, selected fast start/forest, starting inventory and trial initial values | GameData DefaultValue by hashed name; Opening entry/movie; Mido Event0/Event48; owl scenes selected by FLOW_EDITS |
| `getitem` | Gift or an expanded gift kind can give an ocarina | Two native ocarina packs performer/animation/component refs; ActorInfo CalcPriority on ocarinas/Saria prop |
| `gifts` | Gift/expanded gift kinds; moved, once-only, purchase, tiered, bowling or variable-rupee checks; legacy free-travel worlds can release Darunia | Selected census gift event parameters; rule given/writes/once/display/skip references; new Bool flags/save MetaData; Granny preload row; M01 messages |
| `giver_hint` | Diary always; selected Malon/frog gifts; early Door-only altar branch | M08 diary/Malon/frog/altar labels |
| `gossip_hint` | Generated stone hints; hints=always also removes the mask gate | M10 selected stone labels; GossipStone mask-gate cases |
| `jail_keys` | shuffle_hideout_keys and a source holding Rupees (20) | Existing four Fortress-key ActorInfo/PouchActorInfo rows and packs: reward identity/pouch, native completion retained |
| `keys` | Source-bound chest dungeon-item credit/cleanup, including named off-dungeon grants | Chest wrapper/pouch/Navi/source-flow clones, EventSetting/analyzed rows and M13 named text; updates chest plan bindings |
| `large_get` | Every seed | PouchActorInfo native song/ocarina rows: PouchGetType only |
| `longshot_vines` | Every seed | Field child/adult wall Hash 6295005719083773433 / 9829790505452123995 Presence.FlagName |
| `master_sword` | shuffle_master_sword=True; requires Chest and free time travel | DoorOfTime/Event115 Actor/IsEquipDIrect and incoming missing-bag guards; era equipment branches; three Temple pose/arrival flows; finale, AllSage and Banc-arrival owned-sword guards |
| `mido_schedule` | forest differs from open | New Clawshot.Mido.AfterClear BoolExp and separate loose native schedule |
| `ocarina` | Every seed; any prior-touched flow with a positive Fairy/argument grant | GetPouchContent helper and positive Fairy/argument grant next pointers; retain original grant parameters and cleanup tail |
| `ocarina_pickups` | Gift/expanded kind plus Token/BossHeart/Freestanding/Rupee | Three registries/new ocarina pickup packs and glow users; static only when no song owner |
| `ocarina_receipt` | Settings build ocarina world pickups with a receipt | Native Dm_SY_Get and Dm_SY_Get_WithoutPlayer receipt continuations/new positive grants |
| `progressive` | Progressive chest rewards | Source-bound tier-selector clones in chest/pouch/source flows plus event registry rows; updates chest plan bindings |
| `progressive_bonus` | Copy-only world and an unshuffled native Strength/Scale source | Native Strength/Scale source event replacement retaining next/params; GetPouchContent bonus entries |
| `receive_event` | Public API receive_event=True | New Clawshot_Receive flow and EventSetting/GameAnalyzedEventInfo rows |
| `reward_bridge` | bridge differs from vanilla | AllSage/Event11 bridge switch; GameData count expressions; separate native module |
| `rewards` | dungeon_rewards and a moved slot | Nine slot grant ActorName and Notes TargetID; both base and active .110 copies where catalogued |
| `rupees` | Rupee shuffle; all 109 admitted sources, changed reward | Qualified rupee Hash Gyaml/Y; whole-actor and binding contracts checked |
| `saria_farewell` | Every seed | Saria actor names in Dm_Kokiri_0150/0155 and Goto_HyruleCastle; Kokiri child actor Gyaml; two actor registries and new pack/schedule |
| `scene_gifts` | Moat/Saria reward moved; moat Heart Piece also clones the post-add display | Moat Event229.next/display entry; Saria Event68.next; GetPouchContent display clones; corresponding analyzed preload rows |
| `scene_handoff` | Every seed for usable-instrument handoffs; skip_saria_farewell adds its caller | Lesson caller cuts/entries, GetPouchContent usable-instrument helper, EventSetting/analyzed rows and new Clawshot_SceneGet flow |
| `scrub_hint` | Selected shuffled one-time Scrub sales | Sale-grant SellerMessageId fields plus M06 new offer labels |
| `scrubs` | Every seed; shuffled once-sales or the unshuffled guard; a shield sale also edits its shared hand-over | Enemy_Scrub_Business_Common sale-grant actor/price/offer guards; Dm_SY_GetInEvent/Event442.next for shields |
| `sheik_hint` | Every seed | M11 Talk_01/Talk_03 |
| `shops` | Shop shuffle; affordable/selected prices; cheap_deku_shield also runs without Shop shuffle | Shop owner-pack ShopParam GoodsList slot; shelf Hash Gyaml, quantity board and its links/groups |
| `skull_kid` | Every seed | Npc_SkullKid_Child_02/Event178.next plus first-win grade/gate |
| `songs` | Gift/expanded gift kind can move songs; floor pickups additionally need songs=anywhere and a pickup kind | Native song packs/ActorInfo rows; ELink song users; exclusive static clones; optionally three registries/new song pickup packs |
| `start_items` | Every seed for initial nut slot; selected starting inventory/hearts/wallet; starting Storms edits Windmill | Sequence/SetPouchAndStatusForGameStart.module.ainb pushes; Windmill Event9/17/31/69 GameDataName; initial values are contributed to gamedata |
| `static_hint` | Shuffled rewards/non-native bridge, selected gated Fairy or placed/starting Light Arrows | M07 altar/fairy/Ganondorf labels |
| `talon` | LLR Talons Chickens differs from Bottle with Milk | Minigame_FindOutCucco/Event263/Event315 cases; Field child static milk prop removal and Talon link; M04 messages |
| `tokens` | Token shuffle with at least one non-token reward | Skulltula Hash drop actor; three registries insert Obj_GoldSkulltulaDrop_* rows; new packs |
| `trials` | trials_count differs from 6 | M12 first-barrier messages; initial values contributed to gamedata |
| `world_pickups` | Compatibility table admits generated Boomerang/Hammer at a shuffled floor kind | Three registries/new single-item pickup packs and glow users; static only when neither song nor ocarina owner |

### Other files and exact dynamic selectors

- Fast-start flow files are `OpeningEvent`, `Npc_Kokiri_Mido_Child`, and the nine `owl_skips.SCENES` flows,
  selected by `gamedata.FLOW_EDITS` and the requested fast starts. Owl scenes are a single registered writer.
- Gift flow targets are exactly `gifts.flows_changed` over selected `GiftChange` records: every census step
  and the `given`, `writes`, `once`, `display`, `skip` rule references in
  [gift_rules.toml](../../src/clawshot/patch/gift_rules.toml), resolved through the native flow version table.
  This includes repeat-sale specializations inside the same gift writer, not extra independent writers.
- Reward flow targets/units are all nine entries in
  [dungeon_rewards.toml](../../src/clawshot/data/dungeon_rewards.toml); the writer explicitly touches both
  catalogued base and versioned copies.
- Every new actor pack is keyed by its generated actor name; additions are not two writers of an existing
  native pack. Existing in-place packs belong separately to shop owners, Fortress keys, Item_Bomb, the two
  placed props, the two ocarinas, or the twelve songs. There is no active in-place pack write/write pair.
- New container/pickup packs can copy members from ocarina/song packs which a later step edits. That is a
  provenance/read dependency, not a pack overwrite: the common writer checks copies against written members.
- Door stage modules, the bridge module and Mido's loose schedule are single-owner prebuilt outputs. The
  resource-size table is one centralized final write over all changed/new files and members, never a
  feature-specific native replacement.

### Native Banc files by writer

These are path/identity metadata only, not decoded game data or a seed's placements. `Hash` selection remains
source-bound; sharing a file never makes a chest, floor heart, rupee or Skulltula the same actor unit.

- **age**: `Banc/Market/Market_Adult_Static.bcett.byml.zs`.
- **drops**: `Banc/DodongoCavern/DodongoCavern_Static.bcett.byml.zs`, `Banc/FireTemple/FireTemple_Static.bcett.byml.zs`, `Banc/ForestTemple/ForestTemple_Static.bcett.byml.zs`, `Banc/InsideJabuJabuBelly/InsideJabuJabuBelly_Static.bcett.byml.zs`, `Banc/InsideTheDekuTree/InsideTheDekuTree_Static.bcett.byml.zs`, `Banc/ShadowTemple/ShadowTemple_Static.bcett.byml.zs`, `Banc/SpiritTemple/SpiritTemple_Static.bcett.byml.zs`, `Banc/WaterTemple/WaterTemple_Static.bcett.byml.zs`.
- **chests**: `Banc/BottomOfTheWell/BottomOfTheWell_Dynamic.bcett.byml.zs`, `Banc/BottomOfTheWell/BottomOfTheWell_Static.bcett.byml.zs`, `Banc/DeathMountainCrater/DeathMountainCrater_Adult_Dynamic.bcett.byml.zs`, `Banc/DeathMountainCrater/DeathMountainCrater_Adult_Static.bcett.byml.zs`, `Banc/DeathMountainCrater/DeathMountainCrater_Child_Dynamic.bcett.byml.zs`, `Banc/DeathMountainCrater/DeathMountainCrater_Child_Static.bcett.byml.zs`, `Banc/DeathMountainTrail/DeathMountainTrail_Adult_Dynamic.bcett.byml.zs`, `Banc/DeathMountainTrail/DeathMountainTrail_Child_Dynamic.bcett.byml.zs`, `Banc/DesertColossus/DesertColossus_Adult_Static.bcett.byml.zs`, `Banc/DesertColossus/DesertColossus_Child_Static.bcett.byml.zs`, `Banc/DodongoCavern/DodongoCavern_Dynamic.bcett.byml.zs`, `Banc/DodongoCavern/DodongoCavern_Static.bcett.byml.zs`, `Banc/FireTemple/FireTemple_Dynamic.bcett.byml.zs`, `Banc/FireTemple/FireTemple_Static.bcett.byml.zs`, `Banc/ForestTemple/ForestTemple_Dynamic.bcett.byml.zs`, `Banc/ForestTemple/ForestTemple_Static.bcett.byml.zs`, `Banc/GerudoFortress/GerudoFortress_Adult_Static.bcett.byml.zs`, `Banc/GerudoTrainingGround/GerudoTrainingGround_Dynamic.bcett.byml.zs`, `Banc/GerudoTrainingGround/GerudoTrainingGround_Static.bcett.byml.zs`, `Banc/GerudoValley/GerudoValley_Adult_Dynamic.bcett.byml.zs`, `Banc/GerudoValley/GerudoValley_Adult_Static.bcett.byml.zs`, `Banc/GerudoValley/GerudoValley_Child_Dynamic.bcett.byml.zs`, `Banc/GerudoValley/GerudoValley_Child_Static.bcett.byml.zs`, `Banc/GoronCity/GoronCity_Adult_Dynamic.bcett.byml.zs`, `Banc/GoronCity/GoronCity_Adult_Static.bcett.byml.zs`, `Banc/GoronCity/GoronCity_Child_Dynamic.bcett.byml.zs`, `Banc/GoronCity/GoronCity_Child_Static.bcett.byml.zs`, `Banc/Graveyard/Graveyard_Adult_Dynamic.bcett.byml.zs`, `Banc/Graveyard/Graveyard_Adult_Static.bcett.byml.zs`, `Banc/Graveyard/Graveyard_Child_Dynamic.bcett.byml.zs`, `Banc/Graveyard/Graveyard_Child_Static.bcett.byml.zs`, `Banc/HountedWasteland/HountedWasteland_Adult_Static.bcett.byml.zs`, `Banc/HountedWasteland/HountedWasteland_Child_Static.bcett.byml.zs`, `Banc/HyruleField/HyruleField_Adult_Dynamic.bcett.byml.zs`, `Banc/HyruleField/HyruleField_Adult_Static.bcett.byml.zs`, `Banc/HyruleField/HyruleField_Child_Dynamic.bcett.byml.zs`, `Banc/HyruleField/HyruleField_Child_Static.bcett.byml.zs`, `Banc/IceCavern/IceCavern_Dynamic.bcett.byml.zs`, `Banc/IceCavern/IceCavern_Static.bcett.byml.zs`, `Banc/InsideGanonCastle/InsideGanonCastle_Dynamic.bcett.byml.zs`, `Banc/InsideGanonCastle/InsideGanonCastle_Static.bcett.byml.zs`, `Banc/InsideJabuJabuBelly/InsideJabuJabuBelly_Static.bcett.byml.zs`, `Banc/InsideTheDekuTree/InsideTheDekuTree_Dynamic.bcett.byml.zs`, `Banc/InsideTheDekuTree/InsideTheDekuTree_Static.bcett.byml.zs`, `Banc/KakarikoVillage/KakarikoVillage_Adult_Alternative_Dynamic.bcett.byml.zs`, `Banc/KakarikoVillage/KakarikoVillage_Adult_Dynamic.bcett.byml.zs`, `Banc/KakarikoVillage/KakarikoVillage_Child_Dynamic.bcett.byml.zs`, `Banc/KokiriForest/KokiriForest_Adult_Dynamic.bcett.byml.zs`, `Banc/KokiriForest/KokiriForest_Adult_Static.bcett.byml.zs`, `Banc/KokiriForest/KokiriForest_Child_Dynamic.bcett.byml.zs`, `Banc/KokiriForest/KokiriForest_Child_Static.bcett.byml.zs`, `Banc/LostWood/LostWood_Adult_Dynamic.bcett.byml.zs`, `Banc/LostWood/LostWood_Child_Dynamic.bcett.byml.zs`, `Banc/SacredForestMeadow/SacredForestMeadow_Adult_Dynamic.bcett.byml.zs`, `Banc/SacredForestMeadow/SacredForestMeadow_Adult_Static.bcett.byml.zs`, `Banc/SacredForestMeadow/SacredForestMeadow_Child_Dynamic.bcett.byml.zs`, `Banc/SacredForestMeadow/SacredForestMeadow_Child_Static.bcett.byml.zs`, `Banc/ShadowTemple/ShadowTemple_Dynamic.bcett.byml.zs`, `Banc/ShadowTemple/ShadowTemple_Static.bcett.byml.zs`, `Banc/SpiritTemple/SpiritTemple_Dynamic.bcett.byml.zs`, `Banc/SpiritTemple/SpiritTemple_Static.bcett.byml.zs`, `Banc/WaterTemple/WaterTemple_Static.bcett.byml.zs`, `Banc/ZoraDomain/ZoraDomain_Child_Static.bcett.byml.zs`, `Banc/ZoraFountain/ZoraFountain_Adult_Dynamic.bcett.byml.zs`, `Banc/ZoraRiver/ZoraRiver_Adult_Dynamic.bcett.byml.zs`, `Banc/ZoraRiver/ZoraRiver_Child_Dynamic.bcett.byml.zs`.
- **door**: `Banc/Market/Market_Child_Static.bcett.byml.zs`.
- **entrances**: `Banc/DeathMountainCrater/DeathMountainCrater_Adult_Static.bcett.byml.zs`, `Banc/DeathMountainCrater/DeathMountainCrater_Child_Static.bcett.byml.zs`, `Banc/FireTemple/FireTemple_Static.bcett.byml.zs`, `Banc/ForestTemple/ForestTemple_Static.bcett.byml.zs`, `Banc/SacredForestMeadow/SacredForestMeadow_Adult_Static.bcett.byml.zs`, `Banc/SacredForestMeadow/SacredForestMeadow_Child_Static.bcett.byml.zs`.
- **floor_keys**: `Banc/BottomOfTheWell/BottomOfTheWell_Static.bcett.byml.zs`.
- **freestanding**: `Banc/DeathMountainCrater/DeathMountainCrater_Adult_Static.bcett.byml.zs`, `Banc/DeathMountainCrater/DeathMountainCrater_Child_Static.bcett.byml.zs`, `Banc/DeathMountainTrail/DeathMountainTrail_Adult_Static.bcett.byml.zs`, `Banc/DeathMountainTrail/DeathMountainTrail_Child_Static.bcett.byml.zs`, `Banc/DesertColossus/DesertColossus_Adult_Static.bcett.byml.zs`, `Banc/DesertColossus/DesertColossus_Child_Static.bcett.byml.zs`, `Banc/GerudoValley/GerudoValley_Adult_Static.bcett.byml.zs`, `Banc/GerudoValley/GerudoValley_Child_Static.bcett.byml.zs`, `Banc/Graveyard/Graveyard_Adult_Static.bcett.byml.zs`, `Banc/Graveyard/Graveyard_Child_Static.bcett.byml.zs`, `Banc/HyruleField/HyruleField_Adult_Static.bcett.byml.zs`, `Banc/HyruleField/HyruleField_Child_Static.bcett.byml.zs`, `Banc/KakarikoVillage/KakarikoVillage_Adult_Alternative_Static.bcett.byml.zs`, `Banc/KakarikoVillage/KakarikoVillage_Adult_Static.bcett.byml.zs`, `Banc/KakarikoVillage/KakarikoVillage_Child_Static.bcett.byml.zs`, `Banc/ZoraFountain/ZoraFountain_Adult_Static.bcett.byml.zs`, `Banc/ZoraRiver/ZoraRiver_Adult_Static.bcett.byml.zs`, `Banc/ZoraRiver/ZoraRiver_Child_Static.bcett.byml.zs`.
- **longshot_vines**: `Banc/HyruleField/HyruleField_Adult_Dynamic.bcett.byml.zs`, `Banc/HyruleField/HyruleField_Child_Dynamic.bcett.byml.zs`.
- **rupees**: `Banc/DeathMountainCrater/DeathMountainCrater_Adult_Dynamic.bcett.byml.zs`, `Banc/DeathMountainCrater/DeathMountainCrater_Child_Dynamic.bcett.byml.zs`, `Banc/DeathMountainTrail/DeathMountainTrail_Adult_Dynamic.bcett.byml.zs`, `Banc/DeathMountainTrail/DeathMountainTrail_Child_Dynamic.bcett.byml.zs`, `Banc/Graveyard/Graveyard_Adult_Dynamic.bcett.byml.zs`, `Banc/HyruleField/HyruleField_Adult_Dynamic.bcett.byml.zs`, `Banc/HyruleField/HyruleField_Child_Dynamic.bcett.byml.zs`, `Banc/HyruleField/HyruleField_Child_Static.bcett.byml.zs`, `Banc/KokiriForest/KokiriForest_Adult_Dynamic.bcett.byml.zs`, `Banc/KokiriForest/KokiriForest_Child_Dynamic.bcett.byml.zs`, `Banc/ZoraDomain/ZoraDomain_Adult_Alternative_Dynamic.bcett.byml.zs`, `Banc/ZoraDomain/ZoraDomain_Adult_Dynamic.bcett.byml.zs`, `Banc/ZoraDomain/ZoraDomain_Child_Dynamic.bcett.byml.zs`, `Banc/ZoraFountain/ZoraFountain_Adult_Dynamic.bcett.byml.zs`, `Banc/ZoraRiver/ZoraRiver_Adult_Dynamic.bcett.byml.zs`, `Banc/ZoraRiver/ZoraRiver_Child_Dynamic.bcett.byml.zs`.
- **saria_farewell**: `Banc/KokiriForest/KokiriForest_Child_Static.bcett.byml.zs`.
- **shops**: `Banc/GoronCity/GoronCity_Adult_Static.bcett.byml.zs`, `Banc/GoronCity/GoronCity_Child_Static.bcett.byml.zs`, `Banc/KakarikoVillage/KakarikoVillage_Adult_Alternative_Static.bcett.byml.zs`, `Banc/KakarikoVillage/KakarikoVillage_Adult_Static.bcett.byml.zs`, `Banc/KokiriForest/KokiriForest_Adult_Static.bcett.byml.zs`, `Banc/KokiriForest/KokiriForest_Child_Static.bcett.byml.zs`, `Banc/Market/Market_Child_Static.bcett.byml.zs`, `Banc/ZoraDomain/ZoraDomain_Adult_Alternative_Static.bcett.byml.zs`, `Banc/ZoraDomain/ZoraDomain_Adult_Static.bcett.byml.zs`, `Banc/ZoraDomain/ZoraDomain_Child_Static.bcett.byml.zs`.
- **tokens**: `Banc/BottomOfTheWell/BottomOfTheWell_Static.bcett.byml.zs`, `Banc/DeathMountainCrater/DeathMountainCrater_Child_Static.bcett.byml.zs`, `Banc/DeathMountainTrail/DeathMountainTrail_Adult_Static.bcett.byml.zs`, `Banc/DeathMountainTrail/DeathMountainTrail_Child_Static.bcett.byml.zs`, `Banc/DesertColossus/DesertColossus_Adult_Static.bcett.byml.zs`, `Banc/DesertColossus/DesertColossus_Child_Static.bcett.byml.zs`, `Banc/DodongoCavern/DodongoCavern_Static.bcett.byml.zs`, `Banc/FireTemple/FireTemple_Static.bcett.byml.zs`, `Banc/ForestTemple/ForestTemple_Static.bcett.byml.zs`, `Banc/GanonCastle/GanonCastle_Static.bcett.byml.zs`, `Banc/GerudoFortress/GerudoFortress_Adult_Static.bcett.byml.zs`, `Banc/GerudoValley/GerudoValley_Adult_Static.bcett.byml.zs`, `Banc/GerudoValley/GerudoValley_Child_Static.bcett.byml.zs`, `Banc/GoronCity/GoronCity_Adult_Static.bcett.byml.zs`, `Banc/GoronCity/GoronCity_Child_Static.bcett.byml.zs`, `Banc/Graveyard/Graveyard_Adult_Static.bcett.byml.zs`, `Banc/Graveyard/Graveyard_Child_Static.bcett.byml.zs`, `Banc/HountedWasteland/HountedWasteland_Adult_Static.bcett.byml.zs`, `Banc/HountedWasteland/HountedWasteland_Child_Static.bcett.byml.zs`, `Banc/HyruleCastle/HyruleCastle_Static.bcett.byml.zs`, `Banc/HyruleField/HyruleField_Adult_Static.bcett.byml.zs`, `Banc/HyruleField/HyruleField_Child_Static.bcett.byml.zs`, `Banc/IceCavern/IceCavern_Static.bcett.byml.zs`, `Banc/InsideJabuJabuBelly/InsideJabuJabuBelly_Static.bcett.byml.zs`, `Banc/InsideTheDekuTree/InsideTheDekuTree_Static.bcett.byml.zs`, `Banc/KakarikoVillage/KakarikoVillage_Adult_Alternative_Static.bcett.byml.zs`, `Banc/KakarikoVillage/KakarikoVillage_Adult_Static.bcett.byml.zs`, `Banc/KakarikoVillage/KakarikoVillage_Child_Static.bcett.byml.zs`, `Banc/KokiriForest/KokiriForest_Adult_Static.bcett.byml.zs`, `Banc/KokiriForest/KokiriForest_Child_Static.bcett.byml.zs`, `Banc/LostWood/LostWood_Adult_Static.bcett.byml.zs`, `Banc/LostWood/LostWood_Child_Static.bcett.byml.zs`, `Banc/Market/Market_Child_Static.bcett.byml.zs`, `Banc/SacredForestMeadow/SacredForestMeadow_Adult_Static.bcett.byml.zs`, `Banc/ShadowTemple/ShadowTemple_Static.bcett.byml.zs`, `Banc/SpiritTemple/SpiritTemple_Static.bcett.byml.zs`, `Banc/WaterTemple/WaterTemple_Static.bcett.byml.zs`, `Banc/ZoraDomain/ZoraDomain_Adult_Alternative_Static.bcett.byml.zs`, `Banc/ZoraDomain/ZoraDomain_Adult_Static.bcett.byml.zs`, `Banc/ZoraFountain/ZoraFountain_Adult_Static.bcett.byml.zs`, `Banc/ZoraFountain/ZoraFountain_Child_Static.bcett.byml.zs`, `Banc/ZoraRiver/ZoraRiver_Adult_Static.bcett.byml.zs`, `Banc/ZoraRiver/ZoraRiver_Child_Static.bcett.byml.zs`.
- **talon**: `Banc/HyruleField/HyruleField_Child_Static.bcett.byml.zs`.

## Test design and guard limits

The cheapest cover is a small number of native compositions, not a seed sweep:

| Native regression | Pair group and oracle | Whole seed needed? |
|---|---|---|
| Message archive union | All 78 message-writer pairs, one real English archive, thirteen nonempty real producers; isolated per-label edits must all survive. Collector predecessor and no other label overlap are explicit. | No |
| Three actor registries | Real Token/custom/jail/floor/model/Saria/get/song/ocarina/world producers, not stand-ins; sorted unique IDs and the independent union of every changed/added row. | No |
| ELink | Event, song and both pickup users; every native and added user's calls/parameters survive. | No |
| Flow and GameData/event tables | Two native recipes: moved heart scenes and Fairy receipts, native Darunia bonus, started Storms, shuffled reward props, early Door, sword/bridge/Fortress, flags, handoffs, key/progressive clones and shared guards. Earlier leaf edits cannot disappear; serial guard insertion must still reach the old continuation. Save MetaData grows by exactly eight bytes per added saved Bool. | No additional fill; reuse one prepared production seed's chest plan |
| Banc | Every admitted census writer plus shelves, Forest/Fire routes, vines, Talon, Saria, Door and Well. Actual edits on different stable Hash units must survive; every declared Banc pair must be exercised. | No |
| Legacy Darunia | Real gift transform plus prop and source-once guards, native movie; separate from the mutually exclusive unshuffled bonus. | No |
| Production handoffs | Force Boomerang onto the collector at count 1 through public generation; apply only returned writers to the native archive and independently assert all four count lines and marked reward. Also check returned Darunia/Windmill/pouch writers preserve source tail, started-song flags, first-bag and keep-Time ordering. | **Yes:** argument/order handoff cannot be proved by reconstructing the calls under test |

An initial public fill uses native chest links and the remake pool, without registering unused writers.
One externally forced `make_seed` call per worker then supplies the actual writers for both handoff probes.
No whole mod folder is needed. Existing common-writer and pack-provenance tests remain the allocation/disk
oracles. The English matrix supplements, rather than replaces, the existing every-language Poe/frog tests.
The complete new dump file's measured cost is below the requested five-minute budget; see verification.

The public probe keeps unrelated Granny stock native and moves a different song onto the started-Storms
source. Direct recipes separately move Granny and Zelda's Letter, exercising analyzed-table and shared
handover-model edits; they also retain the non-song lesson case. Token donor extraction requests only the
generated song family actually used; both other pickup producers still participate in the registry matrix.

Direct recipes memoize real transforms on immutable input bytes (one cached input per transform), avoiding
repeated serialization when preparation and final composition consume identical bytes. Every distinct input
still executes the real writer and its readback checks. Public returned-writer probes are not memoized.
Branch-exclusive pairs are required by their other recipe; the synthetic guard rejects any pair waived by
both profiles. Neither a comparator nor a codec is replaced.

The synthetic guard is entirely under `tests/`. It discovers imported patch/local factory calls in
`make_seed`, checks their explicit read/producer classification and registration counts, and audits standard
external-step factories in the CLI and app entry points. Each producer must name its file footprint, and
every overlap must name an existing composition test.
A new writer on an existing archive cannot inherit another writer's coverage. No production declaration or new
convention under `src/` was introduced. Synthetic fixtures also prove the semantic oracle rejects a later
native rebuild while allowing a serial inserted guard.

**What it cannot see:** a falsely declared or changed helper footprint, dynamically supplied arbitrary
`extra_steps`, every possible callback/setting/placement, new game versions, runtime resource-cache behavior,
or whether a named test truly proves its declared pair. It does not statically infer read/write sets or
activation satisfiability from Python. Direct transform tests do not prove every production dispatch argument;
the two returned-writer handoff probes specifically cover the known integration hazard. Graph reachability
proves retained continuations, not every gameplay branch, wait, quantity or save behavior.

## Maintainer disposition and acceptance limits

The maintainer agreed with the pedestal first-bag inference and ruled it **non-blocking for 0.3.4**: inherited
from released versions, experimental/default-off, and a junk reward. A known-issue sentence belongs to that
release. A follow-up reusing `bags.patch_grants`, with synthetic/native stick, nut and unchanged non-family
cases, is authorized for the next batch **in a separate production commit after the tests-only work**.

Tests-only work requires no new Longshot 3.2.0 play row (zero minutes). It does not certify runtime grants,
reloads, floor physics, scene presentation or story progression. `resources.toml` is unchanged.

## Verification

Default Python codec; two pytest workers, `CLAWSHOT_WORKERS=1`, BelowNormal/windowless processes and a fresh
successful player-process query before each run. Dump variables were supplied only on native commands.

| Focus | Result | Pytest seconds |
|---|---|---:|
| Broader existing caller and new synthetic focus | 89 passed | 1.32 |
| Final changed guard and pedestal synthetic cases | 9 passed | 1.01 |
| Complete new native composition file | 11 passed | 214.98 |
| Final native pedestal cases and producer caller | 13 passed | 0.99 |

The final new-file launcher elapsed time was 216.09 seconds. This is a focused-file measurement, not a new
whole-suite benchmark. Earlier over-budget recipes were replaced without dropping pairs or assertions.
All declared pairs have a passing native witness.

Checks after the final Python edits:

- Scoped `uv run ruff format --check` and `uv run ruff check`: all seven Python files passed.
- Synthetic: `uv run --with pytest-xdist pytest -n 2 -m 'not dump' tests/test_writer_pairs.py tests/test_master_sword_bags.py`.
- Native: `uv run --with pytest-xdist pytest -n 2 -m dump tests/test_writer_pairs_dump.py`.
- Native pedestal/caller: the first-pull node in `test_master_sword.py` and repeat-draw boot node in
  `test_master_sword_cuts.py`.

The pedestal node covers stick, nuts and an unchanged non-family result, both ownership states and both
GameData visibility models. Synthetic cases also retain every already-owned bag tier. The public native
probe applies the actual `make_seed` writers to one archive and independently checks Poe count and reward.
No full gate, sweep, game launch or gameplay acceptance was performed by this track.

## Authorized pedestal follow-up

The maintainer authorized the fix for the next batch, after the tests-only commit. `pedestal_transform`
now calls the existing `bags.patch_grants(..., literal_only=True)` after choosing its literal reward.
There is no second guard implementation. The added path uses only immediate pouch queries and a silent
small-bag addition, then reaches the original reward and equipment/age/Rauru continuation. The reward remains
nonblocking, does not force-equip, and does not introduce a get-window or dialogue wait.

`test_master_sword_bags.py` supplies synthetic stick, nut and non-family cases; each family also keeps every
already-owned bag tier without adding or downgrading one. The existing native first-pull test now covers those
three rewards with both ownership and GameData-visibility models (twelve declared cases). It checks the bag
exists before ammo arrives, the adult/Rauru handoff completes, repeat pulls grant neither item nor bag twice,
and the non-family result is byte-identical to the former actor/equip-only transform.

### Other ammunition admitted by the pedestal palette

`swords.pedestal_items` is only the source palette. `fill.with_screens` applies the separate placement screen
before palette fill and before externally supplied assignments are accepted. These policies are unchanged:

| Admitted ammunition | Missing-container conclusion | Existing fill restriction |
|---|---|---|
| Arrows | **[INFERENCE]** A first arrow bundle without Bow/quiver can be lost: ammo alone brings no quiver, and the pedestal does not create one. This is the existing general ammo-refill policy, not changed by this fix. | D25's arrow-container screen applies to Skulltula checks, not the pedestal. Bought `Buy ...` stock is separately shop-only and excluded by the pedestal palette. |
| Bombs | The bag module records that native bombs bring their Bomb Bag. The missing-stick-bag failure is therefore not evidence of a bomb failure. No new gameplay claim is made. | D25 screens bomb packs at **every** location, including the pedestal: reject any destination still reachable in the maximal counterfactual with Bomb Bag providers, bomb/Bombchu packs and shop refills withheld. |
| Bombchus | No first-Bombchu runtime receipt is claimed. The fill prevents the same no-Bomb-Bag admission under its existing bomb-family contract; this fix neither adds a Bombchu bag nor relaxes that contract. | The same all-location D25 screen as Bombs, in normal fill and external assignments; there is no starting-container exemption. |

Evidence: [palette](../../src/clawshot/generate/swords.py),
[container families and screens](../../src/clawshot/generate/fill.py) (`_AMMO_CONTAINERS`,
`_without_ammo_container`, `_container_forbidden`, `with_screens`), and
[first-bag behavior](../../src/clawshot/patch/bags.py). The source screen requires an independent provider;
an ammo refill never proves its own container. No new ammunition-admission policy was decided here.

### Required game receipts, not performed

Longshot 3.2.0; maintainer-owned private first-pull controls, no game started by this track:

| Row | Check | Minutes |
|---|---|---:|
| Pedestal stick | Bag absent before pull; afterward small Stick Bag and stick held; no input wait during the white fade; normal adult/Rauru handoff and no repeat reward. | 10 |
| Pedestal nuts | Nut held and existing Nut Bag preserved; an explicitly recorded missing-bag control, if used, also receives the small bag. Same handoff/repeat checks. | 10 |
| Non-family control | Non-family reward once, no companion bag or unexpected equip, unchanged first-pull and repeat-travel handoff. | 5 |

These are required receipts, not staged packets or played results. Missing-nut-bag state is not evidence of
ordinary new-game behavior. No resource inputs were added.


## Assembled batch: PR #45 call audit

The assembled batch at `b9e74c700b2835875bda5753c0bbce4f5d26a433` adds four calls discovered by the guard.
Classification by this track: all four are reads or data derivations, not separately registered writers.

| Call and merged source site | Implementation and classification |
|---|---|
| `pickup_builder.location_pickups`, `patch/__init__.py:196` | `pickup_builder.py:144-150`: maps sorted foreign-location identities to generated actor names; `custom_items.py:87-91` and `pickup_table.py:89-97` only format names. Read/derivation; no file transform or file output. |
| `pickup_table.table`, `patch/__init__.py:258` (also `:507` in `custom_step`) | `pickup_table.py:399-408`: cached read/validation of the source TOML table. Read; the caller selects floor location kinds. |
| `custom_items.PACK.format`, `patch/__init__.py:260` | `custom_items.py:56`: formats a path used to retrieve an already-built `NewFile.data` from `new_files`. Read/lookup; does not create or register a pack. |
| `custom_items.location_names`, `patch/__init__.py:370` | `custom_items.py:203-214`: builds location-specific labels in a fresh in-memory MSBT and returns plain names. Read/derivation; the existing `text.giver_hint_changes` writer (`text.py:591-661`) consumes them. |

The resulting custom floor packs and rows still come from the existing `pickup_builder.build` writer
(`pickup_builder.py:584-649`). Generated pickup IDs differ from custom grant actor IDs; the builder inserts
the former while reading the latter as donors (`:434-485`). This adds a read dependency, not a new registered
writer family, shared output file or same-unit write. Existing custom/world-pickup pair declarations remain
required; none were removed or waived. The four names therefore join `NON_WRITING_CALLS`.

The synthetic key-binding world's giver-hint stand-in now names the real keyword-only `custom_names`
argument. Its seed has neither custom Malon nor frog rewards, so the real call supplies an empty map; the
stand-in asserts that value rather than accepting arbitrary extra keywords.

### Assembled-batch verification

The whole synthetic tier passed: **6868 passed, 17 skipped, zero failures in 925.91 seconds**, using
`uv run --with pytest-xdist pytest -n 2 -m 'not dump' tests`, with `CLAWSHOT_WORKERS=1`,
BelowNormal/windowless children, no lock, and all dump variables unset. The successful process query found
no blocking game and one explicitly permitted orchestrator headless session.

Skipped: fourteen optional native-BYML cases, one synthetic `/proc` symlink case, one optional
`texture2ddecoder` case and one unset-`OOTR_DIR` case. Six existing iterator-parametrization deprecation
warnings remain unrelated to this repair. Scoped Ruff format/check passed for both changed Python files.

Both reported key-binding cases and the unchanged strict factory-declaration assertion pass. No production
code changed for this repair. No dump test, seed write, game launch or browser driver was run; the earlier
native composition receipts in this report predate the PR #45 integration and are not new batch dump proof.

## State at round close

### Finished and shipped

This track shipped in **0.3.7**, tag `v0.3.7`, release head
`4e3247703455ebdb81ab60e6a690c28ac7ce5024`. Finished: the writer/unit inventory, strict synthetic
producer and pair declarations, native composition matrices, public-generation returned-writer handoff
tests, the PR #45 read-call audit and explicit giver-hint stand-in signature, and the separately authorized
pedestal first-bag fix reusing `bags.patch_grants`. No implementation work from this track is held.

The orchestrator reported that batch 3 at `23f4fe13` passed its complete gate: 6977 synthetic tests,
1058 dump tests with two known skips, sweeps with zero refused seeds, and Defaults output identical to
0.3.6. Those are orchestrator receipts, not additional runs by this track. The reported release play checks
for Darunia, beans and OBS do not close the pedestal rows below.

### Unfinished player receipts and staging

The three pedestal receipts remain unplayed. **No gameplay packet, built seed, private save baseline,
launcher or staging folder was created by this track.** There is therefore no local packet folder to name
and **no gameplay launcher depending on this worktree, its `.venv`, or a built seed**. The local test-runner
scripts and diagnostic logs are not player packets.

All three proposed rows have source-only pin `75c6f3992e9f0318a05808131ad7a196d206dbdd`, the last
focused-tested integration head; none has a pinned executable packet. The original checklist targets
Longshot 3.2.0 and is not evidence on Longshot 4.

| Unplayed row | What the player must see | Minutes |
|---|---|---:|
| Pedestal stick | With no Stick Bag before the first pull, receive the small bag and stick silently; finish the adult/Rauru handoff without an input wait; a repeat pull gives neither twice. | 10 |
| Pedestal nuts | Receive nuts without replacing an existing bag; a separately documented missing-bag control receives the small bag. Normal handoff and no repeat grant. Missing-bag control is not an ordinary-new-game claim. | 10 |
| Pedestal non-family control | Receive the non-family reward once, no companion bag or unexpected equip, and unchanged first-pull and repeat-travel handoff. | 5 |

No runtime result for these rows is claimed. The synthetic guard's limits remain those listed above;
passing declarations and native compositions do not prove gameplay.

### Last verification and next round

The last test command run by this track, after the clean 0.3.6 merge, exercised
`test_key_bindings.py`, `test_writer_pairs.py`, `test_fairy_heal.py` and `test_gifts.py`:
**83 passed in 12.63 seconds** at `75c6f3992e9f0318a05808131ad7a196d206dbdd`.
It used two workers, `CLAWSHOT_WORKERS=1`, BelowNormal/windowless children, unset dump variables and a
fresh zero-game process query. No tests, seed build, compiled build, browser driver or game were run
for this round-close documentation update.

First next round: confirm the maintainer's runtime and obtain approval to stage the three private
first-pull controls from current main, starting from release `4e3247703455ebdb81ab60e6a690c28ac7ce5024`
or its approved successor. All three need fresh seed output, explicit save baselines and self-contained
launchers outside this worktree; nothing executable is available to reuse here. Record the actual source
head, runtime and packet folders then. Do not reuse this worktree's environment after its pane closes,
and do not treat the older native receipts as proof on a new runtime.
