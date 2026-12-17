# Round 30 — Master Sword chest presentation

Base: main `1a30b6f2` (0.3.12 plus site). Presentation repair only; no version bump,
new setting, placement rule, logic change or runtime code.

## Report and approved choice

Kareem reported on 13 December: child Link opening a Master Sword chest on
Clawshot 0.3.12, Longshot 4.1.0 and game 1.1.1 showed an oversized glowing sword
above his head. This report is accepted, not reproduced by starting his game.
The maintainer approved a get-only wrapper on the native Biggoron item pattern:
Master mesh, normal item performer/animation/offset, canonical ownership and
unchanged adult-only use. The equipped weapon and pedestal must not change.

## Static evidence

- [Actor mapping](../../src/clawshot/data/item_actors.toml) names the raw
  `Weapon_Sword_Master`; the chest writer puts that actor in `Drop__DropActor`.
- Native `Dm_SY_Treasurebox/Event66` and
  `Dm_SY_TreasureboxSmall/Event10` call `EventTriggerModelBindForItemGetDemo` on
  `PouchContentGuestPerformer`, targeting `Player_Event` with an empty bone and
  zero offsets. The small flow's `Event34` requests `Rotate_GetDemo`; the flows
  already have child/adult camera/staging branches.
- The native Master pack names the weapon performer, `Weapon_Sword_070` animation
  set, equipment binding and full Master mesh, with no custom get offset.
  `Item_Sword_Biggoron` and `Item_Hammer` instead use the PouchContent performer,
  `Item_Common` and a get offset of 0.4 on Y. The Master registry get type is Small;
  the native item wrappers' type is Large.
- Native `DoorOfTime/Event115` grants with `IsGetEvent=false`; its sword uses the
  dedicated pedestal/adult-handoff scenes, not an ordinary chest hold.
  `Dm_TimeTemple_0040` binds `Dm_Sword_Master` to `Dm_Locator`. Equipment UI admits
  Master only for adult Link.
- Generic chest get effects also start in the chest flow. The weapon ELink user
  alone is not established as the cause of the observed glow. Exact final bone
  and scale inside the native binding action are not proved by these data.

## Implementation

`patch/master_sword_get.py` creates `Item_Clawshot_MasterSword` from the native
`Item_Sword_Biggoron` item body and substitutes only actual Master chest drops,
only with the existing Master Sword shuffle enabled. The canonical actor table
and all weapon/pedestal packs, flows, ownership fields and equipment UI stay native.

The wrapper keeps the native item performer, dummy body/binding and common get
animation, with a private 0.2 Y get offset matching native Kokiri Sword, Hookshot
and Boomerang item bodies. It copies the Master model byte-identically, not the
weapon's effect/event lifecycle, and does not copy Biggoron's material animation.
Its canonical ActorName and both equipment routes name `Weapon_Sword_Master`, as
the native Biggoron wrapper routes both ages to its own canonical weapon. The
existing Master pouch/ownership and adult-only UI remain unchanged. This native
routing pattern is not a claim of a newly played grant.

Only the wrapper's own actor parameter, animation list, pouch parameter and
equipment table/routes are created. New same-shape members retain measured donor overhead plus aligned
growth; the animation list shrinks. Copied members retain exact provenance.
Three actor registries receive sorted display rows; existing rows stay identical.
No new saved inventory identity, text key, flag, age permission or universal scale
is introduced. No global weapon scale, debug-only scale field or adult skeleton
animation is applied to child Link.

No `resources.toml` addition: the Biggoron donor already belongs to the derived
item-actor working set; the Master pack and all three registries are explicit
inputs. No native dump or launcher folder is written.

## Verification boundary

Synthetic coverage exercises the real folder writer, displayed chest actor,
Master mesh, both canonical equipment routes, unchanged source files/rows,
measured allocations, absent-Master short circuit and refused donor/identity
mismatches. Focused native coverage writes the real pack/registries and a scoped
production Master-shuffle seed. Existing sword/equipment/logic/settings and chest
writer callers are checked alongside it. Exact command/results follow after runs.

No game, bootcheck, visible viewer or staging is performed by this track. The
latest fixed child height is **PLAYED PASS**, as recorded below. Canonical saved
ownership, child item-screen unusability and persistence are separate evidence;
the reported message and improved height do not certify those steps.

## Original child control/fixed packet — two minutes total

The maintainer reduced hand scope to the reported child chest presentation:
**fixed one minute plus main `1a30b6f2` control one minute**, using independent
reset copies of the same untouched natural child save. The fixed implementation
is `44db937c`. Adult use remains static/synthetic evidence, not an adult play
claim; no new unowned-adult save is to be recorded.

The natural child Kakariko checkpoint by Anju has canonical Master unowned/stock
zero, Kokiri Sword owned/equipped, and **Kak Open Grotto Chest**
(`12902291359202819102`) explicitly closed in its native
`IsTreasureBoxOpen.<Hash>` Bool. Qualification rejects true or missing named Bools
before seed generation and again before baseline copying. It never clears flags
or edits age, inventory, position, clocks or options. Independent arm copies keep
the original account/caption/progress bytes. Adult acquisition is not staged.

The earlier Mido/bridge recipe is withdrawn: all four Mido named-open Bools were
already true in that walk checkpoint (the library's helper chests). An absent
actor Hash in `Bool64bitKey` does not mean an ordinary chest is closed. Its old
arms were held before hand admission; all failed/held artifacts are preserved.

The main arm generates an admitted Master-shuffle seed, places the single Master
at the target with pool-preserving screened swaps and proves beatability. Fixed
source receives exactly the same settings and canonical placements. Pair
qualification permits only the wrapper pack, three registry resources, target
chest files and derived allocations to differ at runtime.

1. **Main control, one minute:** open the actual target chest and record its real
   get presentation without requiring an invented visual failure. Check owned
   Master, child unusability and unchanged usable Kokiri Sword. Save and Continue
   in that same process; ownership and unusability persist.
2. **Fixed, one minute:** repeat from the independently reset identical natural
   save. Require an ordinary item-get Master hold/spin, correct mesh/message,
   canonical ownership, child unusability and same-process persistence. No wrong
   Biggoron identity, private inventory identity or oversized weapon hover.

Use Longshot 4.x/game 1.1.1. Maintainer stages and boots both arms before any hand
admission; the agent builds, stages and starts none. Require native load evidence
plus visible outcomes. Stop FAIL/UNCLEAR at the minute limit, a wrong/opened chest,
missing load, bad pose/identity/use, crash or missing persistence. Relaunch resets
the baseline and is not Save/Continue proof. The private PREPARE-style recipe is
unexecuted until the maintainer runs it on its own numbered lock line.

## Initial implementation verification result

- Scoped Ruff formatting and lint: **four Python files passed**.
- `uv run --with pytest-xdist pytest -n 2 -m 'not dump'` with
  `test_master_sword_get.py`, `test_master_sword.py`,
  `test_master_sword_settings.py`, `test_master_sword_logic.py`,
  `test_child_sword.py` and `test_patch.py`: **193 passed in 17.33 seconds**.
- `uv run --with pytest-xdist pytest -n 2 -m dump` with
  `test_master_sword_get_dump.py` and `test_master_sword.py`:
  **45 passed in 79.14 seconds**. This includes the actual native pack/registry
  writer, adult-only native UI admission, unchanged native equipment/pedestal
  resources and one real production Master-shuffle seed written to a private
  temporary folder. The seed uses the already-admitted Master resource-mode
  recipe, not an incomplete area slice; no fill or reachability guard is relaxed.

Both final runs were windowless BelowNormal with one Clawshot worker and a fresh
fail-closed process check. Synthetic execution had all three dump variables unset;
native execution used the supported read-only dump. Six new tests total: four
synthetic and two native. Existing callers/ownership guards are included above.

Not run: whole suites, packed-source parity matrix, visual runtime, staging or
any hand row. No claim of actual canonical grant or child get-pose quality follows
from serialization alone. Adult usability and appearance remain unplayed and
static/synthetic only under the reduced hand scope above. A private two-arm
recipe and baseline qualification are prepared, not built, staged or played.

## Frozen-review repairs

Review found two gaps in the first frozen implementation: its new factory was
not declared in the writer audit, and the display ActorInfo row retained the
donor's weapon-animation resource while the private pack supplied only
`Item_Common_Animation`. The registry row now advertises the same animation
resources as the private pack. The synthetic donor deliberately supplies a
different animation name; both serialized synthetic and native row/pack
comparisons detect a stale reference.

The writer audit now explicitly declares the factory, unique generated pack,
all three shared actor registries and derived resource-size output. Every new
shared peer has a named concrete native registry-union witness; the existing
digging writer's explicit peer lists include the new writer. The native witness
composes the actual Master transform before the cosmetic finalizers and checks
the union of every producer's rows. Native folder writing also verifies the
generated members' donor-based resource allocations.

No native weapon, pedestal, ownership, age permission, setting, resource input or
version is changed by these repairs. These checks alone did not establish runtime
acceptance; the reduced child-only hand scope and later height result below govern.

After the last code change, scoped Ruff formatting/lint passed on five Python
files. The synthetic command above, adding `test_writer_pairs.py`, passed
**202 cases in 15.35 seconds**. The native command above, adding only
`test_writer_pairs_dump.py::test_real_registry_writers_preserve_the_union_of_every_producers_rows`,
passed **48 cases in 91.92 seconds**. The three native registry parameters
compose every real producer's rows; the pack/row animation resources agree and
the real folder writer retains the measured member allocations. Both runs used
two pytest workers, one Clawshot worker, BelowNormal/windowless execution and
fresh zero-game checks. No whole suite, extra standalone seed, game, staging or
hand row was run for this review repair. Runtime limits above still apply.

The earlier child-only recipe passed Python Ruff/AST and PowerShell AST checks,
but that did not certify its wrong closed-chest oracle. The maintainer's staged
Mido arms are withdrawn from play. The replacement private recipe archives exact
main `1a30b6f2` and fixed `44db937c` into isolated code roots and uses separate
Python processes, untouched natural Kakariko save copies and the named chest
Bool contract above. Runtime-file differences remain restricted to the wrapper,
three registry resources, actual chest files and derived allocations.

At that recipe revision the replacement was not built, staged, booted or played.
No adult recording was needed. Generation, pair qualification and two map boots
were prerequisites before the original two one-minute child observations.

## Played height feedback and approved fixed-only re-row

Both child arms displayed the correct Master Sword message. Kareem confirmed
the new item presentation spins, but asked to lower its remaining high hover.
The raw-weapon/frontal small-get image matches control; the horizontal common-
item/large-get image matches fixed. Message/spin feedback is not an unreported
ownership or persistence pass.

The earlier played wrapper still referenced native `WeaponGetTypeMedium` with
`GetDemoOffsetPos=(0,0.4,0)`. Native Kokiri Sword, Hookshot and Boomerang instead
explicitly use `(0,0.2,0)`. The maintainer approved that measured one-handed-item
height: a private wrapper-only pouch member changes Y to 0.2; X/Z, mesh/scale,
common spin, canonical ownership, equipment permissions and pedestal stay
unchanged. The donor pouch member is never edited.

The fixed-only v4 packet has one child arm, one minute. It reuses the already-played
control's exact canonical placements without rebuilding that control and copies
the same original closed-chest natural family without editing it. Its checklist
requires map boot, lower normal hold, retained spin, correct mesh/message,
owned-but-child-unusable Master, usable Kokiri Sword and same-process Save/Continue.
The height result is now played, as recorded below; unreported checklist steps
remain unobserved. Adult use stays static/synthetic; no new adult recording is requested.

Synthetic/native writer assertions compare the entire private pouch parameter
against its native donor with only Y changed, while existing allocation, mesh,
equipment, source-byte and absent-Master checks remain intact. Native checks,
new packet generation, staging and runtime are not implied by these edits.

## 15 December — fixed-only v4 height PLAYED PASS

Kareem played the fixed-only v4 arm on Longshot 4.1.0 and said:
**“Much better height.”** The maintainer's reported screenshot shows the sword
just above child Link's raised hands over the open grotto chest, with
**“You got the Master Sword!”** The reported manual save is slot3 at 09:22,
KakarikoVillage_Child; that timestamp is save metadata, not time of day.

This is a **played acceptance of the lowered chest-get presentation**, not a new
adult-use claim or automatic acceptance of every checklist step. The item-screen
ownership/unusable-as-child observation was not reported. No after-get ownership
readback from a stable played Master save accompanies this record, so canonical
saved ownership also remains **unobserved** here. Correct message text alone is
not that readback. Continued Kokiri Sword use and in-session Save/Continue were
not reported either.

Native equipment permissions and the existing synthetic adult-only ownership/use
guards are unchanged; they remain static/synthetic evidence. This entry changes
only the played record. No product code, new build, staging or game run was made.
