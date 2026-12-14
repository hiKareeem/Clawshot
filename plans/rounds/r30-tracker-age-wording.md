# Round 30: Checks collection age

Kareem reported the Fairy Note Heart Piece Chest saying the adult could not reach it *yet*. The adult reads
the note; only the child can open the chest (`extra_hyrule_field.toml`, `is_child and at('Hyrule Field',
is_adult)`). The maintainer approved a tracker-only optimistic pass, cached per loaded seed.

## What the detail means

`showDetails` uses `logicWords` for both shuffled and vanilla rows. The live child/adult/either flags include
reachable restocks; they do not distinguish age restrictions from missing items. `SeedLogic` now adds
`collectible_as` to open checks. A separate search starts with saturated item and save-mapped counts in both
inventory views, not the spoiler's assignments. The seed's compiled rules, region paths, event derivation,
time of day and age-return gate still apply. This is a logical upper bound, not a promise that a specific
remaining item or route exists. It never supplies the live search, filters, counts, marks, saves or OBS.

- One eligible age: “In logic as child. Child only.” or the adult equivalent. When blocked, name the same
  restriction before “Out of logic”. It is the collecting age, not the selected view or prerequisite age.
- Both eligible: retain “can't reach it yet” for the currently blocked age, or “neither age … yet” if both
  are blocked. Without evidence either can reach it, do not promise future access.
- Both in logic, the either-only trip, no save, unavailable logic, collected, empty, marked/skipped, missing
  logic, supply and unread-item caveats keep their own wording.

## Focused proof

Synthetic tracker logic, vanilla rows, Node Checks and a private headless Edge panel check: 139 passed at one
worker. The remake tests cover free travel on and off; the starting age is fixed to child in the shipped
settings. A synthetic starting-age exit covers both starts crossed with both travel modes. Inspected private
screenshots `shots/child-only.png` (Fairy Note) and `shots/adult-only.png` (rolling Goron) at 1247 × 900.

`TrackerSession.configure` on the same stored 240-check developer control, empty save folder, isolated
interpreter per revision, first load and median of the next three (wall time, shared machine):

| Revision | First load | Warm median |
| --- | ---: | ---: |
| `1a30b6f2` | 4.104 s | 1.448 s |
| With wording | 3.755 s | 1.737 s |

Timing the new pass directly gave 11.54, 7.35, 7.47 and 7.52 ms, one invocation per configuration, none on
subsequent unchanged snapshots. The whole-load difference includes unrelated timing variation. The pass
is below the requested 0.5 s threshold without deferring work to first hover.
