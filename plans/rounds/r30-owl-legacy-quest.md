# Legacy owl-skip quest continuation

## Scope and decision

The maintainer requested a standalone repair against `e37819352690a408e1abd4d398669c15c232df90`
(0.3.11), independent of complete encounter removal. No new option or default is introduced.
Only the existing `fast_start` choice `kaepora` selects this correction.

The initial presets supply Castle quest Step02 and unlock Threads of Time. The native first
Deku return subsequently runs `Dm_SY_BancChange_EscapeDungeon:Warp_Kokiri`, whose `Event4`
requests `Goto_HyruleCastle` Step01 with `IsIgnoreCompletedChallenge=true`. The skipped Field
talk cannot subsequently advance it to Step02. This can affect a real new legacy-kaepora game,
not only an old test save. The native English quest message member contains its title and
Step02/Step02_NextAction, but neither Step01 nor Step01_NextAction. An unlocked log at Step01
therefore requests two missing labels.

## Minimal correction

[The owl helper](../../src/clawshot/patch/owl_skips.py) validates the native `Event4` operation
and all five parameters, then changes only `StepName` from Step01 to Step02. Its actor,
completed-challenge handling, progress-UI behavior, continuation, every other event and all
other entry points remain unchanged. Only `Warp_Kokiri` directly reaches this writer in the
supported native graph. This does not change the native return's other quest or reward work,
add the legacy skip's omitted Amiibo grant, or repair a save already past this return.

[The registry](../../src/clawshot/patch/gamedata.py) and
[legacy selection](../../src/clawshot/data/fast_start.toml) make it opt-in through `kaepora`.
Without that selection the new transform is absent. The existing event-flow resource glob
already includes this native input; no resource-manifest entry or version change is needed.

## Verification and hand acceptance

[Focused tests](../../tests/test_fast_start_kaepora.py) cover the selected and unselected
return, untouched unrelated quest work, refusal of changed native initializers, the entire
supported-native tree delta, the return's entry scope and real English message labels.
The standalone verification must apply the commit to the stated base alone, run these tests
and their fast-start/owl callers, and compare the complete output folders for the same seed,
settings and version with `kaepora` absent. Static checks and message availability do not prove
runtime quest rendering.

The private hand row is capped at two minutes after staging: legacy-kaepora output, a private
slot-3 copy of `child-deku-tree-gohma-beaten`, and the native first Deku return. Close the final
ordinary farewell text, regain control, then open Threads of Time. Princess of Hyrule Castle
must have a real body and next-action line, with saved Castle Step02 and native Forest
completion. Retain the changed flow's runtime mod-load receipt. No event-console or quest
flag changes during the row. Existing late saves and complete-encounter experiments are not
acceptance substitutes. This repair remains unplayed until that row is reported.
