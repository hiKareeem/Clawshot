# Tracker encounter and saved story gates

Base: `1a30b6f2`; branch: `r30/tracker-boss-gate`.

## Approved scope

Queen Gohma's heart, boss reward and blue warp must use the generator's combat rule before saved victory.
The closed-forest exit must still wait for actual saved completion. Audit Kakariko's guard gate for the same
self-gating. Tracker only: no generator, placement, game-data, inventory-grant or default changes.

## Repair

- [`tracker_logic.toml`](../../src/clawshot/data/tracker_logic.toml) names the boss encounter as a local
  projection scope. Its saved completion flag and downstream gate remain unchanged.
- [`SeedLogic`](../../src/clawshot/tracker/logic.py) retains a separately named copy of the generator's event
  rule. Direct references inside that encounter may use either the reachable event or saved completion.
  References outside it still require the saved event. Spent fight supplies do not erase a saved victory.
- The original world, rules and event identities are not mutated. Tracker searches, restock explanations,
  vanilla rows and counterfactual saved-event hints use the tracker-local world.
- Kakariko needs no projection: its guard approach is outside the gated region. Both event definitions
  ([Root](../../src/clawshot/data/world/root.toml) and
  [village](../../src/clawshot/data/world/kakariko.toml)) remain saved-only. The path behind the gate,
  Mask Shop access and Richard's quest retain their saved completion requirement.

## Regression scope

[`test_tracker_boss_gate.py`](../../tests/test_tracker_boss_gate.py) uses synthetic saves and the dump-free
world builder, never a player's files or a generated seed. It covers:

- A reachable boss approach with shield, Boomerang, sticks and nuts, without sword or Slingshot.
- Both own rewards and the blue warp before victory, while the closed forest remains closed.
- False, true and missing saved completion; existing downstream hints and conservative unknown gates.
- Missing stun, missing damage, an unreachable arena, and saved victory after supplies are spent.
- The Kakariko guard approach with the letter held, while behind-gate and mask access wait for the saved gate.
- The generator's original combat and downstream reachability remain unchanged.

## Verification

The initial encounter repair used focused synthetic checks only, as recorded below. The later review repair
adds the native path audit; neither phase starts the game or reads player saves. Live UI behavior is unobserved.

### Focused receipt

- Single-worker, BelowNormal/windowless synthetic run: **222 passed in 39.42 s**, no skips.
  `CLAWSHOT_WORKERS=1`, `CLAWSHOT_BYML_BACKEND=python`, all `OOT_*` inputs unset.
  Equivalent repository-relative command:

  ```sh
  PYTHONPATH=src uv run --no-project --with pytest --with pytest-xdist --with zstandard \
    python -B -m pytest -n 1 -m 'not dump' -p no:cacheprovider -q \
    tests/test_tracker_boss_gate.py tests/test_r22_tracker_reports.py \
    tests/test_tracker_logic.py tests/test_tracker_logic_inventory.py \
    tests/test_tracker_restock.py tests/test_tracker_silver_rupees.py \
    tests/test_tracker_sources.py tests/test_tracker_vanilla_rows.py \
    tests/test_tracker_stock.py tests/test_tracker_saves.py
  ```

- Targeted `ruff format --check` on the changed Python files: **2 files already formatted**.
  Targeted `ruff check` on those files: **All checks passed**.
- Initial added fixtures wrongly assumed a swordless prefix could pass Mido on returning, and that the
  Skulltula near the Kakariko guard had no independent night requirement. Current world rules exposed both.
  The corrected regression checks the forest-exit predicate with that exact inventory, preserves the existing
  full-world saved-forest test, and uses the village approach without a night-only check.
- No full suite, dump test, seed generation, native preparation, game, live UI run or lock. No player files read.

## Follow-up: boss reward collection

The same nine sources lacked a read basis: Queen Gohma, King Dodongo, Barinade, Phantom Ganon, Volvagia,
Morpha, Bongo Bongo, Twinrova, and the non-boss reward from Rauru. The generic gift metadata calls these
`more`, while dungeon rewards have their own separate shuffle. Their tracker metadata had no receipt.
Fixed rewards are absent from the spoiler's shuffled placements, so the repair covers both ordinary seed
checks and fixed vanilla rows.

### Native source evidence

Read-only inspection of the supported 1.1.1 event flows, EventSetting and GameDataList identifies:

| Source | Saved receipt (`HavePlayedEvent.` prefix) | Native grant / cut |
|---|---|---|
| Queen Gohma | `Dm_Kokiri_0130` | `Event22`, `C08` |
| King Dodongo | `Dm_DeathMtTrail_0025` | `Event26`, `C01-07` |
| Barinade | `Dm_ZoraFountain_0030` | `Event3`, `C03` |
| Phantom Ganon | `Dm_Awake_Forest_Get` | `.110/Event13`, `EntryPoint0` |
| Volvagia | `Dm_Awake_Fire_Get` | `.110/Event13`, `EntryPoint0` |
| Morpha | `Dm_Awake_Water_Get` | `.110/Event13`, `EntryPoint0` |
| Bongo Bongo | `Dm_Awake_Shadow_Get` | `.110/Event3`, `EntryPoint0` |
| Twinrova | `Dm_Awake_Spirit_Get` | `.110/Event14`, `EntryPoint0` |
| Rauru | `Dm_SageRoom_0005` | `Event48`, `Shine_Get_C18` |

Each receipt has its own EventSetting row and a native saved Bool: default false, reset type 8, save file 0.
The `.110` adult resource names do not suffix the EventSetting/history name. Gohma's heart placement record
and `Dm_Deku_BossOut` are earlier, separate actions; `Dm_Kokiri_0140` is not substituted for the grant scene.
The grant sites agree with the existing [reward catalog](../../src/clawshot/data/dungeon_rewards.toml).
[Reward shuffle](../../src/clawshot/patch/rewards.py) changes only the grant ActorName and Notes TargetID,
not source histories. The initial source inspection did not run these transforms on native data.

The history-at-event-end interpretation is the existing
[native-gift audit](../tracker-auto-checks-audit.md#notes), not a newly observed engine write.
Every added entry remains provisional (`accepted = false`); no in-game acceptance is claimed for these reads.
No game data or decoded trees are included here or in the synthetic fixtures.

### Reader changes and boundaries

- Native source entries live in the existing `gift_rules.toml` `track` convention. The parser permits `more`
  tracking only for the nine catalogued dungeon reward sources. Other held/unadmitted gifts stay unchanged;
  this does not enable them for the generic gift patch or add a saved flag.
- Both shuffled checks and fixed vanilla rows read that source's history, never its item ownership, another
  source's receipt, the boss heart, or the fight-completion gate. No item, inventory count or logic event is granted.
- True is collected with basis `track`; false is open; absent/wrong-typed fields remain unknown. Provisional
  false/unknown reads keep manual marks; true clears their displayed mark. Receipt changes are read on every
  save poll even if inventory and the cached reachability search are unchanged.
- The existing same-generator-version gate is retained, not relaxed: older seeds keep their previous reads;
  current-version in-logic/vanilla rows remain unavailable for them.
- Synthetic regressions cover all nine sources with reward shuffle off and on, early Gohma/heart completion,
  missing and wrong-typed fields, no save, ownership without source completion, and unchanged inventory.
  Fixed-row visibility still follows the existing logic-relevance filter. Defaults omit the fixed Bongo Bongo,
  Twinrova and Rauru rewards; they have no listing to collect there. The all-nine OFF/ON regression uses the
  existing reward-count bridge to make every source relevant, with a separate Defaults Gohma regression.

### Initial follow-up verification

- **382 passed in 50.17 s**, single-worker (`-n 1`), BelowNormal/windowless, `CLAWSHOT_WORKERS=1`,
  Python BYML backend, all `OOT_*` test inputs unset. No skips.
  The focused run covered the previous tracker gate/caller files plus `test_tracker_boss_rewards.py`,
  `test_tracker_state.py`, `test_tracker_track.py`, `test_tracker_marks.py`, `test_tracker_audit.py`,
  `test_tracker_logic_data.py` and `test_gifts.py`.
- Scoped Ruff formatting: **7 files already formatted**. Scoped Ruff lint: **All checks passed**.
- The first added all-nine fixed-source fixture exposed three legitimately omitted default rows, not a failed
  receipt read. Existing visibility was retained; the reward-count context and extra Defaults Gohma case passed.
- No dump-tier or native patch/compile check, seed generation, game, staging, gate lock or live-save access.
  The source-history flags are statically audited and synthetic-reader tested, not newly played.

## Native audit review repair

The path-audit fixture now partitions the tracked checks by the existing dungeon-reward catalog.
The nine reward slots use the real `rewards.transform` with a different legal reward actor at each source;
all ordinary tracked gifts still use `gifts.plan`. All tracked receipts remain in the unchanged path/cut
checker. This does not admit dungeon rewards to the generic gift writer or alter a production grant.

The gift metadata regression again requires citations for every entry, grouped by class: ordinary entries
cite the original native-gift audit, while the nine reward entries cite this round's source record.
Played/provisional assertions, world identities and failed-audit exclusions are retained; no fixed count
is reintroduced.

### Review repair verification

- Scoped Ruff format check: **two files already formatted**; scoped Ruff lint: **All checks passed**.
- Focused synthetic `tests/test_gifts.py`: **57 passed in 2.89 seconds**, including grouped audit citations
  and the unchanged rejection of unadmitted ordinary gift swaps.
- Requested dump `tests/test_track_paths_dump.py`: **1 passed in 20.57 seconds**, auditing all 60 tracked
  receipts, including all nine reward sources with their real reward substitutions and original grant cuts.
  Both runs used `-n 2` and `CLAWSHOT_WORKERS=1`; the dump run had all three dump inputs set.
- The native run held the shared lock and released it with zero game processes. No full suite, seed
  generation, staging, game, release gate or player-save access. Native data was read only; flow transforms
  were checked in memory, not installed. Actual in-game receipt timing remains provisional.
