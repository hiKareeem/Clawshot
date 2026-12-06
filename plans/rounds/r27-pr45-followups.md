# PR #45 maintainer follow-ups

## Scope and decisions

Kareem, 2026-12-04, verbatim: **"Yeah agree on #45."** Claude's attributed reading: take the contribution by merge after a gate, as PR #44, with changed seeds expected from the contributor's enlarged palettes. The four contributor commits through `497fe74f17581ca5bdd69daf37965a44f2963439` are preserved; these follow-ups are separate commits on top.

The later docs-only contributor head `cff9b5e2101b700994e8f26166b2c6f1f16fb218` was merged, without rebase, in `94b8b8b872163729f459cf2772240f802cf246dc`. Its W48 record is retained unchanged: collection behavior is future phase-3 work, not a change in these phase-2 follow-ups.

Engineering choices by cs27g:

- **B1: support, not reject**, at moved marked prizes (including the Big Poe collector), all five 10–50-token House rewards, Saria's farewell gift and the moat gift. Grants, story recovery/display selection and marked names resolve the custom actor by location. No global foreign actor, new pool item, destination restriction, logic change or public option.
- House previews use the same custom pouch-label builder as the final writer, not a nonexistent pack in the original dump. Malon's and the frogs' existing source-bound previews also take location-specific custom names instead of the generic logical item name. Native name resolution and all native marked-line fingerprints remain intact.
- **S1:** public floor descriptions include the fifteen additional ordinary rewards, native touch tunics and supplied custom rewards, while distinguishing played representatives from inferred pairings. The solo fill still places neither Nothing nor another player's item. The persistence and source-identity limits in [the logic reference](../../docs/logic.md#experimental-rupee-sources) are retained.
- **S2:** WP14's five grants passed; its save/title/load receipt covers four floor spots, not the gift. WP18's collected Ice Arrows at King Dodongo remain the only collected-item persistence receipt among WP17/18. Saving beside WP17's uncollected waterfall item is a different observation.
- **Cheap review NOTEs:** qualify ceiling counts by songs mode, correct palette-order causality (effective settings sort palette entries), and distinguish changed gift-hold metadata from changed solo placements. These are documentation corrections, not generator changes.

No entry is added to [pack resources](../../src/clawshot/pack/resources.toml). Defaults must remain byte-identical to 0.3.4; ordinary solo output must remain identical to the contributor head, not to pre-PR output for enlarged floor palettes.

Changed files: patch orchestration plus `custom_items.py`, `event_lines.py`, `gifts.py`, `scene_gifts.py` and `text.py`; `test_custom_gifts_dump.py`, `test_custom_items.py`, `test_event_lines.py`, `test_scene_gifts.py` and `test_giver_hints.py`; README, the settings and logic references, the world-pickups record and this round file. No runtime, pool, settings schema, admission or logic-data file changes.

## Regression coverage

[Full custom-gift regressions](../../tests/test_custom_gifts_dump.py) run `gifts.seed_setup`, `make_seed` and `write_seed`, then inspect final flow grants, both story display references, story recovery, pouch rows/names/get messages, House/freed-son previews and every language's marked collector line. Three rotations put Nothing, Alice's Morph Ball and Bob's Power Beam at each blocker location. Both foreign names coexist in each output. Default songs/models-off and songs-anywhere/models-on paths are included; no game fixtures are committed.

Synthetic cases cover two locations with the same logical foreign item, unchanged native fingerprint refusal, both story scenes with all three custom actor identities, shared preview labels, and distinct Malon/frog names. Native callers' existing assertions remain in scope for verification.

## Verification

- Scoped `uv run ruff format --check`: **11 files clean**.
- Scoped `uv run ruff check`: **passed** on the same six source files and five test files.
- `uv run python -m py_compile`: **passed** on those eleven files and the external verification/guard scripts; it imports no Clawshot code.
- Final focused synthetic writer/caller tests: **529 passed in 37.00 seconds**, after merging the contributor's docs-only update and correcting the new regression's Notes assertion. The player-process query succeeded with no matching game. Two pytest workers, one generator worker, BelowNormal priority, no window; all dump environment variables unset. An external guard stops at the next test boundary if the maintainer resumes play.
- Affected dump-tier verification: **246 unique passing cases across 28 files**, completed in 36 independently released partitions. JUnit receipt census found no duplicate cases, failures, errors or skips. Pack/cache partitions additionally matched their exact expected node sets.

| Completed group | Files | Passing cases |
|---|---:|---:|
| Custom grant/story/marked-line/preview consumers | 8 | 28 |
| Shared and phase-2 floor builders/compositions | 6 | 24 |
| Fill, registration, softlocks and opening routes | 5 | 36 |
| Gift holds, settings replay, shop window and door/story callers | 7 | 86 |
| Event working-set parity | 1 | 3 |
| Pack/cache integrity and every resource mode | 1 | 69 |
| Total | 28 | 246 |

The three new full-preparation/write rotations are included in the consumer group: each checks both story gifts, every 10–50 House threshold and final marked/preview names. Working-set app settings, models-on and models-off passed individually in **265.92, 694.00 and 682.84 seconds** respectively. Pack coverage is all **33 NUP**, **33 layered** and **3 integrity/missing-input** cases.

All dump-tier runs followed a successful player-process check and used the supported inputs, two pytest workers, one generator worker, BelowNormal priority and no window. Normal turns stayed below 15 minutes. Only the three separately selected event-working-set nodes used Claude's file-specific 25-minute exception; their child bound was 1480 seconds.

**Defaults byte oracle passed:** three serial full preparation/write builds of the same private test seed, with `Settings()`, at release `f8daa66a` (0.3.4), contributor code `497fe74f` and the follow-ups. The later contributor head `cff9b5e2` differs from that contributor snapshot only in documentation. SHA-256 manifests cover every output file: **122 files per build; no missing, extra or changed files** in either release-to-contributor or release-to-follow-ups comparison. The bounded oracle turn took 188.36 seconds.

Solo preservation: the added actor/name overrides are empty on the ordinary solo path, leaving native lookups and fingerprints in use. No fill, pool, settings or admission code changed. The Defaults comparison is a concrete byte oracle, not an exhaustive per-seed sweep; enlarged floor palettes retain the contributor's expected seed changes.

**Not run:** whole synthetic/dump suites, multi-seed sweeps, additional Recommended/Chest+Gift byte oracles, headless drivers, boots or in-game acceptance. No game was started.

### Failure attribution

The first native consumer attempt stopped at **25 passed, 1 failed**. The failure was in the new regression's assumption that every story `rule.display` reference had an `ActorName` parameter. Printed output showed the normal display subflows use `ActorName`, while the Zelda's Notes actions use `TargetID`; both already held the correct location-specific custom actor. Only the new test was corrected, validating each event kind, its mechanism and its proper identity field. No production change was made for this assertion failure.

An exact external copy of that originally failing new node was run against an **unmodified detached contributor head `cff9b5e2`**, with its imported package path asserted. It failed earlier, before writing, at `gifts.py:1468`: native-only `ItemActors.actor("Archipelago Item")` raised the already assigned **B1** error. Result: **1 failed in 61.59 seconds**. That negative control cannot reach the new Notes assertion. This is separate evidence of the known contributor-head blocker, not a new Notes-writer defect. The new assertion is absent from older trees; no main-f8 native replay was needed to attribute that test-owned error.

Two earlier multi-file attempts reached their 780-second budget before completing: fill/registration and event-working-set. Neither incomplete attempt is counted green. The final fill selections ran separately; working-set selections ran one node per turn under the explicitly approved file-only exception. Their completed receipts, rather than partial progress dots, are the coverage reported above.

### Completed dump-tier files

```text
tests/test_big_poe_lines_dump.py
tests/test_custom_gifts_dump.py
tests/test_custom_items_dump.py
tests/test_custom_pickups.py
tests/test_door_story.py
tests/test_drops_seed_dump.py
tests/test_dungeon_entrances_fill_dump.py
tests/test_dungeon_hold_dump.py
tests/test_event_items_working_set_dump.py
tests/test_event_lines_dump.py
tests/test_event_registration.py
tests/test_fast_start_route.py
tests/test_freestanding_dump.py
tests/test_generate_dungeon_areas.py
tests/test_gift_dungeon_items.py
tests/test_gifts_dump.py
tests/test_gifts_rewards_dump.py
tests/test_giver_hints_dump.py
tests/test_ocarina_song_drops_dump.py
tests/test_pack_nup_dump.py
tests/test_pickup_builder.py
tests/test_pickup_builder_p2.py
tests/test_scene_gifts_dump.py
tests/test_settings_dump.py
tests/test_settings_event_items_dump.py
tests/test_shopkeeper_window_dump.py
tests/test_softlocks_dump.py
tests/test_tunic_gifts_dump.py
```

Focused command:

```sh
uv run --with pytest-xdist pytest -n 2 -m 'not dump' -q -x \
  tests/test_custom_items.py tests/test_custom_placements.py tests/test_event_lines.py \
  tests/test_scene_gifts.py tests/test_giver_hints.py tests/test_big_poe_lines.py \
  tests/test_gifts.py tests/test_patch.py tests/test_custom_token_composition.py \
  tests/test_pickup_table_writers.py tests/test_from_placements.py
```

## Review NOTEs retained as limits

- Fifteen ordinary rewards have individual Rupee plays; ordinary heart-piece/boss-heart admission uses four build-type representatives per kind and explicit inferences, not fifteen plays per kind. The matrix remains the attributed contributor/Claude record, not a new ruling by Kareem.
- Fire Arrows remain unadmitted. Tunics remain native touch pickups; generated bodies retain the pick-up button. No global fanfare or collection-mechanism change.
- Supplied custom gifts outside the Lost Woods target have no new in-game acceptance from these writer regressions. Multiworld networking/completion reporting is not supplied here.
- Build/load receipts predate the final rebase; WP13b was not played and WP17's crate was a chest, not a custom floor receipt.
- The GV Waterfall finding and its proposed headless check are unchanged and remain a separate maintainer investigation. No collision, lift or location-policy change here.
- Read-only fetch tracing: both 0.3.4 and PR #45 call `freestanding.restrict_spec` before fill, holding the seven translated Lost Woods underwater `Freestanding` rupees vanilla for lack of physical remake links. The separate `Rupee` catalogue does not admit those seven names. Direct use of an unrestricted logic-only generator is not mod-source admission.
- Default/Recommended/broad predictions are not proof that a particular placement must move. The unselected floor kinds can still appear in effective gift-hold metadata. Dump/working-set parity and first-attempt pins require their native tests, not inference from a green synthetic run.

## Contributor wording changes

Each old/new entry below records changed contributor prose for the merge description. Line wrapping is normalized; unchanged neighboring sentences are omitted.

### World-pickups record

1. **Rupee consequences** ([record](../world-pickups.md#phase-2-close-plan-104-to-106-113-2026-12-03)).
   - Old: **Consequence for seeds with Rupee shuffle:** thirteen more pickup packs are built (as the Boomerang's and the Hammer's are, W18), and the Rupee palette grows from 24 to 39 items plus the two custom items. The order of the palette reaches the effective settings string, so such seeds differ from the previous version's.
   - New: **Consequence for seeds with Rupee shuffle:** thirteen more pickup packs are built (as the Boomerang's and the Hammer's are, W18). With songs anywhere the Rupee ceiling grows from 24 to 39 ordinary items plus the two custom items; with songs on lessons it is 29 including customs. The wider effective palette changes the settings string; settings sort palette entries, so table iteration order is not the cause. Placements can change when a newly eligible reward is in the shuffled pool.
2. **Persistence summary** ([record](../world-pickups.md#third-phase-2-run-one-item-per-build-type-at-heart-pieces-and-boss-hearts-2026-12-03)).
   - Old: **Save, title and load** was played at one of these rows (run `wp18g`, 2026-12-04, King Dodongo's room again: Ice Arrows picked up, save, title, load; the arrows kept, the pickup gone; BBender: "12 passes") and at no other row of WP17 and WP18 (it was played at every Rupee row of WP13 and at the rows of WP14).
   - New: **Collected-item persistence (save, title and load)** was played at one of these rows (run `wp18g`, 2026-12-04, King Dodongo's room again: Ice Arrows picked up, save, title, load; the arrows kept, the pickup gone; BBender: "12 passes") and at no other row of WP17 and WP18. It was played at every Rupee row of WP13. All five WP14 grants passed; save/title/load confirmed the four floor spots stayed empty, not the gift's persistence. WP17's save beside the uncollected waterfall item is a separate observation.
3. **Heart-kind consequences** ([record](../world-pickups.md#admissions-after-the-third-run-plan-106-2026-12-04)).
   - Old: **Consequences:** seeds with Freestanding or BossHeart shuffle now build the thirteen phase 2 packs as seeds with Rupee shuffle do (W18), and both palettes grow by the fifteen items (38 entries each with the custom items); the order reaches the effective settings string, so such seeds differ from the previous version's. Through W46 the held gift items may now also go to heart pieces and boss hearts.
   - New: **Consequences:** seeds with Freestanding or BossHeart shuffle now build the thirteen phase 2 packs as seeds with Rupee shuffle do (W18). With songs anywhere both ceilings are 38 entries including customs; with songs on lessons they are 26. Wider effective palettes change the settings string and can move placements when new entrants are in the pool, not because of palette iteration order. Through W46 the held gift items may now also go to heart pieces and boss hearts. Gift-only settings can also change effective hold metadata without moving solo placements.

The PR body's WP14 evidence row is not edited remotely. Its merge-description correction is: **All five grants passed; save/title/load confirmed the four floor spots stayed empty.** The gift's persistence is unproven.

### Public palette wording

These changes also record inherited public prose, without assuming which contributor originally authored it.

- [README status](../../README.md#status), heart kinds:
  - Old: The five native floor pickups, the Boomerang, the Megaton Hammer, both ocarinas and, with songs anywhere, the twelve songs are admitted.
  - New: The five native floor pickups, Boomerang, Megaton Hammer, both ocarinas, fifteen more fixed equipment/single rewards and, with songs anywhere, the twelve songs are admitted. The full floor palette distinguishes generated pick-up-button bodies from native touch tunics and supplied custom rewards.
- README, rupees:
  - Old: Every source admits the full floor palette on every surface (native hearts, both shields, rupee colours, Boomerang, Megaton Hammer, both ocarinas and, with songs anywhere, songs); not every source/reward pair was played.
  - New: Every source admits the same floor palette above, plus all rupee colours; not every source/reward pair was played.
- [Settings kinds](../../docs/settings.md#what-enters-the-shuffle), boss hearts:
  - Old: Limited to the floor palette below (five native pickups, Boomerang, Megaton Hammer, both ocarinas, songs with `--songs anywhere`).
  - New: Limited to the floor palette below.
- Settings kinds, floor Heart Pieces:
  - Old: Fourteen anchored floor Heart Pieces, off by default; the native five, Boomerang, Megaton Hammer, both ocarinas and songs with `--songs anywhere`.
  - New: Fourteen anchored floor Heart Pieces, off by default; the same floor palette below.
- Settings kinds, rupees:
  - Old: The full delivery palette is native hearts, both shields and rupee colours, Boomerang, Megaton Hammer, both ocarinas and (with `--songs anywhere`) song pickups; **not raw major items such as Hookshot**.
  - New: The full delivery palette is the floor palette below, plus all rupee colours; **not arbitrary raw major-item actors such as Hookshot**.
  - Old: Every source admits that whole palette on every surface class (dry, shallow and deep water, river current, Dampé's race, the scripted Lake letter pair) after Kareem's five body-family sessions; this is not a played pass of every source/reward pair.
  - New: Every source admits that palette on every surface class (dry, shallow and deep water, river current, Dampé's race, the scripted Lake letter pair). Kareem's five source/body-family sessions and BBender's phase-2 item plays are not a played pass of every source/reward pair.
- Settings floor paragraph (the unchanged phase-1 list now precedes the added fifteen-reward list and evidence qualifications):
  - Old: No separate Boomerang or Hammer option is needed.
  - New: No separate Boomerang, Hammer or additional-item option is needed.
  - Old: Shuffle chests to put those items in the pool, and enable the floor kind where they may appear.
  - New: Shuffle the items' source kinds to put them in the pool, and enable the floor kind where they may appear.
  - Old: Recommended already does this for boss hearts; Defaults shuffles chests only.
  - New: Recommended already enables boss hearts; Defaults shuffles chests only.
  - Old: BBender and Kareem played these generated Boomerang and Hammer pickups on Longshot 3.2.0; not every source/pair was played. Other raw major-item actors are not supported on the floor and can crash.
  - New: BBender played each of the fifteen additional rewards at a Rupee spot; at Heart Pieces and boss hearts, one ordinary reward per build type was played and the others are explicitly inferred, not individually played. Arbitrary raw major-item actors remain unsupported on the floor and can crash.
- [Logic source admission](../../docs/logic.md#experimental-rupee-sources):
  - Old: This is the same family-level admission described above, not every-pair play proof.
  - New: Source/body-family admission and per-item evidence are distinct; neither is every-pair play proof.
  - Added: the fifteen ordinary rewards, generated-button/native-tunic distinction, supplied-custom/solo distinction and links to the full palette and plays/inferences. The preceding phase-1 list and following source-identity/persistence sentences are unchanged.
- `event_lines.moved_lines` docstring:
  - Old: Message -> (line, given actor) for the lines of checks whose placed item is not their vanilla one (`actor`: logic item -> the actor the grant gives); `REPEAT_SALES` and `WRITTEN_ELSEWHERE` keep their native text.
  - New: Message -> (line, given actor) for the lines of checks whose placed item is not their vanilla one (`actor`: native logic item -> grant actor; `location_actors`: seed-local custom grant actors by check). `REPEAT_SALES` and `WRITTEN_ELSEWHERE` keep their native text.

## In-game acceptance still needed

No game was started by cs27g. These new custom-gift combinations require **Longshot 3.2.0**, isolated maintainer-owned saves, only the test mod, runtime `mods: <file> <- <path>` receipts and these observations. Generated regression output is not a play packet or an acceptance receipt.

| Row | Private baseline | Observe | Minutes |
|---|---|---|---|
| Marked collector reward, Nothing then two foreign identities on separate outputs | Child/adult route with the configured Big Poe threshold reachable, reward not claimed | Correct prize wording, correct custom get text, no local inventory grant; accepted sale and ordinary repeat behavior; leave/re-enter and save/title/load | 10 each |
| House preview/grant | Token thresholds 10–50 available, each first reward unclaimed | Dad and freed sons name the same location-specific reward as the get; Nothing and two different foreign names do not mix; no inventory grant; each threshold once; return/reload | 12 |
| Saria farewell | Before the farewell grant | Both story displays and get text agree on Nothing or the correct foreign identity; scene completes, no local inventory grant; farewell/Field handoff and reload stay usable | 8 each |
| Moat grant | Before the escape/moat pickup | Both presentation paths name the same custom reward, scene and subsequent story finish normally, no local inventory grant; reload stays usable | 8 each |
| Malon/frog custom previews | Before the selected first prize; songs anywhere for a custom lesson reward | Offer/preview and get text match the correct player/item, other player's wording never leaks, normal first/repeat behavior and reload | 8 |

Each multi-output story/collector check is a separate short launch, not one long session. No new claim is made about unplayed custom combinations, floor-water fetch, the waterfall finding, or a complete multiworld playthrough.
