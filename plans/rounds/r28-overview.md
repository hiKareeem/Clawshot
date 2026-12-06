# Round 28 — lineup

**Started:** 2026-12-06, from main after the [round 27](r27-overview.md) close (0.3.7 plus the round record).
**Goal:** Clawshot 0.3.8 with Longshot 4 support, two generator loose ends, and the remaining Great Fairy evidence.

Longshot support at this start is **3.2.0 only**. Headless title boots on a Longshot 4.0.0 build showed that a
0.3.7 seed's files load there from a profile and that the tracker's reader reads saves 4.0 wrote. Play from the
app, a save loaded on a seed, and the tracker following a live profile are **untested** on Longshot 4.

## Lineup

| Track | Branch | What it does for the player | Kareem's play |
|---|---|---|---|
| Longshot 4 | `r28/longshot4` | Play starts a seed on Longshot 4 from the seed's own profile, and the tracker finds that profile's saves. Longshot 3.x and Hookshot stay as in 0.3.7. | About 10 minutes at the end |
| Seed-building fixes | `r28/seed-fixes` | Fewer restarts while making Recommended seeds with the forest closed; the command line refuses settings the app does not offer. | None. A change to placements needs his answer and a comparison gate |
| Great Fairies | `r28/great-fairies` | Automated visits at the five fountains where the 0.3.6 heart fix has not been run. | None now; a hand-play checklist for later |

Held from earlier rounds and not part of this lineup: the pedestal stick and nut rows, the special shop shelves
(`r27/shop-special`), trade items anywhere (`r27/trade-anywhere`) and broader dungeon entrances
(`r27/dungeon-entrances`). Their play rows are staged again on Longshot 4 once Play works there.

## Decisions at the start

- **One Longshot profile per seed** (Kareem), with that seed as its only mod, so each seed keeps its own saves.
- The profile lives inside the seed's own output folder; Clawshot writes nothing into the player's launcher data,
  profiles or saves (orchestrator's call, reversible).
- A launcher folder that holds both a 3.x build and a built 4.x version plays the 4.x one; choosing the 3.x game
  folder itself still plays 3.x (orchestrator's call, reversible).
- A seed already played on 3.x carries its own saves into its Longshot 4 profile once, by copy (orchestrator's
  call, reversible).

## File ownership

| Track | Owns |
|---|---|
| Longshot 4 | `src/clawshot/pack/hookshot.py`, `pack/runtime.py`, `pack/templates/`, `app/play.py`, `app/paths.py`, save-folder discovery in `tracker/seeds.py` and `tracker/saves.py`, the Game and Play parts of `ui/`, their tests, and the Longshot sections of the README and `docs/` |
| Seed-building fixes | `src/clawshot/generate/`, the settings parsing in `src/clawshot/__main__.py`, their tests |
| Great Fairies | No product code; its round file only |

An edit to another track's file is asked for on the round thread first.

## Load rules

- Focused tests outside the lock: at most `-n 2` with one worker, one run per track, after a check that no game
  is running.
- Full gates, sweeps and seed batches: one at a time under the round lock, on the orchestrator's go. Synthetic
  `-n 8` with 4 workers, dump `-n 8` with 3 workers, sweeps 6 workers, decided per stage from a fresh process check.
- Agents never start the game. They write drivers, which the orchestrator runs headless while Kareem's game is
  closed.
- Every behaviour change is "built, not played" until Kareem plays it.
- Commits and merge commits carry the `Assisted-by` trailer.
