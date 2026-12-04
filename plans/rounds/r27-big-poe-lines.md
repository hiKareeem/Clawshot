# Round 27 — Big Poe count and marked reward lines

Maintainer follow-up, 2026-12-03. Baseline: main `f1a4a5adc5f6c67ddc4c609670a423797d5b1343`.
This is a separate fix from PR #44 and changes no world rules, defaults, admission policy or version.

Fix design proposed by openai-codex/gpt-6.1-sol for Claude's scoped follow-up.

## Reported released failure

Kareem reported generation failing at **Write and verify the mod** when the collector's
`Market 10 Big Poes` check gave something other than Bottle with Gift shuffle and `big_poe_count` was
not the native 5. The same code was present in 0.3.2 and 0.3.3. The original audit did not rerun the release
tags. Claude later reproduced the refusal on main and wrote the same count-1 Gift-shuffle test case on
the candidate.

The native `Talk_63` line in `EventFlowMsg/Npc_Hylia_048_BottleShop.msbt` has hand-read item-name marks.
`big_poes.messages` first replaces its point target `500` with `100 * count`; the later marked-name editor
then compares the edited line with the native fingerprint and refuses it. The reported CNzh fingerprints
were `fe4c855f1fb0010b` after count 1 versus native `5ccf3c17050c14c0`.

Sources: `patch.make_seed` in `src/clawshot/patch/__init__.py`, `big_poes.messages`, and the collector
entries in `event_marks.toml`. The original count contract, including refusal of 0/10 and preservation of the
later tenth-sale milestone, is in [round 25's QoL record](r25-qol.md#p--big-poe-count-needs-a-flow-not-starting-credit).

## Fix and guard contract

1. Keep count editing **before** reward naming; no registration lines are reordered. Pass the existing
   `Settings.big_poe_count` to `event_lines.changes`.
2. For a moved collector line and a non-native count only, validate the fingerprint of the original
   marked line's **raw text**, then derive the expected post-count raw-text fingerprint with the existing
   count transform. Stored marks stay native and are not reread, regenerated or relaxed.
3. At write time, the marked-line guard requires that expected raw-text fingerprint. An unexpected
   preceding count or wording edit that changes this raw text refuses. This is not byte or control-tag
   integrity: `raw_text` includes text parts and the first form of declined-word tags, omitting other
   controls. A control parameter can change without changing the fingerprint. Other labels and archive
   members are outside this line guard.

Implementation: `src/clawshot/patch/event_lines.py`, `raw_text`, `fingerprint`, `_validated_marks`,
`_after_big_poe_count` and `changes`; registration is in `patch.make_seed`. Original mark positions remain
valid because 100 through 900 have the same three-character width as 500; a raw-text length guard checks
that assumption. Compilation changes the in-memory expected raw-text fingerprint after native validation,
not `event_marks.toml`.

The count transform never sees the inserted item name. No language-wide assertion that item names cannot
contain `500` is needed: a synthetic reward named `Sword 500` explicitly checks that it survives unchanged.
Count 5 retains the old name-only transform path and its bytes. Other labels and fingerprints retain their
old behavior. Flow thresholds, sale effects, grants and the later milestone are not changed by this fix.

## Audit method and totals

Read-only source audit of every marked `(file, label)` against every other native message writer, then the
reverse census of all message-writing steps against the marks. No game resources were decoded or sampled for
the audit. Source/TOML enumeration found **166 entries, 159 unique sites, 44 message files**. Seven entries
share a site with another check; those are still one `(file, label)` for collision accounting.

There are **13 production text steps including the marked-name owner**, hence 12 other steps. Generic
`text.edit_messages` / `text.add_messages` are helpers, not additional steps. Writers can share a Mals archive
without touching the same message; archive sharing alone is not a collision.

**Overlap count: three marked sites, involving two other steps.** One site is an active released failure;
two Talon sites are safe under the current explicit exclusion. There is also one file-sharing writer pair
with no label overlap (frogs). Of the 159 sites, 3 share a label with another writer, 17 share only a file,
and 139 are in files no other text step writes. The latter 139 occupy 41 files.

`moved_lines` also skips the three repeat-sale checks and Talon. Those four exclusions cover 15 entries /
15 unique sites (Medigoron 5, Granny potion 4, carpet salesman 1, Talon 5). This is not a claim that every
other data row is active: census-only checks without a shuffled placement are also left alone.

### Every actual label overlap

| Message file | Label | Other step / activation | Classification |
|---|---|---|---|
| `EventFlowMsg/Npc_Hylia_048_BottleShop.msbt` | `Talk_63` | `big_poes.messages`; `big_poe_count != 5` and Gift shuffle actually moves `Market 10 Big Poes` away from its bottle | **Broken as released; addressed by this fix.** Count rewrite precedes native-fingerprint naming. The fix validates native text and compiles the exact expected predecessor result. Count 5 or an unmoved collector does not have the collision. |
| `EventFlowMsg/Npc_Hylia_Talon_Child.msbt` | `Talk_09_2` | `talon.patch_text` when `LLR Talons Chickens` moves | **Safe by exclusion.** `event_lines.WRITTEN_ELSEWHERE` prevents this check from entering name swaps. No released setting activates both writers on this label. Lifting the exclusion without a composition contract would recreate the hazard. |
| `EventFlowMsg/Npc_Hylia_Talon_Child.msbt` | `Talk_29` | Same Talon step and condition | **Safe by the same exclusion.** Not a second current released failure. |

Evidence: `big_poes.py:30,86–112`; `talon.py:57–61,243–262`; `event_lines.py:35–44` and `moved_lines`;
`event_marks.toml` collector and Talon blocks. Talon's `Talk_28` rewrite is unmarked. Its marked `Talk_11`,
`Talk_56`, `Talk_57` are not rewritten by `talon.patch_text`.

The collector file has eight other marked labels, none rewritten by the count step. Its `Talk_59`,
`Talk_62`, `Talk_64` point edits are unmarked. The frog giver preview writes only `Talk_23`; the six marked
frog labels are `Talk_19`, `Talk_29`, `Talk_31`, `Talk_39`, `Talk_41`, `Talk_42`. Those edits are label-disjoint
and therefore preserve each other's contents under `text.edit_messages`.

## Forward inventory — every marked file and label

All paths in this table are message members of the language archives. **None** means no other production
text step writes any of this file's labels, under any supported settings. The three shared-file rows
explicitly classify every label instead. Label lists are the complete distinct-site inventory, not a sample.

| Marked message file | All marked labels | Other-writer result |
|---|---|---|
| `EventFlowMsg/Dm_FairyFountain_Din.msbt` | Dm_FairyFountain_Din_0006_01 | None |
| `EventFlowMsg/Dm_FairyFountain_Frore.msbt` | Dm_FairyFountain_Frore_0004_01 | None |
| `EventFlowMsg/Dm_FairyFountain_Nayru.msbt` | Dm_FairyFountain_Nayru_0004 | None |
| `EventFlowMsg/Dm_FairyFountain_Wisdom.msbt` | Dm_FairyFountain_Wisdom_0002_01 | None |
| `EventFlowMsg/Dm_HrlCastle_0050.msbt` | Dm_HrlCastle_0050_0042, Dm_HrlCastle_0050_0044 | None |
| `EventFlowMsg/Dm_InsideJabu_Jabu_0030.msbt` | Dm_InsideJabu_Jabu_0030_0019 | None |
| `EventFlowMsg/Dm_Kokiri_0130.msbt` | Dm_Kokiri_0130_0004 | None |
| `EventFlowMsg/Dm_MelodyGet_Fire.msbt` | Dm_MelodyGet_Fire_0003, Dm_MelodyGet_Fire_0004 | None |
| `EventFlowMsg/Dm_MelodyGet_Forest.msbt` | Dm_MelodyGet_Forest_0008, Dm_MelodyGet_Forest_0009 | None |
| `EventFlowMsg/Dm_MelodyGet_Saria.msbt` | Dm_MelodyGet_Saria_0004, Dm_MelodyGet_Saria_0005, Dm_MelodyGet_Saria_0009, Dm_MelodyGet_Saria_0011, Dm_MelodyGet_Saria_0012 | None |
| `EventFlowMsg/Dm_MelodyGet_Shadow.msbt` | Dm_MelodyGet_Shadow_0008, Dm_MelodyGet_Shadow_0009, Dm_MelodyGet_Shadow_0010 | None |
| `EventFlowMsg/Dm_MelodyGet_Shine.msbt` | Dm_MelodyGet_Shine_0014, Dm_MelodyGet_Shine_0015 | None |
| `EventFlowMsg/Dm_MelodyGet_Spilit.msbt` | Dm_MelodyGet_Spilit_0004, Dm_MelodyGet_Spilit_0005, Dm_MelodyGet_Spilit_0006 | None |
| `EventFlowMsg/Dm_MelodyGet_Sun.msbt` | Dm_MelodyGet_Sun_0014 | None |
| `EventFlowMsg/Dm_MelodyGet_Time.msbt` | Dm_MelodyGet_Time_Text_003_b, Dm_MelodyGet_Time_Text_005_b | None |
| `EventFlowMsg/Dm_MelodyGet_Water.msbt` | Dm_MelodyGet_Water_0010, Dm_MelodyGet_Water_0011 | None |
| `EventFlowMsg/Dm_MelodyGet_Zelda.msbt` | Dm_MelodyGet_Zelda_0003, Dm_MelodyGet_Zelda_0012 | None |
| `EventFlowMsg/MiniGame_Diving.msbt` | Talk_30_2, Talk_50 | None |
| `EventFlowMsg/MiniGame_Fishing.msbt` | Talk_153, Talk_154 | None |
| `EventFlowMsg/MiniGame_FrogTenors.msbt` | Talk_19, Talk_29, Talk_31, Talk_39, Talk_41, Talk_42 | Giver hint writes Talk_23 only; all six are label-disjoint |
| `EventFlowMsg/Npc_Gerudo_008.msbt` | Talk_07_3, Talk_16, Talk_17, Talk_35, Talk_39, Talk_98 | None |
| `EventFlowMsg/Npc_Goron_Biggoron_Adult.msbt` | Talk_11, Talk_210 | None |
| `EventFlowMsg/Npc_Goron_Medigoron_Adult.msbt` | Mask_05, Talk_01, Talk_02, Talk_09, Talk_17 | None; marks also excluded for repeat sales |
| `EventFlowMsg/Npc_Hylia_009_Adult.msbt` | Talk_03 | None |
| `EventFlowMsg/Npc_Hylia_019_Shop_Adult.msbt` | Talk_04, Talk_05 | None |
| `EventFlowMsg/Npc_Hylia_019_Shop_Child.msbt` | Talk_04, Talk_05, Talk_23, Talk_55 | None |
| `EventFlowMsg/Npc_Hylia_020_Shop_Child.msbt` | Talk_110 | None |
| `EventFlowMsg/Npc_Hylia_023_Shop_Child.msbt` | Talk_09 | None |
| `EventFlowMsg/Npc_Hylia_044_Adult.msbt` | Talk_03 | None; mark also excluded for repeat sales |
| `EventFlowMsg/Npc_Hylia_045_Adult.msbt` | Talk_123, Talk_125, Talk_126 | None |
| `EventFlowMsg/Npc_Hylia_047_Child.msbt` | 0000, 0001, Balloon_00, Talk_00, Talk_00_01, Talk_00_02, Talk_00_02_01, Talk_00_03, Talk_00_03_01, Talk_00_04, Talk_00_04_01, Talk_04, Talk_04_01, Talk_04_02, Talk_05, Talk_05_01, Talk_05_02, Talk_06, Talk_06_01, Talk_06_02, Talk_07, Talk_07_01, Talk_07_02, Talk_08, Talk_08_01, Talk_08_02, Talk_09, Talk_09_01, Talk_09_02, Talk_101, Talk_102, Talk_103, Talk_104, Talk_28 | None |
| `EventFlowMsg/Npc_Hylia_048_BottleShop.msbt` | Talk_07, Talk_102, Talk_104, Talk_105, Talk_106, Talk_57, Talk_58, Talk_63, Talk_66 | Talk_63 active count overlap; other eight labels are disjoint |
| `EventFlowMsg/Npc_Hylia_049_Adult.msbt` | Talk_201, Talk_206, Talk_208, Talk_210, Talk_211, Talk_219, Talk_52, Talk_53, Talk_56 | None |
| `EventFlowMsg/Npc_Hylia_049_Child.msbt` | Talk_07, Talk_12, Talk_12_1, Talk_21 | None |
| `EventFlowMsg/Npc_Hylia_053_Adult.msbt` | Talk_1004, Talk_1004_2, Talk_101, Talk_1011, Talk_1012, Talk_1013 | None; Granny potion's four marks are excluded for repeat sales |
| `EventFlowMsg/Npc_Hylia_067_Shop_Child.msbt` | Talk_05, Talk_06, Talk_12, Talk_22, Talk_30, Talk_31, Talk_36, Talk_37, Talk_72, Talk_73, Talk_74 | None |
| `EventFlowMsg/Npc_Hylia_Dampe_001.msbt` | Talk_26 | None; refusal text is in Dampe_002 |
| `EventFlowMsg/Npc_Hylia_RunningMan_Child.msbt` | Talk_03, Talk_16 | None |
| `EventFlowMsg/Npc_Hylia_Soldier_003.msbt` | Talk_116 | None |
| `EventFlowMsg/Npc_Hylia_Talon_Child.msbt` | Talk_09_2, Talk_11, Talk_29, Talk_56, Talk_57 | Talk_09_2/Talk_29 overlap but are excluded; other three labels are disjoint |
| `EventFlowMsg/Npc_Zora_KingZora_adult.msbt` | Talk_102, Talk_110, Talk_115, Talk_122, Talk_123 | None |
| `EventFlowMsg/SageOfFire.msbt` | Talk_0028_2 | None |
| `EventFlowMsg/SubEvent_ForestStage.msbt` | Talk_01, Talk_02 | None |
| `LayoutMsg/ImportantMenu_01.msbt` | T_Message_00 | None |

## Reverse inventory — every text step against the marks

Paths below are relative to a Mals archive unless stated otherwise. A dynamic label selector is covered by
its enclosing file: if that file has no marks, no selection under any setting can collide.

| Production step | Complete target-label set or selector | Intersection / safety and settings |
|---|---|---|
| `gifts.skulltula_hint_changes` | `EventFlowMsg/Npc_SkullDad.msbt`: Talk_28/23/24/25/26. `Npc_Hylia_029.msbt`: Talk_12/13/14 plus Talk_15/16 for the 30-token preview and Talk_17/18/19 for wallet advice. `Npc_Hylia_028.msbt`: Talk_01/02/03/07/08/09/10/11/14. `Npc_Hylia_027.msbt`: Talk_03/04/05/06/14. `Npc_Hylia_026.msbt`: Talk_05/06/09/10/12/14. `Npc_Hylia_025.msbt`: Talk_00/01/11. All child files are under EventFlowMsg. | None: all six files are unmarked. Subsets depend on shuffled 10–50 token rewards. `gifts.py:1094–1185`, composed by the Gift extra step. |
| `custom_items` message transform | `ActorMsg/PouchContent.msbt`: new actors' Name/Caption/GetMessage/GetCaption; own-item GetMessage labels selected for possessive text. | None: this whole file is unmarked, for every actor/key and foreign-item setting. Direct MSBT writer `custom_items.py:188–200`; wording helpers in `get_text.py` do not independently write archives. |
| `text.dampe_refusal_changes` | Add `ClawshotNoEscapeTool` to `EventFlowMsg/Npc_Hylia_Dampe_002.msbt`. | None: different from marked Dampe_001, and add-only. `text.py:660–689`; every seed. |
| `talon.changes` / `patch_text` | `EventFlowMsg/Npc_Hylia_Talon_Child.msbt`: Talk_29, Talk_09_2, Talk_28. | Two dormant overlaps, safe by `WRITTEN_ELSEWHERE`. Only a moved first prize rewrites them. `talon.py:57–61,243–262`; registration precedes event_lines. |
| `big_poes.changes` / `messages` | `EventFlowMsg/Npc_Hylia_048_BottleShop.msbt`: Talk_59, Talk_62, Talk_63, Talk_64. | Talk_63 only. Broken as released when count differs from 5 and that Gift moves; explicit predecessor compilation fixes this case without changing order. `big_poes.py:30,86–112`. |
| `text.scrub_hint_changes` | Add `Clawshot_Scrub_HF`, `Clawshot_Scrub_DMC`, `Clawshot_Scrub_Stick`, `Clawshot_Scrub_Nut` to `EventFlowMsg/Enemy_Event.msbt`. | None: unmarked file; add-only labels reject existing names. Selected once-sales and their configured prices affect contents, not this target set. `text.py:428–465`, `scrubs.py:32–42,56–93`. |
| `text.static_hint_changes` | `EventFlowMsg/SignboardWood.msbt`: TempleOfTime_000; `EventFlowMsg/Dm_FairyFountain_Power.msbt`: Talk_00/01/02; `EventFlowMsg/Dm_InsideGanonCastle_BossIn.msbt`: Dm_InsideGanonCastle_BossIn_Text_013_b. | None: all files unmarked. Altar branch requires shuffled rewards or a non-vanilla bridge; the fairy branch covers selected gated Great Fairy rewards; Ganondorf's clue depends on Light Arrows. `text.py:467–573`. |
| `text.giver_hint_changes` | `EventFlowMsg/Diary_Hylia_Dampe_Adult.msbt`: Talk_02/03; `EventFlowMsg/Npc_Hylia_Malon_Child.msbt`: Talk_12/04/05/06; `EventFlowMsg/MiniGame_FrogTenors.msbt`: Talk_23; `EventFlowMsg/SignboardWood.msbt`: TempleOfTime_000 in the Door-only branch. | Frog file shared but labels disjoint; other files unmarked. Door-only altar and static altar branches are mutually exclusive (`!dungeon_rewards`, vanilla bridge, early Door). `text.py:590–659`. |
| `event_lines.changes` | The marks of moved checks, except `REPEAT_SALES` and `WRITTEN_ELSEWHERE`, and only languages with marks. | Owner of the forward inventory; shared words marked for two checks retain the existing first-swap rule. `event_lines.py:moved_lines`, `edit_line`, `changes`. |
| `hint_step` / `text.hint_changes` | `EventFlowMsg/GossipStone.msbt`: labels selected from the seed's stone-placement hint names. | None: whole file unmarked for every dynamic label. Mask-gate changes affect EVFL, not additional messages. `text.py:322–401`, `census/hints.py:36`. |
| `text.sheik_hint_changes` | `EventFlowMsg/Npc_Hylia_Sheik_Adult.msbt`: Talk_01, Talk_03. | None: different from the marked Dm_MelodyGet scene files; every seed. `text.py:404–426`. |
| `trials.changes` | `EventFlowMsg/Dm_InsideGanonCastle_0003.msbt`: Dm_InsideGanonCastle_0003_Text_002_b; also Dm_InsideGanonCastle_0003_Text_001_b at count 0. | None: whole file unmarked, including both branches. Native count 6 is a no-op. `trials.py:17–19,45–59`. |
| `keys.changes` / `key_text.changes` | Add `Clawshot_{family}_{target}_{GetMessage,GetCaption}` to `EventFlowMsg/Dm_SY_Get.msbt`; families SmallKey/Map/Compass/BossKey, selected named dungeon grants. | None: whole file unmarked and additions refuse existing labels. LocationMsg/Location and PouchContent are read to obtain names, not changed here. `key_text.py:18–23,82–112`, `keys.py:402,602`. |

### Checked non-writers and limits

- Shop prices and sale display: `shops.patch_step` edits actor/shop BYML, packs and the pouch registry, not MSBT
  (`shops.py:288–320`). Dynamic game message parameters are not text-file edits.
- Scrub prices enter the new offer labels listed above; `scrubs.offer_changes` repoints EVFL message IDs but does
  not modify a second native message (`scrubs.py:229–266`).
- Fast Fortress edits EVFL and initial-state BYML only (`fortress.py:47–49,237–248`); no message label writer.
- Songs and ocarina get/pickup effects edit packs, registries, ELink and event flows, not language text. Likewise
  rewards/bridge, door, Mido, age, bombs, equipment, progressive/bags, floor/jail keys, receive-event,
  scene gifts, lesson handoffs and Saria's farewell do not independently rewrite Mals messages. Their message IDs
  can refer to native or separately added labels; that is not another text writer.
- `get_text` builds wording for `custom_items`; it is not an independent writer. Runtime/app text, play notes and
  spoilers are not native Mals/MSBT mutation steps. No additional production MSBT writer was found outside patch.
- Add-only helpers preserve existing labels and refuse an existing new-label name (`text.py:144–176`). They cannot
  silently overwrite a native marked label. Later whole-line writers could clobber future marks silently, so new
  marks must be checked in both directions, not only against preceding steps' fingerprint errors.

This is a source-collision audit, not a played or executed all-settings guarantee. No additional active overlap
was found beyond the reported collector. The two Talon overlaps remain safe only while their explicit exclusion
and native repeat-prize policy stay in force.

## Verification — 3 December 2026

Synthetic cases in `tests/test_big_poe_lines.py` cover counts 1–9 with the point target both before and
after the native item-name mark, a reward containing `500`, changed native marked raw text, and an
unplanned preceding count edit. Count 5 compares byte-for-byte with the old name-only transform.
`tests/test_big_poe_lines_dump.py` uses a moved reward, all languages, and counts 1/4/5/6/9; it checks the
localized name at its marks, point text, preservation of every other message/member, and native-default
byte identity.

Claude reported **57 synthetic tests passed** and **5 every-language dump tests passed** on fix head
`e253f49f46c71bb86715165eba9f19ddafb78250` before integration. These are focused results, not the batch
release gate.

Claude also checked the production path on gate head
`34596dde8046f2d0c4e4912d879a41a03d2378b0`: the real CLI wrote a count-1 Gift-shuffle test case with
the collector's check giving something other than Bottle. The four collector lines showed 100 in place
of 500 in USen, CNzh, JPja and EUde; only the reward line changed beyond the number. Main
`f1a4a5adc5f6c67ddc4c609670a423797d5b1343` refused the same case with the released “the line is not the
one marked” error. This is a generated-file check, not a played sale, reward or reload.

**Tested on the game files in every language; not played.** In-game acceptance remains outstanding.
