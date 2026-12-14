# Bowling prize announcements

## Scope

Based on main `1a30b6f28d47d2cf33ebda06e4227f2cdc47f91a`.
The maintainer approved a separate correction to Bowling's shuffled prize
announcements and preview routing. The reviewed story-gates branch remains
separate; this does not alter its bag requirement or Richard behavior.

The released gift patch moved the bag and heart rewards to the first and
second wins but left the native three-stage preview routing. Its marked
bag names also left the native capacity sentence around an unrelated item.
The main control and story-gates candidate had identical prize messages;
this is not an admission-patch regression.

## Required behavior

- Shuffled bag-prize announcements use neutral, localized prize-only text
  with the placed item's localized name. An unchanged native assignment
  retains its native text. Other NPC lines keep their existing behavior.
- Initial, counter-return and post-win offers select the same first or
  second assignment as the payout, using the existing clear flags.
  Both checks collected means the native repeat filler.
- No new flags, completion writes, fee, loan, loss or reward-order change.
  Without Gift or NPC shuffling, keep main's existing payout normalization
  byte-identical and leave its previews alone. Unchanged placements do not
  request any marked message replacement.
- The mark converter retains a line's authored prize template when its
  independently read marks are regenerated.

## Verification

After the final code edit, the focused single-worker run passed
**363 tests**, with **9 native cases skipped**, across 25 preview,
message, mark-converter and direct gift-writer caller files.
All dump variables were unset, `CLAWSHOT_WORKERS=1`, BelowNormal priority
and windowless execution. Scoped Ruff lint and format checks passed on
all nine changed Python files.

Coverage includes all three offer phases, both bag-ownership states,
after the first clear, after both clears with either third-marker value,
actual failed-round actions, distinct first/second/filler payouts, all
16 message locales, native-item text preservation and Gifts-off serialized
flow/archive byte identity. The authored preview/text regressions against
the unchanged main snapshot produced **22 failures and 2 passes** before
the correction; those cases pass on this branch.

The two marked bag lines use an optional validated prize template. Their
native fingerprints remain required; the converter preserves the authored
template. Preview edits retain each phase's original continuations.
Native exact-delta assertions were updated but were **not run**.

No native run, packet build, staging or game has been performed for this
correction. Native rendering, any separately managed visual prize prop
and the two-win hand row remain unproven.

## Partial-shuffle compatibility

The setup intentionally passes movable gifts through legacy normalization
even when only another pool is shuffled. Preview changes must not infer
Gift/NPC shuffling from the presence of those changes.

Setup now forwards the explicit Gift/NPC selection through the gift step
and writer factories. With it disabled, only the legacy payout
normalization runs; no preview-only node is read or changed. The existing
marked-text filter still requires a moved prize assignment.

The synthetic ROMFS regression uses a CS1 round trip for Chest+Song,
Chest+Gift and Chest+NPC. It compares the complete written Bowling tree
and serialized bytes with an independent expected legacy delta, adding
only the ten preview edits for Gift/NPC. It also runs first, second and
filler payouts and verifies native assignments request no message edits.
The same serialized legacy expectation passes on unchanged main
`1a30b6f2` (**1 test**), as well as on this correction.

## Later hand row — three minutes

Use a reviewed packet with distinct first and second rewards, enough
rupees for two entries, and both Bowling checks uncollected. Admission
must already be available naturally or through the separately reviewed
story-gates change; do not edit story flags to arrange it.

1. Read the first offer: the correct first item, with no unrelated bomb
   capacity. Win and compare the actual reward with that offer.
2. Read the next offer: the distinct second item, not the first again.
   Win again and compare the actual reward with that offer.
3. If time remains, read the following offer: native repeat filler, not
   either shuffled check. A third win is not part of the three-minute row.

No hand result is claimed here. No resources entry or public option is
added by this correction.
