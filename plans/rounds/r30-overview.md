# Round 30 — closed

12–15 December 2026. [Round 29](r29-overview.md) left three changes ready for the next release:
world pickups, clearer directions and a review of experimental labels. Round 30 also fixed several
ways that taking a familiar route out of story order could block a player.

## Releases

| Date (2026) | Release | What changed |
|---|---|---|
| 13 Dec | 0.3.12 · `3ec33997` | More floor rewards, corrected directions and routes, safer quest order and clearer Longshot selection. |
| 15 Dec | 0.3.13 · `cb4ab846` | Optional shorter scenes, reward previews, early purchases and quest fixes, more informative Checks and another Linux folder layout. Trade shuffle was withheld. |

The play reports below cover individual changes during development, not a playthrough of either
combined release. Dates are in December 2026. The version next to a date is **Longshot**. A file
check, browser check or successful launch alone does not count as play.

## 0.3.12

| Track | Outcome for players | What was checked |
|---|---|---|
| [World pickups](r29-pr49.md) | Ammo and capacity upgrades can appear on the ground. Collection belongs to the spot, not the item. | 9 Dec, 4.1.0: BBender tried touch and button pickups, including Bombchus. [Pickup record](../world-pickups.md). Not every item at every type of spot. |
| [Hints and directions](r29-hint-fixes.md) | Separate inside and outside the Fortress and point both Hookshot clues at the same earliest copy. Suggest a built Longshot version with the same label first. | Automated selection and text checks; no new in-game reading. |
| [Setting labels](r29-experimental-labels.md) | Free time travel, bag bombs without the Bracelet, the 100-token reward and starting with a full wallet lost the experimental badge. Defaults stayed the same. | Earlier play plus the 12 Dec player report. No precise build for every reported setting and no completed playthrough claimed. |
| [Dampé and merchants](r30-dampe-vfx.md) | Remove the heart glow from unrelated dig prizes. Let the purchase price make room for a rupee reward. | 12 Dec, 4.1.0: [Boomerang without the glow and Medigoron's one-time sale from a full wallet](../../README.md). |
| [Mountain routes and shoreline](r30-dampe-vfx.md) | Correct Lake Hylia directions, allow the Hammer at Dodongo's eyes and boss floor, require breaking the maze entrance rocks and stop counting the Trail bean as summit access. | 12 Dec, Longshot 4.x: Kareem used the Hammer, couldn't open the maze with Silver alone and rode the bean to the roof and city, not the summit. |
| [Well and Spirit Temple](r30-dampe-vfx.md) | Count the Lullaby to drain the western approach to the Well key. Don't assume the Slingshot reaches the first bridge switch in Spirit. | Approved 12 Dec from community reports and file evidence, not played. |
| [Castle quest after Gohma](r30-owl-legacy-quest.md) | Skipping the owl no longer leaves the Castle quest without its directions when the first Deku Tree return would set it back. | 12 Dec, 4.1.0: [the quest was readable after the warp and farewell](../../README.md). This later observation supersedes the preparation note. |
| [Light Arrows story order](r30-lacs-guard.md) | A late first Forest Temple exit or Prelude lesson no longer rolls back the sages' progress and hides the Light Arrows scene. | Both orders checked against files, not played in those orders. No repair of existing saves. |
| [Linux frontend](r30-linux-frontend.md) | Recognize `Longshot.x86_64` as well as `Longshot` and look for the Linux game executable. | Sample installations and launch arguments only, not Linux gameplay. |
| [Launch target](r30-launch-line.md) | The app shows the profile and version beside Play without silently changing either. | Automated checks; the line isn't a new profile picker. |

## 0.3.13

| Track | Outcome for players | What was checked |
|---|---|---|
| [First Bomb Bag](r30-bomb-bag-tier.md) | A first progressive chest bag gives capacity for 20 rather than 30. Later upgrades can still show the small bag. | 14 Dec, 4.1.0: small bag, correct message and 20 on the item screen. A separate private display experiment showed the second bag at 30. The 40-bomb appearance wasn't checked again. |
| [Shop bombs, Bowling and Richard](r30-story-gates.md) | A Bomb Bag lets a child buy bombs and play Bowling before King Dodongo. The loan is separate from usable Bombchus won there. Richard's owner no longer depends on opening the mountain gate. | 14 Dec, 4.1.0: Kokiri and Market purchases, no-bag refusals, full bags at 20, 30 and 40, refusal at 30, and a Bowling win. With the clock set to night the owner was present and paid once. Bowling's description was wrong on this visit. |
| [Bowling prizes](r30-bowling-prize.md) | The attendant names the first two shuffled prizes in order instead of describing an unrelated bag upgrade. | 15 Dec, 4.1.0: correct names for two wins, then the correct Red Rupee offer. No third payout or separate prize display check on this visit. |
| [White dogs](r30-richard-white-dog.md) | A white dog following Link can earn Richard's first reward. | 15 Dec, 4.1.0: the owner refused a brown dog, accepted an ordinary entrance-road white dog and paid once. The dog stopped following. The owner left, so a second white dog couldn't be tried then. |
| [King Zora](r30-king-zora.md) | Winning the diving game or visiting the River and Domain late no longer resets progress after the Letter. | 13 Dec, 4.1.0: the older version blocked the way; the child could pass after a late win with the fix. Late child River visit also passed. Not a repair of a blocked save. |
| [Owl introductions](r30-owl-lostwoods.md) | The existing skip also removes later arrivals and departures, not just speech. Travel offers remain. | 14 Dec, 4.1.0: no owl crossing from Goron City into the Woods or returning. On the older version it still flew away. Not every owl or approach. |
| [Goron City shortcut](r30-gc-woods-logic.md) | The Bracelet alone doesn't let child Link lift these flowers. The stick route requires access to the fire in Darunia's room. | 14 Dec, 4.1.0: a lit stick opened the wall from Goron City. This didn't establish where it was lit. |
| [Deku Tree back room](r30-logic-0313.md) | No extra blast wall before the Gold Skulltula. The web, ordinary spider and retrieval still matter. | 13 Dec, 4.1.0: candle and stick, spider defeated, token taken at range. The weapons weren't identified. |
| [Master Sword display](r30-master-sword-get.md) | The sword appears closer to child Link's raised hands. | 14 Dec, 4.1.0: first attempt still too high. 15 Dec, 4.1.0: lower height and correct text accepted. Not an equipment or save check. |
| [Pedestal notice](r30-pedestal-window.md) | Rauru's message identifies a shuffled pedestal item separately from his own reward. | 15 Dec, 4.1.0, Skip cinematics off: both names fit in English. Child return and another adult pull gave no repeat. Link faced away; Continue was uncertain. |
| [House of Skulltula](r30-skulltula-house-hints.md) | The cursed sons name their own shuffled rewards; the father previews the next and 100-token rewards. Talk twice at zero tokens. | 15 Dec, 4.1.0: Kareem accepted the first visit with five cursed sons and their father. Not a transcript or a check of later payouts. |
| [Zelda and Impa](r30-zelda-courtyard.md) | Optional short arrival keeps the Letter, assigned song and Field send-off. | 12 Dec, 4.0.0, Skip cinematics on; 15 Dec, 4.1.0, off: usual and shuffled songs. On 4.1.0 the shuffled song worked, both rewards survived reload, and music and time worked after the Market. No deliberate courtyard revisit there. |
| [First Master Sword pull](r30-first-pull.md) | Optional shorter first pull keeps adulthood and rewards without granting an early Prelude. | 12 Dec, 4.0.0, Skip cinematics on; 15 Dec, 4.1.0, off: first pull and a separate later Prelude lesson. The swordless repeat on 4.1.0 was played with the pedestal notice, not the older standalone version. |
| [Great Deku Tree story](r30-story-skips.md) | An optional cut after Gohma keeps the floor pickup, blue warp, dungeon reward and farewell. It leaves the later path conversation intact. | 15 Dec, 4.1.0, Skip cinematics off: usual and shuffled awards, path conversation, Saria's farewell, Field exit and repeat warp without another reward. Brief cuts accepted. Mido spoke off screen once; no fresh first owl encounter. |
| [Summoned scrub](r30-scrub-seed-prices.md) | Fixed scrub prices now cover the summoned seller too. Declining doesn't guarantee new stock. | 15 Dec, 4.1.0: all four offers showed 10. Declining returned the seed and preserved the wallet and offers. A Red Potion cost 10 and consumed the seed. Not every fee or item. |
| [Boss checks](r30-tracker-boss-gate.md) | Checks can show Gohma's heart and reward before the fight and count the blue warp route. Leaving a closed forest still needs the saved victory. Boss and Rauru rewards use saved scenes rather than item ownership. | 13 Dec, 4.1.0: missing checks reported. The repair was evaluated offline, not through live collection of all nine rewards. |
| [Collection age](r30-tracker-age-wording.md) | Distinguish child-only or adult-only checks from those an age could reach with more items. | Automated logic and browser checks, not a human UI visit. |
| [Marks and skips](r30-tracker-mark-warning.md) | Review marked checks that would be reachable but aren't confirmed by the save. Skips are informational. Normal open counts don't change. | Automated checks only. A missing confirmation doesn't prove the player missed the check. |
| [Rupee labels](r30-checks-rupee-labels.md) | Replace long numbers on 42 spots with names and stable ordinals in Checks, new stone clues and their quotations. | Automated text, wrapping and browser checks. Stored location keys and marks stay put. |
| [Skulltula landmarks](r30-gs-names.md) | All 100 tokens have remake directions. Checks can fill missing names in older seeds without changing the files. | Automated coverage including an older key-only list. Not a new play of all 100 routes. |
| [Trade items](r30-trade-anywhere.md) | Private selection and hand-ins were not enough to release shuffled trade items. | 14–15 Dec, 4.1.0: some child exchanges worked, but a Weird Egg from a chest failed to hatch. No full trade-chain pass. |
| [Trade hold](r30-trade-hold.md) | Trade stays off. Requests for it are refused rather than silently changed. Failed imports and preset loads bring the error into view. | Automated checks of settings, command line, imports and error visibility. No released trade settings to migrate. |
| [Linux launcher folders](../../docs/ui.md#does-it-work-on-linux-or-macos) | Recognize `versions` and `profiles` inside `launcher` when the usual parent has neither. Explicit locations still win. | 15 Dec: sample folders on Linux for both layouts, not Play on the reporter's system. |

## Other private work

| Track and head | Outcome and limit |
|---|---|
| Owl presentation · `r30/owl-skips` at `336588fb47` | 12 Dec, 4.0.0: an early Castle return crashed. Later checks with the runtime's cinematic skip on could not establish the effect with it off. The released Woods check is separate. |
| Progressive models · `r30/progressive-model` at `6558dff94e` | Investigated different models for later upgrades. The 14 Dec bag comparison above didn't enable these models for players. |
| More progressive destinations · `r30/progressive-elsewhere` at `722ff70ac4` | Research only. Progressive upgrades still go in chests. |
| Starting-room spread · `r30/fill-spread` at `31dfd39aca` | A private experiment prefers another room for items needed to return as an adult. No public placement change or play claim. |
| Setting evidence · `r30/label-packets` at `f078adc210` | Prepared additional checks for the pedestal, farewell and bridge. Preparation alone did not retire a label. |
| Overworld routes · `r30/logic-sweep-overworld` at `bf2aed8b28` | Reviewed all 23 non-dungeon regions and shared rules. Proposals only, not play. |
| Early dungeons and resources · `r30/logic-sweep-child-dungeons` at `0952cbc3e5` | Reviewed six dungeons and sources of usable supplies. No new route admitted by the study. |
| Adult dungeons · `r30/logic-sweep-adult-dungeons` at `e78ef15289` | Reviewed five temples, the Castle, trials and finale. Proposals only, not play. |
| Other randomizers · `r30/competitor-audit` at `e9ffbb43e0` | Compared feature coverage. No player setting or route changed by the study. |

## Lessons and process changes

- Test the order that can undo progress, not just the usual order. A late dive or lesson can
  affect a different quest. Preventing a rollback in new seeds doesn't recover a damaged save.
- Record Longshot's **Skip cinematics** setting. Shortened scenes seen with it on are not proof
  of what Clawshot skips on its own. Check reward text, actual payment and repeat visits separately.
- Compare the files that were played with the files in the release. A shared writer can change
  after a successful visit. Recheck combined settings, old settings imports and defaults before
  publication. The combined checks do not turn individual visits into a full playthrough.
- Keep heavy runs serialized. The round allowed single-worker synthetic checks during play only
  under a specific exception. That exception did not extend to game data, new seeds or launches.

## Carried to round 31

These changes were not part of 0.3.13. Bombchu rules A and B are alternatives, not combined
rules. Kareem wants to try more seeds before choosing either.

| Track and head | What remains |
|---|---|
| Mido, Saria and Navi · `r30/mido-path-cut` at `785294fcf3` | The shorter path conversation is frozen, not played. The released story option does not cut this scene. |
| Cucco trade redesign · `r30/trade-cucco` at `e9a2fd0717` | Review passed. Check the native files and play the new chain. Keep trade shuffle refused until then. |
| Windows first start · `r30/first-start-move-retry` at `601484d843` | Retry a busy uv move and check a competing installation. Offline Windows tests only; the original cause is unknown. |
| Older guide wording · `r30/docs-player-terms` at `aa62ecc0bc` | Clarify the older equipment and lesson reports. No gameplay change. |
| Bombchu refill alternative · `r30/bombchu-restock` at `0f49491aec` | Require dependable refills before counting Bombchus on ordinary explosive routes. Held, not played. |
| Bag bomb alternative · `r30/bombchu-bombs` at `983c09424a` | Require usable bag bombs on ordinary explosive routes. Held, not played. |
| Pots · `r29/pots` at `d055de4fef` | 15 Dec, 4.1.0: Kareem accepted the thin halo above two marked pots. Continue privately; this does not cover every pot. |
| Recovery hearts · `r30/recovery-hearts` at `4b5845f686` | The study of possible locations remains private. |
| Recovery-heart pilot · `r30/recovery-heart-pilot` at `0db31e6768` | 15 Dec, 4.1.0: consumed at full health and restored one heart when hurt. Continue privately; persistence after the damaged pickup remains unconfirmed. |

Remaining checks on released features:

- **Remaining play:** check the lowered Master Sword on the item screen, saved ownership and
  Continue. Quit fully between pulling the sword and seeing the pedestal notice, then reload.
- **Five Gold Skulltula route questions:** finish checking the Deku back room's kill and pickup
  requirements, adult access to the Graveyard wall and ranch tree separately, the Fortress roof
  without Longshot, and the seven night requirements. The web observation did not identify the
  weapons. The landmark update alone changes none of these rules.
- **Issue 50:** leave open until the reporter confirms Play on Linux. Finding the folders is
  not evidence that the game starts.
