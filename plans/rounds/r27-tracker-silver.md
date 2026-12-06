# Round 27: reachable silver-rupee puzzles

## Scope and approval

Child branch `r27/tracker-silver`, from `22f6f3fc7ed17908c6dfdb090412668e54574bed`.
The parent tracker branch is unchanged. Target: the release after 0.3.6; no version bump here.

Claude approved cs27b's plan on 2026-12-05, following Kareem's Ice Cavern report: project a complete
reachable vanilla silver-rupee group into the tracker's in-logic search, to a fixed point. Saved clears
and unreadable flags retain their existing meanings. If silver sources are shuffled, project none.
The explicit additional condition is that projection must never mark a puzzle solved or alter which
checks read collected.

No generation, fill, world-rule, patch, resource-list or seed-output change. No player seed or save,
including any older private copy, is an input to this work. All fixtures are invented from code and
public repository definitions. No game or browser is launched by this track during the release gate.

## Saved state and search state are different

| Saved puzzle flag | Raw logic inventory / collection evidence | Reachability search |
|---|---|---|
| True | Five, as before; actual saved completion | Uses the saved five without collecting them twice |
| False | No saved count and no completion | May count five only when all five fixed vanilla sources are reachable |
| Missing | Unknown, no saved count | No projection for that group; existing unknown-item warning remains |

Only the search receives projected counts. The saved inventory, source flags, collected/basis fields,
marks, skips and vanilla-row scope are not rewritten. The search's internal virtual collection memo
is not a save receipt and is never used to decide whether a displayed check is collected.

## Complete-group fixed point

[The tracker-local factory](../../src/clawshot/tracker/silver.py) indexes mapped, live `SilverRupee`
locations whose vanilla item is the mapped group. A group is eligible only with its full mapped
source count, a readable unfinished flag and no existing saved count. It first proves every source
reachable, then feeds only those vanilla silver sources to the existing generator `Search` sphere
collector. No chest, shuffled reward, song, ordinary rupee or other vanilla item is collected.

Collecting an earlier complete group can open a later puzzle, so discovery repeats until no further
complete group is reachable. A blocked fifth rupee does not grant four or five, and two mutually
blocked groups cannot bootstrap each other. The generator collector retains its native age and
return-gate accounting. The original world and the save remain untouched.

The same factory builds the normal, supplies, held-stock, held-Bracelet and saved-story
counterfactual searches. This prevents explanations from accidentally treating a reachable puzzle
as a missing resource, or retaining a puzzle clear after removing the gear that could solve it.

[Generator shuffle eligibility](../../src/clawshot/generate/fill.py) determines whether any silver
source moves. Current public shuffle choices do not include silver rupees, and ordinary rupee shuffle
is not silver shuffle. A lower-level recipe selecting silver sources disables all silver projection
for that seed; an explanatory note says only saved clears count. No new setting is added.

## Player wording

A reachable check still reads **In logic**. Where its route needs projected puzzles, the selected-age
side panel adds **After**, for example:

> the silver rupees in the Ice Cavern's scythe room and the silver rupees in the Ice Cavern's push-block room.
> Reachable puzzles, not recorded as solved.

[Puzzle phrases](../../src/clawshot/data/tracker_logic.toml) live beside the sixteen audited flags.
One sufficient set is explained, rather than every alternate route. Already-saved groups do not
appear in this note. Completing the first puzzle removes its phrase; completing both removes the
row. There is no new icon, diamond, setting or collection marker. Existing supplies explanations
remain separate. [Player guide](../../docs/tracker.md).

## Synthetic coverage and browser acceptance

The positive Ice Cavern fixture starts at the entrance and owns a sword, bottle, ocarina and songs.
Song of Time is explicitly included for the native ledge chest; it is not inferred from Zelda's
Lullaby or from any player's inventory. The eight fixture checks are the four native chests, Sheik
and three tokens. Hookshot/Boomerang remain absent, so token requirements are not bypassed.

Required coverage: explicit check sets before any saved clear, after the scythe clear and after both;
another dungeon; an unreachable fifth source; unchanged saved-clear and unknown-flag paths;
shuffled-source opt-out; unchanged collection status; and source/stock counterfactuals. Renderer
coverage reads the selected-age phrase and verifies no collected or marker change.

The frozen browser replay needs an additional **synthetic silver-puzzle step**, approximately two
minutes. Its inputs are generated toy saves/metadata only, not copies of player folders. It must read
actual HTTP/renderer output for the three saved-clear stages and capture the After row disappearing
without any check turning collected. The orchestrator runs it after an explicit release of the gate.

No execution checks are run while the 0.3.6 release gate holds the lock. Focused and whole-synthetic
results are recorded only after that release, with two pytest workers, one generator worker,
BelowNormal priority, no window and a fresh player-game check. No dump-tier run or standalone seed
build is needed for these tracker-only changes.

## Browser fixture boundary

The additional replay step supplies invented metadata and three newly encoded toy saves through a fixture-source
adapter. It then uses the production complete-save reader, polling session, state builder, logic search,
controller, HTTP server and shipped page. The native-rule world starts at the Ice Cavern entrance; the fixture
explicitly holds the Song of Time for the ledge chest and no Hookshot or Boomerang.

The adapter is not a test of loading normal seed metadata or a game-written save. It does not replace HTTP
responses, inject UI state or change the page with scripts. Automatic library discovery, preferences, marks and
browser data are isolated; it reads no player input. Its command pins the tested commit, refuses changed source,
records actual rendered details and screenshots, and closes its own browser/server.

This step is maintainer-run, approximately two minutes (maximum four including cleanup). Existing held-copy,
adult-only/absent and pedestal replay rows remain required; no native gameplay proof is claimed here.

## Verification

All code edits preceded these green checks. Both pytest commands used two xdist workers,
`CLAWSHOT_WORKERS=1`, BelowNormal priority, no window and unset dump variables. Each began with a successful
fresh player-process query reporting zero games. The whole-tier run followed explicit approval after the
0.3.6 release lock was released; no lock, dump run, standalone seed build, browser or game was used.

| Check | Result |
|---|---|
| Focused: every `test_tracker*.py` and `test_r22_tracker*.py` file, 19 files | 450 passed, 1 skipped |
| Whole synthetic: `uv run --with pytest-xdist pytest -n 2 -q` | 6509 passed, 1049 skipped, 6 warnings |
| Ruff format/check on the five changed Python files | Passed |
| Browser packet Python and PowerShell syntax, without executing the packet | Passed |

The six warnings are pytest's existing non-Collection-parametrization deprecations in the door tests, not
silver-puzzle failures. Full pytest output is retained outside the repository. The legacy cache test still
requires one search for unchanged inventory and a second after an item changes; its spy now observes the
constructor in the silver collector.

**Browser evidence on `65c5fe24`, reported by Claude:** frozen rows passed 6/6 with source immutability;
the synthetic silver step passed and its PNG was viewed. These are browser readings, not native gameplay.

## Follow-up: one explanation route, lazy story searches

Claude requested the read-only review follow-up on child branch `r27/tracker-silver-2`, from
`65c5fe249d7c5fb91a48292e0e1d4c16c3aa2d07`. The gated `r27/tracker-silver` branch is unchanged.
This follow-up changes neither authoritative reachability nor collected state nor the After wording.

Supplies and projected puzzles are now minimised against one shared counterfactual route. Sources are tried
first, then puzzles: an alternative drop-or-puzzle route retains the puzzle explanation, while a route needing
both retains both. The two fields remain separate for display but explain the same sufficient route.
Tests use five invented rupees, a reachable sword-based stick drop and unread stick stock; they assert
literal explanations for OR and AND checks and unchanged raw inventory/collection state.

Story-gate counterfactuals are not built unless an area has an unfinished check and a zero total for an age.
An unchanged poll reuses any searches already needed; an inventory change invalidates that cache as before.
The two-story-event synthetic fixture pins the cumulative constructor counts below.

| Fixture | Before: first / same poll / changed inventory | After: first / same poll / changed inventory |
|---|---|---|
| Open reachable check | 3 / 3 / 6 | 1 / 1 / 2 |
| All listed checks finished | 3 / 3 / 6 | 1 / 1 / 2 |
| Open check behind a saved story gate | 3 / 3 / 6 | 3 / 3 / 6 |
| Open check closed only for the child age | 3 / 3 / 6 | 3 / 3 / 6 |

**Measured after release:** one single-process probe ran the actual parent logic module from Git alongside
this follow-up, with unchanged dependencies and the same invented two-gate fixture. Both sets of constructor
counts match the table. The documented `--settings` / `--print-settings` path accepted the crafted
`SilverRupee` recipe with exit status 0; no seed was built.

### Who can supply a silver-shuffle recipe?

[The app choices](../../src/clawshot/app/settings.toml) and
[the explicit CLI `--shuffle` choices](../../src/clawshot/__main__.py) omit `SilverRupee`.
The app's schema rejects unsupported selections. However, the documented `--settings` option decodes a
hand-crafted CS1 recipe using the generic `Settings.from_string`; absent exclusion-list validation, the CLI
does not apply the app's choice whitelist before `--print-settings`. Therefore the warning cannot accurately
be called unreachable for every documented CLI input. It remains a custom-recipe guard, not a supported
silver-shuffle play option. The note intentionally still describes the recipe when every clear is saved.
No generator validation, public option, warning text or policy is changed here.

Browser checks on `2f44904a` passed for all six tracker cases without changing the input data.
The silver-rupee checks passed with neither puzzle, one puzzle and both puzzles cleared. These were browser checks, not in-game tests.

### Follow-up verification after release

All code edits preceded these green checks. Each execution probe/test stage began with a fresh successful
zero-game process query and used BelowNormal priority, no window, one generator worker and unset dump variables.
Pytest used two xdist workers. No dump-tier run, standalone seed write, browser, game or merge was performed.

| Check | Result |
|---|---|
| Focused tracker and round-22 tracker files, 19 files | 456 passed, 1 skipped |
| Whole synthetic tier | 6515 passed, 1049 skipped, 6 existing pytest deprecation warnings |
| Ruff format/check on the three changed Python files | Passed |
| Actual-parent/current constructor-count probe and crafted CLI recipe acceptance | Passed |

The six new synthetic cases cover alternative and joint explanations plus reachable, finished, blocked and
one-age-blocked story-gate caching. The already-played report assertions remain intact. Full execution output
is retained outside the repository. The After wording and authoritative reachability/collection policy are unchanged.
