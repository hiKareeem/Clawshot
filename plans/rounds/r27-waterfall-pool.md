# Hyrule Field waterfall pool — no Scale requirement

## Played evidence and decision

Kareem, 2026-12-04: all nine waterfall-pool rupees were collected as a child without any Scale in his
0.3.4 playthrough. Claude's read-back found the Progressive Scale cell at tier 0 and never held.
Kareem approved the correction: "Yeah that pool doesn't need the scale, we can drop it".

This supersedes the earlier Silver-Scale precaution in [the rupee route record](r24-rupees.md).
The original depth-based inference is not a substitute for the observed collection.

## Scope

Only the nine `HF Zora Waterfall Pool Underwater Rupee` rules change from `is_child and can_dive` to
`is_child` in `remake/rupee_routes.toml`. Their identities, age restriction, vanilla reward definitions and placement policy
are unchanged. The adult Water Temple gate-floor and laboratory tank-floor rows retain their existing rules.

The focused regression starts a child at the production Field approach with no Scale and checks access to
every pool rupee. The existing equipment/age boundary case now accepts the no-Scale child; its adult and
the deeper-water cases remain.

## Verification

Scoped `ruff format --check` and `ruff check` passed on the three changed logic test files.
Focused synthetic pytest (`-n 2`, `CLAWSHOT_WORKERS=1`) passed **114 tests** across
`tests/test_world_rupee_routes.py`, `tests/test_world_remake_play.py` and
`tests/test_world_remake_zoras_domain.py`, including the no-Scale pool case.
The checks ran BelowNormal and windowless after a successful player-process query; dump variables were unset.
No sweep was run by this track; the maintainer owns the combined sweep.
