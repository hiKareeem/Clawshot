# Scrub Business Seed prices

Kareem reported unexpectedly high prices at the summoned scrub and asked for the same 10-rupee fee as at
one-time sales (2026-12-13). Provisional maintainer decision: use the existing **Fixed fee**, not a hard-coded
10. Both **Scrub** shuffle and `scrub_prices=fixed` must be on. Then `scrub_price` (0–1000, normally 10)
applies per offer at the summoned shop as well as at the four shuffled one-time sales. Vanilla pricing or
Scrub shuffle off leaves this shop alone, even with a stored fixed amount. No stock or setting changes.

## Static evidence — game 1.1.1

`EventSetting` registers `Enemy_Scrub_Business_Seed_01` in `Enemy_Scrub_Business_Seed`. The summoned actor
is the `seed` instance. Events 103 and 113 initialize the potion slots; eligibility, bottle handling and the
least-stocked item selection (Event28) determine the menu. Four slots draw from these alternatives; they are
not thirteen simultaneous offers. The fees are `Price` arguments on the `Variable` dispatch in
`Event/EventFlow/Enemy_Scrub_Business_Seed.bfevfl.zs`, not actor pack defaults. Bundle counts come from
`PouchActorInfo`.

| Offer | Event | Native rupees |
| --- | --- | ---: |
| Bombs (5) | 83 | 35 |
| Deku Sticks (5) | 100 | 40 |
| Deku Nuts (5) | 104 | 20 |
| Deku Seeds (10) | 105 | 15 |
| Arrows (10) | 106 | 20 |
| Bombchus (10) | 107 | 100 |
| Deku Shield | 108 | 40 |
| Red Potion refill | 109 | 30 |
| Green Potion refill | 110 | 30 |
| Bugs | 59 | 30 |
| Small magic jar | 80 | 10 |
| Recovery Heart | 66 | 10 |
| Recovery Hearts (3) | 74 | 20 |

In `Enemy_Scrub_Business_Common`, `SimpleShopSub_Scrub_Business_Seed_Consume` and its `Bottle` counterpart
set `SimpleShop_Price` from `Price` (81/82), show the offer (76/77) and query funds against `Price`
(54/50). All 13 seller labels in `EventFlowMsg/Enemy_Event` interpolate `SimpleShop_Price` in each of the
16 languages checked. Common 2/3 pass that variable to `Dm_SY_GetInEvent`, whose events 193/436 subtract
it on the respective purchase paths. Static inference: a single caller edit per offer keeps the quote,
funds gate and debit in sync. No localized text replacement or shared payment edit is needed. In particular,
Common 124 sells the seed itself for 30; neither that sale nor placed repeat vendors receive the discount.

## Logic and tracker

`Scrub Business Seed` is a normal item, not a rule input or a guaranteed refill. There is no summoned
purchase check. [Scrub logic](../../src/clawshot/patch/scrubs.py) supplies wallet requirements for the four
saved sales only; the [shared world](../../src/clawshot/patch/logic_world.py) uses them in both searches.
[Tracker](../../src/clawshot/tracker/logic.py) saved-rupee thresholds for shop refills come from registered
`Shop` slots, not this menu. An expensive custom fee can make summoned supplies unaffordable in play, but
no logic route or tracker threshold assumes access to them.

## Verification and play limit

Synthetic coverage: fees 0, 10, 201 and 1000 on both menu paths and all one-time tiers; restore the prices
and compare the entire synthetic menu, including an unrelated sale. Reject missing, duplicate, added or
changed calls. Compare the vanilla step's Common bytes to the existing writer and check that neither the
unshuffled guard nor vanilla pricing installs a summoned writer. The dump tests cover native tree restoration
and absence of the output file in vanilla mode; dump execution and same-seed base/output folder comparison
are deferred during play. No new resource rule is required.

**Initial hand-row outline, superseded by the played three-minute row below.** Private outdoor child
slot 3, one seed, an empty bottle, 10 rupees, Scrub shuffle plus fixed 10. Confirm the mod log loads both
`Enemy_Scrub_Business_Seed.bfevfl.zs` and `Enemy_Scrub_Business_Common.bfevfl.zs` from the intended mod.
Summon, check the Red Potion quote (10, not 30), leave without buying and verify the seed and rupees remain.
Summon again and buy it. Expect 10 → 0 rupees, Red Potion in the bottle, one seed spent and control back.
A heart or small magic jar at 10 alone proves nothing. This row does not certify every stock or fee variant.

## Played summoned-shop transaction — Longshot 4.1.0

Kareem played the private packet built from
`88a60bc044b453430e3cc3749dc21b2ea105a46f`, with Chest and Scrub shuffled
and the fixed fee set to 10. The native Seed reward was pinned in the
closed Death Mountain Trail chest; only a saved-position relocation was
used in the natural private baseline.

Kareem reported every offered price as 10, declining without spending and
getting the seed back, then using it again and buying the potion for 10,
with the seed consumed. The reported screenshots show Red Potion, three
recovery hearts, five nuts and five sticks; wallet 18 before purchase;
then Red Potion in the bottle and wallet 8.

Read-only copied saves support the transition: after opening the chest,
wallet 18, one Seed and the owned bottle still Empty; after purchase,
wallet 8, no Seed and the same bottle containing Red Potion. The original
unplayed staged save remains separate and is not mistaken for the result.
The played log has 128 RomFS files and explicit own-profile `mods:` load
receipts for both `Enemy_Scrub_Business_Seed.bfevfl.zs` and
`Enemy_Scrub_Business_Common.bfevfl.zs`.

**Row 13: PLAYED PASS** for all visible quotes at 10, cancel preserving the
seed and 18 rupees, the accepted 18-to-8 purchase, the potion in the bottle
and the Seed being spent. This does not certify every possible stock,
other fee, locale, one-time scrub reward or persistence behavior.

The price patch does not select or randomize the stock: its summoned-flow
delta is only the 13 dispatched `Price` arguments. Native Event103 puts
Red Potion in the first slot on each summon. The row deliberately has an
owned empty bottle so it can buy that known offer; no packet edit forces
a potion or changes the native menu builder.

## Native offer selection, separate from prices

The summoned flow rebuilds its four temporary item-name slots on every
seed use, before talking. Returning to the choices after a purchase or
decline does not recompute those names. The names are unsaved; this is
not a permanently fixed four-item shop.

- Slot 00 is initialized to Red Potion (Event103).
- Slot 01 starts as Green Potion (Event113). `Bottle_Replace` and
  `MagicCheck` apply the native bottle/magic rules, including three-heart
  and small-magic-jar alternatives. The no-magic private row gives hearts.
- Slot 02 receives the native `EventScrubBusinessWriteGameDataLeastItemName`
  selection; `SetThird` supplies five nuts if it is empty.
- Slot 03 normally becomes five sticks. If slot 02 is already sticks,
  an existing fourth name is retained. If it is empty, the native bottle/letter
  fallback can supply bugs or nuts. Whether the actor action itself
  writes more than slot 02 was not established by the data trace.

The native `ScrubBusinessParam.OverwriteShopItemName` table lists supply
candidates with inventory/age gates. Nuts are always eligible; sticks
are child-only; seeds need a child who has obtained the Slingshot; arrows
need an adult who has obtained the Bow; bombs need first-bag ownership.
Shield eligibility also checks child age, prior ownership and stock.
The exact selector comparison and tie-breaking are engine behavior,
not described by the event call's parameters.

### Bombchus

The candidate table's Bombchu row maps `Item_Bombchu` to
`Shop_BombchuBundle_01`, gated by
`ScrubBusinessSeed_IsSellingBombchu`. The GameData expression is exactly
the saved Bool `IsGet.Item_Bombchu`, with no additional term or negation.
Thus merely owning a Bomb Bag does not qualify this offer: the save must
already have obtained Bombchus. Current stock need not be positive for
that eligibility flag, but actual selection is a separate step.
Row 13's private baseline has that flag false and stock zero, so it
does not qualify for Bombchus.

When the native selector places that offer in the menu, Variable Event72
dispatches to Event107. Its native quote is 100, replaced by the selected
fixed fee by this feature. Funds and pouch-capacity checks remain native;
this trace does not establish every capacity/prerequisite edge.

### Randomness and practical advice

The explicit random queries in the two flows choose dialogue, not stock.
No explicit stock roll was found. That is not proof that the native
selector's internal tie-break is deterministic: its comparison basis
and any internal randomness remain unverified. Clawshot changes neither
that action nor its table, eligibility expressions or slot setup.

For a player seeking Bombchus: first obtain Bombchus elsewhere, then a
new summon can consider them. **Inference:** running low on them or
replenishing other supplies may influence the native selector, suggested
by its “least item” action; no exact threshold, forcing method or
guaranteed reroll was established. Native initialization on another summon
does not mean different offers: the played correction below supersedes
any cancel/resummon reroll advice. Buying nothing returns the seed; any
purchase consumes it.

### Played returned-seed stock observation

Kareem reported that declining, getting the seed back and summoning again
shows the same four offers. The offers changed in his tests only after
a purchase consumed that seed and he used another. This is **PLAYED**,
not a promise of a fresh random menu whenever the initialization runs.

The observation fits deterministic inventory-based selection better than
an independent new random draw. It is not proof of the native comparison
or tie-break: purchase changes inventory and purchase/use state as well
as the seed's lifecycle. Cancel/resummon is not offered as a reroll method.
This closes the relay correction; no stock change or further experiment
is part of this price feature.
