# Clawshot

[![Discord](https://img.shields.io/badge/Discord-Join%20the%20server-5865F2?logo=discord&logoColor=white)](https://discord.gg/7R5ZXPcJqn) [![Download](https://img.shields.io/github/v/release/hiKareeem/Clawshot?label=Download&color=2ea44f)](https://github.com/hiKareeem/Clawshot/releases/latest)

An unofficial item randomizer for *The Legend of Zelda: Ocarina of Time* on Nintendo Switch 2,
inspired by OoT Randomizer and Ship of Harkinian's randomizer.

<img src="docs/images/ui-generate.png" width="100%" alt="Clawshot's Generate screen after seed 2026 finished: every generation step is done, and the Seed ready panel shows the seed number, settings string and hash with Copy buttons, plus the Play, Open seed folder and Copy to my emulator buttons.">

> [!IMPORTANT]
> Clawshot reads **your own game dump**, moves items according to access rules, and writes a
> RomFS mod: a folder of changed game files loaded instead of the originals. The supported game is
> program `0400486024DEC000`, Version 1.1.1 (update v131072), build `e0f3ccfa`.

> [!NOTE]
> This project is AI-assisted: the code is written with AI coding tools, directed, reviewed and
> play-tested by its maintainers. It contains no AI-generated art or audio.

**This is not the game.** This repository contains code, logic and location definitions, not game
files, keys or generated mods. You must generate the mod locally from your own dump. Never share
that output. Clawshot is not affiliated with or endorsed by Nintendo.

## Get started with the UI

1. Download **Clawshot-\<version\>.zip** from a [UI test release](https://github.com/hiKareeem/Clawshot/releases),
   not GitHub's generic source-code zip. Unzip the whole folder outside your game, Hookshot and Longshot folders.
2. **Windows:** double-click **Clawshot.bat**. **Linux:** run **clawshot.sh**.
   **macOS (untested):** right-click **Clawshot.command** and choose **Open** the first time
   because the download is unsigned; later, double-click it.
   The first start may download the checked app-local uv tool, Python and locked dependencies; no administrator access.
   The app then asks **May Clawshot check for new versions when it starts?** Yes or No: either is remembered,
   and nothing is checked until you answer. Yes means at most one request a day to GitHub for the latest release;
   no player, game or seed data is sent, and nothing is downloaded or installed
   ([update check](docs/ui.md#update-check)).
3. In **App settings → Game files**, Browse to your own supported **romfs folder, .nup or .nx** and Check it.
   Hookshot or Longshot is optional: one of them is only needed for the Play button.
4. Review **Seed settings**. The Generate controls stay at the top. Recommended settings, a random seed and a new Documents folder are ready;
   leave them alone for a first seed, then choose **Generate seed**. Wait for **Seed created**.
   **Play note (spoilers)** is optional: it reveals item locations and all shuffled rewards; it does not open automatically.
5. **Hookshot or Longshot:** in **Game files**, select your runtime and press **Detect**. For **Longshot 4** (Launcher 2),
   choose the launcher folder or its data folder. Play uses the Longshot 4 version your current launcher profile
   uses (the one the launcher's own Play starts), or the launcher's default version when the profile names none,
   even if the launcher also keeps 3.x builds; choosing a 3.x game folder containing `bin` directly still uses 3.x.
   On Linux, choose the Longshot 4 `launcher` folder containing `library.json`, not a folder inside `versions`.
   Clawshot looks for `versions` and `profiles` beside `launcher` or inside it.
   See [Linux folder choices](docs/ui.md#does-it-work-on-linux-or-macos).
   For Hookshot, choose its game folder containing `bin`. Quit any running game and wait for any Longshot start or build to finish,
   then press **Play**. If Longshot 4 needs building or preparing:
   In the Longshot Launcher, make a profile with no mods, choose this Longshot version for it, press Play once, close the game, keep that profile selected, then check again.
   A seed never uses your launcher profile's extra mods, including the speedrun timer.
   Start a new game unless continuing this seed. Longshot 4 saves in this seed's own `profile/saves`; Hookshot
   and Longshot 3.x keep using `user`. [What Play copies and keeps](docs/seed-pack.md#longshot-4-play).
   Each Play follows that launcher-profile choice, including a seed you already started; it does not
   keep the first Longshot 4 version for that seed. To stay on 4.0.0, keep that version selected in
   your current launcher profile. A player saved and continued through **Play** on 4.0.0.
   During development on Longshot 4.1.0, a player reported that pressing **Play** on a different
   seed switched Tracker, Checks and the OBS preview to it.
   Separately, on 4.1.0 with game version 1.1.1, a player checked Dampé's shuffled dig prize,
   Medigoron's full-wallet purchase and the Hyrule Castle quest text after skipping the owl introduction.
   **Emulator instead:** back up your normal saves, then **Copy to my emulator**, choose this game's
   mod folder and enable only that seed. Existing copies are never replaced.

**Longshot** is the continuation of Hookshot, where its top maintainers moved (Longshot README, introduction);
Hookshot's GitHub repository has been offline since 2026-11-13. Get Longshot's launcher from
**<https://longshot.magicbean.dev/download>** (project: <https://git.magicbean.dev/MagicBeanDev/Longshot>); it builds
the game on your PC from your own dump. A player confirmed app Play on **Longshot v3.0.0-rc.2**
on 2026-11-13: the seed loaded with isolated saves, game options carried over, shuffled rewards matched,
Xbox prompts displayed correctly, and progress survived reload. Later in-game checks ran on **Longshot 3.0.0**.
On **Longshot 3.2.0**, focused story-scene checks passed on 2026-11-25: the moat and Saria gave one Heart Piece
and healed, and Talon's shuffled first prize worked without the milk prop or bottle wording. Not every runtime/item
combination is played.
On **Longshot 4.0.0**, a player made a new seed, started it through **Play**, saved and continued it,
and the tracker followed the tested chests (2026-12-06, a Clawshot test build, not the published 0.3.8 download). Moving an existing
Longshot 3 seed to 4 was tested by automated runs, not played by hand. On Linux the maintainers
tested detection with sample folders for both layouts described above. They didn't start the game there.

On **Longshot 4.3.1**, Windows and game 1.1.1, a community tester played seven short checks on
23 December 2026, using prepared, edited saves. These covered the River rocks, Goron City's first
adult visit and the merchant choices described below, not a whole seed. A whole seed on 4.3.1
has not been played, and Longshot 4.2 has not been tried.

Keep the terminal open. The **My seeds** tab finds your earlier seeds after a restart. Copy the number,
settings and short hash to share a seed recipe, never the generated game files. **On Discord, use
Copy for Discord** or put the settings string inside single backticks (`` `Clawshot-…` ``): Discord
otherwise reads text between two `_` as italics and drops them, and the string stops working.
[The UI guide](docs/ui.md) covers loading, saves, shared seeds and troubleshooting.
Keyboard/mouse only: **gamepad and Steam Deck controller input are not done**.
The [Tracker tab](docs/tracker.md) reads saved inventory and per-dungeon keys, with a compact OBS view.
It also highlights the open checks that are in logic for what your save holds, for seeds made by the same
Clawshot version, and lets you mark checks the save cannot show (shop items, a few gifts) as done; the OBS view
shows neither. It reads many gifts from the game's own records: ten of them read as collected after the player got
them in game. Tests covered Darunia's gift and Zora's River bean readings on Longshot 3.2.0 and
chest tracking on 4.0.0. Other in-logic routes and manual marks remain unplayed ([tracker scope](docs/tracker.md)).

<table>
  <tr>
    <td width="33%" valign="top"><img src="docs/images/ui-game-check.png" width="100%" alt="The Game screen after a successful check: the game dump is a verified romfs of build e0f3ccfa and Hookshot v2.1.0 supports mods."><br><sub><b>Game:</b> your dump checked as the supported build; Hookshot or Longshot is optional.</sub></td>
    <td width="33%" valign="top"><img src="docs/images/ui-settings.png" width="100%" alt="The Settings screen with the Defaults and Recommended presets, the item kinds to shuffle and dungeon item and song placement options."><br><sub><b>Settings:</b> choose what to shuffle, or replay a settings string.</sub></td>
    <td width="33%" valign="top"><img src="docs/images/ui-seeds.png" width="100%" alt="My seeds listing a saved seed with its number, hash and folder, and View seed, Play, Open folder and Play note buttons."><br><sub><b>My seeds:</b> earlier seeds, ready to view or play again.</sub></td>
  </tr>
</table>

## At a glance

- **Shuffled now:** chests, shop shelves, NPC gifts and songs, one-time Deku Scrub sales.
- **Optional:** boss Heart Containers, floor Heart Pieces, Gold Skulltulas (requires chests),
  and small keys outside their own dungeon (opt-in **Small keys anywhere**, including the Well floor key).
  Shadow's floor key stays unchanged. **Fortress jail keys (experimental)** is separate and off by default;
  one rescue and its once-only replacement passed on rc.7; on Longshot 3.0.0 (2026-11-21) four keys from four chests,
  all four rescues, the card once and Training Ground entry also passed.
  **All dungeon items anywhere (experimental)** also releases maps, compasses and boss keys.
- **Experimental, default off:** dungeon rewards shuffled among their nine usual rewards (Rauru included), and a stones/medallions/rewards-count bridge. First-pull reward delivery and the medallion-count bridge passed in game; this is not a full shuffled playthrough.
- **Experimental:** a Gold Skulltula token-count bridge (`--bridge tokens --bridge-count N`,
  0–100, including chest tokens), and 0–6 Ganon trials remaining (`--trials-count N`, default6).
  Partial trial seeds name the remaining trials in the spoiler, play note and first barrier-view dialogue.
  On Longshot 3.0.0 (2026-11-21) a 16-token bridge stayed shut at 15, opened at 16 and persisted after
  Save/Continue; zero trials' barrier and tower lift passed on an adjusted save copy, not a fresh new game.
  Counts 1 and 2 passed on Longshot 3.0.0 (2026-11-23): count 1 end to end, from a new game and then a castle save
  adjusted to one remaining trial; count 2 for its first trial. Counts 3–5 are built, not played
  ([trials play record](plans/rounds/r20-trials.md), [count 1 and 2 checks](plans/rounds/r21-checks.md)).
- **Not shuffled yet:** cows, pots and crates.
- **Excluded locations:** pick checks by area/search in Seed settings, or use `--exclude-locations` with exact
  world check names. They never hold progression; impossible lists are refused. [Reference](docs/settings.md#excluded-locations).

Choose the kinds you want. The UI starts with Recommended; the generator's Defaults shuffle chests
only. Some checks stay unchanged pending in-game tests; the evidence and limits are below.

**Fishing prizes from any fish** is on in Recommended and off in Defaults. Keep a fish caught with the normal
lure, then finish fishing for that age's first prize. Records, later rupee prizes and sinking-lure refusals stay
as usual. Small-fish first prizes and the adult repeat were played on Longshot 4.1.0; the updated introductory
wording is new. [Fishing setting and limits](docs/settings.md#fishing-prizes-from-any-fish).

## Status

**Public test builds, not a finished randomizer.** Seeds are being played and the remake's access
rules are still being checked. Every generated seed must pass the logic search before it is written;
that proves the model, not that every route has been verified in the game.

**Seed compatibility.** Reusing settings from another version does not guarantee the same seed.
Compared with 0.3.16, the same settings and seed number kept item placements in all 50 Defaults and all 50 Recommended seeds, both with dungeon entrances off and on. The broader-settings recipe moved items in 26 of 200 seeds, and the quality-of-life recipe in 32 of 200. With paired dungeon entrances, the broader recipe moved items in 29 of 200. These changes come from the Zora's River rock rule. <!-- SEEDS-0317 -->
No locations entered or left logic. The spoiler's collection groups and the play note's Sphere numbers
can differ even when the items stay put; they are not a required play order. To recreate an older
seed, use its original version. Keep an existing seed's original files and saves; do not replace
its mod with newly generated output.

| Feature | Current evidence and limits |
|---|---|
| Chests | Changed chest rewards work in game. 178 of 184 ordinary chests plus the Treasure Chest Game's first prize: 179 shuffled chest checks. Duplicate/failure copies and repeat rewards stay unchanged. Includes the played Field/Lake routes, four-torch Lake grotto, Valley grottos, Fortress underground, Fountain scarecrow and Well hidden-hole routes; the Well conservatively requires the Lens. Logic requires child Link at night, the Lens, magic and 10 rupees for the Treasure Chest Game; its preview and owner still say Piece of Heart. A Boomerang prize was used and kept after reload on Longshot 4.1.0. On Longshot 4.1.0 a Giant Wallet, double magic, a first Bomb Bag and the Slingshot (with the Bullet Bag (50) kept) were each also received here once. The Bomb Bag and the Slingshot were kept after saving and reloading; a reload was not reported for the wallet or the magic. The Slingshot was not fired. Other upgrade rewards have not all been tried here; untried prizes rest on reading game files, not play at this chest. The repeat payout is unplayed. Its ten room boxes and later red-rupee prize stay native. [Scope and destination limits](docs/settings.md#what-enters-the-shuffle). |
| Shops | Shuffled native shop items and purchases work in game. Arbitrary major items cannot use a stand-in shelf display. |
| NPC gifts and songs | Gift swaps and Great Fairy once-only rewards work in game, as does the Kokiri shopkeeper's extended gift window. All seven frog checks have passed their in-game experiment. The adult Rolling Goron's and King Zora's tunic gifts are shuffled too; each gave its shuffled item once in game. Not every gift or item combination has been played. |
| One-time Business Scrubs | Four kinds of one-time sale are shuffled. With Scrub shuffle, [Fixed fee](docs/settings.md#shops-and-scrub-prices) also applies to the scrub summoned by a Scrub Business Seed, without shuffling its stock. The adult Mirror Shield purchase that previously froze now finishes. Not every sale or item/age combination has been played. |
| Boss hearts and floor Heart Pieces | Use the pick-up button, even for a rupee or tunic. With **Gifts and songs** on, you can find an empty bottle or a bottle of milk here or at shuffled loose rupees. **Recommended** includes gifts and boss hearts, so its seeds can change. **Defaults** shuffles only chests. Songs need **Anywhere supported**. [All floor rewards and limits](docs/settings.md#what-enters-the-shuffle). |
| Freestanding rupees | Experimental `--shuffle ... Rupee`, off in **Defaults** and **Recommended**. All 109 sources / 167 copies have individual remake route bindings; no partial subset. Routes combine played observations and cited native data. The Crater ridge was scouted, not played through; logic requires adult Link with the Goron Tunic, Longshot and a playable Scarecrow's Song. A shuffled rupee spot can hold the floor Heart Piece rewards, plus green, blue and purple rupees; not every source/reward pair was played. [Route qualification](plans/rounds/r24-rupees.md#selected-admission--all-109) and [current pickup plays](plans/world-pickups.md#played-rows). |
| Gold Skulltulas | Optional, off in both presets; requires Chest shuffle. All 100 native sources are admitted, each with its structural check. Generated donors add Fairy Ocarina and songs with songs anywhere; ten songs are accepted by analogy, not individually played. All non-token rewards spin. Repeat ammo on the ground can show just the count or another item card. Skulltulas keep the full pickup each time. [Restrictions and play checks](docs/settings.md#what-enters-the-shuffle). |
| 100-token House reward | Separate default-off option; requires Gift shuffle. Allows progression at the first reward without changing the native repeating payout. [Settings and played evidence](docs/settings.md#what-enters-the-shuffle). |
| Hints and convenience options | Gossip Stones speak hints without the Mask of Truth by default; this, fast start, the forest option that opens only the exit bridge (`--forest closed_deku`) and 10-rupee Kokiri prices have in-game evidence. |
| Scene handoffs | Lessons use a normal get only with zero stock of both ocarinas; either instrument retains the native lesson, at either age. Saria's separate farewell skip remains experimental and off by default. [Settings and played evidence](docs/settings.md#scene-handoffs-experimental). |
| Free time travel | Off by default. Early adult return, the Prelude scene and the corrected first adult arrival have passed in-game checks. |
| Starting inventory | Experimental starting item choices; optional extra hearts and full wallet, all empty/off by default and for New Game only. Starting copies leave the pool as junk; unsafe choices are refused. One broad New Game start passed on Longshot 3.0.0 (2026-11-21): its items, songs, 6 hearts and 500 rupees worked, Impa's and the Windmill's lessons still played, the Ocarina of Time stayed equipped, and the Master Sword pull and pause maps worked. Other choices are not individually played. [Settings](docs/settings.md#starting-inventory-experimental). |
| Master Sword shuffle | Experimental, default off; requires Chest shuffle and free time travel. The sword goes to a chest; the pedestal still changes age. [Settings and played evidence](docs/settings.md#master-sword-shuffle). |

Progressive Strength was also received at the Treasure Chest Game's first prize, once: with the Silver Gauntlets already owned and no Goron Bracelet, the child got the Goron Bracelet, the Silver Gauntlets stayed, and both were still there after saving and reloading. Lifting with it was not tried there.

New seeds keep the Fire Temple cell chests available after you finish the temple. Before then,
talk to each freed Goron first; in older seed folders, do so before defeating Volvagia.
[Fire Temple cell advice](docs/fire-temple-cells.md).

In new seeds, adult Link gets the Rolling Goron's scene on his first visit from Death Mountain Trail
if he hasn't seen it yet. If the city introduction hasn't played, it waits for child Link.
On Longshot 4.3.1, a community tester's save recorded that scene on the first visit. The tester also
reported seeing the Goron rolling, without specifying which visit. Stopping him, the reward and the
child's later introduction were not tried. Older seed folders keep the old behaviour and may need a
second visit. [First-visit play record](plans/rounds/r32-rolling-goron.md#played-results-23-december-2026).

With Gift and Token shuffle (Token is off in both presets), played bottle, Double Defense, Echo Gem and gold-rupee
rewards may also reach Skulltulas. With Gift shuffle, eight gift items may also be found in chests: Light Arrows,
Nayru's Love, Farore's Wind, the Echo Gem, Double Defense, Biggoron's Sword, an empty Bottle and Rupees (200).
Tests covered each one's model, text and use from a chest on Longshot 3.2.0 (2026-11-25); they still never go
to Scrubs. Fixed Deku Stick (20) and Nut (30) capacity upgrades may go to Scrubs, chests and, with Token shuffle,
Skulltulas: both were played from chests, and both from Skulltulas (the Nut upgrade earlier, on Longshot rc.3).

**Confirmed with Gift shuffle:** in-game checks covered the first two Bowling rewards and the normal first
prize at both galleries. The player also saw the repeat rupee at the child gallery and the third Bowling win.
Later wins retain the usual rupee payouts; the adult gallery repeat was not part of that check
([minigame play records](plans/playtest/answers.md)). Expert galleries stay unshuffled: each perfect
expert win, including the first, pays the usual wallet rupees: Market 30, Kakariko 70.

**In every seed, the Lost Woods ocarina memory game's first won round gives its prize once**, whether
shuffled or the vanilla Heart Piece; later sessions retain native payouts. The separate **Bag bombs without the
Bracelet** option is off by default; it keeps the Bomb Bag requirement and leaves Bomb Flowers
unchanged. Both were played on Longshot 3.2.0 (2026-11-25), including after a reload
([recent checks](#recent-in-game-checks), [play record](plans/rounds/r22-games.md)).

**With Gift shuffle:** the child Market Potion Shop bottle tutorial and Dampé's graveyard
digging prize give shuffled rewards. The shop's corrected swap passed re-entry and shopping
([play records](plans/playtest/answers.md)).

**Great Fairy prices:** keep **Vanilla prices** (the default), or choose **Fixed fee** and set
**Fixed Great Fairy fee** from 0 to 1000 rupees; it starts at 10. The chosen fee applies to all six
fountains, even with **Gifts and songs** off. Zero still asks for an offering. Wallet requirements
follow the fee ([prices and play limits](docs/settings.md#shops-and-scrub-prices)).

**In every seed, Dampé's first completed paid dig at the instructed spot gives its prize once,
with the correct appearance; normal fees still apply.** He gives directions when the tour starts:
go to the Royal Tomb, face out, and dig just past the middle grave in the first row of seven.
Without Gift shuffle the prize is the vanilla Piece of Heart; an excluded shuffled check gives
its assigned non-progression reward. Other soils and later digs retain ordinary results.
Tests covered the directions, an unshuffled Piece of Heart and an ordinary result after Save and Continue
on Longshot 4.0.0 (2026-12-08). Earlier Boomerang and Megaton Hammer appearances passed on 4.0.0;
song appearances and the remaining interruption/payment cases are not played ([digging coverage](plans/rounds/r29-digging.md#played-results-on-the-shipped-flow)).
On Longshot 4.1.0 with game version 1.1.1, the shuffled Boomerang rose without the Piece of Heart glow.

**Expensive merchants** follows **Gifts and songs** by default. You can also keep normal sales only
or shuffle the first purchase from **Medigoron, Granny and the Wasteland carpet seller** even with
gifts off. **Merchant prices** can lower each shuffled purchase to 50 rupees; normal sales never
get the discount. After a shuffled purchase, Granny refills an existing empty
bottle with Blue Potion for 100 rupees; the carpet seller sells Bombchus; Medigoron sells a
replacement Knife only after it breaks. Granny's Blue Potion is replaced by **Rupees (5)** in
the shuffled pool. Medigoron needs no wallet upgrade. Reach the carpet seller from the Fortress
side with Hover Boots or Longshot, or the existing opt-in Wasteland crossing trick.
On Windows, Longshot 4.3.1 and game 1.1.1 (23 December 2026), a community tester used
**Shuffle first purchase** and **50 rupees each** with **Gifts and songs** off. After declining Medigoron's offer,
the tester kept all 50 rupees; each seller then gave its assigned item for 50. Their usual offers returned
after saving and going through the title screen. With **Normal sales only** and **Gifts and songs**
on, Granny's first sale stayed Blue Potion for 100. These were short visits on prepared, edited saves,
not a whole seed. At usual prices with gifts on,
players confirmed the purchases, saved returns and repeat sales on Longshot 3.2.0 (2026-11-27);
the intact-Knife “come back if it breaks” line is not another purchase offer.
On Longshot 4.1.0 with game version 1.1.1, Medigoron took 200 rupees from a full wallet, then the shuffled
rupee reward paid out and the sale did not repeat. The carpet seller's equivalent full-stock purchase was not played.
[Merchant prices and requirements](docs/settings.md#gifts-enabled-versus-held).

Expert galleries keep their native repeatable rupee prizes.
With **Gifts and songs**, the House’s one-time rewards are shuffled. The first 100-token reward holds only junk unless its separate option is enabled. Not every threshold or replacement has been played.
The 10- and 40-token reward swaps have been observed; the separate 100-token opt-in also passed
([100-token reward checks](plans/rounds/r19-tokens.md)).
The Door of Time's earlier song-only and open modes passed a first door/sword-pull check.
Both wait for Field-arrival clock state and Zelda/Impa's real send-off. The open-mode gate and
later escape/moat order repair and immediate child-return clock clear passed on Longshot rc.7.
The Hyrule Field day/night clock reportedly worked as expected in later seeds (2026-11-21); the
first-arrival lighting repair has not been checked separately in game. For new seeds; no save-repair or older-seed compatibility guarantee.

In new seeds, approaching the raised drawbridge from town while Zelda's escape is pending starts
the escape and leaves child Link outside, including after using Prelude of Light to reach town.
Take the item in the moat and finish the lesson before saving; reloading the older town-side save
plays the escape again. Older seed folders keep the old behaviour: see Zelda flee from the Field
side before warping into town. [Prelude and the bridge](docs/settings.md#market-at-night-and-prelude).

Cows remain **research only; nothing shipped** ([cow research](plans/rounds/r19-cows.md)).
Cows, pots and crates are not shuffled. Dungeon reward shuffle is a separate experimental option, off by default; it does not move rewards outside their nine slots.
With reward shuffle on, the closed Door opened with all three Stones owned while Dodongo and Jabu were
unfinished, stayed open, and triggered no escape/moat scene. With only Emerald and Ruby owned, the Door
stayed closed and no opening scene played.
The Light Arrows scene (LACS) and vanilla-bridge logic follow the Shadow and Spirit awakening story,
not owned medallions. In new seeds, a late first Forest Temple exit or first Prelude of Light lesson no longer
rolls the sages' quest back. The two late-order cases were tested against the game files but were not played in
that order. Existing affected saves are not repaired
([Light Arrows scene research](plans/rounds/r19-lacs.md), [story-order fix](plans/rounds/r30-lacs-guard.md)).
**Small keys anywhere** puts dungeon chest keys and the Well floor key in supported shuffled chests,
including other dungeons and the overworld. The Well replacement keeps a key-shaped model; leaving it,
recovering it, collecting it once, returning and Continue passed in game. Shadow's floor key always stays in
its usual place, under every setting ([floor-key record](plans/rounds/r19-keys.md)).
**Fortress jail keys (experimental)** is separate and off by default. After answering Yes to the carpenter
boss, one guard encounter, rescue and 20-rupee drop passed; the drop stayed collected after returning and Continue.
On Longshot 3.0.0 (2026-11-21) the option also passed four keys from four chests, the guards' 20-rupee drops,
all four rescues, the captain's card once and Training Ground entry with its 30-rupee fee
([Fortress play record](plans/rounds/r20-cows.md)). That is not a full playthrough; it stays experimental.
**All dungeon items anywhere (experimental)** also releases maps, compasses and boss keys, including
Ganon's Castle's boss key. Map/compass display and a remote boss key opening its door have passed in game.
Defaults and both presets keep every dungeon item home.
A dungeon item found outside its dungeon names that dungeon in its pickup messages
(English in every language); the game's key counters still show only the dungeon you are in. The
played gates cover key chests in and out of dungeons, correct credit, door spending and reloads,
plus presentation on a whole generated anywhere seed. Not every combination or a full
playthrough has been played.
All eight upgrade chains—Hookshot, strength, scale, wallet, bomb bag, quiver,
slingshot bag and magic—are always progressive. Copies can be in chests, at floor pickups
(rupee spots, heart pieces, boss hearts) and at [some gifts](docs/settings.md#progressive-items).
The model on the ground stays the first tier. One player tried all eight families at rupee spots
on Longshot 4.1.0 on the 0.3.12 code, not every combination ([record](plans/world-pickups.md)).
He tried seven different gifts. His notes don’t establish whether he had an ocarina for Malon, Impa or the moat, so we don’t know which scene ran.
The Light Arrows cutscene is included by analogy with Impa’s normal handover, not a direct test.
At the Hyrule Field Fairy Note chest, he tried dungeon keys separately.
He saw the Training Ground small key. The second save showed the Fire Temple boss key, but his report repeated the first check’s label.
Maps, compasses and Fortress key credit are by analogy. Progressive copies stay out of this chest.
On Longshot rc.2 (2026-11-13), tests passed for Mido's Hookshot→Longshot and Silver→Golden Scale chests, then a
separate-chest retest of every remaining top tier ([progressive-chest record](plans/rounds/r14-progressive.md));
not every collection order or pickup combination has been played.

**Progressive Bomb Bags:** In new seeds, the first chest upgrade with no bag gives capacity for
20 bombs, not 30. On Longshot 4.1.0, the player saw the small bag, the correct message and 20 on the
item screen. This does not repair earlier seeds or saves.

Experimental [paired dungeon mouths](docs/settings.md#dungeon-entrances-experimental) are off by default:
**only Forest and Fire can swap**. Their adult front routes, spawns and Save/Continue passed on Longshot 3.2.0;
this is not a full shuffled playthrough. Other entrance shuffle and Archipelago are unsupported.
Use a complete, unmodified supported game dump. Clawshot refuses a swapped front when its required
arrival, start or preload data is missing or changed; this does not verify every game resource.
Forest's native blue warp is Kokiri Forest in paired and entrances-off logic. The game's warp is unchanged.
See [settings and restrictions](https://github.com/hiKareeem/Clawshot/blob/main/docs/settings.md) for the detailed reference.
Evidence: [the roadmap index](https://github.com/hiKareeem/Clawshot/blob/main/plans/00-roadmap.md)
plus the linked play records, and [playtest answers](https://github.com/hiKareeem/Clawshot/blob/main/plans/playtest/answers.md).

### Recent in-game checks

**Longshot 4.3.1 (23 December 2026), Windows, game 1.1.1:**

A community tester played seven short checks from prepared, edited saves. The changed seeds were
built from `d378f6814aa73bbea97bddd6c111665deaf3acfa`; the River check used the unmodified game.
This was not a whole-seed playthrough; Longshot 4.2 remains untried.

- **Zora's River:** the tester said “all good for this one”. The saves recorded both entrance
  rocks broken by adult Link and still broken through the return to child Link; the last child
  save was past them. The tester did not report a rock count after changing age
  ([River play record](plans/rounds/r32-river-rocks.md#played-results-23-december-2026)).
- **Rolling Goron:** the save recorded the scene and its quest step after the first adult entrance
  from Death Mountain Trail, with the child's introduction still unused. The tester also reported
  seeing the Goron rolling, without identifying which visit. Stopping him, his reward and the
  child's later introduction were not tried
  ([Goron play record](plans/rounds/r32-rolling-goron.md#played-results-23-december-2026)).
- **Merchant choices and prices:** with **Gifts and songs** off, all three first purchases cost
  50 rupees and gave their assigned items. The tester kept all 50 rupees after declining Medigoron's offer; after saving and
  returning through the title screen, his normal 200-rupee offer returned, Granny sold Blue Potion
  for 100 in the same bottle, and the carpet seller sold ten Bombchus for 90. With **Normal sales only**
  and **Gifts and songs** on, Granny's first purchase was the usual Blue Potion for 100.
- **Ten Bombchus from a chest:** ten arrived and the tester used one, leaving nine. The item text
  was not reported. These purchase and chest visits do not establish the routes to the sellers
  ([merchant play record](plans/rounds/r32-expensive-merchants.md#played-results-23-december-2026)).

**Longshot 4.0.0 (2026-12-08 and 09):**

- **Great Fairy prices and appearance:** a test visit to Ganondorf's Castle with a fixed fee of
  10 asked for 10 and took 10; a Heart Container arrived without a late card or the false Double
  Defense outline, and control returned. Other fees, fountains and rewards remain unplayed
  ([8 December visit](plans/rounds/r29-fairy-fees.md#human-fixed-10-row--played)).
- **Fortress jail keys (experimental):** a player tried the same two pickups in the same order on
  released and repaired versions. The released version ended 20 rupees short; the repaired one
  paid the expected total, with one key held in both. Which pickup lost the 20 rupees is unknown.
  The original report of a reward that never appeared was not reproduced on either version
  ([9 December pair and limits](plans/rounds/r29-fortress-guards.md#played-paired-follow-up--9-december-2026)).

**Longshot 4.0.0 (2026-12-06), a Clawshot test build, not the published 0.3.8 download:**

- **Play and the tracker:** a player made a new seed, started it in a window, saved and continued through Play.
  The tracker followed the tested chests. Moving a Longshot 3 seed and Linux Play remain unplayed by hand.
- **After a graphics driver update:** Play asked the player to open the Longshot Launcher. After its preparation
  finished and the player started the game there once, Play worked again. Clawshot started no build.

**Longshot 4.0.0 (2026-12-07 and 08):**

- **Sheik's first adult arrival:** his Hookshot-area direction fitted its box ([played check](plans/rounds/r29-small-fixes.md#gate-and-play-result)).
- **Great Fairies:** shuffled Heart Container visits passed at the summit, Hyrule Castle,
  Death Mountain Crater and Ganondorf's Castle. The summit's second visit only healed and gave
  sister advice. Ganondorf's Castle showed a false Double Defense outline on that earlier visit;
  the fixed-10 visit on 8 December above did not. Other fountains, rewards and languages are not
  all played ([earlier visits](plans/rounds/r29-fairy-text.md#played-results)).
- **Dungeon-name hints:** one Temple of Time stone named a Small Key's dungeon legibly ([played check](plans/rounds/r29-hint-key-names.md#played-results)).
- **Dampé's dig:** his Royal Tomb directions were readable; the first completed paid dig at the
  instructed spot gave the native Piece of Heart. After Save and Continue, another soil gave an
  ordinary result. Earlier checks also showed the Boomerang and Megaton Hammer correctly ([played results](plans/rounds/r29-digging.md#played-results-on-the-shipped-flow)).

**Longshot 4.1.0 (2026-12-12), game version 1.1.1:**

- **Dampé's dig:** The shuffled Boomerang appeared without the Piece of Heart glow.
- **Medigoron:** He took 200 rupees from a full wallet before paying the shuffled rupee reward, which did not repeat.
- **Princess of Hyrule Castle:** The quest text was readable after Gohma's blue warp and the Deku Tree farewell
  with **Skip Kaepora's introductions** on.

In-game checks are credited to the people who reported them.

**Longshot rc.7 (2026-11-19):**

- **New seeds fix the free child sword on returning from adult.** The return check passed on Longshot rc.7.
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
  stayed open after reloading in testing.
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
  Her brief pop-in is cosmetic ([scenes played results](plans/rounds/r19-scenes.md#played-results-and-stock-only-correction--2026-11-20)).
- **Minuet lesson and ocarina stock (14:16):** adult Fairy Ocarina retained the native lesson before Boomerang;
  zero stock of both ocarinas went straight to the normal get. Continue/re-entry was not reported.
  [Minuet play record](plans/rounds/r19-scenes.md#minuet-v2-played-pass-and-accepted-logger-gap).
- **100-token reward (#12):** the first reward gave Hammer at 100 tokens, then the native repeating
  200-rupee gold payout ([100-token reward checks](plans/rounds/r19-tokens.md)).
- **Master Sword shuffle (16:21):** two unowned pulls, River chest acquisition/immediate equip/use,
  and the owned child/adult round trip passed. This is not a full playthrough or finale-refusal check
  ([Master Sword play record](plans/rounds/r19-sword.md#final-acceptance--candidate-v4-played-pass--ready)).

**Longshot 3.0.0 stable (2026-11-22/23):**

- **Ocarinas in chests:** the Fairy Ocarina and the Ocarina of Time show their model and text, in either order.
  The Ocarina of Time stays the one you play, also after Save and Continue.
  Saria's farewell, Zelda's escape and the moat looked as before.
- **Megaton Hammer:** one Hammer hit destroys a ground Beamos. Logic now also counts the adult's Hammer for cracked
  walls, boulders and bomb grottos, all broken with it in play, and as an adult weapon. King Dodongo, the
  Shadow Temple's skull pots and webs, eye switches, Bomb Flowers and the bosses keep their usual requirements
  ([logic reference](docs/logic.md)).
- **Ganon's trials:** count 1 end to end and count 2's first trial (see At a glance).
- **Very strong hints:** all ten Gossip Stone texts checked in a new game were correct.
- **Tracker:** ten gift checks read as collected from the game's own records ([Tracker guide](docs/tracker.md)).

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
  Skulltula: the player left its first drop, reset the area and picked up the next one once.
- **Ocarinas handed over by an NPC:** both ocarinas, won at the child Market Shooting Gallery, showed their model
  and text and were owned and selected afterwards. New seeds always build the model these hand-overs need.
- **Mirror Shield:** reflecting a Beamos's beam back at it destroys it; logic counts this
  ([logic reference](docs/logic.md)).
- **Potion shop:** in tests with no potion-shop change, the Kakariko Potion Shop sold a shuffled Deku
  Shield and both tunics. The earlier report of a shield that would not sell there was not reproduced, and no
  potion-shop fix is included (see Known issues).
- **Jabu-Jabu's Compass chest:** opened both with Ruto carried into the room and with her left outside.
- **Lake Hylia tree vines:** the wall that blocks the hook at the upper vines now stays only until you own the
  Longshot, wherever you found it, instead of until the Water Temple's Longshot chest is opened. Always on. On an
  adult save that owned the Longshot but had never opened that chest, the Longshot latched onto the vines and Link
  climbed (Longshot 3.2.0).

**Longshot 3.2.0 (2026-11-29 to 2026-12-01):**

- **Saria's farewell:** she held a single ocarina with shuffled event models on and off. The fix is already
  in 0.3.1; the unmodified game's pre-Gohma double is not a current Clawshot issue
  ([played record](plans/rounds/r24-pr43.md#kareems-tier1-play-report--2026-11-29-longshot320)).
- **Goron City's sign-puzzle grotto:** the short Hookshot reached its platform from the middle platform
  and returned by the posts. New seeds count that adult route; the Time Block is still absent
  ([played crossing](plans/rounds/r25-audit.md)).
- **Training Ground entrance eye:** the short Hookshot triggered the eye and dropped its chest.
  Logic retains the Lens requirement; no other eye is qualified by this check
  ([played scope](plans/rounds/r25-audit.md#gtg-lobby-eye-hs-played-pass-and-dc-closed--2026-12-01)).
- **Ocarina hand-overs:** both instruments worked from Saria's lesson, the moat, Skull Kid, the frogs and
  the adult Lost Woods scrub. The lesson and moat gave text-only grants; the other three showed the
  item-get animation. Finding Fairy after Time kept Time usable
  ([hand-over evidence](plans/rounds/r25-world-pickups.md)).
- **Fast Fortress:** one guard, key and rescue gave the Card; the other cells stayed empty and locked.
  The result survived Save/Continue. Shuffled jail keys, other arrivals and patrol/bridge continuations
  were not separately played ([Fortress scope](docs/settings.md#gerudo-fortress-carpenters)).
- **Big Poe count 1:** declining, selling one caught Poe and talking again worked; the bottle reward
  did not repeat after Save/Continue. Counts 2–9 have no new play claim
  ([Poe scope](docs/settings.md#big-poe-count-experimental)).
- **Extra hints:** Malon's invitation and one repeat, Dampé's diary, the Open Door altar and the frogs'
  first-prize offer were read without reported clipping. This does not qualify every branch or language
  ([what the player read](plans/rounds/r25-hints.md)).

**Longshot 3.2.0 (2026-12-01 to 03):**

- **Adult Fairy Ocarina:** on the unmodified game with a private edited save, a player took out the
  preselected Fairy without owning Time. Sun's Song was recognized; Epona's Song, Song of Storms at an
  unopened hole and Zelda's Lullaby at a Great Fairy gave their expected effects. Automated checks reached
  the Prelude and Minuet destinations; these were not human play checks. Other song responses and
  choosing a newly acquired Fairy from an empty instrument slot remain unplayed
  ([song evidence](plans/rounds/r26-adult-fairy-ocarina.md#policy-nine-response-switches)).
- **Crater paths:** Hover Boots reached Goron City from the Bolero island. With restored rocks, Hover
  passed the left grey boulder both ways; a jumping Hammer hit broke it with a void-out to the takeoff side.
  A later test confirmed crossing after the break. New-seed logic counts adult usable Hover Boots both ways;
  the summit-side Hammer descent also requires the Goron Tunic.
  The separate Great Fairy rock still needs the Hammer ([logic and limits](docs/logic.md)).
- **World pickups:** on Longshot 3.2.0, these pickups were tested during development. A second player
  checked Hammer use and reload at one rupee spot and Boomerang use at one boss heart; that test did not cover
  the Boomerang reload or blue warp. Full fanfare was seen at the listed Fairy/song source pairs, not every
  combination. Saria's tested farewell had no standard full get; Impa's tested unshuffled lesson looked
  unchanged. Existing farewell-skip and instrument-stock rules still apply
  ([played rows](plans/world-pickups.md)).

**Longshot 3.2.0 stable (2026-12-06), published 0.3.7 download:**

A player checked the tracker with prepared saves and the unmodified game, and checked the link in OBS itself:

- **Darunia's gift:** after the gift and a save, **Darunia's Dance** read **Collected (your save)**;
  Dodongo's Cavern's west alcove chest moved to in logic, without **Tracker adjustment**
  ([played results](plans/rounds/r27-tracker-seed.md#played-results)).
- **One bean at Zora's River:** buying it showed **Supplies on hand**. After planting, saving and reloading
  with no beans held, the ledge pickup needed no supplies; the Lost Woods bridge chest still read
  **Needs supplies**. Other bean plots and the chest-Bracelet adjustment remain unplayed
  ([scope](plans/rounds/r27-tracker-seed.md#played-results)).
- **Default OBS link:** on port 27345, one Browser Source kept working through a Clawshot restart and a
  change of seed; the `api/schema` address returned **Not Found**. Other OBS layouts and port changes
  remain untried ([played result](plans/rounds/r27-stable-obs.md#played-results)).

Story-dialogue skipping is not available yet; it is withdrawn for 0.2.3.

### Automated Great Fairy checks

All six fountains have a completed automated heart-reward visit on **Longshot 3.2.0 with
Clawshot 0.3.7**: Death Mountain summit, Hyrule Castle, Zora's Fountain, Desert Colossus,
Death Mountain Crater and Ganondorf's Castle. The selected cases verified the award, healed
hearts, farewell and return of movement. **These were not played by hand and were not run
on Longshot 4.** Not every reward/age combination or approach route is covered
([visit evidence and fixture limits](plans/rounds/r28-great-fairies.md)).

Later human checks on Longshot 4.0.0 covered four fountains as listed above; they do not turn these
older automated visits into hand play or qualify Zora's Fountain, Desert Colossus or every reward.

### Known issues

- **Mido on the path after Gohma.** With **Shorten the Great Deku Tree's story after Gohma (experimental)**
  on, a short fade replaces the path conversation with Mido, Saria and Navi; this was played on
  Longshot 4.1.0. With it off, the conversation is unchanged. Before the path cut existed, on a save
  where Link had already visited Zelda but the forest was still closed, Mido once spoke from off screen
  with the option on.
  The cause is unknown.

- **Fortress jail keys (experimental): leave it off for new seeds unless you accept the risk.**
  In one played seed on 0.3.8 and Longshot 4.0.0, a beaten guard's reward never appeared or paid,
  then counted as collected. 0.3.10 repairs one cause found in the game's files; in one paired
  check the released version ended 20 rupees short and the repaired version paid in full.
  The original no-appearance fault has not been reproduced on either version, so nobody can
  say it is gone. Losing a real jail key could leave the Gerudo card out of reach.
  Seeds made before 0.3.10 are not repaired. No workaround for a seed in progress is known
  ([played evidence and limits](plans/rounds/r29-fortress-guards.md#played-paired-follow-up--9-december-2026)).
- **Longshot 4 version and play scope.** Play follows your current
  launcher profile's chosen version, or the launcher's default if the profile names none,
  even for a seed already started on another 4.x version. It neither chooses the newest version
  nor switches to another built one when the selected version is unbuilt. Keep your launcher
  profile on 4.0.0 to continue using it. Detection was checked read-only on the earlier
  Launcher 2.0/Longshot 4.0.0 installation and again after Launcher 2.1.0 and an unbuilt 4.1.0
  were installed; it selected the profile's 4.0.0. The reporting player's folders were unavailable.
  Those folder checks alone did not establish whether the game would start. A player used **Play**
  to start, save and continue on Longshot 4.0.0. During development on Longshot 4.1.0, a player
  reported that pressing **Play** on a different seed switched Tracker, Checks and the OBS preview
  to it. Separate gameplay checks covered Dampé,
  Medigoron and the owl-skip quest on 4.1.0 with game version 1.1.1.
  On Windows, Longshot 4.3.1 and game 1.1.1, a community tester played seven short checks
  from prepared, edited saves on 23 December. No whole seed has been played on 4.3.1,
  and 4.2 has not been tried. These visits do not establish every Play workflow.
  Other real folder layouts and differing profile/default choices remain unplayed.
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
  The Tunic condition is a conservative logic decision after the no-Tunic heat report.
  The descent wearing the Tunic in a seed and the bean exits remain unplayed.
  Adult Hover Boots pass the left rock both ways, but the Great Fairy still needs the Hammer.
  Bolero's separate arrival guard is unchanged ([logic and limits](docs/logic.md)).
- **Older seed outputs can skip Dampé's first prize.** The former item-based selector always chose the second
  race with a Hookshot/Longshot owned. New seeds repair this, but do not rewrite an older seed's overlay.
  Seeds from 0.2.3 to 0.2.6 can need that missing item: look up `Graveyard Dampe Race Hookshot Chest` in their
  `spoiler.json`. 0.2.7 and 0.2.8 limited it to minor items instead; new repaired seeds remove that hold.
- **Malon may not teach Epona's Song.** A bug in the game itself (Nintendo fixed it in 1.1.2, which Longshot
  doesn't support yet); to be safe, learn the song as a child before your first trip to adult.
- **A shuffled shield on a potion-shop shelf may not sell;** buy it at another shop.
- **Saves started with older builds:** after an age-unusable item pickup, Save and Continue before using
  other items; changing areas does not clear the old item-bar jam. Newly generated seeds initialize an empty
  nut slot (0/20). A test confirmed child Bow first, then Boomerang use without a reload on 2026-11-12.
  Existing saves are not modified. `play-note.md` lists age-locked rewards but reveals item locations.
- **The game's own trading items share one displayed slot.** An adult trade item can hide the child's Cucco;
  Save and Continue does not fix that. Wake Talon and show Zelda's Letter before taking Anju's adult Pocket
  Egg. Newly generated seeds keep the adult trade chain vanilla. With **Child trade items** on, the Cucco and
  Zelda's Letter are shuffled and you choose each in the RB quick-select strip. Older Gift seeds may contain
  shuffled adult trade items.
- **Older Gift seeds could move the Gerudo Pass without clearing the guards.** Existing seeds and saves
  are not repaired. New seeds keep it at the captain after four rescues, or one with
  [Fast Fortress](docs/settings.md#gerudo-fortress-carpenters).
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
  your controller's. **Longshot v3.0.0-rc.2 kept Xbox button prompts** during the app check
  on 2026-11-13. Longshot merges button-prompt sizes into the mod's size table (Longshot README, *Mods*).
  The ocarina note interface is drawn separately.
- A Market guard-house crash on Hookshot 2.0.11 matched upstream Hookshot issue #1112 (Hookshot's GitHub
  repository has been offline since 2026-11-13); no fix is claimed here.
- **Voiced lines keep their original audio (cosmetic).** With zero Ganon trials, Rauru's replaced barrier
  first-view text shows over his original voiced line. Ganondorf's pre-fight subtitle naming the Light Arrow
  location shows during his skippable voiced line. Both seen on Longshot 3.0.0 (2026-11-21).

## Play a seed pack

1. Install [uv](https://docs.astral.sh/uv/getting-started/installation/).
2. Unzip the seed pack into **its own new folder outside your game dump and your Hookshot or Longshot folders**.
   Do not extract over another pack.
3. Run **`Make seed.bat`** and give it your own supported **`.nup` or `.nx` file, or extracted RomFS folder**.
   For Longshot 4, give the Launcher 2 folder or its data folder. For Hookshot or Longshot 3.x, give the game
   folder containing `bin`; a 3.x launcher folder works too. For an emulator, leave that answer blank.
   Wait for **Verified seed** before playing.
4. **Hookshot or Longshot:** quit the game and wait for any Longshot start or build to finish, then run
   **`Play seed.bat`**. Longshot 4 uses this pack's `profile/saves`; Hookshot and Longshot 3.x use its `user`
   folder. Start a **new game** unless continuing this pack's saves.
5. **Emulator, instead of Play:** **back up this game's entire emulator save folder first**.
   Copy the generated `seed/romfs` into the emulator's per-game mod folder as `<mod name>/romfs`,
   enable the mod and start a new game. For Lichii, the destination is
   `%APPDATA%\eden\load\0400486024DEC000\<mod name>\romfs`; enable it in **Properties > Add-ons**.

See the **[seed-pack guide](docs/seed-pack.md)** for detailed setup, version/digest checks, manual
Hookshot and Longshot mod folders and runtime troubleshooting. Packs contain the generator's source and
settings, not a ready-made game mod; Make builds it locally from your dump.

**Longshot without Play:** on [Longshot 4](docs/seed-pack.md#longshot-4-manual-mods-route), create a separate
profile and explicitly enable the seed as a local mod through the launcher's **Mods** page, not in the game folder.
On [Longshot 3.x](docs/seed-pack.md#longshot-manual-mods-route), manual loading uses your normal saves:
back them up first.

Hookshot, Longshot 3.x app Play and Lichii have recorded loading/play results. On Longshot 4.0.0, a player
started, saved and continued a new seed through app Play. On Longshot 4.1.0 with game version 1.1.1, the player
checked Dampé's shuffled dig prize, Medigoron's full-wallet purchase and the Castle quest text after skipping
the owl introduction. Seven short checks on Windows, Longshot 4.3.1 and game 1.1.1 used prepared,
edited saves on 23 December, not a whole seed. A whole seed on 4.3.1 has not been played;
4.2 has not been tried. Other emulator/console layouts remain unverified
in game. Use current mod-loading instructions, not an older overlay launcher. Keep packs separate and preserve saves.
Emulator New Game replaces this game's save progress: back up the entire save folder first. The pack's
isolated saves do not isolate emulator saves.

Questions, test packs and reports: **[Clawshot Discord](https://discord.gg/7R5ZXPcJqn)**. Paste settings strings
there inside single backticks (or with the UI's **Copy for Discord**). Never post a dump, generated mod, cache or save.

## Run from source

Use Python 3.12+ and uv. From a checkout, generate into a **new folder outside the repository and
game dump**; never overwrite a seed that might be in use:

```sh
uv sync --frozen
uv run python -m clawshot --help
uv run python -m clawshot --romfs C:/Games/OoT/romfs --seed 7 --out C:/Clawshot/seed-7
```

`--romfs` takes an extracted RomFS folder with the supported update applied, a `.nup`, an `.nx`, or a dump
folder that keeps the base game and its updates apart (`base/romfs` and `updates/<version>/romfs`,
the layout NUP packs from; an update may hold only its changed files). From a dump folder the newest
update is laid over the base, so it must be the supported one: today that is v131072 (Version 1.1.1). A later
game update is a different build, and Clawshot refuses it until it supports that build. For a `.nup`, an `.nx`
or a dump folder the generator first copies the files it reads to a temporary folder. The base game's
RomFS alone (Version 1.0.0) is refused; the UI accepts `base/romfs` picked inside a dump folder and uses the dump folder.
A default seed shuffles chests. To print settings without opening the dump, then replay them:

```sh
uv run python -m clawshot --shuffle Chest Shop Gift --print-settings
uv run python -m clawshot --romfs C:/Games/OoT/romfs --seed 7 --settings CS1 --out C:/Clawshot/seed-7-defaults
```

`CS1` alone means defaults; replace it with the **complete string printed by the first command**
to replay that command's choices. Explicit options override the string. Reproduction needs the
same seed, settings, generator source and world data, not just the same version label.

The output has `romfs/`, `play-note.md` (directions, warnings and item-location spoilers) and `spoiler.json` (all placements).
Load it using the [seed-pack guide's runtime instructions](docs/seed-pack.md); generation does not
start the game or check for new Clawshot versions. More options: [settings](https://github.com/hiKareeem/Clawshot/blob/main/docs/settings.md).
For logic ports and trackers: [logic reference](https://github.com/hiKareeem/Clawshot/blob/main/docs/logic.md).

## Development and contributions

The project lead directs AI coding agents that implement Clawshot. Automated tests check formats, logic and
output; the lead performs the in-game checks. A behavior change is not called working in game until
the lead has observed it; built and untested work is labelled above. Contributions from people are welcome.
The two project owners decide scope and merge changes.

Read [CONTRIBUTING.md](https://github.com/hiKareeem/Clawshot/blob/main/CONTRIBUTING.md)
for licensing, source restrictions, checks and evidence to
include. Start with a small, single-topic change, or discuss it on Discord. Do not submit game files
or anything generated from them, including in issues and attachments.

Maintainer plans and evidence are indexed in the [roadmap](plans/00-roadmap.md);
its linked planning records describe each change's scope and observations.

## Credits and licence

Clawshot's original code is [MIT licensed](LICENSE); the Lake Hylia Longshot-vine and freestanding-rupee
adaptations from [Goggles of Truth by AbyssDragonModding](https://github.com/AbyssDragonModding/Goggles-of-Truth)
are Apache-2.0, with the [full licence](src/clawshot/patch/_goggles/LICENSE.txt) and
[attribution note](src/clawshot/patch/_goggles/THIRD_PARTY.md) included in distributions.
[NOTICE](NOTICE) lists the pinned sources and licences: OoT Randomizer's world, rule language, search and fill;
Archipelago's safe fill swap; a55uka's NUP reader; and fab918's NX format specification, from which the NX reader
was written. Their work is credited without implying endorsement. Nintendo owns the game and its
trademarks; no part of it is included here.
