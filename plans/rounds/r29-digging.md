# Round 29 — Dampé digging

## Decision and boundary

Kareem selected **always on, without a setting** on 7 December 2026: “Always on, agree.”
His final spot decision is **one fixed B soil**, the Hylian Shield-grave soil by the middle grave
in the seven-grave row viewed from the Royal Tomb. The proposed switch to A and its confirmation
row were withdrawn. The single internal `SOIL` constant selects B; the three-scene variant remains
test coverage only, not a generator mode. All private digging keywords and the ordinary-soil
experiment are removed.

The guarantee applies whether Gift shuffle is on or off and whether the check is excluded:
the first completed paid dig at B gives the check's assigned reward once. Unshuffled, that is the
vanilla Piece of Heart; an excluded shuffled check gives its assigned non-progression reward.
Normal fees, refusal, native grant/once state and cleanup remain; every other soil and later dig
has an ordinary result. No check, pool, settings field, settings string, placement or logic change
is intended. Nothing is added to the spoiler's optional-step list.

The [small-fixes research](r29-small-fixes.md#8-dampé-digging-research--decision-pending) remains
the evidence base. The private/default-off work below is history, not the current API or release bar.
Its off proof is superseded by the requested same-seed comparison with main `71e2933b`.
The new always-on integration, instruction and song appearance passed focused format/lint,
**193 synthetic and 33 native cases** after the 14:52 focused-QA authorization. A later authorized
locked run extended the private fixture and passed all six builds/three main-output comparisons.
No game, launcher or viewer is run by this work.

## Native route and appearance

The active flow's ordinary lottery has one predecessor after dig preparation. A validated new switch
uses that preparation's own soil codes. Only `Soil_BigHit_B` enters the existing unclaimed-prize query;
other soils retain the lottery, with both random prize-candidate cases redirected to their existing
claimed-prize rupee fallback. Native paid-tour preparation, additional payment choices and refusals,
the actual award/once guard, and the parallel prop removal remain unchanged.

The learned-response retry has its own lottery (`Event155`): its rock result previously bypassed
the ordinary route. The same soil selection now protects both valid retry results, sending B to
the native prize-payment branch and other soils to the native rupee fallback. The lottery/query
and payment/decline nodes themselves remain intact. A decline-then-retry rock-result regression
and a complete native inverse cover this second route.

The dedicated held `Obj_Heart_Piece_Digging_Hole` keeps its parent, AI, AS and autoplay `Act_Dig`.
Its own actor parameter names private ModelInfo and AnimationParam members. The carrier retains its
rise-animation library and adds the item's library, including its native model-pose/variation data.
This matters for the Hookshot: merely stripping its pose or replacing the carrier's animation set
would discard native behavior. Only the carrier's ActorInfo/GameActorInfo rows take the appearance;
ordinary Heart Piece parents and all other rows stay unchanged. Heaps budget both libraries.
Private ModelInfo sizing follows the existing placed-model convention; AnimationParam uses the
common writer's measured formula. The always-on version adds
`Pack/Actor/Obj_Heart_Piece_Digging_Hole.pack.zs` to `pack/resources.toml`; a new private layered
fixture is required before the next NUP/dump matrix.

The model is resolved through the established item-display donor policy. Nothing and foreign
items use Zelda's Letter without changing their actual grants. Ocarinas retain the rise library
and use their common/item animation libraries. The carrier registry also copies the native colour
variation frame. Songs use their instrument and a dedicated identifying effect user, described
below; a valid song must not fail generation merely because its raw actor looks like a rupee.

Credit: **Goggles of Truth (Abyss)**, Apache-2.0, tag `0.8.8`, commit
`75a49f7f417c48da7e3006bd5a8003d487b420db`: the selected-soil and retained-held-carrier mechanisms,
restated and independently implemented with Clawshot's format and appearance helpers. No code or
prose was copied. Decoded native data and private work artifacts stay outside the repository.

## Human acceptance

Two immutable Longshot 4 rows, **4 minutes each**, with different item appearances. Each READ ME
must identify the landmark as **the grave with the Hylian Shield, to be confirmed by Kareem**.
The pair covers a completed paid dig at that soil, correct visible rise/item window, exactly one
award, disappearance and control return. The Boomerang row checks an ordinary neighbouring soil
and Save/Continue repeat; the Hammer row checks decline-then-retry and area re-entry repeat.
Low-funds refusal is covered synthetically and by the native
inverse; no human low-funds result is claimed. Unattempted steps or cap overruns are UNCLEAR.
The library has no checkpoint named as a child Graveyard night save. Its Royal Tomb checkpoint
supplies the private baseline: native B-approach position, 80 rupees and Sun's Song ownership are
deliberate typed edits, not a naturally played route. All fields and input/output hashes are recorded
privately. No clock field is guessed or changed. The first player step is “play the Sun's Song until
it is night; Dampe's tour only runs at night”; its extra time stays inside each 4-minute cap.
Stager revision 3 only; the maintainer boots the rows. No gameplay claim follows from static or
headless browser/unit checks. Nothing here is release-admitted until Kareem decides and plays it.

## Fixed-prototype verification before the extension

After the final product edit:

- Scoped Ruff format check and lint: **4 files passed**.
- `test_digging.py`, `test_placed_models.py`, `test_gifts.py`: **78 passed**.
- Dump `test_digging_dump.py`: **4 passed**. Both model families retain the genuine grant/once
  guard, all original fees/refusals and parallel removal; restoring only the allowed routing
  changes gives the exact parsed original. Dedicated model/animation references, pose libraries
  and all unrelated native pack members/rows are checked.
- A new final-code default-off packet has **198 total files (196 RomFS)**, every relative path and
  SHA-256 identical to the same private seed/settings generated by `75246ac5`. Empty difference.
- Two enabled production packets use normally admitted appearances, Boomerang and Hammer:
  **240 shuffled checks, 16 beatability spheres, 196 resources each**. Each pinned fixture keeps
  the item multiset and runs an explicit beatability search before writing.
- Both written outputs were read back: the intended prize model, retained native rise libraries,
  real grant flow, private AnimationParam/ModelInfo sizing and grown ActorParam allocation pass.
  The ordinary Heart Piece row and shared parent members remain unchanged.
- No full suite, gate, sweep, game, launcher, viewer or human run. No resource-list entry, public
  setting or logic/pool-policy change. The small-fixes branch was not committed or advanced.

The initial external pin was correctly refused by the existing chest-only progressive destination
policy; it was not bypassed. The final fixtures use admitted items. A nonprogression dungeon map
was also not treated as generic filler: the fixture uses a genuinely unrestricted early chest.
These are private fixture corrections, not changes to admission or placement logic.

Changed repository files: `src/clawshot/patch/digging.py`, the private keyword/composition in
`src/clawshot/patch/__init__.py`, `tests/test_digging.py`, `tests/test_digging_dump.py`, and this record.

## First dig anywhere — prototype history

Kareem prefers the **first completed paid dig at any soil**, if it can be made playable and proved;
the fixed spot is the fallback (7 December 2026). The initial study could not establish a safe
all-soil feature from the files alone. The maintainer subsequently directed the bounded private
prototypes below, so that a played row can supply the missing evidence.

### Soil and scene evidence

Fresh read-only decoding of the supported dump confirms 11 preparation cases in
`Npc_Hylia_Dampe_001.110`: eight ordinary soils and three big-hit soils. Each preparation resolves
its named soil, destination anchor and locator in `Graveyard_Child_Static`. The colocated `_02`
and `_04` presentation actors are not additional independently selected patches.

| Preparation case | Soil | Effective soil type | Own complete prize-scene set |
|---|---|---|---|
| 0 | `Soil_A` | 1 | No |
| 1 | `Soil_B` | 0, actor default | No |
| 2 | `Soil_C` | 1 | No |
| 3 | `Soil_D` | 1 | No |
| 4 | `Soil_E` | 0, actor default | No |
| 5 | `Soil_F` | 1 | No |
| 6 | `Soil_G` | 0, actor default | No |
| 7 | `Soil_H` | 1 | No |
| 8 | `Soil_BigHit_A` | 2 | A |
| 9 | `Soil_BigHit_B` | 2 | B |
| 10 | `Soil_BigHit_C` | 2 | C |

The soil actor's instance `SoilType` defaults to 0; omitted placement overrides are not guessed.
Ordinary soils have `Anchor_Soil_X`, `Anchor_Soil_X_Warp` and `Locator_Soil_X`. The prize demo
instead selects only `Dm_Locator_Soil_A/B/C` and their Left/Center/Right destination triplets.
It warps Dampé to Center and Link to one side, runs a Dampé-relative dig camera, changes soil
state at the shovel trigger, then moves Dampé to the other side. Smoke, player look and subsequent
camera queries also select among those three demo sets.

The rising prop action receives an actor name, not a spawn position. Its holder supplies the
dedicated rise carrier; the actual inventory grant remains separate. The NPC AI exposes named
native operations for nearest-demo data, lottery results, stored three-way response, soil messaging
and learned dug points. Their implementations do not appear in the inspected RomFS graphs.
In particular, the data does not settle:

- Whether an ordinary-soil call returns a valid demo choice, including any distance/failure limit.
- Whether repeated demo queries agree before and after the scene warps.
- Whether the prop spawns at the paid soil, the demo soil or another actor-derived position.
- Which soil is marked dug/learned after relocation, and whether a declined retry retains valid state.

The missing eight scene sets alone do **not** prove that eight new anchor sets are necessary.
A nearest-set route might work, but it must prove those state relationships rather than infer them
from a query's name or geometric distance.

### What the alternatives would show

- **Reuse a nearby complete demo:** [INFERENCE] Link and Dampé would relocate to one of the three
  staged big-hit scenes rather than show a local rise at the requested ordinary patch. The native
  lookup, soil marking and actual prop position remain unproved.
- **Ordinary shovel animation, then item-get:** the ordinary item-get presentation avoids the
  big-hit camera anchors, but would omit the rising-soil prize. It needs a validated paid-completion
  splice, genuine once guard, correct soil/control/tour tail and no cleanup of an uncreated prop.
  Jumping directly to the grant is not that implementation; selecting a fixed response or fee to
  avoid native stored state would also change the payment behavior.
- **Any of the three big-hit soils:** these have complete native scene sets. The revised private
  prototype below implements this bounded behavior, not an all-soil “anywhere” guarantee.
- **Existing fixed B:** retained as the original fallback; its earlier boot checks do not prove a
  completed dig. Fresh output compatibility is checked separately from gameplay.

### First-dig and persistence contract

“First” must mean the first completed eligible paid award, not a click, initial fee, lottery call
or shovel start. No attempt counter should consume an unclaimed reward.

| Case | Required behavior and evidence limit |
|---|---|
| Initial funds below 10 rupees | Native refusal precedes debit/preparation; no award or completion write. |
| Extra payment declined | Initial fee remains spent; no award. The next eligible completion must still qualify. Native refusal learns the response point. |
| Extra payment unaffordable | No award; preserve the fee-specific refusal/learned-response path. Heart-route extra fees are 5/10/20, not always 5. |
| Same-soil retry after decline | Separate `Event155` lottery; native valid 6/7 paths read stored response state. A different soil can instead take `Event219`. Both routes need proof. |
| Leaving mid-dig | Do not consume the reward before the real grant. Whether departure/cancel/save is available during the event, and how interruption returns, is not settled by the files. No crash/refund guarantee is claimed. |
| Save and Continue before award | Unclaimed reward remains obtainable; an earlier debit is not collection. |
| Save and Continue after award | Inventory and completion persist; no second grant at any soil. |
| Graveyard re-entry or later-night tour | Unclaimed stays available; claimed stays ordinary, independent of transient tour/learned state. |

`GameDataList` assigns the completion flag to save index 0, which its metadata names as
`slot_%02d/progress.sav`; its default is false and reset value is 8. `Played` is saved too.
`Start`, `End` and `DigFromTalk` are unsaved. Learned response/dug pointers have `IsRecord=false`.
This supports separating lifetime reward ownership from tour state; it does not prove reset timing
or atomicity between inventory credit and a separate flag action.

Clawshot's existing genuine-grant guard checks that saved completion flag inside `Event449` and
writes it immediately after the item-get returns; native `Event357` writes it again in the later
closing tail. An anywhere mode must retain that guard and restore ordinary native result handling
after payment, not merely force a prize branch forever. Interruption between separate actions remains
a runtime question, including for the held fixed prototype.

### Conditional proof rows and next action

The initial two all-soil checklist drafts are superseded by the three bounded rows below.
No all-eleven-soil packet is claimed. The rows do not certify all ordinary soils, low funds,
mid-dig interruption or a later night.

**Next evidence needed:** establish the native nearest-demo/prop/dug-soil relationship on an
ordinary patch, or validate a complete ordinary-dig handover design without relying on that scene.
The observed row must show the paid patch, any relocation, shovel/prop/camera agreement, wallet
changes, exactly one usable inventory award, cleanup and control return, plus the runtime's
modified-flow/carrier loading evidence. A guessed route and synthetic query results are not proof.
The revised build GO request below covers bounded prototypes, not an admitted all-soil feature.

A Longshot 3.2.0 headless proof would require, in order:

1. A reviewed private packet and copied library account/slot.
2. A verified night setup using owned Sun's Song, not a guessed clock field.
3. Confirmation that Dampé is present in the digging schedule.
4. Screenshot/prompt and position-guided travel to an identified ordinary soil.
5. Bounded movement that stops on unexpected prompts, position or height.
6. Read-before-press handling of initial and extra payment, including a separate decline arm.
7. Modified-resource loading evidence and captures of shovel, prize and control return.
8. Private saved inventory/completion comparison after a clean stop.
9. Reload/revisit evidence of no second grant.
10. The shared foreign-game guard and orchestration lock, with a finite cap.

No headless driver was written or run.

### Maintainer-directed bounded prototypes — historical

The maintainer approved three steps in order: implement the three scene soils, make one bounded
ordinary-soil experiment if isolated to a throwaway row, and describe direct handover without
building it. The first two are implemented privately; direct handover remains descriptive.

- `dampe_digging=True`: original fixed-B selection and step name.
- `dampe_digging_scenes=True`: first completed paid dig at any of `Soil_BigHit_A/B/C`.
- `dampe_digging_experiment=True`: **EXPERIMENT**, only ordinary `Soil_A` enters the native
  nearest-demo/prize path. It does not create scene anchors or assert that the native lookup is
  valid there. Relocation, prop position, dug-soil identity and learned retry are the observations.

All three generator-only keywords default false and are mutually exclusive. There is no app/CLI
control, settings field/string, resource-list entry, extra check, item-pool or logic change.
The existing held-item appearance, genuine grant guard, fee/refusal and closing flow are reused.
The scene mode changes only the prepared-soil routing of the fixed prototype.
The experiment additionally guards every retry-lottery outcome for its one selected soil, because
ordinary soil need not return the native shortcut's big-hit results 6/7. Other soils keep their
original targets for those additional outcomes, including native errors; no global error suppression.

A/B/C share the same actor, placed `SoilType=2`, preparation structure, grant, fees and effective
player-side pairing. Their world transforms and named scene/camera anchors differ. The differing
textual order of C's branch events is not a reversed pairing: choice 0 puts Dampé Right/Link Left,
choice 1 Dampé Left/Link Right for all three. No further difference has been established in the
inspected data; this is not proof of equal presentation in game.

Three revised Longshot 4 rows are staged with actual revision-3 receipts, **4 minutes each,
12 minutes total**. Their boot checks and human play are pending:

| Immutable staged row | Focus |
|---|---|
| `DIGGING-THREE-C-v2` | Private C approach; first completed C dig, actual item rise/credit/cleanup/control, Continue repeat |
| `DIGGING-THREE-A-v2` | Decline at B, accept at different scene A, actual prize, leave/re-enter and ordinary repeat |
| `DIGGING-ORDINARY-EXPERIMENT-v2` | Private ordinary-A approach; decline then same-soil retry; record both actors' moves, shovel/rise/camera positions, which soil becomes dug, and whether ordinary A remains diggable without a duplicate |

Drop the EXPERIMENT row first if reducing human time. Each has its own private packet and
save copy, account ending `0001`, slot 03, and shared revision-3 staging. A maintainer boot check
is required before play.
The C/ordinary-A approach copies change only typed `SavePos` from the provenance-recorded private
baseline; rupees, Sun's Song, unclaimed reward and clock are not reset or guessed. A private placement
schematic distinguishes ordinary A from scene A; it is not a verified walking route or screenshot.
The experiment is labelled disposable and may expose a wrong camera, wrong dug patch or stuck event.
It is not offered on player saves or as a feature acceptance row.

The approved serial run built all five packets: two scene rows, experiment, fresh disabled output
and fresh fixed-B output. Every build wrote 196 resources, with 240 shuffled checks and 16 beatability
spheres. Enabled private placements preserved the item multiset and passed explicit beatability search.

### Verification of revised candidate

The initial `32ac4feec9` commit was explicitly **written, not verified** while Kareem played.
After the maintainer supplied the game-closed QA/build window, final scoped format/lint passed on
all four Python files; `test_digging.py`, `test_placed_models.py` and `test_gifts.py` gave
**90 passed**; dump `test_digging_dump.py` gave **9 passed**.
Five new synthetic functions contribute 12 parametrized cases; the native inverse covers six
mode/reward cases, plus one soil/preparation/side-pairing case and two appearance cases.
The coverage includes all eleven soils, both lotteries, ordinary retry outcomes, decline, each
5/10/20 extra fee, insufficient funds, a pre-grant stop, repeated/new-tour ownership and exclusive
keywords. None simulates native camera/prop internals.

The first synthetic run printed one assertion failure: replacing C with B correctly diagnoses
duplicate B before missing C. A permitted one-line test correction matches the preparation-case
error category rather than requiring the missing-soil name. No product fix was needed.
The final format/lint and both focused runs above followed that edit.

Fresh process guards were clear before every authorized QA, build, qualification and staging step.
Everything ran serially, windowless/BelowNormal, one generator worker. Existing rows/proofs were
not overwritten. No full suite, gate, sweep, game, launcher or headless gameplay driver ran.
Written-packet qualification passed selected-soil routing, genuine grant guard, private model/rise
dependencies, resource allocations, unchanged ordinary Heart Piece row and item multiset.
The three shared-stager dry runs and three actual stagings succeeded; no Longshot command was executed.

Fresh complete-tree proofs passed:

- Disabled candidate versus the retained same-seed/settings `75246ac5528a0181a1590c83b8284418af9d5fb4`
  baseline: **198/198 files**, every path and SHA-256 identical, empty differences.
- Fixed-B candidate versus the original Boomerang packet: **199/199 files**, including provenance,
  every path and SHA-256 identical, empty differences.

The GO runner executed `uv run --no-sync python -B "$PRIVATE/v2/qualify.py"` with the private work
root supplied by its absolute path. The qualifier compared both whole trees, not only RomFS.
The equivalent stand-alone comparison below was not separately rerun; set `BASELINE_PACKET` and
`CANDIDATE_PACKET` to the appropriate approved pair:

```sh
python -c 'import hashlib,os; from pathlib import Path; a,b=(Path(os.environ[n]) for n in ("BASELINE_PACKET","CANDIDATE_PACKET")); h=lambda r:{p.relative_to(r).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in r.rglob("*") if p.is_file()}; x,y=h(a),h(b); d=sorted(k for k in x.keys()|y.keys() if x.get(k)!=y.get(k)); print(len(x),len(y),d); assert x and x==y'
```

Old packets/proofs and staged rows remain immutable. Final QA commands run after the last
source/test edit (the guarded runner supplied the prescribed native dump paths):

```sh
uv run --no-sync ruff format --check src/clawshot/patch/digging.py src/clawshot/patch/__init__.py tests/test_digging.py tests/test_digging_dump.py
uv run --no-sync ruff check src/clawshot/patch/digging.py src/clawshot/patch/__init__.py tests/test_digging.py tests/test_digging_dump.py
CLAWSHOT_WORKERS=1 uv run --with pytest-xdist pytest -n 2 -q --tb=short tests/test_digging.py tests/test_placed_models.py tests/test_gifts.py
CLAWSHOT_WORKERS=1 OOT_ROMFS="$ROMFS" OOT_NUP="$NUP" OOT_DUMP="$DUMP" uv run --with pytest-xdist pytest -n 2 -q --tb=short tests/test_digging_dump.py
```

The runner removed all three dump variables for synthetic and supplied them only for the native
command. The five-build/qualification/staging sequence exited successfully within its approved
ten-minute window. No check/build process remains; subsequent game boots belong to the maintainer.

## Always on and approved directions

The final maintainer relay on 7 December selects B and approves this exact sentence:

> Go to the Royal Tomb, face out, and dig just past the middle grave in the first row of seven.

The wording is **approved, not pending**. It is one constant, independent of item placement.
It follows Dampé's existing **Talk_33, Event144**, then the original **Event387** tour-start fade.
A new no-choice, wait-until-finished talk is appended on that edge; no existing line is replaced
or lost. Native acceptance/repeat/explanation routes still converge on the original start talk.
The new message copies that language's donor voice/style, discards ruby tied to native words,
and uses the existing generated-hint convention: English in all sixteen language archives,
at most forty display columns and two rows per page. Inverse tests remove the new label and
require every original message/file/archive to be identical.

The read-only placement study supports the Royal Tomb viewpoint, the seven-grave row and B
directly beyond its middle grave, calibrated by the earlier [grave identification](r7-play.md).
The tour's placed NPC and action anchors are not at the Royal Tomb; the start flow does not
move Link there before Talk_33. The instruction therefore explicitly says **Go to**, rather
than treating the player's starting view as the Tomb view. Exact tour-start player pose,
night visibility and a rendered instance of the new line were not measured. The A-distance
investigation was stopped when B was restored; “closest to Dampé's grave” is not claimed.

The approved README and settings text explains the every-seed guarantee, ordinary fees,
vanilla/excluded rewards and ordinary later results. There is no option to expose in the app,
CLI or settings catalogue.

### Appearance coverage and limits

Native models retain the played fixed-B writer: private carrier ModelInfo/animation libraries,
unchanged AI/AS/autoplay/removal and private registry appearance. Nothing/foreign rewards use
the established Letter donor; their actual item/recipient notice remains the custom-item step's.
The explicit ocarina libraries and colour frame now have passing synthetic coverage.

The legal songs-anywhere case is implemented rather than refused. A song gets its Fairy/Time
Ocarina model and a private ELink user copied from the existing Heart Container donor. Native
carrier evidence is **AS[Lower]/Act_Dig starts Wait**, with autoplay `Act_Dig`; the added user
uses that exact action/slot and the existing native `Rotate_Obj` trigger template. Its Wait
effect follows `Skl_Root`: the song's native lesson effect, or the existing nine tinted warp
children with the non-UI floor condition. It composes after the existing song ELink/static
edits, retains all earlier users, and never replaces the rise AS or adds a runtime hook.
Twelve-song synthetic/native cases, instrument libraries and the native action contract
**passed focused QA**. No song rise was played; these checks establish the written format,
effect selection and trigger contract, not an in-game visual pass.

### Native inputs and focused QA

A read-only source inventory, not a product test or build, found the carrier in both the real
RomFS and NUP: **36,275 bytes**, identical SHA-256
`018a1694993a8cd36840d16cd28d768a46463ab72d77d9ac9a55f424afb1c7e6`.
The old shared layered fixture was not modified. The provided extension tool created a **new
private folder**: **1,387 required working files**, one formerly missing carrier added to its base
layer, **zero still missing**. Its carrier is byte-identical to the real RomFS/NUP inventory.
The new path and proof were supplied privately to the maintainer. The next `test_pack_nup_dump.py`
mode matrix must use that extended fixture; the matrix itself has not run here.

The maintainer's 14:52 authorization permitted only focused QA. These commands ran serially,
windowless/BelowNormal, with one generator worker and a fresh clear player-game guard before
every command. `$ROMFS` means the prescribed native source; no local paths are recorded here.

```sh
uv run --no-sync ruff format src/clawshot/patch/digging.py src/clawshot/patch/__init__.py tests/test_digging.py tests/test_digging_dump.py
uv run --no-sync ruff format --check src/clawshot/patch/digging.py src/clawshot/patch/__init__.py tests/test_digging.py tests/test_digging_dump.py
uv run --no-sync ruff check src/clawshot/patch/digging.py src/clawshot/patch/__init__.py tests/test_digging.py tests/test_digging_dump.py
CLAWSHOT_WORKERS=1 uv run --with pytest-xdist pytest -n 2 -q --tb=short tests/test_digging.py tests/test_placed_models.py tests/test_gifts.py tests/test_songs.py
CLAWSHOT_WORKERS=1 OOT_ROMFS="$ROMFS" uv run --with pytest-xdist pytest -n 2 -q --tb=short tests/test_digging_dump.py
```

All three dump variables were unset for synthetic tests; native used only `OOT_ROMFS`.
Final format-check and lint passed for all four Python files. Synthetic gave **193 passed in
4.27 seconds**; native gave **33 passed in 14.02 seconds**. Each guarded command finished well
under two minutes. The initial lint printed `SIM905` for the language-name string split;
replacing it with the same explicit list fixed that test-only style issue. Formatting changed
layout only; no product behavior or assertion was changed to make these tests pass. Both final
test runs followed the last code/test edit. No fixture extension, seed build, proof build,
driver, sweep or staging command was authorized or run during this gap.

The tests cover each safe scene soil and the combined three-scene route (test-only), all
eleven soil codes, both lottery calls, decline/retry, 5/10/20 extra fees, insufficient money,
pre-award interruption, claimed/new-tour fallback, and refusal of every ordinary-soil scene
route. Appearance/message cases cover vanilla, filler, custom/foreign rewards, all languages,
colour/ocarina libraries, the native-model catalogue and the twelve identifying song effects.
The earlier **90 synthetic / 9 dump passed** counts belong only to `9be839f8`, not this change.

### Authorized main-output comparison

On the later explicit build authorization, one atomic global lock covered the fresh fixture and
all six builds. Only this run's matching owner token released it. The run was serial,
windowless/BelowNormal, one generator worker, with a fresh clear game guard before each build.
It finished in about eleven minutes, below the eighteen-minute allowance. No product change or
failed build was needed; completed inputs/outputs and earlier proofs were not overwritten.

Main `71e2933be737713032b08a9fad6afb14e18470e5` and code head
`8a37683cb3daf04479f7f4764406b60c2595bbfa` built the same fixed private seed/settings in each pair:

| Pair | Main files | Candidate files | Added | Changed | Spheres, both |
|---|---:|---:|---:|---:|---:|
| Gift off | 145 | 147 | 2 | 18 | 29 |
| Gift on | 198 | 199 | 1 | 20 | 16 |
| Gift on, tour excluded | 200 | 201 | 1 | 20 | 17 |

**All three pairs passed:** settings, placements, shuffled list, complete spoiler bytes,
generation/rule/world/data source fingerprints and sphere counts were unchanged. Both
`spoiler.json` and `play-note.md` are byte-identical within each pair; no output file was removed.
The private report contains every path and SHA-256, not merely these totals.

The **complete differing-path set** is:

- `romfs/Pack/Actor/Obj_Heart_Piece_Digging_Hole.pack.zs`: added in all three pairs.
- `romfs/Event/EventFlow/Npc_Hylia_Dampe_001.110.bfevfl.zs`: added with Gift off, changed otherwise.
- `romfs/RSDB/ActorInfo.Product.111.rstbl.byml.zs`: changed in all three.
- `romfs/RSDB/GameActorInfo.Product.111.rstbl.byml.zs`: changed with Gift on/excluded; unchanged with Gift off.
- `romfs/System/Resource/ResourceSizeTable.Product.111.Nin_Ounce_NVN2.rsizetable.zs`: changed in all three.
- Exactly sixteen `romfs/Mals/<language>.Product.110.sarc.zs` archives, changed in all three:
  `CNzh`, `EUde`, `EUen`, `EUes`, `EUfr`, `EUit`, `EUnl`, `EUpl`, `EUru`, `JPja`, `KRko`,
  `TWzh`, `USen`, `USes`, `USfr`, `USpt`.

Nothing else differs. This supersedes the old disabled-output release proof for the always-on
change; it is not a claim about every possible seed/settings combination.

### New row inputs, not staging

After releasing the build lock, the requested no-game preparation completed for
`DIGGING-ALWAYS-B-v3`, an optional **four-minute** Gift-off confirmation of the new direction
line, first completed paid B award and in-session Save/Continue ordinary-result fallback.
It uses the already built Gift-off packet; no seventh seed was built.

Self-checks passed: all **147 packet hashes** match the comparison snapshot; B alone enters
the prize route; the native grant/model and written English instruction are correct. A fresh
private copy matches all three approved baseline hashes, with prize unclaimed, Sun's Song
owned and 80 rupees. Zero save/clock edits were made and source hashes remained unchanged.
The shared revision-3 stager **dry run passed** under the persistent main interpreter, and its
intended staging output remained absent.

This is an input/checklist folder, **not a staged or playable row**. Separate staging approval,
actual shared staging, maintainer boot/loading proof and human play remain. No additional human
time is requested now; the maintainer controls whether this optional follow-up enters the queue.
It does not cover song rise: a song-specific play packet would need separate build authorization.

## Registered-writer composition follow-up

The maintainer's merged fast tier found a missing declaration for `digging.changes` in the
writer-pair audit. The failure was the registration audit, not a played digging failure.
It was not rerun merely to confirm the reported result. The repair declares the factory,
its direct footprints and explicit composition witnesses without removing any old pair,
weakening an assertion or adding a branch exemption.

The requested hint-key-names dependency `0b390041` and the actual fairy-text repair `89a9cfe5`
were merged for integration coverage. Digging does not directly edit the fairy repair's
`gifts.py` or `event_marks.toml`; their output overlaps in Mals through `event_lines`.
The repaired Wisdom pre-grant name must coexist with Dampé's reward-name edit and new
instruction; the obsolete fairy explanation stays disconnected in its own scene flow.
The dungeon-qualified hint uses the real merged `hint_step`, not a literal substitute.

The declared direct units are Dampé's active flow, the dedicated carrier pack, all sixteen
language archives, ActorInfo, GameActorInfo and conditional song ELink. The size table is
declared separately as a derived output owned by the common writer: a factory cannot return
an RSTB transform because `write._patch_path` rejects it. Its named common-writer test checks
both producers' allocations and every prior/unrelated allocation, including private pack members.
The resource manifest is **unchanged** by this follow-up.

The legacy per-pair registry now names all **22 distinct digging peers**. Supplementary
per-file witnesses enumerate all **36 direct shared-file pairs** explicitly; a new peer
cannot silently inherit an old witness. The synthetic and native text recipes require a real,
nonempty edit from all thirteen other Mals producers, preserve the per-label union and
unrelated members, and permit only the documented Big Poe count/name predecessor overlap.
They cover all sixteen languages and the old/new lines in Dampé's same message file.

Actor registries retain their strict disjoint-row/union checks. A coherent Farore's Wind
recipe forces the registry variation edit; a separate coherent Song of Time recipe forces
the ELink user, rather than pretending a no-op exercised that pair. Native flow recipes
retain the gift's real saved once guard, both lotteries and the new instruction.

After the power interruption, all six older packet trees matched their completed snapshots
(**1,090 file hashes**), the extended fixture carrier matched its completed proof, and the
baseline source archive remained readable with **1,007 members**. No write was in flight
when the process lost power; old evidence was not overwritten.

The follow-up adds **seven test functions**: three non-text composition tests, two synthetic
all-language text tests, one native all-language text test and one per-file registry audit.
One initial native attempt exposed a witness-local gossip-label variable shadowed by the
inner fairy-label loop; distinct local names fixed that test error without changing product code.
The final rerun passed all sixteen languages.

| Final check | Result |
|---|---|
| Scoped format and lint | Passed, thirteen Python files |
| Focused synthetic composition/dependencies | **116 passed**, a subset of the importer run below |
| Patch-importer synthetic selection | **4,478 passed**, 213 files in 22 serial batches |
| Focused native text, registries/ELink, both flow recipes, digging and dependencies | **47 passed** |

Importer discovery used `git grep -l -E 'clawshot\.patch' -- tests`, plus the new test modules.
The synthetic selection excluded `dump`; native coverage is the separate 47-case selection,
not every discovered native test. Invented-ROMFS key bindings, scene handoff, scene gifts and
event registration all passed. Six existing pytest iterable-parametrization warnings from
the door tests were not changed.

Every pytest command used `CLAWSHOT_WORKERS=1 uv run --with pytest-xdist pytest -n 2`,
BelowNormal/windowless, with a fresh game check and a free gate; the longest was 103.22 seconds.
Two occupied-gate stops happened before QA started. Work resumed after the authorized sweep
released the gate; no foreign lock was taken, retried or removed. Private receipts pin every
successful log and the complete importer-file grouping. No new seed build, full suite, NUP
resource-mode matrix, sweep, runtime, game, driver or staging ran for this follow-up.

## Dump-gate corrective follow-up

The maintainer reported the combined `76ab0f78` gate on 8 December: fast tier **7,240 passed**,
both **300-seed** sweeps had **zero placement moves and zero sphere changes**, and the native
sample passed. The dump tier had **13 failed, 1,086 passed, 3 skipped**. These are reported
batch results, not a new run by this branch. The failures expose a real registration omission
and outdated integration assertions; they are not dismissed as fixture-only.

The shortcut's new ordinary-result route reaches native `Event56` from an existing entry
without that entry declaring the call. The fix records each entry's original reachable calls,
then appends only newly reachable sub-flow dependencies after rewiring, in event-index order.
It preserves entry points, prior declaration order, already-declared calls and inherited debt.
Synthetic cases cover ordinary and returning sub-flow calls, the retry entry and unrelated
native debt. The native route inverse also verifies the exact `Event56` declaration addition
before restoring it for its unchanged-fees/grant/guard/cleanup comparison. No exemption is added.

Digging now composes immediately after the keep-Time receipt guard, before the ocarina and
song cosmetic finalizers. Their last-writer contracts remain intact: the ocarina's native
`CalcPriority` correction and get-pose packs must not be overwritten. Digging's donor copies
model/animation/budget fields, not `CalcPriority`; it owns the separate native
`Obj_Heart_Piece_Digging_Hole` carrier row and pack. The token integration expectation must
name that row and independently calculate its permitted fields, not skip arbitrary native rows.

**Product files changed:** `patch/digging.py` (entry dependency declarations) and
`patch/__init__.py` (step order). The resource manifest is unchanged. The maintainer identifies
`8a37683c` as the played product baseline; that pass does not prove this changed flow.
A fresh fixed-B packet and the same four-minute replay checklist are required in a new private
v4 row folder. No staging or game run is authorized here.

The exact native-row contract is checked from the original carrier and original donor,
independently of the digging transform:

| Table / carrier field | Permitted change |
|---|---|
| ActorInfo `FmdbName`, `ModelProjectName`, `ModelAabbMin`, `ModelAabbMax`, `ModelVariationFmabName`, `ModelVariationFmabFrame` | Match the donor's named fields, removing only fields absent from that donor |
| ActorInfo `AnimationResources` | Ordered unique union of native carrier, donor and any required ocarina animation libraries |
| ActorInfo `InstanceHeapSize`, `PreActorRenderInfoHeapSize` | Native carrier plus donor, retaining the native value type |
| ActorInfo `CalcRadius`, `DisplayRadius`, `LoadRadius` | Maximum of native carrier and donor, retaining the native value type |
| ActorInfo `ELinkUserName` | Dedicated digging user only for a song reward |
| GameActorInfo `ModelVariationAnims` | Copy the donor value, or remove only this field if the donor lacks it |

The full native row remains compared, including every unlisted field. The token test also
compares every other native row; it no longer exempts whole event-prop rows. The coherent
production song-at-Dampé case checks both final actor tables, all sixteen message archives,
ELink users, the private carrier, and the unchanged ocarina/song packs against their own
writers' expected output. This does not infer a gameplay pass.

After the final import fix, scoped format/lint passed and **273 focused synthetic cases passed**.
Initial whole-file native results are **17 passed** for registration and **24 passed** for
ocarina integration, covering eleven of the thirteen reported failures. Their shared window
left only 127 seconds for songs, which was terminated at the window deadline after four
completed cases, not a case failure. The allocation was corrected to a fresh full window
for songs and separate windows thereafter; completed passing files are not rerun unchanged.
The full song file then passed **11 cases** in its own window, including the new final-output
song-at-Dampé proofs. This resolves the song last-writer failure without allowing digging
after that writer.

The maintainer then narrowed branch QA to the six original whole files, delegating the other
38 files to the merged batch gate rather than running them twice. Final results, all on the
same product/test source fingerprint with the extended fixture:

| Complete file | Passed |
|---|---:|
| `test_event_registration.py` | 17 |
| `test_getitem_ocarina_dump.py` | 24 |
| `test_songs_dump.py` | 11 |
| `test_tokens_dump.py` | 10 |
| `test_digging_dump.py` | 33 |
| `test_digging_text_composition_dump.py` | 1 |
| **Total whole-file cases** | **96** |

This includes the registration file's unmarked synthetic cases; it is not a dump-only total.
The **273 focused synthetic cases** and ten-file format/lint checks also pass.
The already queued writer-pair file had started before the scope change; only its verified
owned bootstrap was cancelled. Its Windows Job terminated descendants and the matching lock
was released. That partial run is not a pass. No other extra production file was started.
No new sweep or complete dump tier is claimed here.

The v4 replay baseline, original provenance and unchanged four-minute checklist are prepared
from the approved private lineage, without another save or clock edit. A guarded fresh packet
build and read-back follow the source freeze, in one separately limited ten-minute window.
The maintainer still supplies staging, native loading proof and the four-minute played result.

## AUTOMATED gate pass; replay STAGED, PENDING

The maintainer reported **AUTOMATED PASS** for merged batch `94fbc3af`, containing product
`fb541689`, on 8 December:

| Automated check | Reported result |
|---|---|
| Fast tier | 7,243 passed |
| Both 300-seed sweeps | Zero placements moved; zero spheres changed in each sweep |
| Dump tier | 1,101 passed, 3 skipped |
| Native sample | 1 passed |
| Browser | 9 passed |

`DIGGING-ALWAYS-B-v4` is **STAGED, PENDING** its four-minute human replay. The maintainer
built the fresh 147-file packet and staged it, then reported a Longshot 4.0.0 boot with
145 RomFS files, `slot_03`, `Graveyard_Child`, and crash count zero. This is automated boot
evidence, not an in-game digging result. Merge remains held for the replay.

### The newly declared retry dependency is not a proven manual play step

Static flow evidence: the retry entry requires a learned response point (`Event98`).
Decline or insufficient extra funds can learn one (`Event108` / `Event237`). In fixed-B
mode, only B reaches that extra-payment response from the ordinary dig; non-B prize-candidate
results are redirected to ordinary results. Decline at B, then retry and accept at B, should
award the Piece of Heart: the retry selector sends soil 9 to the original prize continuation,
not `Event56`. Once the prize flag is set, `Event55` bypasses the learned-response check.

`Event56` under the retry instead needs the engine to report a learned retry while the soil
selector reports a non-B soil. **[INFERENCE]** Those results may be inconsistent with the
fresh fixed-B tour's learned state. The engine query implementations were not inspected, so
this is not a proof of impossibility. There is **no established, reliably forceable screen
sequence for that exact edge** in this row. Declining B and moving elsewhere must not be
reported as proof that the edge ran. The dependency audit conservatively covers the graph
edge regardless of this runtime uncertainty. Do not spend the row's 80 rupees hunting it;
leave checklist steps 3 and 4 unchanged, with no added purported `Event56` proof step.

## State at round close

**AUTOMATED merged gate passed; fixed-B v4 replay STAGED, PENDING.**
Changed product files remain `patch/digging.py` and `patch/__init__.py` at `fb541689`;
the resource manifest is unchanged. Branch format/lint, **273 focused synthetic cases**
and **96 whole-file cases** passed; the maintainer's broader passing batch is recorded above.
The new packet is built and staged, with automated boot proof. The four-minute human
digging replay is still required before merge. Fixed B, prize policy, payment, once flag
and approved wording remain unchanged. No forced manual `Event56` route is claimed.

The maintainer reported these plays on **Longshot 4.0.0**, 7 December 2026:

| Immutable row | Reported observation |
|---|---|
| `DIGGING-BOOMERANG-v1` | Ordinary first dig elsewhere gave a rupee; B gave Boomerang. |
| `DIGGING-HAMMER-v1` | “Perfect”: declined, then accepted; Megaton Hammer rose and Dampé named it. |
| `DIGGING-THREE-C-v2` | “Worked perfectly”: C paid on its first dig, at the marked grave. |
| `DIGGING-THREE-A-v2` | “Worked perfectly”: declined at B, then accepted at A; the row passed as described. |
| `DIGGING-ORDINARY-EXPERIMENT-v2` | **PLAYED, FAILED:** declined at ordinary Soil_A, asked again, accepted, then crashed. |

Fixed B and the A/C three-scene rows are **PLAYED OK for those reported observations**.
Those observations do not prove the new always-on integration or new instruction/song effects.
No A-only mode is shipped or separately claimed played; its proposed confirmation row was withdrawn.
The maintainer has now built and staged v4; its boot passed, but its human digging replay is pending.

The failed experiment's flow and carrier loaded (maintainer-supplied private loading proof,
log lines 953–1304). The crash was an access violation, guest read at `0x18`, thread
`BaseProcExecutor5`, after decline/retry/accept. Ray tracing was enabled; its cause was not
established and is not assigned to rendering. One observed failure does not prove that every
ordinary soil must crash, but it disqualifies this forced-scene experiment: the keyword,
ordinary-soil routing code and its permissive tests are removed, and every ordinary soil is
explicitly refused by the scene-route writer. Old packets, rows, logs and proofs stay immutable.

Every-soil digging remains unsupported; direct handover remains a description, not implemented.
Save/Continue, mid-scene interruption, low-funds and later-night observations must be scoped
to the actual played row; a successful boot does not prove them for v4. This branch launched
no game or driver. The reported full gate, packet build, staging and boot were the maintainer's.

Earlier feature changes: `patch/digging.py`, unconditional composition in `patch/__init__.py`,
the carrier input in `pack/resources.toml`, both digging test files, README and settings docs.
This follow-up changes the writer registry/audit, native writer-union recipes, three new
composition modules and this record; pinned hint/fairy dependencies were merged as noted above.
No new manifest entry, public option, settings field, version bump, merge to main or push.

## Played results on the shipped flow

**PLAYED, Kareem, 8 December 2026, Longshot 4.0.0, the staged `DIGGING-ALWAYS-B-v4` row, on product
head `fb541689e4650840e0fa09616f1f91e0750ae2aa`** (merged to main in `ccedd4bb`): "worked as expected".
The row's checklist covers Dampé's directions at the tour's start, the first completed paid dig at the
instructed spot giving one rising Piece of Heart, control returning, then Save and Continue and an
ordinary result at another soil. This is the pass on the shipped code; it supersedes the "fresh
four-minute replay remains the maintainer's check" lines above.

The evening before (7 December, Longshot 4.0.0, product head
`8a37683cb3daf04479f7f4764406b60c2595bbfa`) he played the earlier always-on row: "Dampe's text looks
good, understandable, first dig rewarded the HP". The flow's step order and one declaration changed
after that play, which is why the row was repeated on the final head.

Still unplayed on the final flow: a shuffled item at the spot (Boomerang and Megaton Hammer were played
on the earlier fixed-spot flow only), songs and other get presentations, the decline-then-ask-again
path, too few rupees, leaving mid-scene, a later night, and other languages.
