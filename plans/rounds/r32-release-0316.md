# Release documentation for 0.3.16

**WRITTEN, NOT RUN:** this documentation head has not run pytest, a build,
a browser, a seed, a sweep, a boot or the game. Only the two authorized
Ruff checks are part of this handoff. No site file, product code, test,
version or changelog is changed.

Base: `fa7ba6d08821a5870d635831854c3d7d42ddde13`. The existing batch's guide
edits are retained unless contradicted by the supplied played verdicts.
No new player-guide sections are introduced.

## Changes and existing homes

| Topic | Documentation action and source |
|---|---|
| Prelude from town | Remove the README's new-seed known-issue bullet; explain the fixed town-side start in its existing Door discussion and in the settings/logic Market paragraphs. Sources: [bridge record](r31-prelude-bridge.md) plus the maintainer-supplied played verdict below. |
| Old seed folders | Keep one-clause old-behaviour qualification and the Field-side escape/outside-save advice. Updating the app is not described as rewriting an old mod folder. |
| Fire Temple cells | Add fixed behaviour in the existing README status and settings chest discussion; replace the pending qualification in the existing [cell guide](../../docs/fire-temple-cells.md). Preserve cage access, native pre-clear talk and old-folder advice. Source: [Fire cells](r32-fire-cells.md) and supplied verdict. |
| Longshot 4.2 | Leave the untried statement unchanged. It is in site Help, not the README or these guides; site is outside this branch's scope. No 4.2 compatibility claim is added. |
| Castle clocks | Keep the already-correct logic paragraph: the three adult castle crossings do not wait for night; Golden Gauntlets and Rainbow Bridge requirements remain. Its evidence is file reading, not a daytime playthrough. Source: [castle clocks](r32-castle-clocks.md). |
| Day/night doors | Keep the existing logic descriptions: a child needs the route to wake Talon before the ranch house counts; Talon's Cucco game still needs day, the first Kakariko backyard glide works at night, the roof route stays by day, the Potion Shop front is adult/day only, and both ordinary Market alley houses are open at either hour. Source: [doors](r32-day-night-doors.md). |
| Night tokens | Keep the existing child clock requirement for the Valley bridge and Colossus cliff tokens, including relaxed-hours presets; adult Longshot access remains separate. Source: [night guards](r32-night-guards.md). |
| Retired non-checks | Keep the existing settings examples and add the explicit visible boundary: exclusion suggestions are filtered, not tracker checks, placed rewards or supply routes. Older valid selections remain under Other. No claim of 57 removed locations. Source: [non-checks](r32-retire-non-checks.md). |
| Tracker After line | Keep the current tracker story-step text unchanged: selected-age dependency, reachable unfinished lesson, no invented requirement when the saved fact is unreadable. It already describes the shipped line. Source: [After line](r32-tracker-after-steps.md). |
| Child trade and the skip | Keep the current settings wording unchanged: the Zelda/Impa switch is unavailable, both requested choices survive import and turning child trade off restores the skip. Source: [trade UI](r32-courtyard-trade-ui.md). |
| Preset report | Add only the missing explanation under Saved presets: an exposed switch is not repeated as an Advanced detail, unchanged current-preset choices are not reported, and an unavailable-setting note can still appear. Sources: the trade UI record's Report heading section and [carry-over writer](../../src/clawshot/app/carryover.py), especially its switch/detail filtering. |
| Compatibility | Replace the old blanket placements-changed statement and historical figures; qualify generic old-settings reuse. The adjustable figures are on README line 130, with the requested marker. |

No new tester/contributor name or play date is added to player prose.
Technical and historical source records retain their own original context.

## Supplied played verdicts and limits

The Prelude verdict is **ship with note**, from four visits on Longshot
4.1.0. Fresh and previously blocked town arrivals started the escape and
left Link outside; an ordinary Field approach and a Prelude-only return
also worked. The note is retained: take the moat item and finish the
lesson before saving. Reloading the older town-side save replays the
escape, not a demonstrated replay from saved completion. A brief bridge
flash was reported on the previously blocked start. Exact trigger-edge
onset and the native Save UI were not established. No new game or save
inspection was performed for these docs.

The Fire-cell verdict is **ship** for new seeds. Two post-completion cell
shapes and a pre-completion rescue were observed on Longshot 4.1.0, with
open chests/rewards retained after reload. Before completion, talking to
the freed Goron remained necessary. These controlled starts do not prove
all nine physical routes or an entire boss-to-warp transition; the cell
guide keeps that boundary. Older folders still need each Goron spoken to
before Volvagia.

The older pending statements in the development records are not used to
hold these two fixes after the supplied verdicts. Their implementation
scope and native evidence remain sources, not a substitute for the visits.

## Public spoiler and play-note inspection

The public outputs do expose search grouping:

- [Spoiler serialization](../../src/clawshot/generate/__init__.py),
  `spoiler`, lines 258–261 and 354–362, writes a public `spheres` array
  after filtering to progression items and dropping empty groups.
- The same file's `play_note`, lines 385 and 628–648, maps the full search
  groups to the visible **Sphere** column of **All shuffled rewards** and
  sorts those rows by that group. Its text already says this is not a
  mandatory play order.

The README therefore says groups/numbers can differ even if placements
match. It does not claim every displayed row changes, that private pots
become public shuffled checks, or that group numbers dictate a route.
No spoiler or seed file was opened and no generator was executed.

## Adjustable comparison figures

The supplied figures come from the product-equivalent `36f0237a` attempt;
the maintainer will confirm them on the named base. They are not runs by
this documentation branch:

| Stored recipe | Changed item placements |
|---|---:|
| Defaults | 0 of 50 |
| Recommended | 0 of 50 |
| Broad | 5 of 200 |
| QoL | 2 of 200 |
| Broad, paired entrances | 5 of 200 |
| Defaults/Recommended, paired entrances | 0; no denominator invented |

No location enters or leaves logic. Internal search order differs in the
supplied comparisons, but public filtered output is described only as
capable of differing. The player paragraph calls Broad “broader shuffle
choices” and QoL “quality-of-life choices”; these are stored comparison
recipes, not new app preset buttons. No refusal total was supplied or
invented.

The single figures line is **README.md:130**, marked `SEEDS-0316` in an
HTML comment on that physical line. No additional 0.3.16 label is spread
through the player guides.

## Verification boundary

Authorized repository checks:

```sh
ruff format --check
ruff check
```

Requested post-commit scope proof:

```sh
git diff --name-only fa7ba6d0 HEAD
```

Only README, the settings/logic/cell guides and this record should differ.
The unchanged tracker text is intentionally not copied or reworded. Site
Help, including its Longshot 4.2 line, remains untouched for a separate
post-release update. The maintainer owns all further gates and sweep
confirmation. Nothing is merged, pushed or published by this branch.
