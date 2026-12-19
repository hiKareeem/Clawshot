# Round 32 - Two more child Skulltulas need the night clock

**A child with a Boomerang still needs a way to meet Zelda and finish Impa's send-off.** The
Skulltulas under Gerudo Valley's first bridge and on the Guay cliff at the Desert Colossus were
missing that requirement. The search can count a story step Link can do with what he has; it
need not be done in the save. This is a route correction, not a change to the clock in the game
or a claim that these were the particular tokens a player saw on the Checks page.

## Evidence and scope, 19 December 2026

Reading, not a played check. Maintainers approved applying the existing child clock rule:
[Time Flows](../../src/clawshot/data/world/remake/child_hyrule_castle.toml) requires both
Field arrival and the meeting through Impa's send-off ([clock evidence](r16-time.md)).

- [First bridge](../../src/clawshot/data/world/remake/child_gerudo_valley.toml): child nocturnal
  actor [in the census](r3-census.md), Boomerang as before. Even a region that supplies both hours
  cannot stand in for starting the clock.
- [Guay cliff](../../src/clawshot/data/world/remake/adult_desert_colossus.toml): nocturnal in both
  ages. Child Boomerang gets the same requirement. Adult Longshot still works at night without
  a child clock event. A short Hookshot is still not enough.

Swept `at_night` and `at_dampe_time` in the world and selected rules against the remake overrides.
No further supported child omissions found. The Fountain's hidden cave has a bare Hookshot test
inside but needs usable Silver Gauntlets to enter. Adult equipment or explicit age gates cover the
other adult routes. The ranch Rain Shed and Back Wall tokens are absent in the remake. Neither the
optional `gold_skulls_ignore_daytime` bypass nor any retrieval requirement changes.

## Settings and verification

Defaults and Recommended relax hours, not the story condition. Both previously counted each of
these child routes with the Boomerang and access to the spot alone. Both now wait for the clock
route. Neither preset shuffles tokens by default. Strict hours, including either paired dungeon
draw, still need an available night as well. A change to a particular fill hasn't been measured.

Written, not run: [four cases](../../tests/test_world_remake.py) cross strict and relaxed hours
with the token bypass off and on, checking both times, retrieval and age. After authorization,
with dump variables unset:

```sh
CLAWSHOT_WORKERS=1 uv run --frozen --with pytest-xdist pytest -n 2 --dist loadfile -m 'not dump' -q -x --tb=short tests/test_world_remake.py tests/test_world_remake_adult_desert_colossus.py tests/test_world_token_routes.py tests/test_world_clock.py
```
