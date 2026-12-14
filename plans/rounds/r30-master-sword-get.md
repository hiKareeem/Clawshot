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

The wrapper keeps the native item performer, dummy body/binding, common get
animation and 0.4 get offset. It copies the Master model byte-identically, not the
weapon's effect/event lifecycle, and does not copy Biggoron's material animation.
Its canonical ActorName and both equipment routes name `Weapon_Sword_Master`, as
the native Biggoron wrapper routes both ages to its own canonical weapon. The
existing Master pouch/ownership and adult-only UI remain unchanged. This native
routing pattern is not a claim of a newly played grant.

Only the wrapper's own actor parameter, animation list and equipment table/routes
are created. New same-shape members retain measured donor overhead plus aligned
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

No game, bootcheck, visible viewer or staging is performed by this track. A
serialized get wrapper is **built, not played**: neither grant routing, the actual
child/adult hold nor the glow's appearance is certified without the hand row.

## Required hand row — two minutes total

Use Longshot 4.x with supported game 1.1.1, isolated private library saves and
slot 3, one fresh baseline per age. Maintainer stages/boots/launches; no real save
or seed is an input. Start each copy directly before the same prepared Master
chest, with Master unowned and chest unopened. Preserve ordinary get effects;
no inventory, age or flag debug edits during a pass.

1. **Child, one minute:** open chest; Master has an ordinary item-get hold/spin,
   not the oversized equipped-weapon pose or a wrong sword/colour. Message names
   Master; canonical stock becomes one, no Biggoron or private wrapper stock.
   The sword remains unusable as child; the currently usable sword is unchanged.
2. **Adult, one minute:** open the same chest from an independent baseline;
   correct Master appearance/message, canonical stock one and usable Master.
   Inspect its equipped appearance: unchanged native sword/effect/size.

Require the runtime's `mods: <file> <- <path>` evidence for the generated wrapper
pack, changed registries and chest file, plus the visible observations. Preserve
private screenshots/logs. Stop FAIL/UNCLEAR on wrong identity/stock/equip, missing
load proof, bad model/animation or budget expiry; never retry unchanged. Both
ages are required: do not drop one to declare acceptance. Pedestal/age-travel
appearance is intentionally untouched, not newly played by this two-minute row.

## Verification result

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
any hand row. No claim of child/adult get-pose quality or actual canonical grant
is made from serialization alone. The two-minute checklist names the required
private source checkpoints and qualification conditions; a dedicated hand packet
and prepared baselines have not been built by this track.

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
version is changed by these repairs. The same two-minute child/adult hand row
remains mandatory; no runtime claim follows from registry agreement alone.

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
