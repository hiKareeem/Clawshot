# Checks: when the other age must go first

Played report, Longshot 4.x, Clawshot 0.3.17. The shared search lets the child light the
candles for an adult collection in Dodongo's Cavern, or the adult open the Lost Woods
shortcut for a child visit. A collection age is not necessarily a route entirely at that age.
The played report requested the Adult distinction; the maintainers requested it
in both directions, keeping unread steps visible.

## What the views mean

Either retains the original unrestricted answer, including restocks and silver groups.
Child and Adult (and the corresponding Follow save view) first try that age alone.
The second pass lets the other age perform steps without readable receipts. Only if
that still fails does the check drop from the age's in-logic count. Open and All still
show the row. An unknown route carries a caveat, not a claim about saved progress.

The tracker restricts the producers of facts in a separate search, not the rules
that consume them. It carries forward an already proved age transition, so simply
getting to the chosen age is not labelled. It tries the immediately reachable other-age
actions in a fixed order, allowing subsequent actions. The first prefix that works
identifies one first action, not a globally mandatory one. The same logic applies to
anonymous events and named ones, including an unmapped crossing. No guard-letter
receipt stands in for a physical crossing. New evidence is scoped to the comparison:
it cannot enlarge Either if the old search no longer has the gear to prove a route.
The existing saved-only story gates, age of collection and supply explanations remain
distinct from the first step.

## Save evidence inventory

Static census at `267abb86` of [world files](../../src/clawshot/data/world/world.toml) after
remake overrides, plus the [physical gate event](r33-adult-gate.md) at `5bf6d878`.
This is deliberately a **superset**: every named event (all producers of
the same fact share a row), then every distinct `(region, expression)` for `here`/`at`.
Some are local, unreachable or redundant under current settings. The search shares child
facts with the adult, but the reverse only after the return gate opens. A producer alone
is not evidence of a dependency. No flag known means no audited completion receipt for
**this fact** here, not that the game stores nothing. Items, purchases and drops are not
permanent switches. [Tracker mapping](../../src/clawshot/data/tracker_logic.toml),
[story audit](../03-game-data.md#48-round-14-quest-step-readwrite-audit-cs14e-issue-25),
[Malon audit](../tracker-auto-checks-audit.md) and [river play](r32-river-rocks.md).

| Named fact | Producers | Save flag or limit |
|---|---:|---|
| Adult Kakariko Gate Crossing | 1 | `Step_Get_StoneOfFire` (268612710), `DeathMtTrailIn` through `Complete` in native order. No Letter credit. Unrecognized values stay unknown. |
| Big Poe | 1 | No flag known |
| Blue Fire | 2 | No flag known |
| Bonooru | 1 | No flag known |
| Broken Sword Access | 1 | No flag known |
| Bugs | 21 | No flag known |
| Child Water Temple | 1 | No flag known |
| Clawshot Light Arrow Story | 1 | No flag known |
| Cojiro Access | 1 | No flag known |
| Dampes Windmill Access | 1 | No flag known |
| Defeat Barinade | 1 | No flag known |
| Defeat Bongo Bongo | 1 | No flag known |
| Defeat King Dodongo | 1 | No flag known |
| Defeat Morpha | 1 | No flag known |
| Defeat Phantom Ganon | 1 | No flag known |
| Defeat Queen Gohma | 1 | `HavePlayedEvent.Dm_Deku_BossOut` |
| Defeat Twinrova | 1 | No flag known |
| Defeat Volvagia | 1 | No flag known |
| Deku Nut Drop | 14 | No flag known; `PouchData.Item_DekuNut.StockNum` for stock |
| Deku Shield | 1 | `IsGet.Weapon_Shield_Deku` or held stock; not a permanent route |
| Deku Shield Drop | 1 | No flag known |
| Deku Stick Drop | 7 | No flag known; `PouchData.Item_DekuStick.StockNum` for stock |
| Deliver Letter | 1 | No flag known |
| Drain Well | 1 | No flag known |
| Epona | 1 | No flag known |
| Eyeball Frog Access | 1 | No flag known |
| Eyedrops Access | 1 | No flag known |
| Fairy | 49 | No flag known |
| Field Owl Arrival | 1 | `HyruleField_ArriveEntrance` |
| Fire Temple Pillar Lowered | 1 | No flag known |
| Fire Trial Clear | 1 | No flag known |
| Fish | 10 | No flag known |
| Forest Temple Amy and Meg | 1 | No flag known |
| Forest Temple Jo and Beth | 1 | No flag known |
| Forest Trial Clear | 1 | No flag known |
| GC Woods Warp Open | 2 | `GoronCity_LostWood_WallCrack_Broke` (played report) |
| GF Gate Open | 1 | No flag known |
| Ganons Tower Access | 1 | No flag known |
| Goron City Child Fire | 2 | No flag known |
| HF Wetland Skullwalltula Defeated | 1 | No flag known |
| Hideout 1 Torch Jail Carpenter | 1 | No flag known |
| Hideout 1 Torch Jail Gerudo | 1 | No flag known |
| Hideout 2 Torches Jail Carpenter | 1 | No flag known |
| Hideout 2 Torches Jail Gerudo | 1 | No flag known |
| Hideout 3 Torches Jail Carpenter | 1 | No flag known |
| Hideout 3 Torches Jail Gerudo | 1 | No flag known |
| Hideout 4 Torches Jail Carpenter | 1 | No flag known |
| Hideout 4 Torches Jail Gerudo | 1 | No flag known |
| Ice Cavern End Chest Access | 1 | No flag known |
| Jabu Jabus Belly Floor Lowered | 1 | No flag known |
| Kak Gallery Normal Clear | 1 | No flag known |
| Kakariko Village Gate Open | 2 | `Npc_Hylia_Soldier_003_GateOpen` (letter only; not passage by the adult) |
| King Zora Thawed | 1 | No flag known |
| Light Trial Clear | 1 | No flag known |
| Links Cow | 1 | No flag known |
| Malon Song Source Cleared | 1 | `HavePlayedEvent.Dm_MelodyGet_Epona` (lesson source, not song ownership) |
| Market Gallery Normal Clear | 1 | No flag known |
| Mask of Truth Access | 1 | No flag known |
| Met Child Zelda | 1 | `HavePlayedEvent.Dm_HrlField_0020` |
| Odd Mushroom Access | 1 | No flag known |
| Odd Potion Access | 1 | No flag known |
| Poachers Saw Access | 1 | No flag known |
| Prescription Access | 1 | No flag known |
| Raise Water Level | 1 | No flag known |
| Scarecrow Song | 1 | `IsGet.Item_Melody_ScarecrowSong` (not proof of a separate child visit) |
| Sell Big Poe | 1 | No flag known |
| Shadow Trial Clear | 1 | No flag known |
| Showed Mido Sword & Shield | 3 | No flag known |
| Spirit Trial Clear | 1 | No flag known |
| Stop GC Rolling Goron as Adult | 1 | No flag known |
| Temple of Time Access | 1 | No flag known |
| Time Flows | 1 | No independent flag known; Met Child Zelda + Field Owl Arrival in the clock rule |
| Time Travel | 1 | No completion flag needed: age access, not a task at a destination |
| Triforce | 1 | No flag known |
| Wake Up Adult Talon | 1 | No flag known |
| Water Temple Clear | 1 | No flag known |
| Water Trial Clear | 1 | No flag known |

| Region | Subrule (normalized) | Save flag or limit |
|---|---|---|
| DMC Central Local | `can_plant_bean` | `1445964662` (soil only) |
| DMC Central Nearby | `can_plant_bean` | `1445964662` (soil only) |
| DMC Upper Nearby | `can_blast_or_smash` | No flag known |
| Death Mountain | `can_blast_or_smash` | No flag known |
| Death Mountain | `can_plant_bean and (plant_beans or has_explosives or Progressive_Strength_Upgrade)` | `4073634450` (soil only) |
| Death Mountain Summit | `can_blast_or_smash` | No flag known |
| Deku Tree Basement | `can_use(Slingshot) or can_use(Boomerang) or can_use(Bow)` | No flag known |
| Deku Tree Basement | `has_fire_source_with_torch or can_use(Bow)` | No flag known |
| Deku Tree Basement | `is_adult` | No flag known |
| Deku Tree Basement Back Room | `has_fire_source_with_torch or can_use(Bow)` | No flag known |
| Deku Tree Basement Ledge | `has_fire_source_with_torch or (logic_deku_b1_webs_with_bow and can_use(Bow))` | No flag known |
| Deku Tree Before Boss | `has_shield or Hylian_Shield` | No flag known |
| Deku Tree Lobby | `has_shield or Hylian_Shield` | No flag known |
| Deku Tree Top Floor | `adult_sword or can_child_attack or Nuts` | No flag known |
| Desert Colossus | `can_plant_bean` | `706500814` (soil only) |
| Dodongos Cavern Beginning | `can_blast_or_smash or dc_bomb_flower` | No flag known |
| Dodongos Cavern Bomb Bag Ledge | `True` | No flag known |
| Dodongos Cavern Bomb Bag Ledge | `can_blast_or_smash` | No flag known |
| Dodongos Cavern Climb | `can_blast_or_smash or dc_bomb_flower` | No flag known |
| Dodongos Cavern Climb | `can_use(Slingshot) or can_use(Boomerang) or can_use(Bow) or can_use(Hookshot)` | No flag known |
| Dodongos Cavern Far Bridge | `True` | No flag known |
| Dodongos Cavern Far Bridge | `can_blast_or_smash` | No flag known |
| Dodongos Cavern Lobby | `can_blast_or_smash or dc_bomb_flower` | No flag known |
| Dodongos Cavern Torch Room | `is_child and Sticks or can_use(Dins_Fire) or can_use(Bow)` | `DodongoCavern_CandleStick` (candles), `DodongoCavern_StepSwitch_01` (door) |
| Forest Temple Falling Room | `True` | No flag known |
| Forest Temple Outdoors High Balconies | `True` | No flag known |
| Forest Temple Outside Upper Ledge | `can_use(Hookshot) or can_use(Boomerang)` | No flag known |
| Gerudo Training Ground Lobby | `(can_blast_or_smash or can_use(Mirror_Shield)) and (adult_weapon or (is_child and Kokiri_Sword))` | No flag known |
| Graveyard | `can_plant_bean` | `659258941` (soil only) |
| Graveyard | `is_child and at_day and Spooky_Mask` | No flag known |
| HC Garden Skippable Locations | `is_child` | No flag known |
| Hyrule Castle Grounds | `is_child and (Weird_Egg or Chicken)` | No flag known |
| Hyrule Field | `can_blast_or_smash` | No flag known |
| Hyrule Field | `is_adult` | No flag known; two different Fairy Notes share this one visit predicate |
| Hyrule Field | `is_child and has_all_stones and Bunny_Hood` | No flag known |
| Ice Cavern Beginning | `adult_weapon or has_explosives or can_use(Dins_Fire)` | No flag known |
| Ice Cavern Spinning Scythe Room | `Blue_Fire` | No flag known |
| KF Outside Deku Tree | `is_child` | No flag known |
| Kakariko Village | `is_child and Keaton_Mask` | No flag known |
| Kokiri Forest | `can_plant_bean` | `3042626269` (village soil only) |
| LW Beyond Mido | `can_blast_or_smash` | No flag known |
| LW Beyond Mido | `can_plant_bean` | `1628352828` (soil only) |
| Lake Hylia | `can_plant_bean` | `2956424759` (soil only) |
| Lost Woods | `can_blast_or_smash` | No flag known |
| Lost Woods | `can_plant_bean` | `1589607563` (soil only) |
| Lost Woods | `is_child and can_play(Sarias_Song) and Skull_Mask` | No flag known |
| Water Temple Lowered Water Levels | `True` | No flag known |
| ZR Front | `can_blast_or_smash` | No exact flag known; `Zorariver_BrokenRock_Broken` alone does not prove both rocks gone |
| Zora River | `can_blast_or_smash` | No exact flag known; `Zorariver_BrokenRock_Broken` alone does not prove both rocks gone |
| Zora River | `can_plant_bean` | `1592410278` (soil only) |
| Hyrule Castle Grounds | `is_child and Chicken` (child trade shuffle) | No flag known for the visit; waking Talon is distinct |
| DMC Central Local | `can_use(Hookshot) or can_use(Hover_Boots) or can_plant_bean` (trade helper) | No flag known for the disjunction; soil `1445964662` |

Farore's Wind: `is_child` and `is_adult` at each of the following (no flag known;
each exit consumes only the **same** age's visit): Bottom of the Well, Deku Tree Before Boss, Deku Tree Lobby, Dodongos Cavern Beginning, Dodongos Cavern Mouth, Fire Temple Before Boss, Fire Temple Lower, Forest Temple Before Boss, Forest Temple Lobby, Ganons Castle Lobby, Ganons Castle Main, Ganons Castle Tower, Gerudo Training Ground Lobby, Ice Cavern Beginning, Jabu Jabus Belly Before Boss, Jabu Jabus Belly Beginning, Shadow Temple Before Boss, Shadow Temple Entryway, Spirit Temple Before Boss, Spirit Temple Lobby, Water Temple Before Boss, Water Temple Lobby.

The extra Gerudo Valley soil (`1352759134`) is for a local source, not a separate
planting subrule. Vanilla shelves and bean sales are extra tracker resource events,
not permanent flags. Saved-only gates keep their existing policy. Silver groups are
projected pickups rather than events: the sixteen mapped clear flags are listed below.

| Group | Save flag |
|---|---|
| Silver Rupee (Bottom of the Well Basement) | `BottomOfTheWell_Level_Room_09_A_SilverRupee_GetAll` |
| Silver Rupee (Ice Cavern Spinning Scythe) | `IceCavern_Room05_Unlocked` |
| Silver Rupee (Ice Cavern Push Block) | `IceCavern_Room06_Unlocked` |
| Silver Rupee (Gerudo Training Ground Slopes) | `GerudoTrainingGround_Dungeon_Room02_SilverRupee` |
| Silver Rupee (Gerudo Training Ground Water) | `GerudoTrainingGround_Dungeon_Room09_SilverRupee` |
| Silver Rupee (Gerudo Training Ground Lava) | `HavePlayedEvent.GerudoTrainingGround_06_SilverToken_Unlock` |
| Silver Rupee (Ganons Castle Forest Trial) | `InsideGanonCastle_Dungeon_Room03_SilverRupee` |
| Silver Rupee (Ganons Castle Fire Trial) | `InsideGanonCastle_Dungeon_Room10_SilverRupee` |
| Silver Rupee (Ganons Castle Light Trial) | `InsideGanonCastle_Dungeon_Room14_SilverRupee` |
| Silver Rupee (Ganons Castle Spirit Trial) | `InsideGanonCastle_Dungeon_Room16_SilverRupee` |
| Silver Rupee (Shadow Temple Scythe Shortcut) | `ShadowTemple_RoomB2FC_Cleared` |
| Silver Rupee (Shadow Temple Huge Pit) | `ShadowTemple_Level_Room_09_Clear_B` |
| Silver Rupee (Shadow Temple Invisible Spikes) | `ShadowTemple_RoomB3FB4FE_Cleared_01` |
| Silver Rupee (Spirit Temple Child Early Torches) | `SpiritTemple_Room05_BoardNet_On` |
| Silver Rupee (Spirit Temple Sun Block) | `SpiritTemple_Room10_Candle_On` |
| Silver Rupee (Spirit Temple Adult Boulders) | `SpiritTemple_Room16_Unlocked` |

## Soil receipts: one correction to Either

The maintainer approved one exception to Either parity on the same world: the old
Kokiri Forest receipt was for the bridge, not the village. With no way to get a bean
the nine waterfall ledge rows and seven legacy Bean Platform rows in the world
can appear or disappear accordingly. The age filter itself does not change Either.
[Independent village evidence](r24-rupees.md), line 919.

Read-only native check: joined all eleven `Obj_SmallFarm_A_01`/`A_02` soil
actors in the nine [mapped child placements](../../src/clawshot/data/tracker_logic.toml)
to **all eleven** `IsPlantedMagicBean_SmallFarm` members in GameDataList Product.110,
Struct 2181851998. The member key hashes the decimal actor number. Each member's
value resolves to a Bool with default false, reset 24, save file 0. The two crater
regions share one actor. All other tracker soils matched; no other changes.

| Plot | Actor | Member | Saved Bool |
|---|---:|---:|---:|
| Kokiri village | 6092667454768667954 | 4017264740 | 3042626269 |
| Kokiri bridge (unused) | 9976156629905609191 | 3551693583 | 3887824687 |
| Lost Woods | 5234955674857122897 | 3319718888 | 1589607563 |
| Lost Woods past Mido | 176409868210268833 | 1602979536 | 1628352828 |
| Death Mountain Trail | 18350441421271687772 | 967447084 | 4073634450 |
| Death Mountain Crater (both regions) | 12044463103654268862 | 1103087661 | 1445964662 |
| Graveyard | 17500344509500247365 | 2600984149 | 659258941 |
| Gerudo Valley | 10857724324414230743 | 2429418779 | 1352759134 |
| Desert Colossus | 14429198438059673734 | 241307164 | 706500814 |
| Lake Hylia | 6833516270248855649 | 2169779180 | 2956424759 |
| Zora's River | 17092212646454540992 | 337859618 | 1592410278 |

## Evidence and checks owed

**Built, not played.** The played report establishes the two end states of the
staircase puzzle, not an intermediate save. From the [room rules](../../src/clawshot/data/world/remake/child_dodongos_cavern.toml),
the candle flag alone unbars the way to the switch. A collector who can walk there
can finish the step; a saved switch already opens the staircase. A missing flag is
not a negative receipt. The [mountain gate](r33-adult-gate.md) and the Woods wall
are independent alternatives, so **both** must be known closed and there must be
no other child route before the child loses a check. A saved soil removes only the
planting requirement. No mark, skip or reward placement supplies any of these facts.

The player-load guard deferred the focused run before pytest started. **Zero tests
run.** No Ruff, browser, screenshots, timing measurements, full suite or game run.
The table above is a static inventory, not passing test results. Owed when clear:

- `uv run ruff format --check` and `uv run ruff check` on the changed Python files.
- `uv run --with pytest-xdist pytest -n 2` on `tests/test_tracker_age_steps.py`,
  the tracker tests for after steps, beans, logic, logic data, logic inventory, logic UI,
  restock, sources, silver rupees, boss gates, fixed rows, tracks and stock, plus
  `tests/test_r22_tracker_reports.py`, `tests/test_adult_gate.py` and `tests/test_story_steps_river.py`.
  [Age cases](../../tests/test_tracker_age_steps.py) include the real rules, synthetic
  flags, unknown enum values, rollback, Bow bypass, marks/skips, key drift, three
  settings including a paired Forest/Fire swap × 32 inventories, and 16 variants
  of a two-action graph. Compare Either to the unrestricted search **on the same
  world**, not a world missing the new gate. Check removals against single-age
  searches and replay first actions before crediting their receipts.
- `uv run --with pytest-xdist --with playwright pytest -n 2 tests/test_ui_browser.py::test_age_step_on_either_and_explanation_on_the_hidden_age`
  in headless Chromium. Inspect `age-either.png` and `age-adult.png` when captured.
- Compare `build_state` with tracker code and mapping at `267abb86` and this revision,
  on identical synthetic chest and fixed rows using the same integrated world. Check
  every Either result before comparing median milliseconds across four alternating
  runs, separating changed receipts, changed gear, rollback and an unchanged poll.
  Per-save cost and actual parity are unmeasured.

## Play checklist

Use matching private baselines staged by the maintainers in slot 3, with the open
Door, free return and a Bracelet. Keep both target chests unopened. No runtime patch for
these tracker views. Compare the same check and area counts after each save.

1. **Cavern, 2 minutes.** With sticks, no Bow or Din's Fire and neither flag set,
   Adult and Follow save on an adult save omit both chests from Open and in logic.
   Open still explains the child step. Either names it for adult collection. After
   the child opens the staircase and saves, Adult includes both without the step.
2. **Mountain, 2 minutes; drop first if time is short.** Without the Letter, the
   shortcut or another child route, Child omits the City and Cavern checks and
   Either offers one adult route. After crossing from Kakariko as adult and saving,
   the child can pass. The tracker must not grant Letter credit or open the Mask Shop.
   The [gate checklist](r33-adult-gate.md) covers the actual shutter and later hand-in.
