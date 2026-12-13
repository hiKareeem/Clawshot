# Round 30 small fixes: digging, merchant stock, names and observed logic

## Scope

Fix based on `e37819352690a408e1abd4d398669c15c232df90` (0.3.11).
A shuffled non-heart reward can rise with the original Heart Piece effects.
The maintainer approved neutralizing those effects on the dedicated digging
carrier for non-Heart-Piece, non-song rewards, without a new option. This branch
also includes the approved merchant stock-capacity, Lake shoreline wording,
observed Dodongo Hammer routes, Goron City maze and Trail bean endpoint corrections below.
The western Well key and child Spirit bridge restrictions are Kareem-approved
but remain unplayed; their community/native evidence is distinguished below.
No version change is included.

## Cause and change

`Obj_Heart_Piece_Digging_Hole` inherits the ordinary Heart Piece's ELink user.
Its native autoplay `Act_Dig` triggers two calls:

- `AS[Lower]/Act_Dig` → `Wait` → `Obj_HeartPiece_Wait_01`.
- `Skl[Lower]/Act_Dig` → `Digging_Hit` → `Obj_HeartPiece_DiggingHit_00`.

The appearance pass changed the carrier's model and animation libraries but
retained that user for non-song rewards. The grant is independent: the digging
NPC's `Event628` calls the normal Dampe handover with the placed item; `Event82`
stages the presentation and `Event301` removes it. This is not a generated world
pickup whose own-add or reward actor should be changed.

[digging.py](../../src/clawshot/patch/digging.py) now clones the native ELink user
into `Clawshot_Dampe_NoHeart` and changes only `RuntimeAssetName` on its `Wait`
and `Digging_Hit` calls to native `@Blank`. The carrier's private ELink member
and its `ActorInfo.ELinkUserName` both name that private user. Existing users,
including ordinary Heart Pieces, remain unchanged. The carrier's AI, native
rise animation, sound, soil smoke/trail, grant, fees, once flag and cleanup stay
on their existing paths. Song rewards retain their existing dedicated song user.
A literal Piece of Heart retains the previous transform set and bytes.

No new game input or `pack/resources.toml` entry is required. The existing ELink,
carrier pack and actor-table inputs and common resource-size writer cover this
change. No runtime-side code is needed.

## Verification

Before the maze follow-up below, scoped Ruff formatting, lint and explicit
F821 checks passed for all thirteen changed Python files. That authorized focused
synthetic selection passed **270 tests in 18.18 seconds**, two pytest workers,
`CLAWSHOT_WORKERS=1`, BelowNormal/windowless, with native-input variables unset:

```sh
uv run --with pytest-xdist pytest -n 2 tests/test_digging.py tests/test_digging_composition.py tests/test_elink.py tests/test_gifts_merchants.py tests/test_gifts.py tests/test_names.py tests/test_tracker_name_wording.py tests/test_dodongo_hammer_eyes.py tests/test_dodongo_hammer_floor.py tests/test_world_remake_hammer.py tests/test_r22_dodongo_flowers.py tests/test_r22_tracker_reports.py tests/test_starting_inventory.py::test_starting_spell_has_native_magic_floor_without_completing_its_source -m "not dump" -q --tb=short
```

The focused native resource checks and fixed-placement byte comparisons below
pass. No staging or game run has occurred. Native read-back or building a hand
packet is not a rendered VFX or merchant acceptance result.

## Hand acceptance: two minutes

Maintainer supplies a new private test seed with a non-heart digging reward
(for example an arrow bundle), a private unclaimed child baseline at Dampé's
normal night schedule, and slot 3. Use normal native presentation, with runtime
cinematic skipping disabled. No player seed or save is an input to this task.

1. Pay for the first completed dig at the instructed soil. During the rise,
   require the assigned item, no Heart Piece sparkle/glow or heart-hit burst,
   retained dirt/rise/sound, and the correct receipt and actual grant.
2. Close the receipt: the prop/effect disappears and control returns. Save and
   Continue; the prize must not repeat. Retain the runtime's loaded-resource
   evidence for the carrier pack, actor table and ELink table.

A missing/wrong item, residual Heart Piece effect, missing cleanup, repeated
reward or changed grant fails the row. This row takes **2 minutes** and remains
unplayed; the separate merchant row below brings the total to **4 minutes**.

## Other retained-effect sites: record only

No changes are made to these independently researched sites:

- The moat's `Obj_Ocarina_Time_A_01` retains its native bubble/ray ELink user
  under [placed-model substitution](../../src/clawshot/patch/placed_models.py).
- Ruto's `Obj_InsideJabu_Jabu_Stone_Water_A_01` retains its stone `Wait` user;
  `Dm_InsideJabu_Jabu_0030.110/Event99` also emits its named stone effect.
- `Dm_TimeTemple_0130/Event17` explicitly starts the original Light Arrows get
  effect, independently of the moved grant/prop.
- Great Fairy and song-lesson flows retain separate source/scene effects,
  including Din's `Event282` and the lesson's played-instrument shine. These
  are candidates for source-specific review, not proof that every retained
  scene effect is a bug. Do not remove environmental or instrument effects
  globally.

## Merchant stock rewards: pre-payment capacity

The native `SimpleShopRoot_Npc_Goron_Medigoron_Adult` entry checks funds at
`Event113`, then capacity at `Event120`, before `Event157` charges the price.
The generic `SimpleShopRoot` used by the carpet seller similarly checks
`Event17` before payment. Both queries use the forwarded shuffled `ActorName`,
not a hard-coded Knife. Medigoron's outer `Event6`/`Event19` sword-ownership
queries already use the check's independent completion Bool in shuffled seeds.

Native pouch data makes rupees bounded stock: `Obj_Rupee_Green` is stockable
with `MaxNumGameData = Rupee`; blue rupees bundle that stock. On 0.3.11, a
rupee reward at a price equal to the effective wallet cap is unbuyable until a
wallet upgrade: a lower balance fails funds, a full balance fails the capacity
query before payment can create headroom. Current balance/headroom is not part
of the solver's access rule. A blocked junk-rupee check is not, by itself,
evidence of a missing unique progression item or a particular unbeatable seed.

The approved fix classifies native rupee/refill grant shapes from
`PouchActorInfo`, independently of Token destination admission. Only the private
Medigoron/carpet sale clones replace the pre-payment capacity query with its
success node. Carpet keeps its specialized buyer and success-only source flag.
Choice, funds, price, actual payment, native truncation and once-only completion
remain. Bottle and equipment capacity queries, pristine repeat transactions and
all other callers retain their original behavior. With merchant shuffle off,
this change adds no merchant transform.

### Other sale paths examined

| Source | Existing contract / affectedness |
| --- | --- |
| Medigoron | Private clone of `SimpleShop/Event120`: affected by full rupee stock before payment. |
| Carpet seller | Private clone of `SimpleShop/Event17`: same pre-payment stock test; normal price 90 is below the starting wallet cap. |
| Ordinary shops / Bazaar | Native shop palette does not admit rupee rewards; do not widen it as part of this fix. Native stock-capacity behavior stays unchanged. |
| Four shuffled one-time Scrubs | `SimpleShopSub_Scrub_Business_OneTime` has no capacity query. `Event55` is the separate repeat consume-vendor path, not an admitted shuffled once-sale. |
| Bombchu Bowling | Admission charges the minigame fee; the inspected flow has no `EventQueryCanAddToPorch`. Not this pre-payment reward gate. |
| Bean salesman | `SimpleShopRoot_3Choices/Event126` has the analogous gate, but the repeatable Bean sale remains unshuffled (`class = more`). |
| Granny | Native funds and empty-bottle gates, no pre-payment `CanAddToPorch`. Non-refill replacements already charge after granting. |

Other original-item completion guards already handled include the six Great
Fairies, Windmill's Storm lesson and the Kokiri shopkeeper's gift. Native
Goron/Zora tunic ownership queries inspected in the Sage flows control
Navi/Serenade branches, not the tunic grant nodes. No additional uncorrected
original-item completion gate is established by this research.

### Merchant hand row: two minutes

Use a new private seed with Medigoron giving a small rupee reward and a private
adult slot-3 baseline with exactly 200 rupees, effective wallet capacity 200,
and the Knife already owned. Accept the 200-rupee offer: payment must occur,
the placed rupees must then be granted, the check must complete once and control
must return. After Save/Continue, verify the randomized reward does not repeat
and Medigoron resumes the native intact-Knife response. Capture the loaded NPC
and `SimpleShop` resources. This row is unplayed; no player seed/save was read.

## Lake shoreline wording

The catalog previously had no row for `LH GS Small Island`, so player output
fell back to that legacy key. The approved display name is **Lake Hylia
Southwest Shore Tunnel Skulltula**. Directions identify the southwest shoreline
landing and crawl tunnel, not an island. Canonical key, actor Hash
`8655370827943125875`, and child/night logic remain unchanged.

Sources: Kareem's shoreline observation (2026-12-12),
[Eurogamer's remake Lake Hylia guide](https://www.eurogamer.net/zelda-ocarina-of-time-lake-hylia)
and [VGC's remake Lake Skulltula guide](https://www.videogameschronicle.com/guide/all-lake-hylia-gold-skulltula-locations-in-zelda-ocarina-of-time-switch-2/).
Naming regressions cover generated spoilers, play notes, hints and saved tracker
identity without modifying older seed files.

## Dodongo Hammer eyes and boss floor

**OBSERVED — Kareem, 2026-12-12, Longshot 4.x, 0.3.11:** adult Link opened
both eye sockets with the Hammer, without inventory bombs or Bombchus, and
entered the mouth/back side of the cavern. This supersedes the reach-evidence
hold in [the round-22 audit](r22-logic.md).
The sockets are `Obj_DodongoCave_CrackWall_A_02`, Hashes
`2004617935862037354` and `13465518230305690104`.

The [remake override](../../src/clawshot/data/world/remake/adult_dodongos_cavern.toml)
now allows `has_explosives or can_use(Megaton_Hammer)` on Far Bridge → Mouth.
The translated rules remain unchanged, explosives still work, and child
ownership of the adult Hammer is not usable access.

**OBSERVED, separately confirmed by Kareem:** he broke the boss floor with the
Hammer. The floor-only promotion removes `and logic_dc_hammer_floor` from
the first half of the remake King Dodongo event. The translated trick remains
false in defaults, and no shipped preset enables it. No player seed settings
were read. The floor change is kept in a separate commit as requested.

His clarified fight used carried arena Bomb Flowers with Silver Gauntlets,
then Hammer hits on the tongue, without a sword. The combat half stays
`((Bombs or dc_bomb_flower) and can_jumpslash)`, retaining the existing remake
local-flower capability. `can_jumpslash` already accepts a usable Hammer.
Hammer alone is not an explosive substitute in the fight. The existing OHKO
and shortcut policies are not changed.

Logic regressions cover adult/child, preserved explosives, Hammer without a
flower-lift capability, flower lift without a floor opener, and the reported
swordless Hammer/strength combination with the trick off. A source-only
two-check replay tests the spoiler/sphere consequence of opening the eyes:
the Bomb Bag Ledge Hammer chest can expose a behind-mouth chest in the
following sphere without a Bomb Bag. This is a small logical witness, not a generated
native seed or another played route.

The expanded access rules can change future fill placements, required-item
analysis and spoilers/spheres. Existing output folders are not rewritten.
The observed eyes/floor/fight evidence does not qualify unplayed staircase
Hammer ignition or any other crack-wall reach; their holds remain.

## Goron City: common brown-rock maze entrance

**OBSERVED — Kareem, 2026-12-12:** adult Silver Gauntlets without Bombs or
Hammer did not open the boulder maze. The public tester report in
[ootrr issue 85](https://github.com/ootrando/ootrr/issues/85) corroborates that
the remake has brown entrance rocks rather than a Silver-only entrance.
Its Center/Right premise differs from this repository: all three inherited
chest rules here still credited Silver alone, as did the extra fourth chest.

Native `Banc/GoronCity/GoronCity_Adult_Dynamic.bcett.byml.zs` and its
`Child_Dynamic` counterpart place the common entrance's `Obj_BrokenRock_A_01`
group at Hashes `3009822989781876601`, `3721220525082878677`,
`1144847674319821543`, `16561044195918001352`. Their pack inherits
`Actor/WallCrack`: life6; `CrackStoneObject` Bomb3237216321 and Hammer85358548
damage rates100; no inherited `LiftableRef`. Silver lifting is not a
replacement for brown-rock destruction.

| Maze branch | Stable chest Hash | Interior barrier; additional common entrance gate |
|---|---|---|
| Left, dark-rock corner | `4402942101476009858` | A02 dark rocks, including `3559172832032073716`; alternative silver row including `7587980043199731531`. Preserve Hammer/Silver inner alternatives, require blast/smash to enter. |
| Center, Gossip Stone pocket | `1176975953041865014` | Brown A01 pocket barrier `13404489088146365032`; blast/smash, not Silver alone. |
| Right, same pocket | `14647422914070455120` | Same brown pocket access as Center. |
| Fourth, silver-ringed chest | `3870071239709713434` | B01 silver rocks; require **both** blast/smash entrance and usable Silver. Native `LiftableParam/Obj_LiftRock_B_01` requests Middle `3064057055`. |

Rock-to-branch associations use placement geometry and the earlier
[maze identity audit](r4-logic-child.md).
They are not a fresh played inventory matrix. The dark A02 pack shares the
generic damage table: that alone does not qualify a new Bombs-only Left
route, so its existing inner alternatives are retained, not widened.

The approved fixes live only in
[adult Goron City overrides](../../src/clawshot/data/world/remake/adult_goron_city.toml)
and the [extra-chest override](../../src/clawshot/data/world/remake/extra_goron_city.toml).
The shared entrance gate also replaces the Silver shortcut on the maze
crate, Gossip Stone and bottled Bugs source. Bottle and crate-breaking
requirements remain; this does not establish that the old standalone rupee
crate exists, nor enable an off-by-default trick. Translated rules, location
identities and item admission are unchanged.

Focused logic/spoiler verification passed **15 tests in 1.92 seconds**:
`uv run --with pytest-xdist pytest -n 2 tests/test_goron_city_maze.py -m "not dump" -q --tb=short`,
BelowNormal/windowless, `CLAWSHOT_WORKERS=1`, native-input variables unset.
Scoped format, Ruff and explicit F821 checks pass for all fourteen changed
Python files. Cases cover no tool, Silver alone, adult Hammer, Silver plus
usable Bombs/Hammer, child Bombs, child Hammer, and bottle retention.

The spoiler regression uses a fully prepared copies-only world with a
synthetic incoming-tool chest and two owned strength copies. All four maze
chests wait until the sphere after a Bomb Bag copy, instead of receiving
false Silver-only opening credit. No native seed is built. The tightening
can change future fills, progression dependencies, hints and sphere logs;
existing output is not rewritten or certified beatable. A released seed
that relied on reaching a needed blasting tool inside this maze with only
Silver could therefore be blocked.

No native seed build, dump test or new game run accompanies this correction.

## Death Mountain Trail bean: observed endpoints, not summit access

**OBSERVED — Kareem, 2026-12-12, verbatim:** “The Bean Sprout outside
Dodongo's Cavern takes me to the Cavern Roof check, then by the entrance of
Goron City. It does not go to the summit.”

The maintainer approved removing the summit bean branch and bare
`plant_beans` trade credit after this played confirmation. Changes are in
[the adult Trail remake override](../../src/clawshot/data/world/remake/adult_death_mountain_trail.toml),
not the translated rules. Public corroboration:
[ootrr issue 284](https://github.com/ootrando/ootrr/issues/284).
No linked spoiler attachment or player seed/save was read.

Read-only native trace:

- `Banc/DeathMountainTrail/DeathMountainTrail_Adult_Static.bcett.byml.zs`:
  adult `Obj_SmallFarm_A_03` Hash `14786437737796557996` links the child soil
  `18350441421271687772` and directly references Guide rail
  `10949434005966762707`; adult-only Presence.
- The rail is closed, **10 points**. WaitFrame180 stop:
  `(-41.879,126.350,-25.461)`; WaitFrame30 stop:
  `(-27.000,125.887,-11.500)`. DestinationAnchors
  `12712417337813587535` and `17172508224328295614` align with those stops.
- Point/control envelope tops at y127.067. The first uphill brown A01 rock
  `14984065111564053892` is at y135.150; summit Gossip Stone
  `7368081947113185901` is at y198.464. These are authored positions, not
  measured jump/climb limits.
- `Pack/Actor/Obj_SmallFarm_A_03.pack.zs` identifies
  `ActorLogicBeansHoleAdultActor`. Its native AI uses the `Plant` link to
  read the soil's `IsPlantedMagicBean_SmallFarm` state and creates the held
  `leaf` actor; the unrelated underground `Obj_Plant_MagicBeanLeaf_A_02`
  exit flowers are not this ride.

The native roof reward is `Obj_Heart_Piece` Hash `715147239509454487` at
`(-39.661,122.212,-26.001)`, below the first stop. This aligns with the
played roof dismount. The city-side stop is an approach landing within
the existing `Death Mountain` region, not a new direct warp into the
`Goron City` scene. The native entrance request still names
`DeathMountainTrail_ToGoronCity` and `GoronCity_MountainTrailSide`.

The existing adult roof bean rule is retained, including child-plant and
plot-access requirements; damage/backflip and Hover alternatives remain
excluded. The ordinary Trail → Goron City exit stays `True`, so reaching
the reported city side is not lost or newly gated on beans.

Trail → Summit now needs the retained blast/smash route or existing off
Hover trick, not beans. No new mid-ride dismount/climb trick is qualified.
`guarantee_trade_path` has one direct world consumer, `DMT Trade Eyedrops`.
Its bare `plant_beans` shortcut had no independent route certificate.
Timer-disabled trade, blasting, stopped Goron, and separately guarded
Hover/Bolero/Crater alternatives remain, including the latter's local
bean clause. Other areas' bean rules are unchanged.

Focused verification passed **33 Trail logic/spoiler tests in 12.29 seconds**:
`uv run --with pytest-xdist pytest -n 2 tests/test_world_remake_adult_trail.py -m "not dump" -q --tb=short`,
BelowNormal/windowless, `CLAWSHOT_WORKERS=1`, native-input variables unset.
Format, Ruff and explicit F821 checks pass for all fifteen changed Python
files. The related Crater control file also passed all **55 cases** in the
preceding combined selection; its bean/Hammer/heat rules were not changed.

Existing roof regressions are retained; new cases cover planted/child-planted
summit refusal, real rock-breaking access, city connectivity, and trade routes.
A synthetic incoming-tool/summit pair keeps the real roof pickup in the
opening sphere while summit progression waits for the rock breaker. This is
a logical witness, not a generated native seed or a played patched output.

Native route provenance is field/link readout, not a rendered ride or a
played patched result. The later private item-fix acceptance mod does not
play-qualify this bean route. External AINB decoding used the existing
unmodified GPL decoder outside the repository; no decoder code or decoded
native records are added here. No player seed or save was read.

## Community Well water: Kareem-approved, unplayed

The maintainer forwarded Marioman64's Discord report (2026-12-12) of a
western Well floor pickup apparently in logic without Scale or Lullaby,
despite deep water. This is community evidence, **not a Kareem-played
qualification**. The reported check identity was tentative.

There is one placed native `Obj_Dungeon_SmallKey` in the Well:
Hash `17649154319341333603`, room3, western coffin hall at
`(-62.333,100.890,-18.493)` in
`Banc/BottomOfTheWell/BottomOfTheWell_Static.bcett.byml.zs`.
It maps to `Bottom of the Well Freestanding Key`, displayed as
“Well Floor Key Pickup”; it is not a room9/B2 floor key.
The [inherited location rule](../../src/clawshot/data/world/bottom_of_the_well.toml)
is `Sticks or can_use(Dins_Fire)`, with no drain or diving requirement.
The [floor-key adapter](../../src/clawshot/patch/floor_keys.py) preserves
the actor's position, physics and source lifetime; the room3 module retires
it with `BottomOfTheWell_Level_Room_03_Get_SmallKey`.
The earlier [pickup acceptance](r18-keys.md) does not establish pre-drain
access. The source admits its own key or the constrained rupee replacement,
not arbitrary progression items.

The key itself is above the authored flood surface. The likely missing
prerequisite is the **approach to the western coffin hall**, not diving
down to a key on the basement floor:

- West approach water: `Obj_WaterPlaneDynamic_A_01`
  Hash `12314379229464622672`, `(-32.231,99.899,-18.420)`.
- Its `Phive.Placement.GroupID=8931` matches
  `GroundControlActor_ResidentMoveTo` Hash `8321247507807386485`.
  `PhiveHeader.PlacementGroups[].TypeData.Transforms` authors a
  y99.184 → y94.023 group movement, a **5.161m drawdown**. Applied to the
  placed water surface, the calculated low target is approximately y94.738.
  This is authored relative motion, not a measured pool-floor depth or
  proof of a particular Scale tier's reach.
- The native room1 module
  `Logic/BottomOfTheWell_Level_Room_01_Prefab_c8ac.logic.module.ainb`
  binds four water controllers and records
  `BottomOfTheWell_Room_01_WaterLevel_Down` from their movement completion.
- `Obj_TriForcePoint_A_10` Hash `4188361037485949024` uses
  `GameParameter/ReplaceEventParam/Obj_TriForcePoint_A_10` to request
  `BottomOfTheWell_Level_Room_01_Ocarina`.
  `Event/EventFlow/BottomOfTheWell.bfevfl.zs` checks the recommended
  melody, plays `Dm_SY_Ocarina:PlayOcarinaSequence` with MelodyType0,
  and transitions to `BottomOfTheWell_Level_Room01_WaterLevel_Down`.
  EventSetting resolves that name to
  `BottomOfTheWell_Gimmick.bfevfl.zs:WaterLevel_Down`, whose Event1 and
  Event6 set `BottomOfTheWell_Room_01_Blow_Ocarina` and
  `BottomOfTheWell_Room_01_StopWater`.
- The [remake Well walkthrough](https://zeldacentral.com/games/ocarina-of-time-remake/walkthrough/bottom-of-the-well/)
  corroborates Zelda's Lullaby on the Triforce lowering the water, followed
  by the western water-pit/grate route to the crypt.
  Room9 dirty-water actors at y87.311 are distinct from the moving B1
  group; do not interpret this as draining every basement pool.

**Kareem-approved, unplayed:** on 2026-12-12 Kareem approved applying both
community restrictions: “we can apply both now, I'll confirm in game eventually”.
The remake override now changes only `Bottom of the Well Freestanding Key` to
`(Sticks or can_use(Dins_Fire)) and can_play(Zeldas_Lullaby)`.
This retains the fire/puzzle condition and adds the supported drain route
for the western approach. It does not gate the whole Main Area on Lullaby.

No Silver/Golden Scale alternative is inferred from water coordinates.
The exact dive depth, Scale tier and retrieval/dismount bypasses remain
unqualified. The 5.161m number is drawdown, not required diving depth.
Kareem's approval is not a played confirmation of the passage or a Scale bypass.

## Community child Spirit metal wall: Kareem-approved, unplayed

Marioman64 reported that a first-floor Slingshot substitute no longer works
because the remake's metal wall is wider. The likely match is the Stalfos
bridge room, Banc room2, rather than every child projectile check.

Native `Banc/SpiritTemple/SpiritTemple_Static.bcett.byml.zs` binds:

- `Obj_SwitchHit_A_03` Hash `14462237492087080970`,
  `(-51.900,104.737,-58.581)`.
- `Obj_SpiritTemple_FallNet_B_04` Hash `12594774514080527410`,
  `(-51.900,104.811,-57.220)`, approximately 1.360m in front of the
  switch along z.
- The fall-net pack's
  `Phive/ShapeParam/Obj_SpiritTemple_FallNet_B_04__Physical_01`
  has an authored overall x span3.600m and y span8.200m.
  Its rigid-body entity is `GroundObject`, not a merely visual curtain.
  These are native collider bounds, **not a comparison measured against
  the N64 wall**, nor proof that every possible straight shot is blocked.
- `Logic/SpiritTemple_Level_Room_03_Prefab_e2d9.logic.module.ainb`
  connects the hit-switch state to
  `SpiritTemple_Level_Room_03_BoardNetFall`, whose EventSetting selects
  `SageOfSpirit_FocusOnGimmick.bfevfl.zs`.
  Event194 returns the event Bool that activates the net; the module saves
  `SpiritTemple_Room03_BoardNet_On`. The scene's green Bubbles follow that
  flag. The native switch uses the generic `SwitchHitOnce` behavior;
  this readout does not establish a Boomerang-only weapon whitelist.

The [inherited lobby exit](../../src/clawshot/data/world/spirit_temple.toml)
to `Child Spirit Temple Beyond Metal Bridges` has two separate clauses:
an enemy/fight capability and
`Boomerang or Slingshot or (has_bombchus and logic_spirit_child_bombchu) or (Silver_Rupee_Spirit_Temple_Child_Early_Torches, 5)`.
The Slingshot alternative in this **bridge clause** is the suspected
false access credit. It exposes:

- `Spirit Temple Child Bridge Chest`, native
  `5309180490719879013`, room2, unconditional once across.
- `Spirit Temple Child Early Torches Chest`, native
  `5703423643219134246`, room4 far side via the Anubis crawl-hole, still
  requiring its separate fire condition.
- The region's five early-torch silver rupees, bridge flying pots and
  Anubis pots, plus the route to `Spirit Temple GS Metal Fence`.
  The token retains its own Boomerang/rupee/trick collection rule.

The [remake Spirit walkthrough](https://www.eurogamer.net/spirit-temple-walkthrough-zelda-ocarina-of-time)
explicitly uses Boomerang on this first bridge crystal, then crosses to
the corner chest and Anubis crawl-hole. It separately uses Slingshot on
the **higher child-climb/Lizalfos-room crystal** for the Bombchu chest.
`Child Spirit Before Locked Door` is also independently reached from the
lobby, so externally available keys can matter without this bridge.

**Kareem-approved, unplayed:** the same 2026-12-12 approval permits removing
only Slingshot from the lobby's remote-switch bridge clause. The remake
override retains the fight clause's Slingshot use, the five-diamond
alternative and unrelated projectile rules. The existing unverified
Bombchu trick remains off and cannot be enabled as a qualified remake route.
The independent higher child-climb Slingshot route and its existing five-key
condition remain unchanged. Boomerang is not required for the whole child temple.
Native bounds and community/public-guide agreement corroborate the restriction;
they are not a complete all-angle line-of-sight oracle or an in-game result.

## Community stick hover: record only

Marioman64 also reported “deku stick hover works on this version”
(2026-12-12). Exact build, inputs, repeatability and qualified reach were
not provided. No dedicated stick-hover predicate was found in the current
world data. This community trick report is not promoted into base logic,
not used to bypass the Well water or Spirit wall, and does not enable or
introduce any public trick setting.

## Approved water/bridge verification

Focused route regressions passed **24 tests in 2.17 seconds**
(`tests/test_community_dungeon_routes.py`, two pytest workers,
`CLAWSHOT_WORKERS=1`, BelowNormal/windowless, native-input variables unset).
Existing world/remake and adult-Spirit caller selections also passed.
Scoped format, Ruff and explicit F821 checks pass for all sixteen changed
Python files.

Cases cover each retained fire branch, playable Lullaby versus absent
song/ocarina, no Scale-only bypass, Boomerang versus Slingshot at the bridge,
Slingshot's retained combat role, four/five diamonds, adult refusal, the
unverified Bombchu configuration rejection and the separate higher climb.
Synthetic incoming-song/tool witnesses keep the affected key/chest out of the
opening spoiler sphere until Lullaby/Boomerang is collected. They are logical
witnesses, not generated native seeds or played qualification.

## Native resource and unchanged-path verification

The initial focused selection passed **31 native tests in 90.26 seconds**:
dedicated digging model/animation/effect resources, composed shared writers
and the merchant private-sale gates. After the shuffle-scope correction below,
the merchant native file passed **13 tests in 32.69 seconds**, including the
new shuffled/unshuffled Carpet cases. These selections overlap; they are not
44 distinct tests. Native runs used two pytest workers,
`CLAWSHOT_WORKERS=1`, BelowNormal/windowless and a clear game-process query.

The first merchant-off comparison exposed a real scope bug: the eligible gift
list still includes both NPC merchants when only chests are shuffled.
Classifying that entire list enabled the new bypass on the unshuffled native
Carpet refill. Classification is now activated only for a merchant whose
location type is actually shuffled. This also avoids the new pouch-table
read when those sources are off. The correction passed **99 gift/merchant
synthetic tests in 3.33 seconds**, then the native cases and byte comparison.
Native repeat entries remain unchanged.

Against the original-main writer, native inputs give identical decompressed
and recompressed bytes for every resource in each unchanged path:

- Heart Piece digging reward: **20 resources**, identical transform keys.
- Song of Time digging reward: **21 resources**, identical transform keys.
- Gift shuffle off: identical spec/settings and **26 gift resources**;
  no new merchant capacity bypass.

This is exact fixed-placement writer/resource parity, not a claim that full
seed folders remain identical across the separately approved logic changes.
Existing Goron flower/maze caller regressions also passed **7 tests in
3.07 seconds**. No whole synthetic suite, whole-dump sweep, runtime boot,
in-game check or player seed/save read was performed.

## Private hand packets: built, not played

Two hand packets are complete and **unstaged**, sharing one already-built,
oracle-checked private acceptance mod from
`caebafde1acf2fcdd038c7c0623c089af749f7ea`. A second native build was unnecessary:
that private mod supplies both the non-heart digging and rupee merchant rows.
Each packet has its own independent library-derived slot-3 baseline,
provenance, checksum manifest and two-minute checklist. All **207 referenced
files per packet** passed hash verification; the mod files are shared.
No player's seed/save or real profile was an input or output.

- **Digging, 2 minutes:** Boomerang reward, child, unclaimed prize and night
  access via Sun's Song. The library source had debug Boomerang ownership.
  Only the new copy clears its stock, `IsGet` and get-event history; source
  hashes remain unchanged. This permits checking an actual new grant.
- **Medigoron, 2 minutes:** Rupees (20) reward, adult, exactly 200 rupees,
  effective capacity 200 and Giant's Knife already owned. Payment must leave
  zero before the reward raises the balance to 20. The fixture retains the
  native small-wallet cell for that 200 cap; the native tier named Adult
  Wallet holds 500 and must not be substituted merely because Link is adult.

Inspection of the composed, written mod confirms the carrier pack and
ActorInfo select the private neutral user; its `Wait` and `Digging_Hit`
assets are both `@Blank`. The written private Medigoron sale bypasses capacity,
while the original native capacity query remains. This is output-data proof,
not a runtime-loaded-resource line or a visual/payment result.

Both rows remain unplayed, including their relocated spawn suitability,
actual grant/payment, cleanup and save/continue behavior. Runtime load proof
and the observed result are still required. No game, launcher, staging tool
or Longshot-folder write was performed. The Well/Spirit restrictions remain
Kareem-approved and unplayed. No new resource-table input was added.
