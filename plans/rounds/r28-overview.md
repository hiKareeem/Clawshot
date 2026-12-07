# Round 28 — outcomes and carryovers

**Dates:** 2026-12-06–2026-12-06. **Status:** closed; released **0.3.8** on 6 December.
**Release commit:** `4daf2e3a9c0645858b1890bb39dd6e1f7fe5eff5`, tag `v0.3.8`.

Human play, automated game runs, browser checks and file/test oracles are separate evidence.
Kareem's Longshot 4 checks used a private pre-release build, not the published download.

## Record of the start

The following lineup, decisions, ownership and load rules preserve the starting brief.

**Started:** 2026-12-06, from main after the [round 27](r27-overview.md) close (0.3.7 plus the round record).
**Goal:** Clawshot 0.3.8 with Longshot 4 support, two generator loose ends, and the remaining Great Fairy evidence.

Longshot support at this start is **3.2.0 only**. Headless title boots on a Longshot 4.0.0 build showed that a
0.3.7 seed's files load there from a profile and that the tracker's reader reads saves 4.0 wrote. Play from the
app, a save loaded on a seed, and the tracker following a live profile are **untested** on Longshot 4.

### Lineup

| Track | Branch | What it does for the player | Kareem's play |
|---|---|---|---|
| Longshot 4 | `r28/longshot4` | Play starts a seed on Longshot 4 from the seed's own profile, and the tracker finds that profile's saves. Longshot 3.x and Hookshot stay as in 0.3.7. | About 10 minutes at the end |
| Seed-building fixes | `r28/seed-fixes` | Fewer restarts while making Recommended seeds with the forest closed; the command line refuses settings the app does not offer. | None. A change to placements needs his answer and a comparison gate |
| Great Fairies | `r28/great-fairies` | Automated visits at the five fountains where the 0.3.6 heart fix has not been run. | None now; a hand-play checklist for later |

Held from earlier rounds and not part of this lineup: the pedestal stick and nut rows, the special shop shelves
(`r27/shop-special`), trade items anywhere (`r27/trade-anywhere`) and broader dungeon entrances
(`r27/dungeon-entrances`). Their play rows are staged again on Longshot 4 once Play works there.

### Decisions at the start

- **One Longshot profile per seed** (Kareem), with that seed as its only mod, so each seed keeps its own saves.
- The profile lives inside the seed's own output folder; Clawshot writes nothing into the player's launcher data,
  profiles or saves (orchestrator's call, reversible).
- A launcher folder that holds both a 3.x build and a built 4.x version plays the 4.x one; choosing the 3.x game
  folder itself still plays 3.x (orchestrator's call, reversible).
- A seed already played on 3.x carries its own saves into its Longshot 4 profile once, by copy (orchestrator's
  call, reversible).

### File ownership

| Track | Owns |
|---|---|
| Longshot 4 | `src/clawshot/pack/hookshot.py`, `pack/runtime.py`, `pack/templates/`, `app/play.py`, `app/paths.py`, save-folder discovery in `tracker/seeds.py` and `tracker/saves.py`, the Game and Play parts of `ui/`, their tests, and the Longshot sections of the README and `docs/` |
| Seed-building fixes | `src/clawshot/generate/`, the settings parsing in `src/clawshot/__main__.py`, their tests |
| Great Fairies | No product code; its round file only |

An edit to another track's file is asked for on the round thread first.

### Load rules

- Focused tests outside the lock: at most `-n 2` with one worker, one run per track, after a check that no game
  is running.
- Full gates, sweeps and seed batches: one at a time under the round lock, on the orchestrator's go. Synthetic
  `-n 8` with 4 workers, dump `-n 8` with 3 workers, sweeps 6 workers, decided per stage from a fresh process check.
- Agents never start the game. They write drivers, which the orchestrator runs headless while Kareem's game is
  closed.
- Every behaviour change is "built, not played" until Kareem plays it.
- Commits and merge commits carry the `Assisted-by` trailer.

## Outcomes by track

| Track | Outcome | Played or evaluated scope | Record on main |
|---|---|---|---|
| Longshot 4 | Released in 0.3.8: Launcher 2 detection, seed-local profile Play and profile-aware tracker saves; copies the seed's earlier saves and manual marks/skips once. Direct Longshot 3 and Hookshot plans retain their earlier save route. | **Kareem, Longshot 4.0.0, Windows:** new seed start, save, Continue and the tested chest readings passed on private build `f24ea8ca`. He also met the preparation refusal after a driver update and successfully retried after starting through the launcher. **Release operator, automated 4.0.0:** migration and release-profile boot passed; neither is human migration acceptance. | [Longshot 4](r28-longshot4.md) |
| Seed-building fixes | Released native-creation refusals for unsupported hand-edited shuffle selections and earlier refusal of unknown fast-start entries; app choices are unchanged. Kareem chose to retain the existing fill and ten attempts: no fill-order, restriction or placement change was made. | Automated validation, app-choice contract and integration checks passed; the release operator's generation comparison matched 0.3.7. These are build-stage checks, not Longshot gameplay; no runtime play row was required. | [Seed-building fixes](r28-seed-fixes.md) |
| Great Fairies | Evidence only: all ten selected arms across all six fountains passed. No product, setting, placement, logic or fairy-presentation change shipped. The original-gift explanations and Hyrule Castle's Spin Attack card remain. | **Release operator, automated Clawshot 0.3.7 / Longshot 3.2.0:** award, healing, farewell and control-return checks passed. Crater arrivals used explicitly edited private fixtures, not natural traversal. No fountain has human acceptance or Longshot 4 qualification. | [Great Fairy evidence](r28-great-fairies.md) |

The first Longshot 4 windowed start ended before title with GPU device loss on the old driver. It did not
repeat in four starts on the newer driver; the cause is not established. This is not a claimed Clawshot fix.

## Gate and release

One combined batch gate authorized the release; the short gate then checked the release commit.
Skipped tests are not passes.

| Gate / code | Format and lint | Synthetic | Dump tier | Other checks |
|---|---|---|---|---|
| Batch `f24ea8cacd3b04cf8643cbb1779d38cd7c025e43` | 767 files formatted; lint passed | **7,116 passed, 1,076 skipped** | **1,058 passed, 2 skipped** | Native sample **1 passed**; both comparison arms completed |
| Release `4daf2e3a9c0645858b1890bb39dd6e1f7fe5eff5` | 767 files formatted; lint passed | **7,117 passed, 1,076 skipped** | Batch result retained; not rerun | Presets browser **22/22 passed**; both packaged first starts passed |

The comparison against **0.3.7** covered **800 seeds**: 500 with experimental entrances off and 300 with
them on. Every compared placement and sphere matched, and none was refused. An interrupted sweep stopped
for player access was not a refused seed. The completed stages were retained only on the same batch head.

The two dump skips were the absent ELink2 input and the optional native binary not built; the separate
native sample passed. The release retained that dump result because the later changes were version metadata,
the outgoing release's settings record and player documentation, not new format or game-file behavior.

**0.3.8 carried** Longshot 4 / Launcher 2 Play and tracker support, the native settings refusals, bundled
0.3.7 defaults for settings reuse, and aligned player guidance. It changed neither the existing fill/access
rules nor the fairy files. The release was published on 6 December at `4daf2e3a`; later round records do not
change that tag or its download.

**Automated release boot, Longshot 4.0.0:** the release code inspected the seed and prepared its own profile;
the headless start reached a mounted save, with no crash or fatal error recorded and no change to the
player's files. This is a boot result, not a human gameplay or Continue check of the published download.

## Lessons and process changes

- After a graphics driver update, warm the runtime's shader preparation before a timed headless run.
  Accept an already-valid cache when startup completion and a clean stop are proved; do not force a cache
  rewrite or timestamp change merely to obtain a pass.
- Require page-guard readings that can be repeated reliably. Use a cropped, enlarged text box when needed,
  retain two fresh complete readings before input, and do not substitute a longer timeout for readable text.
- Classify each non-pass before a consecutive-failure stop: distinguish a repeated fault from unrelated
  startup or recognition failures, and retain each case's reason.
- Prepare release jobs in order: played list, docs alignment, notes, then an independent errors-only review.
  Require every accepted finding to be applied before the release build.
- Put played results in the track's round file before release documentation cites them. Keep private-build
  play, release boots, automated visits and pending human checks explicitly separate.
- Treat handing the PC back to the player as the end of a run window. A later headless run needs a new go,
  even if the previous run left no game process.
- Select focused tests from changed modules and their consumers, not only the files edited. Keep in-memory
  stand-ins aligned with the interfaces their callers use.

## Carried to round 29

1. **Great Fairy text and card repair:** all six fountains still explain their original gift when the reward
   is shuffled, and Hyrule Castle shows the Spin Attack card. Kareem moved the repair to the next round.
   Skipping that obsolete explanation/card is the planned direction, **to be confirmed with him** when the
   round starts; it is not an already-approved implementation. Preserve the award, once-only source,
   recovery and native unshuffled path. A hand check on Longshot 4 is needed: no fairy visit has been played
   by hand or run on Longshot 4 ([scope and proposal](r28-great-fairies.md#next-round)).
2. **Longshot 4 human checks:** moving an already-played Longshot 3 seed with its saves and manual
   marks/skips, the return-to-3 refusal, and Linux Play remain unplayed. Migration's settings copy comes
   from the current Longshot profile, not the old seed's settings file; its successful automated run does
   not close these human rows ([played scope](r28-longshot4.md#played-results)).
3. **Preparation message:** reword Play's instruction to “build the game” after a Longshot or graphics
   driver update; in the one case observed, only preparation was needed. Keep the refusal and the
   instructions to start once through the launcher and then retry.
4. **Closed shop shelves:** add a tracker explanation for why a shelf is closed, including the Kokiri shop
   shelves that wait for Mido to let the player past. This is missing guidance, not a changed shuffle or
   reachability rule.
5. **Bundled fairy documentation:** correct the README/docs carried inside the 0.3.8 download that still
   say three fountains lack completed heart-reward visits. The published notes already reflect completed
   automated visits at all six; the download's documentation waits for the next release. Preserve the
   distinction from human play and Longshot 4 checks.
6. **Held implementation branches — unmerged, no implied release:**
   - `r27/shop-special`, implementation `0c99d2a762d2ff940b61e25237a31f8b9351f260`: finish the remaining
     special-shelf purchase and persistence checks before an admission decision.
   - `r27/trade-anywhere`, implementation `8c2836944b0dddecbcdc20e3c99d27acaf183572`: finish natural
     acquisition, selection, exchange and retention acceptance; preserve the native trade timers.
   - `r27/dungeon-entrances`, `f8e45cd70be132b7981075748656369ccff3eba9`: broader entrances remain held;
     the released Forest/Fire option does not admit that expansion. Reports confined to these branches
     are deliberately not linked.
7. **Remaining reward and presentation play from 0.3.7:** pedestal first-stick/first-nut bags and the
   unrelated-reward control; untried floor/boss reward combinations and reloads; custom gifts, story
   handoffs and remaining wrong-age/item-bar cases. Keep development examples bounded to their actual
   source, age and persistence checks, rather than treating item families as fully played.
8. **Tracker and app acceptance:** chest-Bracelet adjustment, native silver-puzzle guidance, other bean
   plots and supply combinations; human preset/settings-reuse workflows; nondefault OBS layouts,
   port/reset cases; live update actions and Linux/macOS UI behavior. The earlier Darunia, Zora's River
   bean and default OBS results do not close those groups.
9. **Other carried route and reading limits:** Crater Tunic descent and bean exits; adult Fairy-only song
   responses and warp escapes; entrance restart/death/clear travel; Fortress arrival/key continuations;
   remaining Poe/trial counts; site-specific dungeon tool/range alternatives; hint branches, later owl
   skips and languages. Retain the outstanding play limits and conservative rules rather than loosening
   them without evidence.
10. **Gerudo Valley waterfall report:** the shuffled item found missing once after loading a save made beside it
    remains unreproduced by the maintainers. No repair or generally reliable workaround is established.
11. **Open issue #17:** remains outside 0.3.8's completed work and is carried forward.
