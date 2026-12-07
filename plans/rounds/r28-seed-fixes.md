# Round 28 — seed-building fixes

## Scope and decisions

cs28b, from `e937a046bdfb5bd8eb68c735c9828a0d25864e20` (0.3.7).
**Decision — Kareem, 2026-12-06: "yeah leave it as is".** He chose option A: retain the current fill and
`FILL_ATTEMPTS = 10`. No fill ordering, restrictions, world logic or placements change on this track.
The measured retry counts and seed 25008038's cross-stage bootstrap cause below remain as observed.

Premise corrections:

- `FILL_ATTEMPTS` is ten; every completed `generate` call passes `check_beatable` before returning. The
  beatability failure itself is outside the retry loop. This proves the model, not played beatability.
- Sweep rows contain attempts, placements and spheres, **not failure messages**. The supplied
  `clawshot_first_failures.py --rows` reader **generates the retried seeds again**; it is not a read-only
  failure-log reader. Existing first-failure receipts were read without regeneration.
- The CLI already excludes SilverRupee in explicit `--shuffle` choices. Its CS1 decoder previously accepted
  it through `Settings`; the CLI takes a settings string, not a JSON/TOML settings-file path.
- This track file did not exist at round start.

## 1. Stored fill measurements

Source: the supplied round-27 batch-3 `sweep-*/sweep-rows.jsonl` receipts, read only. `main` arms are the
0.3.6 baseline; `batch` arms include the phase-2 world-pickup expansion released in 0.3.7. Entrances-on
means the experimental paired Forest/Fire recipe, not a second measurement of the option-off recipe.
The interrupted arm overlaps the completed entrance arm: do not sum them as independent seeds.

Distribution notation: `attempts: number of seeds`. All rows below succeeded; none exhausted ten attempts.

| Stored arm | Recipe | Seeds | Retried | Attempt distribution | Maximum | Attempts still available at success |
|---|---|---:|---:|---|---:|---:|
| batch | Broad | 200 | 0 | 1:200 | 1 | 9 |
| batch | Defaults | 50 | 0 | 1:50 | 1 | 9 |
| batch | QoL | 200 | 0 | 1:200 | 1 | 9 |
| batch | Recommended | 50 | 3 | 1:47, 2:1, 3:2 | 3 | 7 |
| batch, entrances on | Broad | 200 | 0 | 1:200 | 1 | 9 |
| batch, entrances on | Defaults | 50 | 4 | 1:46, 2:4 | 2 | 8 |
| batch, entrances on | Recommended | 50 | 7 | 1:43, 2:5, 3:2 | 3 | 7 |
| interrupted batch, entrances on | Broad | 200 | 0 | 1:200 | 1 | 9 |
| interrupted batch, entrances on | Defaults | 50 | 4 | 1:46, 2:4 | 2 | 8 |
| interrupted batch, entrances on | Recommended | 25 | 2 | 1:23, 2:1, 3:1 | 3 | 7 |
| main | Broad | 200 | 0 | 1:200 | 1 | 9 |
| main | Defaults | 50 | 0 | 1:50 | 1 | 9 |
| main | QoL | 200 | 1 | 1:199, 2:1 | 2 | 8 |
| main | Recommended | 50 | 0 | 1:50 | 1 | 9 |
| main, entrances on | Broad | 200 | 0 | 1:200 | 1 | 9 |
| main, entrances on | Defaults | 50 | 4 | 1:46, 2:4 | 2 | 8 |
| main, entrances on | Recommended | 50 | 5 | 1:45, 2:4, 3:1 | 3 | 7 |

Thus the option-off Recommended sample went from zero to three retried seeds (6%); maximum three attempts,
not close to exhaustion. The entrance sample went from five to seven. This is a sample, not a bound on future seeds.
The baseline QoL retry disappeared in the new sample; the premise is not a claim of universal worsening.


From the same stored `seconds` measurements, the 47 first-attempt Recommended seeds took a median
**9.578 seconds**. The three retried seeds took **10.765**, **12.094** and **13.625 seconds** respectively:
about 1.2–4.0 seconds above that median, not a controlled per-seed retry-cost benchmark. Claude recommended
**A: retain the current fill**, because this measured difference did not justify rollback machinery in the fill.
Kareem accepted A in the decision above.

### Every distinct recorded first failure

The stored batch and entrance first-failure receipts reran the failed attempts and reported matching sweep
attempt counts. Below, **first** counts only the first failed attempt of a seed; **all** also counts its later
failed attempts. This distinction matters for the three-attempt seeds. Every message is `FillError: <stage>:
no reachable location for <item> (<allowed> allowed of <left> left; <other> other items left to place;
<reachable> empty locations reachable)`.

| Arm | Recipe | Stage | Item | allowed / left / other / reachable | First | All |
|---|---|---|---|---|---:|---:|
| batch | Recommended | BossHeart | Kokiri Sword | 7 / 7 / 6 / 0 | 1 | 1 |
| batch | Recommended | BossHeart | Kokiri Sword | 8 / 8 / 7 / 0 | 1 | 1 |
| batch | Recommended | BossHeart | Kokiri Sword | 4 / 4 / 3 / 0 | 0 | 1 |
| batch | Recommended | progression | Kokiri Sword | 93 / 94 / 8 / 0 | 1 | 1 |
| batch | Recommended | BossHeart | Kokiri Sword | 5 / 5 / 4 / 0 | 0 | 1 |
| batch, entrances on | Defaults | dungeon | Compass (Forest Temple) | 4 / 106 / 1 / 19 | 1 | 1 |
| batch, entrances on | Defaults | dungeon | Map (Forest Temple) | 4 / 106 / 1 / 22 | 1 | 1 |
| batch, entrances on | Defaults | dungeon | Compass (Forest Temple) | 6 / 106 / 1 / 19 | 1 | 1 |
| batch, entrances on | Defaults | dungeon | Map (Forest Temple) | 4 / 106 / 1 / 20 | 1 | 1 |
| batch, entrances on | Recommended | BossHeart | Kokiri Sword | 7 / 7 / 6 / 0 | 1 | 1 |
| batch, entrances on | Recommended | BossHeart | Kokiri Sword | 8 / 8 / 7 / 0 | 1 | 1 |
| batch, entrances on | Recommended | dungeon | Map (Forest Temple) | 5 / 242 / 1 / 100 | 0 | 1 |
| batch, entrances on | Recommended | dungeon | Compass (Forest Temple) | 5 / 242 / 1 / 103 | 1 | 1 |
| batch, entrances on | Recommended | dungeon | Compass (Forest Temple) | 5 / 242 / 1 / 101 | 1 | 1 |
| batch, entrances on | Recommended | dungeon | Compass (Forest Temple) | 2 / 242 / 1 / 100 | 1 | 1 |
| batch, entrances on | Recommended | progression | Kokiri Sword | 93 / 94 / 8 / 0 | 1 | 1 |
| batch, entrances on | Recommended | BossHeart | Kokiri Sword | 5 / 5 / 4 / 0 | 0 | 1 |
| batch, entrances on | Recommended | dungeon | Map (Forest Temple) | 5 / 242 / 1 / 101 | 1 | 1 |

Zero-retry recipes have no first-failure message. The interrupted arm has no separate first-failure receipt;
its overlapping rows have the same attempt counts as the completed arm. No baseline first-failure receipt was
supplied: the main QoL and entrance failure messages cannot be recovered from their rows, and running the current
reader on current code would not certify the old code's errors. No message is inferred from attempt counts.

### Cause A: boss-heart palette bootstrap

In [`fill.py`](../../src/clawshot/generate/fill.py), `fill` shuffles the pool, places own-dungeon items and
the adult-return kit, then calls `_fill_palettes` **before** type-held and ordinary progression. The palette
selects a fixed number of fitting pool copies, not a reachability-compatible subset. The newly admitted Sword
can be among those copies. `_fill_restrictive` removes the current item from assumed inventory; the closed
forest cannot supply access to a boss heart without that sword. All candidate boss hearts are allowed but
none reachable. Its `_swap` only considers locations filled by that same call: it cannot exchange the sword
with an early chest. This correctly refuses an attempt instead of emitting a sword-locked seed.

### Cause B: progression bootstrap slots consumed by earlier stages

A single private diagnostic reproduced the exact stored first failure with seed **25008038**, Recommended,
forest closed, every other setting at Defaults, and `generate(..., attempts=1)` after the canonical native
pool preparation. The only requested override is
`shuffle = ["Chest", "Shop", "Gift", "Scrub", "BossHeart"]`. This is the **smallest seed observed for this
message in the supplied sweeps**, not a proof that no smaller integer reproduces it. No seed-number search ran.

Printed failure values: Sword current; eight remaining items (Iron Boots and seven heart copies); no empty
reachable slot; swaps already displaced both Sword and Deku Shield twice. The five early chests are occupied:
Wallet and Scale from type-held, plus Quiver and two Hookshot copies from the adult-return kit. The latter
stage places adult-accessible chests, not exclusively adult-only ones unless the family is in `bypass`.
Progression's safe swap cannot use any of these earlier-stage placements. Its accessible scrub has a shield;
the same-call sword/shield exchanges reach their two-displacements-per-name cap without recovering an early
chest. This is a **cross-stage bootstrap capacity failure**, not a separate unmodelled sword requirement.
No restriction was relaxed and no attempt was forced to pass.

The additional entrance failures are own-dungeon Forest map/compass reachability after paired mouths;
they are separate from the boss-heart cause and remain recorded here.

### Resolved options — A selected; B and C not built

Option A is the final decision. cs28b originally proposed B; Claude recommended A.
**Options B and C were not built, and no placement-changing fill work or comparison gate is authorized.**

| Option | What changes | First-attempt successes | Comparison gate and estimated lock time | Risk |
|---|---|---|---|---|
| A. Retain current fill and ten attempts | Nothing; report the measured 6% Recommended retry rate | Identical | No new fill comparison needed | More work per retried seed; a future seed may exhaust ten; observed maximum three is not a guarantee |
| B. Failure-only transactional stage retry | Retry the palette locally on palette failure; on progression failure retry the suffix beginning after the return kit, restoring placements, pool and locations before refilling palettes/type-held/progression | Identical: the successful first path and RNG consumption stay untouched; retried seeds may differ | First the three observed option-off Recommended retry seeds, then 50 Recommended off and 50 paired, and existing Broad/Defaults/QoL comparison arms; approximately 25–35 minutes using compatible stored baselines | Rollback correctness and hidden nested-attempt cost; return-kit occupancy may still starve bootstrap, so retain bounded whole-fill fallback and beatability; measure total failures/time, not only top-level attempts |
| C. Change first-pass order/reserve | Reserve reachable bootstrap capacity across stages, or place bootstrap progression before palette selection | Not guaranteed equal, even for seeds that never retried | Same complete four-recipe off plus three-recipe paired arms, both baseline and candidate, about 50–65 minutes | Broad deterministic placement change; must preserve return-kit, own-dungeon, palette and chest-capacity invariants; a sword-only exception would be a symptom fix |

The B/C comparison estimates are retained as historical proposals, not scheduled work.
Time estimates are **inferences**, not benchmark results. Stored candidate option-off work summed to about
98 worker-minutes and paired to 54; six workers gave ideal sweep floors around 16 and 9 minutes. A one-sided
comparison against compatible stored rows would avoid doubling baseline work; recipe files, seed ranges and
native preparation would have to match. No B/C implementation or gate followed Kareem's decision.
Sweep ranges: Broad and QoL 25008000–25008199; Defaults and Recommended 25008000–25008049.
The three option-off Recommended diagnostic seeds are 25008003, 25008004 and 25008038.


## 2. Settings inventory and boundary tightening

Sources: [`Settings`](../../src/clawshot/generate/fill.py),
[CLI parser](../../src/clawshot/__main__.py), [app schema](../../src/clawshot/app/schema.py),
[app metadata](../../src/clawshot/app/settings.toml), [shared policy](../../src/clawshot/settings.py),
[defaults/catalogue](../../src/clawshot/data/settings.toml).

### Public values: no discrepancy

| Field(s) | Generator and app values |
|---|---|
| shuffle | Chest, Shop, Gift, Scrub, BossHeart, Freestanding, Token, Rupee |
| dungeon_items | own_dungeon, anywhere, all_anywhere |
| shuffle_hideout_keys, shuffle_100_token_reward, dungeon_rewards, shuffle_master_sword | false / true, with existing prerequisites |
| bridge / bridge_count | vanilla:0; stones:0–3; medallions:0–6; rewards:0–9; tokens:0–100 |
| trials_count; dungeon_entrances | 0–6; off / paired |
| songs; forest; door_of_time | song / anywhere; closed / closed_deku / open; closed / song_only / open |
| gerudo_fortress; big_poe_count | normal / fast; 1–9 |
| shop_prices; shop_slots | vanilla / affordable; 0–8 |
| scrub_prices; scrub_price | vanilla / fixed; 0–1000 |
| cheap_deku_shield, skip_saria_farewell, event_item_models, starting_full_wallet | false / true |
| hints; hint_distribution | always / mask; balanced / strong / very_strong / useless |
| fast_start | any subset of intro, saria, deku_tree, kaepora |
| starting_items; starting_hearts | shared starting.CHOICES; 0–17 extra hearts |
| excluded_locations | selected world's location names, validated by prepare/exclusion checks |
| areas, goal | advanced area names and nullable rule text, existing slice validation |
| logic | advanced JSON object, native values checked by the same validate_logic_overrides in app, CLI and make_seed |
| item_location_types, exclusive_location_types, location_type_items | advanced mappings/list, offered as JSON by app; not hidden options |

### Accepted but not offered as ordinary app choices

| Value | Classification | Evidence / action |
|---|---|---|
| shuffle NPC, Song, Cutscene, Boss | Internal and tested — keep | gifts.seed_setup expands Gift to these; effective recipe replay and focused fill tests use them. App normalizes the complete expansion back to Gift. Partial expansions remain internal recipes, not new public controls. |
| shuffle Missable | Internal and tested — keep | synthetic placement-policy tests prove progression/song/ocarina exclusion; no bundled live source uses it |
| shuffle SilverRupee | Unsupported — refuse | no public shuffle/patch adapter; its tracker test deliberately exercises a formerly constructible unsupported recipe, not a supported native seed |
| shuffle Beehive, Collectable, Crate, FlyingPot, GrottoScrub, GS Token, HintStone, MaskShop, Pot, RupeeTower, SmallCrate, Wonderitem | Unsupported — refuse | other bundled world types; not public shuffle families and no supported native shuffle preparation. GS Token is not the admitted Token adapter. |
| arbitrary unknown shuffle names, including empty string | Unsupported — refuse | previously silently selected no sources |
| shuffle DungeonReward | Unsupported direct selector — refuse | rewards use the separate dungeon_rewards switch; key-source and SwordPedestal direct selectors already have their own refusals |
| fast_start mido, forest_exit | Internal and tested — keep | existing aliases normalize to forest open / closed_deku before serialization |
| unknown fast_start names | Unsupported — refuse | no declaration in the canonical fast_start.toml setting table; native gamedata selection already refused them later |
| skippable_story=false | Internal compatibility — keep | retired hidden app row and old off-valued strings; true already refused |
| logic age_return_guarantee false/true; keysanity false/true | Internal and tested — keep | explicit shared allowlist, advanced app JSON; no dedicated switch |
| logic open_forest closed/closed_deku/open; skip_mido false/true; door_of_time closed/song_only/open | Internal and tested — keep | derived from matching physical setting; mismatches refused in prepare |
| logic age_return_fill_inventory / age_return_fill_families | Internal and tested — keep | effective recipes; regenerated from selected door mode where source tables exist, otherwise shared source-mode/default comparison |
| unchanged value of any bundled settings/tricks/flags key | Internal and tested — keep | shared validator accepts exact JSON equality with world default; not an unsupported non-default access mode |

The two public boolean logic switches are free_time_travel and bombs_without_bracelet. All other logic
keys/values still pass the same native policy as before. Unknown/non-default unpaired overrides are already
refused by CLI, app and make_seed; standalone logic-model APIs and the codec remain generic for logic JSON.
There is no app-vs-CLI logic-policy gap to fix. JSON advanced restriction values are offered by the app, not
silently classified as unsupported. No uncertain new option is refused.

### Implementation and compatibility argument

The one shared native boundary is `patch.make_seed`, which calls `validate_generation_settings`.
`Settings`, CS1 decoding, `prepare` and standalone `generate`/`from_placements` remain generic for
research and the tracker. This is the orchestrator's reversible boundary decision, not Kareem's.
A fixed supported shuffle namespace includes the eight public kinds plus the five evidenced internal kinds.
Fast-start names come from the existing canonical data file, not a second list. Invalid values name themselves
and say `is not a supported option`. Existing key-source/pedestal prerequisite errors remain unchanged.

For accepted app recipes the added loops only check membership: they assign no fields, consume no random
numbers, change no iterable order and touch no native pool, fill or writer path. The old normalization,
serialization, `prepare`, RNG construction and placement algorithms therefore receive the same values.
Gift's derived native kinds and legacy forest aliases remain admitted. Consequently **no seed the app could
make changes placements or files** by this tightening; this is a code-path argument, not a completed sweep.

Small confirmation proposal: compare private seeds 25008000 and 25008038 in Broad, Defaults, Recommended and
QoL, plus the paired Broad/Defaults/Recommended counterparts (14 rows), against the compatible stored batch
rows. Include exact placements, shuffled names, spheres and attempt counts. Approximately 1–2 lock minutes
at six workers plus canonical recipe setup [inference]; needs orchestrator GO. No placement comparison has run.

The existing shuffled-silver tracker fallback test is deliberately retained, unchanged. Older or hand-written
unsupported recipes can still be opened and their logic inspected; they cannot be used to make a new seed.
The orchestrator explicitly rejected the earlier proposal to tighten Settings construction itself.
The orchestrator authorized exactly the import and early call in `patch/__init__.py`; no other patch-file
lines change. The tracker fallback test stays intact.
The first wider check printed a synthetic `GrottoScrub` standalone-fill case: its placement-predicate
coverage is valid research, not proof of a native shuffle adapter. Redundant policy calls in standalone
generation were removed; the native refusal remains at the one app/CLI entry, before source reads.
No tracker or existing synthetic test was weakened or removed.



## Verification and handoff

Final checks after the last product/test edit:

- Scoped `uv run --frozen ruff format --check` on the three changed Python files: **3 files already formatted**.
- Scoped `uv run --frozen ruff check` on the same files: **all checks passed**.
- `uv run --frozen python -c "import clawshot.patch, clawshot.generate"`: **passed**, no import cycle.
- Focused synthetic command below: **367 passed in 52.37 seconds**. All three dump variables unset,
  `CLAWSHOT_WORKERS=1`, windowless BelowNormal process, two pytest workers, fresh successful game-process check.

```sh
uv run --with pytest-xdist pytest -n 2 -q -x --tb=short \
  tests/test_settings.py tests/test_settings_forest.py \
  tests/test_app_schema.py tests/test_app_carryover.py tests/test_fill.py \
  tests/test_ocarina_song_limits.py tests/test_settings_songs.py \
  tests/test_tracker_silver_rupees.py tests/test_generate.py \
  tests/test_from_placements.py tests/test_app.py \
  tests/test_settings_native_logic.py::test_new_imported_oot_key_is_not_implicitly_supported \
  tests/test_settings_native_logic.py::test_integer_values_do_not_impersonate_supported_booleans
```

Twenty new parameter cases cover sixteen unsupported native shuffle selectors, three unknown-skip/alias
combinations, and the SilverRupee refusal before any census read or patch callback. The settings tests decode
the unsupported CS1 first, proving that refusal is deferred to native creation. Existing generic tracker,
GrottoScrub synthetic fill, Gift expansion, forest aliases, supported settings and app worker tests pass.

The initial broader focused run timed out at 120 seconds with one failure marker but no completed summary.
Diagnostic runs printed the GrottoScrub failure and its Settings/spec values (1 failed, 933 passed before
stopping), which exposed the redundant standalone boundary. That cause was corrected, and its unchanged
test file is included in the final green run. The full native-logic parameter matrix was not rerun after the
last change; representative native-logic checks above were. No failed assertion was deleted or weakened.

**Not run:** full synthetic suite, dump suite, sweep, 14-row native placement comparison, or game play.
No first-failure reader rerun: stored receipts remain current as checked below. No game, launcher or viewer
was started; no game folder was written; no resource manifest entry was added.

Part 1 is **closed, report-only: option A selected by Kareem**. Ten attempts and the existing fill remain.
Part 2 is automated boundary validation, **built, not played**; no changed game behavior or played compatibility
is claimed. Requested play rows: **none, 0 minutes**. Native placement equality follows the code-path argument
above; the proposed 14-row settings-boundary comparison is unrun.

Receipt currency: the batch gate names `23f4fe13c4e5b4dca94d4c4d43737206074048ca`.
`git log --oneline 23f4fe13c4e5b4dca94d4c4d43737206074048ca..main -- src/clawshot/generate src/clawshot/data/world`
returned no commits. Under the orchestrator's correction, the stored first-failure receipts are current and
no first-failure rerun is needed.

## Review follow-up

Public shuffle kinds remain explicit in the generator. Two contract cases compare **both directions**
between the native admission set (minus its documented internal kinds), the app's actual schema choices,
and the app's metadata choices. They also pass every offered shuffle and fast-start choice through
`validate_generation_settings`. An addition in only one list therefore fails; internal Gift-expansion,
Missable and forest-alias names remain intentionally separate. No product or fill code changes in this follow-up.

### Pasting an unsupported settings string

Code-path evidence, not a browser play check: for a well-formed **current-version** player string containing
`shuffle = ["Chest", "SilverRupee"]`, the app refuses it **before native generation**:

1. Settings **Apply** calls `applyString` in [app.js](../../src/clawshot/ui/static/app.js), posting
   `import-settings`. [The server](../../src/clawshot/ui/server.py) calls
   [`import_settings`](../../src/clawshot/app/sharing.py).
2. The version prefix is checked first; CS1 decoding itself still permits the research/tracker recipe.
   [`schema.validate`](../../src/clawshot/app/schema.py) then calls `validate_value` on `shuffle`.
   Its multi-choice membership check is the **first unsupported-kind refusal**, not `patch.make_seed`.
3. The server returns HTTP 400 with that ValueError as `error`; the frontend `api` throws its text.
   `applyString` passes it to `error`, which renders the visible alert with `textContent`:

   ```text
   What to shuffle must select from ['Chest', 'Shop', 'Gift', 'Scrub', 'BossHeart', 'Freestanding', 'Token', 'Rupee']
   ```

   **Generate seed** remains disabled because Apply set `valid=false`; rejected values are not loaded into
   the controls. This earlier app wording lists supported choices, unlike the native guard's value-naming error.

**Enter a shared seed** uses the same importer and refusal, displaying the same message in `shared-error`;
the dialog stays open and the previously selected recipe is not replaced. A bare CS1 without the player
version prefix is refused earlier with `Paste the whole settings string copied from Clawshot, including its version.`
A different-version player string is likewise refused by the version check before kind validation.

### Follow-up verification

After the last test edit, with the same windowless BelowNormal/game-check/worker/dump-variable guards:
`uv run --with pytest-xdist pytest -n 2 -q -x --tb=short tests/test_settings.py tests/test_app_schema.py`
reported **129 passed in 35.89 seconds**, including both new drift cases.
Scoped Ruff format and lint on `generate/fill.py`, `patch/__init__.py` and `tests/test_settings.py` passed
(`3 files already formatted`, `All checks passed!`). No product code changed in this follow-up.
No full/dump gates, placement comparison or game play was run. Part 1 is closed under Kareem's option A decision.

### Decision closure

This closure changes only this round record. No source or tests changed; no tests, seed build, game or gate
was run for the docs-only closure.
