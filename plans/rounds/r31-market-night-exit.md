# Round 31 — Leaving the Market at night

**Child Link need not wait for daylight to walk from the Market to Hyrule Field.** This changes the route the randomizer counts, not the bridge in the game. When Zelda is about to flee, the bridge is up for a story reason. Waiting for morning won't lower it.

Kareem, 18 December 2026, verbatim:

> What do you mean "our logic doesn't let a child leave the Market at night?" If its the drawbridge, it's actually down always in this game, except if you've procced the Zelda escape sequence. If it was an N64 constraint, we can remove it

## Clock only

The [remake rule](../../src/clawshot/data/world/remake/child_market.toml) replaces the [inherited daytime restriction](../../src/clawshot/data/world/market.toml) on that one exit. The [way back](../../src/clawshot/data/world/hyrule_field.toml), shop hours, night checks, Impa's send-off and the Door of Time are unchanged. Defaults and Recommended already ignore the daytime condition. The stricter clock used with paired dungeon entrances checked it. A route through the castle grounds can hide the difference in a full search, so [the direct crossing cases](../../tests/test_world_clock.py) exercise both directions without Sun's Song, at both ages, by day and by night, with both clock settings.

**Reading, not a new play:** on build `e0f3ccfa`, the child Market exit has no clock test. The [bridge flag and escape](../03-game-data.md) depend on story progress: after Impa's send-off and completion of the Fire and Water stone quests, the bridge rises. Zelda's escape on the Field side lowers it. The search does not model that temporary closure. This change adds no bridge state, refusal or guarantee that a child arriving inside can get out.

## MARKET-AB — four matching pairs

**Maintainer run, 18 December 2026, 19:22:22–19:26:30.** Main `972a4099` against `5514113d` on `r31/market-night-exit`: `MARKET-AB PASS 4 PAIRS 8 FILLS 0 DIFFERENCES`. Each pair had identical item placements (including fixed rewards) and collection spheres in the same order. All eight fills passed the goal, first adult return and verified-region return checks.

| Settings | Seed | Placements | Spheres | Direct child night exit without Sun's Song, before → after |
| --- | ---: | ---: | ---: | --- |
| Defaults | 0 | 1,442 | 28 | Yes → Yes |
| Recommended | 0 | 1,441 | 23 | Yes → Yes |
| Recommended, paired Forest/Fire unchanged | 0 | 1,441 | 23 | No → Yes |
| Recommended, paired Forest/Fire swapped | 6 | 1,441 | 20 | No → Yes |

Only the two strict searches changed their answer for the direct crossing. These four comparisons did not write mods, test other seeds or show what happens at a raised bridge in play.

## Two different crossings — 18 December 2026, Longshot 4.1.0

**Ordinary night walk, one play.** With Zelda's escape not pending, Kareem walked out of the Market as child Link at night. This optional last step of row 46 called for no save. His report:

> Drawbridge is down, could get to the field.

**Row 49, PRELUDE-03, one play — separate issue outside this clock change.** A [debug teleport](r21-pr40.md) had put Kareem behind the raised bridge before. This time he played the song himself. His report:

> 49: Bridge is up. Prelude took me to ToT, walked out to Hyrule Field map, hit the raised drawbridge, cannot get around. Same position after reload, bridge still up

The maintainer built and staged a private row on public 0.3.14 (`972a4099`, Defaults), **not** the clock change. Only Prelude ownership was added to a library child save. Plain Defaults leaves that lesson until after Forest Temple. This was not a playthrough from New Game.

The played log shows `mods: Event/EventFlow/DoorOfTime.bfevfl.zs` and both child Field placement files from the row. It records Hyrule Field, song 11 recognised on the buttons, Market, then Hyrule Field. The screenshot shows the Field name while Link faces the planks. **Loading the Field map did not put him across the bridge.** The first autosave is in the Market. The next autosave and the manual save are at the same gate on the town side, less than 2 mm apart. The reload result is Kareem's report, not a new save or an identified slot in the log.

The start and all three saves agree: Impa's send-off done, Fire and Water stone quests complete, Door of Time at Step03 and shut, bridge up, escape unplayed, Fairy Ocarina and no other warp song. The [escape trigger](../03-game-data.md) is beyond the gate. No ordinary way out was found on those saves. Death, restarting the game and other ways out were not played.

**Advice for an early Prelude:** if the bridge is up, don't warp into town. Approach from Hyrule Field and see Zelda flee first. Keep a separate save outside.

Recommended can give Prelude at a child lesson; Anywhere supported adds other sources, and starting items can grant it directly. The search can count the blocked walk, but its [Prelude rule](../../src/clawshot/data/world/root.toml) already requires the same permission to [leave the forest](../../src/clawshot/data/world/kokiri_forest.toml) as the normal road to the Field. This play shows a dangerous choice, not a seed that forces it. No change to the bridge or the song here.
