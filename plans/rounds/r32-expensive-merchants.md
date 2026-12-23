# Round 32: expensive merchants

Kareem, 21 December, asked for a way to shuffle the three sellers separately and to lower their prices.
His answer to one group, 50 rupees each, and the discount only on the shuffled purchase was
“Agree on all three, thank you”. The separate decision to keep displaced Recovery Hearts away from
these sellers stands; this change does not add a heart source or grant.

## What changes for the player

Available labels and help:

- **Expensive merchants** — **Follow Gifts and songs** (default), **Normal sales only**, **Shuffle first purchase**.
  “Medigoron, Granny and the Wasteland carpet seller follow Gifts and songs by default. Choose Shuffle first purchase to have each sell one shuffled item even with Gifts and songs off. After that, normal sales resume.”
- **Merchant prices** — **Usual prices** (default), **50 rupees each**.
  “Pay the usual price or 50 rupees for each shuffled purchase from Medigoron, Granny and the Wasteland carpet seller. Normal sales always cost the usual price.”

The first choice works with Gifts and songs off or on. It does not turn on other gifts. An ordinary
Granny refill gives Blue Potion in an existing empty bottle. Only when her sale is shuffled does
one Rupees (5) replace that refill in the pool. A first sale that happens to draw its own item is
still a shuffled purchase. Declining or having too little money does not spend the check. The second
choice does not reduce ordinary prices or change which wallet is needed: all three fit the starting
wallet. The tracker lists the shuffled purchase, not a second check for normal stock.

## The carpet seller's pack

The first attempt with only chests and the three merchants could not place Bombchus (10): none of
the sellers guarantees a Bomb Bag. The round maintainer approved one exception on 21 December:
only when **Shuffle first purchase** is on without Gift or NPC, the carpet seller's **Bombchus (10)**
(`Item_BombchuBundle_Medium`) may go in a **chest that requires a Bomb Bag**. This is not a general
chest approval. D25 is unchanged: even one route without the bag disqualifies the destination.
Nothing here releases the Giant's Knife to chests, the 20-pack, or a shop actor. The same restrictions
apply to supplied placements and replayed settings.

## Evidence and play scope

The settings, CLI, preset and tracker checks cover the three choices with gifts on and off, the
native refill hold, excluded progression, and the single saved purchase. The native checks compare
the price in the offer, the funds check, debit and unchanged repeat branch. The carpet and Medigoron
quotes read the price at runtime. Granny's first quote gets its own message so the original still
quotes 100. A partial song shuffle must not change prices at any of the three.

Automated results against `ae01d560`:

- 385 focused synthetic checks and 21 native checks passed. All 16 message archives kept Granny's
  normal offer alongside the new quote, digging directions and other message edits. The common writer
  raised short size entries and kept the existing larger allocation. Ruff's format and lint checks passed.
- With an unrelated patch step, each seller still got one saved gate and one normal repeat path,
  both when the caller prepared gifts and when the generator prepared them. The new choices are
  keyword-only so existing calls still select the same dungeon item and shop rules.
- At one fixed seed, every relative path and file digest matched: Defaults (149 files), Recommended
  (228), and chests plus songs (178). With the discount explicitly selected but no shuffled sale in
  that partial recipe, only `settings.merchant_prices` and `settings_string` in `spoiler.json` changed.
- A separate chests-only build with the three sellers forced on placed all three sales. The tracker
  read one success flag per seller and showed 50 rupees. The carpet pack landed in a bag-gated chest.
  The binding check is on the actual game actor, not an imported location's original item name.
- Reviewed headless Chrome at 1280 × 720: `vanilla.png`, `shuffle.png` and `affordable.png` in the
  private evidence folder. All three chooser changes returned the selected value.

The following was the original hand plan on independent starts. All five short checks were played on
23 December; the observations and limits are recorded below.

1. Medigoron: decline at 50, buy at 50, save and continue. Look for his normal 200-rupee Knife offer (2 minutes).
2. Granny: buy at 50, save and continue. Buy the 100-rupee Blue Potion in the same bottle (2 minutes).
3. Carpet: buy at 50, save and continue. Buy ordinary Bombchus at 90 (2 minutes).
4. Gifts on, normal sales only: Granny's first sale is the ordinary 100-rupee refill (1 minute).
5. With a Bomb Bag, open the selected chest and check that ten Bombchus arrive and are usable (2 minutes).

These are purchase and grant checks, not evidence for walking to a seller or reaching a chest.

## Played results, 23 December 2026

A community tester played five short checks on Windows, Longshot 4.3.1, game 1.1.1, from prepared,
edited saves, with seeds built from `d378f6814aa73bbea97bddd6c111665deaf3acfa`.
The three-seller recipe selected **Shuffle first purchase** and **50 rupees each** while
**Gifts and songs was off**. The normal-sale recipe selected **Normal sales only**, with
**Gifts and songs on** and the discount still selected. These are the actual decoded recipe choices,
not an inference from the rewards.

| Visit | Report and saved facts |
|---|---|
| Medigoron | Asked for 50; declining kept 50 rupees. Buying gave Ice Arrows and left 0. After saving and going through the title screen, the usual 200-rupee Knife offer returned. |
| Granny | The first purchase gave the Giant's Knife for 50, 150 to 100 rupees, with the bottle still empty. After a save and reload, Blue Potion cost 100 and filled that bottle, leaving 0. |
| Carpet seller | The tester said “all as expected”. The saves went from 140 to 90 rupees with one Piece of Heart, then after a reload from 90 to 0 with ten Bombchus. |
| Ten Bombchus from a chest | “got bombchus and sent 1 off fine”; “10 bombchus and obvi 9 after i sent one”. The chest was open and the saved stock went from 0 to 10 to 9. The item text was not reported. |
| Normal sales only, Gifts and songs on | “as expected”. Granny's first purchase filled the existing bottle with Blue Potion for 100, 100 to 0 rupees, despite the selected discount. |

The 50-rupee shuffled purchases, Medigoron's decline and the ordinary returns above now have play behind
them. They do not establish insufficient-money handling, every reward or capacity, full-stock carpet
purchases, every language, every repeat order, or the approach routes. No whole seed on Longshot 4.3.1
was played; Longshot 4.2 was not tried. The chest visit does not expand the bag-gated ten-pack exception
or admit the twenty-pack.
