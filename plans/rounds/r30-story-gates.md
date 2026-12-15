# Round 30: retail bombs, Bombchu Bowling and Richard story gates

Base: `1a30b6f2` (0.3.12). The tracker boss-gate changes are on a separate branch and are not included here.
Kareem approved all three always-on changes on 13 December 2026: bag-owned retail bombs, bag-owned Bowling,
and Richard's quest without a Letter or mountain-gate prerequisite. No new setting.

The early status and checklists below predate the [played results](#played-results).

## A. Retail bombs: implemented, not played

A player who owns any Bomb Bag tier can buy bombs from an accessible regular shop shelf before completing
Dodongo's Cavern. The native price, money and remaining-capacity decisions still apply. With no bag, the sale is
refused even after the Fire Stone quest is complete. Bombchu purchasing and access to shops themselves are unchanged.
This does not fix the separate first-progressive-Bomb-Bag grant problem.

### Native contracts and changes

- `Event/EventFlow/DisplayShop.bfevfl.zs`: `Event318` classifies the selected item; case 4 reaches `Event327`.
  That event formerly read `Get_StoneOfFire_IsCompleted_Exp` before the native funds (`Event310`) and pouch-capacity
  (`Event303`) checks. The supplied value `580975620` is `DungeonStart` in the native `Step_Get_StoneOfFire` enum;
  `Complete` is `1275749364`. This explains the reported refusal, independently of the duplicate bag entries.
- `Event327` and the matching stock-reaction gate `Event372` now test current pouch possession of Small, Medium or
  Large Bomb Bag, using the already-bound native `PouchSystemActor.EventQueryIsExistInPouch` with `Num=1`.
  The eligible native continuations are retained. No quest, item-history or capacity value is written.
  A bagless buyer sees the new bag requirement, not the old Bazaar/Goron story about unavailable bomb production.
  The purchase refusal explicitly names our added Kokiri label without seller-name redirection.
  Stock refusal keeps the native `OutOfStock_Talk`, both sellers' SelectBomb writes, emotion/animation cleanup
  and shop-return continuation. Only its first/repeat message arguments change. The same label is added to
  both child/adult Market and Goron message members so native speaker redirection still resolves correctly.
  Native funds/full-capacity explanations stay. New English requirements are included in every language archive.
- `Pack/Actor/Npc_Hylia_018_Shop_Child.pack.zs` contains the Market Bazaar's additional Fire-completion stock
  release. The adult Bazaar pack also contains this inherited ShopParam member, although its adult override
  disables that release. Only this Fire-specific release condition is removed from both packs; other release,
  stock, price and unrelated pack data remain. A different item shuffled onto the original bomb shelf is not
  given a new bag restriction.
- The transform group is composed in every seed, including unshuffled shops. Thus default output changes; this
  is not byte-identical to 0.3.12. No version bump, publishing, native build or staging of these changes occurred.

Implementation: [story-gate patch](../../src/clawshot/patch/story_gates.py),
[always-on composition](../../src/clawshot/patch/__init__.py).

### Logic follows the sold item

[Shop data](../../src/clawshot/data/shops.toml) no longer requires King Dodongo for the original Market Bazaar
bomb shelf. All four bomb bundle purchase rules require `Bomb_Bag`; display aliases inherit the same requirement.
It follows the placed shop item, not the original destination's vanilla stock. A non-bomb item on that Bazaar
shelf therefore needs neither a bag nor completion of Dodongo's Cavern.

The [shop loader](../../src/clawshot/world/shops.py) supplies these data rules to the
[world compiler](../../src/clawshot/world/load.py). The
[collection search](../../src/clawshot/world/search.py) combines a purchase rule with the destination's access and
wallet-price rule for the actual placed item. Its count dependencies participate in waking deferred purchases.
Ordinary counter reachability remains separate from purchasing an identified item. Bombchus, non-shop ammo,
shop entrances, and the separate bomb-use/lifting rules are not changed.

### A milestone verification

- Ruff format check and Ruff lint: passed for the eight changed Python files.
- Focused synthetic pytest after the final refusal-text change: **111 passed**, with `-n 1`,
  `CLAWSHOT_WORKERS=1`, and all three dump variables unset.
  The initial direct-Python invocation could not collect because pytest-xdist was absent; the round's
  `uv run --with pytest-xdist pytest` command supplied it and passed.
- [New synthetic regressions](../../tests/test_story_gates.py): fourteen test functions, including parameterized cases,
  cover refusal-message resolution at a different seller and preservation of native messages, as well as all
  bag tiers, no bag even with completed story, native insufficient-funds/full/partial-capacity results, unchanged
  Bombchu results, stock reactions, both Bazaar packs and inheritance, non-bomb replacements, moved bomb bundles
  and aliases, every original Bazaar/Goron bomb shelf, wallet tiers and deferred purchase wake-up.
- Existing coverage: [shops](../../tests/test_shops.py), [search](../../tests/test_world_search.py),
  [fixed tiers](../../tests/test_world_tiers.py), and focused purchase/release/helper cases from
  [shop logic](../../tests/test_shop_logic.py) and [shop settings](../../tests/test_shop_settings.py).
- No full suite, dump-tier run, private/native seed build, game, lock or staging. Native resources were read only;
  native patch/compile and game loading remain unproved. The synthetic runner supplies native purchase/capacity
  query results; it is not an engine emulator.

Exact focused selection:

```sh
uv run --with pytest-xdist pytest -n 1 -m 'not dump' -q \
  tests/test_story_gates.py tests/test_shops.py tests/test_world_search.py tests/test_world_tiers.py \
  tests/test_shop_logic.py::test_actual_shields_unlock_their_child_and_adult_rules \
  tests/test_shop_logic.py::test_vanilla_shield_is_bought_and_shop_shuffle_puts_actual_shield_in_pool \
  tests/test_shop_logic.py::test_prices_require_remake_wallet_capacity \
  tests/test_shop_logic.py::test_kokiri_short_stock_and_bombchu_release_gates \
  tests/test_shop_logic.py::test_bazaar_loses_story_release_but_blue_fire_keeps_its_gate \
  tests/test_shop_logic.py::test_tunic_destinations_need_adult_shop_access_and_market_stays_child_only \
  tests/test_shop_logic.py::test_bought_refills_do_not_supply_a_bottle \
  tests/test_shop_logic.py::test_other_bought_item_helpers_read_normal_inventory_or_native_bundle \
  tests/test_shop_logic.py::test_bombchu_refill_capability_needs_its_bag \
  tests/test_shop_settings.py::test_partial_prices_do_not_discount_unshuffled_tunic_or_open_release_gates
```

## B. Bombchu Bowling: implemented, not played

Native `Event/EventFlow/MiniGame_BombchuBowling.bfevfl.zs` `Event137` reads the same
`Get_StoneOfFire_IsCompleted_Exp`. False reaches the closed/recent-talk branch (`Event178`); true reaches the
normal game/prize branch (`Event297`). The Challenge table's Bowling row has no `DependFlagName`.
`Event104` lends ten Bombchus via `EventPlayerSetItemForMiniGame`. Native fee checks `Event39`, `Event51` and
`Event117` each ask for ten rupees.

The [remake Market rules](../../src/clawshot/data/world/remake/child_market.toml) now require only `Bomb_Bag`
for all four Bowling checks. King Dodongo, owned explosives, personal Bombchu stock and lift strength are not
admission requirements. Child room access and native ten-rupee payment remain.

Public OoTR documentation only, not source inspection:

- The current [Readme, Add Bombchu Bag and Drops](https://wiki.ootrandomizer.com/index.php?title=Readme)
  says that option off requires a Bomb Bag for Bowling. With it on, acquiring the Bombchu Bag unlocks Bowling
  unless a Bomb Bag has already done so.
- The [Logic page, Bombchu Bowling](https://wiki.ootrandomizer.com/index.php/Logic#Vanilla_Mechanics_Changed_by_Randomizer)
  describes the older pack-in-logic versus Bomb-Bag condition. The current Readme is the clearer source for the
  current bag option. Neither document proves remake behavior.

**Approved implementation:** `Event137` now checks current possession of any of the three bag tiers.
Its eligible continuation remains `Event297`. Without a bag, `Event182` gives our bag requirement and ends;
the old recent-talk choice and its Goron-delivery explanation are not used. The fee, ten borrowed Bombchus,
game rules, shuffled first/second payouts and native repeat behavior are untouched.
The new English requirement is added alongside the retail line in every language archive, without replacing
native messages. Loose Bombchus alone do not admit the player: the remake's separately played bag dependency
is recorded in [Bombchu rules](../../src/clawshot/data/world/remake/bombchus.toml).

[Bowling regressions](../../tests/test_story_bowling.py) exercise all bag tiers before story completion,
bagless refusal even with story completion or loose Bombchus, zero bag stock, insufficient money, retained
fee/loan/prize operations, resolved refusal text and all four logic rules. These use an invented flow, not
an engine emulator. Native compilation and the actual minigame remain unproved.

## C. Richard: isolated no-Letter unlock, not played

These are different quests with a shared prerequisite, not a dog reward that opens the mountain.

- Native `Npc_Hylia_Soldier_003`, entry `ShowItem_ZeldaLetter`, `Event3`, and `Dm_Kakariko_0010` `Event18` set
  `Npc_Hylia_Soldier_003_GateOpen`: the guard reads Zelda's Letter and opens the mountain gate.
- The native `Challenge.Product.111` Richard row uses that flag as `DependFlagName`. Richard's challenge has
  Ready and Step01 participant schedules for his owner and the dog.
- The existing [Richard source audit](r21-npcs.md) identifies both population modules:
  `HrlMarket_Child_Dog_Prefab_7574` node 2 supplies the roaming-dog gate. In `Market_Child_Prefab_f3a2`, node 7
  controls the owner's quest interaction areas and node 14 controls removal of her ordinary pet.
  All three read the mountain flag. Changing only the dogs would leave the quest-giver's search schedule locked.
- Native `SubEvent_FindRichard` `Event16` hands over the reward; `Event32` completes Richard's own challenge.
  Neither opens Kakariko's gate. The source/repeat distinction is already recorded in
  [gift rules](../../src/clawshot/patch/gift_rules.toml).
- The owner's default schedule has no direct mountain read: its night Action2 is inside her back-alley house.
  Activating the Richard Challenge's Ready/Step01 participant schedules instead selects her normal quest
  Action3 in the square from 19:00. Richard's Ready schedule roams the back alley from 21:00 to 05:00.

**Approved implementation:** [Richard's patch](../../src/clawshot/patch/richard.py) adds
`Clawshot.RichardReady`, an unsaved Bool defaulting to true, and makes only Richard's Challenge dependency
and the three population reads use it. No Letter check, mountain write or forced quest step is introduced.
AllData's offset and size grow by one eight-byte pair because even an unsaved Bool occupies that table;
the named save-file tables and every existing quest/inventory/mountain default remain unchanged.

The two module edits replace only the flag-name string slot, at the same byte length, after checking each
native fingerprint and every expected reference. Native nodes, links, schedules, revival/random selection,
first reward and repeat handling remain unchanged. Their original resource allocations are retained through
the existing `BuiltFile` path; no unverified general AINB size formula is introduced.

| Native module | SHA-256 | Rebound string-default offsets |
|---|---|---|
| `HrlMarket_Child_Dog_Prefab_7574` | `a570629fe595bcfc4d00724596b6ff74bbc812030e6e0f7225d6a17a52cbd11a` | `0x2420` |
| `Market_Child_Prefab_f3a2` | `3cb51dd7e20e9dc7e00b280d20f72f8941977468ee36efa2df8768b3edceb0eb` | `0x2438`, `0x2478` |

The previously decoded inventory was checked against current native bytes by these fingerprints. No
third-party decoder code was copied. Native files were read only; no game data or decoded fixture is committed.

`Market Lost Dog` retains child/night/`Time Flows` and drops only the mountain prerequisite.
Player directions and the Richard paragraph in [logic](../../docs/logic.md) match; Cojiro/Epona remain unchanged.
[Synthetic regressions](../../tests/test_richard.py) cover the true unsaved dependency, typed hash collisions,
AllData accounting, unchanged original flags/per-file tables, retained Challenge participants/steps/rewards,
all three module references, same-size preservation, changed-source refusal and night/clock/age logic.
They do not prove that the native quest manager activates the owner's schedule in game; that is the C hand row.

## Proposed hand rows

These are plans, not prepared packets, staged saves or played results. Native compilation and isolated stager
inputs require a later GO. Full plan: **15 minutes**. All three changes are approved; none has been played.

| Row | Minutes | State and observation |
|---|---:|---|
| A1 | 2 | Child, Fire quest incomplete, Small Bag empty, no strength: buy bombs in a shuffled Kokiri shelf and original Market Bazaar shelf; normal charge, five bombs, no quest advance; re-enter/continue. |
| A2 | 2 | Medium and Large Bag arms: Goron and adult Bazaar stock/purchase before Fire completion; correct refill/capacity and fee, no story completion. |
| A3 | 2 | No bag, insufficient money and full bag still refuse without charging; Bombchu purchase follows its previous behavior. |
| B | 5 | Pre-Dodongo bag admission with no personal Bombchus/strength, no-bag refusal, ten-rupee fee and ten borrowed Bombchus; first two shuffled wins, repeat and continue. |
| C | 4 | No Letter, mountain closed, clock running: at night after21:00 Richard roams and the owner waits in the square; turn-in pays once, save/continue and repeat work, mountain stays closed. |

If time is reduced, defer C first, then B. Keep A's negative purchase controls.

## Initial A+B+C verification before review repairs

- After the final code change: focused Ruff format check and Ruff lint passed for all thirteen changed
  Python files.
- The A selection above plus the seven targets below passed: **172 tests in 19.74 seconds**, single worker
  (`-n 1`), `CLAWSHOT_WORKERS=1`, all three dump variables unset, BelowNormal and windowless.
  The fresh process check found no Longshot/Hookshot process before the run.
- Additional targets: `tests/test_story_bowling.py`, `tests/test_richard.py`, `tests/test_world_clock.py`,
  `tests/test_names.py`, `tests/test_tracker_name_wording.py`,
  `tests/test_world_remake.py::test_night_comes_only_after_meeting_zelda`, and
  `tests/test_world_remake.py::test_richard_needs_no_letter_or_mountain_gate_and_cojiro_still_waits_for_epona`.
- Exact day/night assertions use the existing time-aware compiler policy; no normal settings default changed.
- No full suite, dump tier, native/seed build, game, lock or staging was run for A+B+C.
  Native compilation/allocation, actual shop and minigame behavior, and Richard's in-game relocation remain
  unproved. The separate prepared Bomb Bag diagnostic does not contain or prove these story-gate changes.

## Review repairs

- The ShopParam allocation guard accepts only pruning the audited SoldOutGameData /
  IsCheckSoldOutGameData pair, removing the Release map only if it is then empty. Other Release deletions,
  added keys, changed retained values, structural edits and growing discount lists still require a checked
  allocation formula. This composes the Bazaar release change with stock/price shuffling.
- Stock admission retains Event372's native failure continuation. Event21/26 still call the original
  `OutOfStock_Talk`; Event141's seller SelectBomb writes, emotion/animation restoration and the return to the
  shop UI remain native. First/repeat explanations use the added label in all four child/adult Market/Goron
  message members; the shared helper and other item explanations are not rewritten.
- [Working-set identifiers](../../src/clawshot/pack/resources.toml) now include exactly the Challenge table
  and both Richard modules. The new [working-set proof](../../tests/test_story_gates_working_set_dump.py)
  resolves the production manifest against real folder/NUP indexes, materializes only six required inputs,
  compares their bytes with the read-only source and consumes them without a fallback RomFS.
- All three factory calls have explicit writer declarations. Native witnesses cover the shared GameData,
  Bowling, Bazaar packs and fourteen language-archive peers, plus the sole Richard/DisplayShop resources and
  derived size-table output. Both story flow writers are required by each production event-dependency recipe.
- [Native write/lifecycle proofs](../../tests/test_story_gates_dump.py) exercise the real writer without seed
  generation and compare stock flags/cleanup with the original flow for both ages and first/repeat visits.
  They stop at the unchanged shop-UI return call, not at a fabricated completion of the interactive shop.
- The first native write reached a further unsupported generic size formula for the Challenge table.
  Its audited edit changes one dependency string in the same 45 rows: 67,496 bytes become 67,488, inside the
  native 67,784-byte allocation. Like the two modules, the table now uses a validated non-growing `BuiltFile`;
  its compressed bytes read back and its original allocation is retained. No general RSDB formula or
  unsupported-type fallback is added. The cache and final-writer tests consume this same production path.

## Review repair verification

- Final focused synthetic run: **239 passed in 14.86 seconds**, `-n 2`, `CLAWSHOT_WORKERS=1`.
  Scoped Ruff format check and Ruff lint passed for all 21 Python files.
- **20 unique native cases passed** with all three dump inputs set, `-n 2`, one Clawshot worker:
  nine final-writer/stock-lifecycle cases; two folder/NUP working-set cases; two shared flow/GameData profiles;
  one language-writer union; two Bazaar compositions; the default production event-dependency recipe;
  one embedded-shop allocation write and two native Kokiri shelf variants.
- The initial native run passed 19 cases and exposed the Challenge formula failure. After that repair,
  all four affected cache/final-writer/production-dependency cases passed in 70.83 seconds; the other sixteen
  cases were unchanged. After narrowing the allocation guard to the exact audited stock-key pair, its final
  real-writer case passed again in 14.41 seconds. No unchanged failing command was rerun.
- The default event-dependency recipe prepares its private seed inside pytest; the standalone native writer
  proof and six-input cache proof generate none. No external packet build, staging, game, whole suite,
  full cache-mode matrix or release gate was run. Native holds ended with zero game processes and released
  their own locks. Actual shop/minigame behavior and Richard relocation still need the 15-minute hand plan.

## Partial-shelf expectation follow-up

The independent expected tree in [the shop settings dump test](../../tests/test_shop_settings_dump.py) now
removes only the native Fire stock condition for both Bazaar slot-five locations. Kakariko's separate adult
override has an unrelated Release map and retains it; the inherited base member is checked explicitly in both
seller packs. No expected stock, price, other release or unselected field is discarded.

The scrub-price branch adds its summoned-shop assertions after the existing scrub flow comparison.
This change stays in the earlier shop-stock section and leaves those scrub assertions/composition unchanged.
No scrub implementation or assertions were imported into this branch.

Verification after the expected-tree change: scoped Ruff format check and lint passed for the one edited
Python file. The requested partial-shelves/fixed-scrub-fees dump test passed: **1 passed in 89.39 seconds**,
`-n 2`, `CLAWSHOT_WORKERS=1`, all three dump inputs set. Its native test process tree was BelowNormal.
The hold released with zero game processes. No full suite, staging or game; the separate scrub-price branch
was inspected for the disjoint shared-test hunk, not merged or rerun here.

## Integration assertion follow-up

- [Stock guidance](../../tests/test_tracker_stock.py) now explicitly asserts that Market Bazaar's bomb shelf
  has no Fire-quest stock helper. The Bombchu Shop's unchanged King Dodongo guidance remains covered.
- [Default fast-start output](../../tests/test_patch_fast_start_dump.py) accounts for exactly the one
  Richard readiness Bool: true, reset zero, unsaved. Only its eight-byte increases to AllDataSaveOffset
  and AllDataSaveSize are normalized; the full remaining GameData tree must still match.
- After both assertion edits, scoped Ruff format and lint checks succeeded for the two files.
  Both requested pytest commands returned zero: the stock file with one worker and the native default
  fast-start file with two workers, one Clawshot worker and all three dump inputs. The runner did not
  retain child stdout, so no individual case counts are claimed for this follow-up.
- The single serialized hold ended with zero game processes and released its own lock. No external hand
  packet build, staging, game or full gate was run for this follow-up.

## Played results

**14 December 2026 · Longshot 4.1.0.** Kareem played the changes at
`b10fe1fd366c7ff05a134eb3967327d0989aa3a1` and compared the Kokiri Shop and Richard
with the earlier version (`1a30b6f28d47d2cf33ebda06e4227f2cdc47f91a`).

- **Buying bombs.** Before the fix, the Kokiri Shop refused bombs but sold Bombchus. With a bag
  and the fix, Kareem bought five bombs before finishing Dodongo's Cavern. He lacked the rupees
  for a second purchase. Without the Bracelet he couldn't use the bombs, but Bombchus worked.
  In the Market Bazaar with no bag, he saw “You need a Bomb Bag before you can buy bombs.”
  No rupees were taken. With a bag, he filled it to 20 and got “not enough room”. In the Goron
  Shop he reached 30 (“bag is full”) and 40 with the larger bags. This did not cover every shelf,
  another Kokiri purchase or reloading.
- **Bombchu Bowling.** Without a bag: “You need a Bomb Bag to play Bombchu Bowling.” With one he
  could play and won a Blue Rupee. The announcement still described a rupee that “holds 30 bombs”
  and offered the Blue Rupee again. He did not report a second win here; the offer does not prove
  a duplicate payout. See the [later prize text check](r30-bowling-prize.md) for the separate fix.
- **Finding Richard.** With the clock set to 21:00, the owner walked home in the earlier version.
  With the fix she was at the search spot. Kareem found Richard on the left among three white dogs
  in the alley and received the Purple Rupee once, with no repeat. That position is not guaranteed.
  No independent gate check or reload was reported. Accepting another white dog was a
  [separate change](r30-richard-white-dog.md).
