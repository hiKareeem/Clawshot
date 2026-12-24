"""Audited write footprints and named composition witnesses. Test-only, not production policy.

Same-unit means both WRITE, never a writer merely reading another writer's donor.
Add a new producer/footprint and name its concrete composition test; do not inherit coverage automatically.
Physical files with parameterized language names use one canonical archive resource.
"""

FILES = {
    "Banc/BottomOfTheWell/BottomOfTheWell_Static.bcett.byml.zs": ("chests", "floor_keys", "tokens"),
    "Banc/DeathMountainCrater/DeathMountainCrater_Adult_Dynamic.bcett.byml.zs": ("chests", "rupees"),
    "Banc/DeathMountainCrater/DeathMountainCrater_Adult_Static.bcett.byml.zs": ("chests", "entrances", "freestanding"),
    "Banc/DeathMountainCrater/DeathMountainCrater_Child_Dynamic.bcett.byml.zs": ("chests", "rupees"),
    "Banc/DeathMountainCrater/DeathMountainCrater_Child_Static.bcett.byml.zs": (
        "chests",
        "entrances",
        "freestanding",
        "tokens",
    ),
    "Banc/DeathMountainTrail/DeathMountainTrail_Adult_Dynamic.bcett.byml.zs": ("chests", "rupees"),
    "Banc/DeathMountainTrail/DeathMountainTrail_Adult_Static.bcett.byml.zs": ("freestanding", "tokens"),
    "Banc/DeathMountainTrail/DeathMountainTrail_Child_Dynamic.bcett.byml.zs": ("chests", "rupees"),
    "Banc/DeathMountainTrail/DeathMountainTrail_Child_Static.bcett.byml.zs": ("freestanding", "tokens"),
    "Banc/DesertColossus/DesertColossus_Adult_Static.bcett.byml.zs": ("chests", "freestanding", "tokens"),
    "Banc/DesertColossus/DesertColossus_Child_Static.bcett.byml.zs": ("chests", "freestanding", "tokens"),
    "Banc/DodongoCavern/DodongoCavern_Static.bcett.byml.zs": ("drops", "chests", "tokens"),
    "Banc/FireTemple/FireTemple_Static.bcett.byml.zs": ("drops", "chests", "entrances", "tokens"),
    "Banc/ForestTemple/ForestTemple_Static.bcett.byml.zs": ("drops", "chests", "entrances", "tokens"),
    "Banc/GerudoFortress/GerudoFortress_Adult_Static.bcett.byml.zs": ("chests", "tokens"),
    "Banc/GerudoValley/GerudoValley_Adult_Static.bcett.byml.zs": ("chests", "freestanding", "tokens"),
    "Banc/GerudoValley/GerudoValley_Child_Static.bcett.byml.zs": ("chests", "freestanding", "tokens"),
    "Banc/GoronCity/GoronCity_Adult_Static.bcett.byml.zs": ("chests", "shops", "tokens"),
    "Banc/GoronCity/GoronCity_Child_Static.bcett.byml.zs": ("chests", "shops", "tokens"),
    "Banc/Graveyard/Graveyard_Adult_Dynamic.bcett.byml.zs": ("chests", "rupees"),
    "Banc/Graveyard/Graveyard_Adult_Static.bcett.byml.zs": ("chests", "freestanding", "tokens"),
    "Banc/Graveyard/Graveyard_Child_Static.bcett.byml.zs": ("chests", "freestanding", "tokens"),
    "Banc/HountedWasteland/HountedWasteland_Adult_Static.bcett.byml.zs": ("chests", "tokens"),
    "Banc/HountedWasteland/HountedWasteland_Child_Static.bcett.byml.zs": ("chests", "tokens"),
    "Banc/HyruleCastle/HyruleCastle_Static.bcett.byml.zs": ("tokens", "trade"),
    "Banc/HyruleField/HyruleField_Adult_Dynamic.bcett.byml.zs": ("chests", "longshot_vines", "rupees"),
    "Banc/HyruleField/HyruleField_Adult_Static.bcett.byml.zs": ("chests", "freestanding", "tokens"),
    "Banc/HyruleField/HyruleField_Child_Dynamic.bcett.byml.zs": ("chests", "longshot_vines", "rupees"),
    "Banc/HyruleField/HyruleField_Child_Static.bcett.byml.zs": (
        "chests",
        "freestanding",
        "rupees",
        "tokens",
        "market_bridge",
        "talon",
    ),
    "Banc/IceCavern/IceCavern_Static.bcett.byml.zs": ("chests", "tokens"),
    "Banc/InsideJabuJabuBelly/InsideJabuJabuBelly_Static.bcett.byml.zs": ("drops", "chests", "tokens"),
    "Banc/InsideTheDekuTree/InsideTheDekuTree_Static.bcett.byml.zs": ("drops", "chests", "tokens"),
    "Banc/KakarikoVillage/KakarikoVillage_Adult_Alternative_Static.bcett.byml.zs": ("freestanding", "shops", "tokens"),
    "Banc/KakarikoVillage/KakarikoVillage_Adult_Static.bcett.byml.zs": ("freestanding", "shops", "tokens"),
    "Banc/KakarikoVillage/KakarikoVillage_Child_Static.bcett.byml.zs": ("freestanding", "tokens"),
    "Banc/KokiriForest/KokiriForest_Adult_Dynamic.bcett.byml.zs": ("chests", "rupees"),
    "Banc/KokiriForest/KokiriForest_Adult_Static.bcett.byml.zs": ("chests", "shops", "tokens"),
    "Banc/KokiriForest/KokiriForest_Child_Dynamic.bcett.byml.zs": ("chests", "rupees"),
    "Banc/KokiriForest/KokiriForest_Child_Static.bcett.byml.zs": ("chests", "saria_farewell", "shops", "tokens"),
    "Banc/LostWood/LostWood_Adult_Static.bcett.byml.zs": ("tokens", "trade"),
    "Banc/Market/Market_Child_Static.bcett.byml.zs": ("chests", "door", "shops", "tokens"),
    "Banc/SacredForestMeadow/SacredForestMeadow_Adult_Static.bcett.byml.zs": ("chests", "entrances", "tokens"),
    "Banc/SacredForestMeadow/SacredForestMeadow_Child_Static.bcett.byml.zs": ("chests", "entrances"),
    "Banc/ShadowTemple/ShadowTemple_Static.bcett.byml.zs": ("drops", "chests", "tokens"),
    "Banc/SpiritTemple/SpiritTemple_Static.bcett.byml.zs": ("drops", "chests", "tokens"),
    "Banc/WaterTemple/WaterTemple_Static.bcett.byml.zs": ("drops", "chests", "tokens"),
    "Banc/ZoraDomain/ZoraDomain_Adult_Alternative_Static.bcett.byml.zs": ("shops", "tokens"),
    "Banc/ZoraDomain/ZoraDomain_Adult_Static.bcett.byml.zs": ("shops", "tokens"),
    "Banc/ZoraDomain/ZoraDomain_Child_Static.bcett.byml.zs": ("chests", "shops"),
    "Banc/ZoraFountain/ZoraFountain_Adult_Dynamic.bcett.byml.zs": ("chests", "rupees"),
    "Banc/ZoraFountain/ZoraFountain_Adult_Static.bcett.byml.zs": ("freestanding", "tokens"),
    "Banc/ZoraRiver/ZoraRiver_Adult_Dynamic.bcett.byml.zs": ("chests", "rupees"),
    "Banc/ZoraRiver/ZoraRiver_Adult_Static.bcett.byml.zs": ("freestanding", "tokens"),
    "Banc/ZoraRiver/ZoraRiver_Child_Dynamic.bcett.byml.zs": ("chests", "rupees"),
    "Banc/ZoraRiver/ZoraRiver_Child_Static.bcett.byml.zs": ("freestanding", "tokens"),
    "ELink2/elink2.Product.110.belnk.zs": ("event_models", "songs", "ocarina_pickups", "world_pickups", "digging"),
    "Event/EventFlow/AllSage.bfevfl.zs": ("reward_bridge", "master_sword", "scene_handoff", "lacs_guard", "first_pull"),
    "Event/EventFlow/Dm_Awake_Fire_Get.110.bfevfl.zs": ("rewards", "event_models"),
    "Event/EventFlow/Dm_Awake_Forest_Get.110.bfevfl.zs": ("rewards", "event_models"),
    "Event/EventFlow/Dm_Awake_Shadow_Get.110.bfevfl.zs": ("rewards", "event_models"),
    "Event/EventFlow/Dm_Awake_Spirit_Get.110.bfevfl.zs": ("rewards", "event_models"),
    "Event/EventFlow/Dm_Awake_Water_Get.110.bfevfl.zs": ("rewards", "event_models"),
    "Event/EventFlow/Dm_DeathMtTrail_0025.bfevfl.zs": ("rewards", "event_models"),
    "Event/EventFlow/Dm_DeathMtTrail_0050.bfevfl.zs": ("gifts", "event_models", "trade"),
    "Event/EventFlow/Dm_FairyFountain_Courage.bfevfl.zs": ("gifts", "fairy_prices"),
    "Event/EventFlow/Dm_FairyFountain_Din.bfevfl.zs": ("gifts", "fairy_prices"),
    "Event/EventFlow/Dm_FairyFountain_Frore.bfevfl.zs": ("gifts", "fairy_prices"),
    "Event/EventFlow/Dm_FairyFountain_Nayru.bfevfl.zs": ("gifts", "fairy_prices"),
    "Event/EventFlow/Dm_FairyFountain_Power.bfevfl.zs": ("gifts", "fairy_prices"),
    "Event/EventFlow/Dm_FairyFountain_Wisdom.bfevfl.zs": ("gifts", "fairy_prices"),
    "Event/EventFlow/Dm_Goron_0030.bfevfl.zs": ("gifts", "event_models", "darunia", "progressive_bonus"),
    "Event/EventFlow/Dm_HrlCastle_0050.bfevfl.zs": ("gifts", "event_models", "trade"),
    "Event/EventFlow/Dm_Kokiri_0130.bfevfl.zs": ("rewards", "event_models", "deku_tree_story"),
    "Event/EventFlow/Dm_Kokiri_0150.bfevfl.zs": ("saria_farewell", "event_models"),
    "Event/EventFlow/Dm_Kokiri_0155.bfevfl.zs": ("gifts", "scene_gifts", "event_models", "saria_farewell", "ocarina"),
    "Event/EventFlow/Dm_LostWood_0040.bfevfl.zs": ("gifts", "event_models"),
    "Event/EventFlow/Dm_MelodyGet_Time.bfevfl.zs": ("gifts", "scene_gifts", "event_models", "ocarina"),
    "Event/EventFlow/Dm_SY_BancChangeArrive.bfevfl.zs": (
        "king_zora",
        "rolling_goron",
        "master_sword",
        "scene_handoff",
        "fortress",
    ),
    "Event/EventFlow/Dm_SY_BancChange_EscapeDungeon.bfevfl.zs": ("gamedata", "lacs_guard", "deku_tree_story", "trade"),
    "Event/EventFlow/Dm_SY_Get.bfevfl.zs": ("ocarina_receipt", "progressive_pickup", "ocarina"),
    "Event/EventFlow/Dm_SY_GetInEvent.bfevfl.zs": ("gifts", "scrubs", "event_models", "bags", "ocarina", "trade"),
    "Event/EventFlow/Dm_SY_Get_WithoutPlayer.bfevfl.zs": ("ocarina_receipt", "progressive_pickup", "ocarina"),
    "Event/EventFlow/Dm_SageRoom_0005.bfevfl.zs": ("rewards", "event_models", "pedestal_window"),
    "Event/EventFlow/Dm_TimeTemple_0130.bfevfl.zs": ("gifts", "event_models"),
    "Event/EventFlow/Dm_ZoraFountain_0030.bfevfl.zs": ("rewards", "event_models"),
    "Event/EventFlow/DoorOfTime.bfevfl.zs": (
        "door",
        "master_sword",
        "scene_handoff",
        "darunia",
        "trade",
        "zelda_courtyard",
        "first_pull",
    ),
    "Event/EventFlow/Enemy_Scrub_Business_Common.bfevfl.zs": ("scrubs", "scrub_hint"),
    "Event/EventFlow/Dm_SY_TreasureboxSmall.bfevfl.zs": ("keys", "progressive", "progressive_models"),
    "Event/EventFlow/Dm_SY_Treasurebox.bfevfl.zs": ("keys", "progressive", "progressive_models"),
    "Event/EventFlow/NaviChat.bfevfl.zs": ("keys", "progressive", "progressive_models"),
    "Event/EventFlow/MiniGame_SequentialChoiceTreasure.bfevfl.zs": ("progressive", "progressive_models"),
    "Event/EventFlow/GetPouchContent.bfevfl.zs": (
        "custom_items",
        "scene_gifts",
        "scene_handoff",
        "progressive_bonus",
        "keys",
        "progressive",
        "bags",
        "ocarina",
        "trade",
        "pedestal_window",
    ),
    "Event/EventFlow/Goto_HyruleCastle.bfevfl.zs": (
        "gifts",
        "door",
        "saria_farewell",
        "scene_handoff",
        "trade",
        "zelda_courtyard",
    ),
    "Event/EventFlow/MiniGame_BombchuBowling.bfevfl.zs": ("gifts", "story_gates"),
    "Event/EventFlow/MiniGame_DampeRace.bfevfl.zs": ("dampe_safety", "dampe_first_race"),
    "Event/EventFlow/Minigame_FindOutCucco.bfevfl.zs": ("gifts", "talon"),
    "Event/EventFlow/MiniGame_Fishing.bfevfl.zs": ("fishing", "gifts", "progressive_bonus"),
    "Event/EventFlow/Npc_Kokiri_Mido_Child.bfevfl.zs": ("gamedata", "deku_tree_story"),
    "Event/EventFlow/Npc_Goron_Biggoron_Adult.bfevfl.zs": ("gifts", "event_models", "trade"),
    "Event/EventFlow/Npc_Hylia_009_Adult.bfevfl.zs": ("gifts", "start_items", "scene_handoff"),
    "Event/EventFlow/Npc_Hylia_048_BottleShop.bfevfl.zs": ("gifts", "big_poes"),
    "Event/EventFlow/Npc_Hylia_053_Adult.bfevfl.zs": ("gifts", "trade"),
    "Event/EventFlow/Npc_Hylia_Dampe_001.110.bfevfl.zs": ("gifts", "digging"),
    "Event/EventFlow/Npc_SkullKid_Child_02.bfevfl.zs": ("skull_kid", "gifts"),
    "Event/EventFlow/ReplaceEquipmentForEraChange.bfevfl.zs": ("equipment", "master_sword"),
    "Event/EventFlow/SubEvent_FindRichard.bfevfl.zs": ("gifts", "richard_white_dog"),
    "GameData/GameDataList.Product.110.byml.zs": (
        "gamedata",
        "gifts",
        "flags",
        "age",
        "door",
        "reward_bridge",
        "mido_schedule",
        "fairy_prices",
        "lacs_guard",
        "richard",
        "trade",
        "fire_cells",
    ),
    "Mals/<language>.Product.110.sarc.zs": (
        "gifts",
        "custom_items",
        "dampe_refusal",
        "talon",
        "big_poes",
        "merchant_prices",
        "scrub_hint",
        "static_hint",
        "giver_hint",
        "event_lines",
        "gossip_hint",
        "sheik_hint",
        "trials",
        "keys",
        "digging",
        "story_gates",
        "progressive_carriers",
        "trade",
        "pedestal_window",
    ),
    "Pack/Actor/Npc_Hylia_018_Shop_Adult.pack.zs": ("shops", "story_gates"),
    "Pack/Actor/Npc_Hylia_018_Shop_Child.pack.zs": ("shops", "story_gates"),
    "RSDB/ActorInfo.Product.111.rstbl.byml.zs": (
        "tokens",
        "custom_items",
        "jail_keys",
        "floor_keys",
        "event_models",
        "saria_farewell",
        "getitem",
        "songs",
        "ocarina_pickups",
        "world_pickups",
        "digging",
        "master_sword_get",
        "progressive_carriers",
        "trade",
    ),
    "RSDB/EventSetting.Product.111.rstbl.byml.zs": (
        "receive_event",
        "scene_handoff",
        "keys",
        "progressive",
        "progressive_models",
        "trade",
        "zelda_courtyard",
        "first_pull",
    ),
    "RSDB/GameActorInfo.Product.111.rstbl.byml.zs": (
        "tokens",
        "custom_items",
        "floor_keys",
        "event_models",
        "saria_farewell",
        "songs",
        "ocarina_pickups",
        "world_pickups",
        "digging",
        "master_sword_get",
        "progressive_carriers",
        "trade",
    ),
    "RSDB/GameAnalyzedEventInfo.Product.111.rstbl.byml.zs": (
        "gifts",
        "receive_event",
        "rolling_goron",
        "scene_gifts",
        "scene_handoff",
        "keys",
        "progressive",
        "progressive_models",
        "trade",
        "zelda_courtyard",
        "first_pull",
    ),
    "RSDB/PouchActorInfo.Product.111.rstbl.byml.zs": (
        "large_get",
        "tokens",
        "custom_items",
        "jail_keys",
        "floor_keys",
        "songs",
        "ocarina_pickups",
        "world_pickups",
        "master_sword_get",
        "progressive_carriers",
    ),
}

EXCLUSIVE_FILE_PAIRS = (
    ("Event/EventFlow/Dm_Goron_0030.bfevfl.zs", ("event_models", "progressive_bonus")),
    ("Event/EventFlow/Dm_Goron_0030.bfevfl.zs", ("gifts", "progressive_bonus")),
    ("Event/EventFlow/Dm_Kokiri_0155.bfevfl.zs", ("event_models", "ocarina")),
    ("Event/EventFlow/Dm_Kokiri_0155.bfevfl.zs", ("gifts", "ocarina")),
    ("Event/EventFlow/Dm_Kokiri_0155.bfevfl.zs", ("ocarina", "scene_gifts")),
    # Selected trade sources are owned by trade, not simultaneously compiled by gifts.
    ("Event/EventFlow/Dm_DeathMtTrail_0050.bfevfl.zs", ("gifts", "trade")),
    ("Event/EventFlow/Dm_HrlCastle_0050.bfevfl.zs", ("gifts", "trade")),
    ("Event/EventFlow/Goto_HyruleCastle.bfevfl.zs", ("gifts", "trade")),
    ("Event/EventFlow/Npc_Goron_Biggoron_Adult.bfevfl.zs", ("gifts", "trade")),
    # Only child trade writes these files, and child trade keeps the native courtyard.
    ("Event/EventFlow/DoorOfTime.bfevfl.zs", ("trade", "zelda_courtyard")),
    ("Event/EventFlow/Goto_HyruleCastle.bfevfl.zs", ("trade", "zelda_courtyard")),
    ("RSDB/EventSetting.Product.111.rstbl.byml.zs", ("trade", "zelda_courtyard")),
    ("RSDB/GameAnalyzedEventInfo.Product.111.rstbl.byml.zs", ("trade", "zelda_courtyard")),
)

SAME_UNIT_PAIRS = (
    ("bags", "keys"),
    ("bags", "ocarina"),
    ("bags", "progressive"),
    ("big_poes", "event_lines"),
    ("darunia", "gifts"),
    ("darunia", "progressive_bonus"),
    ("equipment", "master_sword"),
    ("flags", "gifts"),
    ("gifts", "ocarina"),
    ("gifts", "scene_gifts"),
    ("gifts", "start_items"),
    ("ocarina", "ocarina_receipt"),
    ("ocarina", "progressive_pickup"),
    ("ocarina", "scrubs"),
    ("ocarina_receipt", "progressive_pickup"),
    ("scrub_hint", "scrubs"),
)

BASELINE_TESTS = {
    ("age", "door"): "tests/test_door_dump.py::test_song_only_native_output_keeps_play_once_and_all_other_story_paths",
    (
        "bags",
        "keys",
    ): "tests/test_key_bindings.py::test_public_seed_preserves_named_key_credit_and_first_weapon_bag[Obj_TBox_A_01]",
    (
        "bags",
        "scene_handoff",
    ): "tests/test_scene_handoff_dump.py::test_each_lesson_and_farewell_really_grants_effective_reward_once[*]",
    ("bags", "scrubs"): "tests/test_scrub_shields.py::test_bag_guards_compose_in_either_order[False]",
    (
        "big_poes",
        "event_lines",
    ): "tests/test_big_poe_lines_dump.py::test_collector_count_and_non_bottle_reward_name_compose_in_every_language",
    (
        "chests",
        "door",
    ): "tests/test_writer_pairs_dump.py::test_banc_writers_preserve_every_other_actors_native_edit",
    (
        "chests",
        "longshot_vines",
    ): "tests/test_longshot_vines.py::test_common_writer_keeps_chest_and_other_dynamic_edits",
    (
        "chests",
        "tokens",
    ): (
        "tests/test_custom_token_composition.py::"
        "test_both_producers_packs_and_placements_are_written_and_the_dump_is_untouched"
    ),
    (
        "custom_items",
        "getitem",
    ): "tests/test_songs_composition.py::test_every_edit_lands_in_order_and_the_song_step_runs_last",
    (
        "custom_items",
        "large_get",
    ): "tests/test_tokens_dump.py::test_custom_chest_items_and_token_pickups_write_one_valid_set_of_tables",
    (
        "custom_items",
        "saria_farewell",
    ): "tests/test_tokens_dump.py::test_custom_chest_items_and_token_pickups_write_one_valid_set_of_tables",
    (
        "custom_items",
        "songs",
    ): "tests/test_songs_composition.py::test_every_edit_lands_in_order_and_the_song_step_runs_last",
    (
        "custom_items",
        "tokens",
    ): "tests/test_songs_composition.py::test_every_edit_lands_in_order_and_the_song_step_runs_last",
    (
        "dampe_first_race",
        "dampe_safety",
    ): "tests/test_dampe_safety.py::test_first_race_repair_preserves_the_no_tool_refusal",
    ("darunia", "door"): "tests/test_door_story.py::test_darunia_fire_guard_composes_in_either_order[True]",
    (
        "door",
        "saria_farewell",
    ): "tests/test_door_story.py::test_dump_gift_edits_preserve_door_progress_in_production_order",
    (
        "door",
        "scene_handoff",
    ): "tests/test_door_story.py::test_dump_gift_edits_preserve_door_progress_in_production_order",
    (
        "equipment",
        "master_sword",
    ): "tests/test_master_sword.py::test_era_never_creates_ownership_or_equips_an_unowned_adult_blade",
    (
        "event_lines",
        "giver_hint",
    ): "tests/test_giver_hints_dump.py::test_frog_preview_composes_with_pr43_final_and_repeat_reward_names",
    (
        "event_models",
        "gifts",
    ): (
        "tests/test_event_models.py::"
        "test_the_grant_still_names_the_real_item_after_the_gift_patch_and_the_rename_compose"
    ),
    ("event_models", "songs"): "tests/test_songs.py::test_event_users_and_song_users_go_into_one_table_in_either_order",
    (
        "fortress",
        "master_sword",
    ): "tests/test_fast_fortress.py::test_dump_focused_seed_composes_the_writer_after_every_other_writer_of_its_flows",
    (
        "fortress",
        "scene_handoff",
    ): "tests/test_fast_fortress.py::test_dump_focused_seed_composes_the_writer_after_every_other_writer_of_its_flows",
    ("gamedata", "gifts"): "tests/test_settings_forest_dump.py::test_forest_defaults_compose_with_new_saved_gift_flag",
    ("getitem", "songs"): "tests/test_songs_composition.py::test_every_edit_lands_in_order_and_the_song_step_runs_last",
    (
        "getitem",
        "tokens",
    ): "tests/test_songs_composition.py::test_every_edit_lands_in_order_and_the_song_step_runs_last",
    (
        "gifts",
        "scene_handoff",
    ): (
        "tests/test_scene_handoff_dump.py::"
        "test_each_lesson_and_farewell_really_grants_effective_reward_once[moved-storm]"
    ),
    (
        "gifts",
        "talon",
    ): "tests/test_talon_dump.py::test_flow_after_the_gift_swap_drops_only_the_prop_beat_and_recap_line",
    (
        "giver_hint",
        "static_hint",
    ): "tests/test_giver_hints_dump.py::test_new_writer_never_overwrites_existing_altar_coverage",
    (
        "large_get",
        "ocarina_pickups",
    ): (
        "tests/test_ocarina_song_drops_dump.py::"
        "test_dump_the_large_gets_generated_pickups_and_token_drops_compose_in_one_written_registry"
    ),
    (
        "large_get",
        "songs",
    ): (
        "tests/test_ocarina_song_drops_dump.py::"
        "test_dump_the_large_gets_generated_pickups_and_token_drops_compose_in_one_written_registry"
    ),
    (
        "large_get",
        "tokens",
    ): (
        "tests/test_ocarina_song_drops_dump.py::"
        "test_dump_the_large_gets_generated_pickups_and_token_drops_compose_in_one_written_registry"
    ),
    (
        "ocarina",
        "ocarina_receipt",
    ): "tests/test_t1a_receipt.py::test_fairy_after_time_keeps_saved_and_live_time_through_cleanup_and_autosave",
    (
        "ocarina",
        "progressive_pickup",
    ): (
        "tests/test_progressive_pickup.py::"
        "test_the_dispatch_composes_after_the_ocarina_receipt_and_before_the_keep_time_guard"
    ),
    (
        "ocarina_receipt",
        "progressive_pickup",
    ): (
        "tests/test_progressive_pickup.py::"
        "test_the_dispatch_composes_after_the_ocarina_receipt_and_before_the_keep_time_guard"
    ),
    (
        "ocarina",
        "scene_handoff",
    ): "tests/test_scene_handoff_dump.py::test_staged_target_callers_never_enter_pose_or_cinematic_context",
    (
        "ocarina_pickups",
        "songs",
    ): (
        "tests/test_ocarina_song_drops_dump.py::"
        "test_dump_the_large_gets_generated_pickups_and_token_drops_compose_in_one_written_registry"
    ),
    (
        "ocarina_pickups",
        "tokens",
    ): (
        "tests/test_ocarina_song_drops_dump.py::"
        "test_dump_the_large_gets_generated_pickups_and_token_drops_compose_in_one_written_registry"
    ),
    (
        "ocarina_pickups",
        "world_pickups",
    ): "tests/test_pickup_builder.py::test_dump_single_item_pickups_write_with_the_ocarina_pickups",
    (
        "saria_farewell",
        "tokens",
    ): "tests/test_tokens_dump.py::test_custom_chest_items_and_token_pickups_write_one_valid_set_of_tables",
    (
        "scrub_hint",
        "scrubs",
    ): "tests/test_static_hints_dump.py::test_scrub_offers_distinguish_shared_heart_sellers_and_keep_purchase_gates",
    ("songs", "tokens"): "tests/test_songs_composition.py::test_every_edit_lands_in_order_and_the_song_step_runs_last",
    (
        "songs",
        "world_pickups",
    ): "tests/test_pickup_builder.py::test_build_composes_with_the_song_step_and_leaves_static_to_it",
}

_FIELD_WRITERS = "tests/test_writer_pairs_dump.py::test_banc_writers_preserve_every_other_actors_native_edit"

COMPOSITION_TESTS = {
    ("fishing", "gifts"): "tests/test_fishing_dump.py::test_native_first_prize_writers_preserve_gifts_and_bonus_guard",
    ("fishing", "progressive_bonus"): (
        "tests/test_fishing_dump.py::test_native_first_prize_writers_preserve_gifts_and_bonus_guard"
    ),
    ("gifts", "progressive_bonus"): (
        "tests/test_fishing_dump.py::test_native_first_prize_writers_preserve_gifts_and_bonus_guard"
    ),
    ("chests", "market_bridge"): _FIELD_WRITERS,
    ("freestanding", "market_bridge"): _FIELD_WRITERS,
    ("market_bridge", "rupees"): _FIELD_WRITERS,
    ("market_bridge", "talon"): _FIELD_WRITERS,
    ("market_bridge", "tokens"): _FIELD_WRITERS,
    (
        "chests",
        "door",
    ): "tests/test_writer_pairs_dump.py::test_banc_writers_preserve_every_other_actors_native_edit",
    (
        "bags",
        "pedestal_window",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "big_poes",
        "pedestal_window",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "custom_items",
        "pedestal_window",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "dampe_refusal",
        "pedestal_window",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "digging",
        "pedestal_window",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "event_lines",
        "pedestal_window",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "event_models",
        "pedestal_window",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "giver_hint",
        "pedestal_window",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "gifts",
        "pedestal_window",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "gossip_hint",
        "pedestal_window",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "keys",
        "pedestal_window",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "ocarina",
        "pedestal_window",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "pedestal_window",
        "progressive",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "pedestal_window",
        "progressive_bonus",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "pedestal_window",
        "rewards",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "pedestal_window",
        "scene_gifts",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "pedestal_window",
        "scene_handoff",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "pedestal_window",
        "scrub_hint",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "pedestal_window",
        "sheik_hint",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "pedestal_window",
        "static_hint",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "pedestal_window",
        "talon",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "pedestal_window",
        "trials",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "pedestal_window",
        "progressive_carriers",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "pedestal_window",
        "story_gates",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "pedestal_window",
        "trade",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    ("fortress", "king_zora"): (
        "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units"
    ),
    ("king_zora", "master_sword"): (
        "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units"
    ),
    ("king_zora", "scene_handoff"): (
        "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units"
    ),
    ("age", "richard"): (
        "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units"
    ),
    ("door", "richard"): (
        "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units"
    ),
    ("fairy_prices", "richard"): (
        "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units"
    ),
    ("flags", "richard"): (
        "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units"
    ),
    ("gamedata", "richard"): (
        "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units"
    ),
    ("gifts", "richard"): (
        "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units"
    ),
    ("lacs_guard", "richard"): (
        "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units"
    ),
    ("mido_schedule", "richard"): (
        "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units"
    ),
    ("reward_bridge", "richard"): (
        "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units"
    ),
    ("big_poes", "story_gates"): (
        "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits"
    ),
    ("custom_items", "story_gates"): (
        "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits"
    ),
    ("dampe_refusal", "story_gates"): (
        "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits"
    ),
    ("digging", "story_gates"): (
        "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits"
    ),
    ("event_lines", "story_gates"): (
        "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits"
    ),
    ("gifts", "story_gates"): (
        "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units"
    ),
    ("giver_hint", "story_gates"): (
        "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits"
    ),
    ("gossip_hint", "story_gates"): (
        "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits"
    ),
    ("keys", "story_gates"): (
        "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits"
    ),
    ("scrub_hint", "story_gates"): (
        "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits"
    ),
    ("sheik_hint", "story_gates"): (
        "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits"
    ),
    ("shops", "story_gates"): (
        "tests/test_writer_pairs_dump.py::test_bazaar_stock_release_preserves_shuffled_goods_in_both_native_packs"
    ),
    ("static_hint", "story_gates"): (
        "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits"
    ),
    ("story_gates", "talon"): (
        "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits"
    ),
    ("story_gates", "trials"): (
        "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits"
    ),
    (
        "master_sword_get",
        "progressive_carriers",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "progressive_carriers",
        "story_gates",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "big_poes",
        "progressive_carriers",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "custom_items",
        "progressive_carriers",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "dampe_refusal",
        "progressive_carriers",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "digging",
        "progressive_carriers",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "event_lines",
        "progressive_carriers",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "event_models",
        "progressive_carriers",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "floor_keys",
        "progressive_carriers",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "getitem",
        "progressive_carriers",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "gifts",
        "progressive_carriers",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "gifts",
        "progressive_models",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "giver_hint",
        "progressive_carriers",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "gossip_hint",
        "progressive_carriers",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "jail_keys",
        "progressive_carriers",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "keys",
        "progressive_carriers",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "keys",
        "progressive_models",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "large_get",
        "progressive_carriers",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "ocarina_pickups",
        "progressive_carriers",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "progressive",
        "progressive_models",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "progressive_carriers",
        "saria_farewell",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "progressive_carriers",
        "scrub_hint",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "progressive_carriers",
        "sheik_hint",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "progressive_carriers",
        "songs",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "progressive_carriers",
        "static_hint",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "progressive_carriers",
        "talon",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "progressive_carriers",
        "tokens",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "progressive_carriers",
        "trials",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "progressive_carriers",
        "world_pickups",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "progressive_models",
        "receive_event",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "progressive_models",
        "scene_gifts",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "progressive_models",
        "scene_handoff",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    ("age", "lacs_guard"): (
        "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units"
    ),
    ("deku_tree_story", "gamedata"): (
        "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units"
    ),
    ("deku_tree_story", "lacs_guard"): (
        "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units"
    ),
    ("deku_tree_story", "event_models"): (
        "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units"
    ),
    ("deku_tree_story", "rewards"): (
        "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units"
    ),
    ("door", "lacs_guard"): (
        "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units"
    ),
    ("fairy_prices", "lacs_guard"): (
        "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units"
    ),
    ("flags", "lacs_guard"): (
        "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units"
    ),
    ("gamedata", "lacs_guard"): (
        "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units"
    ),
    ("gifts", "lacs_guard"): (
        "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units"
    ),
    ("lacs_guard", "master_sword"): (
        "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units"
    ),
    ("lacs_guard", "mido_schedule"): (
        "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units"
    ),
    ("lacs_guard", "reward_bridge"): (
        "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units"
    ),
    ("lacs_guard", "scene_handoff"): (
        "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units"
    ),
    ("bags", "gifts"): (
        "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units"
    ),
    ("gifts", "scrubs"): (
        "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units"
    ),
    ("age", "fairy_prices"): (
        "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units"
    ),
    ("door", "fairy_prices"): (
        "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units"
    ),
    ("fairy_prices", "flags"): (
        "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units"
    ),
    ("fairy_prices", "gamedata"): (
        "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units"
    ),
    ("fairy_prices", "gifts"): (
        "tests/test_writer_pairs_dump.py::test_public_fee_fairy_text_and_courage_wrapper_edits_survive_in_one_seed"
    ),
    ("fairy_prices", "mido_schedule"): (
        "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units"
    ),
    ("fairy_prices", "reward_bridge"): (
        "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units"
    ),
    (
        "big_poes",
        "digging",
    ): (
        "tests/test_digging_text_composition_dump.py::"
        "test_digging_and_all_text_writers_preserve_edits_in_every_language"
    ),
    (
        "custom_items",
        "digging",
    ): (
        "tests/test_digging_text_composition_dump.py::"
        "test_digging_and_all_text_writers_preserve_edits_in_every_language"
    ),
    (
        "dampe_refusal",
        "digging",
    ): (
        "tests/test_digging_text_composition_dump.py::"
        "test_digging_and_all_text_writers_preserve_edits_in_every_language"
    ),
    (
        "digging",
        "event_lines",
    ): (
        "tests/test_digging_text_composition_dump.py::"
        "test_digging_and_all_text_writers_preserve_edits_in_every_language"
    ),
    (
        "digging",
        "event_models",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "digging",
        "floor_keys",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "digging",
        "getitem",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "digging",
        "giver_hint",
    ): (
        "tests/test_digging_text_composition_dump.py::"
        "test_digging_and_all_text_writers_preserve_edits_in_every_language"
    ),
    (
        "digging",
        "gifts",
    ): (
        "tests/test_digging_text_composition_dump.py::"
        "test_digging_and_all_text_writers_preserve_edits_in_every_language"
    ),
    (
        "digging",
        "gossip_hint",
    ): (
        "tests/test_digging_text_composition_dump.py::"
        "test_digging_and_all_text_writers_preserve_edits_in_every_language"
    ),
    (
        "digging",
        "jail_keys",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "digging",
        "keys",
    ): (
        "tests/test_digging_text_composition_dump.py::"
        "test_digging_and_all_text_writers_preserve_edits_in_every_language"
    ),
    (
        "digging",
        "ocarina_pickups",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "digging",
        "saria_farewell",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "digging",
        "scrub_hint",
    ): (
        "tests/test_digging_text_composition_dump.py::"
        "test_digging_and_all_text_writers_preserve_edits_in_every_language"
    ),
    (
        "digging",
        "sheik_hint",
    ): (
        "tests/test_digging_text_composition_dump.py::"
        "test_digging_and_all_text_writers_preserve_edits_in_every_language"
    ),
    (
        "digging",
        "songs",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "digging",
        "static_hint",
    ): (
        "tests/test_digging_text_composition_dump.py::"
        "test_digging_and_all_text_writers_preserve_edits_in_every_language"
    ),
    (
        "digging",
        "talon",
    ): (
        "tests/test_digging_text_composition_dump.py::"
        "test_digging_and_all_text_writers_preserve_edits_in_every_language"
    ),
    (
        "digging",
        "tokens",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "digging",
        "trials",
    ): (
        "tests/test_digging_text_composition_dump.py::"
        "test_digging_and_all_text_writers_preserve_edits_in_every_language"
    ),
    (
        "digging",
        "world_pickups",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "age",
        "door",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "age",
        "flags",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "age",
        "gamedata",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "age",
        "gifts",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "age",
        "mido_schedule",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "age",
        "reward_bridge",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "bags",
        "custom_items",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "bags",
        "event_models",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "bags",
        "keys",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "bags",
        "ocarina",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "bags",
        "progressive",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "bags",
        "progressive_bonus",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "bags",
        "scene_gifts",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "bags",
        "scene_handoff",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "bags",
        "scrubs",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "big_poes",
        "custom_items",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "big_poes",
        "dampe_refusal",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "big_poes",
        "event_lines",
    ): "tests/test_writer_pairs_dump.py::test_public_generation_passes_nondefault_poe_count_to_the_moved_reward_writer",
    (
        "big_poes",
        "gifts",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "big_poes",
        "giver_hint",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "big_poes",
        "gossip_hint",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "big_poes",
        "keys",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "big_poes",
        "scrub_hint",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "big_poes",
        "sheik_hint",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "big_poes",
        "static_hint",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "big_poes",
        "talon",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "big_poes",
        "trials",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    ("chests", "drops"): "tests/test_writer_pairs_dump.py::test_banc_writers_preserve_every_other_actors_native_edit",
    (
        "chests",
        "entrances",
    ): "tests/test_writer_pairs_dump.py::test_banc_writers_preserve_every_other_actors_native_edit",
    (
        "chests",
        "floor_keys",
    ): "tests/test_writer_pairs_dump.py::test_banc_writers_preserve_every_other_actors_native_edit",
    (
        "chests",
        "freestanding",
    ): "tests/test_writer_pairs_dump.py::test_banc_writers_preserve_every_other_actors_native_edit",
    (
        "chests",
        "longshot_vines",
    ): "tests/test_writer_pairs_dump.py::test_banc_writers_preserve_every_other_actors_native_edit",
    ("chests", "rupees"): "tests/test_writer_pairs_dump.py::test_banc_writers_preserve_every_other_actors_native_edit",
    (
        "chests",
        "saria_farewell",
    ): "tests/test_writer_pairs_dump.py::test_banc_writers_preserve_every_other_actors_native_edit",
    ("chests", "shops"): "tests/test_writer_pairs_dump.py::test_banc_writers_preserve_every_other_actors_native_edit",
    ("chests", "talon"): "tests/test_writer_pairs_dump.py::test_banc_writers_preserve_every_other_actors_native_edit",
    ("chests", "tokens"): "tests/test_writer_pairs_dump.py::test_banc_writers_preserve_every_other_actors_native_edit",
    (
        "custom_items",
        "dampe_refusal",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "custom_items",
        "event_lines",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "custom_items",
        "event_models",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "custom_items",
        "floor_keys",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "custom_items",
        "getitem",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "custom_items",
        "gifts",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "custom_items",
        "giver_hint",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "custom_items",
        "gossip_hint",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "custom_items",
        "jail_keys",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "custom_items",
        "keys",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "custom_items",
        "large_get",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "custom_items",
        "ocarina",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "custom_items",
        "ocarina_pickups",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "custom_items",
        "progressive",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "custom_items",
        "progressive_bonus",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "custom_items",
        "saria_farewell",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "custom_items",
        "scene_gifts",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "custom_items",
        "scene_handoff",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "custom_items",
        "scrub_hint",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "custom_items",
        "sheik_hint",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "custom_items",
        "songs",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "custom_items",
        "static_hint",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "custom_items",
        "talon",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "custom_items",
        "tokens",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "custom_items",
        "trials",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "custom_items",
        "world_pickups",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "dampe_first_race",
        "dampe_safety",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "dampe_refusal",
        "event_lines",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "dampe_refusal",
        "gifts",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "dampe_refusal",
        "giver_hint",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "dampe_refusal",
        "gossip_hint",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "dampe_refusal",
        "keys",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "dampe_refusal",
        "scrub_hint",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "dampe_refusal",
        "sheik_hint",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "dampe_refusal",
        "static_hint",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "dampe_refusal",
        "talon",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "dampe_refusal",
        "trials",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "darunia",
        "door",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "darunia",
        "event_models",
    ): "tests/test_writer_pairs_dump.py::test_legacy_darunia_gift_and_prop_keep_the_source_once_guards",
    (
        "darunia",
        "gifts",
    ): "tests/test_writer_pairs_dump.py::test_legacy_darunia_gift_and_prop_keep_the_source_once_guards",
    (
        "darunia",
        "master_sword",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "darunia",
        "progressive_bonus",
    ): "tests/test_writer_pairs_dump.py::test_public_handoff_preserves_darunias_once_tail_and_the_started_storm_song",
    (
        "darunia",
        "scene_handoff",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "door",
        "flags",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "door",
        "gamedata",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "door",
        "gifts",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "door",
        "master_sword",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "door",
        "mido_schedule",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "door",
        "reward_bridge",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "door",
        "saria_farewell",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "door",
        "scene_handoff",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    ("door", "shops"): "tests/test_writer_pairs_dump.py::test_banc_writers_preserve_every_other_actors_native_edit",
    ("door", "tokens"): "tests/test_writer_pairs_dump.py::test_banc_writers_preserve_every_other_actors_native_edit",
    (
        "drops",
        "entrances",
    ): "tests/test_writer_pairs_dump.py::test_banc_writers_preserve_every_other_actors_native_edit",
    ("drops", "tokens"): "tests/test_writer_pairs_dump.py::test_banc_writers_preserve_every_other_actors_native_edit",
    (
        "entrances",
        "freestanding",
    ): "tests/test_writer_pairs_dump.py::test_banc_writers_preserve_every_other_actors_native_edit",
    (
        "entrances",
        "tokens",
    ): "tests/test_writer_pairs_dump.py::test_banc_writers_preserve_every_other_actors_native_edit",
    (
        "equipment",
        "master_sword",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "event_lines",
        "gifts",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "event_lines",
        "giver_hint",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "event_lines",
        "gossip_hint",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "event_lines",
        "keys",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "event_lines",
        "scrub_hint",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "event_lines",
        "sheik_hint",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "event_lines",
        "static_hint",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "event_lines",
        "talon",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "event_lines",
        "trials",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "event_models",
        "floor_keys",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "event_models",
        "getitem",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "event_models",
        "gifts",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "event_models",
        "jail_keys",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "event_models",
        "ocarina",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "event_models",
        "ocarina_pickups",
    ): "tests/test_writer_pairs_dump.py::test_event_song_and_both_pickup_effect_users_survive_in_one_native_table",
    (
        "event_models",
        "rewards",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "event_models",
        "saria_farewell",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "event_models",
        "scene_gifts",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "event_models",
        "scrubs",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "event_models",
        "songs",
    ): "tests/test_writer_pairs_dump.py::test_event_song_and_both_pickup_effect_users_survive_in_one_native_table",
    (
        "event_models",
        "tokens",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "event_models",
        "world_pickups",
    ): "tests/test_writer_pairs_dump.py::test_event_song_and_both_pickup_effect_users_survive_in_one_native_table",
    (
        "flags",
        "gamedata",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "flags",
        "gifts",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "flags",
        "mido_schedule",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "flags",
        "reward_bridge",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "floor_keys",
        "getitem",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "floor_keys",
        "jail_keys",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "floor_keys",
        "large_get",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "floor_keys",
        "ocarina_pickups",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "floor_keys",
        "saria_farewell",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "floor_keys",
        "songs",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "floor_keys",
        "tokens",
    ): "tests/test_writer_pairs_dump.py::test_banc_writers_preserve_every_other_actors_native_edit",
    (
        "floor_keys",
        "world_pickups",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "fortress",
        "master_sword",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "fortress",
        "scene_handoff",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "freestanding",
        "rupees",
    ): "tests/test_writer_pairs_dump.py::test_banc_writers_preserve_every_other_actors_native_edit",
    (
        "freestanding",
        "shops",
    ): "tests/test_writer_pairs_dump.py::test_banc_writers_preserve_every_other_actors_native_edit",
    (
        "freestanding",
        "talon",
    ): "tests/test_writer_pairs_dump.py::test_banc_writers_preserve_every_other_actors_native_edit",
    (
        "freestanding",
        "tokens",
    ): "tests/test_writer_pairs_dump.py::test_banc_writers_preserve_every_other_actors_native_edit",
    (
        "gamedata",
        "gifts",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "gamedata",
        "mido_schedule",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "gamedata",
        "reward_bridge",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "getitem",
        "jail_keys",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "getitem",
        "ocarina_pickups",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "getitem",
        "saria_farewell",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "getitem",
        "songs",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "getitem",
        "tokens",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "getitem",
        "world_pickups",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "gifts",
        "giver_hint",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "gifts",
        "gossip_hint",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "gifts",
        "keys",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "gifts",
        "mido_schedule",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "gifts",
        "ocarina",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "gifts",
        "progressive",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "gifts",
        "receive_event",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "gifts",
        "reward_bridge",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "gifts",
        "richard_white_dog",
    ): "tests/test_richard_white_dog.py::test_shuffled_reward_and_original_return_paths_survive",
    (
        "gifts",
        "saria_farewell",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "gifts",
        "scene_gifts",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "gifts",
        "scene_handoff",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "gifts",
        "scrub_hint",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "gifts",
        "sheik_hint",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "gifts",
        "skull_kid",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "gifts",
        "start_items",
    ): "tests/test_writer_pairs_dump.py::test_public_handoff_preserves_darunias_once_tail_and_the_started_storm_song",
    (
        "gifts",
        "static_hint",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "gifts",
        "talon",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "gifts",
        "trials",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "giver_hint",
        "gossip_hint",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "giver_hint",
        "keys",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "giver_hint",
        "scrub_hint",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "giver_hint",
        "sheik_hint",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "giver_hint",
        "static_hint",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "giver_hint",
        "talon",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "giver_hint",
        "trials",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "gossip_hint",
        "keys",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "gossip_hint",
        "scrub_hint",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "gossip_hint",
        "sheik_hint",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "gossip_hint",
        "static_hint",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "gossip_hint",
        "talon",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "gossip_hint",
        "trials",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "jail_keys",
        "large_get",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "jail_keys",
        "ocarina_pickups",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "jail_keys",
        "saria_farewell",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "jail_keys",
        "songs",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "jail_keys",
        "tokens",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "jail_keys",
        "world_pickups",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "keys",
        "ocarina",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "keys",
        "progressive",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "keys",
        "progressive_bonus",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "keys",
        "receive_event",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "keys",
        "scene_gifts",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "keys",
        "scene_handoff",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "keys",
        "scrub_hint",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "keys",
        "sheik_hint",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "keys",
        "static_hint",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "keys",
        "talon",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "keys",
        "trials",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "large_get",
        "ocarina_pickups",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "large_get",
        "songs",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "large_get",
        "tokens",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "large_get",
        "world_pickups",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "longshot_vines",
        "rupees",
    ): "tests/test_writer_pairs_dump.py::test_banc_writers_preserve_every_other_actors_native_edit",
    (
        "master_sword",
        "reward_bridge",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "master_sword",
        "scene_handoff",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "mido_schedule",
        "reward_bridge",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "ocarina",
        "ocarina_receipt",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "ocarina",
        "progressive_pickup",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "ocarina_receipt",
        "progressive_pickup",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "ocarina",
        "progressive",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "ocarina",
        "progressive_bonus",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "ocarina",
        "saria_farewell",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "ocarina",
        "scene_gifts",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "ocarina",
        "scene_handoff",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "ocarina",
        "scrubs",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "ocarina_pickups",
        "saria_farewell",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "ocarina_pickups",
        "songs",
    ): "tests/test_writer_pairs_dump.py::test_event_song_and_both_pickup_effect_users_survive_in_one_native_table",
    (
        "ocarina_pickups",
        "tokens",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "ocarina_pickups",
        "world_pickups",
    ): "tests/test_writer_pairs_dump.py::test_event_song_and_both_pickup_effect_users_survive_in_one_native_table",
    (
        "progressive",
        "progressive_bonus",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "progressive",
        "receive_event",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "progressive",
        "scene_gifts",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "progressive",
        "scene_handoff",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "progressive_bonus",
        "scene_gifts",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "progressive_bonus",
        "scene_handoff",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "receive_event",
        "scene_gifts",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "receive_event",
        "scene_handoff",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "reward_bridge",
        "scene_handoff",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    ("rupees", "talon"): "tests/test_writer_pairs_dump.py::test_banc_writers_preserve_every_other_actors_native_edit",
    ("rupees", "tokens"): "tests/test_writer_pairs_dump.py::test_banc_writers_preserve_every_other_actors_native_edit",
    (
        "saria_farewell",
        "scene_gifts",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "saria_farewell",
        "scene_handoff",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "saria_farewell",
        "shops",
    ): "tests/test_writer_pairs_dump.py::test_banc_writers_preserve_every_other_actors_native_edit",
    (
        "saria_farewell",
        "songs",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "saria_farewell",
        "tokens",
    ): "tests/test_writer_pairs_dump.py::test_banc_writers_preserve_every_other_actors_native_edit",
    (
        "saria_farewell",
        "world_pickups",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "scene_gifts",
        "scene_handoff",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "scene_handoff",
        "start_items",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "scrub_hint",
        "scrubs",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "scrub_hint",
        "sheik_hint",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "scrub_hint",
        "static_hint",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "scrub_hint",
        "talon",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "scrub_hint",
        "trials",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "sheik_hint",
        "static_hint",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "sheik_hint",
        "talon",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "sheik_hint",
        "trials",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    ("shops", "tokens"): "tests/test_writer_pairs_dump.py::test_banc_writers_preserve_every_other_actors_native_edit",
    (
        "songs",
        "tokens",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "songs",
        "world_pickups",
    ): "tests/test_writer_pairs_dump.py::test_event_song_and_both_pickup_effect_users_survive_in_one_native_table",
    (
        "static_hint",
        "talon",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "static_hint",
        "trials",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    ("talon", "tokens"): "tests/test_writer_pairs_dump.py::test_banc_writers_preserve_every_other_actors_native_edit",
    (
        "talon",
        "trials",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "tokens",
        "world_pickups",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "custom_items",
        "master_sword_get",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "digging",
        "master_sword_get",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "event_models",
        "master_sword_get",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "floor_keys",
        "master_sword_get",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "getitem",
        "master_sword_get",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "jail_keys",
        "master_sword_get",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "large_get",
        "master_sword_get",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "master_sword_get",
        "ocarina_pickups",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "master_sword_get",
        "saria_farewell",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "master_sword_get",
        "songs",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "master_sword_get",
        "tokens",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "master_sword_get",
        "world_pickups",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "age",
        "trade",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "bags",
        "trade",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "big_poes",
        "trade",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "custom_items",
        "trade",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "dampe_refusal",
        "trade",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "darunia",
        "trade",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "digging",
        "trade",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "door",
        "trade",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "event_lines",
        "trade",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "event_models",
        "trade",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "fairy_prices",
        "trade",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "flags",
        "trade",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "floor_keys",
        "trade",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "gamedata",
        "trade",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "getitem",
        "trade",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "gifts",
        "trade",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "giver_hint",
        "trade",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "gossip_hint",
        "trade",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "jail_keys",
        "trade",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "keys",
        "trade",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "lacs_guard",
        "trade",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "master_sword",
        "trade",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "mido_schedule",
        "trade",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "ocarina",
        "trade",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "ocarina_pickups",
        "trade",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "progressive",
        "trade",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "progressive_bonus",
        "trade",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "receive_event",
        "trade",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "reward_bridge",
        "trade",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "saria_farewell",
        "trade",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "scene_gifts",
        "trade",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "scene_handoff",
        "trade",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "scrub_hint",
        "trade",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "scrubs",
        "trade",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "sheik_hint",
        "trade",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "songs",
        "trade",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "static_hint",
        "trade",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "talon",
        "trade",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    ("tokens", "trade"): "tests/test_writer_pairs_dump.py::test_banc_writers_preserve_every_other_actors_native_edit",
    (
        "trade",
        "trials",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "trade",
        "world_pickups",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "deku_tree_story",
        "trade",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "master_sword_get",
        "trade",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "progressive_carriers",
        "trade",
    ): "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
    (
        "progressive_models",
        "trade",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "richard",
        "trade",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "story_gates",
        "trade",
    ): "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    (
        "darunia",
        "zelda_courtyard",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "door",
        "zelda_courtyard",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "gifts",
        "zelda_courtyard",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "keys",
        "zelda_courtyard",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "master_sword",
        "zelda_courtyard",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "progressive",
        "zelda_courtyard",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "receive_event",
        "zelda_courtyard",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "saria_farewell",
        "zelda_courtyard",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "scene_gifts",
        "zelda_courtyard",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "scene_handoff",
        "zelda_courtyard",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "progressive_models",
        "zelda_courtyard",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "darunia",
        "first_pull",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "door",
        "first_pull",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "first_pull",
        "gifts",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "first_pull",
        "keys",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "first_pull",
        "lacs_guard",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "first_pull",
        "master_sword",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "first_pull",
        "progressive",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "first_pull",
        "receive_event",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "first_pull",
        "reward_bridge",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "first_pull",
        "scene_gifts",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "first_pull",
        "scene_handoff",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "first_pull",
        "progressive_models",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "first_pull",
        "trade",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
    (
        "first_pull",
        "zelda_courtyard",
    ): "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
}

PRODUCER_CALLS = {
    "pedestal_window.changes": 1,
    "fire_cells.changes": 1,
    "_goggles.longshot_vines.changes": 1,
    "age.changes": 1,
    "bags.changes": 1,
    "big_poes.changes": 1,
    "fishing.changes": 1,
    "gifts.seed_setup": 1,
    "merchant_prices.granny_changes": 1,
    "bombs.changes": 1,
    "custom_step": 1,
    "dampe_first_race.changes": 1,
    "dampe_safety.changes": 1,
    "darunia.changes": 1,
    "digging.changes": 1,
    "door.build": 1,
    "door.changes": 1,
    "drops.seed_setup": 1,
    "entrances.changes": 1,
    "equipment.changes": 1,
    "event_lines.changes": 1,
    "event_models.seed_changes": 1,
    "fairy_prices.changes": 1,
    "floor_keys.build": 1,
    "fortress.changes": 1,
    "freestanding.seed_setup": 1,
    "deku_tree_story.changes": 1,
    "gamedata.changes": 1,
    "getitem.ocarina_changes": 1,
    "gifts.game_data_transform": 2,
    "gifts.skull_kid_changes": 1,
    "hint_step": 1,
    "hookshot_hint_step": 1,
    "jail_keys.build": 1,
    "keys.changes": 1,
    "king_zora.changes": 1,
    "rolling_goron.changes": 1,
    "lacs_guard.changes": 1,
    "market_bridge.changes": 1,
    "master_sword.changes": 1,
    "master_sword_get.build": 1,
    "mido_schedule.build": 1,
    "mido_schedule.changes": 1,
    "ocarina.changes": 1,
    "ocarina_pickup.receipt_changes": 1,
    "pickup_builder.build": 2,
    "pickup_builder.large_get_changes": 1,
    "plan.make_plan": 1,
    "progressive.changes": 1,
    "progressive_pickup.changes": 1,
    "progressive_bonus.changes": 1,
    "progressive_carriers.build": 1,
    "progressive_models.changes": 1,
    "receive_event.changes": 1,
    "reward_bridge.build": 1,
    "reward_bridge.changes": 1,
    "rewards.changes": 1,
    "richard.build": 1,
    "richard.changes": 1,
    "richard_white_dog.changes": 1,
    "rupees.seed_setup": 1,
    "saria_farewell.changes": 1,
    "scene_gifts.changes": 1,
    "scene_handoff.build": 1,
    "scrubs.changes": 1,
    "scrubs.seed_setup": 1,
    "shops.patch_step": 1,
    "songs.build": 1,
    "start_items.changes": 1,
    "story_gates.changes": 1,
    "talon.changes": 1,
    "text.dampe_refusal_changes": 1,
    "text.giver_hint_changes": 1,
    "text.scrub_hint_changes": 1,
    "text.static_hint_changes": 1,
    "tokens.seed_delivery": 1,
    "trade.build": 1,
    "trials.changes": 1,
    "zelda_courtyard.build": 1,
    "first_pull.build": 1,
}

NON_WRITING_CALLS = (
    "custom_items.PACK.format",
    "custom_items.location_names",
    "event_lines.load",
    "event_lines.moved_lines",
    "event_props.load",
    "events.load",
    "freestanding.restrict_spec",
    "gamedata.load",
    "gamedata.load_always",
    "gamedata.select",
    "getitem.ocarina_get_model_possible",
    "getitem.ocarina_locations",
    "gifts.check_steps",
    "gifts.scan_gifts",
    "trade.actor_table",
    "ocarina_pickup.needed",
    "ocarina_pickup.pickups_for",
    "pickup_builder.items_for",
    "pickup_builder.location_pickups",
    "pickup_builder.token_donor",
    "pickup_builder.variants_for",
    "pickup_table.table",
    "plan.PatchError",
    "plan.link",
    "plan.remake_vanilla",
    "plan.restrict_event_openings",
    "progressive_pickup.placed",
    "scrubs.sale_prices",
    "songs.moved_songs",
    "songs.pickups_possible",
    "songs.placed_pickups",
    "songs.songs_can_move",
    "start_items.initial_values",
    "tokens.generated_donors",
    "tokens.link_sources",
    "trials.initial_values",
)


PRODUCER_WRITERS = {
    "pedestal_window.changes": ("pedestal_window",),
    "fire_cells.changes": ("fire_cells",),
    "_goggles.longshot_vines.changes": ("longshot_vines",),
    "age.changes": ("age",),
    "bags.changes": ("bags",),
    "big_poes.changes": ("big_poes",),
    "fishing.changes": ("fishing",),
    "gifts.seed_setup": ("gifts",),
    "merchant_prices.granny_changes": ("merchant_prices",),
    "bombs.changes": ("bombs",),
    "custom_step": ("custom_items",),
    "dampe_first_race.changes": ("dampe_first_race",),
    "dampe_safety.changes": ("dampe_safety",),
    "darunia.changes": ("darunia",),
    "digging.changes": ("digging",),
    "door.build": ("door",),
    "door.changes": ("door",),
    "drops.seed_setup": ("drops",),
    "entrances.changes": ("entrances",),
    "equipment.changes": ("equipment",),
    "event_lines.changes": ("event_lines",),
    "event_models.seed_changes": ("event_models",),
    "fairy_prices.changes": ("fairy_prices",),
    "floor_keys.build": ("floor_keys",),
    "fortress.changes": ("fortress",),
    "freestanding.seed_setup": ("freestanding",),
    "deku_tree_story.changes": ("deku_tree_story",),
    "gamedata.changes": ("gamedata",),
    "getitem.ocarina_changes": ("getitem",),
    "gifts.game_data_transform": ("flags",),
    "gifts.skull_kid_changes": ("skull_kid",),
    "hint_step": ("gossip_hint",),
    "hookshot_hint_step": ("sheik_hint",),
    "jail_keys.build": ("jail_keys",),
    "keys.changes": ("keys",),
    "king_zora.changes": ("king_zora",),
    "rolling_goron.changes": ("rolling_goron",),
    "lacs_guard.changes": ("lacs_guard",),
    "market_bridge.changes": ("market_bridge",),
    "master_sword.changes": ("master_sword",),
    "master_sword_get.build": ("master_sword_get",),
    "mido_schedule.build": ("mido_schedule",),
    "mido_schedule.changes": ("mido_schedule",),
    "ocarina.changes": ("ocarina",),
    "ocarina_pickup.receipt_changes": ("ocarina_receipt",),
    "pickup_builder.build": ("ocarina_pickups", "world_pickups"),
    "pickup_builder.large_get_changes": ("large_get",),
    "plan.make_plan": ("chests",),
    "progressive.changes": ("progressive",),
    "progressive_pickup.changes": ("progressive_pickup",),
    "progressive_bonus.changes": ("progressive_bonus",),
    "progressive_carriers.build": ("progressive_carriers",),
    "progressive_models.changes": ("progressive_models",),
    "receive_event.changes": ("receive_event",),
    "reward_bridge.build": ("reward_bridge",),
    "reward_bridge.changes": ("reward_bridge",),
    "rewards.changes": ("rewards",),
    "richard.build": ("richard",),
    "richard.changes": ("richard",),
    "richard_white_dog.changes": ("richard_white_dog",),
    "rupees.seed_setup": ("rupees",),
    "saria_farewell.changes": ("saria_farewell",),
    "scene_gifts.changes": ("scene_gifts",),
    "scene_handoff.build": ("scene_handoff",),
    "scrubs.changes": ("scrubs",),
    "scrubs.seed_setup": ("scrubs",),
    "shops.patch_step": ("shops",),
    "songs.build": ("songs",),
    "start_items.changes": ("start_items",),
    "story_gates.changes": ("story_gates",),
    "talon.changes": ("talon",),
    "text.dampe_refusal_changes": ("dampe_refusal",),
    "text.giver_hint_changes": ("giver_hint",),
    "text.scrub_hint_changes": ("scrub_hint",),
    "text.static_hint_changes": ("static_hint",),
    "tokens.seed_delivery": ("tokens",),
    "trade.build": ("trade",),
    "trials.changes": ("trials",),
    "zelda_courtyard.build": ("zelda_courtyard",),
    "first_pull.build": ("first_pull",),
}

EXTERNAL_WRITERS = ("gifts",)  # CLI/app supply gifts.seed_setup through extra_steps.

SINGLE_TARGETS = {
    "bombs": ("Pack/Actor/Item_Bomb.pack.zs",),
    "digging": ("Pack/Actor/Obj_Heart_Piece_Digging_Hole.pack.zs",),
    "king_zora": ("Event/EventFlow/Get_StoneOfWater.bfevfl.zs",),
    "richard": (
        "Logic/HrlMarket_Child_Dog_Prefab_7574.logic.module.ainb",
        "Logic/Market_Child_Prefab_f3a2.logic.module.ainb",
        "RSDB/Challenge.Product.111.rstbl.byml.zs",
    ),
    "story_gates": ("Event/EventFlow/DisplayShop.bfevfl.zs",),
    "master_sword_get": ("Pack/Actor/Item_Clawshot_MasterSword.pack.zs",),
    "progressive_carriers": ("Pack/Actor/Item_Clawshot_ProgressiveBombBag.pack.zs",),
    "progressive_models": ("Event/EventFlow/ClawshotProgressiveChestModel.bfevfl.zs",),
    "trade": (
        "Component/AIScheduleParam/Npc_Hylia_049_Adult.game__component__AIScheduleParam.bgyml",
        "Component/AIScheduleParam/Npc_Hylia_Malon_Child_Trade.game__component__AIScheduleParam.bgyml",
        "Event/EventFlow/ClawshotTradeChildMalon.bfevfl.zs",
        "Event/EventFlow/Dm_HrlCastle_0020.110.bfevfl.zs",
        "Event/EventFlow/Get_StoneOfFire.bfevfl.zs",
        "Event/EventFlow/LinkSleepInBed.bfevfl.zs",
        "Event/EventFlow/Npc_Hylia_012_Adult.bfevfl.zs",
        "Event/EventFlow/Npc_Hylia_017_Adult.bfevfl.zs",
        "Event/EventFlow/Npc_Hylia_045_Adult.bfevfl.zs",
        "Event/EventFlow/Npc_Hylia_049_Adult.bfevfl.zs",
        "Event/EventFlow/Npc_Hylia_Malon_Child_Trade.bfevfl.zs",
        "Event/EventFlow/Npc_Hylia_Soldier_003.bfevfl.zs",
        "Event/EventFlow/Npc_Hylia_Soldier_009_Child.bfevfl.zs",
        "Event/EventFlow/Npc_Kokiri_Fado_Adult.bfevfl.zs",
        "Event/EventFlow/Npc_Zora_KingZora_adult.bfevfl.zs",
        "Event/EventFlow/SubEvent_GetSwordBigGoron.bfevfl.zs",
        "Logic/LostWood_Adult_Prefab_b5e7.logic.module.ainb",
        "Pack/Actor/Npc_Hylia_Malon_Child_Trade.pack.zs",
        "UI/Layout2Archive/Common.Product.100.Nin_Ounce_NVN2.blarc.zs",
        "UI/Pouch/PouchTable/PouchTable.game__ui__PouchTable.bgyml",
    ),
    "zelda_courtyard": ("Event/EventFlow/Clawshot_ZeldaCourtyard.bfevfl.zs",),
    "first_pull": ("Event/EventFlow/Clawshot_FirstPull.bfevfl.zs",),
}

# Factories cannot return an RSTB transform (write._patch_path rejects it). The common
# writer derives its allocations from all composed outputs; audit this extra output
# explicitly rather than pretending it is a direct FileChanges producer.
DERIVED_FILES = {
    "pedestal_window": {
        "System/Resource/ResourceSizeTable.Product.111.Nin_Ounce_NVN2.rsizetable.zs": "write.write",
    },
    "progressive_carriers": {
        "System/Resource/ResourceSizeTable.Product.111.Nin_Ounce_NVN2.rsizetable.zs": "write.write",
    },
    "progressive_models": {
        "System/Resource/ResourceSizeTable.Product.111.Nin_Ounce_NVN2.rsizetable.zs": "write.write",
    },
    "fairy_prices": {
        "System/Resource/ResourceSizeTable.Product.111.Nin_Ounce_NVN2.rsizetable.zs": "write.write",
    },
    "digging": {
        "System/Resource/ResourceSizeTable.Product.111.Nin_Ounce_NVN2.rsizetable.zs": "write.write",
    },
    "richard": {
        "System/Resource/ResourceSizeTable.Product.111.Nin_Ounce_NVN2.rsizetable.zs": "write.write",
    },
    "story_gates": {
        "System/Resource/ResourceSizeTable.Product.111.Nin_Ounce_NVN2.rsizetable.zs": "write.write",
    },
    "master_sword_get": {
        "System/Resource/ResourceSizeTable.Product.111.Nin_Ounce_NVN2.rsizetable.zs": "write.write",
    },
    "trade": {
        "System/Resource/ResourceSizeTable.Product.111.Nin_Ounce_NVN2.rsizetable.zs": "write.write",
    },
    "zelda_courtyard": {
        "System/Resource/ResourceSizeTable.Product.111.Nin_Ounce_NVN2.rsizetable.zs": "write.write",
    },
    "first_pull": {
        "System/Resource/ResourceSizeTable.Product.111.Nin_Ounce_NVN2.rsizetable.zs": "write.write",
    },
    "fishing": {
        "System/Resource/ResourceSizeTable.Product.111.Nin_Ounce_NVN2.rsizetable.zs": "write.write",
    },
}

# Per-file witnesses supplement, never replace, the legacy per-pair audit above.
# Explicit peer lists prevent a new writer from inheriting an old witness silently.
# A sole direct writer has no peers; derived output names its actual finalizer.
FILE_COMPOSITION_TESTS = {
    ("fishing", "Event/EventFlow/MiniGame_Fishing.bfevfl.zs"): (
        ("gifts", "progressive_bonus"),
        ("tests/test_fishing_dump.py::test_native_first_prize_writers_preserve_gifts_and_bonus_guard",),
    ),
    ("fishing", "System/Resource/ResourceSizeTable.Product.111.Nin_Ounce_NVN2.rsizetable.zs"): (
        ("write.write",),
        ("tests/test_fishing_dump.py::test_native_common_writer_sizes_the_grown_flow_without_new_saved_flags",),
    ),
    ("market_bridge", "Banc/HyruleField/HyruleField_Child_Static.bcett.byml.zs"): (
        ("chests", "freestanding", "rupees", "tokens", "talon"),
        (_FIELD_WRITERS,),
    ),
    ("pedestal_window", "Event/EventFlow/GetPouchContent.bfevfl.zs"): (
        (
            "custom_items",
            "scene_gifts",
            "scene_handoff",
            "progressive_bonus",
            "keys",
            "progressive",
            "bags",
            "ocarina",
            "trade",
        ),
        ("tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",),
    ),
    ("pedestal_window", "Event/EventFlow/Dm_SageRoom_0005.bfevfl.zs"): (
        ("rewards", "event_models"),
        ("tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",),
    ),
    ("pedestal_window", "Mals/<language>.Product.110.sarc.zs"): (
        (
            "gifts",
            "custom_items",
            "dampe_refusal",
            "talon",
            "big_poes",
            "merchant_prices",
            "scrub_hint",
            "static_hint",
            "giver_hint",
            "event_lines",
            "gossip_hint",
            "sheik_hint",
            "trials",
            "keys",
            "digging",
            "story_gates",
            "progressive_carriers",
            "trade",
        ),
        ("tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",),
    ),
    ("pedestal_window", "System/Resource/ResourceSizeTable.Product.111.Nin_Ounce_NVN2.rsizetable.zs"): (
        ("write.write",),
        (
            "tests/test_pedestal_window.py::test_common_writer_preserves_pedestal_messages_and_every_existing_allocation",
        ),
    ),
    ("progressive_carriers", "Mals/<language>.Product.110.sarc.zs"): (
        (
            "gifts",
            "custom_items",
            "dampe_refusal",
            "talon",
            "big_poes",
            "merchant_prices",
            "scrub_hint",
            "static_hint",
            "giver_hint",
            "event_lines",
            "gossip_hint",
            "sheik_hint",
            "trials",
            "keys",
            "digging",
            "story_gates",
            "trade",
            "pedestal_window",
        ),
        ("tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",),
    ),
    ("progressive_carriers", "RSDB/ActorInfo.Product.111.rstbl.byml.zs"): (
        (
            "tokens",
            "custom_items",
            "jail_keys",
            "floor_keys",
            "event_models",
            "saria_farewell",
            "getitem",
            "songs",
            "ocarina_pickups",
            "world_pickups",
            "digging",
            "master_sword_get",
            "trade",
        ),
        ("tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",),
    ),
    ("progressive_carriers", "RSDB/GameActorInfo.Product.111.rstbl.byml.zs"): (
        (
            "tokens",
            "custom_items",
            "floor_keys",
            "event_models",
            "saria_farewell",
            "songs",
            "ocarina_pickups",
            "world_pickups",
            "digging",
            "master_sword_get",
            "trade",
        ),
        ("tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",),
    ),
    ("progressive_carriers", "RSDB/PouchActorInfo.Product.111.rstbl.byml.zs"): (
        (
            "large_get",
            "tokens",
            "custom_items",
            "jail_keys",
            "floor_keys",
            "songs",
            "ocarina_pickups",
            "world_pickups",
            "master_sword_get",
        ),
        ("tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",),
    ),
    ("progressive_models", "RSDB/EventSetting.Product.111.rstbl.byml.zs"): (
        ("receive_event", "scene_handoff", "keys", "progressive", "trade", "zelda_courtyard", "first_pull"),
        ("tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",),
    ),
    ("progressive_models", "RSDB/GameAnalyzedEventInfo.Product.111.rstbl.byml.zs"): (
        (
            "gifts",
            "receive_event",
            "rolling_goron",
            "scene_gifts",
            "scene_handoff",
            "keys",
            "progressive",
            "trade",
            "zelda_courtyard",
            "first_pull",
        ),
        ("tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",),
    ),
    ("progressive_models", "Event/EventFlow/Dm_SY_TreasureboxSmall.bfevfl.zs"): (
        ("keys", "progressive"),
        ("tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",),
    ),
    ("progressive_models", "Event/EventFlow/Dm_SY_Treasurebox.bfevfl.zs"): (
        ("keys", "progressive"),
        ("tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",),
    ),
    ("progressive_models", "Event/EventFlow/NaviChat.bfevfl.zs"): (
        ("keys", "progressive"),
        ("tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",),
    ),
    ("progressive_models", "Event/EventFlow/MiniGame_SequentialChoiceTreasure.bfevfl.zs"): (
        ("progressive",),
        (
            "tests/test_tcg_progressives_dump.py::test_native_optional_model_pass_preserves_the_same_minigame_source_and_receipt",
        ),
    ),
    ("progressive_carriers", "Pack/Actor/Item_Clawshot_ProgressiveBombBag.pack.zs"): (
        (),
        ("tests/test_progressive_carriers.py::test_common_writer_preserves_carrier_and_selected_model_allocations",),
    ),
    ("progressive_models", "Event/EventFlow/ClawshotProgressiveChestModel.bfevfl.zs"): (
        (),
        ("tests/test_progressive_carriers.py::test_common_writer_preserves_carrier_and_selected_model_allocations",),
    ),
    ("progressive_carriers", "System/Resource/ResourceSizeTable.Product.111.Nin_Ounce_NVN2.rsizetable.zs"): (
        ("write.write",),
        ("tests/test_progressive_carriers.py::test_common_writer_preserves_carrier_and_selected_model_allocations",),
    ),
    ("progressive_models", "System/Resource/ResourceSizeTable.Product.111.Nin_Ounce_NVN2.rsizetable.zs"): (
        ("write.write",),
        ("tests/test_progressive_carriers.py::test_common_writer_preserves_carrier_and_selected_model_allocations",),
    ),
    ("fairy_prices", "Event/EventFlow/Dm_FairyFountain_Courage.bfevfl.zs"): (
        ("gifts",),
        ("tests/test_writer_pairs_dump.py::test_public_fee_fairy_text_and_courage_wrapper_edits_survive_in_one_seed",),
    ),
    ("fairy_prices", "Event/EventFlow/Dm_FairyFountain_Din.bfevfl.zs"): (
        ("gifts",),
        ("tests/test_writer_pairs_dump.py::test_public_fee_fairy_text_and_courage_wrapper_edits_survive_in_one_seed",),
    ),
    ("fairy_prices", "Event/EventFlow/Dm_FairyFountain_Frore.bfevfl.zs"): (
        ("gifts",),
        ("tests/test_writer_pairs_dump.py::test_public_fee_fairy_text_and_courage_wrapper_edits_survive_in_one_seed",),
    ),
    ("fairy_prices", "Event/EventFlow/Dm_FairyFountain_Nayru.bfevfl.zs"): (
        ("gifts",),
        ("tests/test_writer_pairs_dump.py::test_public_fee_fairy_text_and_courage_wrapper_edits_survive_in_one_seed",),
    ),
    ("fairy_prices", "Event/EventFlow/Dm_FairyFountain_Power.bfevfl.zs"): (
        ("gifts",),
        ("tests/test_writer_pairs_dump.py::test_public_fee_fairy_text_and_courage_wrapper_edits_survive_in_one_seed",),
    ),
    ("fairy_prices", "Event/EventFlow/Dm_FairyFountain_Wisdom.bfevfl.zs"): (
        ("gifts",),
        ("tests/test_writer_pairs_dump.py::test_public_fee_fairy_text_and_courage_wrapper_edits_survive_in_one_seed",),
    ),
    ("fairy_prices", "GameData/GameDataList.Product.110.byml.zs"): (
        (
            "gamedata",
            "gifts",
            "flags",
            "age",
            "door",
            "reward_bridge",
            "mido_schedule",
            "lacs_guard",
            "richard",
            "trade",
            "fire_cells",
        ),
        (
            "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
            "tests/test_fairy_prices_dump.py::test_dump_fees_and_all_message_writers_preserve_localized_price_controls",
        ),
    ),
    ("fairy_prices", "System/Resource/ResourceSizeTable.Product.111.Nin_Ounce_NVN2.rsizetable.zs"): (
        ("write.write",),
        (
            "tests/test_fairy_prices_composition.py::"
            "test_common_writer_preserves_fee_outputs_prior_message_edits_and_allocations",
        ),
    ),
    ("digging", "Event/EventFlow/Npc_Hylia_Dampe_001.110.bfevfl.zs"): (
        ("gifts",),
        (
            "tests/test_digging_composition.py::test_digging_and_gifts_keep_award_guard_and_routes",
            "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
        ),
    ),
    ("digging", "Pack/Actor/Obj_Heart_Piece_Digging_Hole.pack.zs"): (
        (),
        (
            "tests/test_digging.py::test_only_private_carrier_references_change_and_native_rise_and_model_pose_libraries_survive",
        ),
    ),
    ("digging", "Mals/<language>.Product.110.sarc.zs"): (
        (
            "gifts",
            "custom_items",
            "dampe_refusal",
            "talon",
            "big_poes",
            "merchant_prices",
            "scrub_hint",
            "static_hint",
            "giver_hint",
            "event_lines",
            "gossip_hint",
            "sheik_hint",
            "trials",
            "keys",
            "story_gates",
            "progressive_carriers",
            "trade",
            "pedestal_window",
        ),
        (
            "tests/test_digging_text_composition.py::test_digging_text_composes_with_every_message_writer_in_every_language",
            "tests/test_digging_text_composition.py::test_digging_directions_keep_dungeon_qualified_hints",
            "tests/test_digging_text_composition_dump.py::test_digging_and_all_text_writers_preserve_edits_in_every_language",
            "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
        ),
    ),
    ("digging", "RSDB/ActorInfo.Product.111.rstbl.byml.zs"): (
        (
            "tokens",
            "custom_items",
            "jail_keys",
            "floor_keys",
            "event_models",
            "saria_farewell",
            "getitem",
            "songs",
            "ocarina_pickups",
            "world_pickups",
            "master_sword_get",
            "progressive_carriers",
            "trade",
        ),
        (
            "tests/test_digging_composition.py::test_digging_table_and_effect_writers_keep_both_edits",
            "tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",
        ),
    ),
    ("digging", "RSDB/GameActorInfo.Product.111.rstbl.byml.zs"): (
        (
            "tokens",
            "custom_items",
            "floor_keys",
            "event_models",
            "saria_farewell",
            "songs",
            "ocarina_pickups",
            "world_pickups",
            "master_sword_get",
            "progressive_carriers",
            "trade",
        ),
        ("tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",),
    ),
    ("digging", "ELink2/elink2.Product.110.belnk.zs"): (
        ("event_models", "songs", "ocarina_pickups", "world_pickups"),
        (
            "tests/test_digging_composition.py::test_digging_table_and_effect_writers_keep_both_edits",
            "tests/test_writer_pairs_dump.py::test_event_song_and_both_pickup_effect_users_survive_in_one_native_table",
        ),
    ),
    ("digging", "System/Resource/ResourceSizeTable.Product.111.Nin_Ounce_NVN2.rsizetable.zs"): (
        ("write.write",),
        ("tests/test_digging_composition.py::test_common_writer_keeps_digging_and_prior_allocations",),
    ),
    ("richard", "GameData/GameDataList.Product.110.byml.zs"): (
        (
            "gamedata",
            "gifts",
            "flags",
            "age",
            "door",
            "reward_bridge",
            "mido_schedule",
            "fairy_prices",
            "lacs_guard",
            "trade",
            "fire_cells",
        ),
        ("tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",),
    ),
    ("richard", "Logic/HrlMarket_Child_Dog_Prefab_7574.logic.module.ainb"): (
        (),
        ("tests/test_story_gates_dump.py::test_native_story_gate_changes_write_and_keep_contracts",),
    ),
    ("richard", "Logic/Market_Child_Prefab_f3a2.logic.module.ainb"): (
        (),
        ("tests/test_story_gates_dump.py::test_native_story_gate_changes_write_and_keep_contracts",),
    ),
    ("richard", "RSDB/Challenge.Product.111.rstbl.byml.zs"): (
        (),
        ("tests/test_story_gates_dump.py::test_native_story_gate_changes_write_and_keep_contracts",),
    ),
    ("richard", "System/Resource/ResourceSizeTable.Product.111.Nin_Ounce_NVN2.rsizetable.zs"): (
        ("write.write",),
        ("tests/test_story_gates_dump.py::test_native_story_gate_changes_write_and_keep_contracts",),
    ),
    ("story_gates", "Event/EventFlow/DisplayShop.bfevfl.zs"): (
        (),
        ("tests/test_story_gates_dump.py::test_native_bomb_stock_preserves_selection_and_cleanup",),
    ),
    ("story_gates", "Event/EventFlow/MiniGame_BombchuBowling.bfevfl.zs"): (
        ("gifts",),
        ("tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",),
    ),
    ("story_gates", "Mals/<language>.Product.110.sarc.zs"): (
        (
            "gifts",
            "custom_items",
            "dampe_refusal",
            "talon",
            "big_poes",
            "merchant_prices",
            "scrub_hint",
            "static_hint",
            "giver_hint",
            "event_lines",
            "gossip_hint",
            "sheik_hint",
            "trials",
            "keys",
            "digging",
            "progressive_carriers",
            "trade",
            "pedestal_window",
        ),
        ("tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",),
    ),
    ("story_gates", "Pack/Actor/Npc_Hylia_018_Shop_Adult.pack.zs"): (
        ("shops",),
        ("tests/test_writer_pairs_dump.py::test_bazaar_stock_release_preserves_shuffled_goods_in_both_native_packs",),
    ),
    ("story_gates", "Pack/Actor/Npc_Hylia_018_Shop_Child.pack.zs"): (
        ("shops",),
        ("tests/test_writer_pairs_dump.py::test_bazaar_stock_release_preserves_shuffled_goods_in_both_native_packs",),
    ),
    ("story_gates", "System/Resource/ResourceSizeTable.Product.111.Nin_Ounce_NVN2.rsizetable.zs"): (
        ("write.write",),
        ("tests/test_story_gates_dump.py::test_native_story_gate_changes_write_and_keep_contracts",),
    ),
    ("master_sword_get", "Pack/Actor/Item_Clawshot_MasterSword.pack.zs"): (
        (),
        (
            "tests/test_master_sword_get_dump.py::test_native_display_wrapper_writes_without_changing_real_equipment_or_pedestal",
        ),
    ),
    ("master_sword_get", "RSDB/ActorInfo.Product.111.rstbl.byml.zs"): (
        (
            "tokens",
            "custom_items",
            "jail_keys",
            "floor_keys",
            "event_models",
            "saria_farewell",
            "getitem",
            "songs",
            "ocarina_pickups",
            "world_pickups",
            "digging",
            "progressive_carriers",
            "trade",
        ),
        ("tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",),
    ),
    ("master_sword_get", "RSDB/GameActorInfo.Product.111.rstbl.byml.zs"): (
        (
            "tokens",
            "custom_items",
            "floor_keys",
            "event_models",
            "saria_farewell",
            "songs",
            "ocarina_pickups",
            "world_pickups",
            "digging",
            "progressive_carriers",
            "trade",
        ),
        ("tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",),
    ),
    ("master_sword_get", "RSDB/PouchActorInfo.Product.111.rstbl.byml.zs"): (
        (
            "large_get",
            "tokens",
            "custom_items",
            "jail_keys",
            "floor_keys",
            "songs",
            "ocarina_pickups",
            "world_pickups",
            "progressive_carriers",
        ),
        ("tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",),
    ),
    ("master_sword_get", "System/Resource/ResourceSizeTable.Product.111.Nin_Ounce_NVN2.rsizetable.zs"): (
        ("write.write",),
        (
            "tests/test_master_sword_get_dump.py::test_native_display_wrapper_writes_without_changing_real_equipment_or_pedestal",
        ),
    ),
    ("trade", "Banc/HyruleCastle/HyruleCastle_Static.bcett.byml.zs"): (
        ("tokens",),
        ("tests/test_writer_pairs_dump.py::test_banc_writers_preserve_every_other_actors_native_edit",),
    ),
    ("trade", "Banc/LostWood/LostWood_Adult_Static.bcett.byml.zs"): (
        ("tokens",),
        ("tests/test_writer_pairs_dump.py::test_banc_writers_preserve_every_other_actors_native_edit",),
    ),
    ("trade", "Event/EventFlow/Dm_DeathMtTrail_0050.bfevfl.zs"): (
        ("gifts", "event_models"),
        (
            "tests/test_trade_dump.py::test_trade_source_flows_are_not_also_compiled_by_the_external_gift_writer",
            "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
        ),
    ),
    ("trade", "Event/EventFlow/Dm_HrlCastle_0050.bfevfl.zs"): (
        ("gifts", "event_models"),
        (
            "tests/test_trade_dump.py::test_trade_source_flows_are_not_also_compiled_by_the_external_gift_writer",
            "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
        ),
    ),
    ("trade", "Event/EventFlow/Dm_SY_BancChange_EscapeDungeon.bfevfl.zs"): (
        ("gamedata", "lacs_guard", "deku_tree_story"),
        ("tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",),
    ),
    ("trade", "Event/EventFlow/Dm_SY_GetInEvent.bfevfl.zs"): (
        ("gifts", "scrubs", "event_models", "bags", "ocarina"),
        ("tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",),
    ),
    ("trade", "Event/EventFlow/DoorOfTime.bfevfl.zs"): (
        ("door", "master_sword", "scene_handoff", "darunia", "zelda_courtyard", "first_pull"),
        ("tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",),
    ),
    ("trade", "Event/EventFlow/GetPouchContent.bfevfl.zs"): (
        (
            "custom_items",
            "scene_gifts",
            "scene_handoff",
            "progressive_bonus",
            "keys",
            "progressive",
            "bags",
            "ocarina",
            "pedestal_window",
        ),
        ("tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",),
    ),
    ("trade", "Event/EventFlow/Goto_HyruleCastle.bfevfl.zs"): (
        ("gifts", "door", "saria_farewell", "scene_handoff", "zelda_courtyard"),
        (
            "tests/test_trade_dump.py::test_trade_source_flows_are_not_also_compiled_by_the_external_gift_writer",
            "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
        ),
    ),
    ("trade", "Event/EventFlow/Npc_Goron_Biggoron_Adult.bfevfl.zs"): (
        ("gifts", "event_models"),
        (
            "tests/test_trade_dump.py::test_trade_source_flows_are_not_also_compiled_by_the_external_gift_writer",
            "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
        ),
    ),
    ("trade", "GameData/GameDataList.Product.110.byml.zs"): (
        (
            "gamedata",
            "gifts",
            "flags",
            "age",
            "door",
            "reward_bridge",
            "mido_schedule",
            "fairy_prices",
            "lacs_guard",
            "richard",
            "fire_cells",
        ),
        ("tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",),
    ),
    ("trade", "Mals/<language>.Product.110.sarc.zs"): (
        (
            "gifts",
            "custom_items",
            "dampe_refusal",
            "talon",
            "big_poes",
            "merchant_prices",
            "scrub_hint",
            "static_hint",
            "giver_hint",
            "event_lines",
            "gossip_hint",
            "sheik_hint",
            "trials",
            "keys",
            "digging",
            "story_gates",
            "progressive_carriers",
            "pedestal_window",
        ),
        ("tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",),
    ),
    ("trade", "RSDB/ActorInfo.Product.111.rstbl.byml.zs"): (
        (
            "tokens",
            "custom_items",
            "jail_keys",
            "floor_keys",
            "event_models",
            "saria_farewell",
            "getitem",
            "songs",
            "ocarina_pickups",
            "world_pickups",
            "digging",
            "master_sword_get",
            "progressive_carriers",
        ),
        ("tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",),
    ),
    ("trade", "RSDB/GameActorInfo.Product.111.rstbl.byml.zs"): (
        (
            "tokens",
            "custom_items",
            "floor_keys",
            "event_models",
            "saria_farewell",
            "songs",
            "ocarina_pickups",
            "world_pickups",
            "digging",
            "master_sword_get",
            "progressive_carriers",
        ),
        ("tests/test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows",),
    ),
    ("trade", "RSDB/EventSetting.Product.111.rstbl.byml.zs"): (
        (
            "receive_event",
            "scene_handoff",
            "keys",
            "progressive",
            "progressive_models",
            "zelda_courtyard",
            "first_pull",
        ),
        ("tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",),
    ),
    ("trade", "RSDB/GameAnalyzedEventInfo.Product.111.rstbl.byml.zs"): (
        (
            "gifts",
            "receive_event",
            "rolling_goron",
            "scene_gifts",
            "scene_handoff",
            "keys",
            "progressive",
            "progressive_models",
            "zelda_courtyard",
            "first_pull",
        ),
        ("tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",),
    ),
    ("trade", "Component/AIScheduleParam/Npc_Hylia_049_Adult.game__component__AIScheduleParam.bgyml"): (
        (),
        ("tests/test_trade_dump.py::test_child_adult_composition_writes_a_self_contained_private_folder",),
    ),
    ("trade", "Component/AIScheduleParam/Npc_Hylia_Malon_Child_Trade.game__component__AIScheduleParam.bgyml"): (
        (),
        (
            "tests/test_trade_dump.py::test_new_helpers_have_real_call_targets_and_no_undeclared_or_dead_entry_dependencies",
        ),
    ),
    ("trade", "Event/EventFlow/ClawshotTradeChildMalon.bfevfl.zs"): (
        (),
        (
            "tests/test_trade_dump.py::test_new_helpers_have_real_call_targets_and_no_undeclared_or_dead_entry_dependencies",
        ),
    ),
    ("trade", "Event/EventFlow/Dm_HrlCastle_0020.110.bfevfl.zs"): (
        (),
        ("tests/test_trade_dump.py::test_child_adult_composition_writes_a_self_contained_private_folder",),
    ),
    ("trade", "Event/EventFlow/Get_StoneOfFire.bfevfl.zs"): (
        (),
        ("tests/test_trade_dump.py::test_child_adult_composition_writes_a_self_contained_private_folder",),
    ),
    ("trade", "Event/EventFlow/LinkSleepInBed.bfevfl.zs"): (
        (),
        (
            "tests/test_trade_no_spoil_dump.py::test_native_sleep_cannot_remove_stock_or_show_spoilage_even_if_dream_flag_is_true",
        ),
    ),
    ("trade", "Event/EventFlow/Npc_Hylia_012_Adult.bfevfl.zs"): (
        (),
        (
            "tests/test_trade_handins_dump.py::test_every_native_grant_and_take_is_guarded_without_rewriting_native_presentation",
        ),
    ),
    ("trade", "Event/EventFlow/Npc_Hylia_017_Adult.bfevfl.zs"): (
        (),
        (
            "tests/test_trade_handins_dump.py::test_every_native_grant_and_take_is_guarded_without_rewriting_native_presentation",
        ),
    ),
    ("trade", "Event/EventFlow/Npc_Hylia_045_Adult.bfevfl.zs"): (
        (),
        (
            "tests/test_trade_handins_dump.py::test_every_native_grant_and_take_is_guarded_without_rewriting_native_presentation",
        ),
    ),
    ("trade", "Event/EventFlow/Npc_Hylia_049_Adult.bfevfl.zs"): (
        (),
        (
            "tests/test_trade_handins_dump.py::test_every_native_grant_and_take_is_guarded_without_rewriting_native_presentation",
        ),
    ),
    ("trade", "Event/EventFlow/Npc_Hylia_053_Adult.bfevfl.zs"): (
        ("gifts",),
        (
            "tests/test_trade_handins_dump.py::test_every_native_grant_and_take_is_guarded_without_rewriting_native_presentation",
            "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
        ),
    ),
    ("trade", "Event/EventFlow/Npc_Hylia_Malon_Child_Trade.bfevfl.zs"): (
        (),
        (
            "tests/test_trade_dump.py::test_new_helpers_have_real_call_targets_and_no_undeclared_or_dead_entry_dependencies",
        ),
    ),
    ("trade", "Event/EventFlow/Npc_Hylia_Soldier_003.bfevfl.zs"): (
        (),
        ("tests/test_trade_dump.py::test_child_adult_composition_writes_a_self_contained_private_folder",),
    ),
    ("trade", "Event/EventFlow/Npc_Hylia_Soldier_009_Child.bfevfl.zs"): (
        (),
        ("tests/test_trade_dump.py::test_child_adult_composition_writes_a_self_contained_private_folder",),
    ),
    ("trade", "Event/EventFlow/Npc_Kokiri_Fado_Adult.bfevfl.zs"): (
        (),
        (
            "tests/test_trade_handins_dump.py::test_every_native_grant_and_take_is_guarded_without_rewriting_native_presentation",
        ),
    ),
    ("trade", "Event/EventFlow/Npc_Zora_KingZora_adult.bfevfl.zs"): (
        (),
        (
            "tests/test_trade_handins_dump.py::test_every_native_grant_and_take_is_guarded_without_rewriting_native_presentation",
        ),
    ),
    ("trade", "Event/EventFlow/SubEvent_GetSwordBigGoron.bfevfl.zs"): (
        (),
        (
            "tests/test_trade_no_spoil_dump.py::test_native_hatch_and_race_paths_remain_but_delivery_starts_and_trade_loss_are_unreachable",
        ),
    ),
    ("trade", "Logic/LostWood_Adult_Prefab_b5e7.logic.module.ainb"): (
        (),
        ("tests/test_trade_presence_dump.py::test_creation_constants_change_only_two_npcs_and_the_colocated_hostile",),
    ),
    ("trade", "Pack/Actor/Npc_Hylia_Malon_Child_Trade.pack.zs"): (
        (),
        ("tests/test_trade_dump.py::test_castle_source_does_not_rebind_ranch_or_native_hatch_conversations",),
    ),
    ("trade", "UI/Layout2Archive/Common.Product.100.Nin_Ounce_NVN2.blarc.zs"): (
        (),
        ("tests/test_trade_dump.py::test_child_adult_composition_writes_a_self_contained_private_folder",),
    ),
    ("trade", "UI/Pouch/PouchTable/PouchTable.game__ui__PouchTable.bgyml"): (
        (),
        ("tests/test_trade_dump.py::test_child_adult_composition_writes_a_self_contained_private_folder",),
    ),
    ("trade", "System/Resource/ResourceSizeTable.Product.111.Nin_Ounce_NVN2.rsizetable.zs"): (
        ("write.write",),
        ("tests/test_trade_dump.py::test_child_adult_composition_writes_a_self_contained_private_folder",),
    ),
    ("richard_white_dog", "Event/EventFlow/SubEvent_FindRichard.bfevfl.zs"): (
        ("gifts",),
        (
            "tests/test_richard_white_dog.py::test_shuffled_reward_and_original_return_paths_survive",
            "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",
        ),
    ),
    ("zelda_courtyard", "Event/EventFlow/Goto_HyruleCastle.bfevfl.zs"): (
        ("gifts", "door", "saria_farewell", "scene_handoff", "trade"),
        ("tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",),
    ),
    ("zelda_courtyard", "Event/EventFlow/DoorOfTime.bfevfl.zs"): (
        ("door", "master_sword", "scene_handoff", "darunia", "trade", "first_pull"),
        ("tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",),
    ),
    ("zelda_courtyard", "RSDB/EventSetting.Product.111.rstbl.byml.zs"): (
        ("receive_event", "scene_handoff", "keys", "progressive", "progressive_models", "trade", "first_pull"),
        ("tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",),
    ),
    ("zelda_courtyard", "RSDB/GameAnalyzedEventInfo.Product.111.rstbl.byml.zs"): (
        (
            "gifts",
            "receive_event",
            "rolling_goron",
            "scene_gifts",
            "scene_handoff",
            "keys",
            "progressive",
            "progressive_models",
            "trade",
            "first_pull",
        ),
        ("tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",),
    ),
    ("zelda_courtyard", "Event/EventFlow/Clawshot_ZeldaCourtyard.bfevfl.zs"): (
        (),
        ("tests/test_zelda_courtyard_dump.py::test_new_helper_and_changed_callers_have_no_new_registration_gaps",),
    ),
    ("zelda_courtyard", "System/Resource/ResourceSizeTable.Product.111.Nin_Ounce_NVN2.rsizetable.zs"): (
        ("write.write",),
        ("tests/test_zelda_courtyard_policy.py::test_common_writer_sizes_helper_and_preserves_prior_allocations",),
    ),
    ("first_pull", "Event/EventFlow/AllSage.bfevfl.zs"): (
        ("reward_bridge", "master_sword", "scene_handoff", "lacs_guard"),
        ("tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",),
    ),
    ("first_pull", "Event/EventFlow/DoorOfTime.bfevfl.zs"): (
        ("door", "master_sword", "scene_handoff", "darunia", "trade", "zelda_courtyard"),
        ("tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",),
    ),
    ("first_pull", "RSDB/EventSetting.Product.111.rstbl.byml.zs"): (
        ("receive_event", "scene_handoff", "keys", "progressive", "progressive_models", "trade", "zelda_courtyard"),
        ("tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",),
    ),
    ("first_pull", "RSDB/GameAnalyzedEventInfo.Product.111.rstbl.byml.zs"): (
        (
            "gifts",
            "receive_event",
            "rolling_goron",
            "scene_gifts",
            "scene_handoff",
            "keys",
            "progressive",
            "progressive_models",
            "trade",
            "zelda_courtyard",
        ),
        ("tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units",),
    ),
    ("first_pull", "Event/EventFlow/Clawshot_FirstPull.bfevfl.zs"): (
        (),
        ("tests/test_first_pull.py::test_common_writer_keeps_short_pull_helper_registrations_and_allocations",),
    ),
    ("first_pull", "System/Resource/ResourceSizeTable.Product.111.Nin_Ounce_NVN2.rsizetable.zs"): (
        ("write.write",),
        ("tests/test_first_pull.py::test_common_writer_keeps_short_pull_helper_registrations_and_allocations",),
    ),
}

CALLER_PRODUCERS = {
    "src/clawshot/__main__.py": {"gifts.seed_setup": 1},
    "src/clawshot/app/jobs.py": {"gifts.seed_setup": 1},
}

EXTERNAL_FACTORY_WRITERS = {"gifts.seed_setup": ("gifts",)}

# These explicit pairs run in the trade-enabled native flow recipe, not the two
# vanilla-source recipes. A new peer cannot inherit this list automatically.
TRADE_FLOW_PAIRS = (
    ("rolling_goron", "trade"),
    ("pedestal_window", "trade"),
    ("age", "trade"),
    ("bags", "trade"),
    ("custom_items", "trade"),
    ("darunia", "trade"),
    ("deku_tree_story", "trade"),
    ("door", "trade"),
    ("event_models", "trade"),
    ("fairy_prices", "trade"),
    ("fire_cells", "trade"),
    ("flags", "trade"),
    ("gamedata", "trade"),
    ("gifts", "trade"),
    ("keys", "trade"),
    ("lacs_guard", "trade"),
    ("master_sword", "trade"),
    ("mido_schedule", "trade"),
    ("ocarina", "trade"),
    ("progressive", "trade"),
    ("progressive_bonus", "trade"),
    ("progressive_models", "trade"),
    ("receive_event", "trade"),
    ("reward_bridge", "trade"),
    ("richard", "trade"),
    ("saria_farewell", "trade"),
    ("scene_gifts", "trade"),
    ("scene_handoff", "trade"),
    ("scrubs", "trade"),
    ("first_pull", "trade"),
)


# Every excluded branch witness is required by the other native recipe, never waived globally.
FLOW_PROFILE_OTHER_WITNESSES = {
    "heart-scenes": (
        ("first_pull", "scene_gifts"),
        ("rolling_goron", "scene_gifts"),
        ("gifts", "ocarina"),
        ("ocarina", "saria_farewell"),
        ("event_models", "ocarina"),
        ("receive_event", "scene_gifts"),
        ("progressive_models", "scene_gifts"),
        ("scene_gifts", "zelda_courtyard"),
        *TRADE_FLOW_PAIRS,
    ),
    "fairy-receipts": (
        ("custom_items", "scene_gifts"),
        ("progressive_bonus", "scene_gifts"),
        ("bags", "scene_gifts"),
        ("saria_farewell", "scene_gifts"),
        ("event_models", "saria_farewell"),
        *TRADE_FLOW_PAIRS,
        ("pedestal_window", "scene_gifts"),
    ),
    "trade": (
        ("first_pull", "zelda_courtyard"),
        ("rolling_goron", "zelda_courtyard"),
        # Trade owns Malon's Egg and this profile leaves Saria vanilla. Heart-scenes exercises the
        # pair on Dm_Kokiri_0155; fairy-receipts still requires it on Goto_HyruleCastle.
        ("gifts", "saria_farewell"),
        ("custom_items", "scene_gifts"),
        ("progressive_bonus", "scene_gifts"),
        ("bags", "scene_gifts"),
        ("saria_farewell", "scene_gifts"),
        ("event_models", "saria_farewell"),
        ("darunia", "zelda_courtyard"),
        ("door", "zelda_courtyard"),
        ("gifts", "zelda_courtyard"),
        ("keys", "zelda_courtyard"),
        ("master_sword", "zelda_courtyard"),
        ("progressive", "zelda_courtyard"),
        ("progressive_models", "zelda_courtyard"),
        ("receive_event", "zelda_courtyard"),
        ("saria_farewell", "zelda_courtyard"),
        ("scene_gifts", "zelda_courtyard"),
        ("scene_handoff", "zelda_courtyard"),
        ("pedestal_window", "scene_gifts"),
    ),
}

# Fire-cell repair: exact direct files and shared GameData peers, not generic AINB coverage.
SINGLE_TARGETS["fire_cells"] = (
    "Logic/FireTemple_Level_Room_02_Prefab_3004.logic.module.ainb",
    "Logic/FireTemple_Level_Room_20_Prefab_7421.logic.module.ainb",
    "Logic/FireTemple_Level_Room_22_Prefab_e0c9.logic.module.ainb",
    "Logic/FireTemple_Level_Room_23_Prefab_efdf.logic.module.ainb",
    "Logic/FireTemple_Level_Room_10_Prefab_b3bc.logic.module.ainb",
    "Logic/FireTemple_Level_Room_04_Prefab_d826.logic.module.ainb",
    "Logic/FireTemple_Level_Room_05_Prefab_5b8f.logic.module.ainb",
    "Logic/FireTemple_Level_Room_11_Prefab_c20f.logic.module.ainb",
    "Logic/FireTemple_Level_Room_17_Prefab_a4ce.logic.module.ainb",
)
_FIRE_DATA_PEERS = (
    "gamedata",
    "gifts",
    "flags",
    "age",
    "door",
    "reward_bridge",
    "mido_schedule",
    "fairy_prices",
    "lacs_guard",
    "richard",
    "trade",
)
_FIRE_DATA_WITNESS = (
    "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units"
)
for _peer in _FIRE_DATA_PEERS:
    COMPOSITION_TESTS[tuple(sorted(("fire_cells", _peer)))] = _FIRE_DATA_WITNESS
DERIVED_FILES["fire_cells"] = {
    "System/Resource/ResourceSizeTable.Product.111.Nin_Ounce_NVN2.rsizetable.zs": "write.write",
}
FILE_COMPOSITION_TESTS["fire_cells", "GameData/GameDataList.Product.110.byml.zs"] = (
    _FIRE_DATA_PEERS,
    (_FIRE_DATA_WITNESS,),
)
for _path in SINGLE_TARGETS["fire_cells"]:
    FILE_COMPOSITION_TESTS["fire_cells", _path] = (
        (),
        ("tests/test_fire_cells_dump.py::test_each_native_chest_query_keeps_its_graph_and_gets_bounded_allocation",),
    )
FILE_COMPOSITION_TESTS["fire_cells", "System/Resource/ResourceSizeTable.Product.111.Nin_Ounce_NVN2.rsizetable.zs"] = (
    ("write.write",),
    (
        "tests/test_fire_cells_dump.py::test_common_writer_emits_only_chest_queries_expressions_and_size_table_leaving_npcs_native",
    ),
)

_GORON_WITNESS = (
    "tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units"
)
for _path, _peers in {
    "Event/EventFlow/Dm_SY_BancChangeArrive.bfevfl.zs": ("king_zora", "master_sword", "scene_handoff", "fortress"),
    "RSDB/GameAnalyzedEventInfo.Product.111.rstbl.byml.zs": (
        "gifts",
        "receive_event",
        "scene_gifts",
        "scene_handoff",
        "keys",
        "progressive",
        "progressive_models",
        "trade",
        "zelda_courtyard",
        "first_pull",
    ),
}.items():
    for _peer in _peers:
        COMPOSITION_TESTS[tuple(sorted(("rolling_goron", _peer)))] = _GORON_WITNESS
    FILE_COMPOSITION_TESTS["rolling_goron", _path] = (_peers, (_GORON_WITNESS,))
DERIVED_FILES["rolling_goron"] = {
    "System/Resource/ResourceSizeTable.Product.111.Nin_Ounce_NVN2.rsizetable.zs": "write.write",
}
FILE_COMPOSITION_TESTS[
    "rolling_goron", "System/Resource/ResourceSizeTable.Product.111.Nin_Ounce_NVN2.rsizetable.zs"
] = (
    ("write.write",),
    ("tests/test_rolling_goron_dump.py::test_native_first_visit_preserves_other_entries_and_sizes",),
)

# One new offer in each language archive; the ordinary repeat quote remains the native label.
_MERCHANT_PEERS = (
    "gifts",
    "custom_items",
    "dampe_refusal",
    "talon",
    "big_poes",
    "scrub_hint",
    "static_hint",
    "giver_hint",
    "event_lines",
    "gossip_hint",
    "sheik_hint",
    "trials",
    "keys",
    "digging",
    "story_gates",
    "progressive_carriers",
    "trade",
    "pedestal_window",
)
_MERCHANT_WITNESS = (
    "tests/test_digging_text_composition_dump.py::test_digging_and_all_text_writers_preserve_edits_in_every_language"
)
for _peer in _MERCHANT_PEERS:
    COMPOSITION_TESTS[tuple(sorted(("merchant_prices", _peer)))] = _MERCHANT_WITNESS
FILE_COMPOSITION_TESTS["merchant_prices", "Mals/<language>.Product.110.sarc.zs"] = (
    _MERCHANT_PEERS,
    (
        _MERCHANT_WITNESS,
        "tests/test_digging_text_composition.py::test_digging_text_composes_with_every_message_writer_in_every_language",
        "tests/test_writer_pairs_dump.py::test_all_message_writers_preserve_each_others_native_archive_edits",
    ),
)
DERIVED_FILES["merchant_prices"] = {
    "System/Resource/ResourceSizeTable.Product.111.Nin_Ounce_NVN2.rsizetable.zs": "write.write",
}
FILE_COMPOSITION_TESTS[
    "merchant_prices", "System/Resource/ResourceSizeTable.Product.111.Nin_Ounce_NVN2.rsizetable.zs"
] = (
    ("write.write",),
    ("tests/test_digging_text_composition.py::test_common_writer_sizes_the_new_merchant_offer",),
)
