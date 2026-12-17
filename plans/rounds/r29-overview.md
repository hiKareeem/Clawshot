# Round 29 — closed

Started 7 December 2026 after [round 28](r28-overview.md). Kareem's first long session on 0.3.8
set the priorities: fix misleading directions, rewards and story text before widening the shuffle.
The last changes from this round reached players in round 30.

## Releases

| Date (2026) | Release | What changed |
|---|---|---|
| 8 Dec | 0.3.9 · `9de2b536` | Early fixes, Great Fairy dialogue, dungeon names in hints, the first paid dig and Longshot profile detection. |
| 9 Dec | 0.3.10 · `2ec89d70` | Fortress guard rewards, fixed Great Fairy fees and clearer Checks directions. |
| 10 Dec | 0.3.11 · `4175ec0d` | How to prepare a plain Longshot game alongside a modded copy. The player website also joined the repository this round. |

## Outcomes

Dates below are in December 2026. Version numbers in the last column are Longshot builds.
An app review, automated run or launch is not a play result. The release column names the first
release containing the change, not necessarily the version used at the time of the observation.

| Track | Release and player outcome | What was checked |
|---|---|---|
| [Small fixes](r29-small-fixes.md) | 0.3.9. Sheik gives the correct Hookshot direction with free time travel. The Market Guard House token no longer needs a weapon. The app recovers after a missed update and explains closed shelves and game preparation. | 4.0.0, 6 Dec: Kareem used a pot and walked into the token. 7 Dec: Sheik's clue fit and pointed to the right place. App changes checked automatically. |
| [Great Fairy text](r29-fairy-text.md) | 0.3.9. A replacement gift no longer gets the original gift's explanation or the Castle Spin Attack card. | 4.0.0, 7 Dec: Heart Containers at Hyrule Castle, Crater, Ganon's Castle and summit; no second summit reward. Crater arrival was adjusted. A temporary defense outline remained at Ganon's Castle. |
| [Key hints](r29-hint-key-names.md) | 0.3.9. Hints distinguish keys by dungeon. | 4.0.0, 7 Dec: a Temple of Time stone named the Small Key's dungeon and the text fit. Not all item types or languages. |
| [Dampé's digging](r29-digging.md) | 0.3.9. Follow Dampé's directions for the prize on the first completed paid dig, not a random later dig. | 4.0.0, 7 Dec: earlier version. 8 Dec: Kareem accepted the final directions and prize sequence, including the return after Continue. |
| [Longshot detection](r29-longshot-detect.md) | 0.3.9. Use the current profile's selected version, falling back to the library default only when none is specified. | Automated layouts. No reproduction on the reporting player's machine. |
| [Fortress guards](r29-fortress-guards.md) | 0.3.10. One guard's reward can no longer replace another's shared data. Shuffled jail keys remain experimental. | 4.0.0, 8 Dec: single reward paid on both versions. 9 Dec: with two rewards outstanding, 0.3.9 ended 20 rupees short and the fix paid in full. The totals don't identify which pickup failed. |
| [Great Fairy fees](r29-fairy-fees.md) | 0.3.10. Choose one fee at all six fountains or keep normal prices. A replacement reward should not draw the defense outline. | 4.0.0, 8 Dec: Ganon's Castle asked for and took 10 rupees, gave a heart and showed neither card nor outline. No other fixed fee or fountain confirmed. |
| [Names and supplies](r29-names-wording.md) | 0.3.10. The waterfall ivy name and Checks supply directions tell players where to go and what to bring. | 9 Dec: Kareem accepted the name and Ice Cavern supply panel from an app image, not a game visit. |
| [Player site](r29-site.md) | Alongside 0.3.11. A static guide covers setup, shuffle choices, tracker and help. | Website review, not gameplay. |
| [Plain-game advice](r29-longshot-advice.md) | 0.3.11. Explain how to build a plain game without removing the player's code mods. | 4.1.0: a mod-free launcher profile produced a copy detected by 0.3.10. This was the motivating observation, not a play of the new advice. |
| [World pickups, PR 49](r29-pr49.md) | 0.3.12. More ammo and upgrades can appear on the ground. Each spot records collection, even when a refill finds a full bag. | 4.0.0: Kareem collected Bombchus by touch and the spot stayed empty on return. 4.1.0, 9 Dec: [pickup checks](../world-pickups.md) included touch and button collection. The separate 3.2.0 automation problem was not a player result. |
| [Fortress and Hookshot directions](r29-hint-fixes.md) | 0.3.12. Distinguish inside from outside the Fortress. Two clues point to the same earliest Hookshot. Prefer a matching Longshot label when suggesting another built copy. | Wording chosen 10 Dec. Automated checks, no fresh in-game reading of the paired clues. |
| [Experimental labels](r29-experimental-labels.md) | 0.3.12. Retired the labels for free time travel, bag bombs without the Bracelet, the 100-token reward and starting with a full wallet. Defaults did not change. | Earlier play and Kareem's 12 Dec report, not a completed playthrough or a new result on a particular build. |
| [Adult trade selection](r29-trade-anywhere.md) | Private `r29/trade-anywhere` at `e0e3b6fc3f`. Keep several items and choose one without revealing later rewards. | 7 Dec, Longshot 4: the selector worked; [later report](r30-trade-anywhere.md) confirms selection and use on 12 Dec. Not proof of every hand-in, acquisition or wait. |

## Other private tracks

These references identify branches, not options in a release. Round 30 records the later pot and
trade decisions. Separate studies of other randomizers, Longshot 4's mod interface and possible
pot and crate locations were planning work, not additional released features.

| Track and head | Outcome | Evidence and limit |
|---|---|---|
| Special shelves · `r29/shop-special` at `21a6eaa99c` | A special shelf can sell a replacement once. Held until shops can support the intended item range. | 3.2.0 automation on 7 Dec covered two purchases and cold reloads. No Longshot 4 hand acceptance. |
| Paired dungeons · `r29/dungeon-entrances` at `808345088c` | Wider pairings stayed private. Players can still swap only Forest and Fire. | Two Water setups booted on 4.0.0; that did not establish the routes or first clears. |
| Paired roads · `r29/entrance-roads` at `270be0d3a5` | Swapped Field–Valley and Woods–Meadow connections in both directions. | 4.0.0, 8 Dec: child and adult crossings and returns. The adult Meadow return point wasn't identified. No wider shuffle approved. |
| Dungeon item placement · `r29/key-placement` at `cd0d5f8b1b` | Separate placement choices for dungeon items stayed private. | Automated coverage only; no release qualification. |
| Faster chests · `r29/fast-chests` at `6d1644f053` | Studied shortening large chest openings separately from scenes that start afterward. | Automated comparisons, not acceptance of a public switch. |
| Pots · `r29/pots` at `d055de4fef` | Tested recoverable rewards in Guard House pots. The marker decision came later. | 4.1.0, 15 Dec: Kareem accepted the look of the two marked pots. Still private. |

## Lessons and process changes

- Start with the situation that distinguishes the fault. One guard paid on both versions; the
  second outstanding reward exposed the difference. A final wallet total cannot tell which pickup paid.
- Keep automated 3.2.0 visits separate from Longshot 4 play. A profile that starts is not proof
  that the player can finish the exchange, leave the area or keep the reward after reloading.
- A locally working shop, entrance or trade item doesn't open the whole feature. Keep those choices
  private while the full set is incomplete. Record the comparison with the option off separately.
- Keep heavy checks serial. Check that browser tests actually ran: the first small-fixes run skipped
  the browser file, so it was run separately. The next release process also checked browser coverage.
