# Round 27: saved-inventory tracker corrections

## Scope and decisions

Base: `34596dde8046f2d0c4e4912d879a41a03d2378b0` (gate candidate).
Tracker only: no generator, world definitions, fill, patch output, resource list or seed contents change.
The supplied round brief is the scope authority; the round overview was absent at this base.

**Kareem, 2026-12-03:** the tracker should count a child's Goron's Bracelet actually held, wherever
it came from. The generator deliberately keeps its Darunia-source rule
([progressive exception](r14-progressive.md#approved-child-strength-exception-and-e-dependency)).

cs27b's engineering choice: read the child actor's stock separately from the highest strength tier.
Adult Silver/Golden Gauntlets cannot supply a missing child Bracelet. Keep source provenance separate
from usable inventory, so owning a copy does not falsely complete Darunia's gift. The existing
**Empty bonus** inference remains reversible; the saved gift flag still proves actual completion.

The check details show **Tracker adjustment** only for an age whose reachable route needs this
held-item exception. Proposed and implemented wording:

> Your save holds the child's Goron's Bracelet, so the tracker counts child strength wherever you
> found it. The seed's own logic relies only on Darunia's gift, not an early chest copy.

No setting and no **Needs a source** marker for an item already held. A counterfactual search without
that extra credit determines which routes need the note; the normal search still uses the unchanged
seed-world helper. Explanation caching includes provenance, so recording the native gift removes the
note even when the held inventory has not otherwise changed. Built, not played.

### Strength mirrors audited

- [Tracker mapping](../../src/clawshot/data/tracker_logic.toml): highest-tier progressive strength,
  exact child stock, and the separate Darunia cutscene story grant.
- [Inventory/search and vanilla rows](../../src/clawshot/tracker/logic.py): all rules consume the same
  credited inventory; the vanilla source row keeps its source completion instead of equating a copy
  with the gift. This covers the strength helper's dependent bomb/bomb-flower routes as well.
- [Saved equipment display](../../src/clawshot/tracker/state.py): highest held tier is presentation,
  not evidence that every lower actor is owned. Its existing reader is unchanged.
- [Details renderer](../../src/clawshot/ui/static/tracker.js) and
  [player guide](../../docs/tracker.md): remove the old tracker-only Darunia restriction; distinguish
  the new adjustment from assumed resource sources. Updated inventory/mapping assertions and added
  reachability, provenance-cache, vanilla-bonus and renderer edge cases.
- [World helper](../../src/clawshot/data/world/world.toml) and
  [progressive source policy](r14-progressive.md): read only, not changed or copied into a second rule.

## Temple of Time pedestal

The name catalogue already identifies **Master Sword Pedestal** as **Temple of Time Pedestal**
([catalogue](../../src/clawshot/data/location_names.toml)). This is not a renamed or unknown check.
[The existing sword transform](../../src/clawshot/generate/swords.py) injects the location only when
Master Sword shuffle is enabled. The tracker's former display index built the raw world without that
transform, so **every seed shuffling this check** got the false missing-world warning and **Other** area.

The tracker index now uses that existing transform to obtain the real region, area and type. It
prepares no seed and changes no generator definitions. The pedestal groups under **Temple of Time**;
no collection adapter is added. Genuine unknown checks still use **Other** and its warning. Genuine
version/world mismatches still disable in-logic while inventory tracking continues. A different
installed generator version still produces its separate, valid compatibility warning.

## Checks moving out of logic

### Six-slot comparison (private input; public aggregates only)

A single-process, read-only analysis read only the authorized copied seed and its six saves, never
the player's original folders. It reconstructed `SeedLogic` and the saved inventories, without seed
generation, placed-item collection, manual marks from other folders, or timing runs. Private scripts,
check identifiers, state details and comparison output stay outside this repository.
These are **pre-fix gate-base tracker** counts, captured before the held-Bracelet correction, not
post-fix totals. They isolate the available save-to-save evidence for the reported fluctuations.

| Snapshot | Open shuffled checks | Child in logic | Adult in logic | Either in logic |
|---|---:|---:|---:|---:|
| A | 428 | 52 | 39 | 70 |
| B | 429 | 52 | 40 | 71 |
| C | 429 | 52 | 40 | 71 |
| D | 428 | 52 | 39 | 70 |
| E | 430 | 52 | 41 | 72 |
| F | 429 | 52 | 40 | 71 |

All 15 pairwise comparisons: **zero reachability flips among checks open in both snapshots**, for
child, adult and either age. Differences in displayed open/in-logic totals are completed checks
leaving the open set, not another open check becoming unreachable. Replacing the zero-rupee budget
with 200 rupees alone changed **zero** open checks in this seed. This is not evidence against the
reported unsaved observations; these six snapshots simply do not capture them. They cannot establish
which unsaved input changed. No placed rewards or check identities are published.

### Initial restock proposal — approved and superseded below

cs27b proposed separating reachable saved stock, reachable replenishment and missing progression.
Kareem subsequently approved supplies tracking and the single-diamond design recorded below.
The following sensitivity audit records the original gate-base behaviour, before the supplies follow-up.

### Inputs that can remove reachability without permanent progression loss

These are gate-base code paths, not a reconstruction of an unsaved play session. At that base a check closed
when the depleted input was necessary and no other route or derived supply covered it.

| Input | How normal use can remove credit | Exact read / rule |
|---|---|---|
| Saved rupees | Spending removes synthesized **vanilla** shop purchases above the current balance, which can close downstream checks needing their stock. Earning rupees restores affordability. | `tracker/state.py:95-99`; `tracker/logic.py:697-741,745-760`. The maximum native price across physical copies is used, not the cheapest copy. |
| Deku Sticks | Last stick consumed/broken removes the held `Buy Deku Stick (1)` grant unless a reachable drop/purchase supplies it. Acquisition history is deliberately insufficient. | `data/tracker_logic.toml:313-320`; `tracker/logic.py:307-312`; `data/world/helpers.toml:29`. |
| Deku Nuts | Last nut used removes the held `Buy Deku Nut (5)` grant unless a reachable drop/purchase supplies it. | `data/tracker_logic.toml:322-324`; `tracker/logic.py:307-312`; `data/world/helpers.toml:28`. |
| Magic Beans | Planting lowers held stock; crossing below the modeled count of 10 removes `can_plant_bean`, even though an already planted patch remains in the game. Tracker inventory does not read planted-patch history. | `data/tracker_logic.toml:133-136`; `tracker/logic.py:302-305`; `data/world/helpers.toml:55`; `tracker/state.py:163`. A finite seller is not a guaranteed repeatable restock; do not simply latch the former count. |
| Giant's Knife | Breaking it removes the intact-knife grant; the broken-knife tile grants no equivalent capability. A replacement restores it. The normal sign-solution attack rule can depend on it if no alternative weapon is held; an enabled glitch helper also reads it. | `data/tracker_logic.toml:147-148`; `tracker/state.py:166-167`; `data/world/remake/extra_goron_city.toml:25`; `data/world/helpers.toml:182`. |
| Goron/Zora Tunic stock — conditional inference | Both are held-only, unlike shields. **If** the remake permits tunic theft/recovery that lowers this saved stock, a check relying on its tunic can close and reopen. No remake theft/recovery receipt was found; this is a sensitivity, not a claimed observed normal-play cause. | `data/tracker_logic.toml:165-169`; `tracker/state.py:175-176`; `data/world/helpers.toml:19-20`. |

All source paths in this table are relative to `src/clawshot/`. Ordinary permanent equipment,
upgrade tiers, songs, rewards, token count and heart/magic **capacity** have no identified
normal-play decrease path in the audited mapping. A hypothetical lost stock could matter, but no
unobserved equipment-loss mechanic is asserted.

Important non-causes and limits:

- **Ordinary bottle contents:** not mapped to held logic resources. Every owned non-letter slot is
  one `Bottle`; drinking/releasing/catching ordinary contents does not change that. Ruto's Letter
  keeps acquired-once credit and delivery frees the slot, increasing bottle credit, not decreasing it:
  `tracker/logic.py:314-323`, `data/tracker_logic.toml:252-258,492-503`.
- **Ammo, current MP, current life:** ammo count badges do not determine weapon/bag ownership;
  current MP/life are not logic inputs. Magic capacity and maximum hearts count:
  `tracker/state.py:101-119,367-383,426-436`, `data/tracker_logic.toml:32-52,260-266`.
- **Shields, trades, masks, Bombchus:** acquired-once credit survives consumption/loss or hand-in;
  Bombchus still need the Bomb Bag: `data/tracker_logic.toml:57-96,126-131,153-163`,
  `tracker/logic.py:284-305`. Spent dungeon keys use the found total, not held keys:
  `tracker/state.py:453-455`, `tracker/logic.py:343-356`.
- **Shop money versus wallet:** the current-rupee filter applies only to the tracker's synthesized
  unshuffled-shop sources. Shuffled shelves and ordinary paid-check rules still use their modeled
  wallet-capacity requirements, not current rupees (`world/shops.py:55-59,75-91`). Missing saved rupees
  retain the existing capacity-only fallback; they are not interpreted as a zero balance.
- **Age and completion:** Follow save changes which already-computed age column is displayed, not
  the search inventory (`tracker/logic.py:590-595,806-810,887-892`;
  `ui/static/tracker.js:450-467`). A natural age change can therefore change the visible verdict
  under Follow save without any resource loss. Saved story/silver clears are persistent progress;
  marks/skips/collection remove rows from the open set rather than changing a remaining row's logic.


## Save-unreadable collection kinds — note only

`tracker/seeds.py:351-396` classifies records; `tracker/state.py:503-526` reads them.
An unknown check is not proof the save has no useful field: some fields exist but lack a
source-grant equivalence audit. No collection adapter or save/seed patch is added here.

| Kind | Why the tracker cannot establish collection | Does a candidate saved record exist? |
|---|---|---|
| Shop shelves / mask loans | Native shelves restock; current adapters have no permanent purchase receipt. Selection and item-ownership fields are not per-source proof. | No audited native receipt. Shop UI fields are unsaved; the saved shield-selection Bool also records refusals ([shop evidence](r25-shops.md#stock-and-permanent-collection)). A new receipt would change seed output and is out of scope. |
| Eight boss dungeon rewards (not boss hearts) | Class `more` gifts have no audited flag adapter; the gift loader also rejects `track` on this class. Defeat, heart, warp and reward grant are separate operations. | Yes: all eight `HavePlayedEvent.<grant flow>` Bools are present in all six copied saves. Grant identities: `data/dungeon_rewards.toml:9-60` ([source](../../src/clawshot/data/dungeon_rewards.toml)). Their equivalence to successful delivery, including skipped scenes, has not been audited or played. |
| Rauru's reward | Same missing audit/adapter; owning a shuffled medallion is not evidence of this source. | Yes: `HavePlayedEvent.Dm_SageRoom_0005` and `Step_DoorOfTime` are present in every copied save. `Complete` follows the first-pull chain at DoorOfTime/Event93; neither candidate has a reward-specific before/after acceptance audit ([field evidence](r18-master-sword-design.md)). |
| Trade hand-ins and other no-record gifts | No accepted source-only once-flag; some quest steps also advance along other paths or repeat a grant. | Some candidate flags/enums exist, but an item acquired elsewhere or an advanced quest is not a receipt. The [existing audit](../tracker-auto-checks-audit.md) documents rejected predicates. |
| Missing-identity / other checks; unconfirmed pickups | No audited adapter or no source Hash in available metadata. Boss hearts/floor pickups with a Hash can prove collected when set, but an unset Hash is unknown, not proof of an uncollected pickup. | Source-specific. Do not infer collection from current reward ownership or an absent record. Metadata absence, not a newly discovered save limitation, can also cause unknown. |

The other seven investigated boss-out/awakening history fields are present in every copied save too.
Only **presence**, not any player's flag values, is reported. Saved histories are candidates, not newly
certified receipt flags. Native field/save metadata and separate grant/completion chains are recorded
in [game-data research](../03-game-data.md), section **Nine boss rewards: research only**; adapter
acceptance requires both directions of the [source/grant audit](../tracker-auto-checks-audit.md)
plus a maintainer's played check.

## Verification and remaining acceptance

Synthetic tests use invented saves/placements only. New coverage: held chest copy with native gift
still open; native gift; adult Silver and Golden Gauntlets without child stock; both adult and child
stock; no Bracelet; unknown native gift flag; provenance-only cache invalidation; source row versus
empty bonus; age-specific details without reward spoilers; pedestal grouping with and without spoiler
name metadata. **13 new parametrized cases** across five new test functions; two existing
inventory/mapping tests updated, not re-pinned to a second helper.

Static verification on the seven touched Python files:

- `uv run ruff format --check`: **7 files already formatted**.
- `uv run ruff check`: **all checks passed**.
- `uv run python -m py_compile`: **exit 0**.

The first scoped style check printed one 121-column return and its exact formatter diff. Wrapping
that return fixed the reported cause; both style checks and compilation passed after that last code edit.
No runtime/test behavior has been verified by these static checks.

After explicit permission, merged release main `f8daa66a8eebd94af4c15965925e7d49a35ed747`
(0.3.4) without conflict; it adds no generator/world/patch code change relative to this track's base.
The separate Forest landing documentation correction remains with its entrance-hardening branch.

The player-process query succeeded with **0** non-bootcheck Longshot/Hookshot processes before pytest.
All **16** `tests/test_tracker*.py` files ran together:

```sh
CLAWSHOT_WORKERS=1 uv run --with pytest-xdist pytest -n 2 -q tests/test_tracker*.py
```

**340 passed, 1 skipped in 22.55 seconds; exit 0.** Launched BelowNormal with `CreateNoWindow`;
`OOT_ROMFS`, `OOT_NUP` and `OOT_DUMP` unset. The skip is the optional compressed-texture pixel
test requiring `texture2ddecoder`; the Node renderer cases ran, including the new age-specific note.
All requested Bracelet ownership/source cases and pedestal metadata variants passed in that run.

Headless Chromium also exercised the shipped Checks renderer/CSS with an invented tiny-world
backend, not player data or live preferences. Selected Child, pointed at the lift check, scrolled
the details panel to inspect the adjustment text; selected Adult and pointed at its alternate route:
the child note was absent and the child-only check dimmed. No browser exceptions were reported.
Viewed the external screenshot artifacts `checks-child.png`, `checks-child-adjustment.png` and
`checks-adult.png` (artifact filenames only here, to keep machine-local paths out of the public record).
This covers the changed renderer, not the full generator app or an in-game session.

**NO DUMP RUN:** no native dump-tier node is needed for these tracker-only changes.
No seed build, sweep, runtime build or game launch was performed. Human play acceptance remains pending.

### Acceptance rows — tracker readings and Longshot 3.2.0 play

Use an isolated maintainer-selected test profile/output; never edit the player's originals. This
tracker-only patch needs no new mod files and no new runtime-loading proof; confirm the existing
seed's normal loading evidence separately. Do not regenerate or replace its output for this check.

| Row | Starting state and action | Observed or expected tracker result | Screenshot evidence | Remaining game minutes |
|---|---|---|---|---:|
| Held copy | Prepared child save holding a chest-granted Bracelet; native gift incomplete. Choose Child and point at a strength-dependent check. | **PASS:** in logic as child; **Tracker adjustment** explains the seed-policy difference. The source shows **Empty vanilla bonus**, not a falsely recorded gift. | `row1-held-copy.png`, `row1-empty-bonus.png` | 0 |
| Native source | Complete Darunia's gift in an isolated appropriate profile, save and reload tracker. | **Unplayed:** strength remains credited; adjustment note absent; the source reads collected. | Human Longshot 3.2.0 check | 3 |
| Adult-only | Prepared save with adult gauntlets but no child Bracelet; choose Child. | **PASS:** out of logic, no child strength credit and no adjustment note. | `r3_adult_only.png` | 0 |
| Absent | Prepared save with no strength equipment; choose Child. | **PASS:** out of logic, no adjustment note. | `r3_absent.png` | 0 |
| Area | Load the already-existing Master Sword-shuffled metadata copy. | **PASS:** pedestal under **Temple of Time**, no false missing-world warning; collection still manual. | `row4-pedestal.png` | 0 |
| Supply held | Prepared copy holding one Deku Stick; point at a consumable-dependent check. | **PASS:** in-logic ring and filled amber **Supplies on hand** diamond; held 1, needed 1. | `row5-stick-on-hand.png` | 0 |
| Supply depleted | Same prepared copy/check with zero Deku Sticks. | **PASS:** in-logic ring remains, diamond becomes hollow **Needs supplies**; held 0, needed 1, one short, with reachable drop sources. | `row5-zero-stick.png` | 0 |
| Planting receipt | Start beside an unplanted soil with one bean; plant, save, reload tracker, then reload the game/profile. | **Unplayed:** that spot remains credited with zero beans; another unplanted spot is not permanently credited. Verify the native save writer, not only a prepared flag. | Human Longshot 3.2.0 before/after | 3 |

The six saved-state row groups passed in the maintainer's headless browser run; they are not game play.
Native gift and planting behaviour remain **built, not played**. No game launcher or generated mod packet is created.

## Approved supplies and per-spot bean follow-up

Starting point: `787ec0d8e099c794436a0cd08ad1c045f0ea5266`. No further merge.
Kareem approved supplies tracking, then approved **Needs supplies** (hollow amber diamond) and
**Supplies on hand** (filled amber diamond), relayed by the orchestrator. One diamond family,
not a third ring: the circle retains in/out-of-logic; shape/fill and text do not rely on colour alone.
Existing reachable drop, bug and vanilla-shelf assumptions use the same hollow diamond.
Hollow takes precedence when a route also has stock on hand. Legend, accessible labels, side-panel
quantities/sources and the [player guide](../../docs/tracker.md) describe the same distinction.

The tracker compares current saved quantities with reachable replenishment for sticks, nuts, rupees
and beans only. It never uses a historical maximum, treats unreadable quantities as zero, collects
shuffled rewards or invents progression. Source searches cannot bootstrap a drop or seller behind
its own resource gate. Cash below a shelf price is a shortage; wallet capacity remains a permanent
requirement. One sufficient route is explained, not every alternative. Counts, the existing in-logic
filter and **All in logic** include routes needing supplies; the separate diamond/count says so.
Giant's Knife and the unverified tunic-loss sensitivity remain outside this feature.

### Native beans: finding and tracker-only correction

Read-only native data establishes:

- `Npc_Hylia_047_Child` branches on saved Int `Get_MagicBeans`: counts 0–9 choose prices
  10, 20, …, 100; count 10 goes to the sold-out branch. `SimpleShop/Event40` increments that
  counter after the one-bean grant. Ten cost 550 total: first five 150, remaining five 400.
  The remake starts with a 200-rupee wallet: every individual price fits without an upgrade,
  earning cash between visits. The earlier 99-rupee-wallet suggestion was incorrect.
- `Field_PlantMagicBean/Event15` and `Event73` remove **one** `Item_MagicBean`;
  `EventSmallFarmPlantedBeans` records planting on the soil actor.
- `GameDataList.Product.110` Struct Hash `2181851998` has decimal soil-actor-Hash members
  referencing permanent Bool leaves, default false, reset 24, save file 0. These are distinct from
  temporary `DiveInsectGameData` / `Gimmick_MagicBeanSoil_*` insect flags and raw Bool64 actor keys.
  [Tracker mapping](../../src/clawshot/data/tracker_logic.toml) binds the relevant local regions to
  those permanent leaves and native soil identities. The two Lost Woods plots stay separate;
  the extra Kokiri bridge-side copy cannot complete the village plot.

An unplanted spot needs one held bean, with child access to plant it. A permanently planted spot
no longer needs bean stock or another child visit. With zero beans, an unshuffled reachable seller
can supply one only while his saved sale count is below ten; details name his next price and any
cash shortfall. Sold out plus zero beans cannot open an unplanted spot. Missing seller/soil fields
do not grant stock or permanent planting. Changing saves does not latch either state.

**Generator finding only:** its seller check is `is_child`; vanilla **Buy Magic Bean** aliases ten
beans and `can_plant_bean` asks for ten, without cash or purchase-price requirements. No generator
rule is changed. Native bean prices create no wallet-capacity impossibility with the 200 starting
wallet; the tracker corrects per-spot saved-state presentation rather than redefining seed guarantees.

The [tracker-local rule copy](../../src/clawshot/tracker/beans.py) changes the bean helper only for
tracker searches and preserves existing `here()`/`at()` event identities. The original seed world
retains its ten-bean rule. No file under generation, world, world-data or patch directories changes;
no resource-list entry, seed output, mod packet or version change is needed. Seeds stay byte-identical.

### Follow-up verification

Synthetic coverage adds current/refill/blocked routes, source cycles, per-age sources, joint and
alternative supplies, current cash, maximum physical-copy price, wallet capacity, unknown fields,
finished rows, reversibility, both diamond fills, a finite bean seller, one-bean planting, distinct
permanent soil receipts and an unchanged generator-world counterfactual.

The player-process query succeeded with **0** non-bootcheck game processes before the follow-up checks.
Scoped verification after the final printed-cause fixes:

- Ruff format/check: **10 touched Python files clean**.
- `py_compile` on those files and `node --check` on the shipped tracker renderer: **exit 0**.
- All **18** `tests/test_tracker*.py` files together: **400 passed, 1 skipped in 26.74 seconds; exit 0**.
  BelowNormal, windowless, `-n 2`, `CLAWSHOT_WORKERS=1`; all dump variables unset.
  This is 60 more passing cases than the accepted earlier head.

The first follow-up run printed four failures: OBS leaked the new area supply count, two direct
private-helper callers still used its former signature, and a metadata-only assertion pinned the
whole mutable row. The OBS projection now removes the count; callers migrate cleanly; the metadata
assertion checks its actual contract. No unchanged failing rerun was used. All four pass in the
complete focused run above. The implementation remains built, not played; native planting writes
still require a human in-game acceptance check, distinct from prepared-save tracker readings.

Final contract review also made rupee shortages explicit: **Earn rupees; the tracker has no modelled
source.** They no longer resemble a claim that rupees themselves can be bought at a consumable
shelf. Existing backend and rendered-details assertions cover the amount, absent earning source
and that sentence; the final complete focused run above includes this correction.

The maintainer ran the private-copy packet against code head
`dd74a7bdb6f8ccdcee8311cb8cb4e423aaf07abe`: **6/6 saved-state row groups PASS**, plus
**all eight source-input hashes unchanged**. Both nonblank player-process queries found zero games;
the result confirms the browser and server stopped. cs27b read the result and viewed the seven main
screenshots named in the acceptance table; fourteen PNGs include matching overview captures.
The actual filled/hollow diamonds share the amber border, with opaque versus transparent fill.
No private placements or check identities are copied into this record.

The first packet attempt stopped at SETUP because discovery included backup save copies: twelve
files instead of the intended six slots. The maintainer narrowed discovery to the intended slot
directory and reran after that printed cause. That **driver-only** one-line correction is folded
into the original private packet; its scoped Ruff format/check and `py_compile` pass. No product
code changed after the successful browser run, and cs27b did not execute the driver.

The packet makes independent private copies, reads back the prepared age/stocks/receipt state,
uses the shipped app/reader/HTTP/renderer, and preserves the original input hashes. Only copied
version metadata is aligned; settings and placements are unchanged. The controlled stick pair
removes alternate fire tools and, if needed, reopens only the chosen check in its copies. These are
tracker-on-save readings, not evidence that the native gift/planting gameplay rows were played.
