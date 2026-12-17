# Round 31 — lineup

**Started:** 2026-12-15, from main at Clawshot 0.3.13 (tag `v0.3.13`) plus the player-site update.
**Goal:** Clawshot 0.3.14: what round 30 left built but unplayed, two app requests, a review of the whole app's
layout, and the two private pickup experiments carried on. No release date is set.

[Round 30](r30-overview.md) and [round 29](r29-overview.md) are closed; this file lists what carries over from them.

## Lineup

This is the opening plan. For the later results on Longshot 4.1.0, see the
[forest path](r30-mido-path-cut.md#played-results) and [child trade](r31-trade-cucco.md#played-results)
on 16 December, then [Play and tracking](r31-app-ux.md#played-results) and
[reopening the last seed](r31-app-remember.md#played-results) on 17 December.
Only child trade became available.

| Track | Branch | What it does for the player | Kareem's play |
|---|---|---|---|
| Path conversation cut | `r30/mido-path-cut` | With "Shorten the Great Deku Tree's story after Gohma" on, the Mido, Saria and Navi conversation on the way out of the forest no longer plays. Cut only: Mido's schedule is not changed. Written and reviewed, not played. | 3 rows, about 14 minutes |
| Cucco trade redesign | `r30/trade-cucco` | Brings back trade items anywhere, built around the Cucco instead of the egg that failed to hatch in play. Child side first; reviewed on synthetic tests only. Trade items anywhere stays refused until this is played. | About 18 minutes |
| Windows first start | `r30/first-start-move-retry` | The first start no longer stops once with "could not download uv" when Windows briefly refuses to move the downloaded runner. | None |
| Older docs wording | `r30/docs-player-terms` | Older play notes in the README and docs say what a player sees instead of internal labels. | None |
| App remembers | `r31/app-remember` | The Checks tab keeps "In logic for", "Show", hidden finished areas and folded areas across restarts; a new preference, off by default, reopens the last tracked seed at start; a settings string pasted with Discord backticks is accepted. | About 2 minutes |
| App layout review | `r31/app-ux` | A screen-by-screen review of the app with a proposal and a mock for Kareem to read before anything is built: setup shown once, app preferences apart from seed settings, sharing at the top, My seeds as its own tab, the tracker first on its tab. | Reading the proposal |
| Pots | `r31/pots` | Private experiment, off by default: pots as checks in one room, with the halo that marks a pot still holding its check. First an honest answer on what could ship and when. | At most 15 minutes, later |
| Recovery hearts | `r31/recovery-hearts` | Private experiment, off by default: the recovery hearts lying on floors as checks, the last freestanding kind. First an honest answer on what could ship and when. | At most 15 minutes, later |

## Decisions at the start

- Kareem approved the lineup on 15 December and gave the points the layout review starts from.
- The path conversation is cut only; the always-on change to Mido's schedule was declined (15 December). The
  off-screen Mido known issue stays as published.
- The last-seed preference is off by default, at Kareem's word; reopening nothing at start stays the default
  behaviour, and startup settings stay Recommended.
- Pots and recovery hearts stay private and off by default. Whether either is shuffled in 0.3.14 is open
  ("not sure if we can have those shuffled for 0.3.14"); each track answers that first.
- Both Bombchu logic rules stay held until Kareem has played more seeds.

## Carried, not in the lineup

- Unplayed from 0.3.13: the Master Sword item screen, saved ownership and Continue; the pedestal after a cold
  quit; five Gold Skulltula logic questions.
- The Linux launcher-folder fix shipped in 0.3.13 is confirmed on sample folders only; the report stays open
  until Play is confirmed on Linux.
- Older held work is unchanged: special shop shelves and the wider dungeon entrance set.

## File ownership and load

- `r31/app-remember` owns the preference storage and the tracker page's remembered choices. `r31/app-ux`
  changes no product file until its proposal is approved, then builds on the app-remember branch.
- Pots and recovery hearts share the pickup writers: an edit to a shared file must be inert with the track's
  own feature off.
- Agents run focused tests only. Builds, the native tier, sweeps and game starts run one at a time under the
  round lock, started by the orchestrator, and never while Kareem's game is open.
