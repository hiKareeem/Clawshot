# Shield Grave chest — no ReDead fight requirement

## Played evidence and decision

Kareem, 2026-12-04 (0.3.4 play, screenshot): a child opens the chest from the side past the living ReDead;
no fight needed. Kareem explained: "I think in the original you couldn't open chests from the side so it
was blocking, but it's fine here". Claude relayed the screenshot and approved making the child rule True.
This is played evidence, not merely a native-data inference.

## Native linkage note

In `Banc/Graveyard/Graveyard_Child_Dynamic.bcett.byml.zs`, chest `Obj_TBox_A_06`
Hash16912540161937823130 and `Enemy_ReDead` Hash17994273783244561622 have no Presence or Links.
Each ID occurs only as its own actor Hash and physics placement ID in the decoded child Dynamic file;
neither occurs in the child Static bank's AiGroup references. No enemy-clear binding between them was found
in that placement data. The screenshot is decisive even if a separate engine detail were later discovered.

The previous weapon gate followed a guide's suggested order, "defeat it, then open the chest", rather than
a demonstrated native unlocking requirement.

## Scope and regression

`remake/child_graveyard.toml` sets only the Shield Grave chest's local rule to `True`. Its translated
baseline `was = "True"` remains honest; the previous restrictive override is documented above, not substituted
for the translator's baseline. The grave's child night/time-flow entrance and all other graves remain unchanged.
The Master Sword audit comment no longer suggests this chest needs a fight.

The focused test starts a weaponless child in the Graveyard, retains the blocked entrance before Time Flows,
and then accesses this chest once that entrance prerequisite is present. The unrelated older Heart Piece
regression no longer asserts that the Shield Grave chest needs a weapon.

## Verification

Scoped `ruff format --check` and `ruff check` passed on the three changed logic test files.
Focused synthetic pytest (`-n 2`, `CLAWSHOT_WORKERS=1`) passed **114 tests** across
`tests/test_world_remake_play.py`, `tests/test_world_rupee_routes.py` and
`tests/test_world_remake_zoras_domain.py`, including the weaponless-child chest case and retained entrance gate.
The checks ran BelowNormal and windowless after a successful player-process query; dump variables were unset.
No sweep was run by this track; the maintainer owns the combined sweep.
