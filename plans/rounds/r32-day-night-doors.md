# Round 32 — Kakariko and the ranch after dark

**A child can glide into the backyard after dark and enter Talon's house at night once he's home. The Cucco game is still daytime only. The Kakariko Potion Shop is not a child entrance.** These are changes to the search, not changes to the game. They come from Kareem's recollection of the unmodified game on 19 December 2026, not new played rows.

> 5: Yes, yes but he won't play the game unless it's day, cannot ever enter it, can only enter during day, bottle lesson is first day visit, I don't know about the back alley houses.

Asked separately about entering the ranch house before Talon is home, Kareem said:

> I don't know on Talon's house before he's there

## What the rules count

| Route | Decision and evidence |
|---|---|
| [Kakariko Village](../../src/clawshot/data/world/remake/child_kakariko.toml) to the backyard | Remove the child's daylight condition. The seven Cuccos have no time condition on their placement and their Ready schedules use Always (remake 1.1.1, `e0f3ccfa`, reading). This is the first glide over the fence. The second glide from the hill to Granny's roof still counts by day; no change to Impa's ledge. |
| Kakariko Village to the Potion Shop front | Adult and day, not child or day. The child front has interaction and opening disabled. Both adult village states check Day. The backyard door still requires adult and day; shelves and the passage to the back already required an adult. |
| [Lon Lon Ranch](../../src/clawshot/data/world/remake/child_lon_lon_ranch.toml) to Talon's house | Remove only the child's hours test. **Whether the door opens before Talon is home is unknown.** Defaults and Recommended already counted the house at any hour. The outside opening input has no Day test, but interaction shares a castle quest condition with Talon's presence. That reading does not prove entry before he returns. No new story condition: the search may count the room early. [The game inside](../../src/clawshot/data/world/lon_lon_ranch.toml) keeps its child, day and castle requirements. |

No change to the child Market Potion Shop or bottle lesson, either back-alley house, or Richard's schedule. The recollection supports daytime shop access, not a special night visit before the lesson. It gives no answer about the houses.

## Which recipes can change

- Defaults and Recommended with entrances off ignore `at_day`. The fence and ranch house already counted at night. Removing the **child** Potion Shop entrance affects reachability even here. It does not remove a child purchase or a child shortcut through the shop.
- Paired dungeon entrances turn on time checks for both the unchanged and swapped Forest/Fire draws. In these or another strict search all three direct rules can differ. With no way to change the time, the child newly gets the yard and house at night, not the game. The adult shop still needs day. An alternate route or available daylight may hide a difference in a full search.
- No placement change or parity claimed. To measure it, compare the same native inputs, placements and ordered spheres before and after for Defaults and Recommended off, then Recommended paired unchanged and swapped.

## Verification at handoff

**Written, not run.** [Twelve cases](../../tests/test_world_clock.py): three comparisons by day and night with relaxed and strict clocks. They separate the fence from the roof, the two towns' Potion Shops, and the open house from the game with its castle prerequisite met. The empty-inventory house check protects the decision not to add a story gate; it is not evidence of early physical access. No existing hours assertion removed. No player row requested.

After authorization, with the three dump variables unset, one focused command from this worktree:

```sh
CLAWSHOT_WORKERS=1 uv run --frozen --with pytest-xdist pytest -n 2 --dist loadfile -m 'not dump' -q -x --tb=short tests/test_world_clock.py tests/test_world_remake.py tests/test_dungeon_entrances.py
```
