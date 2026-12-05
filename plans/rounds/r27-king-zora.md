# Adult King Zora passage

## Decision and scope

Kareem approved correcting the adult passage if the clean headless crossing succeeds, relayed by Claude.
The accepted crossing below now satisfies that condition.
This addresses [issue #46](https://github.com/hiKareeem/Clawshot/issues/46), not a new Fountain-open setting.
Only the adult forward and return passage edges change; child Letter delivery, existing Fountain settings,
King thawing, the Water Temple source gate and every check's own requirements remain unchanged.

## Native evidence

Supported build e0f3ccfa has separate child and adult King Zora actors. Both
`Banc/ZoraDomain/ZoraDomain_Adult_Static.bcett.byml.zs` and its `Adult_Alternative_Static` counterpart place
`Npc_Zora_KingZora_adult` aside without a Letter-history placement condition. The child dynamic bank instead
places `FldObj_AirWall_Player` Hash14853753789178157158 while `HavePlayedEvent.Dm_Zora_0010` is false.
The child Letter demo is not an adult placement selector.

The shared Water-after-Step06 and King cloth predicates discussed in [the earlier opening research](r20-open.md)
control cloth-simulation collidables; they alone do not prove a player-passage condition or a moved adult anchor.
SageOfWater's frozen/thawed state is separate from the child's Letter hand-in and from a shuffled Sapphire.

Returning from the Fountain first lands behind the King in the Domain map: a map-name change alone does not
prove the return passage. Acceptance must include walking back past the King to the front side, as well as the
forward walk into the Fountain, without a Letter hand-in, Sapphire acquisition or thawing action.

## Model and regression coverage

The existing `remake/adult_zoras_domain.toml` overrides both translated passage edges, with their original
`was` expressions retained. The resulting rule is `is_adult or Deliver_Letter or zora_fountain == 'open'`.
The generated N64 region file is untouched.

Focused cases use age-isolated searches starting separately in the Domain and Fountain. They cover adults
without Letter history in both directions; children with and without delivery history under closed, adult and
open Fountain settings; ordinary child Letter delivery; and the retained thaw/underwater requirements.

This loosens the fill frontier for recipes which can reach adult Domain before logical Letter delivery.
Placements elsewhere may change as a consequence; no particular regenerated seed or unchanged output is claimed.
The maintainer's combined main-plus-change sweep is separate from this track's focused checks.

## Acceptance

**Headless walk: PASS**, Claude, 2026-12-04, Longshot 3.2.0. With a clean early-adult save
(Letter scene unplayed, Water quest Ready, no Sapphire), adult Link walked past frozen King Zora
into Zora's Fountain and back, both with no mod and with a 0.3.4 seed.
The return check included walking from the behind-King Domain landing to the front side, not only
changing maps. Live flags stayed clean before and after the crossings; no Letter hand-in,
Sapphire grant, thawing action or story event was used. This is a headless check, not a new Kareem play result.

Scoped `ruff format --check` and `ruff check` passed on the three changed logic test files.
Focused synthetic pytest (`-n 2`, `CLAWSHOT_WORKERS=1`) passed **114 tests** across
`tests/test_world_remake_zoras_domain.py`, `tests/test_world_rupee_routes.py` and
`tests/test_world_remake_play.py`, including both adult directions without the Letter and the child/settings cases.
The checks ran BelowNormal and windowless after a successful player-process query; dump variables were unset.
No sweep has been run by this track.
