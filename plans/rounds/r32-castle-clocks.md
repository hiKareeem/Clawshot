# Round 32 — No opening hours at the castle

**Link need not wait for night to take three routes.** He still needs the Golden Gauntlets to lift the Great Fairy's rock and the Rainbow Bridge to cross to the castle. The change is to the route search, not to the game's clock or doors. On 19 December 2026 Kareem accepted the proposal to remove these three time tests: “4: Yeah that's fine.” No ruling on shop hours follows from this.

## Reading, remake 1.1.1 (`e0f3ccfa`), not a play

The [remake overrides](../../src/clawshot/data/world/remake/adult_ganons_castle.toml) keep the original rules as `was` checks. The [shared junction](../../src/clawshot/data/world/hyrule_castle.toml) still sends a child to Hyrule Castle and an adult to Ganon's grounds. The [outside map](../../src/clawshot/data/world/outside_ganons_castle.toml) still supplies night on arrival.

| Crossing | What the files show | What changes |
|---|---|---|
| Castle grounds back to the Market | GanonCastle request `13693906042294233218`, contact group `bad1`, targets `Market_Adult/Market_Entrance_FromCastle`. No clock or presence condition found. | Child or night → either age at either time. |
| Ganon's grounds to the Great Fairy | Heavy rock `13713923972504494620` in `30f3`, removal saved by `GanonCastle_Field_LiftRock`. No clock in this group or fountain groups `5749` and `205f`. | Usable Golden Gauntlets and night → usable Golden Gauntlets. The reward has its own requirements. |
| Castle ledge to lobby | Contact request `2915220413397515389` targets `InsideGanonCastle/Entrance`. No time check found there or in `Dm_SY_BancChangeGo_GanonCastle`. The bridge scene is separate (`14ba`). | Night → either time. Neither direction across the bridge changes. |

## Expected effect and checks

Defaults and Recommended with dungeon entrances off already treat the clock terms as true. With paired dungeon entrances both an unchanged Forest/Fire draw and a swap turn on `ensure_tod_access`. A standalone strict search does too. The former `at_dampe_time` needed the night bit, not Sun's Song. On an ordinary trip through Ganon's grounds that bit already reaches the junction and ledge. A direct daytime check at the junction or on returning from inside need not have it. A full search can also skip testing an exit whose destination is already reached. No placement or sphere change is expected on ordinary paired routes; unchanged fills alone would not prove the correction.

**Written, not run at handoff.** No existing assertion found requiring any of the three night gates; none removed. [Six new cases](../../tests/test_world_clock.py) check the three exits directly by day and night with strict and relaxed clocks, including Silver versus Golden Gauntlets and child use, then check arrival from the junction in both modes: adult gets night, child cannot enter those grounds, no bridge without its requirements. No new play row requested. No claim of a daytime arrival in the game, a paired fill result or output parity.

After authorization, with the three dump variables unset for the first command only, from this worktree:

```sh
CLAWSHOT_WORKERS=1 uv run --frozen --with pytest-xdist pytest -n 2 --dist loadfile -m 'not dump' -q -x --tb=short tests/test_world_clock.py tests/test_world_remake_adult_ganons_castle.py tests/test_world_remake_adult_time.py tests/test_dungeon_entrances.py
```

Separate operator-only native fill check with the supported dump, one paired Broad case, no mod writer:

```sh
CLAWSHOT_WORKERS=1 uv run --frozen pytest -m dump -q -x --tb=short 'tests/test_dungeon_entrances_fill_dump.py::test_reported_broad_seeds_generate_on_first_attempt_without_crater_traps[25008022]'
```

Expect a first-attempt win and no audited Crater traps; this is not a comparison against the preceding release. For a comparison use the same native inputs on both revisions, Recommended paired 0 (unchanged) and 6 (swap), check the drawn map, placements and ordered spheres, and investigate any difference.
