# Player status and play record

This record preserves the former README’s At a glance, Status, in-game checks
and Known issues sections. It is historical evidence, not a replacement for
the current [player guide](https://clawshot.link/) or
[release notes](https://github.com/hiKareeem/Clawshot/releases/latest).
The linked play records retain the scope and limits of each observation.

## At a glance

- **Shuffled now:** chests, shop shelves, NPC gifts and songs, one-time Deku Scrub sales.
- **Optional:** boss Heart Containers, floor Heart Pieces, Gold Skulltulas (requires chests),
  and small keys outside their own dungeon (opt-in **Small keys anywhere**, including the Well floor key).
  Shadow's floor key stays unchanged. **Fortress jail keys** are a separate experimental, default-off option;
  one rescue and its once-only replacement passed on rc.7; on Longshot 3.0.0 (2026-11-21) four keys from four chests,
  all four rescues, the card once and Training Ground entry also passed.
  Experimental **All dungeon items anywhere** also releases maps, compasses and boss keys.
- **Experimental, default off:** dungeon rewards shuffled among their nine usual rewards (Rauru included), and a stones/medallions/rewards-count bridge. First-pull reward delivery and the medallion-count bridge passed in game; this is not a full shuffled playthrough.
- **Experimental:** a Gold Skulltula token-count bridge (`--bridge tokens --bridge-count N`,
  0–100, including chest tokens), and 0–6 Ganon trials remaining (`--trials-count N`, default6).
  Partial trial seeds name the remaining trials in the spoiler, play note and first barrier-view dialogue.
  On Longshot 3.0.0 (2026-11-21) a 16-token bridge stayed shut at 15, opened at 16 and persisted after
  Save/Continue; zero trials' barrier and tower lift passed on an adjusted save copy, not a fresh new game.
  Counts 1 and 2 passed on Longshot 3.0.0 (2026-11-23): count 1 end to end, from a new game and then a castle save
  adjusted to one remaining trial; count 2 for its first trial. Counts 3–5 are built, not played
  ([trials play record](rounds/r20-trials.md), [count 1 and 2 checks](rounds/r21-checks.md)).
- **Not shuffled yet:** cows, pots and crates.
- **Excluded locations:** pick checks by area/search in Settings, or use `--exclude-locations` with exact
  world check names. They never hold progression; impossible lists are refused. [Reference](../docs/settings.md#excluded-locations).

Choose the kinds you want. The UI starts with Recommended; the generator's Defaults shuffle chests
only. Some checks stay unchanged pending in-game tests; the evidence and limits are below.

## Status

**Public test builds, not a finished randomizer.** Seeds are being played and the remake's access
rules are still being checked. Every generated seed must pass the logic search before it is written;
that proves the model, not that every route has been verified in the game.

| Feature | Current evidence and limits |
|---|---|
| Chests | Changed chest rewards work in game. 178 of 184 ordinary chests are shuffled; duplicate/failure copies and repeat rewards stay unchanged. Includes the played Field/Lake routes, four-torch Lake grotto, Valley grottos, Fortress underground, Fountain scarecrow and Well hidden-hole routes; the Well conservatively requires the Lens. |
| Shops | Shuffled native shop items and purchases work in game. Arbitrary major items cannot use a stand-in shelf display. |
| NPC gifts and songs | Gift swaps and Great Fairy once-only rewards work in game, as does the Kokiri shopkeeper's extended gift window. All seven frog checks have passed their in-game experiment. The adult Rolling Goron's and King Zora's tunic gifts are shuffled too; each gave its shuffled item once in game. Not every gift or item combination has been played. |
| One-time Business Scrubs | Four kinds of one-time Deku Scrub sale are enabled; repeat vendors stay unchanged. The adult Mirror Shield purchase that previously froze now finishes. Not every shuffled sale or item/age combination has been played. |
| Boss hearts and floor Heart Pieces | Optional, off by default. The five native floor pickups, Boomerang, Megaton Hammer, both ocarinas and fifteen more fixed equipment/single rewards can replace either kind of heart. Songs can appear if **Gifts and songs** is on and **Song placement** is **Anywhere supported**. The [full floor palette](../docs/settings.md#what-enters-the-shuffle) distinguishes generated pick-up-button bodies from native touch tunics and supplied custom rewards. See the [current pickup plays and limits](world-pickups.md#played-rows) alongside the [earlier integration record](rounds/r22-pr42-integration.md). |
| Freestanding rupees | Experimental `--shuffle ... Rupee`, off in **Defaults** and **Recommended**. All 109 sources / 167 copies have individual remake route bindings; no partial subset. Routes combine played observations and cited native data. The Crater ridge was scouted, not played through; logic requires adult Link with the Goron Tunic, Longshot and a playable Scarecrow's Song. A shuffled rupee spot can hold the floor Heart Piece rewards, plus green, blue and purple rupees; not every source/reward pair was played. [Route qualification](rounds/r24-rupees.md#selected-admission--all-109) and [current pickup plays](world-pickups.md#played-rows). |
| Gold Skulltulas | Optional, off in both presets; requires Chest shuffle. All 100 native sources are admitted, each with its structural check. Generated donors add Fairy Ocarina and songs with songs anywhere; ten songs are accepted by analogy, not individually played. All non-token rewards spin. Other [destination restrictions](../docs/settings.md#what-enters-the-shuffle) remain. |
| 100-token House reward | Separate experimental, default-off option; requires Gift shuffle. Allows progression at the first reward without changing the native repeating payout. [Settings and played evidence](../docs/settings.md#what-enters-the-shuffle). |
| Hints and convenience options | Gossip Stones speak hints without the Mask of Truth by default; this, fast start, the forest option that opens only the exit bridge (`--forest closed_deku`) and 10-rupee Kokiri prices have in-game evidence. |
| Scene handoffs | Lessons use a normal get only with zero stock of both ocarinas; either instrument retains the native lesson, at either age. Saria's separate farewell skip remains experimental and off by default. [Settings and played evidence](../docs/settings.md#scene-handoffs-experimental). |
| Free time travel | Experimental, off by default. Early adult return, the Prelude scene and the corrected first adult arrival have passed in-game checks. |
| Starting inventory | Experimental, empty/off by default: chosen native items, songs, extra hearts, full wallet and maps/compasses for New Game only. Starting copies leave the pool as junk; unsafe choices are refused. One broad New Game start passed on Longshot 3.0.0 (2026-11-21): its items, songs, 6 hearts and 500 rupees worked, Impa's and the Windmill's lessons still played, the Ocarina of Time stayed equipped, and the Master Sword pull and pause maps worked. Other choices are not individually played. [Settings](../docs/settings.md#starting-inventory-experimental). |
| Master Sword shuffle | Experimental, default off; requires Chest shuffle and free time travel. The sword goes to a chest; the pedestal still changes age. [Settings and played evidence](../docs/settings.md#master-sword-shuffle). |

With Gift and Token shuffle (Token is off in both presets), played bottle, Double Defense, Echo Gem and gold-rupee
rewards may also reach Skulltulas. With Gift shuffle, eight gift items may also be found in chests: Light Arrows,
Nayru's Love, Farore's Wind, the Echo Gem, Double Defense, Biggoron's Sword, an empty Bottle and Rupees (200).
Kareem checked each one's model, text and use from a chest on Longshot 3.2.0 (2026-11-25); they still never go
to Scrubs. Fixed Deku Stick (20) and Nut (30) capacity upgrades may go to Scrubs, chests and, with Token shuffle,
Skulltulas: both were played from chests, and both from Skulltulas (the Nut upgrade earlier, on Longshot rc.3).

**Confirmed with Gift shuffle:** Kareem confirmed the first two Bowling rewards and the normal first
prize at both galleries. He also saw the repeat rupee at the child gallery and the third Bowling win.
Later wins retain the usual rupee payouts; the adult gallery repeat was not part of that check
([minigame play records](playtest/answers.md)). Expert galleries stay unshuffled: each perfect
expert win, including the first, pays the usual wallet rupees: Market 30, Kakariko 70.

**In every seed, the Lost Woods ocarina memory game's first won round gives its prize once**, whether
shuffled or the vanilla Heart Piece; later sessions retain native payouts. The separate **Bag bombs without the
Bracelet** option is experimental and off by default; it keeps the Bomb Bag requirement and leaves Bomb Flowers
unchanged. Kareem played both on Longshot 3.2.0 (2026-11-25), including after a reload
([recent checks](#recent-in-game-checks), [play record](rounds/r22-games.md)).

**With Gift shuffle:** the child Market Potion Shop bottle tutorial and Dampé's graveyard
digging prize give shuffled rewards. The shop's corrected swap passed re-entry and shopping
([play records](playtest/answers.md)).

**Great Fairy prices:** keep **Vanilla prices** (the default), or choose **Fixed fee** and set
**Fixed Great Fairy fee** from 0 to 1000 rupees; it starts at 10. The chosen fee applies to all six
fountains, even with **Gifts and songs** off. Zero still asks for an offering. Wallet requirements
follow the fee ([prices and play limits](../docs/settings.md#shops-and-scrub-prices)).

**In every seed, Dampé's first completed paid dig at the instructed spot gives its prize once,
with the correct appearance; normal fees still apply.** He gives directions when the tour starts:
go to the Royal Tomb, face out, and dig just past the middle grave in the first row of seven.
Without Gift shuffle the prize is the vanilla Piece of Heart; an excluded shuffled check gives
its assigned non-progression reward. Other soils and later digs retain ordinary results.
Kareem checked the directions, an unshuffled Piece of Heart and an ordinary result after Save and Continue
on Longshot 4.0.0 (2026-12-08). Earlier Boomerang and Megaton Hammer appearances passed on 4.0.0;
song appearances and the remaining interruption/payment cases are not played ([digging coverage](rounds/r29-digging.md#played-results-on-the-shipped-flow)).

With **Gift** on, **Medigoron, Granny and the Wasteland carpet seller** each sell one shuffled
item once at their normal price, then return to normal sales. Granny refills an existing empty
bottle with Blue Potion for 100 rupees; the carpet seller sells Bombchus; Medigoron sells a
replacement Knife only after it breaks. Granny's Blue Potion is replaced by **Rupees (5)** in
the shuffled pool. Medigoron needs no wallet upgrade. Reach the carpet seller from the Fortress
side with Hover Boots or Longshot, or the existing opt-in Wasteland crossing trick.
Kareem passed the purchases, saved returns and repeat sales on Longshot 3.2.0 (2026-11-27);
the intact-Knife “come back if it breaks” line is not another purchase offer.
[Merchant prices and requirements](../docs/settings.md#gifts-enabled-versus-held).

Expert galleries keep their native repeatable rupee prizes.
With **Gifts and songs**, the House’s one-time rewards are shuffled. The first 100-token reward holds only junk unless its separate option is enabled. Not every threshold or replacement has been played.
The 10- and 40-token reward swaps have been observed; the separate 100-token opt-in also passed
([100-token reward checks](rounds/r19-tokens.md)).
The Door of Time's earlier song-only and open modes passed a first door/sword-pull check.
Both wait for Field-arrival clock state and Zelda/Impa's real send-off. The open-mode gate and
later escape/moat order repair and immediate child-return clock clear passed on Longshot rc.7.
Kareem reports the Hyrule Field day/night clock working as expected in his seeds since then (2026-11-21); the
first-arrival lighting repair has not been checked separately in game. For new seeds; no save-repair or older-seed compatibility guarantee.

Cows remain **research only; nothing shipped** ([cow research](rounds/r19-cows.md)).
Cows, pots and crates are not shuffled. Dungeon reward shuffle is a separate experimental option, off by default; it does not move rewards outside their nine slots.
With reward shuffle on, the closed Door opened with all three Stones owned while Dodongo and Jabu were
unfinished, stayed open, and triggered no escape/moat scene. With only Emerald and Ruby owned, the Door
stayed closed and no opening scene played.
The Light Arrows scene (LACS) and vanilla-bridge logic follow the Shadow/Spirit awakening story,
not owned medallions. This correction is **static event-data evidence only, not played**
([Light Arrows scene research](rounds/r19-lacs.md)).
**Small keys anywhere** puts dungeon chest keys and the Well floor key in supported shuffled chests,
including other dungeons and the overworld. The Well replacement keeps a key-shaped model; leaving it,
recovering it, collecting it once, returning and Continue passed in game. Shadow's floor key always stays in
its usual place, under every setting ([floor-key record](rounds/r19-keys.md)).
**Fortress jail keys** is a separate experimental, default-off switch. After answering Yes to the carpenter
boss, one guard encounter, rescue and 20-rupee drop passed; the drop stayed collected after returning and Continue.
On Longshot 3.0.0 (2026-11-21) the option also passed four keys from four chests, the guards' 20-rupee drops,
all four rescues, the captain's card once and Training Ground entry with its 30-rupee fee
([Fortress play record](rounds/r20-cows.md)). That is not a full playthrough; it stays experimental.
Experimental **All dungeon items anywhere** also releases maps, compasses and boss keys, including
Ganon's Castle's boss key. Map/compass display and a remote boss key opening its door have passed in game.
Defaults and both presets keep every dungeon item home.
A dungeon item found outside its dungeon names that dungeon in its pickup messages
(English in every language); the game's key counters still show only the dungeon you are in. The
played gates cover key chests in and out of dungeons, correct credit, door spending and reloads,
plus presentation on a whole generated anywhere seed. Not every combination or a full
playthrough has been played.
All eight upgrade chains—Hookshot, strength, scale, wallet, bomb bag, quiver,
slingshot bag and magic—are always progressive. Copies are chest-only; the get-item
name/text and grant follow the selected tier, while the rising model stays the base.
On Longshot rc.2 (2026-11-13), Kareem passed Mido's Hookshot→Longshot and Silver→Golden Scale chests, then a
separate-chest retest of every remaining top tier ([progressive-chest record](rounds/r14-progressive.md));
not every collection order or pickup combination has been played.
Experimental [paired dungeon mouths](../docs/settings.md#dungeon-entrances-experimental) are off by default:
**only Forest and Fire can swap**. Their adult front routes, spawns and Save/Continue passed on Longshot 3.2.0;
this is not a full shuffled playthrough. Other entrance shuffle and Archipelago are unsupported.
Use a complete, unmodified supported game dump. Clawshot refuses a swapped front when its required
arrival, start or preload data is missing or changed; this does not verify every game resource.
Forest's native blue warp is Kokiri Forest in paired and entrances-off logic. The game's warp is unchanged.
See [settings and restrictions](https://github.com/hiKareeem/Clawshot/blob/main/docs/settings.md) for the detailed reference.
Evidence: [the roadmap index](https://github.com/hiKareeem/Clawshot/blob/main/plans/00-roadmap.md)
plus the linked play records, and [playtest answers](https://github.com/hiKareeem/Clawshot/blob/main/plans/playtest/answers.md).

### Recent in-game checks

**Longshot 4.0.0 (2026-12-08 and 09):**

- **Great Fairy prices and appearance:** Kareem's visit to Ganondorf's Castle with a fixed fee of
  10 asked for 10 and took 10; a Heart Container arrived without a late card or the false Double
  Defense outline, and control returned. Other fees, fountains and rewards remain unplayed
  ([8 December visit](rounds/r29-fairy-fees.md#human-fixed-10-row--played)).
- **Fortress jail keys (experimental):** Kareem tried the same two pickups in the same order on
  released and repaired versions. The released version ended 20 rupees short; the repaired one
  paid the expected total, with one key held in both. Which pickup lost the 20 rupees is unknown.
  The original report of a reward that never appeared was not reproduced on either version
  ([9 December pair and limits](rounds/r29-fortress-guards.md#played-paired-follow-up--9-december-2026)).

**Longshot 4.0.0 (2026-12-06), a Clawshot test build, not the published 0.3.8 download:**

- **Play and the tracker:** Kareem made a new seed, started it in a window, saved and continued through Play.
  The tracker followed his tested chests. Moving a Longshot 3 seed and Linux Play remain unplayed by hand.
- **After a graphics driver update:** Play asked him to open the Longshot Launcher. After its preparation
  finished and he started the game there once, Play worked again. Clawshot started no build.

**Longshot 4.0.0 (2026-12-07 and 08):**

- **Sheik's first adult arrival:** his Hookshot-area direction fitted its box ([played check](rounds/r29-small-fixes.md#gate-and-play-result)).
- **Great Fairies:** shuffled Heart Container visits passed at the summit, Hyrule Castle,
  Death Mountain Crater and Ganondorf's Castle. The summit's second visit only healed and gave
  sister advice. Ganondorf's Castle showed a false Double Defense outline on that earlier visit;
  the fixed-10 visit on 8 December above did not. Other fountains, rewards and languages are not
  all played ([earlier visits](rounds/r29-fairy-text.md#played-results)).
- **Dungeon-name hints:** one Temple of Time stone named a Small Key's dungeon legibly ([played check](rounds/r29-hint-key-names.md#played-results)).
- **Dampé's dig:** his Royal Tomb directions were readable; the first completed paid dig at the
  instructed spot gave the native Piece of Heart. After Save and Continue, another soil gave an
  ordinary result. Earlier checks also showed the Boomerang and Megaton Hammer correctly ([played results](rounds/r29-digging.md#played-results-on-the-shipped-flow)).


In-game checks are credited to the people who reported them.

**Longshot rc.7 (2026-11-19):**

- **New seeds fix the free child sword on returning from adult.** Kareem passed the return check on Longshot rc.7.
- **Mirror Shield scrub purchase (#33):** the adult purchase finishes instead of leaving Link in the get-item pose.
- **40-token reward (#11):** the shuffled reward check passed; not every House threshold was played.
- **Dungeon map/compass display:** the display check passed, not every source/target combination.
- **Well floor key:** leaving it, recovering it and collecting it once passed; it stayed collected after
  leaving/returning and Continue. Shadow's floor key stays vanilla.
- **Reward shuffle's first pull:** the first sword pull gives the shuffled reward.
- **Medallion-count bridge:** stays shut below the configured count and opens at the count.
- **Owned-Stones Door:** opens with all three Stones while Dodongo/Jabu are unfinished, stays open,
  and triggers no escape/moat scene.
- **Taking the Fairy Ocarina after the Ocarina of Time keeps Time selected in new seeds.** Child and adult checks
  passed, including adult Sun's Song and Continue. Adult Sun's Song also worked with Fairy in the control,
  with Time also owned. The separate lesson-handoff checks are recorded below.
- **Mido still checks sword and shield after an early Zelda visit.** The repaired passage and Deku Tree mouth
  stayed open after reloading in Kareem's check.
- **Dampé will not start a race without Hookshot or Longshot.** The no-Hookshot check faded back in front of
  Dampé, with normal movement and the existing warp back up usable; it did not return Link to the surface.
  Newer seeds do return him to the surface (Longshot 3.2.0, below).
- **Castle owl:** no speech, with a short fly-away retained. Owl skips remain experimental.

**Longshot 3.0.0 stable (2026-11-19/20):**

- **Two-Stone Door refusal:** with Emerald and Ruby owned, the Door stays closed and no opening scene
  plays; the saved state confirms both Stones and the closed Door.
- **Field owls near Kakariko and the Lake approach:** no speech, with a short look-and-fly-away.
- **Summit and Lake travel owls:** a short offer and working flights. These owl skips remain experimental.

**Longshot 3.0.0 stable (2026-11-20):**

- **Morning scene skips:** Minuet gave Boomerang without a lesson; Impa skipped the lesson,
  gave Boomerang and kept the normal Hyrule Field dialogue. Saria gave the correct item text, then
  went straight to Hyrule Field without the farewell movie with `skip_saria_farewell` on.
  Her brief pop-in is cosmetic ([scenes played results](rounds/r19-scenes.md#played-results-and-stock-only-correction--2026-11-20)).
- **Minuet lesson and ocarina stock (14:16):** adult Fairy Ocarina retained the native lesson before Boomerang;
  zero stock of both ocarinas went straight to the normal get. Continue/re-entry was not reported.
  [Minuet play record](rounds/r19-scenes.md#minuet-v2-played-pass-and-accepted-logger-gap).
- **100-token reward (#12):** the first reward gave Hammer at 100 tokens, then the native repeating
  200-rupee gold payout ([100-token reward checks](rounds/r19-tokens.md)).
- **Master Sword shuffle (16:21):** two unowned pulls, River chest acquisition/immediate equip/use,
  and the owned child/adult round trip passed. This is not a full playthrough or finale-refusal check
  ([Master Sword play record](rounds/r19-sword.md#final-acceptance--candidate-v4-played-pass--ready)).

**Longshot 3.0.0 stable (2026-11-22/23):**

- **Ocarinas in chests:** the Fairy Ocarina and the Ocarina of Time show their model and text, in either order.
  The Ocarina of Time stays the one you play, also after Save and Continue.
  Saria's farewell, Zelda's escape and the moat looked as before.
- **Megaton Hammer:** one Hammer hit destroys a ground Beamos. Logic now also counts the adult's Hammer for cracked
  walls, boulders and bomb grottos, which Kareem broke with it in game, and as an adult weapon. King Dodongo, the
  Shadow Temple's skull pots and webs, eye switches, Bomb Flowers and the bosses keep their usual requirements
  ([logic reference](../docs/logic.md)).
- **Ganon's trials:** count 1 end to end and count 2's first trial (see At a glance).
- **Very strong hints:** all ten Gossip Stone texts checked in a new game were correct.
- **Tracker:** ten gift checks read as collected from the game's own records ([Tracker guide](../docs/tracker.md)).

**Longshot 3.2.0 (2026-11-24 to 26):**

- **Dampé:** the no-tool refusal and safe surface return, first race with the Hookshot owned, unopened-chest
  retry, first-to-second race transition, and first-prize recovery on an old save passed (2026-11-24). New seeds
  allow progression in the first chest; the escape-tool requirement remains.
- **Story scenes:** the moat and Saria's farewell each gave exactly one Heart Piece and healed Link at once.
  Talon's table no longer shows milk; declining or losing gives nothing, a win gives the shuffled prize once, and
  he then says later wins have no prize or sells milk for 30 rupees.
- **Skull Kids' memory game:** declining or missing gave nothing; the first win gave the prize, then the Skull Kid
  said there were no more prizes and a later win paid a Blue Rupee. The prize stayed after a reload.
- **Bag bombs without the Bracelet:** with the option on and no Bracelet, bag bombs and the Boomerang worked,
  also after a reload; Bomb Flowers still could not be picked up.
- **Tunic gifts:** the adult Rolling Goron gave Ice Arrows and King Zora the Mirror Shield, each once, in place of
  their tunics; Goron City's doors still opened.
- **Gift items and capacities in chests:** the eight gift items listed under Status, and the Deku Stick and Nut
  capacity upgrades, showed the right model and text and worked from chests. The Stick upgrade also worked from a
  Skulltula: Kareem left its first drop, reset the area and picked up the next one once.
- **Ocarinas handed over by an NPC:** both ocarinas, won at the child Market Shooting Gallery, showed their model
  and text and were owned and selected afterwards. New seeds always build the model these hand-overs need.
- **Mirror Shield:** reflecting a Beamos's beam back at it destroys it; logic counts this
  ([logic reference](../docs/logic.md)).
- **Potion shop:** in Kareem's tests with no potion-shop change, the Kakariko Potion Shop sold a shuffled Deku
  Shield and both tunics. His earlier report of a shield that would not sell there was not reproduced, and no
  potion-shop fix is included (see Known issues).
- **Jabu-Jabu's Compass chest:** opened both with Ruto carried into the room and with her left outside.
- **Lake Hylia tree vines:** the wall that blocks the hook at the upper vines now stays only until you own the
  Longshot, wherever you found it, instead of until the Water Temple's Longshot chest is opened. Always on. On an
  adult save that owned the Longshot but had never opened that chest, the Longshot latched onto the vines and Link
  climbed (Longshot 3.2.0).

**Longshot 3.2.0 (2026-11-29 to 2026-12-01):**

- **Saria's farewell:** she held a single ocarina with shuffled event models on and off. The fix is already
  in 0.3.1; the unmodified game's pre-Gohma double is not a current Clawshot issue
  ([played record](rounds/r24-pr43.md#kareems-tier1-play-report--2026-11-29-longshot320)).
- **Goron City's sign-puzzle grotto:** the short Hookshot reached its platform from the middle platform
  and returned by the posts. New seeds count that adult route; the Time Block is still absent
  ([played crossing](rounds/r25-audit.md)).
- **Training Ground entrance eye:** the short Hookshot triggered the eye and dropped its chest.
  Logic retains the Lens requirement; no other eye is qualified by this check
  ([played scope](rounds/r25-audit.md#gtg-lobby-eye-hs-played-pass-and-dc-closed--2026-12-01)).
- **Ocarina hand-overs:** both instruments worked from Saria's lesson, the moat, Skull Kid, the frogs and
  the adult Lost Woods scrub. The lesson and moat gave text-only grants; the other three showed the
  item-get animation. Finding Fairy after Time kept Time usable
  ([hand-over evidence](rounds/r25-world-pickups.md)).
- **Fast Fortress:** one guard, key and rescue gave the Card; the other cells stayed empty and locked.
  The result survived Save/Continue. Shuffled jail keys, other arrivals and patrol/bridge continuations
  were not separately played ([Fortress scope](../docs/settings.md#gerudo-fortress-carpenters)).
- **Big Poe count 1:** declining, selling one caught Poe and talking again worked; the bottle reward
  did not repeat after Save/Continue. Counts 2–9 have no new play claim
  ([Poe scope](../docs/settings.md#big-poe-count-experimental)).
- **Extra hints:** Malon's invitation and one repeat, Dampé's diary, the Open Door altar and the frogs'
  first-prize offer were read without reported clipping. This does not qualify every branch or language
  ([reading receipt](rounds/r25-hints.md)).

**Longshot 3.2.0 (2026-12-01 to 03):**

- **Adult Fairy Ocarina:** on the unmodified game with a private edited save, Kareem took out the
  preselected Fairy without owning Time. Sun's Song was recognized; Epona's Song, Song of Storms at an
  unopened hole and Zelda's Lullaby at a Great Fairy gave their expected effects. Automated checks reached
  the Prelude and Minuet destinations; these were not human play checks. Other song responses and
  choosing a newly acquired Fairy from an empty instrument slot remain unplayed
  ([song evidence](rounds/r26-adult-fairy-ocarina.md#policy-nine-response-switches)).
- **Crater paths:** Hover Boots reached Goron City from the Bolero island. With restored rocks, Hover
  passed the left grey boulder both ways; a jumping Hammer hit broke it with a void-out to the takeoff side.
  Kareem later confirmed crossing after the break. New-seed logic counts adult usable Hover Boots both ways;
  the summit-side Hammer descent also requires the Goron Tunic.
  The separate Great Fairy rock still needs the Hammer ([logic and limits](../docs/logic.md)).
- **World pickups:** on Longshot 3.2.0, BBender tested these pickups during development. Kareem separately
  checked Hammer use and reload at one rupee spot and Boomerang use at one boss heart; he did not verify
  the Boomerang reload or blue warp. Full fanfare was seen at the listed Fairy/song source pairs, not every
  combination. Saria's tested farewell had no standard full get; Impa's tested unshuffled lesson looked
  unchanged. Existing farewell-skip and instrument-stock rules still apply
  ([played rows](world-pickups.md)).

**Longshot 3.2.0 stable (2026-12-06), published 0.3.7 download:**

Kareem checked the tracker with prepared saves and the unmodified game, and checked the link in OBS itself:

- **Darunia's gift:** after the gift and a save, **Darunia's Dance** read **Collected (your save)**;
  Dodongo's Cavern's west alcove chest moved to in logic, without **Tracker adjustment**
  ([played results](rounds/r27-tracker-seed.md#played-results)).
- **One bean at Zora's River:** buying it showed **Supplies on hand**. After planting, saving and reloading
  with no beans held, the ledge pickup needed no supplies; the Lost Woods bridge chest still read
  **Needs supplies**. Other bean plots and the chest-Bracelet adjustment remain unplayed
  ([scope](rounds/r27-tracker-seed.md#played-results)).
- **Default OBS link:** on port 27345, one Browser Source kept working through a Clawshot restart and a
  change of seed; the `api/schema` address returned **Not Found**. Other OBS layouts and port changes
  remain untried ([played result](rounds/r27-stable-obs.md#played-results)).

Story-dialogue skipping is not available yet; it is withdrawn for 0.2.3.

### Automated Great Fairy checks

All six fountains have a completed automated heart-reward visit on **Longshot 3.2.0 with
Clawshot 0.3.7**: Death Mountain summit, Hyrule Castle, Zora's Fountain, Desert Colossus,
Death Mountain Crater and Ganondorf's Castle. The selected cases verified the award, healed
hearts, farewell and return of movement. **These were not played by hand and were not run
on Longshot 4.** Not every reward/age combination or approach route is covered
([visit evidence and fixture limits](rounds/r28-great-fairies.md)).

Later human checks on Longshot 4.0.0 covered four fountains as listed above; they do not turn these
older automated visits into hand play or qualify Zora's Fountain, Desert Colossus or every reward.

### Known issues

- **Fortress jail keys (experimental): leave it off for new seeds unless you accept the risk.**
  In one played seed on 0.3.8 and Longshot 4.0.0, a beaten guard's reward never appeared or paid,
  then counted as collected. 0.3.10 repairs one cause found in the game's files; in one paired
  check the released version ended 20 rupees short and the repaired version paid in full.
  The original no-appearance fault has not been reproduced on either version, so nobody can
  say it is gone. Losing a real jail key could leave the Gerudo card out of reach.
  Seeds made before 0.3.10 are not repaired. No workaround for a seed in progress is known
  ([played evidence and limits](rounds/r29-fortress-guards.md#played-paired-follow-up--9-december-2026)).
- **Longshot 4.1.0 is not tested; recorded Play checks used 4.0.0.** Play follows your current
  launcher profile's chosen version, or the launcher's default if the profile names none,
  even for a seed already started on another 4.x version. It neither chooses the newest version
  nor switches to another built one when the selected version is unbuilt. Keep your launcher
  profile on 4.0.0 to continue using it. Detection was checked read-only on the earlier
  Launcher 2.0/Longshot 4.0.0 installation and again after Launcher 2.1.0 and an unbuilt 4.1.0
  were installed; it selected the profile's 4.0.0. The reporting player's folders were unavailable.
  This does not establish Clawshot Play on Launcher 2.1 or Longshot 4.1.0. Other real folder
  layouts and differing profile/default choices remain unplayed.
  The seed's save and settings files are kept. Its Longshot version, language, upscaler and game copy follow your current launcher profile each time you press Play.
- **Great Fairy prices and Courage appearance:** only a fixed fee of 10 and a Heart Container
  at Ganondorf's Castle were played with these changes. Other fees (including 0), wallet upgrades,
  the other five fountains, other rewards and languages remain unplayed.
- **Great Fairy coverage:** the four human Heart Container visits above do not qualify the new
  explanation repair at Zora's Fountain or Desert Colossus, every reward, other languages or all
  reloads. The Crater visit did not test getting there normally. The summit visit started with magic
  already owned; taking its reward before owning magic has not been played.
- **Dampé coverage:** songs and other untried rising appearances, insufficient money, leaving
  mid-dig and later-night tours remain unplayed. The final unshuffled test covered Save/Continue
  after the award, not every interruption or decline/retry branch.
- **Crater safety limits:** the summit-side Hammer descent is counted only with the Goron Tunic.
  The Tunic condition is a conservative logic decision after Kareem's no-Tunic heat report.
  The descent wearing the Tunic in a seed and the bean exits remain unplayed.
  Adult Hover Boots pass the left rock both ways, but the Great Fairy still needs the Hammer.
  Bolero's separate arrival guard is unchanged ([logic and limits](../docs/logic.md)).
- **Older seed outputs can skip Dampé's first prize.** The former item-based selector always chose the second
  race with a Hookshot/Longshot owned. New seeds repair this, but do not rewrite an older seed's overlay.
  Seeds from 0.2.3 to 0.2.6 can need that missing item: look up `Graveyard Dampe Race Hookshot Chest` in their
  `spoiler.json`. 0.2.7 and 0.2.8 limited it to minor items instead; new repaired seeds remove that hold.
- **Malon may not teach Epona's Song.** A bug in the game itself (Nintendo fixed it in 1.1.2, which Longshot
  doesn't support yet); to be safe, learn the song as a child before your first trip to adult.
- **A shuffled shield on a potion-shop shelf may not sell;** buy it at another shop.
- **Saves started with older builds:** after an age-unusable item pickup, Save and Continue before using
  other items; changing areas does not clear the old item-bar jam. Newly generated seeds initialize an empty
  nut slot (0/20). Kareem verified child Bow first, then Boomerang use without a reload on 2026-11-12.
  Existing saves are not modified. `play-note.md` lists age-locked rewards but reveals item locations.
- **Trading items share one displayed slot.** An adult trade item can hide the child's Cucco; Save and Continue
  does not fix that. Wake Talon and show Zelda's Letter before taking Anju's adult Pocket Egg. Newly generated
  seeds keep trading items vanilla; older Gift seeds may contain shuffled adult trade items.
- **Older Gift seeds could move the Gerudo Pass without clearing the guards.** Existing seeds and saves
  are not repaired. New seeds keep it at the captain after four rescues, or one with
  [Fast Fortress](../docs/settings.md#gerudo-fortress-carpenters).
- With Gift shuffle, song pickups show an ocarina and their own effect, not a green rupee.
  After a Time Skulltula pickup while Fairy is active, Fairy's model/sound may remain until Save/Continue;
  Time is owned/selected and song gameplay is unaffected. Not every floor placement is played.
- Previously generated seeds can lose boss keys, maps and compasses placed in small chests,
  despite showing their pickup text. Repaired map/compass saves and menus, boss-key credit,
  pickup indicator and normal boss-door opening passed in-game. Rebuilding cannot re-award opened chests.
- **Hookshot 2.0.12 and later: use Clawshot's Play or a current pack's `Play seed.bat`,** which loads the seed as a
  Hookshot mod. Packs built before 2026-11-10 used Hookshot's older overlay loading
  (`HOS_FS_OVERLAY`), which now crashes at start-up; rebuild the pack from current source.
- **Hookshot 2.1.0 text icons:** while a seed is loaded, ordinary text shows Switch buttons instead of
  your controller's. **Longshot v3.0.0-rc.2 kept Xbox button prompts** during Kareem's seed-101 app check
  on 2026-11-13. Longshot merges button-prompt sizes into the mod's size table (Longshot README, *Mods*).
  The ocarina note interface is drawn separately.
- A Market guard-house crash on Hookshot 2.0.11 matched upstream Hookshot issue #1112 (Hookshot's GitHub
  repository has been offline since 2026-11-13); no fix is claimed here.
- **Voiced lines keep their original audio (cosmetic).** With zero Ganon trials, Rauru's replaced barrier
  first-view text shows over his original voiced line. Ganondorf's pre-fight subtitle naming the Light Arrow
  location shows during his skippable voiced line. Both seen on Longshot 3.0.0 (2026-11-21).

