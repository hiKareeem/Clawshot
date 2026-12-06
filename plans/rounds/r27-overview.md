# Round 27 — outcomes and carryovers

**Dates:** 2026-12-03–2026-12-06. **Closing main:** `4e3247703455ebdb81ab60e6a690c28ac7ce5024`, tag `v0.3.7`.
Round 27 released **0.3.4, 0.3.5, 0.3.6 and 0.3.7**, following [round 26](r26-overview.md).

Human play, automated game checks, browser readings and game-file oracles are separate evidence.
BBender's pickup plays below were **tested during development**, not plays of the final release download.
Kareem's three 0.3.7 download checks used prepared saves and the **unmodified game on Longshot 3.2.0**;
they checked the tracker and OBS, not a shuffled 0.3.7 mod loaded into a save.
Longshot support at this close remains **3.2.0**; **4.0 is not supported by 0.3.7**.

## Outcomes by track

| Track | Outcome | Played or evaluated scope | Record on main |
|---|---|---|---|
| Big Poe count and marked reward text | Released in 0.3.4. A count other than five could stop writing when Gifts shuffled the collector's bottle check; no broken seed could be written. | Found by Kareem. Every-language file checks and a production CLI write passed; the repaired sale/reward/reload remain unplayed. | [Big Poe lines](r27-big-poe-lines.md) |
| Crater descent follow-up | Released in 0.3.4. Adult Hover Boots count past the left grey boulder both ways; summit-side Hammer descent also needs the Goron Tunic. The Great Fairy's boulder still needs the Hammer. | Kareem, Longshot 3.2.0, 2–3 Dec: Hover both ways, jumping Hammer break with a void-out, then crossing after the break. His no-Tunic heat report informed the stricter rule; the Tunic descent in a seed and bean exits remain unplayed. | [Crater exits](r26-crater-exits.md) |
| World pickups, phase 1 / PR #44 | BBender's Boomerang/Hammer floor pickups and full Fairy Ocarina/song gets shipped in 0.3.4, with two follow-ups. | BBender's Longshot 3.2.0 development plays cover the recorded pickup/fanfare pairs. Kareem, 2 Dec: Hammer use/reload at one rupee spot and Boomerang use at one boss heart; no Boomerang reload or blue-warp check by him. | [World pickups](../world-pickups.md) |
| World pickups, phase 2 / PR #45 | Released in 0.3.7: fifteen more ordinary rewards at rupee, floor-Heart-Piece and boss-heart spots. All fifteen boss-heart entries were kept; no waterfall fix shipped. | BBender, Longshot 3.2.0, 3–4 Dec development tests: all fifteen at rupees; four at floor hearts and four at boss hearts. All four boss blue warps passed; only Ice Arrows had a boss-row reload. The other eleven rewards at each heart kind are not individually played. | [World pickups](../world-pickups.md) |
| Custom-reward writer follow-ups | Released in 0.3.7: per-location Nothing/foreign reward text and identity survive marked gifts, previews and composed writes. This is caller-supplied support, not a public importer or network mode. | Native-data and synthetic consumer checks passed. BBender's Lost Woods target examples were tested during development on Longshot 3.2.0; the other custom-gift rows and gift reload remain unplayed. | [PR #45 follow-ups](r27-pr45-followups.md) |
| Adult King Zora passage / #46 | Released in 0.3.5. Adults pass to the Fountain and return without Letter delivery; child access, Fountain settings and individual check rules are unchanged. | Automated walk, Longshot 3.2.0, 4 Dec: clean early adult, Letter scene unplayed, Water quest Ready, no Sapphire; both directions passed with no mod and with a 0.3.4 seed. Not a new human play result. | [King Zora](r27-king-zora.md) |
| Hyrule Field waterfall pool rupees | Released in 0.3.5. The nine pool rupees require child Link, not a Scale. Adult gate-floor and tank-floor rules were left alone. | Kareem, 4 Dec, 0.3.4 play on Longshot 3.2.0: all nine collected without ever owning a Scale; saved inventory corroborated it. | [Waterfall pool](r27-waterfall-pool.md) |
| Shield Grave chest | Released in 0.3.5. Child Link needs no weapon or ReDead fight. | Kareem, 4 Dec, 0.3.4 play on Longshot 3.2.0: screenshot of opening the chest from its side beside the living ReDead. Dump checks are supporting notes, not an extra gate. | [Shield Grave](r27-shield-grave.md) |
| Jabu-Jabu nested chest preload / #48 | Released in 0.3.5. Generated event registrations include nested descendants so the Shabom-room chest can complete its opening. | Automated three-arm comparison on Longshot 3.2.0: the game's own chest opened, the affected shuffled chest did nothing, and the one-entry preload correction opened it and granted the reward. Not every reward or an existing-save upgrade test. | [Jabu preload](r27-jabu-preload.md) |
| Great Fairy heart-reward freeze / #47 | Released in 0.3.6. A heart reward is handed over before the heal/farewell wait, allowing the scene to finish. | Automated summit visits on Longshot 3.2.0: Heart Container, first Piece of Heart, fourth Piece of Heart and Hammer control all returned control. No fountain on the fix was played by hand; the other five have file checks only. | [Fairy healing](r27-fairy-heal.md) |
| Forest/Fire entrance hardening | Released in 0.3.7. Unsupported doorway/destination contracts are refused before swap output; Forest's logic/spoiler/tracker blue-warp target is Kokiri Forest. Actual warp files are unchanged. | Dump and synthetic guards passed. No new landing play; changed files outside the guarded contracts can still break an entrance. This does not release Shadow/Spirit. | [Entrance hardening](r26-entrance-hardening.md) |
| Writer pairs and pedestal bags | Released in 0.3.7: writer/unit composition inventory and focused regressions, plus first-stick/first-nut bag initialization at the shuffled pedestal. | Composition oracles are file evidence, not gameplay. Pedestal sticks, nuts and the non-family control remain built, not played on Longshot 3.2.0. Earlier small-rupee pedestal play does not prove these fixes. | [Writer pairs](r27-writer-pairs.md) |
| Saved-inventory tracker and supplies | Released in 0.3.7: held child-Bracelet adjustment, Temple of Time pedestal grouping, held/missing supplies and per-plot beans. Generator strength policy is unchanged. | Kareem, 6 Dec, 0.3.7 download / unmodified Longshot 3.2.0: Darunia's gift and the Zora's River bean purchase/plant/save/reload readings passed. The chest-Bracelet adjustment and other bean plots remain browser-only. | [Tracker saved inventory](r27-tracker-seed.md) |
| Tracker silver-rupee guidance | Released in 0.3.7. Reachable unsolved puzzles can open a possible route, with After hints; no collection marks or save changes are inferred. | Follow-up browser replays passed, including six saved-state groups with source immutability and silver-step cases. These are browser readings; silver-rupee gameplay guidance remains unplayed. | [Tracker silver rupees](r27-tracker-silver.md) |
| Saved presets and settings carry-over | Released in 0.3.7. Named presets and explicit older-choice import retain supported settings without pretending to replay an older seed. Released-default records include 0.3.6. | Presets browser driver passed 22/22. Human save/relaunch/import/overwrite/delete acceptance remains unplayed; a browser pass is not that acceptance. | [Settings carry-over](r27-settings-carry.md) |
| Stable, read-only OBS link | Released in 0.3.7. Persistent OBS-only credentials and appearance use a separate loopback listener, default port 27345. | Browser driver passed 21/21. Kareem, 6 Dec, actual OBS with the 0.3.7 download: the same default-link Browser Source survived restart and a seed change; api/schema returned Not Found. This rests on his report; other layouts and port/reset cases remain unplayed in OBS. | [Stable OBS](r27-stable-obs.md) |
| Release preparation and evidence review | Scoped public claims, help text, release notes and played lists accompanied all four releases; no version was treated as a replay of an older recipe. | Documentation and source tracing only. The final three 0.3.7 checks are bounded above; neither title boots nor browser tests substitute for playing a seed. | [0.3.4 release record](r27-release-034.md) |
| Special shop goods | Held; not in 0.3.7. Preserve the implementation and its remaining heart/rupee purchase checks for a product decision. | Remaining human purchase checks are unplayed; an OCR-stopped headless arm is not a pass. | Unmerged report; branch and heads below. |
| Trade items anywhere | Held; not in 0.3.7. Natural acquisition, held models, exchange/retention and the replacement selection strip still need bounded acceptance. | Headless strip observations are not natural-acquisition play. The human checklist remains unplayed. | Unmerged report; branch and heads below. |
| Expanded dungeon entrances | Held; not in 0.3.7. The public option remains Forest / Fire only, not the broader Shadow/Spirit work. | No new expanded-mode human acceptance is claimed by this close. | Unmerged report; branch and head below. |

## Gates and releases

These are completed gates run before publication, not new executions for this close.
Synthetic skips and dump skips are not passes. Each release also passed formatting/lint, packaged first starts
and a Longshot 3.2.0 title boot; a title boot is not a save-loaded gameplay check.

| Release / publication date | What it carried | Gate which allowed release |
|---|---|---|
| **0.3.4 — 3 Dec**, `f8daa66a` | PR #44 and its follow-ups; Big Poe write refusal fix; crater Hover/Hammer/Tunic logic; aligned docs. | Gate `34596dde`: **6379 synthetic passed; 1030 dump passed, 2 skipped**; both comparison arms completed without exhaustion. Defaults placements matched 0.3.3. The release commit repeated the fast tier and passed both first starts and the title boot. |
| **0.3.5 — 5 Dec**, `d85784ea` | Adult King Zora exits, child waterfall-pool rupees, Shield Grave chest, Jabu nested preload repair. | Combined gate `930de0c2`: **6407 synthetic passed; 1030 dump passed, 2 skipped**; both sweep arms completed without exhaustion; native sample **1 passed**. Defaults and Recommended placements matched 0.3.4 in the measured arms; broader recipes could move. The release chain passed on `d85784ea`. |
| **0.3.6 — 5 Dec**, `dffe1a58` | Great Fairy heart-scene repair only, over 0.3.5. | Gate `3a38f063`: **6411 synthetic passed; 1032 dump passed, 2 skipped**; native sample passed. The 500 option-off and 300 entrances-on comparisons had **no placement or sphere changes** against stored 0.3.5 arms and no exhaustion. Four summit headless reward arms returned control. |
| **0.3.7 — 6 Dec, 10:56**, `4e324770` | PR #45/follow-ups, entrance hardening, writer-pair/pedestal work, tracker supplies/silver, presets/carry-over and stable OBS. | Final release-head gate: **6985 synthetic passed; 1058 dump passed, 2 skipped; native sample 1 passed**. The preceding batch's full comparisons completed with no exhausted seeds; all 100 measured Defaults placements matched 0.3.6. Release first starts/title boot passed, then Kareem passed the two tracker checks and actual default-link OBS check before publication. |

The two known dump skips were the absent ELink2 `.100` input and the optional native binary not built;
the separate native sample passed. No skipped test is counted as proof of the missing input.
The interrupted batch gate after the power loss resumed its incomplete arm rather than relabeling it passed.
The later tracker and 0.3.6-default-record follow-ups received fast/browser checks before the final release-head gate.

## Lessons and process changes

- **Keep evidence classes separate.** A contributor's development play proves its named item/source case,
  not every member of a build family, the combined release or persistence it did not test. A browser replay,
  title boot or automated walk must say which of those it is. Save-backed tracker results and an OBS report
  have different corroboration; neither makes silver guidance or a different bean plot played.
- **Check the merged consumers.** Transitive event preloads, shared message containers, per-location custom
  identities and tracker fixed-point routes needed tests of their callers and combinations, not merely each
  writer alone. Wider merged-tree checks found gaps that isolated focused runs missed.
- **Base logic on game data and played routes.** Cloth predicates are not proof of an adult passage wall;
  a guide's instruction to fight is not a chest gate. Keep child and adult rules separate and attribute the
  conservative crater Tunic requirement to the logic decision, not to a general ruling by the player.
- **Failing probes need actual readings.** Use per-arm neutral prompts, the live `game.flags` nesting and
  decoded hexadecimal Enum values. A teleport fade is not a lesson event. Camera/waypoint failures are not
  walls, and a tiny object in a screenshot does not identify an actor.
- **Keep test sessions owned and stoppable.** Pin and hash private baseline copies; never use live saves.
  Allow at least 240 seconds for slow boots, fit per-arm budgets to the total limit, and clean up by the
  session-folder process match even before a run handle exists. Confirm no game remains after a failure.
  Check aborts before queued actions, keep the watchdog local, and never modify an announced driver folder.
- **Product approval covers the described scope.** The four-played/eleven-unplayed boss-heart split and
  Recommended's wider palette needed an explicit decision. The waterfall observations did not prove a
  released-version fault or a repair; the published result is a known issue, not a claimed fix.
- **Preserve reproducible release records.** Include the outgoing release's defaults snapshot before the next
  settings migration, use the matching generator version for played tracker metadata, retain completed-stage
  results through interruptions, and inspect source/content rather than ancestry alone before removing worktrees.
- **Every assisted commit includes its trailer, including merges.** Six merge commits in the 0.3.7 range lacked
  it. Do not rewrite published history to repair that omission; enforce it for round 28 onward.

## Carried to round 28

1. **Longshot 4.0 / Launcher 2 support:** migrate **Play**, the tracker's save-folder discovery and the test
   tools. 0.3.7 supports Longshot 3.2.0, not 4.0. Validate the profile/mod/save layout and supported launcher
   entry point in an isolated profile; retain 3.2.0 and do not assume an ordinary seed folder is already a
   working 4.0 mod. Launcher 2's **Clean up** can remove the older build.
2. **Held implementation branches — no implied admission or release:**
   - `r27/shop-special`, implementation `0c99d2a762d2ff940b61e25237a31f8b9351f260`;
     documentation-only handoff `4d7b210b9248a9c41e0086b084cff913936ffd51`. Heart and rupee shop checks remain unplayed.
   - `r27/trade-anywhere`, implementation `8c2836944b0dddecbcdc20e3c99d27acaf183572`;
     documentation-only handoff `edd2edaa004858a653aec8281493ead9a0aae3dc`. Finish the approved strip and natural
     acquisition/exchange/retention checklist before admission; long trade timers are not to be shortened.
   - `r27/dungeon-entrances`, `f8e45cd70be132b7981075748656369ccff3eba9`. Broader entrances remain held;
     Forest/Fire hardening does not accept the expansion. Reports on these branches are deliberately not linked.
3. **Unplayed 0.3.7 reward cases:** pedestal first sticks and first nuts bags, plus their non-family control;
   the other eleven newly allowed boss-heart rewards and eleven floor-Heart-Piece rewards; custom gift
   collector/House/Saria/moat/Malon/frog rows and their reloads. Keep BBender's development results bounded to
   the item and location kind actually tried.
4. **Great Fairies:** the other five fountains still lack automated in-game runs, and all six lack a human
   play of the heart repair. Save before visits; the summit's four automated arms do not cover every fountain.
5. **Gerudo Valley waterfall Heart Piece:** keep the known issue. BBender's development Light Arrows test
   lacked the first hold-up and lost the still-uncollected model after a nearby reload; leaving and returning
   restored it once. No repair shipped and no broader cause or reliable recovery is established.
6. **Closed-forest Recommended fill order:** investigate the new retry when a Kokiri Sword enters the
   boss-heart cohort before an accessible sword source. Completed seeds passed the beatability oracle;
   the retry is not evidence of a broken released seed. The separate progression-stage first failure is
   still unexplained. Any ordering fix needs its own comparison gate, not an unreviewed logic shortcut.
7. **CLI settings validation:** the app rejects unsupported silver-rupee shuffle, but the raw CLI settings
   path accepts a hand-crafted `SilverRupee` selection. Decide and enforce the generator-side boundary;
   this is not a public silver-rupee option.
8. **Played-check documentation — reconciled:** Darunia's gift, one Zora's River bean plot and default-link
   OBS passed with the 0.3.7 download; their bounded results now supersede the stale unplayed descriptions.
   The chest-Bracelet adjustment, silver guidance, other plots, presets and other OBS layouts/ports stay unplayed.
9. **Remaining seed/play limits:** a title boot and the unmodified-game tracker checks do not prove a
   save-loaded shuffled 0.3.7 seed. Keep the existing crater Tunic/bean-exit, adult Fairy-only song-response,
   entrance landing/restart and other published play limits. The Fairy-only adult Minuet-pad object is an
   accepted cosmetic issue, not authorization to alter a Time owner's lesson presentation.
10. **Merge trailers:** carry the `Assisted-by` requirement into every round-28 merge as well as ordinary
    commits; preserve published history rather than rewriting the six omissions.
