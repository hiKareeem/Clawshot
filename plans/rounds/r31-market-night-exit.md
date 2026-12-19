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

## Separate question: Prelude of Light

A [debug teleport](r21-pr40.md) put Kareem on the wrong side of the raised bridge. That was **not** a Prelude warp. With Gifts and songs, including Recommended, an early child lesson can give Prelude. Anywhere supported allows other shuffled sources too; starting items can grant it directly. Plain Defaults leaves the ordinary lesson after Forest Temple. The risk needs a child who actually warps during that short interval without another way out; no frequency or ordinary-play trap is established.

**Proposed private play, three minutes, not played:** from Hyrule Field with the escape pending, the Door closed and Prelude the only warp, try the song. Report a refusal or the landing. If admitted, try walking out, save and reload the newest save, and report the bridge and the way out again. This is separate from checking the normal night crossing.
