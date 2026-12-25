# Kakariko: a passable gate isn't a Letter receipt

**Played report, Longshot 4.x, Clawshot 0.3.17.** Going through the mountain gate as an adult left
it open for the child without showing Zelda's Letter or needing the Lost Woods shortcut. The guard's
saved Bool was still false. A later child observation in Dodongo's Cavern had Fire at `DungeonStart`
without the Letter. That is not a measurement of the step immediately after crossing. The report
doesn't identify the exact load variant or establish a second way to trigger this.

## What moves the shutter (game 1.1.1, e0f3ccfa)

Read from the supported dump, not an execution trace. The [earlier census](r20-open.md) and
[forward guards](r14-steps.md#native-writers-and-decisions) distinguish the steps from the separate Bool.

1. In `Banc/KakarikoVillage`, the static adult (11870905000943398933), alternate adult
   (9988344133013236459) and child (6616177365682750699) `FieldAndDungeonEntranceEventRequestActor`
   variants lead to `MountainTrail_KakarikoSide`. `Common_FieldDungeonEntranceSet_bad1` nodes 0–2
   request the event on player contact with the exit area. No age, item or Fire test in this graph;
   only the child map has the two shutter actors. The initializer is `DeathMountainTrail_Arrive`,
   keyed by `HavePlayedEvent.Dm_DeathMtTrail_0000` (intro not yet played).
2. `RSDB/EventSetting.Product.111` resolves that entry to `Dm_SY_BancChangeArrive`: Event40,
   Event36 plays `Dm_DeathMtTrail_0000`, Event28 calls `Get_StoneOfFire_DeathMtTrailIn`.
   Despite the name, **Event156 writes `DeathMtTrailNpc`**, not `DeathMtTrailIn`. No age check.
   Ordinary arrival `_DeathMountainTrail_01` sets origin flags and runs the camera, not the quest
   write. Trail → Kakariko has a different initializer; Goron City, Crater and Cavern → Trail lack
   this initializer. No credit just for being on the mountain.
3. The native step call has no comparison with current progress. Don't assume the engine clamps it.
   Since 0.2.1 (`542d4ced`), [darunia.py](../../src/clawshot/patch/darunia.py) skips Event156 when
   Fire is already strictly later; equality can repeat the same value. This is forward-only in those
   seeds even for a late first visit. No change to any writer here.
4. **Tracker receipt for `Adult Kakariko Gate Crossing`: `Step_Get_StoneOfFire` at or after
   `DeathMtTrailIn` in native enum order**, not numerical hash order. GameDataList Product.110,
   hash 268612710, reset 8, save 0. `KakarikoVillageNpc` (2) and `KakarikoVillageLetter` (3) are
   below the boundary. `KakarikoVillage_Child_OpenGate_Prefab_1fcc` node 2 tests **before**
   `DeathMtTrailIn` (4) for shutter 12026576868161567636; `...GateClose_Prefab_6b8b` node 2 tests
   **after** `KakarikoVillageLetter` for 4581682640851705628. `DeathMtTrailNpc` (5), `DungeonStart`
   (17) and `Complete` (20) all qualify. This proves shutter state by the same predicates, not who
   opened it. Don't use a last-arrival flag, infer Letter delivery, or interpret an unknown step as open.
   The report establishes which state permits passage; the module names alone don't.

## Can the child still give the Letter?

**The files say yes; a late hand-in after this crossing hasn't been played.** The exact Fire
participant schedules at 2 and 3 replace `OnPlayerTalk` and `OnNearPlayer`, not item presentation.
Both inherit the common Soldier003 schedule; the common and mask schedules also have Talk/Near.
The child guard (5406435479910806156) has no Presence condition. `KakarikoVillage_Child_Prefab_18c7`
node 0 has a damage reset, not a Fire creation test. The actor pack's GameParameterTable binds its
own `ShowItemReplaceEventParam`: the Letter row's only invalidating flag is
`Npc_Hylia_Soldier_003_GateOpen` (428444948). EventSetting maps `ShowItem_ZeldaLetter` to
`Npc_Hylia_Soldier_003`, independently of which Talk the guard would give.

Event7 plays `Dm_Kakariko_0010` (Event18 sets the Bool); Soldier Event3 also sets it, Event57 removes
the Letter, Event129 calls the Fire tail. Only there does Event152 target `DeathMtTrailIn`; the
forward guard skips a regression, retaining Event88's notice. [Child trade items](../../src/clawshot/patch/trade_child.py)
checks actual Letter stock and the unspent Bool at entry and guards the step write separately.
It doesn't require Fire to be at 2 or 3 to show the Letter. Native item dispatch and the cutscene
with an already-open shutter are the untested parts.

**Release risk if that dispatch fails:** losing the Letter interaction could lock the Mask Shop chain.
`Market_Child_Static` puts the Bool directly on the Presence of the actual mask seller
`Npc_Hylia_023_Shop_Child` (7999639835085697318). A door opening isn't proof of a sale: module
`Market_Child_Prefab_7c39` also allows entry when the flag is false. Check the Keaton loan, not the
Bazaar's shield discount. See [mask stock](r30-trade-anywhere.md#child-hatch-talon-and-the-later-mask-shop).

- Gift shuffle can put required progression at **Deku Theater Skull Mask** or **Deku Theater Mask of
  Truth**. The two and **Market Lost Dog** are swap classes already in 0.1.1 (`f89e9dd6`). A truly
  missed required reward without an alternative could make that playthrough unfinishable. Not a
  confirmed failure on any release. Chest-only Defaults don't move progression onto these gifts;
  Recommended includes Gift. A check excluded from progression cannot be the required placement.
- [Richard](r21-npcs.md) used the same native Bool **through 0.3.12**; logic explicitly required it
  from 0.2.6 (`f426b949`). Since **0.3.13** (`219091f0`), [his own patch](../../src/clawshot/patch/richard.py)
  replaces the quest dependency and three population reads in every seed. His night/clock gate remains,
  not the Letter. [Played evidence](r30-overview.md#0313). No Richard regression from this route today.
- Child trade items (0.3.14–0.3.17 and this base; needs Chest + Gift) makes adult-before-Letter
  especially relevant because Zelda can give something else. With trade off the player can carry
  the Letter past the guard without showing it. Open or song-only Door makes early adult access
  easier, but the static question applies to **any** route advancing Fire before hand-in, not just
  these settings or a specific runtime. Before 0.2.1 the explicit rollback guard wasn't present.

## Other story effects

The write passes the two guard conversations, changes Soldier001 Event18 and Navi `NpcKakariko002`
predicates, and selects the Trail Goron007 child participant (his Event47 can then advance to
`GoronCityIn`). It neither grants nor skips that conversation's later targets. It doesn't write:

- **Goron City or Darunia:** the city introduction has its own Event34 → Fire Event62/51, which can
  advance through `GoronCityIn` to `GoronCityDarniaroomNpcTalk01`. Since 0.3.17 the
  [adult rolling scene](r32-rolling-goron.md) leaves that introduction for the child. Lullaby at
  the door, the meeting, Saria's Song and the dance are later; the gift uses its own
  `HavePlayedEvent.Dm_Goron_0030` receipt, not the Trail step.
- **Impa or the clock:** every Door mode still needs the real send-off. DoorOfTime Event62's early
  Fire write is guarded independently of its Step02 continuation. Repeat Water-guide Impa tests
  Fire completion and Water Ready, not the Trail introduction.
- **Cavern or Bombchu Shop:** `DeathMountainTrail_Child_Prefab_ffa7` nodes 7/9/10/11/12 → 8
  independently set `DungeonStart` on boulder death/clear while earlier, including without a dance.
  That's a later writer, not the crossing. Boss appearance, defeat and blue-warp completion remain
  separate. Market Bombchu Shop still tests Fire **Complete** plus night; the Bag-based retail bomb
  and Bowling changes are [different gates](r30-story-gates.md). No further mandatory child reward
  cutoff found at the crossing boundary. Not an end-to-end play claim.

## Logic and seed impact

The [remake override](../../src/clawshot/data/world/remake/child_kakariko.toml) credits the **available
outbound trip** at adult Kakariko: the adult gate edge and the onward edge to Death Mountain are
unconditional for that age. Only the two physical passage rules consume it. Return through the same
shutter is inferred, not another trigger. The root and village Letter events and both storefront
recipes stay separate. Neither a child on the Trail nor an isolated adult arrival there earns it.

Public starts are child-only; adult start is a synthetic control. The event is unavailable to the
pre-pull child. Normal return needs Forest completion and the pedestal; free travel still needs the
pull. Paired entrances can swap Forest/Fire, not the Kakariko exit; the return route can change.
Open and song-only still require the courtyard and Field arrival; closed still requires the song,
instrument and stones (Time ocarina with shuffled dungeon rewards).

**Prediction, not measured:** no placement change expected for Defaults or Recommended, including
paired. With trade off the required courtyard already supplies the fixed Letter. With Child trade
items, collecting the Cucco and finishing the courtyard needn't supply the Letter. After return the
child can now reach mountain checks without it. Placements or sphere ordering for the same number
can change, especially with an early Door and free travel. Closed vanilla usually needs a prior
child cavern route; shuffled rewards change that premise, and assumed-fill inventories needn't match
play order. No blanket parity claim. Existing mods and saves don't change. A maintainer comparison
against `267abb86` is queued, not run here.

## Stick evidence only

Played report, Longshot 4.x, Clawshot 0.3.17: child defeated the first pair with three sticks apiece,
Gold Skulltulas with one each, and restocked at a Business Scrub. No named token, vendor or specific
repeat purchase was identified.

- The [lower fight exit](../../src/clawshot/data/world/remake/adult_dodongos_cavern.toml) and
  [room 5 chest](../../src/clawshot/data/world/remake/extra_dodongo_cavern.toml) already accept child
  `Sticks`. So do the upper fight and chest, not played in this report; the eye switches are separate.
  `can_child_attack` and the nearby lower-side Gold Skulltula accept sticks. One is consistent for
  a reachable target; this doesn't test ranged kills, retrieval, hours or all token routes.
- **Looser on supply:** [Sticks](../../src/clawshot/data/shops.toml) is a yes/no capability. One held
  stick suffices in Tracker and a single source suffices in search, not six; no spending across kills
  or the later torches. Even the shuffled `Deku Stick (1)` is physically a bundle of **three**, not six.
  [Pots](r21-sticks.md) aren't counted. The played number isn't a proven minimum.
- **No unconditional pre-fight repurchase.** Stock Kokiri sells one for 10 or five for 40; shuffled
  shelves can move. The [summoned scrub](r30-scrub-seed-prices.md) needs a seed and isn't guaranteed
  by logic. The placed cavern seller 7388739057158296701 is in **room 7**, behind the first fight on
  this route and a cracked wall. `DodongoCavern_Level_Room_07_Prefab_baf6` nodes 2 and 6 → 3 → 4/5
  set `ScrubBusiness_ForcedSellingSticks` precisely for a child in room 7. Common Event335 →
  `Enemy_Scrub_Business_DlyingUp` → Event337 calls Seed `SetFourth`: Events186/187/188 put five
  sticks in the second slot unless already first. Common Event170 asks 40; this is a repeat menu,
  not a shuffled one-time reward. Funds, stock checks and access still matter. In particular Common
  `CanBuy_Check` Events346/350 route stick offers to Event351's **nut** capacity query in the
  post-purchase menu check; the sale itself tests the offered actor. Not proof that a second purchase
  always works. No combat, stock, vendor or tracker edits here.

## One proposed row, not built or played (5 minutes)

Use a private adjusted copy of the library **adult-kakariko-windmill-music-man**, slot 3, game 1.1.1,
Longshot 4.x, open Door, free return, Chest + Gift and Child trade items. Keep Prelude and the
instrument. Stage Fire at `KakarikoVillageNpc`, Trail intro unplayed, guard Bool false, Letter held
but never shown, no previous mask loan, daytime. Confirm the mod log loads `Get_StoneOfFire` and the
Soldier003 flow. Don't use an advanced unadjusted library save.

1. Walk uphill as adult from the village onto the Trail. Stop at the title, before the boulder or
   city. Save: expect `DeathMtTrailNpc`, Bool still false.
2. Prelude back, return to childhood and go to the guard. Check the passage is open **before** showing
   the Letter. Select it on the quick strip and show it. Expect the reading scene, Letter consumed,
   Bool true, no Fire rollback. A missing prompt or stalled scene is a failure.
3. Visit the Market by day. Confirm the **seller offers the Keaton Mask**. A door alone doesn't pass.

## Verification boundary

Read the native placements, EventSetting, schedules, actor parameters and flows; matched relevant
AINB cache entries by native file SHA-256. Static TOML parsing matched both `was` values and the
single added alternative on each edge; Python syntax parsed. [Focused regressions](../../tests/test_adult_gate.py)
cover both directions and ages, all three Doors, off/swapped entrances, native/free return, both trade
modes, the separate shop and isolated Trail arrivals. The child-only descent starts with `Met Child Zelda`
and `Time Flows` but no Letter. It catches two incorrect widenings: letting `Met Child Zelda` alone open
`Kak Behind Gate` → `Kakariko Village`, or awarding `Adult Kakariko Gate Crossing` just for reaching
the Trail as a child. Supplying the prior crossing then opens the return without crediting the Letter.

The initial player-game check blocked execution. With a clear check after the review addition,
`CLAWSHOT_WORKERS=1 uv run --with pytest-xdist pytest -n 2 tests/test_adult_gate.py tests/test_trade_settings.py tests/test_tracker_boss_gate.py tests/test_world_remake.py tests/test_settings_native_logic.py -q`
passed **873 tests** with dump variables unset, including all 16 gate cases.
`uv run ruff format --check tests/test_adult_gate.py` and `uv run ruff check tests/test_adult_gate.py`
both passed. No full suite, dump tier, placement run or game launch here. The tracker receipt belongs
to the separate tracker change.
