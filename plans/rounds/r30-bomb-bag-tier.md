# Bomb Bag chest tier

## Scope

Based on main `1a30b6f28d47d2cf33ebda06e4227f2cdc47f91a`.
The approved repair changes the physical content of Progressive Bomb Bag
chests only. It does not admit new sources, change item pools or logic,
clear ownership, or use receipt history in place of ownership.

## Runtime observation

The reported literal first-bag control granted 20 bombs. The progressive
trace arm granted Small and Medium, ending at 30. Its first source-entry
sample already saw Small owned; the selector ran once and chose Medium.
Freezing that already-late observation was therefore insufficient. The
exact native callback responsible for the earlier ownership write remains
unidentified. These observations concern the earlier diagnostic packets,
not this repair.

## Repair

- `progressive_carriers.py` derives a private chest carrier from the native
  Small Bag. Its own actor name and effective `PouchActor` are noncanonical.
  The native body, model and performer remain inherited. Its pouch row is
  Large and uses the existing `NotPushToPouch` behavior.
- The factory replaces only Progressive Bomb Bag chest content with that
  carrier. It supplies the pack, three actor registries, localized labels
  and two carrier-only saved flags. Canonical bag flags are not written by
  the patch or cleared by its event flow.
- The shared progressive compiler selects once at source entry. Fixed tier
  identities continue through the native chest lifecycle, receipt, guide
  and pickup popup. Other native callers retain their original entries.
  This compiler port affects all progressive chest families and requires
  the native regression sweep below, not only a Bomb Bag replay.
- The existing selected-model compiler is carried over behind the private
  `make_seed(dev_strength_models=False)` keyword. There is no public option
  or default-on model change. It copies only the selected receipt after
  bag and scene edits, creates the model from the selected actor before the
  text, and cleans it up before returning. The global UI selection query
  is not restored.
- The key flow serializer supports appended global selector actors and
  retains the inverse/read-back validation.
- Writer-pair footprints, resource allocation witnesses and the opt-in
  event-registration recipe are declared. The native composition audit
  explicitly limits selected-row rebinding to routing fields and protects
  every other prior row and field.

Default seed bytes change where this repair applies. Byte identity with
0.3.12 is not claimed. The model experiment remains off by default.
No entry was added to `src/clawshot/pack/resources.toml`.

The model copy is restricted to the selected receipts and their local call
closure. Unrelated bonus-source helpers stay in the original pouch. Only
selected window setters are instrumented; entry, event and actor indices,
branches, forks and scoped bindings are remapped in the compact copy.
The event-registration dependency oracle is unchanged.

The opt-in model cutover also removes superseded source selector entries
and their exclusive nodes when no retained entry or event registration
reaches them. Shared callers keep their original selector and native
presentation. Native entries, other family registrations and pouch
helpers are preserved. The composition audit permits only that selected
entry cutover; all other earlier semantic edits remain protected.

The dependency regression compares the unpatched synthetic input with the
final serialized output. Comparing the intermediate models-off output
with models-on had hidden unchanged but newly orphaned selector exports.
The corrected cases fail on the sealed pre-repair source and pass after
the cutover. The shared event-registration oracle itself is unchanged.

## Synthetic verification

Scoped Ruff formatting and lint passed on all 12 changed Python files.
The focused run and supplied review reproducer passed **156 tests** using
`pytest -n 1`,
`CLAWSHOT_WORKERS=1`, BelowNormal priority and no window. All three dump
variables were unset. Files run:

- `tests/test_progressive_events.py`
- `tests/test_progressive_models.py`
- `tests/test_progressive_carriers.py`
- `tests/test_key_bindings.py`
- `tests/test_writer_pairs.py`
- `tests/test_event_registration.py`
- `tests/test_custom_items.py`
- `tests/test_bags.py`

Coverage includes 20/30/40 selection, starting Small and Medium, the cap,
both model modes, an ownership change after selection, direct selected
model creation, cleanup, retained story continuations, native callers,
weapon companions, carrier inheritance, localized text, common-writer
allocations and public factory composition for small and big chests.
The window setter only logs its argument in the synthetic runner; it does
not manufacture canonical ownership or a UI latch.

## Native verification — passed

The maintainer reported the complete native matrix and collection passed
for source `4feeb320a15acabba2d159dbaf772a5e96adf0f3`: all eight progressive
families and eligible source roots, models off and on, including full
compile/write/validation and event/writer audits.
There are 184 written and validated roots in each model mode.
The earlier orphan-selector failure was repaired before this successful
proof; the real shared-table writer pair retains its alternate-profile
witness.

## Hand results — PLAYED PASS

Kareem played all three prepared arms on Longshot **4.1.0**, using source
`4feeb320a15acabba2d159dbaf772a5e96adf0f3`. Results were reported by the
maintainer:

| Arm | Text | Held model | Item screen | Result |
|---|---|---|---|---|
| First bag, models off | “You found a bomb bag!” | Base Bomb Bag | Bomb Bag, “Carry up to 20” | PLAYED PASS |
| First bag, models on | “You found a bomb bag!” | Base Bomb Bag | Bomb Bag, “Carry up to 20” | PLAYED PASS |
| Second bag, models on | “You got a bigger bomb bag!” | Bigger bag, red stitching | Bigger Bomb Bag, “Carry up to 30” | PLAYED PASS |

This records the observed grant capacity, text and held presentation.
No additional post-play saved-bit readback is asserted here.
Longshot 4 has one manual save slot; no separate numbered manual slots,
save clearing, health edits or clock setup were requested by these rows.

**30→40 presentation remains hand-unplayed.** Starting-Medium→Large and
the 40-cap cases are covered by synthetic tests in both model modes;
the native matrix covers their compiled/written receipt paths. Neither
is an in-game observation of the 40-bag model on this repair.
