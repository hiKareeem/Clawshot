# Round 31 — player wording

The project lead requested anonymous play reports on 15 December 2026. **All replacements below are provisional
until the project lead has read them.** The observations, dates, versions, distinctions between separate runs and
limits on what was played still apply. No play row: the changes are to words, not how a seed is made or tracked.

## When the tracker cannot place a check

One warning now covers the applicable cases below, with the version comparison and advice given only once.
A check stays under **Other**, and the tracker reads the same gift records as before. The gift sentence retains
“need a seed made by”, which the [gift audit](../../src/clawshot/tracker/audit.py) uses to include that warning.

| Case | Before | After |
|---|---|---|
| Versions differ | This seed was made by {generator}; the tracker reads it with clawshot {installed}'s definitions. Checks or flags that changed between versions may show wrongly. | This seed was made with Clawshot {made}. You're using Clawshot {installed}. |
| Only the versions differ | As above | Checks that changed between versions may show the wrong status. Track this seed with the version that made it. |
| Version missing and a warning applies | No explanation of the missing version | This seed doesn't say which version made it. You're using Clawshot {installed}. |
| Unknown check | {n} of the seed's checks are not in this version's world data; they show under 'Other'. | The tracker doesn't recognize 1 check. Look under 'Other'. (Plural: {n} checks.) |
| Some gifts cannot be checked automatically | Gifts read from the game's own flags need a seed made by clawshot {installed}; this seed's gifts are read as before. | For some gifts, we need a seed made by this version to tell from your save if you got them. Mark those gifts by hand if they still look open. |
| Versions differ, unknown checks or gifts | No action given | Track this seed with the version that made it to see those checks in their areas. (For gifts alone, stop at “made it.”) |
| Same version, unknown check | Same unknown-check warning, no action given | This seed and tracker are both from Clawshot {installed}. [Unknown-check message.] This is a tracker problem. Please report it. |

The [reader](../../src/clawshot/tracker/seeds.py) compares **placement keys**, not labels or saved items.
No missing key found in the current world: the [world preparation](../../src/clawshot/generate/prepare.py)
comparison covers the complete map, shops, tokens, both key families, boss rewards and the two added checks
(Kokiri shopkeeper and Master Sword pedestal). A missing key can be simulated by giving the reader a smaller
index. An incomplete tracker index has happened before, for the [pedestal](../../docs/tracker.md).
Matching version strings alone cannot rule out a modified build or edited input. No player seeds were needed.

## Play reports and help

Line numbers refer to the text before this change, after the [earlier wording pass](r30-docs-player-terms.md).
The tables quote the changed strings or excerpts; unchanged text around a replacement is omitted. Real credits,
link destinations and evidence fields are not play reports. In particular, [stone matching](../../src/clawshot/census/hints.py)
discards the evidence half of each pair before returning names. The fast-start list **does** print the Mido
description, so its text is included. No change to the flags or to the hint text was needed.

[Regression coverage](../../tests/test_player_words.py) checks the two tester names in player prose, including
settings and choices, the pack, the play note, help, hints, the tracker, the README and the guides. It is not a
general detector of personal names and does not censor names supplied by players.


### [src/clawshot/app/settings.toml](../../src/clawshot/app/settings.toml)

| Line | Before | After |
|---|---|---|
| 41 | <code>Off by default; needs shuffled chests and Free time travel on for now. The pedestal's first pull gives a shuffled item instead of the Master Sword. Unless you start with it, find the Master Sword in a shuffled chest. You can find it as a child but use it only as an adult. The pedestal still moves Link between ages. Played on Longshot 3.0.0: pulls without the sword, finding and using it in a chest, and pulls with it. Rauru's reward message also names the pedestal item separately. On Longshot 4.1.0 with the short first pull enabled and Skip cinematics off, Kareem saw both rewards named. Returning to child and back gave no repeat.</code> | <code>Off by default; needs shuffled chests and Free time travel on for now. The pedestal's first pull gives a shuffled item instead of the Master Sword. Unless you start with it, find the Master Sword in a shuffled chest. You can find it as a child but use it only as an adult. The pedestal still moves Link between ages. Played on Longshot 3.0.0: pulls without the sword, finding and using it in a chest, and pulls with it. Rauru's reward message also names the pedestal item separately. On Longshot 4.1.0 with the short first pull enabled and Skip cinematics off, the game named both rewards. Returning to child and back gave no repeat.</code> |
| 118 | <code>With Gift shuffle on, keep songs at song rewards or allow them at other eligible shuffled checks, including Gold Skulltulas and floor Heart Pieces. Without Gift shuffle, songs stay at their usual sources. Logic counts either ocarina at lessons and for adult song use; no extra setting is needed. With only Fairy, Kareem got Sun’s Song recognition, Epona’s Song’s effect, Storms opening a hole and Lullaby calling a Great Fairy on Longshot 3.2.0. Automated checks reached the Prelude and Minuet destinations. Time blocks, Mido, Scarecrow summons, gossip-stone fairies and other warp escapes still count without individual play checks. If Link reaches a guarded lesson without an instrument, the game skips the performance and gives the reward.</code> | <code>With Gift shuffle on, keep songs at song rewards or allow them at other eligible shuffled checks, including Gold Skulltulas and floor Heart Pieces. Without Gift shuffle, songs stay at their usual sources. Logic counts either ocarina at lessons and for adult song use; no extra setting is needed. With only Fairy, a player got Sun’s Song recognition, Epona’s Song’s effect, Storms opening a hole and Lullaby calling a Great Fairy on Longshot 3.2.0. Automated checks reached the Prelude and Minuet destinations. Time blocks, Mido, Scarecrow summons, gossip-stone fairies and other warp escapes still count without individual play checks. If Link reaches a guarded lesson without an instrument, the game skips the performance and gives the reward.</code> |
| 138 | <code>Normal keeps all four jail rescues. Fast is Experimental: rescue only the carpenter in the yard-level cell, the first door on the left after dropping from the prison window. The other three cells are empty and stay locked, with no carpenter, guard or key. Logic needs one jail key and that one rescue. Played by Kareem, Longshot 3.2.0, 2026-11-30: one rescue (guard fight, key drop, cell and talk) gave the Gerudo Membership Card at once. After Save -&gt; Continue, the card result stayed as is and nothing repeated. The card is never a starting item. A save that already rescued a carpenter stays a normal four-rescue save.</code> | <code>Normal keeps all four jail rescues. Fast is Experimental: rescue only the carpenter in the yard-level cell, the first door on the left after dropping from the prison window. The other three cells are empty and stay locked, with no carpenter, guard or key. Logic needs one jail key and that one rescue. Played on Longshot 3.2.0, 2026-11-30: one rescue (guard fight, key drop, cell and talk) gave the Gerudo Membership Card at once. After Save -&gt; Continue, the card result stayed as is and nothing repeated. The card is never a starting item. A save that already rescued a carpenter stays a normal four-rescue save.</code> |
| 146 | <code>Five by default, the usual count. Experimental: choose how many Big Poes, from 1 to 9, the adult Poe Collector buys before giving his bottle reward, or the item shuffled there. Every sale still empties the bottle and pays the usual rupees and points; there is no free reward. Played by Kareem, Longshot 3.2.0, 2026-11-30, at count 1: one sale gave the bottle reward; repeat talk gave no additional reward. After Save -&gt; Continue, the reward result stayed as is and nothing repeated. Other counts have no new play claim. Zero and 10 are refused: 10 would collide with his separate 1000-point reward, which stays unchanged. Logic follows the selected count.</code> | <code>Five by default, the usual count. Experimental: choose how many Big Poes, from 1 to 9, the adult Poe Collector buys before giving his bottle reward, or the item shuffled there. Every sale still empties the bottle and pays the usual rupees and points; there is no free reward. Played on Longshot 3.2.0, 2026-11-30, at count 1: one sale gave the bottle reward; repeat talk gave no additional reward. After Save -&gt; Continue, the reward result stayed as is and nothing repeated. Other counts have no new play claim. Zero and 10 are refused: 10 would collide with his separate 1000-point reward, which stays unchanged. Logic follows the selected count.</code> |
| 204 | <code>Off by default. Skip the story scenes and dialogue before the dungeon reward. The blue warp, reward animation, menu and the Great Deku Tree's farewell still play. Pick up the separate boss heart reward in Gohma's room. On Longshot 4.1.0 with Skip cinematics off, Kareem got the normal and shuffled dungeon rewards in separate games. Mido and Saria's scenes still played on the way out. Taking the warp again did not repeat the story or rewards. You may see brief camera cuts before the reward. This option leaves the path conversation unchanged. Once, on a save where Link had already visited Zelda but the forest was still closed, Mido spoke from off screen. The cause is unknown.</code> | <code>Off by default. Skip the story scenes and dialogue before the dungeon reward. The blue warp, reward animation, menu and the Great Deku Tree's farewell still play. Pick up the separate boss heart reward in Gohma's room. On Longshot 4.1.0 with Skip cinematics off, separate tests gave the normal dungeon reward and a shuffled one. Mido and Saria's scenes still played on the way out. Taking the warp again did not repeat the story or rewards. You may see brief camera cuts before the reward. This option leaves the path conversation unchanged. Once, on a save where Link had already visited Zelda but the forest was still closed, Mido spoke from off screen. The cause is unknown.</code> |
| 209 | <code>Off by default. Complete the normal courtyard arrival with its two assigned checks and Impa's Field send-off; does not skip Egg/Talon/guards or grant starting items. During development, Kareem got Zelda's Letter with either Zelda's Lullaby or a shuffled song on Longshot 4.0.0 (Skip cinematics on) and 4.1.0 (off). On 4.0.0 the rewards did not repeat after Save/Continue. On 4.1.0 the shuffled song worked in Hyrule Field and both rewards survived a reload.</code> | <code>Off by default. Complete the normal courtyard arrival with its two assigned checks and Impa's Field send-off; does not skip Egg/Talon/guards or grant starting items. In development tests, Link received Zelda's Letter with either Zelda's Lullaby or a shuffled song on Longshot 4.0.0 (Skip cinematics on) and 4.1.0 (off). On 4.0.0 the rewards did not repeat after Save/Continue. On 4.1.0 the shuffled song worked in Hyrule Field and both rewards survived a reload.</code> |
| 214 | <code>Off by default. Shorten the first pull, Chamber of Sages and first adult Sheik meeting. Keep the separate pedestal and Rauru rewards, adulthood and story progress. Does not grant Prelude, complete Forest or change later time travel. Separate from Fast start. During development, Kareem played the first pull and later Prelude lesson on Longshot 4.0.0 (Skip cinematics on) and 4.1.0 (off). On 4.1.0 with the sword shuffled, he saw the pedestal notice, returned to child and pulled again without the sword. Neither reward nor its message repeated. Link may face away during the messages.</code> | <code>Off by default. Shorten the first pull, Chamber of Sages and first adult Sheik meeting. Keep the separate pedestal and Rauru rewards, adulthood and story progress. Does not grant Prelude, complete Forest or change later time travel. Separate from Fast start. Development tests covered the first pull and later Prelude lesson on Longshot 4.0.0 (Skip cinematics on) and 4.1.0 (off). On 4.1.0 with the sword shuffled, the player saw the pedestal notice, returned to child and pulled again without the sword. Neither reward nor its message repeated. Link may face away during the messages.</code> |
| 220 | <code>On by default. Changes only scene models, not grants or text: gift and reward scenes show the item the seed gives there. Played instruments keep their native models. Songs show their ocarina and effect, except Sun's Song's effect does not follow the moving prop at Saria's farewell or Zelda's moat throw. Native poses can clip; Link holds the moat item by its model's centre, beside his still-visible equipped ocarina. Off keeps native scene models. In every seed Saria's farewell uses the single-ocarina fix, and get windows plus marked gift/prize words name the reward. Unmarked lines and languages stay unchanged; merchant offers keep their words, and Talon's first-prize lines stay neutral. BBender played it on Longshot 3.2.0, and Kareem replayed Saria's farewell, Zelda's moat throw and Gohma's heart there before it merged; remaining limits are in plans/event-items.md.</code> | <code>On by default. Changes only scene models, not grants or text: gift and reward scenes show the item the seed gives there. Played instruments keep their native models. Songs show their ocarina and effect, except Sun's Song's effect does not follow the moving prop at Saria's farewell or Zelda's moat throw. Native poses can clip; Link holds the moat item by its model's centre, beside his still-visible equipped ocarina. Off keeps native scene models. In every seed Saria's farewell uses the single-ocarina fix, and get windows plus marked gift/prize words name the reward. Unmarked lines and languages stay unchanged; merchant offers keep their words, and Talon's first-prize lines stay neutral. It was played on Longshot 3.2.0. A second player replayed Saria's farewell, Zelda's moat throw and Gohma's heart there before it merged; remaining limits are in plans/event-items.md.</code> |
| 354 | <code>Heart Containers left by bosses can hold a Heart Container, a Piece of Heart, shields, a red rupee, the Boomerang, the Megaton Hammer or either ocarina, and a song when Gifts and songs is on and Song placement is Anywhere supported. King Dodongo's replacement shield was collected without adding a heart and did not return in Kareem's test. Both ocarinas were played at Queen Gohma's heart. Prelude of Light was picked up there, then played to warp and again after Continue; Zelda's Lullaby has pickup/no-respawn evidence, not a separately demonstrated use. They can also hold the Iron and Hover Boots, the Mirror Shield, the Kokiri and Biggoron Swords, both tunics, the Lenses of Truth, the Echo Gem, the three spells, the Gift of Halved Damage and the Ice and Light Arrows. Of these fifteen, only the Lenses of Truth, the Ice Arrows, Nayru's Love and the Zora Tunic were played at a boss heart, by BBender during development; the other eleven are built the same way and were not played there. Boss hearts can also hold Arrows (5) and (10), Bombs (5), Bombchus (5), Deku Nuts (5), a Deku Stick and the Deku Nut and Deku Stick Capacity upgrades. Ammo shows its usual small get and is still picked up, without adding anything, when its container is full; Bombchus show the full get only the first time. BBender played Bombs (5) and both capacity upgrades at boss hearts on Longshot 4.1.0; the other ammo is built the same way and was not played there. Other source/reward combinations are not all played. Whatever lies here, a red rupee included, is picked up with the pick-up button, like the heart it replaces, and the Boomerang and Hookshot cannot fetch it.</code> | <code>Heart Containers left by bosses can hold a Heart Container, a Piece of Heart, shields, a red rupee, the Boomerang, the Megaton Hammer or either ocarina, and a song when Gifts and songs is on and Song placement is Anywhere supported. King Dodongo's replacement shield was collected without adding a heart and did not return in testing. Both ocarinas were played at Queen Gohma's heart. Prelude of Light was picked up there, then played to warp and again after Continue; Zelda's Lullaby has pickup/no-respawn evidence, not a separately demonstrated use. They can also hold the Iron and Hover Boots, the Mirror Shield, the Kokiri and Biggoron Swords, both tunics, the Lenses of Truth, the Echo Gem, the three spells, the Gift of Halved Damage and the Ice and Light Arrows. Of these fifteen, only the Lenses of Truth, the Ice Arrows, Nayru's Love and the Zora Tunic were played at a boss heart during development; the other eleven are built the same way and were not played there. Boss hearts can also hold Arrows (5) and (10), Bombs (5), Bombchus (5), Deku Nuts (5), a Deku Stick and the Deku Nut and Deku Stick Capacity upgrades. Ammo shows its usual small get and is still picked up, without adding anything, when its container is full; Bombchus show the full get only the first time. Play at boss hearts covered Bombs (5) and both capacity upgrades on Longshot 4.1.0; the other ammo is built the same way and was not played there. Other source/reward combinations are not all played. Whatever lies here, a red rupee included, is picked up with the pick-up button, like the heart it replaces, and the Boomerang and Hookshot cannot fetch it.</code> |
| 355 | <code>Pieces of Heart lying around the world can hold the same rewards as boss hearts, the Fairy Ocarina, the Boomerang and the Megaton Hammer included. The ranch tower's replacement shield was collected and equipped without adding a heart piece in Kareem's test. Of the fifteen newer rewards named at boss hearts, only the Kokiri Sword, Din's Fire, the Light Arrows and the Goron Tunic were played at a heart-piece spot, by BBender during development. They also hold the same ammo and capacity upgrades as boss hearts; of these BBender played Arrows (10), Bombchus (5) and the red rupee at a heart-piece spot on Longshot 4.1.0. Whatever lies here, a red rupee included, is picked up with the pick-up button, like the heart it replaces, and the Boomerang and Hookshot cannot fetch it.</code> | <code>Pieces of Heart lying around the world can hold the same rewards as boss hearts, the Fairy Ocarina, the Boomerang and the Megaton Hammer included. The ranch tower's replacement shield was collected and equipped without adding a heart piece in testing. Of the fifteen newer rewards named at boss hearts, only the Kokiri Sword, Din's Fire, the Light Arrows and the Goron Tunic were played at a heart-piece spot during development. They also hold the same ammo and capacity upgrades as boss hearts; play covered Arrows (10), Bombchus (5) and the red rupee at a heart-piece spot on Longshot 4.1.0. Whatever lies here, a red rupee included, is picked up with the pick-up button, like the heart it replaces, and the Boomerang and Hookshot cannot fetch it.</code> |
| 358 | <code>Experimental, off in Defaults and Recommended. Ordinary green, blue, red and purple rupees lying in the world can hold other rewards; rupees from pots, crates, enemies and scrubs, and silver rupees, stay as usual. Each spot is saved on its own and stays collected, as child and as adult. Every spot, in water and in Zora's River's current too, can hold Heart Containers, Pieces of Heart, Deku and Hylian Shields, rupees, the Boomerang, the Megaton Hammer, both ocarinas and, when Gifts and songs is on and Song placement is Anywhere supported, songs. They can also hold the Iron and Hover Boots, the Mirror Shield, the Kokiri and Biggoron Swords, both tunics, the Lenses of Truth, the Echo Gem, the three spells, the Gift of Halved Damage and the Ice and Light Arrows, each played once at one rupee spot by BBender during development; not other major items. They also hold Arrows (5) and (10), Bombs (5), Bombchus (5), Deku Nuts (5), a Deku Stick and the Deku Nut and Deku Stick Capacity upgrades; BBender played Bombs (5), Bombchus (5), Deku Nuts (5) and a Deku Stick at rupee spots on Longshot 4.1.0, the rest is built the same way. Kareem tried each kind of spot, but not every spot or reward. In the river his rewards stayed put in the current. Whatever lies at a rupee spot, hearts and heart pieces included, is collected by walking into it, like a rupee, and shows the item's own get (the small one for ammo); the Boomerang and Hookshot can fetch it.</code> | <code>Experimental, off in Defaults and Recommended. Ordinary green, blue, red and purple rupees lying in the world can hold other rewards; rupees from pots, crates, enemies and scrubs, and silver rupees, stay as usual. Each spot is saved on its own and stays collected, as child and as adult. Every spot, in water and in Zora's River's current too, can hold Heart Containers, Pieces of Heart, Deku and Hylian Shields, rupees, the Boomerang, the Megaton Hammer, both ocarinas and, when Gifts and songs is on and Song placement is Anywhere supported, songs. They can also hold the Iron and Hover Boots, the Mirror Shield, the Kokiri and Biggoron Swords, both tunics, the Lenses of Truth, the Echo Gem, the three spells, the Gift of Halved Damage and the Ice and Light Arrows, each played once at one rupee spot during development; not other major items. They also hold Arrows (5) and (10), Bombs (5), Bombchus (5), Deku Nuts (5), a Deku Stick and the Deku Nut and Deku Stick Capacity upgrades; play covered Bombs (5), Bombchus (5), Deku Nuts (5) and a Deku Stick at rupee spots on Longshot 4.1.0; the rest is built the same way. A second player tried each kind of spot, but not every spot or reward. In the river the rewards stayed put in the current. Whatever lies at a rupee spot, hearts and heart pieces included, is collected by walking into it, like a rupee, and shows the item's own get (the small one for ammo); the Boomerang and Hookshot can fetch it.</code> |
| 376 | <code>Experimental. Rescue only the carpenter in the yard-level cell, the first door on the left after dropping from the prison window. The other three cells are empty and stay locked, with no carpenter, guard or key; their three jail-key checks and keys are not in the seed, so Fortress jail key shuffle moves one key. Played by Kareem, Longshot 3.2.0, 2026-11-30: one rescue (guard fight, key drop, cell and talk) gave the Gerudo Membership Card at once. After Save -&gt; Continue, the card result stayed as is and nothing repeated. The card is never a starting item. A New Game changes on its first Fortress arrival; an older save changes only while no carpenter has been rescued.</code> | <code>Experimental. Rescue only the carpenter in the yard-level cell, the first door on the left after dropping from the prison window. The other three cells are empty and stay locked, with no carpenter, guard or key; their three jail-key checks and keys are not in the seed, so Fortress jail key shuffle moves one key. Played on Longshot 3.2.0, 2026-11-30: one rescue (guard fight, key drop, cell and talk) gave the Gerudo Membership Card at once. After Save -&gt; Continue, the card result stayed as is and nothing repeated. The card is never a starting item. A New Game changes on its first Fortress arrival; an older save changes only while no carpenter has been rescued.</code> |

### [src/clawshot/generate/__init__.py](../../src/clawshot/generate/__init__.py)

| Line | Before | After |
|---|---|---|
| 442 | <code>without a reload passed Kareem's 2026-11-12 check.</code> | <code>without a reload passed the 2026-11-12 check.</code> |
| 490 | <code>progressive (Kareem, 2026-11-13); no setting turns them back into fixed items.</code> | <code>progressive (confirmed 2026-11-13); no setting turns them back into fixed items.</code> |

### [src/clawshot/pack/templates/READ ME FIRST.txt](../../src/clawshot/pack/templates/READ%20ME%20FIRST.txt)

| Line | Before | After |
|---|---|---|
| 79 | <code>controller's. Longshot v3.0.0-rc.2 kept Xbox prompts correctly in Kareem's</code> | <code>controller's. Longshot v3.0.0-rc.2 kept Xbox prompts correctly in the</code> |
| 82 | <code>use without a reload passed Kareem's 2026-11-12 check.</code> | <code>use without a reload passed the 2026-11-12 check.</code> |

### [src/clawshot/data/fast_start.toml](../../src/clawshot/data/fast_start.toml)

| Line | Before | After |
|---|---|---|
| 38 | <code>skips = "Mido blocking the path to the Great Deku Tree until Link has the Kokiri Sword and a shield; he stands aside from the start. Either Deku or Hylian Shield works (Kareem, 2026-11-08)."</code> | <code>skips = "Mido blocking the path to the Great Deku Tree until Link has the Kokiri Sword and a shield; he stands aside from the start. Either Deku or Hylian Shield works (confirmed 2026-11-08)."</code> |

### [README.md](../../README.md)

| Line | Before | After |
|---|---|---|
| 55 | <code>… game version 1.1.1, Kareem</code> | <code>… game version 1.1.1, a player</code> |
| 64 | <code>… your own dump. Kareem verified app Play on …</code> | <code>… your own dump. Tests confirmed app Play on …</code> |
| 66 | <code>… progress survived reload. His later in-game checks ran …</code> | <code>… progress survived reload. Later in-game checks ran …</code> |
| 70 | <code>On **Longshot 4.0.0**, Kareem made a new …</code> | <code>On **Longshot 4.0.0**, a player made a new …</code> |
| 71 | <code>… the tracker followed his tested chests (2026-12-06, …</code> | <code>… the tracker followed the tested chests (2026-12-06, …</code> |
| 84 | <code>… as collected after Kareem got</code> | <code>… as collected after the player got</code> |
| 85 | <code>them in game. Kareem checked Darunia's gift and Zora's River bean readings on Longshot 3.2.0, and tested</code> | <code>them in game. Tests covered Darunia's gift and Zora's River bean readings on Longshot 3.2.0 and</code> |
| 86 | <code>chests on 4.0.0. Other …</code> | <code>chest tracking on 4.0.0. Other …</code> |
| 146 | <code>Kareem checked each one's model, …</code> | <code>Tests covered each one's model, …</code> |
| 150 | <code>… with Gift shuffle:** Kareem confirmed the first two …</code> | <code>… with Gift shuffle:** in-game checks covered the first two …</code> |
| 151 | <code>… at both galleries. He also saw the …</code> | <code>… at both galleries. The player also saw the …</code> |
| 159 | <code>unchanged. Kareem played both on Longshot 3.2.0 …</code> | <code>unchanged. Both were played on Longshot 3.2.0 …</code> |
| 176 | <code>Kareem checked the directions, an …</code> | <code>Tests covered the directions, an …</code> |
| 187 | <code>Kareem passed the purchases, saved …</code> | <code>In-game checks confirmed the purchases, saved …</code> |
| 200 | <code>Kareem reports the Hyrule Field day/night clock working as expected in his seeds since then (2026-11-21); the</code> | <code>The Hyrule Field day/night clock reportedly worked as expected in later seeds (2026-11-21); the</code> |
| 233 | <code>… Longshot rc.2 (2026-11-13), Kareem passed Mido's Hookshot→Longshot and …</code> | <code>… Longshot rc.2 (2026-11-13), tests passed for Mido's Hookshot→Longshot and …</code> |
| 238 | <code>… On Longshot 4.1.0, Kareem saw the small …</code> | <code>… On Longshot 4.1.0, the player saw the small …</code> |
| 255 | <code>… prices and appearance:** Kareem's visit to Ganondorf's …</code> | <code>… prices and appearance:** a test visit to Ganondorf's …</code> |
| 259 | <code>… jail keys (experimental):** Kareem tried the same …</code> | <code>… jail keys (experimental):** a player tried the same …</code> |
| 267 | <code>… and the tracker:** Kareem made a new …</code> | <code>… and the tracker:** a player made a new …</code> |
| 268 | <code>The tracker followed his tested chests. Moving …</code> | <code>The tracker followed the tested chests. Moving …</code> |
| 269 | <code>… update:** Play asked him to open the …</code> | <code>… update:** Play asked the player to open the …</code> |
| 270 | <code>finished and he started the game …</code> | <code>finished and the player started the game …</code> |
| 296 | <code>… returning from adult.** Kareem passed the return check on Longshot rc.7.</code> | <code>… returning from adult.** The return check passed on Longshot rc.7.</code> |
| 310 | <code>… after reloading in Kareem's check.</code> | <code>… after reloading in testing.</code> |
| 344 | <code>… and bomb grottos, which Kareem broke with it in game, and as an …</code> | <code>… and bomb grottos, all broken with it in play, and as an …</code> |
| 367 | <code>Skulltula: Kareem left its first …</code> | <code>Skulltula: the player left its first …</code> |
| 372 | <code>… **Potion shop:** in Kareem's tests with no …</code> | <code>… **Potion shop:** in tests with no …</code> |
| 373 | <code>… and both tunics. His earlier report of …</code> | <code>… and both tunics. The earlier report of …</code> |
| 404 | <code>([what Kareem read](plans/rounds/r25-hints.md)).</code> | <code>([what the player read](plans/rounds/r25-hints.md)).</code> |
| 408 | <code>… private edited save, Kareem took out the</code> | <code>… private edited save, a player took out the</code> |
| 416 | <code>Kareem later confirmed crossing after …</code> | <code>A later test confirmed crossing after …</code> |
| 419 | <code>… on Longshot 3.2.0, BBender tested these pickups during development. Kareem separately</code> | <code>… on Longshot 3.2.0, these pickups were tested during development. A second player</code> |
| 420 | <code>… one boss heart; he did not verify</code> | <code>… one boss heart; that test did not cover</code> |
| 428 | <code>Kareem checked the tracker …</code> | <code>A player checked the tracker …</code> |
| 458 | <code>… path conversation unchanged. Kareem tried it on Longshot 4.1.0. …</code> | <code>… path conversation unchanged. This was tried on Longshot 4.1.0. …</code> |
| 478 | <code>used 4.0.0. Kareem played the Dampé, Medigoron …</code> | <code>used 4.0.0. Play covered the Dampé, Medigoron …</code> |
| 492 | <code>… logic decision after Kareem's no-Tunic heat report.</code> | <code>… logic decision after the no-Tunic heat report.</code> |
| 505 | <code>nut slot (0/20). Kareem verified child Bow first, …</code> | <code>nut slot (0/20). A test confirmed child Bow first, …</code> |
| 523 | <code>… button prompts** during Kareem's app check</code> | <code>… button prompts** during the app check</code> |
| 558 | <code>… On Longshot 4.0.0, Kareem</code> | <code>… On Longshot 4.0.0, a player</code> |
| 559 | <code>… game version 1.1.1, Kareem</code> | <code>… game version 1.1.1, the player</code> |
| 605 | <code>Kareem directs AI coding …</code> | <code>The project lead directs AI coding …</code> |
| 606 | <code>output; Kareem performs the in-game …</code> | <code>output; the lead performs the in-game …</code> |
| 607 | <code>he has observed it; …</code> | <code>the lead has observed it; …</code> |
| 608 | <code>Kareem and his co-owner decide scope and …</code> | <code>The two project owners decide scope and …</code> |

### [docs/logic.md](../../docs/logic.md)

| Line | Before | After |
|---|---|---|
| 49 | <code>… retrieval failed in BBender's report and the native …</code> | <code>… retrieval failed in a reported test and the native …</code> |
| 55 | <code>… permanently lit candle: Kareem</code> | <code>… permanently lit candle: a player</code> |
| 64 | <code>… Ground lobby eye:** Kareem's short Hookshot activated …</code> | <code>… Ground lobby eye:** the short Hookshot activated …</code> |
| 78 | <code>predicate, as Kareem accepted on 2026-11-30 for …</code> | <code>predicate, as approved on 2026-11-30 for …</code> |
| 97 | <code>Kareem confirmed this requirement on 2026-11-27. Child …</code> | <code>This requirement was confirmed in play on 2026-11-27. Child …</code> |
| 105 | <code>Kareem, Longshot 3.2.0, Clawshot 0.2.6 (2026-11-24), saw sideways sword …</code> | <code>On Longshot 3.2.0 with Clawshot 0.2.6 (2026-11-24), a player saw sideways sword …</code> |
| 110 | <code>… are closed (`remake/pot_drops.toml`): Kareem found Goron</code> | <code>… are closed (`remake/pot_drops.toml`): in testing, Goron</code> |
| 120 | <code>… the local-pot exception:** Kareem broke its crate, …</code> | <code>… the local-pot exception:** a player broke its crate, …</code> |
| 135 | <code>Kareem broke walls of …</code> | <code>A player broke walls of …</code> |
| 141 | <code>Hammer: Kareem destroyed one with a single Hammer hit (Longshot 3.0.0, 2026-11-23). …</code> | <code>Hammer: a single Hammer hit destroyed one (Longshot 3.0.0, 2026-11-23). …</code> |
| 142 | <code>… not merely blocking (Kareem,</code> | <code>… not merely blocking (tested on</code> |
| 143 | <code>… not cracked walls. Kareem accepted</code> | <code>… not cracked walls. The project lead approved</code> |
| 167 | <code>On Longshot 4.1.0, Kareem opened the shortcut …</code> | <code>On Longshot 4.1.0, a player opened the shortcut …</code> |
| 172 | <code>… him in logic. Kareem's repeated arrows</code> | <code>… him in logic. Repeated arrows</code> |
| 186 | <code>… Bomb Bag (0.2.9).** Kareem (Longshot 3.2.0, a …</code> | <code>… Bomb Bag (0.2.9).** In testing (Longshot 3.2.0, a …</code> |
| 188 | <code>… amount appeared once he had the bag. …</code> | <code>… amount appeared once Link had the bag. …</code> |
| 208 | <code>On Longshot 4.1.0, Kareem bought bombs at …</code> | <code>On Longshot 4.1.0, a player bought bombs at …</code> |
| 209 | <code>he saw 30/30 and …</code> | <code>the player saw 30/30 and …</code> |
| 210 | <code>… were refused. With one he could play.</code> | <code>… were refused. With a bag, Bowling worked.</code> |
| 222 | <code>… wallet upgrade (2026-11-26), Kareem bought the Giant's …</code> | <code>… wallet upgrade (2026-11-26), a player bought the Giant's …</code> |
| 224 | <code>(2026-11-27) he bought shuffled items …</code> | <code>(2026-11-27) the same player bought shuffled items …</code> |
| 238 | <code>… need their bag. Kareem played it on Longshot 3.2.0 …</code> | <code>… need their bag. It was played on Longshot 3.2.0 …</code> |
| 246 | <code>Kareem tested rc.7 unmodded, Debug-made adult with …</code> | <code>A player tested unmodded rc.7 as a Debug-made adult with …</code> |
| 258 | <code>… the downstream wall. Kareem met it going …</code> | <code>… the downstream wall. A player met it going …</code> |
| 264 | <code>Kareem reported bomb/Hammer entry …</code> | <code>A player reported bomb/Hammer entry …</code> |
| 283 | <code>… were reported by Kareem on Longshot3.2.0; the …</code> | <code>… were reported by a player on Longshot3.2.0; the …</code> |
| 307 | <code>… Lake letter pair. Kareem's five sessions</code> | <code>… Lake letter pair. Five sessions</code> |
| 342 | <code>**Progressive copies (Kareem, 2026-11-13; `plans/03-game-data.md` section 47).** …</code> | <code>**Progressive copies (2026-11-13; `plans/03-game-data.md` section 47).** …</code> |
| 370 | <code>**Played evidence (Kareem, 2026-11-12, 21:15):** switching ages …</code> | <code>**Played evidence (2026-11-12, 21:15):** switching ages …</code> |
| 415 | <code>Kareem reports the Hyrule Field day/night clock working as expected in his seeds (2026-11-21); the</code> | <code>The Hyrule Field day/night clock reportedly worked as expected in later seeds (2026-11-21); the</code> |
| 430 | <code>**every seed** (Kareem, 2026-12-01), not the …</code> | <code>**every seed** (decision, 2026-12-01), not the …</code> |
| 432 | <code>… returns indoors too (Kareem, played 2026-11-17),</code> | <code>… returns indoors too (played 2026-11-17),</code> |
| 437 | <code>… Kakariko is unchanged. Kareem's no-Hookshot</code> | <code>… Kakariko is unchanged. The no-Hookshot</code> |
| 444 | <code>… timed prize resume. Kareem played these paths on Longshot</code> | <code>… timed prize resume. These paths were played on Longshot</code> |
| 457 | <code>Kareem reached Goron City …</code> | <code>A player reached Goron City …</code> |
| 458 | <code>His first summit check …</code> | <code>The first summit check …</code> |
| 459 | <code>rocks, he passed the standing …</code> | <code>rocks, the player passed the standing …</code> |
| 461 | <code>On 2026-12-03 he confirmed crossing after …</code> | <code>On 2026-12-03 the player confirmed crossing after …</code> |
| 462 | <code>… the route in his own seed with …</code> | <code>… the route in the player's own seed with …</code> |
| 464 | <code>… heat report, not Kareem</code> | <code>… heat report, not a</code> |
| 486 | <code>… from time travel. Kareem passed the child-return repair on Longshot rc.7</code> | <code>… from time travel. The child-return repair passed on Longshot rc.7</code> |
| 518 | <code>On Longshot 4.1.0, Kareem reproduced the blockage before the fix. With the fix he could pass</code> | <code>On Longshot 4.1.0, a player reproduced the blockage before the fix. With the fix the player could pass</code> |
| 525 | <code>… the instrument/song/send-off prerequisites. Kareem opened it before …</code> | <code>… the instrument/song/send-off prerequisites. A player opened it before …</code> |
| 559 | <code>Kareem verified Saria before Darunia …</code> | <code>Tests confirmed Saria before Darunia …</code> |
| 565 | <code>… on Longshot 4.1.0, Kareem</code> | <code>… on Longshot 4.1.0, a player</code> |
| 567 | <code>he tried the white …</code> | <code>the player tried the white …</code> |
| 568 | <code>… the reward, so Kareem</code> | <code>… the reward, so the player</code> |
| 571 | <code>… also requires `Epona`: Kareem found in game that</code> | <code>… also requires `Epona`: in play,</code> |
| 576 | <code>Kareem got stuck at …</code> | <code>A player got stuck at …</code> |
| 595 | <code>… the Boomerang immediately. Kareem</code> | <code>… the Boomerang immediately. The player</code> |
| 603 | <code>… got the item. Kareem passed the child and adult checks on</code> | <code>… got the item. The child and adult checks passed on</code> |
| 606 | <code>save, Kareem took out a …</code> | <code>save, a player took out a …</code> |
| 607 | <code>Hyrule Field. He then played Epona's …</code> | <code>Hyrule Field. The player then played Epona's …</code> |
| 714 | <code>New-game prevention passed Kareem's Bow-first/Boomerang check on …</code> | <code>New-game prevention passed the Bow-first/Boomerang check on …</code> |
| 828 | <code>… and source-Hash metadata. Kareem selected</code> | <code>… and source-Hash metadata. The project lead chose</code> |

### [docs/settings.md](../../docs/settings.md)

| Line | Before | After |
|---|---|---|
| 34 | <code>Kareem played it on Longshot 3.2.0 …</code> | <code>It was played on Longshot 3.2.0 …</code> |
| 45 | <code>… trick withdrawn (0.3.1).** Kareem's in-game check on</code> | <code>… trick withdrawn (0.3.1).** An in-game check on</code> |
| 173 | <code>… adult's short Hookshot (Kareem, Longshot 3.2.0); its …</code> | <code>… adult's short Hookshot (tested on Longshot 3.2.0); its …</code> |
| 180 | <code>… Lake letter pair). Kareem's five source/body-family sessions and BBender's later item plays are not a played pass of every source/reward pair. “Native rupee colours …</code> | <code>… Lake letter pair). Five sessions across spot types and a second player's later item tests did not cover every spot and reward together. “Native rupee colours …</code> |
| 190 | <code>Kareem later accepted shuffled Heart Container …</code> | <code>Later tests passed for shuffled Heart Container …</code> |
| 202 | <code>… have ordinary results. Kareem checked the directions, an …</code> | <code>… have ordinary results. Tests covered the directions, an …</code> |
| 209 | <code>… River current:** in Kareem's session, rewards lying in …</code> | <code>… River current:** in testing, rewards lying in …</code> |
| 223 | <code>… Longshot 3.2.0 (2026-11-25) Kareem checked each of these …</code> | <code>… Longshot 3.2.0 (2026-11-25) tests covered each of these …</code> |
| 282 | <code>BBender's H1/H2/TG2/TB3/TB4/SP1 records span …</code> | <code>The H1/H2/TG2/TB3/TB4/SP1 records span …</code> |
| 285 | <code>… Time is owned/selected; Kareem confirmed both instruments …</code> | <code>… Time is owned/selected; a player confirmed both instruments …</code> |
| 291 | <code>delivery is unchanged. Kareem's daylight Market GS gave …</code> | <code>delivery is unchanged. In daylight, the Market GS gave …</code> |
| 296 | <code>recur: BBender's 2026-12-02 run at …</code> | <code>recur: a 2026-12-02 run at …</code> |
| 310 | <code>… Defaults and Recommended. BBender tested the additional …</code> | <code>… Defaults and Recommended. A player tested the additional …</code> |
| 319 | <code>… nuts need nothing. BBender played these on Longshot 4.1.0 …</code> | <code>… nuts need nothing. Tests covered these rewards on Longshot 4.1.0 …</code> |
| 321 | <code>… at boss hearts. Kareem also collected Bombchus (5) …</code> | <code>… at boss hearts. Another player collected Bombchus (5) …</code> |
| 324 | <code>… leaving the valley. BBender's 2026-12-08 runs on …</code> | <code>… leaving the valley. The 2026-12-08 runs on …</code> |
| 331 | <code>BBender tested the Lost …</code> | <code>A player tested the Lost …</code> |
| 337 | <code>… Great Fairy). In BBender's Saria farewell check …</code> | <code>… Great Fairy). In the Saria farewell check …</code> |
| 378 | <code>… Time-ocarina lessons passed Kareem's check. On Longshot 3.0.0 …</code> | <code>… Time-ocarina lessons passed in testing. On Longshot 3.0.0 …</code> |
| 390 | <code>off (Kareem, 2026-11-13):</code> | <code>off (2026-11-13):</code> |
| 429 | <code>across time travel (Kareem, 2026-11-12). Progressive Quiver and …</code> | <code>across time travel (2026-11-12). Progressive Quiver and …</code> |
| 435 | <code>On Longshot 4.1.0, Kareem confirmed the first …</code> | <code>On Longshot 4.1.0, a player confirmed the first …</code> |
| 445 | <code>… played on Longshot (Kareem, 2026-11-13). Mido's chests gave …</code> | <code>… played on Longshot (2026-11-13). Mido's chests gave …</code> |
| 459 | <code>4.1.0, Kareem saw the right …</code> | <code>4.1.0, the player saw the right …</code> |
| 468 | <code>requirement is unchanged. Kareem played it on Longshot 3.2.0 …</code> | <code>requirement is unchanged. It was played on Longshot 3.2.0 …</code> |
| 482 | <code>… with Blue Fire. Kareem played both on</code> | <code>… with Blue Fire. Both were played on</code> |
| 505 | <code>Kareem played the shuffled purchases, …</code> | <code>Tests covered the shuffled purchases, …</code> |
| 515 | <code>… usual twenty-Bombchu bundle. Kareem passed the changed reward on Longshot rc.7</code> | <code>… usual twenty-Bombchu bundle. The changed reward passed in play on Longshot rc.7</code> |
| 541 | <code>… Quit → Continue (Kareem, 2026-11-12).</code> | <code>… Quit → Continue (2026-11-12).</code> |
| 556 | <code>… big chests were played with BBender on Longshot v3.1.1</code> | <code>… big chests were tested in play on Longshot v3.1.1</code> |
| 557 | <code>… [chest ocarina record](../plans/chest-ocarina-model.md)). Kareem</code> | <code>… [chest ocarina record](../plans/chest-ocarina-model.md)). A second player</code> |
| 567 | <code>… Longshot 3.2.0 (2026-11-25), Kareem received both ocarinas …</code> | <code>… Longshot 3.2.0 (2026-11-25), a player received both ocarinas …</code> |
| 569 | <code>… Longshot 3.1.1 (2026-11-24), BBender got both ocarinas</code> | <code>… Longshot 3.1.1 (2026-11-24), another player got both ocarinas</code> |
| 575 | <code>… Longshot 3.2.0 (2026-12-01), Kareem also received both …</code> | <code>… Longshot 3.2.0 (2026-12-01), the first player also received both …</code> |
| 584 | <code>Kareem passed the child and adult checks on Longshot rc.7 …</code> | <code>The child and adult checks passed on Longshot rc.7 …</code> |
| 587 | <code>… only Fairy preselected, Kareem got Sun's Song …</code> | <code>… only Fairy preselected, a player got Sun's Song …</code> |
| 608 | <code>… the right age. Kareem passed the adult Mirror …</code> | <code>… the right age. A player confirmed the adult Mirror …</code> |
| 617 | <code>… bypass was withdrawn. Kareem's control on 2026-11-20</code> | <code>… bypass was withdrawn. A comparison on 2026-11-20</code> |
| 646 | <code>… set to 10, Kareem saw every offer</code> | <code>… set to 10, a player saw every offer</code> |
| 656 | <code>… Courage (Ganon's Castle), Kareem played a fixed fee …</code> | <code>… Courage (Ganon's Castle), a player tried a fixed fee …</code> |
| 661 | <code>**Potion shops:** Kareem's 0.2.6 report of …</code> | <code>**Potion shops:** A 0.2.6 report of …</code> |
| 664 | <code>Kareem's own 0.2.6 seed and …</code> | <code>the original player's 0.2.6 seed and …</code> |
| 671 | <code>… On Longshot 3.0.0 (Kareem,</code> | <code>… On Longshot 3.0.0 (tested</code> |
| 678 | <code>Before the fix, Kareem got stuck on …</code> | <code>Before the fix, a player got stuck on …</code> |
| 679 | <code>he tried again with …</code> | <code>the player tried again with …</code> |
| 696 | <code>Kareem passed the repair on Longshot rc.7 …</code> | <code>The repair passed in play on Longshot rc.7 …</code> |
| 702 | <code>**passed Kareem's new-game check on …</code> | <code>**passed the new-game check on …</code> |
| 710 | <code>… not existing saves. Kareem verified the repaired field</code> | <code>… not existing saves. Tests confirmed the repaired field</code> |
| 721 | <code>… 3.0.0 stable (2026-11-19/20), Kareem played the castle arrival: …</code> | <code>… 3.0.0 stable (2026-11-19/20), a player tried the castle arrival: …</code> |
| 724 | <code>… Kaepora's introductions** on, Kareem confirmed on Longshot …</code> | <code>… Kaepora's introductions** on, a player confirmed on Longshot …</code> |
| 727 | <code>On Longshot 4.1.0, Kareem entered the Lost …</code> | <code>On Longshot 4.1.0, a player entered the Lost …</code> |
| 734 | <code>Kareem played refusal, retry, both …</code> | <code>Tests covered refusal, retry, both …</code> |
| 741 | <code>… not set it. Kareem verified</code> | <code>… not set it. A player checked</code> |
| 751 | <code>… and was replaced**. Kareem verified the native-clear</code> | <code>… and was replaced**. A player confirmed the native-clear</code> |
| 766 | <code>off, Kareem received the Emerald …</code> | <code>off, a player received the Emerald …</code> |
| 781 | <code>During development, Kareem received Zelda's Letter …</code> | <code>During development, a player received Zelda's Letter …</code> |
| 783 | <code>Save/Continue. On 4.1.0 he played the shuffled …</code> | <code>Save/Continue. On 4.1.0 the player played the shuffled …</code> |
| 806 | <code>… is cosmetic ([what Kareem saw](../plans/rounds/r19-scenes.md#played-results-and-stock-only-correction--2026-11-20)).</code> | <code>… is cosmetic ([what the player saw](../plans/rounds/r19-scenes.md#played-results-and-stock-only-correction--2026-11-20)).</code> |
| 808 | <code>Kareem tried the corrected …</code> | <code>The player tried the corrected …</code> |
| 812 | <code>… neither instrument changed. Kareem didn't report reloading …</code> | <code>… neither instrument changed. The player didn't report reloading …</code> |
| 830 | <code>… Skip cinematics on, Kareem saw Rauru's reward …</code> | <code>… Skip cinematics on, a player saw Rauru's reward …</code> |
| 831 | <code>… it when shuffled. He also learned</code> | <code>… it when shuffled. The player also learned</code> |
| 835 | <code>… pedestal notice shown, Kareem returned to child</code> | <code>… pedestal notice shown, the player returned to child</code> |
| 887 | <code>… on Longshot 3.2.0 by BBender (2026-11-25/26): Saria's farewell …</code> | <code>… on Longshot 3.2.0 (2026-11-25/26): Saria's farewell …</code> |
| 893 | <code>… Phantom Ganon's rewards. BBender's final run (2026-11-28, setting on and off) passed 29 of 30 checks, and his</code> | <code>… Phantom Ganon's rewards. The final run (2026-11-28, setting on and off) passed 29 of 30 checks, and the</code> |
| 931 | <code>… On Longshot 3.0.0 (Kareem, 2026-11-21), a</code> | <code>… On Longshot 3.0.0 (2026-11-21), a</code> |
| 940 | <code>Kareem's Longshot rc.7 checks …</code> | <code>The Longshot rc.7 checks …</code> |
| 975 | <code>… on Longshot 3.0.0 (Kareem, 2026-11-21): the barrier was …</code> | <code>… on Longshot 3.0.0 (2026-11-21): the barrier was …</code> |
| 978 | <code>… on Longshot 3.0.0 (Kareem, 2026-11-23) in two parts. …</code> | <code>… on Longshot 3.0.0 (2026-11-23) in two parts. …</code> |
| 979 | <code>… remaining trial. Then Kareem's castle save, adjusted …</code> | <code>… remaining trial. Then the player's castle save, adjusted …</code> |
| 981 | <code>… the lift carried him up. Count two …</code> | <code>… the lift carried Link up. Count two …</code> |
| 995 | <code>**Played by Kareem, Longshot 3.2.0, 2026-11-30:** …</code> | <code>**Played on Longshot 3.2.0, 2026-11-30:** …</code> |
| 997 | <code>**Save → Continue: Kareem confirmed everything stayed as …</code> | <code>**Save → Continue: everything stayed as …</code> |
| 1024 | <code>**Experimental. Played by Kareem, Longshot 3.2.0, 2026-11-30, …</code> | <code>**Experimental. Played on Longshot 3.2.0, 2026-11-30, …</code> |
| 1027 | <code>**Save → Continue: Kareem confirmed everything stayed as …</code> | <code>**Save → Continue: everything stayed as …</code> |
| 1033 | <code>… seed. Found by Kareem.</code> | <code>… seed. Found by the project lead.</code> |
| 1051 | <code>4.1.0, Kareem saw both rewards …</code> | <code>4.1.0, the player saw both rewards …</code> |
| 1063 | <code>Kareem saw the sword …</code> | <code>The player saw the sword …</code> |
| 1079 | <code>Kareem completed the first …</code> | <code>A player completed the first …</code> |
| 1082 | <code>Kareem tried two pulls …</code> | <code>The player tried two pulls …</code> |
| 1083 | <code>he also received it …</code> | <code>the player also received it …</code> |
| 1109 | <code>Kareem passed the open-mode …</code> | <code>A player passed the open-mode …</code> |
| 1110 | <code>… as expected in his later</code> | <code>… as expected in later</code> |
| 1133 | <code>Kareem passed the Longshot story checks on 2026-11-13, including …</code> | <code>The Longshot story checks passed on 2026-11-13, including …</code> |
| 1154 | <code>… with only Fairy. Kareem played Sun's Song recognition …</code> | <code>… with only Fairy. A player confirmed Sun's Song recognition …</code> |
| 1173 | <code>their own dungeon (Kareem, 2026-11-23). Other pickup types …</code> | <code>their own dungeon (2026-11-23). Other pickup types …</code> |
| 1184 | <code>… rc.7 on 2026-11-19, Kareem left the Well …</code> | <code>… rc.7 on 2026-11-19, a player left the Well …</code> |
| 1196 | <code>… and was repaired. Kareem passed one guard/rescue and …</code> | <code>… and was repaired. Tests confirmed one guard/rescue and …</code> |
| 1200 | <code>… On Longshot 3.0.0 (Kareem, 2026-11-21) the option also …</code> | <code>… On Longshot 3.0.0 (2026-11-21) the option also …</code> |
| 1215 | <code>(9 December 2026), Kareem tried the same …</code> | <code>(9 December 2026), a player tried the same …</code> |
| 1225 | <code>… Map/compass display passed Kareem's</code> | <code>… Map/compass display passed the</code> |
| 1276 | <code>Kareem checked the useful-area …</code> | <code>A player checked the useful-area …</code> |
| 1285 | <code>Longshot 3.0.0 (Kareem, 2026-11-23): all ten Gossip Stone texts he checked were correct.</code> | <code>Longshot 3.0.0 (2026-11-23): all ten Gossip Stone texts checked were correct.</code> |
| 1298 | <code>… On Longshot 4.1.0, Kareem spoke to the …</code> | <code>… On Longshot 4.1.0, a player spoke to the …</code> |
| 1309 | <code>Kareem passed the Fairy refusals, …</code> | <code>Tests confirmed the Fairy refusals, …</code> |
| 1326 | <code>Kareem read Malon's invitation …</code> | <code>A player read Malon's invitation …</code> |
| 1334 | <code>… Deku Nuts (0/20); Kareem verified a child</code> | <code>… Deku Nuts (0/20); a player confirmed a child</code> |
| 1339 | <code>… Boomerang jamming is Kareem's expectation, not played,</code> | <code>… Boomerang jamming is expected but untested,</code> |

### [docs/ui.md](../../docs/ui.md)

| Line | Before | After |
|---|---|---|
| 65 | <code>… game version 1.1.1, Kareem played the Dampé, Medigoron</code> | <code>… game version 1.1.1, tests covered the Dampé, Medigoron</code> |
| 200 | <code>… **Longshot v3.0.0-rc.2** passed Kareem's 2026-11-13 app check:</code> | <code>… **Longshot v3.0.0-rc.2** passed the 2026-11-13 app check:</code> |
| 205 | <code>On **Longshot 4.0.0**, Kareem made a new …</code> | <code>On **Longshot 4.0.0**, a player made a new …</code> |
| 206 | <code>the tracker followed his tested chests (2026-12-06, …</code> | <code>the tracker followed the tested chests (2026-12-06, …</code> |
| 209 | <code>version 1.1.1, Kareem played the Dampé, Medigoron …</code> | <code>version 1.1.1, tests covered the Dampé, Medigoron …</code> |
| 349 | <code>Kareem confirmed a real pywebview …</code> | <code>In testing, a real pywebview …</code> |
| 354 | <code>Kareem approved screenshots of …</code> | <code>The project lead approved screenshots of …</code> |
| 435 | <code>… Longshot **v3.0.0-rc.2** passed Kareem's Windows app Play …</code> | <code>… Longshot **v3.0.0-rc.2** passed the Windows app Play …</code> |
| 436 | <code>… and reload persistence. His later checks</code> | <code>… and reload persistence. Later checks</code> |
| 451 | <code>… game version 1.1.1, Kareem played the Dampé,</code> | <code>… game version 1.1.1, tests covered the Dampé,</code> |
| 553 | <code>… a reload passed Kareem's 2026-11-12 check.</code> | <code>… a reload passed the 2026-11-12 check.</code> |
| 555 | <code>… prompts correctly** in Kareem's 2026-11-13</code> | <code>… prompts correctly** in the 2026-11-13</code> |

### [docs/seed-pack.md](../../docs/seed-pack.md)

| Line | Before | After |
|---|---|---|
| 40 | <code>Kareem's Windows app Play …</code> | <code>the Windows app Play …</code> |
| 114 | <code>… game version 1.1.1, Kareem played the Dampé, Medigoron …</code> | <code>… game version 1.1.1, tests covered the Dampé, Medigoron …</code> |
| 123 | <code>On Longshot 4.0.0, Kareem made a new …</code> | <code>On Longshot 4.0.0, a player made a new …</code> |
| 124 | <code>followed his tested chests (2026-12-06, …</code> | <code>followed the tested chests (2026-12-06, …</code> |
| 176 | <code>… prompts correctly** in Kareem's 2026-11-13 app check.</code> | <code>… prompts correctly** in the 2026-11-13 app check.</code> |
| 237 | <code>**Confirmed by Kareem:** …</code> | <code>**Confirmed in play:** …</code> |

### [docs/tracker.md](../../docs/tracker.md)

| Line | Before | After |
|---|---|---|
| 15 | <code>… their generated names. Kareem accepted this proposed …</code> | <code>… their generated names. The project lead accepted this proposed …</code> |
| 16 | <code>… 9 December 2026. He reviewed one Checks-tab screenshot, …</code> | <code>… 9 December 2026. The review covered one Checks-tab screenshot, …</code> |
| 147 | <code>Kareem checked the 0.3.7 download …</code> | <code>A player tested the 0.3.7 download …</code> |
| 163 | <code>… On Longshot 3.2.0, Kareem got Sun's Song …</code> | <code>… On Longshot 3.2.0, a player got Sun's Song …</code> |
| 282 | <code>… as given after Kareem got that gift …</code> | <code>… as given after the player got that gift …</code> |
| 345 | <code>… On Longshot 4.0.0, Kareem saved and continued a new seed and the tracker followed his tested chests</code> | <code>… On Longshot 4.0.0, a player saved and continued a new seed and the tracker followed the tested chests</code> |
| 349 | <code>Kareem checked Dampé's shuffled dig …</code> | <code>tests covered Dampé's shuffled dig …</code> |

### [docs/discord/server-kit.md](../../docs/discord/server-kit.md)

| Line | Before | After |
|---|---|---|
| 1 | <code>… kit (drafts for Kareem to post)</code> | <code>… kit (drafts for the project lead to post)</code> |
| 3 | <code>Drafts for Kareem to review and post himself; editing this file …</code> | <code>Drafts for the project lead to review and post personally; editing this file …</code> |
| 93 | <code>passed Kareem's Windows app Play …</code> | <code>passed the Windows app Play …</code> |
| 98 | <code>… prompts correctly in Kareem's app check.</code> | <code>… prompts correctly in the app check.</code> |
| 117 | <code>Kareem confirmed …</code> | <code>In-game tests confirmed …</code> |
| 172 | <code>… the sand crossing. Kareem passed the purchases</code> | <code>… the sand crossing. Checks passed for the purchases</code> |
| 188 | <code>… the base item. Kareem passed Hookshot/Scale</code> | <code>… the base item. Checks passed for Hookshot/Scale</code> |
| 193 | <code>reload passed Kareem's 2026-11-12 check. Saves …</code> | <code>reload passed the 2026-11-12 check. Saves …</code> |
| 200 | <code>… game version 1.1.1, Kareem checked Dampé's shuffled dig …</code> | <code>… game version 1.1.1, tests covered Dampé's shuffled dig …</code> |
| 204 | <code>Full disclosure: Kareem directs AI coding …</code> | <code>Full disclosure: the project lead directs AI coding …</code> |
| 205 | <code>logic and output; Kareem performs in-game acceptance. …</code> | <code>logic and output; the lead performs in-game acceptance. …</code> |
