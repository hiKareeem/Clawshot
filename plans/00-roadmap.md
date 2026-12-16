# Roadmap

Priority (Kareem, 2026-11-07): a stable solo randomizer first. Archipelago waits until seeds are solid.

## Milestones

| | What | Done when |
|---|---|---|
| **M0** | formats and the day-1 risk check | every placement file round-trips; a swapped chest gives its new item in game |
| **M1** | check census | every check in the game has a stable ID and its vanilla item; differences from OoT Randomizer's list are written down |
| **M2** | first playable seeds | chest shuffle with logic, spoiler log, settings string; Kareem and his co-owner finish a seed |
| **M3** | the rest of the shuffle | NPC and song gifts, shops, scrubs, Skulltula tokens, item-get text, Gossip Stone hints |
| **M4** | code features | a hook API in Hookshot upstream; progressive items, arbitrary item models, entrance shuffle |
| Later | Archipelago world and client; settings GUI; race seeds | |

Day-1 numbers from the spike (raw placements, not deduplicated): 267 chests in 72 files; 41 without a drop
parameter; major items found in chests include the Hookshot, Longshot, Megaton Hammer, Bow, Slingshot, Boomerang,
Iron and Hover Boots, Lens of Truth, Kokiri Sword, Mirror Shield, Ice Arrows and both gauntlets.

## Round index

Read **the roadmap index plus your round's file** before starting a track: this index holds milestones and
standing backlogs; `rounds/r<N>-overview.md` holds the round brief and outcome, and
`rounds/r<N>-<track>.md` holds your track's evidence and handoff.
Historical briefs are preserved verbatim, including old paths, commands and unplayed claims; they are not
current instructions. Their bare document names retain the original `plans/` context.
The standing Settings backlog below was separated from round 8, not discarded.

| Round | Dates | What merged / recorded status | Round file |
|---|---|---|---|
| 1 | 2026-11-07 | Formats and chest swap, game-data research; runtime mod-loader track pending at recorded outcome. | [Round 1](rounds/r1-overview.md) |
| 2 | 2026-11-07 | Census, save reader and first world engine. | [Round 2](rounds/r2-overview.md) |
| 3 | 2026-11-07 | Census, resource-size table, world port and seed writer; mini-seed exposed remake logic mismatch. | [Round 3](rounds/r3-overview.md) |
| 4 | 2026-11-07–08 | Child/adult remake logic, fast start, EVFL and gift census. | [Round 4](rounds/r4-overview.md) |
| 5 | 2026-11-08 | Age model, shops, whole-game chests, gifts and playtest routes. | [Round 5](rounds/r5-overview.md) |
| 6 | 2026-11-08 | Names, settings strings, text/hints, scrubs, nested size repair and played logic corrections. | [Round 6](rounds/r6-overview.md) |
| 7 | 2026-11-08–09 | Gossip hints, get models, boss hearts, gift gates and bomb-strength logic. | [Round 7](rounds/r7-overview.md) |
| 8 | 2026-11-09 | Fill robustness, get models, shops, gift experiments and freestanding native pickups. | [Round 8](rounds/r8-overview.md) |
| 9 | 2026-11-09 | Age-item warnings, Sheik/free travel, seed packs and map floors. | [Round 9](rounds/r9-overview.md) |
| 10 | 2026-11-09–10 | More gifts, Door/time-travel settings, NUP input and pots research. | [Round 10](rounds/r10-overview.md) |
| 11 | 2026-11-10 | Public docs, mod loading, keysanity research, UI base and tested gift release; no consolidated outcome in old roadmap. | [Round 11](rounds/r11-overview.md) |
| 12 | 2026-11-11 | Public polish, named small keys and physical dungeon attribution; indexed from track records, no old round section. | [Round 12](rounds/r12-overview.md) |
| 13 | 2026-11-12 | Fast-start/guide fixes, item grants, dungeon-item repairs and vanilla Gerudo-card policy; indexed from track records. | [Round 13](rounds/r13-overview.md) |
| 14 | 2026-11-13–14 | Longshot, tracker, story/quest-step fixes and progressive items; released 0.2.1. | [Round 14](rounds/r14-overview.md) |
| 15 | 2026-11-14–15 | Contributor PRs, compact tracker/free-travel UI, scrub guard and token shuffle. | [Round 15](rounds/r15-overview.md) |
| 16 | 2026-11-16–17 | Softlock entry guard, clock chain, NUP cap, minimap and Water precaution; released 0.2.2. | [Round 16](rounds/r16-overview.md) |
| 17 | 2026-11-17–18 | Warp guards, unproven sword guard, options copy, tracker counts, experimental dungeon mode, three chests and Token holds; main `2ba2f9a`. | [Round 17](rounds/r17-overview.md) |
| 18 | 2026-11-18–19 | Repairs, more checks, key/reward options and bounded played acceptance; released 0.2.3. | [Round 18](rounds/r18-overview.md) |
| 19 | 2026-11-19–20 | Scene handoffs (no-ocarina lessons, Saria farewell), Light Arrows logic, 100-token reward, Master Sword shuffle, startup-test fix; cows research, fill rejected; released 0.2.4. | [Round 19](rounds/r19-overview.md) |
| 20 | 2026-11-20–21 | Hint and shop text, excluded locations, starting inventory, trials count and token bridge, logic audit; cows and the Fortress played; open fountain research, fill rejected; PRs #37 and #38; released 0.2.5. | [Round 20](rounds/r20-overview.md) |
| 21 | 2026-11-22–24 | Tracker Checks tab and overlay, PRs #39 and #40, stick pots out of logic, Megaton Hammer as explosives, Richard and Cojiro, trials 1–2 played, chest reserve and dungeon-item hold, placement audit; released 0.2.6, then 0.2.7 (Dampé's first-race chest). | [Round 21](rounds/r21-overview.md) |
| 22 | 2026-11-24–26 | Dampé's first race, Bombchus need the bag, the tunic gifts, adult Dodongo's Cavern, story-scene presentation, Skull Kid's first win, bombs without the Bracelet (opt-in), capacities and gift items in chests, PR #41, BBender's tracker reports, Medigoron's room; released 0.2.8 (Goron City grotto hotfix) and 0.2.9. | [Round 22](rounds/r22-overview.md) |
| 23 | 2026-11-26–28 | Shuffled merchant sales, PR #42 (ocarinas and songs everywhere but shops), tunic get models, BBender's audit (DMT roof heart, Lake Hylia tree wall with AbyssDragonModding's fix), ocarina delivery rows, PR #43 review, rupee study; unreleased, ships in 0.3.0. | [Round 23](rounds/r23-overview.md) |
| 24 | 2026-11-28– | Adult Rolling Goron and Lost Woods shortcut fixes, DMT roof closed, Zora's Domain hidden-hole rule, PR #43 (event items), released 0.3.0; the all-109 freestanding rupee port and 0.3.1 pending. | [Round 24](rounds/r24-overview.md) |
| 25 | 2026-11-30–2026-12-01 | Released 0.3.2 (`109d8cbc`): logic audit, Fast Fortress and Big Poe options, static hints, experimental Forest/Fire entrances and bounded ocarina/pickup checks; private and held work continued in round 26. | [Round 25](rounds/r25-overview.md) |
| 26 | 2026-12-01–2026-12-02 | Released 0.3.3: dungeon access corrections, opt-in update notice, a faster file-codec groundwork (players unaffected), adult Fairy song logic and strict crater gates; crater descent followed in 0.3.4; held work carried to round 27. | [Round 26](rounds/r26-overview.md) |
| 27 | 2026-12-03–2026-12-06 | Released 0.3.4–0.3.7: world pickups #44/#45, Big Poe/heart-scene/preload repairs, remake logic corrections, entrance/writer hardening, tracker supplies/silver, presets/settings carry-over and stable OBS; bounded download checks played. | [Round 27](rounds/r27-overview.md) |
| 28 | 2026-12-06–2026-12-06 | Released 0.3.8: Longshot 4 profile Play/tracker, native settings refusals and outgoing settings defaults; fill/logic unchanged; all-six-fountain evidence automated on 3.2.0, with presentation repair and human checks carried forward. | [Round 28](rounds/r28-overview.md) |
| 29 | 2026-12-07–2026-12-15 | Released 0.3.9, 0.3.10 and 0.3.11 (8–10 December): fixes from the first long 0.3.8 session, the Great Fairy text repair, and the held shop-shelf, trade-item and dungeon-entrance work carried to Longshot 4 play rows. The lineup file is linked; its closing record is being written. | [Round 29](rounds/r29-overview.md) |
| 30 | 2026-12-12–2026-12-15 | Released 0.3.12 (13 December) and 0.3.13 (15 December). 0.3.13: the first Bomb Bag starts at 20, King Zora no longer blocks the way back from the Fountain, Bombchu Bowling names its shuffled prizes, Longshot is found on Linux when the launcher keeps its versions inside `launcher`, and three optional story skips; trade items anywhere was held back. The round record is being written. | — |
| 31 | 2026-12-15– | In progress: 0.3.14 with the path-conversation cut, the Cucco trade redesign, the Windows first-start retry, app choices that survive a restart, an app layout review, and the private pots and recovery-heart experiments. | [Round 31](rounds/r31-overview.md) |

Outside the rounds, awaiting a maintainer's played check: tracker auto checks (gifts read from native flags,
[design record](tracker-auto-checks.md)), checklist [tracker-auto-checks-play.md](tracker-auto-checks-play.md), static
evidence [tracker-auto-checks-audit.md](tracker-auto-checks-audit.md).


## Settings backlog (Ship of Harkinian's lists, shown by Kareem 2026-11-09)

Reference for later rounds and presets; feasibility marked [inference] is unverified. RomFS-only (D14) rules out
anything needing engine code.
- **Have:** songs anywhere; forest closed/`closed_deku`/open; dungeon items in their own dungeon or anywhere; Gossip
  Stone hints without the mask (`always`) or with it, `balanced` distribution; scrubs; shops and prices; boss hearts.
- **Likely through saved flags or flows** [inference, each needs research and an in-game test]: Door of Time open
  (the `DoorOfTime` flow counts the stones); Zora's Fountain open (King Zora moved); Jabu-Jabu open; Gerudo Fortress
  fast carpenters; skip Ganon's trials; skip child stealth, the Epona race, planting beans; start with maps and
  compasses; full wallets; Big Poe count; Rainbow Bridge conditions (the bridge's check); separate small key, boss key
  and Fortress key settings (logic and fill only).
- **Text, through `patch/text`:** static hints at Dampé's diary, the Skulltula House, merchants, Malon, the frogs,
  Saria, warp-song destinations; the Temple of Time altar and Ganondorf need their text traced first (round 6 note).
- **Research first:** random or adult starting age; shuffled dungeon rewards (round 7 researched how they are given);
  dungeon and boss entrance shuffle (whether Banc exits name their destination).
- **Needs engine code, out of reach:** ice traps, keyrings, boss and Ganon souls, Triforce Hunt, Ganon's boss key
  given by a reward count, Blue Fire and Sunlight Arrows, Bunny Hood speed, masks as adult.

