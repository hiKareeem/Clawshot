# Zora's River entrance rocks — 21 December 2026

**Release note:** Visiting Zora's Domain no longer puts the child's route through the Field-side rocks in logic. The 0.3.17 app won't show corrected in-logic marks for a 0.3.16 seed: in-logic requires matching versions. Ordinary item tracking still works.

## What the comparison tested

A community tester reported that the tracker counted child River and Domain checks without a way to break the entrance rocks. Kareem confirmed the rocks remained and reported the invisible wall extends into the water, with no ordinary way around. The report does not establish the wall state after visiting the Domain.

Kareem reported that the tester got over the rocks with Jump Slash Cancel; that glitch is outside logic.

The [November adult comparison](r14-steps.md#confirmed-mismatch-field-side-zora-river-entry) was contaminated for the rocks: the source had both broken, and the maintainer found both actor records set in all five staged and played saves. The forced false rock-clear Bool was a separate control. Ready versus Step03 isolated seven air walls with no rocks present. [Round 22](r22-logic.md#zoras-river-downstream) extended that incomplete condition downstream; it was not another paired test.

## Rule and limits

Both [Field-side exits](../../src/clawshot/data/world/remake/child_zora_river.toml) use `here(can_blast_or_smash)`. The [native evidence](../03-game-data.md#48-round-14-quest-step-readwrite-audit-cs14e-issue-25) distinguishes wall creation from rock destruction. Matching rock Hashes, no age-specific Presence and inherited NoRespawn support sharing a local break across ages; the Hammer case now also has the play result below. An adult who reaches the rocks with the Hammer or usable explosives can clear them for a later child. A child cannot wield a Hammer, and a tool on an unreachable adult does not count. The Lost Woods dive and the waterfall and Domain routes are unchanged.

The two exits were the only readers of the Domain-arrival event. Remove it and its unmapped tracker entry, not the game's quest step. The [tracker](../../src/clawshot/tracker/logic.py) rebuilds a compatible spoiler from installed rules and saved settings. It declines a different generator version before rebuilding; this fix does not change that policy. New fills can differ. No writer, game file, setting or version change.

## Verification

On the 0.3.16 base, Ruff formatting and lint passed for the changed test. **92 passed** with two workers in `test_story_steps_river.py`, `test_tracker_logic.py`, `test_tracker_logic_data.py`, `test_tracker_beans.py` and `test_world_remake_adult_domain.py`. No frozen output fixture changed in these checks.

The tracker rebuilt a synthetic same-version spoiler with free time travel. An adult with Iron Boots, an ocarina and Lullaby reached the Domain; the child reached the front but not the river, bean seller or Domain. Adding the Hammer made the seller and child Domain reachable. Separate searches exercised both directions, usable bombs versus a bag without strength, the child-only Hammer rejection, the Lost Woods dive and returning from the Domain. The version-mismatch tests retained item tracking without in-logic marks.

That initial rule qualification did not include a full suite, dump tier, seed build, game launch or new play. The comparison is about reachability, not a certification of any particular seed's fill; the later physical check is recorded separately below.

## Played results, 23 December 2026

A community tester played one adult-to-child rock check on Windows, Longshot 4.3.1, game 1.1.1, from
a prepared, edited save. The physical check used the **unmodified game**. The corrected rule is in the
release candidate `d378f6814aa73bbea97bddd6c111665deaf3acfa`, not a change to the game's rocks.

The tester's words were **“all good for this one”**. Reading the saved progress recorded both entrance
rocks broken as an adult, with both destruction records retained through the Market and Hyrule Field
and into the River as a child. The last child save stood past the rocks. The tester did not state how
many rocks were visible on the child visit; the saved records and crossed position are separate evidence
from that short report.

This supports the shared-age break used by the rule for an adult who can reach and break these rocks.
It does not show that visiting the Domain breaks them, or that a child can use the Hammer. This visit
used the Hammer, not every explosive or route, and was not a whole-seed playthrough.
