# Round 32 — Kakariko, the ranch and the Market back alley

**Wake Talon at the castle before trying his ranch house.** The search counts the house once a child can do that, even at night. The Cucco game is still daytime only. A child can glide into the backyard after dark. The Kakariko Potion Shop is not a child entrance. These are changes to the search, not changes to the game. The hours and village routes come from Kareem's recollection on 19 December 2026:

> 5: Yes, yes but he won't play the game unless it's day, cannot ever enter it, can only enter during day, bottle lesson is first day visit, I don't know about the back alley houses.

Asked separately about entering the ranch house before Talon is home, Kareem said:

> I don't know on Talon's house before he's there

**Played later that day:** Kareem found the door shut before waking Talon (one child visit, Clawshot 0.3.15, Longshot 4.1.0). This answers the early-entry question, not the hours. It does not isolate the interval between a native Egg hatching and waking Talon.

Kareem also checked the two ordinary Market alley houses as a child on 19 December 2026 (Clawshot 0.3.15, Longshot 4.1.0):

> Both Market alley doorways open during day and night

## What the rules count

| Route | Decision and evidence |
|---|---|
| [Kakariko Village](../../src/clawshot/data/world/remake/child_kakariko.toml) to the backyard | Remove the child's daylight condition. The seven Cuccos have no time condition on their placement and their Ready schedules use Always (remake 1.1.1, `e0f3ccfa`, reading). This is the first glide over the fence. The second glide from the hill to Granny's roof still counts by day; no change to Impa's ledge. |
| Kakariko Village to the Potion Shop front | Adult and day, not child or day. The child front has interaction and opening disabled. Both adult village states check Day. The backyard door still requires adult and day; shelves and the passage to the back already required an adult. |
| [Lon Lon Ranch](../../src/clawshot/data/world/remake/child_lon_lon_ranch.toml) to Talon's house | Keep adult access. For a child use [the Cucco game's castle route](../../src/clawshot/data/world/lon_lon_ranch.toml), not its hours: reach Hyrule Castle Grounds with the Weird Egg or Chicken, or skip child Zelda. With [Child trade](../../src/clawshot/data/trade.toml), only the Cucco counts, not an Egg or Zelda's Letter. The world has no separate child wake event. The door's interaction and Talon's presence read the castle step, not a day test. The native hatch reaches Step03_02; the shuffled Cucco wake reaches Step04. Neither the ranch song nor meeting Zelda is required to enter. |
| [Market Back Alley](../../src/clawshot/data/world/remake/child_market.toml) to the man in green's house | Remove the night and clock conditions. The [Dog Lady's door](../../src/clawshot/data/world/market.toml) was already open at all hours. The play covers the two doors, not Richard's schedule or the Bombchu Shop. Both keep their night rules; the shop also requires King Dodongo's defeat. |

No change to the child Market Potion Shop or bottle lesson. The recollection supports daytime shop access, not a special night visit before the lesson.

## Which recipes can change

- Defaults and Recommended with entrances off ignore `at_day`. The fence and ranch house already counted at night. Both presets now require the child's castle route for the house. Inside are **only the Cucco game and three pots**. The game already required that route, and the pots are private, so no additional public prize gets a new prerequisite. Removing the **child** Potion Shop entrance affects reachability even here. It does not remove a child purchase or a child shortcut through the shop.
- Both presets ignored the hour but still required `Time Flows` for the man in green's house. A child who can reach the alley now gets that room **before the clock starts**. It contains only three private pots, no event or public reward, and the only exit goes back to the alley. No other route opens through it.
- Paired dungeon entrances turn on time checks for both the unchanged and swapped Forest/Fire draws. In these or another strict search all four direct rules can differ. With no way to change the time, the child newly gets the yard at night and, with the castle route, the ranch house but not the game. The adult shop still needs day. The man in green's house now also counts by day after the clock starts. An alternate route or available daylight may hide a difference in a full search.
- No placement change or parity claimed. To measure it, compare the same native inputs, placements and ordered spheres before and after for Defaults and Recommended off, then Recommended paired unchanged and swapped.

## Verification at handoff

**Written, not run.** [Clock cases](../../tests/test_world_clock.py) by day and night with relaxed and strict clocks separate the fence from the roof, the two towns' Potion Shops, and the ranch house from the game. They cover each native item with and without castle access, the castle without either item, unrestricted adult entry, and strict Child trade with the Cucco, Egg or Letter alone. [The early Letter case](../../tests/test_trade_settings.py) also checks that only the shuffled Cucco gets the child into the house. Four alley cases check both doors with and without the story clock and keep Richard unavailable without it. No player row requested.

After authorization, with the three dump variables unset, one focused command from this worktree:

```sh
CLAWSHOT_WORKERS=1 uv run --frozen --with pytest-xdist pytest -n 2 --dist loadfile -m 'not dump' -q -x --tb=short tests/test_world_clock.py tests/test_world_remake.py tests/test_dungeon_entrances.py tests/test_trade_settings.py
```
