# Round 26 — entrance hardening (cs25f)

Base: main `109d8cbc2b055dea871a9948a1e9eb21677edf37` (0.3.2).
Branch/worktree: `r26/entrance-hardening`, `E:/OOTRemake/clawshot-r25/entrance-hardening`.
Claude's overnight assignment, 2026-12-01: S1/S2 only. Main merge reported already up to date;
no rebase, merge commit, version bump or modification to the frozen Shadow/Spirit branch/packet.

## Changes

- **S1, fail closed before producing transforms.** Movable Forest/Fire definitions pin the native
  entry and return starts/arrival events and first-intro identities. The complete Dynamic bundle
  must match the supported contract, including both intro fields together and no extras. A valid
  but unrelated registered start or another known arrival is not sufficient.
- Every involved GameBancInfo scene must match its physical Banc reference. Selected front preloads
  must use that exact scene path and native MQ role, not merely contain the right field names.
  Changing both a preload and its registry entry to agree on a foreign scene is refused too.
  Errors explicitly name an unsupported **game dump** and recommend an unmodified supported dump.
- Current `e0f3ccfa` dump readback supplied all six movable actor contracts and the six involved
  Banc scene identities. No new game input/resource-list entry or runtime code is needed. Identifiers
  are definition metadata; decoded trees remain outside the repository.
- **S2.** Forest's expected native boss-warp region is **Kokiri Forest**, in identity and swapped
  paired worlds, spoiler and tracker. Compilation retains the actual single live native target and
  its rule/clock metadata, checking it against the supported definition instead of substituting it.
  A changed native graph target is refused. Runtime boss-warp files, first/repeat story and clocks
  are not changed. No new in-game landing proof is claimed.
- Updated `docs/settings.md` and `docs/logic.md` to remove the two now-corrected known limits while
  retaining the warning that unrelated modified/missing game resources are not certified.

## Focused proof

Both pytest process queries succeeded with **PLAYER_GAME_COUNT=0**. The wrapper still enforced
`-n 2 --dist loadfile`, `CLAWSHOT_WORKERS=1`, BelowNormal and windowless; no tests depended on game exit.

- Scoped Ruff format/check: **4 Python files passed**. Initial format diagnostics printed two
  files' wrapping changes; fixed those exact lines manually. No pytest failure or unchanged retry.
- `uv run --frozen --with pytest-xdist==3.8.0 pytest -n 2 --dist loadfile
  tests/test_dungeon_entrances.py tests/test_dungeon_entrances_patch.py
  tests/test_dungeon_entrances_ui.py -q -x --tb=short`:
  **71 passed, 1 skipped, 43.91s**. The skip was the intentionally unset dump node below.
- `OOT_ROMFS=E:/Games/Hookshot/romfs` with the same caps, selected node
  `tests/test_dungeon_entrances_patch.py::test_supported_dump_front_routes_pass_closed_contracts_and_retarget_in_memory`:
  **1 passed, 3.49s**. Constructs the real moved-front/preload transforms and independently checks
  all six native actor retargets in memory, preserving every other actor/trigger field. No output mod.
- Regression cases cover missing/empty/altered intro/arrival fields, unfamiliar return events,
  registered-but-wrong starts, entry/reverse preload paths and MQ roles, mutually altered scene
  registry/preload, native Forest landing on both maps, and unexpected native graph destinations.
  The synthetic positive preload oracle no longer calls the production preload selector.
- **OFF byte test:** fixed-placement synthetic seed, no fill or native build. The complete written
  file map is byte-identical to the no-entrance-step control (main's OFF pipeline), and every input
  byte remains unchanged. Includes serialized mod resources and output metadata, not just settings
  strings/graph equality. Existing native-OFF graph/string tests also pass. This is not a claim of
  a newly built native main-versus-branch seed-directory A/B while Kareem is playing.

Log: `E:/OOTRemake/work/r26-entrance-hardening/focused-check.log`.
No seed build, sweep, gate, timing run, cargo build, boot, save/played-output write or `runs/` access.
EN-02/EN-03 results are Claude-owned and not prerequisites for this slice; no extra play row.

## Integration limits

Only the currently released Forest/Fire mode is in this main-based slice. When the provisional
Shadow/Spirit branch is later integrated, its movable fronts must also acquire native pinned
start/arrival/intro contracts; empty descriptors deliberately cannot authorize an unfamiliar route.
Its pack matrix remains a separate merge prerequisite owned/coordinated with cs25e. No shared
`tests/test_pack_nup_dump.py` edit was made. Owner chooses the next release version; original played
outputs/recipes must not be rewritten. Older paired map metadata naming the old Forest subregion
is not silently accepted as the newly rebuilt map.

## Round 27

Carried into the round-27 gate candidate by cs27f at the orchestrator's request. The
hardening merged cleanly; both documentation sections retain the current base's facts.
Static comparison against the round-26 base found no intervening changes to entrance
definitions, starts/arrival contracts, scene paths or the entrance compiler/writer.
The native world still gives Forest's blue warp its Kokiri Forest landing.

World-pickup placement writers can share a dungeon Banc with front routing. They edit
their own actor Hash, not entrance Dynamic bundles; generated pickup packs, ActorInfo
and receipt flows do not touch the pinned StartPos/GameBancInfo/GameBancParam inputs.
A new synthetic shared-Banc case composes a generated Hammer floor pickup and the
front inverse, checking both actor edits and unchanged unrelated fields in both orders.
Missing required entrance inputs now report the same player-actionable refusal as
altered inputs: **use a complete, unmodified supported game dump**. Four missing-input
cases cover StartPos, GameBancInfo, an actor Banc and a GameBancParam.

Focused pytest is held by the orchestrator's early-start gate; **zero round-27 tests
have run**. Planned focus: `test_dungeon_entrances.py`,
`test_dungeon_entrances_patch.py`, `test_dungeon_entrances_ui.py`, and the floor-pickup
writer tests, using two pytest workers and one generator worker after permission and
the player-game process check. The selected dump node is
`test_supported_dump_front_routes_pass_closed_contracts_and_retarget_in_memory`;
it reads dictionary packs, StartPos, GameBancInfo, Forest/Fire and their two exterior-era
Bancs, plus their GameBancParams and inherited parents. No new pack resource is needed.
No provisional dungeon or new play row is included on this branch.

The release-owned README remains untouched until the orchestrator posts MAIN MOVED
after publication. Then merge main without rebasing and align its entrance warning
and Forest landing description before final delivery; the orchestrator assigned
those entrance lines to this track. Current proof is static only, not a new native
build, played landing or packet-byte comparison.

Round-27 scoped `uv run --frozen ruff format --check` and `uv run --frozen ruff
check` both passed on the four changed Python files. Five new synthetic cases are
written, not executed. No seed build, pytest, boot or compiled build was run.

The orchestrator also assigned the tracker entrance sentence to this branch: it now
reports the native Kokiri Forest landing in both modes, with no new played claim.
No other tracker text changed. App help and README alignment remain held for the
released-main merge; neither expands the public entrance pool.
