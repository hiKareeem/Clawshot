# Round 29 — private Dampé digging

## Decision and boundary

The maintainer provisionally selected a guaranteed designated soil and a correct visible prize,
subject to Kareem's decision after waking. His requested outcome was a first-try dig and no misleading
Heart Piece appearance. The [small-fixes research](r29-small-fixes.md#8-dampé-digging-research--decision-pending)
is the evidence base. The small-fixes gate candidate stays frozen; this is a separate held branch.

Private Python generator keyword only, default false. No app/CLI option, settings field or settings-string
change. No extra dig checks, arbitrary-first-dig route, attempt counter, pool or logic changes.
A disabled build must have the same complete written tree as the same seed/settings at `75246ac5`.
No game, launcher or viewer is run by this work. All new game behavior remains **built, not played**.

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
common writer's measured formula. No `resources.toml` entry is added for this private full-dump route.

A missing actor/model is a named source/item refusal. Songs currently refuse with their item name:
an ocarina without the song's identifying effect would not be an honest appearance. No silent Heart
Piece substitute is allowed. The existing actual grant policy remains responsible for item credit.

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

## Frozen verification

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

## First dig anywhere

Kareem prefers the **first completed paid dig at any soil**, if it can be made playable and proved;
the fixed spot is the fallback (7 December 2026). This study does **not** establish a safe anywhere
route. No second mode, new keyword, product edit, test, packet or launchable row was added.
This is an evidence blocker, not a claim that a RomFS-only implementation is impossible.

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
- **Any of the three big-hit soils:** these have complete native scene sets, making this the nearest
  structurally prepared extension. It is not built or played and is not a substitute labelled “anywhere.”
- **Existing fixed B:** the only implemented guaranteed route; retained unchanged, still built,
  not played. The earlier boot checks do not prove a completed dig.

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

Two **unstaged, conditional** Longshot 4 checklists are prepared privately, 4 minutes each:

1. First completed paid dig at an identified ordinary patch far from the Hylian Shield grave;
   actual prize presentation/inventory, ordinary repeat, then Save and Continue repeat.
2. Decline extra payment at one patch, accept at a different patch, then leave/re-enter and
   verify ordinary results with no duplicate.

They reuse the provenance-recorded private Royal Tomb baseline, account ending `0001`, slot 03:
child Graveyard B approach, Sun's Song owned, 80 rupees, no clock edit. Walking away from B and
making night count inside the caps. They require an annotated ordinary-soil approach reference,
a reviewed route, approved seed builds, shared revision-3 staging and a maintainer boot check
before being offered to Kareem. No such packet or staging receipt exists.
Drop row 2 first only for triage; decline/re-entry then remain unproved. The different-soil row
does not itself prove the same-soil learned shortcut. Two rows also do not certify all eleven soils,
low funds, mid-dig interruption or a later night.

**Next evidence needed:** establish the native nearest-demo/prop/dug-soil relationship on an
ordinary patch, or validate a complete ordinary-dig handover design without relying on that scene.
The observed row must show the paid patch, any relocation, shovel/prop/camera agreement, wallet
changes, exactly one usable inventory award, cleanup and control return, plus the runtime's
modified-flow/carrier loading evidence. A guessed route and synthetic query results are not proof.
No seed-build GO was requested for an unsupported implementation.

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

### Verification for this study

Only read-only native-data probes and evidence reads ran; both probes exited 0. Source hashes and
decoded evidence remain private. No product/test file changed, so no new test was written or run;
no Ruff, pytest, seed build, gate, sweep, game or launcher ran during the day restriction.
Existing rows and proof files remain untouched.

The inherited default-off proof records **198 baseline and 198 candidate files, no differences**,
against `75246ac5528a0181a1590c83b8284418af9d5fb4`. That proof was run before this study, not
regenerated here; product code has not changed. To compare complete fresh output trees after any
future implementation, set `BASELINE_PACKET` and `CANDIDATE_PACKET` to approved same-seed/settings
builds from the pinned baseline and candidate trees, then run:

```sh
python -c 'import hashlib,os; from pathlib import Path; a,b=(Path(os.environ[n]) for n in ("BASELINE_PACKET","CANDIDATE_PACKET")); h=lambda r:{p.relative_to(r).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in r.rglob("*") if p.is_file()}; x,y=h(a),h(b); d=sorted(k for k in x.keys()|y.keys() if x.get(k)!=y.get(k)); print(len(x),len(y),d); assert x and x==y'
```

This command was **not run** in this study. Do not overwrite the old packets/proofs.
For a future product edit, still to run after the required game-closed/process guard:
scoped Ruff format/lint; synthetic `test_digging.py`, `test_placed_models.py`, `test_gifts.py`
with `--with pytest-xdist pytest -n 2`, one generator worker and dump variables unset; then
`test_digging_dump.py` with the three prescribed dump variables only on that command.
Every seed build, or focused run exceeding two minutes, requires a separate GO.

## State at round close

Built code head remains `7696af46d82c728dd5c02cae680ba72955a91bf7` on `r29/digging`.
This close changes only this record. The fixed-B prototype remains private and default-off;
its earlier disabled-output proof still applies. No anywhere mode or new public/CLI/settings
field, resource-list entry, logic or pool change was added.

Kareem's preference is now first completed paid dig anywhere if playable/provable, with fixed B
as fallback. The [study above](#first-dig-anywhere) could not establish the ordinary-soil native
scene/state contract, so anywhere remains **blocked on evidence**, not built. The three big-hit
soils have scene-complete bindings, but an any-of-three extension is also unbuilt.

| Existing immutable revision-3 row | Human cap | Required focus |
|---|---|---|
| `DIGGING-BOOMERANG-v1` | 4 minutes | Ordinary-soil control, first completed paid B prize, correct appearance/removal, Save/Continue repeat |
| `DIGGING-HAMMER-v1` | 4 minutes | Additional-payment decline, guaranteed B prize on retry, correct appearance/removal, area re-entry repeat |

The maintainer reported that both existing rows booted on **Longshot 4.0.0**, 7 December 2026,
03:16–03:18: private save mounted, `Graveyard_Child` reached, zero crashes and zero player-file
changes. No new human result was supplied to this study. Neither boot proves digging.

Still unproven in game: landmark, modified flow/carrier loading at a dig, completed-payment and
declined-payment retry awards, model/rise/removal, usable single award, native fees/refusals,
Save/Continue/re-entry persistence, interruption and later-night behavior.

Two conditional anywhere checklists total 8 minutes but are **not staged or runnable** and must
not be confused with the existing fixed rows. No new build/test/game result is claimed.
Nothing is release-admitted. Whether any eventual behavior is always-on or public remains undecided.

This close is documentation only; no gates ran. The day restriction prohibited new pytest/builds,
and no unsupported route was implemented merely to produce a test packet.
