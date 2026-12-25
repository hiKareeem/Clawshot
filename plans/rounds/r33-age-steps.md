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
that consume them. It leaves the pull unlabelled and unrestricted, but its prerequisites
still have to pass: an open Door does not grant Impa's send-off. It tries the immediately reachable other-age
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

## Evidence and verification

**Built, not played.** The played report establishes the two end states of the
staircase puzzle, not an intermediate save. From the [room rules](../../src/clawshot/data/world/remake/child_dodongos_cavern.toml),
the candle flag alone unbars the way to the switch. A collector who can walk there
can finish the step; a saved switch already opens the staircase. A missing flag is
not a negative receipt. The [mountain gate](r33-adult-gate.md) and the Woods wall
are independent alternatives, so **both** must be known closed and there must be
no other child route before the child loses a check. A saved soil removes only the
planting requirement. No mark, skip or reward placement supplies any of these facts.

**Partial staircase.** Native `MiddleBoss01_2807` nodes 2/4/7/8/6/11 read
`Gimmick_DefeatEnemy_Open_DodongoCave_01` (3684942831), release both locks
and delete the lower Lizalfos. Inferred, not played. In the age comparison alone,
a saved clear lets Link walk from the lower right side to the torch room without
a second fight. It does not light the candles or press the switch. With the candles
lit and the fight cleared, a swordless adult can finish at the switch. A saved open
staircase also stays open when the tracker removes sticks, other supplies or
rupees to find out what the selected route needs.

**Evidence rule.** Read the result independently from the steps leading up to it.
A saved result wins even if an earlier receipt disagrees. A known unfinished
result requires a real way to finish it. An unread result is possible, not
certain, and credits only its own effect in a separate comparison. A known
alternative that the collecting age can use needs no caveat. Never infer the
state of the final switch from a shutter, or of the shutter from the fight.
An unread fight can remove only the fight; unread candles can unbar only
the switch. A known live fight and a known unpressed switch still block a
swordless adult without another weapon, even with unread candles.
The field arrival is the child visit, not speaking to an owl: the send-off
can restore arrival after the owl has gone ([field rule](../../src/clawshot/data/world/remake/child_hyrule_field.toml)).

**Unread soil.** A platform may already be up even when the last bean is gone.
If the original search can prove the route and a readable shortage would block
an unread result, try that result separately. This credits neither the purchase
nor the inventory. The check stays visible with a conditional action. A known
empty plot still requires planting; an already planted one needs no purchase.
An unread plot is not possible when there have been zero sales, the vanilla
seller is the only possible source and there are no starting or held beans.
The permanent [counter](r27-tracker-seed.md) records every sale. Direct
planting evidence takes precedence. No shuffled placements are consulted.

### Checks run

- At `413a5739`, scoped Ruff format check (20 files) and lint passed. **423 passed** with
  `uv run --with pytest-xdist pytest -n 2` on `tests/test_tracker_age_steps.py`,
  the tracker tests for after steps, beans, logic, logic data, logic inventory, logic UI,
  restock, sources, silver rupees, boss gates, fixed rows, tracks and stock, plus
  `tests/test_r22_tracker_reports.py`, `tests/test_adult_gate.py` and `tests/test_story_steps_river.py`.
- [Age cases](../../tests/test_tracker_age_steps.py): every location, including
  legacy rows, in three settings × 32 inventories. Compare Either with unrestricted
  search, check both ages against single-age closures, and replay each suggested
  action until the collector can finish alone. Also 16 variants of a two-action
  graph, flag rollback, alternate routes, Bow bypass, shuffle Master Sword,
  unmapped steps, marks/skips, producer and phrase coverage, and edge drift.
- Follow-up regressions: all four failed before correction. The staircase
  matrix crosses every true, false and unread fight, candle and switch state
  with no adult weapon, a sword and a Bow (81 cases). A separate graph
  exercises the five independent saved events singly and in every pair,
  including conflicting states. All eleven plot regions cycle through saved,
  empty and unread at both zero sales and one sale. Other-source controls
  cover stock, starting beans, a starting alias, a second location and an event.
- Direct comparison with `267abb86` tracker code **and** mapping, both using
  the integrated world so the physical gate change itself isn't a tracker difference.
  Compared every review row's Either answer: 1,524 × 32 (closed), 1,524 × 36
  (open, including the four opposite-soil cases), 1,525 × 32 (paired Forest/Fire).
  **152,432 comparisons**. Only the 16 village consumers differed, and only on
  the two opposing-soil saves with zero beans and the seller sold out.
- Display-only follow-up: Either leaves a row plain when one age can collect
  directly. The other age's trip stays in the details. The player requested
  row actions only on Either (including Follow save's unread-age fallback);
  the maintainers limited them to checks with no direct collecting age.
  The selected age still has the tooltip and details. The headless case is
  `tests/test_ui_browser.py::test_direct_child_route_keeps_either_plain_and_explains_adult_in_details`.
  `age-either.png` shows both plain chest rows, `age-either-details.png` the
  adult route on Either, and `age-adult.png` the same full action on Follow
  save, All checks, zero in logic in the Cavern. Inspected all three.
  No full suite, dump suite, seed build or in-game check.
- The separate display change (`8f6951e1`) passed six focused UI cases and
  one headless browser case. With the receipt corrections, scoped Ruff format
  (22 files) and lint passed; **281 passed** at `-n 1` across age steps, beans,
  after steps, logic data, sources, restock, logic, logic inventory and logic UI.
  **1 passed** in the headless case at `-n 1` and all three captures inspected again.
- Per-save timing against `267abb86` is deferred during the placement comparison.
  Use identical synthetic chest and fixed rows, alternate the two trackers four
  times and compare median `build_state` time on changes and an unchanged poll.

### How often does "Your save can't tell" appear?

Read 42 development saves in one low-priority process (41 walkthrough
snapshots plus one trade test). No player seed or profile. Used the tracker
with two in-memory check lists from current settings, no placement generation:
179 chest checks and 47 fixed pick-ups per list. Both include vanilla rows,
use native collection reads and have no manual marks or skips. Open/free
opens the forest and Door of Time and allows free return. These are repeated
observations of the same checks, not a distribution of players or seeds.

Each numerator counts a check once per save in **Open and in logic**. On
Either it counts visible row notes after dropping trips with a direct
alternative. In the other views it counts tooltips, not extra lines. The
last column counts notes available in **All checks** details, including
hidden-age explanations and optional routes.

| Settings | View | Notes / in logic | Saves with notes / 42 | Max per save | All details |
|---|---|---:|---:|---:|---:|
| Default | Child | 1 / 1,136 | 1 | 1 | 1 |
| Default | Adult | 37 / 1,039 | 17 | 3 | 61 |
| Default | Either | 39 / 1,782 | 22 | 3 | 62 |
| Default | Follow save | 37 / 1,395 | 17 | 3 | 58 |
| Open/free | Child | 38 / 1,173 | 38 | 1 | 38 |
| Open/free | Adult | 51 / 1,297 | 24 | 3 | 51 |
| Open/free | Either | 59 / 1,958 | 38 | 3 | 89 |
| Open/free | Follow save | 56 / 1,414 | 35 | 3 | 56 |

All 38 open/free child notes were the Hyrule Field Fairy Note chest.
The adult visit is not the child field-arrival receipt.

## Player-facing route catalogue

These are the complete action texts, including variants whose producers are
currently redundant or unreachable. Identical lines are listed once. The row
reads **First, as child: [action].** The details add **One route to collect it
as adult —** before that line. The reverse swaps ages. The action's initial
verb takes lower case after the colon. A same-age route needs no label. No label
names the time change itself or the 44 same-age Farore's Wind visit guards.

When progress is unknown the tracker adds **Your save can't tell whether this is
done.** If the route still has a known unfinished step, it also says **This route
also needs another unfinished step.** If a saved result might bypass the first
action, the text after the dash is **Your save can't tell whether this is done:
[result]. If needed: First, as child: [action].** (or adult). An unmapped future
step without a player phrase instead says **Your save can't tell whether the way
to [check] is open.** It doesn't print a rule key.

### Story, passages and puzzles

- Break the rocks at the entrance to Zora's River
- Finish Malon's lesson at Lon Lon Ranch
- Go through the Kakariko gate to Death Mountain Trail
- Defeat the first pair of Lizalfos in Dodongo's Cavern
- Light the candles in Dodongo's Cavern
- Light the candles in Dodongo's Cavern and press the switch to open the staircase room
- Meet Zelda and finish Impa's lesson
- Open the shortcut between Goron City and the Lost Woods
- Play a tune for the scarecrow at Lake Hylia
- Press the switch past the candles in Dodongo's Cavern to open the staircase room
- Read the Fairy Note in Hyrule Field

### Bean plots

- Plant a Magic Bean at Lake Hylia
- Plant a Magic Bean at Zora's River
- Plant a Magic Bean at the Desert Colossus
- Plant a Magic Bean by the warp pad in Death Mountain Crater
- Plant a Magic Bean in Kokiri Forest by the waterfall
- Plant a Magic Bean in the Lost Woods near the bridge
- Plant a Magic Bean in the Lost Woods past Mido
- Plant a Magic Bean in the graveyard
- Plant a Magic Bean on Death Mountain Trail
- Plant a Magic Bean upstream in Gerudo Valley

### Named actions

- Beat Malon's obstacle course at Lon Lon Ranch
- Beat the normal game at the Kakariko Shooting Gallery
- Beat the normal game at the Market Shooting Gallery
- Catch a Big Poe in Hyrule Field
- Clear the Fire Trial in Ganon's Castle
- Clear the Forest Trial in Ganon's Castle
- Clear the Light Trial in Ganon's Castle
- Clear the Shadow Trial in Ganon's Castle
- Clear the Spirit Trial in Ganon's Castle
- Clear the Water Trial in Ganon's Castle
- Defeat Amy and Meg in the Forest Temple
- Defeat Barinade inside Jabu-Jabu
- Defeat Bongo Bongo in the Shadow Temple
- Defeat Ganondorf in Ganon's Castle
- Defeat Joelle and Beth in the Forest Temple
- Defeat King Dodongo in Dodongo's Cavern
- Defeat Morpha in the Water Temple
- Defeat Phantom Ganon in the Forest Temple
- Defeat Queen Gohma inside the Deku Tree
- Defeat Twinrova in the Spirit Temple
- Defeat Volvagia in the Fire Temple
- Defeat the Skullwalltula in the wetland grotto in Hyrule Field
- Defeat the guard in the cell with four torches at Gerudo Fortress
- Defeat the guard in the cell with one torch at Gerudo Fortress
- Defeat the guard in the cell with three torches at Gerudo Fortress
- Defeat the guard in the cell with two torches at Gerudo Fortress
- Enter the Temple of Time
- Enter the Water Temple
- Enter the tower in Ganon's Castle
- Finish Impa's send-off to Hyrule Field
- Finish the mask trades at the Happy Mask Shop in the Market
- Free the carpenter in the cell with four torches at Gerudo Fortress
- Free the carpenter in the cell with one torch at Gerudo Fortress
- Free the carpenter in the cell with three torches at Gerudo Fortress
- Free the carpenter in the cell with two torches at Gerudo Fortress
- Get a Deku Shield at the Kokiri Shop
- Light a torch in Goron City
- Lower the floor past Big Octo inside Jabu-Jabu
- Lower the pillar in the Fire Temple
- Meet Zelda in the Temple of Time
- Enter Hyrule Field
- Open the gate to the wasteland at Gerudo Fortress
- Open the last chest in the Ice Cavern and finish Sheik's lesson
- Play the Song of Storms in the Kakariko windmill
- Play your tune again for the scarecrow at Lake Hylia
- Raise the water in the Water Temple
- Sell a Big Poe at the Market guardhouse
- Show Cojiro to the man in the Lost Woods
- Show Mido your sword and shield in Kokiri Forest
- Show Ruto's Letter to King Zora in Zora's Domain
- Show the broken sword to Biggoron on Death Mountain Summit
- Stop the rolling Goron in Goron City
- Take the Eyeball Frog to the laboratory at Lake Hylia
- Take the Odd Mushroom to the old woman in Kakariko Village
- Take the Odd Potion back to the Lost Woods
- Take the happy Pocket Cucco to the Cucco Lady in Kakariko Village
- Take the passage from Dampé's grave to the windmill
- Take the prescription to King Zora in Zora's Domain
- Thaw King Zora in Zora's Domain
- Trade the saw for the broken sword in Gerudo Valley
- Wake Talon in the carpenter's house in Kakariko Village
- Win Epona at Lon Lon Ranch

### Local actions

- Break the rocks at Zora's River
- Break the rocks on Death Mountain Summit
- Break the rocks on Death Mountain Trail
- Break the rocks over the grotto in Hyrule Field
- Break the rocks over the grotto near the shortcuts in the Lost Woods
- Break the rocks over the grotto past Mido in the Lost Woods
- Break the rocks over the upper grotto in Death Mountain Crater
- Break the wall above the stairs in Dodongo's Cavern
- Break the wall at the entrance to Dodongo's Cavern
- Break the wall at the far end of the bridge in Dodongo's Cavern
- Break the wall by the Gossip Stone in the main hall of Dodongo's Cavern
- Break the wall on the ledge above the blade traps in Dodongo's Cavern
- Burn the web in the back room of the Deku Tree basement
- Burn through the web on the basement ledge inside the Deku Tree
- Clear the Beamos room on the way to the lava in the Gerudo Training Ground
- Clear the enemies at the entrance to the Ice Cavern
- Clear the way to jump through the web from the top of the Deku Tree
- Deflect the Deku Scrub's nuts on the way to the slingshot room inside the Deku Tree
- Deflect the Deku Scrubs' nuts before the boss inside the Deku Tree
- Hit the Skulltula on the vines above the stairs in Dodongo's Cavern
- Hit the switch on the way to the back room in the Deku Tree basement
- Light the way to the back room in the Deku Tree basement
- Lower the water in the Water Temple
- Melt the red ice in the scythe room of the Ice Cavern
- Reach Zelda's courtyard in Hyrule Castle
- Reach the Skulltula from the upper ledge of the Forest Temple courtyard
- Reach the clearing outside the Deku Tree
- Reach the falling ceiling room in the Forest Temple
- Reach the far side of the bridge in Dodongo's Cavern
- Reach the ledge above the blade traps in Dodongo's Cavern
- Reach the ledge in the Deku Tree basement
- Sell the Bunny Hood to the runner in Hyrule Field
- Sell the Keaton Mask to the guard in Kakariko Village
- Sell the Skull Mask to the Skull Kid in the Lost Woods
- Sell the Spooky Mask to the boy in the graveyard during the day
- Wake Talon with the chicken at Hyrule Castle

### Silver groups

- Collect the silver rupees in Ganon's Castle (fire trial)
- Collect the silver rupees in Ganon's Castle (forest trial)
- Collect the silver rupees in Ganon's Castle (light trial)
- Collect the silver rupees in Ganon's Castle (spirit trial)
- Collect the silver rupees in the Bottom of the Well's basement
- Collect the silver rupees in the Gerudo Training Ground's boulder room
- Collect the silver rupees in the Gerudo Training Ground's lava room
- Collect the silver rupees in the Gerudo Training Ground's water room
- Collect the silver rupees in the Ice Cavern's push-block room
- Collect the silver rupees in the Ice Cavern's scythe room
- Collect the silver rupees in the Shadow Temple's huge pit
- Collect the silver rupees in the Shadow Temple's invisible-spikes room
- Collect the silver rupees in the Shadow Temple's scythe room
- Collect the silver rupees in the Spirit Temple's boulder room
- Collect the silver rupees in the Spirit Temple's child torch room
- Collect the silver rupees in the Spirit Temple's sun-block room

### Supplies

- Bottle Blue Fire in the Water Trial in Ganon's Castle
- Bottle Blue Fire in the map room of the Ice Cavern
- Buy Blue Fire at the Kakariko Potion Shop
- Buy Blue Fire at the Market Potion Shop
- Buy Deku Nuts at the Kakariko Bazaar
- Buy Deku Nuts at the Kokiri Shop
- Buy Deku Nuts at the Market Bazaar
- Buy Deku Sticks at the Kakariko Bazaar
- Buy Deku Sticks at the Kokiri Shop
- Buy Deku Sticks at the Market Bazaar
- Buy a Hylian Shield at the Kakariko Bazaar
- Buy a Hylian Shield at the Market Bazaar
- Buy a Magic Bean at Zora's River
- Buy a fish at the Kakariko Potion Shop
- Buy a fish at the Market Potion Shop
- Buy a fish at the shop in Zora's Domain
- Buy bugs at the Goron City shop
- Buy bugs at the Kakariko Potion Shop
- Buy bugs at the Market Potion Shop
- Buy bugs at the shop in Zora's Domain
- Buy the Goron Tunic at the Goron City shop
- Buy the Zora Tunic at the shop in Zora's Domain
- Catch a fairy at Lake Hylia
- Catch a fairy at Zora's Fountain
- Catch a fairy at Zora's River
- Catch a fairy at the Desert Colossus
- Catch a fairy at the top of Death Mountain Crater
- Catch a fairy before the boss in Dodongo's Cavern
- Catch a fairy before the boss in the Water Temple
- Catch a fairy by the Deku Scrubs in Ganon's Castle
- Catch a fairy by the graveyard warp pad
- Catch a fairy by the warp pad in Death Mountain Crater
- Catch a fairy in Goron City
- Catch a fairy in Kokiri Forest
- Catch a fairy in Zora's Domain
- Catch a fairy in the Boss Key room of the Water Temple
- Catch a fairy in the Haunted Wasteland
- Catch a fairy in the Lost Woods
- Catch a fairy in the Lost Woods past Mido
- Catch a fairy in the Sacred Forest Meadow
- Catch a fairy in the Song of Storms grotto at Gerudo Fortress
- Catch a fairy in the Song of Storms grotto at Hyrule Castle
- Catch a fairy in the Song of Storms grotto in Kokiri Forest
- Catch a fairy in the Song of Storms grotto in Zora's Domain
- Catch a fairy in the Song of Storms grotto on Death Mountain Trail
- Catch a fairy in the Water Trial in Ganon's Castle
- Catch a fairy in the central hall of the Forest Temple
- Catch a fairy in the cow grotto in Hyrule Field
- Catch a fairy in the fairy grave in Kakariko Graveyard
- Catch a fairy in the fairy grotto at Zora's River
- Catch a fairy in the fairy grotto in Hyrule Field
- Catch a fairy in the fairy grotto in the Sacred Forest Meadow
- Catch a fairy in the graveyard
- Catch a fairy in the grotto near the shortcuts in the Lost Woods
- Catch a fairy in the grotto outside the Market in Hyrule Field
- Catch a fairy in the main hall of Dodongo's Cavern
- Catch a fairy in the open grotto at Zora's River
- Catch a fairy in the open grotto in Hyrule Field
- Catch a fairy in the open grotto in Kakariko Village
- Catch a fairy in the river inside the Water Temple
- Catch a fairy in the shield grave in Kakariko Graveyard
- Catch a fairy in the southeast grotto in Hyrule Field
- Catch a fairy in the upper grotto in Death Mountain Crater
- Catch a fairy inside Jabu-Jabu
- Catch a fairy inside the entrance to the Gerudo Training Ground
- Catch a fairy near the boss door in the Fire Temple
- Catch a fairy on Death Mountain Summit
- Catch a fairy on Death Mountain Trail
- Catch a fairy on the grounds of Hyrule Castle
- Catch a fairy outside the Temple of Time
- Catch a fairy upstream in Gerudo Valley
- Catch a fish in Zora's Domain
- Catch a fish in the Song of Storms grotto in Kokiri Forest
- Catch a fish in the Song of Storms grotto on Death Mountain Trail
- Catch a fish in the grotto near the shortcuts in the Lost Woods
- Catch a fish in the grotto outside the Market in Hyrule Field
- Catch a fish in the open grotto at Zora's River
- Catch a fish in the open grotto in Hyrule Field
- Catch a fish in the open grotto in Kakariko Village
- Catch a fish in the southeast grotto in Hyrule Field
- Catch a fish in the upper grotto in Death Mountain Crater
- Catch bugs at Lake Hylia
- Catch bugs at Zora's River
- Catch bugs at the Desert Colossus
- Catch bugs in Gerudo Valley
- Catch bugs in Goron City
- Catch bugs in Kakariko Village
- Catch bugs in the Lost Woods
- Catch bugs in the Song of Storms grotto at Hyrule Castle
- Catch bugs in the Song of Storms grotto in Kokiri Forest
- Catch bugs in the Song of Storms grotto on Death Mountain Trail
- Catch bugs in the cow grotto in Hyrule Field
- Catch bugs in the graveyard
- Catch bugs in the grotto near the shortcuts in the Lost Woods
- Catch bugs in the grotto outside the Market in Hyrule Field
- Catch bugs in the open grotto at Zora's River
- Catch bugs in the open grotto in Hyrule Field
- Catch bugs in the open grotto in Kakariko Village
- Catch bugs in the southeast grotto in Hyrule Field
- Catch bugs in the upper grotto in Death Mountain Crater
- Catch bugs on Death Mountain Summit
- Catch bugs on the grounds of Hyrule Castle
- Collect Deku Nuts at the end of the Spirit Trial in Ganon's Castle
- Collect Deku Nuts before the locked door on the child side of the Spirit Temple
- Collect Deku Nuts in Dampé's grave
- Collect Deku Nuts in Zora's Domain
- Collect Deku Nuts in the Haunted Wasteland
- Collect Deku Nuts in the Song of Storms grotto at Hyrule Castle
- Collect Deku Nuts in the cow grotto in Hyrule Field
- Collect Deku Nuts in the main chamber at the Bottom of the Well
- Collect Deku Nuts in the northeast courtyard of the Forest Temple
- Collect Deku Nuts in the northwest courtyard of the Forest Temple
- Collect Deku Nuts inside the entrance to the Deku Tree
- Collect Deku Nuts inside the entrance to the Shadow Temple
- Collect Deku Nuts outside the Deku Tree
- Collect Deku Nuts past Big Octo inside Jabu-Jabu
- Collect Deku Sticks in Goron City
- Collect Deku Sticks in Zora's Domain
- Collect Deku Sticks in the main chamber at the Bottom of the Well
- Collect Deku Sticks in the northeast courtyard of the Forest Temple
- Collect Deku Sticks in the northwest courtyard of the Forest Temple
- Collect Deku Sticks inside the entrance to the Deku Tree
- Collect Deku Sticks outside the Deku Tree
- Pick up a Deku Shield past the metal bridges in the Spirit Temple

## Play checklist

Use matching private baselines staged by the maintainers in slot 3, with the open
Door, free return and a Bracelet. Keep both target chests unopened. No runtime patch for
these tracker views. Compare the same check and area counts after each save.

1. **Cavern, 2 minutes.** With sticks, no Bow or Din's Fire and neither flag set,
   Adult and Follow save on an adult save omit both chests from Open and in logic.
   Open still explains the child step. Either shows plain rows and explains
   the adult route in details. After
   the child opens the staircase and saves, Adult includes both without the step.
2. **Mountain, 2 minutes; drop first if time is short.** Without the Letter, the
   shortcut or another child route, Child omits the City and Cavern checks and
   Either offers one adult route. After crossing from Kakariko as adult and saving,
   the child can pass. The tracker must not grant Letter credit or open the Mask Shop.
   The [gate checklist](r33-adult-gate.md) covers the actual shutter and later hand-in.
