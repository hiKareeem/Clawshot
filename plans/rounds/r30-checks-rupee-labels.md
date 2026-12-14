# Checks — readable placed rupees

Kareem asked to remove actor IDs from check labels, then from hints. The maintainer approved two changes on `1a30b6f2` (0.3.12): first Checks (`e791fa74f3`), then in-game clues and their exact quotations. Existing seeds get the Checks labels without regeneration. Only newly written messages get the new wording. No location rename, option or migration.

## Surfaces

- 42 of the 109 ordinary placed rupees have a trailing decimal Hash in parentheses in both the world key and the readable [catalogue name](../../src/clawshot/data/location_names.toml). The other 67 already have descriptive names. Directions contain no such IDs.
- The [tracker loader](../../src/clawshot/tracker/seeds.py) takes the spoiler name, falling back to the key, and independently resolves saved pickup hashes. The [app controller](../../src/clawshot/ui/tracker.py) now uses [one ordered table](../../src/clawshot/data/rupee_labels.toml) on its private snapshot copy. It replaces the JS-only table of the first commit. Rows still omit the area prefix; the panel and accessible name retain it. Tooltips contain state and help, not IDs. Selection, marks and skips use the unmodified string ID.
- The inventory does not list individual locations. OBS shows area counts only. Settings exclusions, spoiler `locations` names and IDs, placements, spheres and the play-note location table keep their original values.
- The [stone renderer](../../src/clawshot/generate/hints.py) uses the same table for direct location wording (`random`, `always`, `sometimes`). Selection is unchanged. Item/area hints do not print the location. The spoiler records **both** `hints[].text` and `hints[].location`. At the maintainer's request the text matches the stone; the key stays unchanged. The play-note quotes that text in **Says**, not **Points at**.
- Sheik's arrival and repeat tool clues are the only other direct location-name writer. They use the same labels if given such a placement; this is synthetic coverage, not a change to the rupee palette. Dampé's diary and the altar give regions; reward previews give items.

## Fixed numbering

The two singletons (Fountain north and west ledges) lose the suffix without gaining a number. Eleven matching groups get one-based numbers in the following order, approved by the maintainer:

- River bend and channels, Fountain slopes and paired ledge: west to east (increasing X).
- River Top Pool and Domain grotto: north to south (increasing Z).
- Fountain lakebed ring: clockwise from north around the eight placements' centre.

Read-only comparison of the six relevant e0f3ccfa placement files listed in [rupee copies](../../src/clawshot/data/rupee_copies.toml) gave the same order for every shared group across child, adult and Alternative copies. Only names and ordered source IDs are in the table. Numbering uses the full groups, never the filtered subset. Only the affected rupee slots are reordered before the existing stable priority sort. [Player directions](../../docs/tracker.md#checks).

## Final evidence: Checks and clues

- Scoped Ruff format and lint (eight Python files) and `node --check` passed. Focused synthetic pytest, `-n 1 -m "not dump"`: **192 passed**. Includes six further cases for direct and region-only clues, Sheik, and all numeric catalogue suffixes even without Node. The real app controller rendered the same headless Edge screenshot byte for byte as the first commit.
- Separate single-worker comparison against archived `1a30b6f2`: **1 passed**. Same hand-built synthetic rupee placement in both arms. A region-only item hint pointing at that spot left **18 of 18** byte streams identical: the spoiler, play-note and 16 compressed language archives. Aggregate SHA-256 `8c51391e143e331c6da4a203727699890ee53248503311610f6b75386b89dd9f` (sorted path, NUL, binary file digest). The private harness imported a fixture outside the project pytest configuration, yielding one unregistered `dump` marker warning; no dump test ran.
- With a direct random clue, only the selected Gossip Stone message changed in each language. Restoring that one message, repacking and recompressing reproduced all 16 original archives exactly. Replacing just the one quoted sentence in each old text output reproduced the new spoiler and play-note bytes.
- D26 uses English in all 16 archives, so there is no longer translation. All **672** synthetic location/locale combinations fit one page under the stone's 60-character, two-row limit, using the longest item alias as a stress string, not an assertion of item eligibility. Longest: Fountain lakebed south-east slope, 60 + 33 visible characters. This checks wrapping, not font pixels or gameplay. No full suite, dump tier, build, actual seed, game or lock. Optional hand check on a new seed with a named rupee clue: read that stone, compare its number with Checks and the spoiler quote, and confirm no clipping (2 minutes once at the stone).

## First commit evidence: Checks only

- Scoped Ruff format and lint on both test files and `node --check` on the renderer passed. Focused synthetic pytest, one worker, dump variables unset: **105 passed** (tracker logic UI, options, marks, source-hash completion, name wording and the new browser case). Three new Node cases and one new browser case. The coverage test runs every catalogue label ending in `(digits)` through the shipped JS, independent of type or area, and checks clean unique labels and original keys. No separate test-side label list. Other cases cover partial groups, reversed input, filtering, priority, mark/skip IDs, rewards and legitimate parentheses.
- Headless Edge on the actual Checks tab with synthetic rows: visually inspected the no-save list and selected grotto row; checked the panel, accessible name and tooltip for the screenshot examples and Top Pool. Private capture: `r30-checks-rupee-labels/rupee-checks.png`.
- Pre-edit and candidate SHA-256 inventories of all 335 source/data files differed only at `ui/static/tracker.js`. The other 334, including generation, patching, world, catalogue, tracker and save code, were byte-identical. A separate one-worker synthetic comparison against archived `1a30b6f2` passed: a location hint naming the Middle South Channel check produced **identical bytes** for `spoiler.json` (2,858), `play-note.md` (4,028) and compressed USen and EUde hint archives (511 each). The hint still contained the original ID. This used an in-memory test fixture, not a generated seed.
- No full suite, dump tests, native seed generation or output-folder comparison, build, lock, launcher or gameplay. No hand row required.
