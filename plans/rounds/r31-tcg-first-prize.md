# Treasure Chest Game: first prize

## Decision and scope

Kareem, 18 December 2026: **“Yes to TCG first prize, never at the second prize to stay consistent with the rest of the minigames.”**

The first prize joins ordinary Chest shuffle without a new option. The ten room boxes, session keys and later red-rupee prize remain native. The native Piece of Heart Lens preview and owner's line are accepted cosmetic mismatches. This one decided addition changes ordinary chest seeds; it does not have a separate default-off switch.

Stable source: `Banc/Market/Market_Child_Static.bcett.byml.zs`, Hash `16881481538337649070`, actor `Obj_HrlCity_Shop_TBox_A_02`. The repeat at Hash `6781536951709667179` is not another check. The displayed label is **Treasure Chest Game: first prize**; its internal location key remains `Market Treasure Chest Game Reward`.

## Delivery families — reading, not new game execution

The initial broad special-family hold was too conservative. The native binary flow was read again; no game was run for this investigation. **Every non-Boomerang prize at this chest rests on reading game files, not play there.** (True when this record was written; four upgrade prizes were received there later: see [r31-tcg-progressives.md](r31-tcg-progressives.md).)

`MiniGame_SequentialChoiceTreasure:MiniGame_SequentialChoiceTreasure_OpenClearTreasureBox` calls its local `MiniGame_SequentialChoiceTreasure_OpenTreasureBoxClear`; Event191 calls `Dm_SY_Treasurebox:SuccessForMiniGame` with `ContentName`. Both that entry (Event86, `IsMiniGame=true`) and ordinary `Success` (Event85, false) call the same `Success_`, which calls `Success_AddContent` at Event53.

At `Success_AddContent`, the minigame takes Event90's `GetPouchContentByActorNameForTreasureBox`, ordinary chests Event83's `GetPouchContentByActorNameForShowPickUpWindow`. In `GetPouchContent`, Event54 and Event84 call the same `GetPouchContent` core with **both `IsTreasureBox=true` and `IsGetInEvent=true`**. Only `IsShowNumDisplay` differs. The common positive grant is Event0. These binary files have named events, not source line numbers; the product-source references below identify their adapters.

Here **(i/shared)** means an item-owned grant/presentation, with any common receipt work also reached by the minigame. **(ii)** means a generated source-bound acquisition, not a capability of merely changing `Drop__DropActor`. A compiler being able to clone a wrapper is not a played certificate for that new wrapper.

| Family | Where delivery lives | Ordinary-chest play record | First-prize decision |
|---|---|---|---|
| Eight raw progressive upgrade families | **(ii)** Source-entry ownership snapshot and selected fixed receipt; `patch/progressive.py:77–128,130–207,258–308`; plan writes the generated `GetEventName`. This is not in the item actor or the untouched minigame opening. | [Progressive acceptance](r14-progressive.md), 13 November: Hookshot/Scale and six top-tier retests. [Bomb Bag](r30-bomb-bag-tier.md), 14 December, 4.1.0: first and second bags. These do not constitute a current 4.1.0 replay of all eight families. | **Held at this source.** |
| Dungeon-targeted keys, boss keys, maps/compasses, Fortress jail keys | **(ii)** Named target counter/Bool writes, `patch/keys.py:95–135,340–406,550–620`; not the generic item's standing-area grant. The native minigame route has no remote target binding. | [Named keys](r12-keys.md), 10–11 November; [native boss-key action](r13-dungeon-items.md), 12 November; [Fortress](r20-cows.md), 21 November. Not every target/opening is played; [current compiler caveat](r29-experimental-labels.md). | **Held at this source.** |
| Spells, Lens and elemental arrows | **(i/shared)** Native `PouchActorInfo` rows own `ExpansionAvility=MPMaxUP`, capacity 24, and their assignable ability. They reach the same positive pouch grant. | Din's Fire from a Mido chest, 8 November ([item record](../03-game-data.md)); [Light Arrows, Nayru and Farore](r22-lifts.md), 25 November, 3.2.0, used and retained after Continue. No individual ordinary-chest play located for Lens, Ice or Fire Arrows; existing family/native-actor admission remains analogy, not a new claim. | **Released from the proposed TCG-only hold**, within the existing pool/palette. |
| Fixed magic-meter payload actors | **(i/shared)** `Item_FairyBless_MP` / `_MPDouble` own the 24/48 capacity and special deal. No new fixed-tier pool tokens are introduced. | The fixed payloads occur in the [raw Progressive Magic play](r14-progressive.md): the top-tier retest saved MP 240→480. A separate fixed-tier pool-token play is not claimed. | **No additional TCG-only hold.** Existing progressive normalization and fixed-gift holds remain. Raw Progressive Magic is still held above. |
| Songs | **(i/shared)** `PouchSpecialDeal=Melody` and canonical ownership; song model/effect packs and ActorInfo (`patch/songs.py:353–396,448–473`), plus global Large-get metadata (`patch/__init__.py:263–264`). No ordinary-chest-only lesson is needed. | [Small/big chest song rows](r21-pr41.md), 23 November; historical functional chest plays found for eight songs. Saria, Epona, Requiem and Prelude were not individually found as chest plays; [existing song-family policy](../../src/clawshot/data/settings.toml) explicitly accepts unplayed pairs by analogy. | **Released**, subject to existing song settings/holds. |
| Fairy Ocarina and Ocarina of Time | **(i/shared)** Native `PouchSpecialDeal=Ocarina`; get performer/animation packs (`patch/getitem.py:115–145`). Keep-Time continuation is on the shared pouch grant (`patch/ocarina.py:78–108`), which the minigame also reaches. | [PR40 arms 02/03](r21-pr40.md), 23 November: both orders, correct models/text, Time still selected; earlier chest instruments were used to play songs. Not a new 4.1.0 TCG play. | **Released**, within existing source/settings admission. |

With dungeon reward shuffle enabled, the existing **reward-slots-only** rule is unchanged (`generate/fill.py:545–549`). With it off, native reward sources remain fixed; this change adds no stone or medallion to the pool. Nothing here releases an item at another destination or adds an otherwise absent item.

The table classifies delivery mechanisms, not random-pool or reachability eligibility. The unique Lens cannot be placed behind its own required Lens check. Fire Arrows have no movable source and stay native; the random-prize examples are Ice Arrows and Light Arrows. Existing fixed-meter source holds and progressive normalization remain unchanged.

In player terms: **the prize cannot be the Hookshot or Longshot, Bow or quiver, Slingshot or bullet bag, Bomb Bag, or any strength, scale, wallet or magic-meter upgrade. That includes the first item in each set, in Defaults and Recommended too. Dungeon keys or key rings, boss keys, maps, compasses and Fortress jail keys are also held here.** Those two groups need extra work for this particular prize. This is a limit of this build, not a limit of the game. The family releases and the two remaining holds were accepted by the maintainer on 18 December.

### The actual magic difference

Reading confirms a real difference, but not lost capacity: ordinary Event83 continues through Event10 and, for classifier cases 7/8, Event12 calls `Dm_SY_Get:MPOpen`. Minigame Event90 returns without that call. `MPOpen` Event102 reads `PlayerStatus.MPMax` against zero; only the non-positive cases reach the reserve/born-gauge UI actions. There is **no MP-capacity grant in that helper**. The same positive-case convention is used by `patch/progressive.py:108–116`.

The admitted route already requires a usable Lens with magic. Thus the magic-positive case would skip this first-gauge birth work even in an ordinary chest. That is the static basis for removing the extra magic-source hold, not a claim that a zero-magic, lucky-guess TCG receipt has been played. First-gauge presentation on that out-of-logic route remains unproven. Native item-owned capacity behavior is also documented in [the item facts](../03-game-data.md) and [the alias audit](r13-item-grants.md).

### Smallest future source-bound rows

No extra hand time is requested to admit the shared fixed-pouch families above. Two held mechanisms would need separate proof before release:

- **TCG-PROGRESSIVE, at most 6 minutes:** qualify a private Lens/240-magic start with double magic unowned; first prize is raw Progressive Magic. Play the native five-room route, confirm the selected double-magic reward and 480 capacity, Save/Continue, then read back canonical ownership, capacity and first-win state. This tests the minigame-bound selector/receipt, not a diagnostic fixed actor.
- **TCG-TARGET, at most 6 minutes:** first prize is a named Forest small key; native Lens route, correct named card, Save/Continue. Read back Forest remaining/total/once changing exactly once, unrelated dungeon counters unchanged, and first-win state. Spending that same saved counter is covered by ordinary key-door records, not replayed by this row.

These are accepted follow-ups, **not requested now** and not prepared packets. Together they exceed this task's extra-play budget; neither is a requirement for the shared fixed-pouch admission.

## Logic and seed impact

The unchanged region entry requires child Link, night availability and `Time Flows`. The default compiler abstracts waiting once time can flow; strict day/night predicate checks use the existing `ensure_tod_access` mode. The first prize requires `can_use(Lens_of_Truth)` under the existing conservative copy-only magic policy: a Lens and a logical Progressive Magic copy. Native Lens/meter bonus capacity is not credited as a raw copy. Neither policy is changed here. No lucky guesses enter logic. The native owner charges 10 rupees, within the native starting wallet's 200 capacity; like other affordable purchases, logic assumes replenishable rupees rather than tracking the current balance.

The inherited six-key prize requirement is removed: the owner supplies one session key and five winning choices supply the rest; six locks consume them. `MiniGame_SmallKeyNum` is unsaved and reset between plays. These are not six persistent shuffled dungeon keys. Room boxes/keys remain untouched.

Baseline Defaults has 178 shuffled ordinary chests from 184 ordinary census chests. Adding the first prize makes **179 shuffled chest checks**, not 179 ordinary chests out of 184. Defaults and Recommended include Chest and therefore change. Other Chest-enabled recipes can move existing placements because the destination/pool size and random shuffle order change.

Reading the bundled app's `presets()` loader, decoding its own settings strings and preparing each world confirms **Defaults 178→179** and **Recommended 178→179** in their Chest subset. In both, only the first-prize key is added and no old chest key is removed. This is an in-memory catalogue/logic reading, not a native seed build or a claim about dump-backed Gift totals.

## Played first-prize evidence — 18 December, Longshot 4.1.0

Kareem: “No boomerang in inventory or on strip. Final prize shows HP through Lens, that's fine, opens to Boomerang, no HP. Boomerang works, persists after reload. Cannot do the game a second time right now”. The screenshot shows the open chest, held Boomerang and “You found the Boomerang!”.

Reading the preserved played copies: clean start had no Boomerang stock/history or saved references. The first middle autosave had the Boomerang and `MiniGame_ChoiceTreasure_IsClear=true`; the next manual save and final manual save retained them. No Heart Piece or maximum-life increase occurred. The ordinary named prize chest-open flag remained false, so it must not drive completion. Repeat entry was refused: the repeat payout and its actual uniqueness are untested. By Type and Recently Selected were not reported separately. Exact owner dialogue was not quoted. This single-field private play does not prove a complete generated seed or every reward family.

## Implementation and verification

Implemented: the exact first-prize link and retained native opening; per-source delivery ceiling shared by generation and external assignments; Lens route; first-win completion; assigned-reward hint/tracker label; player help and evidence. No option, version bump, game-side code, new save flag, resource-pack input or working-set change. The existing Banc and event-flow patterns already cover the source.

### Files

- `src/clawshot/treasure_game.py`: stable first-prize contract and the two held groups.
- `src/clawshot/generate/prepare.py`: source-local delivery exclusions, preserving other holds.
- `src/clawshot/patch/plan.py`, `src/clawshot/patch/chest_events.toml`: admit only the exact source and keep its native event.
- `src/clawshot/data/world/remake/extra_market.toml`, `src/clawshot/data/location_names.toml`: access rule and readable first-prize identity.
- `src/clawshot/tracker/seeds.py`: native first-win Bool, never item ownership or the ordinary open flag.
- `src/clawshot/app/settings.toml`, `README.md`, `docs/settings.md`, `plans/decisions.md`, `plans/rounds/r31-tcg-first-prize.md`: scope, wording and decision.
- `tests/test_treasure_game.py`, `tests/test_treasure_game_dump.py`, `tests/test_patch_chests.py`, `tests/test_app_location_picker.py`: synthetic, native and picker oracles.
- `tests/treasure_game_paths.py`, `tests/test_treasure_game_paths.py`: argument-aware graph reading with disconnected-delivery negative controls.

### Initial revision verification, before review corrections

- Ruff format check and lint: **all seven changed Python files pass**.
- **61/61 new synthetic TCG cases pass.** Final focused command: **63 passed**, including the two existing chest-catalogue tests.
- **196/196 existing caller cases passed** in the broader focused run after the last product-code edit. The final new-test file was checked separately after test-only corrections. These are results across scoped runs, not a whole-suite pass.
- Both runs used a fresh successful no-game query, `CLAWSHOT_WORKERS=1`, `-n 2`, BelowNormal/windowless child processes and all three dump variables unset. No gate lock was taken.

```sh
uv run --with pytest-xdist pytest -n 2 -q -m "not dump" tests/test_treasure_game.py tests/test_patch_chests.py tests/test_treasure_game_dump.py
```

The synthetic cases cover all eight raw copies and six targeted-grant representatives, release of the accepted shared families without lifting existing holds, external assignments and native-pool overrides, the exact file/Hash/kind/actor/event, untouched repeat/ten boxes, no six-key shortcut, child/night/time-flow access, first-win collection despite misleading stock/open flags, unchanged/native and swapped prizes, and assigned-reward naming.

**Not run:** the two new native-tier tests, the full suite, seed builds, the paired-main output comparison, an app browser run, or any game. Native tests will check the real first-prize inverse/roundtrip and saved first-win field, plus native minigame/common-pouch parity and the positive-magic gauge path. They await a maintainer GO; synthetic green is not a native-tier or full-seed pass. No additional hand row is requested for the accepted shared families; the two six-minute source-bound rows above remain follow-ups only.

Smallest paired-main proposal: two pinned archive builds, main `972a409945c1cc9589fb2a9f258c030513c2dcd7` and the frozen candidate, same number and Defaults settings. Compare destination sets (only the first prize added), native pool multiset (one ordinary Piece of Heart added), settings, and written-resource provenance; compare rules and palettes outside this check unchanged. Adding a destination changes RNG consumption, so it would be false to require every old placement or output byte to remain unchanged. The default full world refuses Chest-off settings because its progressive receipts need chests: an optional Chest-off control compares that refusal, not nonexistent output trees.

### Review corrections

- **Key-family ceiling:** added the Hideout and Treasure Chest Game ring types. The regression partitions all **19** types in the item catalogue, checks every held type's real names/aliases at this source, and rejects forced assignments of all **10** named key rings. Both special rings also exercise pool overrides. Silver-rupee puzzle credits remain subject to the unchanged global unmapped-dungeon restriction; no new silver-rupee source or delivery is admitted.
- **Player examples and evidence:** removed Lens as a generated prize and Fire Arrows as a movable-pool example. Counterfactual fill reachability and movable-source checks cover the Boomerang, three spells, Ice/Light Arrows, both instruments and all twelve songs. This is catalogue/logic reading, not a generated seed. Player text distinguishes the logic route from lucky guesses and conditional hint/spoiler reveal from always-visible naming. All non-Boomerang prizes here are explicitly file-reading extrapolation.
- **Location picker:** the first prize is offered and can be excluded with Chest shuffle, with or without Gift shuffle. The room-box negative remains; the still-native adult Anju progression gift replaces the obsolete held-prize negative.
- **Native oracle:** the replacement follows calls with bound `ContentName`/`ActorName` and receipt flags to reachable `Success_AddContent`, wrapper and positive pouch-action nodes. Disconnected dispatch, dropped/wrong content, bypassed credit and lost acquisition history have invented-flow negative controls. The native cases read both negative/zero MP birth arms and the positive return. The winning entry must reach both the saved clear writer and grant; loss and room entries must not reach that writer. These are **reachability unions, not proof that grant and clear share a path, that grant dominates clear, or that either executes first**. External presentation/NPC interfaces are explicitly recorded as opaque; no engine stock-commit simulation is claimed.

The expanded native file has **10 cases** including the original first-prize inverse. It is written for the maintainer's native turn; no dump-tier test, seed build or game was run for these corrections. Repeat payout and the two source-bound follow-up rows remain unplayed and are not newly requested.

Correction verification: **100 passed**, zero failures/errors: 75 first-prize cases, 12 invented-flow oracle cases, 11 location-picker cases and two existing chest-catalogue cases. Ruff format/lint and Python syntax checks pass for all ten Python files in the changed scope. The run followed a successful fresh no-game query, used `-n 2`, `CLAWSHOT_WORKERS=1`, BelowNormal/windowless processes and unset dump variables. The native file was parsed/imported, not executed.

```sh
uv run --with pytest-xdist pytest -n 2 -q -m "not dump" tests/test_treasure_game.py tests/test_treasure_game_paths.py tests/test_app_location_picker.py tests/test_patch_chests.py tests/test_treasure_game_dump.py
```

The residual review was resolved by narrowing the oracle claim to reachability and deleting its invalid DFS-order comparison, not by adding a dominance analysis. The held-item wording now includes every first tier explicitly. The app's Chest help and README contain no “progressive” shorthand for these limits and remain unchanged.

Residual verification after the last Python edit: **26 passed** (12 graph-oracle cases plus the 14 raw-upgrade/targeted-grant refusal cases), using focused `-n 2` after a fresh successful no-game query, one generator worker, BelowNormal/windowless processes and unset dump variables. Ruff format/lint and syntax checks pass for all ten Python files in the feature scope. No product code changed in this residual correction; native cases, builds and game execution were not run.
