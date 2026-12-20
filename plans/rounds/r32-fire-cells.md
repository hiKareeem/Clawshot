# Fire Temple cell access after completion

## Decision and status

19 December: Kareem chose the chest-access repair, verbatim: **“Oh, definitely a please”.**
It is always on, not a new option. The published precaution remains in force until the played rows pass;
[this branch's player wording](../../docs/fire-temple-cells.md) is marked qualification pending.

The implementation and command sections below retain the initial **WRITTEN, NOT RUN** snapshot. Subsequent
native qualification, the three played rows and the synthetic-composition correction are recorded at the end
of this document; those later observations supersede the original pending statuses.

## Read native mechanism

Nine chests, not eight: the eight small-key cells plus the native Boss Key cell. Opening the physical cage
sets `Npc_Goron_<id>_ShutterisOpen`; speaking to the prisoner and completing the rescue sets
`Npc_Goron_<id>_Delete`. The chest reads the latter, not the switch. The separate
`Npc_Goron_<id>_Adult_FireTemple_Delete` removes the rescued actor. Native NPC modules also remove remaining
prisoners when `SageOfFire_IsCompleted_Exp` is true without setting their rescue-talk flags.

That native expression means saved `Step_SageOfFire == Complete`, not merely the death frame, the
`DefeatBoss` or `GoToWarpPoint` step, nor owning the Fire Medallion. The exit scenes write Complete.

| Goron | Cell chest Hash | Chest AI module suffix | Native raw bytes | Native entry | Written raw bytes (static) | New entry (static) |
|---|---:|---|---:|---:|---:|---:|
| 005 | 5634724236470386190 | Room_02_3004 | 1597 | 1976 | 1668 | 2072 |
| 001 | 3949488292768750868 | Room_20_7421 | 1597 | 1976 | 1668 | 2072 |
| 003 | 1705064956286753527 | Room_22_e0c9 | 1597 | 1976 | 1668 | 2072 |
| 007 | 12567412825200613393 | Room_23_efdf | 1597 | 1976 | 1668 | 2072 |
| 004 | 12945617941305968586 | Room_10_b3bc | 1597 | 1976 | 1668 | 2072 |
| 002 | 16785682308850448108 | Room_04_d826 | 1597 | 1976 | 1668 | 2072 |
| 008 | 9634924691849556346 | Room_05_5b8f | 1597 | 1976 | 1668 | 2072 |
| 009 | 10521366928524045067 | Room_11_c20f | 1597 | 1976 | 1668 | 2072 |
| 010 | 14060099092170010696 | Room_17_a4ce | 2501 | 2904 | 2572 | 2968 |

All paths are `Logic/FireTemple_Level_Room_<room>_Prefab_<suffix>.logic.module.ainb`.
Native sizes and entries were **read**, while written sizes/entries are arithmetic from the unexecuted writer.

## Repair and isolation

- Each original rescue query becomes `HoldGameDataGetBoolExpSimple`, reading one unsaved expression:
  **its own rescue-talk Bool OR native Fire completion**. Nine rows, ResetType0/SaveFileIndex-1.
- Append three query strings (+71 bytes per file); rewrite only class pointer/hash and String input name/default.
  Do not add nodes, change query lists, actor references or any existing connection or string bytes.
- Last cell: keep `Unlock <- OperateAND.True`, whose inputs are `Area_ccd2` Player **IsNotHit** and rescue result.
  The completion OR replaces only that rescue operand, not the AND or the sensor.
- All nine prisoner modules, all cage switches, NPC flows, source Hashes, open/collection state and item grants stay native.
  No global rescue writes; no chest is marked collected.
- Always register the step in `patch.make_seed`, independent of shuffle selection or slice. No pool/fill/logic change.
- Nine exact inputs added to `pack/resources.toml`; the gate's fixture must gain those same inputs before native/NUP proof.

The existing prebuilt-file writer deliberately refuses file growth, so this repair uses ordinary `FileChanges`.
The approved shared edit adds **only nine exact `OWN_FORMULA` entries**, round32(bytes)+376, observed on native
1.1.1/update v131072. No generic AINB sizing rule and no change to `patch/write.py`. New entries grow by96bytes
for eight modules and64 for the last; all are under3KiB, far below256MiB. Existing size-table serialization and
mount limits are unchanged. Same-node query growth has not been booted or played.

## Written tests and commands awaiting the game-closed GO

`test_fire_cells.py`: invented byte fixtures, all nine exact identities, query-only byte changes, independent
OR truth tables over all native steps and both rescue states, last-cell player condition, unchanged saved rows/
metadata, source drift/collisions/double application, exact resource inputs, nine grown-allocation cases and an
unlisted AINB refusal. **38 synthetic cases written, not collected or run.**

`test_fire_cells_dump.py`: nine native graph/allocation witnesses, a native GameData/saved-layout witness and
common writer/size-table/untouched-NPC output witness. **11 native cases written, not collected or run.**
The actual public seed's returned transforms also have a new GameData/graph witness in `test_writer_pairs_dump.py`.
The writer registry declares the real GameData peers and direct/derived footprints; its existing three native
flow profiles now include this repair so prior writers' original edits remain required.

Focused commands (only after permission; BelowNormal/windowless, one run, worker1):

```sh
uv run --with pytest-xdist pytest -n 2 tests/test_fire_cells.py tests/test_writer_pairs.py
```

Native inputs are selected only on the native command; unset the three dump variables for synthetic work.
After the fixture has the nine files:

```sh
uv run --with pytest-xdist pytest -n 2 tests/test_fire_cells_dump.py tests/test_writer_pairs_dump.py::test_public_seed_preserves_other_game_data_writers_when_fire_cells_are_added tests/test_writer_pairs_dump.py::test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units
```

Neither command has been run. Ruff results are reported with the frozen handoff, not substituted for functional proof.

## Private qualification rows — written, not prepared/staged/booted/played

One private library family: adult Fire Temple, Volvagia beaten at the blue warp. Read baseline: adult,
`GoToWarpPoint`, six hearts,28rupees; all nine talk flags false and all nine chests closed by named Bool and
Bool64 identity. It is not a player's seed or save. No new inventory or unowned button assignment is created.

| Row | Minutes | Controlled private start | What play must show |
|---|---:|---|---|
| Normal cell after clear | 3 | Complete; Goron005 talk/actor flags false; cage open; closed near-boss cell chest; chest-front position | Absent Goron, chest opens and gives20rupees, save/Continue retains open state with no duplicate |
| Last cell after clear | 3 | Complete; Goron010 talk/actor flags false; cage open; closed last-cell chest; outside the native sensor | Absent Goron, chest opens with original player guard intact, gives20rupees, save/Continue no duplicate |
| Native talk before clear | 3 | GetBossKey; Goron005 talk/actor flags false; cage open; closed near-boss cell chest | Cannot open before talk, native rescue succeeds, then chest grants once and remains open after Continue |

The recipe uses the public writer's FireTemple-only external-placement path with two forced20-rupee prizes;
it is a private source fixture, **not a filled seed or a beatability result**. Every other Fire chest keeps its
native prize. A committed archive, native/library hashes, exact typed edits/inversion and independent disk reads
must pass before an operator boot is offered. Start coordinates are derived from the native chest's front,
not a proved collision-safe start anchor: boot/landing qualification and an immediate hand stop rule are mandatory.

Do not drop the last-cell or pre-clear control to claim the same coverage. If fewer minutes are available, stop
with the incomplete coverage recorded. Saves show collection/quest/rescue state; UI, interaction, player sensor,
landing and Continue still require the player's report and actual mod load lines. A manufactured Complete field
is not a played boss-death/blue-warp transition. No published warning is removed by this commit.

## Static verification before freezing

Scoped `ruff format --check` and `ruff check`: **PASS**, eight Python files including the private packet recipe.
No pytest or collect-only was run; the synthetic/native counts above are the written parameterizations, not
observed results. The packet's argument parsing, guards and readback have not been rehearsed during the streaming
hold. The fixture still needs the nine inputs before the operator's native/NUP run. Existing size-table handling
is unchanged; a written native witness requires its byte length to remain unchanged and below256MiB, and restores
the updated entries to check that no other entry changed.

## Review corrections

The public returned-transform witness now reads uncompressed AINB bytes directly and decompresses only `.zs`
inputs, then applies the returned transforms in their registered order. The working-set witness hashes only
production inputs (including the native size table), not absent test-only NPC files; it retains both the exact
output-set check and explicit absence checks for all nine prisoner module overrides. No production manifest or
graph edit changed. The three private player checklists retain the Open/talk, Save and Continue observations in
plain words; runtime, saved-state, sensor and evidence-collection instructions are kept in the operator record.
These corrections remain unexecuted under the streaming hold; only scoped Ruff may run.

## Played qualification and synthetic-composition correction

19 December, Longshot 4.1.0: the normal-cell-after-clear, last-cell-after-clear and native-talk-before-clear
rows all **PLAYED PASS**. Kareem reported each prize, the open chest and 20 rupees after reload. All three
final readers independently matched changed manual saves, their exact GameData/scene/query load origins and
the expected rescue state: no rescued prisoners after completion; only the tested prisoner rescued before it.
The controlled quest-state starts do not prove a full boss/warp transition or every physical cell route.
The private packet used fourteen blue-rupee fillers and the two red-rupee targets, not fourteen native prizes.

The four `test_key_bindings.py` public-factory cases constructed only key/Navi/Mido GameData and therefore lacked
all nine Fire rescue Bools, the native completion expression and quest Enum. The always-on repair intentionally
validates these inputs even for a key-only world or slice; skipping that validation would conceal native drift.
The fixture now merges the independently invented Fire GameData before calculating its save-layout metadata,
as it already did for Mido. No production code, writer ordering, manifest, graph or native refusal changed.
A missing-rescue-row case explicitly retains the refusal.

This is an incomplete synthetic fixture, not a missing input in the supported native 1.1.1 data: the real
packet's public writer already passed the identical strict guard before the three played rows. No public
setting removes these inputs or changes their names; a modified or incompatible dump must still refuse them.
The requested whole synthetic tier is the composition check for this test-only correction, not another dump
run or a new seed build.
