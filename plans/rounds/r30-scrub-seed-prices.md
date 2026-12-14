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

**Built, not played. One required row, 2 minutes (Longshot 4.1.0 / game 1.1.1).** Private outdoor child
slot 3, one seed, an empty bottle, 10 rupees, Scrub shuffle plus fixed 10. Confirm the mod log loads both
`Enemy_Scrub_Business_Seed.bfevfl.zs` and `Enemy_Scrub_Business_Common.bfevfl.zs` from the intended mod.
Summon, check the Red Potion quote (10, not 30), leave without buying and verify the seed and rupees remain.
Summon again and buy it. Expect 10 → 0 rupees, Red Potion in the bottle, one seed spent and control back.
A heart or small magic jar at 10 alone proves nothing. This row does not certify every stock or fee variant.
