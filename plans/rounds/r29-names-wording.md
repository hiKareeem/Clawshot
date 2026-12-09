# Round 29 — tracker names and supply directions

## Scope and decisions

Unshipped; targets the 0.3.10 batch. The same-seed comparisons below retain the approved pre-release baseline.

Presentation only: no change to locations' stable identities, supply rules, inventory credit, searches, markers,
placements or settings. Built, not played. The maintainer brief requests the river Skulltula correction and
plain-language supply details after Kareem's 8 December report.

**Name accepted by Kareem on 9 December 2026 in the app review below:** `ZR GS Ladder` →
`Zora River: Waterfall Ivy Skulltula`. The actor remains `8695975724114049706`.
The baseline had no Skulltula entries in [the display catalog](../../src/clawshot/data/location_names.toml),
not the existing label/where entry assumed by the brief. Its ivy evidence is in
[the river remake note](../../src/clawshot/data/world/remake/child_zora_river.toml).
Only this one token receives a catalog entry; the other 99 still display their inherited ids.

New seeds alone receive the name in their tracker, spoiler, play note and location-bearing hints.
The maintainer explicitly declined a tracker loader change: older seeds retain their generated names, so
their tracker rows agree with their spoiler and in-game hints. Existing seed files and manual marks are not
rewritten. Marks key off the stable check id, never its display label. Hints are English in every language
archive; there are no per-language location-name forms to migrate.

Next-round naming item (list only): `ZR GS Tree`. The same river note explicitly places it in the bean seller's
soft soil, not a tree. No correction made. There are no other Skulltula label/where pairs in the baseline
catalog to review; no wider naming audit claimed.

## Kareem's app review — 9 December 2026

Kareem reviewed `screenshots/1280-blue-fire-bottle.png`: the Checks tab, Ice Cavern Map Chest, and its
**Needs supplies** block. He also reviewed the name `Zora River: Waterfall Ivy Skulltula`.
Asked whether the block reads clearly and whether the name is right, his answer was, verbatim:
**"2. Looks good."** Both the block's wording and the name are accepted from this app look.

This was a picture review, not a game row. Kareem did not generate a Token seed; it does not establish
in-game behavior or a check of the renamed row in a newly generated seed.


## Supply detail wording

The source annotation names a resource the search derives, a reachable region and ages, and its rule. It does
not mean the saved bottle contains Blue Fire. The existing supply diamond is unchanged. Source-name data lives
beside the UI renderer; coverage requires an entry for every printable resource-event region and shop.
Rule expressions and internal event/region identifiers are no longer instructions on screen.

A bottle containing Ruto's Letter is not usable for supplies until the letter is delivered. Other owned
bottles count as available, with an instruction to empty one if needed; unread slots remain unknown.
Letter-delivery advice is omitted when another usable bottle is already owned. Literally zero bottles and
no way to free one leaves Blue Fire checks out of logic; wording must not turn that into a supply-only route.

The tracker has no player-position/distance model. It lists the existing reachable supplies in player words,
including the Ice Cavern's map room, without inventing a nearest-source ranking.

These three panel states use real source identities/rules with synthetic holdings; they disclose no played seed.
The baseline and changed renderer were both executed against the same snapshots. The unchanged final caveat
still says the supplies are assumed obtainable, not saved stock, and that other sufficient routes may exist.

| Case | Before (rendered text) | After (rendered text) |
|---|---|---|
| Blue Fire, usable bottle owned | `Deliver Letter: Deliver Rutos Letter Region, as child` / `Blue Fire: Ice Cavern Map Room, as adult (has bottle)` | `Need Blue Fire carried in a bottle. Bottle available: yes (empty it first if needed).` / `Supply: collect in the Ice Cavern's map room, as adult.` |
| Blue Fire, only Ruto's Letter bottle | `Deliver Letter: Deliver Rutos Letter Region, as child` / `Blue Fire: Ice Cavern Map Room, as adult (has bottle)` | `Deliver Ruto's Letter to King Zora to free its bottle (Zora's Domain, as child).` / `Need Blue Fire carried in a bottle. Bottle available: no.` / `Supply: collect in the Ice Cavern's map room, as adult.` |
| Bugs, usable bottle owned | `Deliver Letter: Deliver Rutos Letter Region, as child` / `Bugs: Zora River, as child ((is child or here(can plant bean) or Hover Boots or logic zora river lower) and can cut shrubs and has bottle)` | `Need Bugs carried in a bottle. Bottle available: yes (empty it first if needed).` / `Supply: collect in Zora's River, as child.` |

## Verification

The authorized four serial builds completed in 243 seconds, with one generator worker, BelowNormal,
windowless, and fresh process checks before each build. The owned atomic lock was released afterwards;
no game started.

| Same-seed comparison against the baseline | Result |
|---|---|
| Token on | 149 files per tree. Placements, settings, settings string, spheres and patch plan byte-equal. Only the spoiler's one location-description row and one play-note row changed. No hint text or message archive differed in this pair. |
| Token off | All 130 files byte-identical across the complete output trees. |

Initial focused checks ran outside the build window, guarded by lock absence and a fresh player-game query:
136 passed in 24.49 seconds; scoped Ruff format/lint and Node syntax passed.
After correcting the final screenshot fixture to a child-only Gold Skulltula, the authorized final window
passed all 17 affected cases in 12.46 seconds, repeated scoped Ruff checks and recaptured all six headless
screenshots. That window held its own atomic lock, checked game count zero, and released the lock afterwards.
Final Blue Fire and Bugs captures were inspected; the narrow layout was also inspected. No game was started.

Focused command (dump variables unset, `CLAWSHOT_WORKERS=1`, BelowNormal, windowless):

```sh
uv run --with pytest-xdist --with playwright pytest -n 2 -m "not dump" \
  tests/test_names.py tests/test_names_presentation.py tests/test_tracker_name_wording.py \
  tests/test_tracker_supply_words.py tests/test_tracker_supply_browser.py tests/test_tracker_logic_ui.py \
  tests/test_tracker_sources.py tests/test_tracker_tokens.py tests/test_generate.py::test_same_seed_same_bytes
```

Final command: `uv run --with pytest-xdist --with playwright pytest -n 2
tests/test_tracker_supply_words.py tests/test_tracker_supply_browser.py`.
Syntax: `node --check src/clawshot/ui/static/tracker.js`. Ruff format/check covered the eight Python files
in the focused command (excluding the unchanged generator test); final Ruff repeated the two changed fixtures.
Twenty new cases cover the label's consumers, saved names/marks, source-name completeness, bottle states,
purchases, marker preservation and six headless panel captures. Existing presentation assertions were updated.
Full suite, sweep and dump-tier pytest were not run on this track.
No new resource-manifest entry, runtime code, public option, or game driver.

Private capture paths, relative to the verification-artifact folder (not committed):
`screenshots/1280-blue-fire-bottle.png`, `screenshots/1280-blue-fire-letter-only.png`,
`screenshots/1280-bugs-bottle.png`, and their `620-` counterparts. Headless Chromium renders at both widths;
the narrow layout puts the detail panel below the list. No visible browser or game was opened.

The app wording and name are accepted above. The renamed row in a newly generated Token seed and in-game
behavior remain unplayed; no full release gate or human game row is certified here.
