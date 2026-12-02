# Round 25 — entrance shuffle research (cs25f)

**Current phase: FROZEN — verified-return Bolero rule and Crater certificate native for EVERY seed.**
Child of `6dca38b2`; focused99 + native3 first-attempt cases passed; paired semantic graph preserved.
No rebase/merge, sweep, build, boot or staging; EN-01's original packet remains immutable.

Research only, `r25/entrances`, `openai-codex/gpt-6.1-sol`, 2026-11-30. Base/main at staging:
`0203456e40af39dbce0b59cefd177145ce978a0d`. No product, setting, world, fill or location changes;
no gates, sweeps, seed generation, game starts or runtime builds. Entrance shuffle remains unsupported.
**READY (merge), docs only.** Prototype built/dry-run; Claude reports title boot PASS for both arms.
Doorway routing is **not played**. One optional three-minute natural-save walk is staged, not a merge gate.

## Scope, sources and earlier evidence

Read the round lineup/ownership and architecture/orchestration/data/world/decision references before tracing.
The earlier-plan search preceded native reads. Relevant inherited boundaries:

- `04-world-format.md`, Reachability/Not carried over: exits currently name target regions, not physical door
  identities; `savewarp`/boss-room metadata were dropped. The time search exists, but current time-access
  shortcuts are not an entrance-shuffle proof. `r2-world.md:77-106` records those original decisions.
- `r9-sheik.md:8-85`: Prelude and adult return depend on Forest **quest completion**, not owned Forest
  Medallion. Free time travel changes a pedestal binding and Sheik presence, not arbitrary destinations.
- `r17-bugs.md:5-21`, updated by `04-world-format.md`'s no-save-warp certificate: indoor songs work;
  child Bolero cannot walk out; Colossus is warp-exit-only at either age by Kareem's later ruling. A reward
  at the arrival cannot provide its own escape, and owning Farore's Wind is not a saved return point.
- `r19-scenes.md:7-47`: caller boundaries, ordered story writes and event history survive a lesson skip;
  the cinematic, item reward and exit are different contracts. `r19-audit.md`, sections3a–3b, warns about
  landing/reload hangs and map-visit state; another project's report is not a reproduced Clawshot defect.
- `r23-overview.md` / `r24-overview.md` and their scene/pickup records: no entrance feature merged.
  The roof incident was closed without reproduction; it is not evidence that scene reload repairs entrances.

Native build: `e0f3ccfa`, read-only `E:/Games/Hookshot/romfs`. Private research/output:
`E:/OOTRemake/work/r25-entrances/`. Compressed native BYML was read with Clawshot's format readers;
existing decoded EVFL and complete AINB exports supplied caller facts. The Abyss AINB YAML exports contain
node/string inventories, **not complete connection/parameter evidence**; complete historical exports are
under `work/r4-fast-start/ainb_json/`. No prohibited project source was opened.

sloperinaGZ `docs/FINDINGS.md` **§1, Memory and save data**, was read before tracing. Its facts distinguish
saved fields, transient state, Struct members and BoolExp formulas; fixed String64 indices are not a
portable save schema. §§5.16/5.18 supply a concrete warning about mismatched door/pad arrival contracts.
GPL material is facts-only; no implementation or decoded game trees are committed. Public comparison
notes are not substitutes for native evidence or played acceptance.

## 1. The destination is explicit, but an entrance is more than two strings

**Yes for cross-Banc exits.** A placed `FieldAndDungeonEntranceEventRequestActor` carries instance
`Dynamic.NextBancParamNameChild`, `NextBancParamNameAdult`, `NextStartPosName`, `NextEventName`, and
`FirstEventName`. Optional first/repeat-event predicates, alternative layers, air starts and map-icon
behavior are part of the contract too. These are actual names, not N64 entrance indices.

Native sources:

- `Pack/Actor/FieldAndDungeonEntranceEventRequestActor.pack.zs`, members
  `Component/Blackboard/BlackboardParamTable/BancChangeEventRequest...bgyml` and
  `AI/BancChangeEventRequest.root.ainb`: the destination/first-event fields are instance parameters;
  `QueryBancChangeEventRequestArg` supplies the event arguments.
- `RSDB/GameBancInfo.Product.111.rstbl.byml.zs` resolves a Banc row to its load resources.
  Destination `StartPos` actors in the target Static/Dynamic Banc identify position/rotation.
  They are not interchangeable with an ordinary `DestinationAnchor` or with an event-starting actor.
- `Event/EventFlow/Dm_SY_BancChangeGo.bfevfl.zs`, **Event50** reserves the Banc with
  `NextBanc`, `NextStartPos`, `BootEventName`, and **EventStarterName = NextStartPos**; **Event0** uses
  the alternate air start while retaining the ordinary starter. The map load/arrival follows that request.
- sloperinaGZ FINDINGS §5.18: door reservations and song-pad reservations differ in starter/boot-event
  policy. Its pad crash is external evidence, not our played result. Native Event50 independently confirms
  why editing only the map/start strings can select a non-existent event starter.

Private `probe.py` scanned native Bancs, retaining **2,091 relevant actor records across151 files**;
162 records are `FieldAndDungeonEntranceEventRequestActor` placements (age/alternative copies included,
not162 distinct shuffle slots). The filter is a research inventory, not a complete entrance census.
An initially empty owning-group column came from formatting typed U64 Hashes with `str` instead of
`int`; the printed zero exposed it. The corrected comparison found947 records with owning groups.
The prototype never depended on that diagnostic column.

### Feasibility by transition kind

| Kind | Native storage / qualification | RomFS feasibility and first-pool decision (proposal) |
|---|---|---|
| Cross-area loading zones, dungeon mouths | Instance Banc destination/start/arrival bundle, shared Banc-change flow, target GameBancInfo/StartPos | **Direct data edit demonstrated structurally in both directions.** First candidate pool: explicit, generic-departure paired dungeon mouths; not all doors. |
| Ordinary house/shop or in-dungeon room doors | Physical door actors/AI and movement/open flows; not necessarily a Banc boundary | **Not a generic destination-string shuffle.** Separate census required; do not mistake opening/room streaming for a cross-scene exit. Keep out initially. |
| Grottos | Placed request actors link local anchors; `GimmickFlow_Common:HidingHole_Entry_01` / `HidingHole_Exit_01` warp locally inside their overworld Banc | Same-Banc anchor reassignment is plausible; cross-Banc grotto shuffle needs a new transport/event contract. **Not demonstrated by the dungeon prototype; exclude first.** |
| Boss entrances | Boss arenas and door/room/encounter machinery belong to the dungeon; a physical boss door is not automatically a separate scene row | More than an exterior destination swap; completion/respawn/reward coupling must be separated. **Exclude first.** |
| Warp songs | Shared ocarina warp dispatcher, named destination starts, pad-specific arrival | Data-retargetable caller, but one-way, age/instrument/return safety and distinct starter policy. **Separate later pool.** |
| Owl flights | NPC/cinematic flows and explicit landings, not ordinary two-way doors | Data candidates with source/story/camera dependencies; **exclude first**. |
| Blue warps / sage returns | Boss clear, sage/reward/quest chains and reserved landings | Destination exists, but changing it must retain completion, reward and world-restoration order. **Exclude first; do not pair by boss location alone.** |
| Sheik scenes / free time travel | Song lessons, story transitions and pedestal era change are distinct mechanisms | Free time travel is not free destination travel. Keep native lesson/return policy; **exclude from entrance pool**. |

The latter rows are refined by the caller trace below. Feasibility means a writable native contract,
not a claim that every combination works on Longshot or emulators.

### Ordinary doors and grottos are not all scenes

`Common_Dungeon_OpenDungeonDoorSingleMove.bfevfl.zs` **Event27** moves Link to `PreOpenPos`;
Events36/0 use `EventPlayerOpenDoor`. This is local movement/opening, not a Banc reservation.
Kokiri house doors are placed in the same forest Banc as their interiors; the special opening-house
`Obj_Kokiri_Door_A_01` uses `OpenEventName = Dm_Kokiri_0045`, with the Saria/visit-state scene described
in `03-game-data.md` §14. Do not globally replace that event to obtain an interior shuffle.

Concrete grotto chain: `DeathMountainCrater_Adult_Static`, request actor **9691223358851344835**
(`HidingHole_Entry_01`), its `Gimmick_Ocarina_Appearance_01_Common_2983` group and linked local anchors;
exit request **4032113440286377236**, `Gimmick_GetOnMagicBeanLeaf_A_02_Move_65e4` group.
`RSDB/EventSetting` maps both requests to `GimmickFlow_Common`. Its **Event59** uses
`EventPlayerWarpToStarterLinkAnchor(DestinationAnchor, HidingHole_HoleEntrance)`; **Event90** targets
`HidingHole_HoleExit`; **Event190** walks toward `HidingHole_FieldExitGo`. There is no destination Banc
in that local transport contract. Link references disambiguate repeated anchor names among grottos.
Preserve the trigger/cover, local binding, exit staging, horse handling and autosave, not just an anchor's Name.

### Warp callers, rather than an entrance-number table

Current-native flow/pack probe: `work/r25-entrances/warp_probe.py`, `warp-probe.json`,
`reserve_banc_change.json`, and `warp-findings.md` with per-entry/event citations. The traced flow
reservations share `GameSystemActor.EventReserveBancChange`; its pack module writes unsaved
`Sequence_Reserved*`, then Sequence performs the load. Named starts are mirrored in
`Banc/BancBasedResource/StartPos.byml.zs` (and the AoC1 table). The runtime's table-versus-actor
lookup is not established, so this prototype reuses both existing names and existing coordinates.
Flow warps normally use an **empty starter** plus PlayerPos/timeline arrival; native empty boot
events also exist. That does not make a door's StarterPos arrival safe at a song pad.

**Warp songs:** `Dm_SY_Ocarina:PlayOcarinaFree` calls `OcarinaWarp` with explicit
`ChildBanc`, `AdultBanc`, `NextStartPos`, `MessageId` parameters:

| Song | Call event | Destination family / start |
|---|---|---|
| Minuet | Event77 | SacredForestMeadow / ForestMinuet |
| Bolero | Event15 | DeathMountainCrater / FireBolero |
| Serenade | Event16 | HyruleField / WaterSerenade (Lake is within Field) |
| Requiem | Event17 | DesertColossus / SpiritRequiem |
| Nocturne | Event18 | Graveyard / ShadowNocturne |
| Prelude | Event20 | Market / LightPrelude |

Reservation events22/291/296 choose the age/story path. Retargeting is RomFS-feasible but **not merely
changing the three destination strings**: ordinary arrival branches on the melody played, not the
place reached. Adult Prelude can invoke `AllSage:GetArrowLight_OcarinaBackTimeTemple` (Event311);
child Prelude after Nabooru's capture can boot `SageOfSpirit_OcarinaBackTimeTemple`, using Temple
coordinates. Serenade/Requiem set `HidingHole_AFK_ON`; Prelude also resets Richard's timer.
Warp prompts would otherwise name the old destination. `EventQueryPlayerIsAbleWarp` remains opaque;
do not broaden permissions or remove the existing instrument/return guards from this scan.

**Owls differ:** Trail owl actor **12462382357514187119** uses
`Npc_Kaepora_DeathMountainTrail/Event45` to reserve Kakariko child at `FromMountainTrail`, booting
`Dm_DeathMtTrail_0035`. That boot contains Kakariko-specific Link/owl positions, so it cannot travel
unchanged with an arbitrary new map; preload must change too. Lake owl **8515476870752834170**
instead reaches `Dm_LakeHrl_0011/Event53`, a local position/rotation warp within HyruleField child,
plus terrain/camera/owl handling. Cross-Banc Lake owl shuffle would add a transport, not retarget a
native exit row. Existing `owl_skips.py` owns talk changes in both NPC flows; future edits must compose.

**Blue warps:** `Gimmick_Warp_FromDungeon_061c` binds a boss-room area, pad and request actor.
`RequestEventName` resolves through EventSetting to `Dm_SY_BancChange_EscapeDungeon`; Jabu's first
escape also uses `Dm_InsideJabu_Jabu_0050`. First/repeat-clear branches differ. Child stones are granted
by destination scenes; adult medals are granted in SageRoom, followed by completion/restoration and
literal exterior landings. Repeat arrivals still have destination-specific timelines. Rewriting only
the final Banc can lose rewards/quest writes or run a cutscene in the wrong geometry. The same request
names also appear in DreamWorld boss-rush stages; their override behavior is not established here.
RomFS feasibility is **partial**: a later design could preserve the complete first-clear chain and
append an age-correct hop after its final native arrival (extra load), with a separate repeat branch.
That is an unbuilt proposal, not permission to omit any completion, reward or clock writer.

**Sheik / free travel:** Sheik lessons have no Banc reservation; Link's local staging and Sheik's
disappearance are not a new destination. Nocturne's Kakariko handoff is instead attached to seven
Kakariko-bound exit actors through `AddEventFlag`/`AddEventName=KakarikoVillage_Arrive`, then
reserves the burning/Alternative scene chain. These keys belong to the target, not the physical source.
Pedestal travel reserves Market child/adult with **absolute vectors and empty start names** in
`Market_Child_Field_ChildToAdult` / `Market_Adult_Field_AdultToChild`; the first pull separately passes
through `DoorOfTime`'s SageRoom/Rauru chain. Existing `age.py`/`door_story.py` preserve those contracts.
Free-time-travel is not a general warp pool. Farore's Wind uses its native established point and
`FaroreWindArrive`/Banc extra state; owning it alone remains no return certificate.

**Dungeon/boss distinction:** Jabu has both the normal entrance actor and the fish/eating flow
`Get_StoneOfWater:StoneOfWater_JabuJabuEat/Event1`; both would need retargeting. Main-game boss rooms
are inside their dungeon Bancs, with boss-room StartPos/GameSafety/encounter state, not separate
`*Stage` scenes. DreamWorld's similarly named stages are boss-rush areas, not replacement main-game
boss destinations. Boss shuffle would add cross-Banc transport and encounter/respawn handling.

## 2. Save, respawn, reload, time and state

Evidence: current `GameData/GameDataList.Product.110.byml.zs`; full native `Sequence` graphs,
`Banc/GameBancParam/*`, `WorldMgr/WorldParam/*`, `RSDB/GameSafetySetting` and arrival flows.
Detailed private citations/node indices: `work/r25-entrances/save-time-findings.md`, with current
full decodes in `ainb_json/Sequence/` and readable `seq_txt/`. A parent read-only probe independently
confirmed the location/reservation save indices below and **18/18** key Sequence exports byte-matching
the historical full exports. Event-flow references below use historical same-build exports; this is
static evidence, not execution. No binary/runtime experiment was done.

### What location survives a save

The schema marks `Sequence_CurrentBanc` (String64), `PlayerStatus.SavePos` (Vector3),
`PlayerStatus.SavePosRadY` (Float) and `Sequence_IsChildhood` (Bool) saved in progress file0.
The `Sequence_ReservedNextBanc`, reserved start/position/starter/boot-event fields are **unsaved**
transition requests. No saved entrance-name/previous-door field was identified in the traced schema
and callers; that is not proof that every unnamed/native state field has been explained.

`PlayerStatus.CurrentPos` has save index **-1** in the native schema, unlike `SavePos` (index0).
This contradicts sloperinaGZ FINDINGS §9.7's statement that a save stores both; the schema and
the actual Continue caller, not that external sentence, are the basis here.

| Operation | Traced native mechanism | Consequence after a moved door, not played |
|---|---|---|
| Save then Continue / + menu Load | `TitleToMainWithLoadSave` nodes5–12 and `_LocalModule_bde133631675` build `ChangeBanc` from saved CurrentBanc, SavePos and facing; empty start-name, no arrival boot request | Returns to the saved **destination Banc's safe point**, not automatically the old exterior or the shuffled source mouth. The safety search can adjust the final position. |
| Death → Retry | `DmF_SY_GameOver` returns Retry; `Retry.module` uses CurrentBanc/SavePos/facing, with optional last-game-over save and `OnLoadGameSaveData` | Reloads the actual selected saved destination state, not the shuffled source. Native life refill to three hearts is separate. Do not promise the exact death tile or last door. |
| Void-out | `DmF_SY_FallDown`: PlayerAbyss → TraverseAroundAndWaitCreateActor → PlayerPostAbyss, no Banc reservation | Same-Banc restart point, which local restart-area/anchor logic can update or invalidate after entry; not a general savewarp home. |
| Scene reload | A save reload follows Continue; a physical re-entry or same-scene warp instead follows its requested start/arrival contract | “Reload” is not one operation. No reserved entrance survives an ordinary save load; re-entering the moved mouth still uses the patched route. |

`OnLoadBancParam` selects an explicit valid start-name or the provided vector; `SceneBeginning` runs
`SeqQueryPlayerSearchSafetyPlace`. Local `InvalidateRestartArea`, `HoldSensorHitInfoSendSwapRestartPos`
and `HoldSensorHitInfoForceEnableRestartPos` mechanisms matter after landing. Quest-selected
`GameSafetySetting` no-escape areas/anchors and warp prohibitions remain live. Therefore “Continue
uses the new dungeon” is a caller deduction, **not certification that any arbitrary landing/save is safe**.

**Concrete entrance-keyed exception:** `HountedWasteland_Field_Restart` chooses the Fortress/Colossus
restart side using saved `HountedWasteland_ArrivedFromColossus`. Arrival entries
`FromColossus_ArriveWasteland` / `FromGerudoFortress_ArriveWateland` write it. Keep it with the
destination-side entry contract; no universal “respawn ignores entrances” claim is justified.

### Age, clock, music and persistent scene state

- `LoadBancImpl` nodes19–36 applies destination GameBancParam `IsForceSwitchChildOrAdult` and
  `IsChildWhenChangeBanc`. The traced overworld child/adult variants force that era; ordinary dungeons
  preserve incoming age. Doors choose their age-specific destination row, and some additionally select
  an Alternative variant. No era may be manufactured with Longshot's debug-age control.
- Ordinary door transport does not imply a clock reset. WorldMgr time is global, but per-Banc sun/moon,
  indoor/fixed palettes and `IsSunSongMakesMiddleTime` affect presentation/song behavior; story flows
  can explicitly set time. Dodongo clear sets noon; Water's escape sets5:30. The saved clock field was
  **not identified**; no guessed field is proposed for writing.
- Preserve the existing clock-ready chain (`04-world-format.md`, Time of day / Door modes;
  `r16-time.md`, superseding rc7 follow-up): `HyruleField_ArriveEntrance`, Impa's real send-off and the
  first-adult hold are distinct. A relocated entrance or warp can bypass their native writers. Do not
  infer that a daytime fixed-palette scene proves a working global clock, or pre-mark the writers.
- `Dm_SY_BancChangeGo` changes scenery using the target Banc; `OnLoadBancParam` node21 applies its
  `SoundSceneryName`. `AfterLoadSaveData` resets/synchronizes sound. Music also depends on global
  story flags: the inherited missing-owl-panorama BGM interval in `03-game-data.md` §46 is a concrete
  example. No generic per-door music table was identified; wrong arrival history can still affect music.
- Arrivals write saved state keyed to **how** the destination was entered. Native
  `Dm_SY_BancChangeArrive_DeathMountainTrail_03` starts Event393→392→394: GoronCity=false,
  DodongoCavern=true, MountainCrater=false in the `MountainTrail_ArriveFrom*` family; those flags affect
  Tektite creation/presence. River arrivals affect blue Tektites; Training Ground records entrance
  use; first adult Field and Lost Woods arrivals have their own histories. Specialized departures
  reset Kakariko Cuccos or record Goron City approach. Treat arrival and departure as separate writers.
- Banc-change/load reset calls include reset types0 and8; day change uses type1 (NPC schedules).
  Their interpretation as reset-mask bits is an inference supported by call sites, not a claim that
  every persisted puzzle resets. Permanent collection/quest state retains its native flags and IDs.
  Visit/title-card and explored-room state must still be checked by normal entry, not teleport.

**Prototype-specific risks:** neither dungeon forces age, but Gohma's native blue warp reserves
`KokiriForest_Child` without an age branch; the forced-child destination implies an adult Deku clear
could become child. King Dodongo's escape independently chooses its native Trail landing and noon.
The prototype moves the Deku first-arrival/quest bundle to Trail's entrance as intended, but neither
blue warp is retargeted. **Do not clear bosses in WALK-01.** Native `OptimizeChangeBancUnits` prefetch
metadata in GameBancParam is also unmodified; exit-linked prefetch anchors remain in place.
Whether stale prefetch merely wastes work or affects loading is **unproven**, and title boot does
not exercise those routes. Production must trace/update prefetch along with routing.

## 3. Minimal implementation proposal — not product authorization

Proposed by cs25f; maintainers decide admission/defaults. **Should a first experimental option shuffle only
paired generic-departure dungeon mouths, leaving boss doors, blue warps, grotto/local doors, songs and owls
native?** Posted to the round thread; no option is added here.

1. **Physical entrance definitions, separate from translated world files.** Stable ID = source Banc path plus
   actor Hash, or flow/entry/event for an eventual flow-based endpoint. List every child/adult/alternative
   copy, source world region, source rule, reverse endpoint, target Banc/StartPos, arrival/starter policy,
   optional first-visit predicate and evidence. Distinguish a room door, local teleport and cross-Banc edge.
   Never use a list position, visual door name alone or an N64 entrance index as its identity.
2. **Paired topology before item fill.** A permutation of paired endpoints changes both outward and return
   edges atomically. Swapping A→a and B→b gives A→b, b→A, B→a, a→B; it does not silently make an
   independently shuffled one-way pool. Validate all age/layer copies, safe landing, target starter and
   target availability; forbid unsupported age/air/story combinations rather than guessing.
3. **World model.** Resolve entrance IDs into the seed's actual target regions before reachability/fill.
   Source physical access/locks remain at the source; dungeon traversal, checks, keys, boss completion and
   hints remain with the destination dungeon. A moved door does not move its checks or change their IDs.
   Add explicit arrival/time/age/return metadata where the existing region-only edge loses information.
   Do not enable `entrance_shuffle` while leaving `ensure_tod_access` shortcuts or native edges active.
4. **Fill and proof.** Use the resulting topology for every assumed-fill stage, key constraints, first-pull
   minimum/return-kit proof and sphere/softlock replay. Preserve child-prefix chronology and age-usable
   escape inventory. The native verified-trap scope is not enough to certify newly created entrance traps:
   qualify and include all new arrival/return components. No unconditional savewarp edges; Farore's Wind
   ownership supplies no established return point. Songs cannot rescue their own acquisition frontier.
5. **Patch.** Validate expected actor/type/route values; compose route changes with existing Banc writers;
   transplant the compatible destination bundle, including first/repeat events, while retaining source
   triggers/anchors/Hash/locks. Write both reverse directions and every layer copy, update resource sizes,
   and decode/inverse-check the complete written trees. Add every new input to pack-source declarations;
   future production work needs the pack dump test, not a folder-dump-only claim.
   Trace the GameBancParam optimization/prefetch units and exit-linked preload anchors too, plus the
   native Init/Add/Next event selector (its priority is not established here). Reuse existing start names
   until the relationship with `Banc/BancBasedResource/StartPos.byml` is proven; its lookup implementation
   was not traced. An arbitrary new placed StartPos is not assumed sufficient.
6. **Serialization.** Save the deterministic entrance permutation and its version in private spoiler/play
   records so fill and writer consume one topology, not separate RNG draws. Off must retain today's graph
   and bytes. Candidate permutations must satisfy connection and age/return invariants before any output
   is published; an unsatisfied proof is a generation failure, not a vanilla fallback.

No current settings/fill/world API is changed. Production qualification would require focused synthetic
contracts plus the ordered full gates and at least200 broad +50 Defaults +50 Recommended seeds (zero
exhausted), with a cohort where the new topology binds. None is appropriate to run for this docs track.

## 4. Private prototype and observed offline proof

**One candidate prototype:** paired Deku Tree / Dodongo's Cavern mouth swap, no seed, vanilla items/story.
An accompanying native/main control preserves the old behavior. Private root:
`E:/OOTRemake/work/r25-entrances/ingame/`; `CHECKLIST.md` is Claude's boot handoff.

| Source actors (Static Banc) | Candidate route |
|---|---|
| Kokiri child **5055470052273839817**, adult **11591212048579065524** | Dodongo entrance |
| Trail child **14899609633248452346**, adult **7450436466790279046** | Deku entrance, retaining the native Deku first-visit arrival bundle |
| Deku interior **7202597688446125475** | Trail's Dodongo-mouth landing |
| Dodongo interior **13182986850363170417** | Kokiri's Deku-mouth landing |

All six departures already use `Dm_SY_BancChangeGo`; no specialized departure is borrowed across sources.
This is why Well (Kakariko alternative handling), Jabu (special departure) and Ice (two mouths/air paths)
were not used for the first diagnostic. Source blockers, geometry, anchors, actors, AiGroups, dungeon
state and blue-warps stay native. A boss clear would therefore still use its vanilla blue-warp route;
this is deliberately **not** a playable shuffled-dungeon seed.

Observed commands/results (research scripts outside the repo):

- `uv run python E:/OOTRemake/work/r25-entrances/probe.py`: native census above.
- `uv run python E:/OOTRemake/work/r25-entrances/stage.py`: **exit0**; six route edits only, exact
  inverse whole-tree equality, target GameBancInfo rows and unique named StartPos resolve at both ages,
  written compression/BYML readback and all resource allocations pass. `prototype-proof.json` stores the
  detailed private receipt/hashes. Output per arm: six Static Bancs plus resource size table, **7 resources**.
- Candidate built through existing `patch.write.write(Plan([], [], []), extra_changes=...)`; **no fill**.
  Control uses the exact same seven native resource paths/bytes from the supported dump (main's native
  entrance behavior); no seed or game flag changes in either arm.
- Real `cmd.exe /d /c` invocations with `CLAWSHOT_DRY_RUN=1`: **4/4 exit0**, candidate/control × human/
  bootcheck profiles. `launcher-dry-runs.json` records actual output; no executable was started.
  Both copied/adapted the current Longshot template, pin **Longshot 3.2.0 stable**, clear
  `HOS_FS_OVERLAY`, and select exactly one real mod directory. Launcher inspection found no
  `hookshot.exe` target. Human and bootcheck profiles are separate empty `save/` folders; no original
  seed, save, account/options or installed runtime folder is written.

Launchers: `Test - entrance-candidate.bat`, `Test - entrance-control.bat` in that private `ingame/` folder.
`CLAWSHOT_BOOTCHECK=1` selects independent `bootcheck-candidate` / `bootcheck-control` profiles.
Claude's receipt `E:/OOTRemake/work/rounds/r25/bootcheck-entrances.txt`: **candidate/control title boot
PASS**, Longshot3.2.0, crash0/fatal0, save mounted, one mod and13 RomFS entries each. The13 are the
runtime's overlay entries, not13 authored files (there are7 files per arm). This proves discovery/load
to title only. The receipt does not show a doorway traversal or any changed Banc loading in play.

## 5. Played qualification needed before a production feature

### Optional WALK-01, staged after Claude's boot result

Claude requested one short natural-save row if it could decide routing. **Three candidate gameplay minutes
(estimate, unmeasured; startup/Continue additional), control optional.** Absolute candidate launcher:
`E:/OOTRemake/work/r25-entrances/ingame/Walk - entrance-candidate.bat`; control:
`E:/OOTRemake/work/r25-entrances/ingame/Walk - entrance-control.bat`. Same immutable mods already
title-booted, separate new walk profiles. Claude qualified WALK-01 without another boot: the same
byte-identical natural checkpoint was already played in PR43's Gohma row on Longshot3.2.0. He offered
it to Kareem as optional, candidate only. This is provenance/offer evidence, **not a traversal PASS**.

Natural source: `work/save-backups/2026-11-09_1423-seed8-bow-lock/save/<UID>/slot_04`.
Only that progress/caption plus account/options are copied, byte-identically, to independent human and
bootcheck profiles for each arm. Private written-save readback: child=true, scene InsideTheDekuTree,
Gohma undefeated, Deku mouth open. **Required items: none**; movement/turning only, no save edit.
`walk-profile-proof.json` records source/copy hashes and unchanged originals; `walk-dry-runs.json`:
**4/4 real cmd dry-runs pass**, pinned Longshot3.2.0, no game launch by this track.

Continue the sole child Deku-lobby checkpoint; walk normally out its entrance. Candidate must arrive
at Trail's Dodongo mouth, not Kokiri. Turn around and enter that same mouth: must return to the Deku
lobby, not Dodongo. Confirm movable Link at both landings. Stop after three minutes or immediately on
black fade, wrong destination, blocked entry, unsafe spawn/collision or immobility; do not fetch tools,
break the Trail boulder or use debug movement. The outside boulder's state is not assumed safe merely
because the destination StartPos exists. Control, only if needed, retains Deku→Kokiri→Deku.

Decision needs both observed candidate routes and movable Link plus `mods:` loading lines for the
candidate Deku Static and child Trail Static Bancs. Full instructions are in private `ingame/CHECKLIST.md`. No pickup, boss,
map, death/void or persistence test is bundled into this row. A pass qualifies only the child
Deku↔Trail half of the permutation, not Kokiri↔Dodongo, adult or general entrance shuffle.

### Broader qualification, not staged
A future packet must first qualify read-only natural saves and list every required item from their actual
inventory. Candidate traversal is required, control optional to play (but always supplied), on **Longshot
3.2.0**. No debug age change, teleport, flight or noclip can certify the route or minimap.

- First/repeat entry and backtracking at both paired mouths; child and natural adult states; correct
  entrance-facing pose, movement/collision, door closure, title/map/minimap and age-correct population.
- Save outside/inside, Continue and cold restart after entry; separately void-out, death and reload in a
  destination with a meaningful hazard. Record where Link lands and the actual saved scene/entrance,
  not only whether a loading screen finishes. Stop on immobility, wrong layer or black fade.
- Day→night and night→day routes, waiting where permitted, story-forced clock states and music; after
  normal entry inspect the pause/minimap and visited-room/location flags. A new seed must not assume a
  moved entrance bypasses the native first-field clock or a skipped title's visit writer.
- Dungeon completion/reward/world restoration, boss return, blue warp, alternate layouts, child return
  and a second sword pull: separate natural checkpoints, not all promised in a three-minute walk.
- For any later one-way pool, prove an age-usable escape **before** entering, including indoor songs;
  no self-rescuing arrival reward. Owls/songs need their own starter/arrival and horse/camera checks.

Split these at natural save breaks with measured budgets; do not ask Kareem to rediscover routes or
collect missing tools during an allegedly short row. A boot or data round-trip cannot replace this play.

## Handoff and evidence boundary

**READY (merge), round file only.** Prototype files are private, not part of the commit. The parent
independently read the six native song-call parameter sets, Trail owl reserve and Lake owl local warp,
as well as the saved-location schema and18 matching Sequence exports. Offline staging/readback and
eight total template cmd dry-runs passed. Claude's two title boots passed; WALK-01 is qualified and
offered, **no played routing result received**. No gates or sweeps were run, as required.

Open research limits are explicit rather than feature promises: native Init/Add/Next selector priority,
start-table lookup/position precedence for novel starts, opaque warp permission, saved clock field,
stale-prefetch behavior, boss-rush overrides and actual moved-door restart/era/story behavior.
Keep the research merge independent of optional play; do not advertise entrance shuffle from this record.

## Implementation plan — `r25/dungeon-entrances` (plan before code)

Claude relayed Kareem's GO after the research merge: dungeon entrances first; experimental/off by
default; paired generic-departure mouths only; boss doors, blue warps, grottos, interiors, songs and
owls stay native. New branch starts at current main **89490a72c71a2a228cdd2d5d3dcd61a9dc823338**.
The earlier READY applies to the research commit, **not this implementation**. At plan posting no product
code or gate had run for this phase. WALK-01 remains unplayed, immutable, and the first routing proof.

### Setting and connection contract

- Proposed public setting: `dungeon_entrances = "off" | "paired"`; CLI
  `--dungeon-entrances off|paired`, app label **Dungeon entrances (experimental)**. Default and both
  presets stay `off`; old settings strings decode as off, and off is omitted from canonical strings
  as existing optional defaults are. Help names the admitted mouths and warns that blue warps are
  native, not the return half of the shuffle. No extra starting-age, boss, one-way or mixed-age mode.
- Refuse unknown values, missing/partial supported entrance data and incompatible area-limited recipes
  before generation/output. Do not enable free time travel, change starting age, grant songs/tools,
  or weaken native entry requirements to make a topology fill.
- Hand-authored `data/dungeon_entrances.toml`: stable mouth ID, every source Banc/Hash copy, corresponding
  world boundary, interior return, expected native route bundle, age/clear contract, destination
  GameBancInfo/StartPos/starter and prefetch ownership. No coordinates/resources extracted into the
  repo. Use existing starts, not new anchors or actor identities.
- One **age-stable** permutation of outer mouths to inner lobbies. For permutation p, outer i enters
  inner p(i); inner j returns to outer inverse-p(j). Every supported child/adult/alternative copy uses
  the same physical pairing. No independently drawn reverse, per-age reshuffle, duplicate destination,
  missing reverse or extra vanilla front-door edge. Fixed points are allowed and displayed; never use
  identity as an undocumented fallback after failure.
- Select from canonical compatible assignments using a dedicated stream, following
  `generate/trials.py`'s `random.Random("clawshot.<feature>.v1:<seed>")` convention. Compile once before
  fill; retries do not redraw topology. Keep one immutable connection record on the prepared world;
  fill, output, spoiler and tracker consume that record rather than rolling their own mapping.

### Admission and age: a decision before enabling the pool

Generic departure is necessary, not sufficient. Candidate audit list is the **front mouths** of
Deku, Dodongo, Forest, Fire, Shadow and Spirit. Jabu (fish-flow + specialized departure), Water
(underwater/air contract), Ice (second mouth/air), Well (special Kakariko departure), Training Ground
and Ganon (special departures/story) stay native in this proposed first implementation. Spirit's
hands remain native side exits/ingresses and must remain in graph/return proofs; they are not extra
shuffled slots. A mouth cannot be admitted until every native ingress/egress path is accounted for.

Before product code, pin the compatibility matrix from native actor/logic gates, start/era parameters,
first/repeat arrival and boss-completion paths; distinguish **entry ages** from **ages that can clear**.
Do not classify a dungeon as adult-only just from its name: the current Shadow threshold rule lacks
an adult predicate, Spirit serves both ages, and Dodongo is explicitly playable as adult.

The constraint is **no newly introduced era switch or unverified age participation**:

- Dungeon Bancs generally retain incoming age; outer `_Child`/`_Adult` Bancs force their named era.
  Both routes back must select the correct native era variant for the age that used them.
- Native Gohma/Jabu escapes force child; adult sage escapes force adult; Dodongo selects by age.
  Boss doors/blue-warps stay untouched. A child-capable source cannot acquire an adult-only destination
  merely because its lobby has a valid StartPos; an adult-capable source cannot acquire a child-only
  completion chain. No proof may treat the resulting forced-era load as ordinary time travel.
- New age-dependent destinations or native trigger/age-blocker patches are **not** silently included.
  The research Deku↔Dodongo pilot proves a child route only; adult Dodongo→Deku exposes the Gohma
  forced-child risk. Its pairing is not automatically eligible for a production shared-age map.

**Accepted provisionally by Claude, Kareem may overturn (2026-11-30): one shared-age permutation;
forbid unverified entry/clear ages and forced-era returns, leave incompatible slots fixed; no per-age
destinations or new gates this round.** Native blue-warp landings are modeled on-mode only. The MAIN
Forest SFM/Kokiri discrepancy belongs to cs25c's separate audit; no off-mode/native-data fix here. WALK-01
still runs first as the already-qualified foundational transport proof, even if its diagnostic pair
is not admitted by the final production matrix. Report the exact resulting active pool, including
fixed singletons, before implementing it; do not call a reduced pool “all dungeon entrances.”

### Graph, fill and writer changes

Inspection of main found the needed integration points and one important model mismatch:
`generate.prepare.prepare(..., seed=...)` precedes fill/first-pull checks; tracker rebuilds through
`patch.logic_world.logic_world(..., seed=...)`. `World.Exit` currently has parent/target/rule/source
but no physical identity. Current `Phantom Ganon Blue Warp -> Sacred Forest Meadow` is the inherited
graph, whereas the native escape ends in Kokiri Forest. That approximation cannot be retained in a
shuffled graph. It needs the native final landing represented without changing the game's blue warp.

1. Add a small pure topology compiler plus physical definitions, not edits to translated world TOMLs.
   Split boundary connector regions where one region currently conflates the exterior threshold and
   interior restrictions. Source-local obstacles/age/access rules stay at the outer mouth; dungeon
   keys, actors, locations, IDs, items and completion events stay with the dungeon. Resolve the inverse
   connection at the actual front return; retain native side exits as separate edges.
2. Apply the selected map in shared preparation before any pool/fill/return-kit/sphere search. External
   placements and tracker use the same compiler. On mode requires a valid seed number and full mapping;
   fail closed on reconstruction mismatch, not a seed-zero or vanilla-world fallback.
3. Model each **native** blue-warp final landing and first/repeat age/time effects; never redirect it to
   inverse-p. Fix Forest's on-mode landing approximation from the native chain. Audit `provides_time`
   and `at_day` warp exits against first/repeat clock writes before claiming temporal correctness.
   Do not grant day/night access globally because a native blue warp exists somewhere.
4. Enable real time-of-day access for the shuffled graph, and audit all reads of inherited
   `entrance_shuffle`/`shuffle_dungeon_entrances` before deriving their values. Main's Fire approach,
   Well approach and Deku threshold contain latent OoTR shuffle branches; blindly setting those flags
   would loosen physical routes this feature did not patch. Keep those routes native unless evidence
   supports a specific hand-authored rule. No N64 entrance assumptions are imported by toggling a flag.
5. Recompute first-pull minima, adult return-kit reachability and final age-return proof on the moved
   graph. Preserve child-prefix inventory; no assumed optional child pickup/warp/Forest completion.
   Expand no-save-warp return checks to every admitted arrival/return component, not only today's
   verified-trap list. A destination's item cannot supply the tool needed to escape its own arrival.
   Partial worlds that cannot support these certificates are refused for paired mode.
6. Writer consumes the prepared connection record: validate expected actor/type/route fields, copy
   target-compatible arrival/first-visit bundles, patch both directions/all age copies, preserve source
   triggers/locks/transforms/Hashes and all unrelated groups. No new StarterPos assumption at song pads.
   Trace and update the corresponding GameBancParam optimization units/exit-linked preloads; keep
   boss-clear preloads and blue-warp resources unchanged. Reuse existing table/actor start names.
7. Compose through existing guarded output/resource-size writers and declare every added input in the
   pack resource list. Native decoded output proof must invert to the original trees except the
   explicitly enumerated routes/prefetch fields and size allocations. Do not rewrite shared
   `Dm_SY_BancChangeArrive` to solve this feature: cs25d owns active arrival additions; any necessity
   for a shared edit goes to the thread first.

Proposed additive owners: `generate/entrances.py`, `patch/entrances.py`, the new definition TOML and
focused tests; integration lines in settings, `generate/prepare.py`, world connection metadata,
`generate/__init__.py`, patch output/input declarations and tracker consumers. Inspect current callers
before exported changes (Python LSP unavailable: only marksman configured). Shared-additive settings,
help/world/documentation changes follow the round's ownership rules; no edits to the overview/roadmap.

### Spoiler, play note and tracker

- Add versioned canonical `entrances` metadata to an on-mode spoiler: outer mouth, inner dungeon,
  reciprocal return, supported ages and native blue-warp landing warning. Render it once in the
  spoiler play note. Keep off-mode output shape/bytes and item placement streams unchanged.
- Seed loading validates a complete bijection and compares the stored map with deterministic
  reconstruction from this generator version, seed and settings. Mismatch disables **in-logic**
  with an explicit reason; ordinary inventory tracking remains usable. No silently reconstructed
  vanilla graph for a shuffled seed.
- Tracker in-logic checks use the moved graph regardless of whether spoilers are shown. Dungeon
  checks remain grouped/named by their real dungeon and retain native completion IDs; show the
  current mouth/return association in a clearly labelled **entrance-spoiler** section only after
  the user's explicit reveal control. No automatic entrance/item reveal, no false “discovered”
  status inferred from saves, and no default OBS spoilers.
- Native song prompts and warp destinations remain truthful because they are unshuffled. Existing
  item hints may retain their dungeon/check names, but no route prose may continue claiming a
  shuffled dungeon is behind its vanilla mouth.

### Proof and play sequence

No full gate or sweep until Claude assigns an order line. Implementation focus is limited and
consumer-visible: incompatible-age rejection; complete inverse pairing with no residual vanilla
front edge; key ownership staying with the dungeon; native blue-warp returns staying native;
first-pull/escape proofs binding the moved graph; malformed spoiler mapping disabling tracker logic;
settings/CLI/app/CS1 replay; off-mode identity; all affected native layer/input/prefetch contracts.
Run the setting's shared settings/app/UI contracts and actual headless UI surfaces, not wiring tests.
Resource additions require pack fixture resolution and the eventual full pack dump matrix.

At FROZEN, after current-main integration and focused proof, request the ordered full gate and
**200 broad +50 Defaults +50 Recommended paired-mode seeds, zero exhausted**. Report placement/sphere
digests against off/main as counts only, plus forced nonidentity/age-bound cohorts so a run of identity
maps cannot masquerade as topology coverage. No public version bump by this track.

| Order | Decisive row, candidate required / control optional | Estimated gameplay minutes and boundary |
|---|---|---|
| 1 | **Existing WALK-01 unchanged:** natural child Deku lobby → Trail mouth → Deku lobby; movable Link and both Banc load lines | 3, already qualified/offered, **unplayed**. Do not replace mods/profiles/steps with a production seed or infer the other half/adult from it. Negative/blocked means stop and diagnose before another routing packet. |
| 2 | First admitted **production nonidentity pair**, both outward/inverse routes and both required source variants, ordinary threshold entry and pause/minimap after walking in | 3–5 per natural start; pick the matrix/nearby qualified saves first. Do not sell an unqualified adult/child pair as one short row. |
| 3 | Save/Continue and cold reload **inside the moved destination**, then exit back to its mapped outer mouth | 3–5, independent profile copy at the same route; compare saved CurrentBanc/safe position plus actual movement, not only title boot. |
| 4 | Destination-local void/death restart and return; natural age variants/first-visit state, day/night/music/prefetch | At most 5 per split natural-hazard checkpoint. Inventory and trigger state read before staging; no debug age, teleport, noclip, missing-tool detour or fabricated quest state. |
| 5 | One admitted moved dungeon's native first-clear reward/completion/blue-warp landing, then repeat return; early adult return when free travel is off | Budget after selecting natural pre-boss/post-clear saves; split at the real checkpoints, aim ≤10 per launch, never promise the fight/cinematics inside WALK-01. Blue warp must land at its native destination/era, not the shuffled outside. |

Every row ships the same packet built from current main as control, plus matching private natural
save copies and separate bootcheck users, Longshot **3.2.0** only. Read every item used by the actual
steps from its copied save; supply a timed acquisition step or request one documented paired edit
only if genuinely unavoidable. No existing played seed/save is written. Claude boot-checks each
new packet before offering it; this track never boots the game.

Before a paired value is merge-ready, require WALK-01 plus the admitted feature's decisive routing,
persistence/age and native-clear rows and automated proof. Settings/help remain experimental and
off by default. A passed title boot or theory-only compatibility matrix is not permission to claim
the paired setting works. Claude accepted the conservative policy above and authorized implementation;
full gates still wait for his assigned line. WALK-01 remains unchanged and first.

## Implementation receipt — focused proof, not merge readiness

### Accepted matrix and native transport

Implemented the conservative policy Claude accepted provisionally (Kareem may overturn):

| Class | Mouths | Supported entry / clear ages | Result |
|---|---|---|---|
| Adult | Forest, Fire | adult / adult | One paired permutation within the class |
| Both-entry, adult-clear | Shadow, Spirit | child+adult lobby / adult | One paired permutation within the class |
| Child | Deku | child / child | Fixed singleton; no Gohma forced-child return introduced |
| Both-clear | Dodongo | child+adult / child+adult | Fixed singleton; no completion-age class mixing |

All other mouths/transitions remain native. Native child/adult request actors exist for all four active
mouths. Read-only maximal-inventory **child-only** search reaches Shadow/Spirit lobbies but neither
before-boss; it reaches neither Forest nor Fire lobby. Shadow's onward entry needs usable Hookshot/Hovers;
Spirit completion needs usable Mirror Shield/adult sword. These are static/model bounds, not played ages.

Whole destination bundles avoid dependence on the still-opaque Init/Add/Next selection order:
`ShadowTemple_Arrive` uses player-relative camera/quest checks; `FromColossus_ArriveSpiritTemple` is a
quest/age check; `Goto_SpritTemple` has Spirit-local staging and travels with the Spirit destination;
`FromSpiritTemple_ArriveColossus` uses relative camera offsets and travels with the Colossus return.
No shared arrival-flow edit was needed. No native blue-warp event, song or owl was patched.
The on-mode Forest graph uses Kokiri Forest; cs25c owns the independent MAIN SFM/Kokiri audit item.

Parent native inspection confirmed front preloads are **unit-only** for these four mouths:
outer units have their dungeon target, two identical BasePos entries and HasMQ; reverse units have
one BasePos, IsUseFailSafe, and the correctly age-qualified outer target, without a completion hash.
Gated boss/blue-warp units and Spirit side units are distinct. Existing preload-anchor actors here
are completion-gated boss returns or SFM's Kokiri neighbor, not the moved front doors.
The patch changes only BancParamName/BancResourcePath/HasMQ, retaining source positions, radii,
priorities, fail-safes and gates. Child/adult parameter lists are handled independently, not merged
under `$parent`. Destination era parameters are checked with inheritance; dungeons must remain neutral.

### Allocation prerequisite discovered and resolved

The first native build **filled successfully** but the safe writer refused raw GameBancParam.bgyml:
its type had no allocation formula. No output was published and no padding/donor bypass was added.
Printed native values exposed the variable-array shape. The resulting measured formula is:

`align32(raw bytes) + 6424 + sum(160 + align8(12 * BasePos count)) + align8(12 * height-layer count)`

plus each own array count times its cost: EnemyAutoPlacement/Farore Bool/Farore Int **8**,
NavMeshSceneAndCondition **88**, OverwriteWaterFog **168**, WetArea **128**, NpcIgnoreFootIK **96**.
Counts are the file's own, not inherited arrays. **80/80 native files exactly match their native RSTB
entries, zero mismatches.** `rstb.game_banc_param_size` and the existing writer's `_entry_for` now
handle this schema; unmeasured arrays are refused. The writer retains the maximum of native/measured
size. This does not qualify arbitrary bgyml types or new schema arrays.

Private oracle receipts: `work/r25-entrances/gamebanc-sizing-oracle.json` and
`gamebanc-sizing-proof.json`. Only formulas/tests and identifiers enter the repository.

### Observed focused proof

- Python LSP is unavailable (only marksman configured); current callers were inspected directly.
- Targeted Ruff format/check passed for the changed Python files. No repo-wide gate ran.
- Initial focused run: **137 passed, one fixture-name failure** (`Forest Temple First Chest`).
  Printed actual lobby records showed `Forest Temple First Room Chest`; corrected only that identifier.
  The failed case then passed in its targeted rerun. The other 137 were not rerun unchanged.
- Allocation/writer/readback focus: **61/61 passed** (`test_rstb.py`, `test_patch.py`,
  `test_dungeon_entrances_patch.py`).
- Focused native allocation case: **1/1 passed**, reporting **80/80 exact GameBancParam allocations**.
  This is not the full dump/pack gate.
- Pytest-xdist is not installed in this worktree (`-n` was refused); focused tests then ran serially,
  `CLAWSHOT_WORKERS=1`, below the round's caps. No environment/dependency change was made.
- Native **paired seed 6**, Defaults: both active pairs nonidentity; **1,333 placements, 23 spheres**;
  complete normal pipeline wrote **138 resources**, including **12 Static Bancs +12 front-prefetch
  parameter files**. Native decode/readback, inverse route/prefetch-only equality and all 24 changed
  entrance-resource allocations passed; the produced spoiler rebuilt the identical tracker graph.
  Receipt: `work/r25-entrances/implementation-smoke-proof.json`; output
  `work/r25-entrances/implementation-smoke-r799pygv/`. This is an **offline artifact, not a new human
  play packet**, and no game/runtime was started.
- Actual isolated local UI, headless Chromium: setting/help rendered, paired selection worked, both
  Defaults and Recommended completed with off; real seed 6 loaded, connections hidden by default,
  explicit confirmed reveal showed all six reciprocal rows and native warp landings on Checks,
  turning it off hid them again. Actual OBS page had **zero entrance sections**; both pages reported
  no browser-reported errors. No page-state/DOM injection, mocked API or user preferences were used.
  Private captures: `work/r25-entrances/ui-entrance-settings.webp` and `ui-entrance-connections.webp`.
- Pack cache declarations and two nonidentity paired-mode matrix rows were added; the full cache-only
  dump matrix has **not** run. Full synthetic/dump gates and the 200+50+50 sweep remain unrun pending
  Claude's line. No public version bump.

**Play boundary:** WALK-01's files, natural save, launchers and offer are unchanged and remain first.
No routing result has been received. No new packet was offered or game started by this track.
The production routing/persistence/age/native-clear rows in the plan remain play-held; build/readback,
tracker visibility and a native size oracle are not gameplay qualification or merge readiness.

## PRODUCT-01 — product packet READY for boot-check, play-held

Claude's next instruction: stage the **product's own** decisive row from head
`9a6ae1b05483e1a301f7e07fe362fa9f7ff6ec9b`; WALK-01 tests a Deku/DC prototype that this product leaves fixed.
One private paired seed, natural adult checkpoint, Forest mouth and preferably Fire mouth,
ordinary entry/reciprocal return and Save → Continue, **≤10 gameplay minutes**, candidate only,
controls optional. Post READY for Claude's boot-check, then FROZEN; gate line follows Kareem's result.
**No MAIN integration unless Claude sends MAIN MOVED.** This instruction advances product staging
independently of the older WALK-first plan; no WALK-01 file, mod or result is changed or substituted.

### Staged artifact and natural checkpoint

- **Product source head:** `9a6ae1b054` (allocation prerequisite `3cf212c597`).
  No product code changed during staging, no main merge/rebase, no version bump.
- **Seed 6, Defaults + paired**, exact copy of the previously verified full product output:
  **138 RomFS resources**, all byte-identical, real folders/no links, including the 24 entrance resources.
  No regeneration, hand-retargeting, route-only subset or prototype files.
- **HOS_MODS root:** `E:/OOTRemake/work/r25-entrances/ingame/mods/dungeon-paired-seed6-9a6ae1b054`.
  Exactly one child mod, also named `dungeon-paired-seed6-9a6ae1b054`, containing `romfs/`.
- **Launcher:** `E:/OOTRemake/work/r25-entrances/ingame/Product - paired Forest-Fire.bat`.
  **Checklist:** same folder's `PRODUCT-CHECKLIST.md`. Longshot **3.2.0**, supported game `e0f3ccfa`.
- Natural original backup `2026-11-10_1254-main-fire-temple/save/<UID>/slot_05`;
  source progress SHA-256 `62dcbb1702ff07059b2e797fb89338eda629fc3100998c0f72913cfa5173cd68`.
  Read-only typed state and actual caption identify **adult in Fire Temple's four-torch entry hall,
  stairs ahead/main exit behind Link**, seven full hearts. Hookshot, Time Ocarina and Goron Tunic
  each stock1; Minuet and Bolero learned; Forest quest Complete. No item/age/quest/position edit.
  This natural checkpoint already reaches both physical mouths with its held tools/songs.
- Separate `user-dungeon-paired-seed6-9a6ae1b054` and
  `bootcheck-dungeon-paired-seed6-9a6ae1b054` under `ingame/`, selected by `CLAWSHOT_BOOTCHECK`.
  Both contain only that checkpoint plus original account/options, byte-identical. Relaunch retains
  this private progress rather than resetting it. No installed profile or played output is written.
- Candidate only; no control staged, using Claude's explicit optional-control allowance.

### Decisive row and observed staging proof

The natural Fire lobby start first exits to the **Forest-mouth landing in Meadow**. Re-enter the
physical Forest mouth normally → **Fire lobby**, Save/title/Continue safely there, exit → Meadow.
Then use owned, unshuffled **Bolero**, Goron Tunic and the native Crater approach to enter the physical
Fire mouth → **Forest entrance lobby**, Save/title/Continue safely there, front exit → **Crater's
Fire-mouth landing**. Ordinary movement is required at every landing. The private checklist budgets
the first half by minute5, the second by minute10, then hard stop/report partial legs; no combat,
pickups, boss warps, debug movement or missing-tool detour.

`work/r25-entrances/product-stage-proof.json` records the seed-copy hashes, all four actual staged
adult route bundles, typed source/copy state, profiles and **4/4 cmd dry-runs PASS**: fresh and retained
human users, fresh and retained bootcheck users. The actual launcher clears overlay/debug settings,
pins stable3.2.0 and prints the correct isolated mod/user paths. Original save family, source seed,
WALK-01 launchers/checklist and both prototype mod trees remain hash-identical.
Private reproducible stager: `work/r25-entrances/stage-product.py`; no full test gate/sweep ran.

**Boot-check and every gameplay leg are still UNPLAYED/UNOBSERVED.** Claude must boot-check this new
packet, using its separate user, before offering it. Retain runtime load evidence for the four reached
adult Static Bancs (Fire, SFM Adult, Forest, Crater Adult) and corresponding front-prefetch parameters.
Only actual movement, both destination pairs and both lobby Save/Continue results qualify the row.
This does not qualify Shadow/Spirit, child ages, first visits, death/void/cold restart, native clears
or blue warps. Product code is **FROZEN / PLAY-HELD**, not merge-ready; no gates or MAIN integration
are authorized by staging, a dry-run, or a title boot.


## EN-01 boot receipt and MAIN MOVED integration

Claude reported **PRODUCT-01 boot-check PASS**, now offered on Kareem's page as **EN-01**:
Longshot3.2.0, headless/tagged scratch user, crash0/fatal0, save mounted, one mod,
**179 runtime RomFS entries**. Receipt:
`E:/OOTRemake/work/rounds/r25/bootcheck-entrances-product.txt`. This is title/load evidence,
not a routing or Save/Continue result. Kareem's gameplay result remains pending.

On Claude's **MAIN MOVED 89490a72 → be731122** (v0.3.1 published), this already-FROZEN branch
merged `main` **--no-ff**, merge **`7c5f3acdbd`**. All additive settings, docs, writer/tracker
and pack-test integrations merged automatically; **no conflicts, rebase or product fix**.
Inherited release version is0.3.1; this round targets0.3.2 without an agent-owned version bump.
The EN-01 mod, profiles and launcher were not rebuilt or replaced.

### Focused checks on integrated head

Below-normal/windowless, serial pytest and `CLAWSHOT_WORKERS=1`, no gate lock:

- Scoped `ruff format --check` and `ruff check` on the same **20 changed Python files**: exit0.
- `uv run pytest tests/test_dungeon_entrances.py tests/test_dungeon_entrances_patch.py
  tests/test_dungeon_entrances_ui.py tests/test_settings.py tests/test_app_schema.py
  tests/test_tracker_logic_ui.py tests/test_tracker_options.py tests/test_tracker_http.py
  tests/test_rstb.py tests/test_patch.py`: exit0.
- `OOT_ROMFS=E:/Games/Hookshot/romfs uv run pytest -s
  tests/test_rstb_dump.py::test_dump_game_banc_parameter_formula_fits_every_file`: exit0.
- All four stages completed with `INTEGRATED_FOCUS_PASS`. The windowless wrapper did not retain
  child stdout/test counts; these are **exit-status receipts, not newly measured case counts**.
  No unchanged rerun just to recover summaries. Full commands/output:
  `work/r25-entrances/main-integration-focus.txt`.

Recovered the prior native smoke rather than redesigning it; one seed6 Defaults+paired build
in a **new offline folder**, never the played packet. Observed **1,442 placements,23 spheres,
138 resources**; both nonidentity pairs retained. All24 entrance-resource route/prefetch inverses,
written readback and allocations passed; produced spoiler reconstructed the identical tracker
topology. The original EN-01 entire mod tree remained equal to its staging hash manifest.
Receipt: `work/r25-entrances/main-integration-smoke-proof.json`; output:
`work/r25-entrances/main-integration-7c5f3acdbd-kmtnkvde/`. Throwaway runner removed after proof.
No game/runtime started, new human packet, full gate, cache matrix or sweep.

**FROZEN / PLAY-HELD again.** EN-01 still refers to its boot-qualified original product artifact;
neither this offline build nor MAIN's release qualifies the integrated branch in game. Wait for
Kareem's result and Claude's gate-order authorization; the free lock is not permission to acquire it.


## Audit MAIN MOVED — single focused run and bounded repair

Read Claude's **17:44 cs-r25 post**; merged MAIN
`fdf0307995685a53e2b42316bf244594204c5376` **--no-ff** at **`d7417f06dc`**, clean/no conflicts.
Any future paired placement/sphere comparison uses **fdf03079**, not the old MAIN; no comparison
or generation was run here. All staged play files/profiles and original build-head labels stay as built.

Grep covered the changed DC Lobby/Torch/Climb/Bomb Bag/Staircase names and dependent scrub checks,
Shadow Before Boss/SoT/Invisible Blades hearts, SFM upper hole/chest/stone, Din's Fire admission
and Phantom Ganon warp, across tests (including inline fixtures) and the owned integration fixtures.
Found one stale owned assertion pinning off-mode Forest warp to Meadow. Replaced it with actual
native-warp reachability: Kokiri reachable, Meadow not bypassed, spec still unmodified and front
door still native. No other fixture contract needed a pre-run edit. Updated the owned logic-doc
paragraph to acknowledge MAIN's now-merged BW1 correction.

### Exactly one focused pytest invocation

Windowless **BelowNormal**, **`-n 2`, `CLAWSHOT_WORKERS=1`**. xdist was absent in this worktree;
used ephemeral **`uv run --frozen --with pytest-xdist==3.8.0`**, no dependency/lockfile edits.
Same ten-file focused set as before, plus the single native GameBancParam oracle node in that
invocation (`OOT_ROMFS` read-only): **196 collected;181 passed,1 failed,14 setup errors,73.93s**.
Scoped20-file Ruff format/check passed before pytest. Full commands, output and nonzero status:
`work/r25-entrances/audit-main-d7417f06dc-focus.log`.

The failures share a real compiler shape assumption, **not stale expectations to suppress**:
`generate/entrances.py` required exactly one stored warp exit. Printed native Forest payload is
**Meadow rule=`False`, Kokiri rule=`at_day`**, with separate source records. MAIN deliberately
retains the disabled historical edge, so paired preparation and app replay refused the graph.

Fixed the guard to exclude **only literal `False` rules**, including sourced rule records, before
requiring exactly one live exit. It preserves the live rule/source and clock metadata; two live
edges remain refused. No MAIN edge was reopened, clock weakened, or Forest-specific bypass added.
Existing paired preparation/patch/tracker/UI tests already cover this consumer path; no new test
was needed. Product change is limited to that guard and its superseded audit comment.

**No pytest rerun.** One direct bounded repair probe, BelowNormal/windowless/one worker,
**PASS in5.118s**: seed6 paired preparation, app settings replay (seed0), original spec unchanged,
live `at_day` source record and clock preserved, two-live-exit graph still rejected.
Receipt: `work/r25-entrances/audit-main-warp-repair-probe.log`. This was graph preparation only,
not seed fill/generation or a game boot. No post-repair full-focus or Ruff pass is claimed.

**Re-FROZEN / PLAY-HELD, not an all-green handoff.** Keep the failed-run receipt; verification
after repair is the bounded probe above. EN-01 remains its original boot-qualified packet.
No generation batch, sweep, boot, gate lock or full gate; await Kareem and Claude's next instruction.


## Authorized repaired-head rerun — focused GREEN

Claude explicitly authorized **one more run of the same focused set** on `3ba9ebb8b1`,
stopping on any further failure rather than repairing again. No code/test changes were made.

- Scoped20-file Ruff format/check **PASS** on the repaired code.
- Same196-item pytest invocation, including the selected native GameBancParam oracle:
  **196 passed,0 failed,0 errors,50.20s**.
- Exact caps: **`-n 2`, `CLAWSHOT_WORKERS=1`, BelowNormal, windowless**; frozen ephemeral
  pytest-xdist3.8.0 as before. One authorized invocation, no dependency/lockfile change.
- Full command/output receipt: `work/r25-entrances/audit-main-3ba9ebb8b1-focus.log`.
  The earlier failing receipt is retained; it is not relabeled as a pass.

**Code-confirmed behavior:** the repair cannot change EN-01's behavior because its launcher loads
the already-generated `9a6ae1b054` mod without running the generator, while a fresh paired product
build on the repaired head still leaves Phantom Ganon's native blue warp landing in **Kokiri Forest**
even when the Forest and Fire front mouths are paired.

Evidence: `generate/entrances.py:137-149` preserves the one live rule and selects each dungeon's
own `blue_warp_target`, independent of the mouth permutation; the Forest definition names
`KF Outside Deku Tree` and cites native escape Event209/Event212 → `KokiriForest_Adult`.
`patch/entrances.py:167-194` edits front request actors and their prefetch units, not the boss
warp/escape flow. The packet launcher sets the old static HOS_MODS root and starts Longshot only.
This is code/native-data confirmation, **not a new played blue-warp result**.

**Re-FROZEN / PLAY-HELD.** No generation, sweep, boot, gate, packet rebuild or relabel.
Only this evidence record changes after the tested head; EN-01/Kareem and future gate authorization
remain pending.


## EN-01 PLAYED PASS — Kareem, 2026-11-30 ~18:55

**Claude relayed Kareem's PASS**, Longshot **3.2.0**, original packet/product build
**`9a6ae1b054`**, private seed6. Verbatim:

> Wow worked great, entrances/spawns as described, full control after reload, the entrances are the natural animation/transition.

Accepted scope is EN-01's **adult Forest/Fire front-mouth routing, reciprocal outside landings,
ordinary animation/transition and control after Save/Continue**, as described in the staged checklist.
This is Kareem's played result, not an agent-run game or a new-head build. The existing
`work/rounds/r25/bootcheck-entrances-product.txt` remains the earlier title/load receipt;
no additional per-Banc gameplay log lines or per-leg timing are invented from the quote.

The result does **not** qualify Shadow/Spirit, child participation, first-entry story branches,
death/void/cold process restart, native boss-clear rewards/blue warps, every seed/setting, or the
post-MAIN integrated artifact in game. The old packet, profiles and build label remain immutable.
The optional Deku/DC prototype WALK-01 remains a separate, unreported row, not a substitute product
proof or a retroactively played check. Full gates and any next build still need Claude's schedule.

## Next-slice proposal — finish the four-mouth contract before enlarging the pool

**Proposal by cs25f, not an approved admission change or a build request.** Recommend the next
scheduled slice qualify the already-built **Shadow/Spirit** pair at its supported ages, alongside
the now-played Forest/Fire pair. This increases the *played* pool, not the implemented pool: there
is no new dungeon, setting, cross-class pairing, actor gate or age-dependent map in this slice.
EN-01 is not evidence for the unplayed pair merely because seed6's map also contains it.

**Decision for Kareem/Claude: approve this qualification-only Shadow/Spirit slice before admitting
additional dungeons?** It is the smallest useful next step under the fewer-concurrent-tracks decision.
Do not silently describe it as broader/all-dungeon shuffle.

### Pool and fixed boundaries

| Dungeons/transitions | Proposed treatment | Reason/evidence boundary |
|---|---|---|
| Forest + Fire | Keep their separate adult-entry/adult-clear permutation class | EN-01 covers the adult front routes and reload on the original packet; no claim about every new-head build or boss clear. |
| Shadow + Spirit | Next played target: keep their separate shared child/adult-lobby, adult-clear permutation class | Already defined/implemented; native age copies and static child-only lobby bounds exist, but neither age has a played routing result here. |
| Deku + Dodongo | Keep fixed singletons | Different entry/clear-age classes; Gohma forces child while Dodongo has both-age completion. Do not resurrect the incompatible research swap. |
| Jabu | Keep native | Fish/eating first entry and repeat actor entry are distinct callers; native escape forces child. |
| Water | Keep native; first candidate for a *later* new-mouth admission design | Underwater/air/return contract and destination story admission are unresolved; being an adult dungeon is insufficient. |
| Ice, Well, Training Ground, Ganon | Keep native | Additional/special entry, exit, quest or completion contracts were not qualified by EN-01; no incidental widening. |
| Spirit hands; boss doors/arenas; all blue warps, songs, owls, grottos, ordinary interiors and time travel | Keep native and distinct from front-mouth slots | Hands remain real side routes, not extra shuffle slots; native clear/warp identity is not the shuffled front return. |

Do **not** combine the two active classes into a four-way adult-named pool: Shadow/Spirit can admit
a child lobby, whereas Forest/Fire cannot under the accepted matrix. No physical age blockers,
forced-era repairs or separate child/adult permutations are proposed.

Water is intentionally not a cheap fifth slot. Current `remake/adult_lake_hylia.toml:1-12` requires
usable Hookshot, usable Iron Boots **and actual Ice Cavern end-chest access**, retaining the
pre-Ice precaution regardless of shuffled Boots/Serenade ownership. Moving Water behind a dry
mouth must not bypass that story admission or assume an arrival reward provides underwater escape.
Any later Water proposal must trace *all* native entry/air starts, first/repeat arrival, front return,
water-level/respawn and prefetch contracts, prove a usable pre-arrival escape kit at every admitted
source, and separately qualify those physical seams. Do not loosen the precaution or add free gear
as a shortcut. Existing facts: private `warp-findings.md` §6 and `save-time-findings.md` §§2–5;
none establishes Water-shuffle play.

### What the generator must guarantee

1. **One deterministic age-stable map.** Choose once before fill, canonical IDs/order, inverse front
   returns, no duplicate/missing destination or residual vanilla front edge. Retry fill without
   redrawing topology; show fixed points honestly, never substitute identity on failure. Keep `off`
   native relative to the *same* integrated source/version, not the old EN-01 output.
2. **Age participation, not dungeon-name assumptions.** Both ages use the same physical connections;
   child-only search may enter the admitted Shadow/Spirit lobbies but must not reach their adult-clear
   bosses. Native transport/return must preserve the actual entering age. Keys, checks, dungeon clear,
   side routes and reward identity remain with the interior dungeon.
3. **Beatability plus first-pull/return certificates.** Recompute on the moved graph with actual held,
   age-usable inventory and real access predicates, including Forest completion/child return while free
   time travel is off. No assumed optional child pickup or granted starting equipment. Cover every
   admitted front arrival/return and known one-way Spirit-hand/Colossus escape obligation: destination
   items, newly learned arrival songs, Save/Continue, unestablished Farore points and debug travel
   cannot supply their own first escape. Retain the existing Colossus warp-exit policy.
4. **Preserve native access and temporal rules.** Source physical obstacles stay source-local;
   dungeon traversal stays inside. No inherited OoTR shuffle shortcuts or undoing MAIN's DC, Shadow,
   SFM or Din's Fire restrictions. Boss warps keep their native destination/era and verified first/
   repeat story/clock contracts; do not invent repeat clock resets. The blue-warp guard accepts one
   live rule alongside literal-False history, rejects multiple live rules, and retains source/clock
   metadata. A front inverse is never substituted for a native blue warp.
5. **Exact guarded writer, not arrival-flow suppression.** Validate every relevant child/adult/
   alternative copy, native request bundle, named start/starter and era parameter. Move the whole
   compatible bundle and only its front prefetch targets; preserve transforms, triggers, collision,
   source blockers, boss/side preloads and unrelated resources. Fail before publishing for unknown
   shapes, missing inputs or allocations. No shared arrival-flow edit without ownership review.
6. **One topology across consumers.** Fill, spoiler/play note, app replay and tracker reconstruct the
   same versioned map. Explicit reveal only, no OBS route leak; missing/altered metadata disables
   in-logic, not inventory tracking. Same dump/seed/settings/version must produce identical bytes.

These are in-logic beatability/return guarantees, not proof every optional check, out-of-logic action,
unmodeled ordinary room, first-visit cinematic or native clock/restart behavior has been played.
Do not erase the earlier product plan's still-unmet native-clear/respawn qualifications.

### Smallest next play set — two short candidate sessions, no dungeon runs

Build **one** fresh candidate with a genuine deterministic nonidentity Shadow/Spirit map after
Claude schedules it; do not hand-edit a seed map. Forest/Fire stays in its existing class; no repeated
EN-01 walk is requested unless the scheduled head actually changes those transport contracts.
Pin the exact source/MAIN/recipe/runtime and retain separate natural profiles for each age and
separate bootcheck users. Candidate gameplay is required; a matched native control is optional.

Before offering anything, read back the **actual copied saves**: age, near-mouth start, usable
ocarina, learned Nocturne/Requiem and Din's Fire with sufficient current magic, plus required story/
door state. The songs/escape kit must already be owned before each arrival. No currently qualified
child checkpoint is asserted by this proposal. If one is unavailable, budget an ordinary pedestal
age change from a qualified natural adult copy, or reschedule; never edit age/items/story/position,
use debug travel, or hide an acquisition detour inside the time estimate.

| Proposed row | Required observations | Candidate budget |
|---|---|---|
| EN-02, adult Shadow/Spirit | At physical Shadow mouth, use the native flame-door requirement and enter **Spirit lobby**, move, Save → title → Continue there, exit to **Graveyard's Shadow-mouth landing**; use owned Requiem to physical Spirit mouth, enter **Shadow entryway**, move, Save/Continue there, exit to **Colossus's Spirit-mouth landing**. No hands, deeper rooms, fights or boss warps. | At most10 gameplay minutes, from a qualified nearby natural checkpoint; stop/report remaining legs at the cap. |
| EN-03, child Shadow/Spirit | The same four front legs and both lobby Save/Continue checks as child, confirming child age/control at every arrival/reload; use only actually owned/usable songs and Din's Fire. Do not attempt adult traversal or completion. A normal pedestal change, if needed, is included in this row's budget. | At most10 gameplay minutes in a separate session; offer only once the natural-start route fits. |

Expected front routes must be checked against the *new packet's* actual spoiler, not inferred from
EN-01. Claude boot-checks the candidate first. Retain that session's actual changed Banc/prefetch
load evidence and Kareem's observations; record blocked/unplayed legs separately. Neither a title
boot nor another row's quote fills missing legs. No second control playthrough is requested.

Passing these rows qualifies **four-mouth front routing at the stated ages and lobby reload**,
not a full randomized playthrough. First-visit/clear, death/void, cold restart and native blue-warp
play remain explicitly separate; use qualified natural checkpoints and a separately approved
time budget for them, not extra work appended to these ten-minute rows. Propose leaving the
unplayed, incompatible Deku/DC WALK-01 as nonblocking research, without changing its files or
inventing a result. This does not waive any full-product acceptance item without maintainer approval.

### What a scheduled gate needs

- An approved scope/build and **Claude's assigned line + GO**, not merely a free lock or EN-01 PASS.
  Work serially after tonight's gate; no new parallel track, automatic start, boot or sweep here.
  Merge the then-current MAIN only on instruction, freeze the candidate, and pin the baseline
  (at least audit `fdf03079`, or the newer actual MAIN if tonight's gate advances it).
- The focused topology/age/return, writer/readback/sizing, settings/CLI/app replay, tracker/reveal
  and OBS contracts on that exact shipped source. Include the literal-False warp regression and
  negative ambiguous-live-edge case; do not prune consumers to hide a failure.
- The repository's full format/lint/synthetic gate, native format/census dump tier, and declared
  cache-only pack matrix/fixture closure. All native GameBancParam allocations must satisfy their
  oracle; all input additions must resolve from packs, not an accidental folder fallback. Written
  route/prefetch inverses and unchanged boss/side resources must match their native trees.
- The already-planned **200 Broad +50 Defaults +50 Recommended paired-mode seeds**, zero exhausted,
  paired against the same-source off/native baseline, same seed IDs and matched settings. Retain
  full placement maps, sphere membership/counts and digests; report per-preset changes and any
  lost/new collected checks, not hash-only guesses. Cover both nonidentity classes and every
  existing four-mouth map, plus child-lobby/adult-clear safety bounds, so identity draws cannot
  masquerade as coverage. No unapproved pool or unsupported areas recipe in a sweep.
- Deterministic same-input output comparison, complete graph/spoiler/tracker agreement and no
  self-rescuing progression placement. Automated model acceptance is not substituted for the
  named play rows or the remaining broader product qualifications.
- Follow the round caps and fresh player-runtime checks; no sweep while Kareem plays, no implicit
  restart on game exit. Maintainers own the0.3.2 version/release and the final merge-readiness call.

**Today: proposal/evidence only.** No source/settings changes, packet staging, build, generation,
test run, sweep, boot or gate accompanies this section; Claude schedules any next work after
tonight's gate and after the proposal's scope is approved.


## Forest/Fire-only public cutover — 2026-12-01

Claude directed this cutover after batch1, not a Shadow/Spirit qualification build.
This **supersedes the earlier four-mouth proposal for the public option**; Shadow/Spirit remains
unplayed and outside the public shuffle. No new dungeon, private keyword, age map or physical gate.

### MAIN integration and consumer inspection

- `merge-tree` against **`6d19b058c4fd8952d9c2b97f2344b52ce6047e8c`** found one real `fill.py`
  serialization conflict. Merged **--no-ff**, no rebase, at **`8b917b4924`**; retained both sides:
  optional entrance serialization plus MAIN's Fortress and Big Poe fields. Native defaults still omit
  all three optional overrides. No source history or staged artifact was rebased/rebuilt.
- Grepped the GC Grotto Platform, three named Scrubs, Beehive and purple chest consumers/guards;
  the incoming MAIN Goron City suite now covers the played Hookshot/Longshot approach/return and
  retained negative methods. Ran that suite with the entrance focus.
- Inspected the incoming pipeline's world-pickup step and Fortress-arrival-last ordering.
  Incoming `test_songs_dump.py` finds its song step by `songs.ELINK` and checks later file disjointness,
  rather than `extra_changes[-1]`; no entrance-owned ordinal assumption remained to migrate.
  Did not run that seed-generating dump case or the cache-only generation matrix locally.

### Clean public scope

- Removed Shadow/Spirit physical definitions from `data/dungeon_entrances.toml`, rather than retaining
  an unplayed public class, hidden mode or compatibility alias. The canonical recorded domain is
  Deku/Dodongo fixed singletons plus Forest/Fire; **only Forest/Fire can move**. All unrelated
  Shadow/Spirit front/side/blue-warp logic records remain native, checked against the input spec.
- CLI/app help, README and settings/logic references now name the limited played scope.
  Raw option remains `dungeon_entrances=off|paired`; both presets remain **off**.
  The app shows **Dungeon entrances (experimental)**, **Off (native entrances)** or
  **Forest / Fire only**. Help says **Experimental, off by default**, describes adult
  front-route/Save-Continue evidence and explicitly keeps Shadow/Spirit and all other mouths native.
  Identity is still a legitimate draw, not an undocumented failure fallback.
- Updated topology, age, patch-negative, play-note/render and pack-matrix selection contracts.
  No consumer still requires a Shadow/Spirit permutation to select a valid paired seed.
  The shared spoiler/tracker machinery consumes the narrowed canonical domain; old six-mouth
  metadata must fail closed for in-logic rather than being reinterpreted as this map.
- Native boss doors/blue warps and physical blockers remain unchanged. The existing Forest warp
  rule/clock guard still sends the modeled landing to Kokiri, not the inverse Fire mouth.
  No source/quest/inventory changes or edits to the original EN-01 save/mod/launcher/labels.

### Observed focused and actual-surface proof

- Scoped20-file Ruff format/check **PASS**.
- One focused run, **310 collected:309 passed,1 failed,92.75s**, including the current MAIN GC
  suite and selected native80-file allocation oracle. Failure was in the new conservation assertion:
  printed rule/source/read sets matched, but independently compiled rule lambdas had different
  function identities. No product behavior failure was indicated by that payload.
- Corrected only that test to compare the original/compiled **logic-data records**, not runtime
  closure identities; its targeted rerun **1 passed/4.87s**, plus changed-file Ruff PASS.
  The other309 were not rerun unchanged. Logs:
  `work/r25-entrances/forest-fire-cutover-focus.log` and `forest-fire-targeted-fixture.log`.
  All pytest work used **-n2/CLAWSHOT_WORKERS=1/BelowNormal/windowless**, ephemeral xdist3.8.0.
- Actual isolated headless Chromium app: initial Recommended was off; selected paired successfully,
  applied Defaults (off), selected paired, applied Recommended (off), selected paired. Actual
  focused field/help panel displayed Forest/Fire-only and Experimental wording. No page-state/DOM
  injection or mocked API; in-memory preferences, no generation or game launch. No browser/console
  errors. Private screenshot `work/r25-entrances/forest-fire-only-ui.png`; proof server/tab closed.
- Actual UI-produced raw recipes (before the optional `Clawshot-0.3.1:` sharing prefix):
  Defaults+paired **`CS1.eNqrVkopzUtPzc-LT80rKUrMS04tVrJSKkjMLEpNUaoFALMRC0I`**;
  Recommended+paired **`CS1.eNqrVkopzUtPzc-LT80rKUrMS04tVrJSKkjMLEpNUdJRKs4oTUvLSVWyilZyyi8u9khNLCoBCjtnpBaDaPfMNBAVnFxUmgSiM_ILlGJrAeTmHDo`**.

**BATCH readiness: yes for the combined gate, not an already-gated/fully-played release.**
Defaults/Recommended placement behavior is unchanged by this feature relative to **MAIN6d19b058**
because both keep it off, the compiler returns the untouched spec and uses no entrance RNG;
this is code-path evidence, not a newly measured paired placement sweep. MAIN itself changed
placements versus fdf03079; never compare against that stale baseline or rebuild a staged packet.
Any combined sweep must keep the option on in its feature arm, explicitly cover a nonidentity
Forest/Fire map, retain inverse/age/return/native-warp/tracker/determinism guarantees, and report
full-map/sphere comparisons against the same new MAIN. The earlier200+50+50 plan is a requirement
for Claude's scheduled batch, not an agent-launched job.

Product is **FROZEN** after scoped proof. No local full gate, sweep, generation batch, seed build,
boot or packet staging/relabel occurred; the UI proof server had no play capability.


## Batch-2 en-on finding and approved return-guard repair — 2026-12-01

Claude's gate on **c68ee2a8**, incorporating frozen **3dd3a864c6**, found 15/200 Broad
first-attempt *post-fill* softlock refusals. The same OFF seeds generated on attempt1;
Defaults/Recommended ON generated all seeds, but 4/50 and 5/50 needed fill retries.
Those are separate observations; a fill retry is not proof of a Crater trap.

### Cause, in the requested order

References in this paragraph are to **3dd3a864**, before this repair:

1. `generate/entrances.py:167-177` extends the acceptance certificate for every active mouth,
   not only nonidentity pairs. That includes Fire's outer/return **DMC Fire Temple Entrance**,
   lobby **Fire Temple Lower**, and blue-warp landing **DMC Central Local**. OFF returns before
   this compilation/attachment. No new Crater region is inserted.
2. `world/remake/child_warp_returns.toml:5-8` still admits **every adult** from Bolero's dispatcher
   into Central Local. `world/death_mountain_crater.toml:138-143` lets adult enter the Fire mouth,
   but walking out to Lower Nearby needs Hookshot/Hovers/bean capability. Central Local→Nearby
   is free; Nearby→Local needs Tunic (`:113`), not a route off the central component.
3. Fire entrance→Nearby also needs Tunic (`:154`); `world/fire_temple.toml:12` returns Fire's
   lobby to that entrance. With the swap, Forest lobby instead returns there. Changing the lobby
   cannot supply a missing outward route, so **identity maps can fail too**. The error lists the
   certified part of the trapped component, not every unverified neighboring node.
4. At the initial cause report, this was a modeled native return gap with physical status unknown,
   not a virtual-node artifact. **Kareem subsequently confirmed the physical trap**, quoted below,
   answering the adult part of `r18-logic.md:133-135`. The earlier thread cause used inaccurate
   source line offsets; the references above correct them.

**Defaults first-attempt payload**, canonical native preparation, seed **25008003**, attempts=1:

```text
dungeon: no reachable location for 'Compass (Forest Temple)' (4 allowed of 106 left; 1 other items left to place; 19 empty locations reachable)
```

Stage was `dungeon`; the outer error was `no beatable fill in 1 attempts; last: ...`.
This is **not** the post-fill softlock error and does not justify moving the certificate into a
retry loop. Receipt `work/r25-entrances/defaults-first-attempt.log`. One BelowNormal process,
one fill-only seed; no patch steps/output construction ran.

### Successful-seed exposure and exact ON-only policy

`fill.py:1309` checks `Search.collect_spheres(observe=_refuse_traps)`; `search.py:408-410`
observes the initial frontier and each pooled full sphere **before** its next loot. A returned
seed cannot have this modeled trap at a checked frontier, but an optional early pickup order can
hold Bolero before the escape item that the sphere replay already pooled. It does not enumerate
all inventory subsets, and therefore successful generation is **not universal physical safety**.

Claude explicitly approved a conservative **ON-only** pre-arrival guard, keeping certification.
The sourced rule lives in `data/dungeon_entrances.toml`, applied through the native world's existing
`was`-checked override convention to copied region exit tables. No physical gate, new walking edge,
retry policy, fixed native world override, OFF certificate or OFF rule changes.

**Current verified-only ON arrival certificate** (Claude's later ruling supersedes the initial
proposal to count all inherited modeled returns):

- **Usable adult Hookshot** (first Progressive Hookshot tier; Longshot also satisfies it).
- Already **adult-playable Minuet, Serenade, Nocturne or Prelude** under native instrument rules.
  Mere song ownership without an adult-usable ocarina does not suffice.
- **Not** Hover Boots or bean capability: no recorded remake return play found. Their native
  walking edges stay unchanged, but they cannot justify this new arrival certificate.
- **Not** Bolero itself or Farore's Wind; Farore ownership proves no established saved point.
- Kareem's physical "another warp" includes Requiem, but **Requiem alone does not reach an
  anchor under the existing warp-only Colossus policy**. The guard retains four safe songs,
  not a silent Colossus relaxation; this distinction and both count definitions were posted.
- No reward/event acquired at the arrival supplies its own first escape.

The walking arm is adult-only; the old child held-safe-song restriction is retained.
OFF returns the original spec before even loading/applying arrival guards. Its placements and
output must stay identical to the same MAIN input; Claude, not this agent, owns the measured sweep.
MAIN's existing released gap is quantified separately below, never silently fixed in this commit.

### Kareem's physical Crater ruling — 2026-12-01

Claude relayed Kareem's play knowledge **verbatim**:

> DMC: No you would be only able to access Fire and the center of the crater, needs Warp Song or Hookshot out. Dying in the remake takes you to the load save menu, so you'd just load an earlier save if you needed to. If the player made 6 manual saves in teh Crater, then it'd be a problem. I don't know if Bean or Hover Boots get you out in the remake

The adult central-Crater physical trap is now **answered**, not merely an inferred graph failure.
Hookshot/another held warp are verified exits. Death opens the **load-save menu**, not an automatic
safe respawn/save warp; an earlier safe save is the recovery. Six Crater manual saves can remove
it. Recorded against the old adult question in `r18-logic.md`; child/drop questions stay open.
**Do not repeat the answered walk/death experiment.** No new runtime log or respawn coordinate
is fabricated from this report.

### Hover Boots and bean evidence audit

Searched the named Crater rules, `03-game-data.md`, `r18-logic.md`, `docs/logic.md`, rounds and
play-question/answer records. Neither alternate supplies an ON certificate:

| Capability/direction | Modeled edge | Remake evidence level |
|---|---|---|
| Hover toward centre | Lower Local→Central Nearby / Fire entrance | Inherited OoTR `Overworld.json:2413/2417`, no recorded isolated remake play |
| Hover away | Central Local→Lower Nearby | Inherited OoTR `:2455`; **needs a play check** |
| Bean away | Central Local→Lower Nearby / Upper Nearby | Inherited OoTR `:2455/2457`; **needs a play check** |
| Bean toward centre / reciprocal ride | No generic reverse bean edge in those rules | No recorded reciprocal remake ride; **needs a play check** |

`r4-logic-adult.md:158-173` limits "unchanged" to sourced normal routes; its bean-volcano-heart
route is not a return-endpoint proof, and N64 Hover alternatives remain unresolved.
`03-game-data.md:632-645` concerns the wall-heart/Tunic alternate, not Hover/bean escape.
`playtest/answers.md:107` still marks **FI05 not yet played**; session7/questions propose, not
complete, isolated Hover experiments. `r24-rupees.md:406` has unplanted Crater beans and its
played gully escape uses grapple; EN-01 already owned Hookshot/Tunic/Minuet. Kareem expressly
does not know Hover/bean here. **Neither direction is promoted to played evidence.**
The two inherited outward walking edges and all native/OFF rules are **unchanged**.

### Stored MAIN exposure counts — no generation

Read all300 successful rows in `work/r25-batch2/sweep-main/sweep-rows.jsonl`; prepared native
inputs before generation and replayed using **`E:/OOTRemake/Clawshot` MAIN**, not this branch.
All replayed sphere lists exactly matched the stored lists. Count a seed once when a post-sphere
frontier has adult enabled (`Time Travel`), owns Bolero and lacks the named return.
"Playable" additionally requires the native adult-usable instrument/song predicate.

**Verified** means usable Hookshot or another playable warp; **modeled** adds Hovers and the
existing region-bound bean capability, evaluated with Central Local→Lower Nearby's compiled
rule. That bean predicate/`plant_beans` models available planting, not an actually read save flag.
**Any-other-warp** includes all five non-Bolero songs; **anchor-safe** excludes Requiem because
Colossus is itself guarded. Both definitions exclude Farore and enforce age/instrument permissions.

| Stored recipe / warp definition | Seeds | Bolero owned: verified gap | Bolero owned: modeled gap | Bolero playable: verified gap | Bolero playable: modeled gap |
|---|---:|---:|---:|---:|---:|
| Broad / any other warp | 200 | 32 | 25 | 13 | 11 |
| Broad / four anchor-safe warps | 200 | 35 | 27 | 16 | 13 |
| Defaults / either | 50 | 0 | 0 | 0 | 0 |
| Recommended / either | 50 | 0 | 0 | 0 | 0 |

Owned-gap examples under both requested definitions: **25008000** (sphere3, Ocarina1),
**25008010** (sphere1, Ocarina1), **25008022** (sphere2, Ocarina2). Playable verified/any-warp:
**25008022,25008052,25008087**; playable modeled/any-warp: **25008022,25008087,25008095**.
No Defaults/Recommended examples exist in these rows because their counts are zero.

Receipt `work/r25-entrances/main-bolero-gap-both-definitions.{json,log}`, **77.08s**,
BelowNormal/one process. The initial setup probe found MAIN has no entrance setting field;
corrected the reader, not MAIN. Initial modeled/four-anchor analysis was superseded by this
requested two-definition report. These are **model/frontier exposures, not 300 game-play
results** or every optional pickup order; the physical mechanism is separately confirmed by
Kareem. All-seed/OFF policy remains **Kareem's decision**, untouched by this commit.

### Remaining play proposal only — Hover/bean, not repeats of answered facts

No staging/build/boot. If scheduled, use native/OFF entrances on supported `e0f3ccfa`, record
runtime and pin natural age/inventory/quests/health/save history before any experiment:

- **Hover:** adult with Hovers, Bolero centre start, no grapple, planted bean or other usable
  warp. Check centre→Goron City side and the reverse separately, with Hover alone; record
  actual endpoints and heat restrictions. A lobby/nearby ledge is not an outside return.
- **Bean:** real child-planted Crater history, then adult centre; no grapple/Hovers/other warp.
  Name the ride's reachable endpoints and test reciprocity rather than assuming it from the
  volcano-heart route. A merely owned bean is not a planted control.
- Exact old no-Tunic variant requires **no Tunic ownership**, not merely unequipped. Otherwise
  disclose the Tunic-owned variant. No Fairy revival masks heat. EN-01 is unsuitable because
  it already owns verified exits. Missing natural states require explicit maintainer approval
  of an engineered private copy, never silently edited "natural" inventory.
- Preserve an earlier safe exterior save **outside all six Crater manual slots**. Do not
  overwrite the only recovery to reconfirm Kareem's answer. Optional exact Continue/cold-
  reload observations must identify centre manual save vs warp autosave vs earlier safe save;
  no automatic safe respawn is assumed.
- Future staging uses **STAGING RULE2**: per-`--live` baseline SHA-256 verification, fresh
  writable run/profile copy, refuse read-only `account.sav`, no one-start lock, retain all
  earlier runs. Claude's load check uses a separate copy of the same pinned bytes.
  At most a few gameplay minutes per alternate; stop on unsafe/unclear result.

### Regression design and why prior agent proof missed this

Earlier entrance tests exercised topology, inverse routes, replay, dense/maximal inventories
and native write/readback. The one generated smoke was Defaults seed6; its played adult
checkpoint already held Hookshot/Tunic/Minuet. **No paired Broad sparse-frontier fill was in
the agent focus.** Certifying a larger component without guarding every new arrival was the
coverage error; the required combined en-on sweep exposed it. Dense inventory and EN-01's
natural save cannot test a Bolero-before-return state. This is not blamed on MAIN's GC changes.

New dump-free unit cases cover identity/swapped maps, no return, Farore/Requiem-only,
Hover-only and enabled bean capability rejected, destination-owned escape unavailable,
held Hookshot/four safe warps accepted, real anchor reachability and OFF unchanged.
`test_dungeon_entrances_fill_dump.py` records all **15 exact reported seeds** and the exact
Broad recipe. Its module fixture captures canonical native inputs at `make_seed`'s
`generate` boundary, raising before any patch/output construction; each test then calls
fill-only `generate(..., attempts=1)`, checks the goal and independently audits explicit
Crater/Fire/Forest regions so narrowing production certification cannot hide the failure.
It skips without `OOT_ROMFS`; the sparse-inventory guard tests remain dump-free.

Focused execution uses `-n2 --dist loadfile` on only those two files: **one worker owns all
15 fill cases**, the other runs graph-only cases. `CLAWSHOT_WORKERS=1`, BelowNormal/windowless.
The first provisional modeled-return invocation hit its300s wrapper deadline without a
retained summary: **no PASS/failure count claimed**. It is not final-policy verification.
After Kareem's ruling, the policy and cases changed to verified-only; results follow.
No sweeps, patch builds, gate lock, boot or packet rewrites.

### Final focused receipt and handoff

- Verified-only invocation: **49 collected;41 passed,1 failed,364.66s** under the caps above.
  **All15 reported Broad cases passed on attempt1**, including explicit independent trap audits.
  The failure was the new Minuet positive fixture: printed reached regions contained Root/Bolero/
  Crater/Fire but **not Root Exits**, because that fixture had replaced the song dispatcher.
  Product rule and native15 proof were not changed.
- Corrected the fixture to retain native song dispatch while removing abstract free spawns.
  Only its10 positive identity/swapped route cases reran: **10 passed,7.50s**. The other passed
  cases/native fills were not rerun unchanged. Thus all49 unique focused cases have passing
  coverage, **not a claimed single all-green49-case invocation**.
- Logs: `work/r25-entrances/en-verified-return-regression.log` and
  `en-song-fixture-targeted.log`. Ruff reported a comprehension-layout change after the fixture
  repair; applied that exact formatting-only edit. No behavior change after the passing probe.
- Final scoped Ruff format/check **PASS**, all3 Python files, after that exact layout repair.
- Python LSP unavailable as previously recorded. No dependency/lockfile/version bump, MAIN
  integration or output build. ON placements/spheres can change from stricter arrival logic;
  OFF still returns before it, with native walking edges/certification untouched. Claude owns
  the measured OFF-equality check and en-on sweep after **LOCK RELEASED**.
- Counts/evidence and Kareem's quote are documentation only; native/OFF policy remains his call.
  Private throwaway reader/reproduction scripts removed; logs/count receipts retained.

## Native Bolero guard for EVERY seed — Kareem's ruling, 2026-12-01

Claude offered (1) document, (2) native arrival tightening, (3) constrain Bolero placement.
Kareem's answer, verbatim: **"Agree with 2, the sentence from 1 doesn't hurt."**
This **supersedes the earlier option-OFF-unchanged restriction**; the prior receipt/counts remain
historical evidence, not current policy. No placement-only rule or physical warp-menu patch.

### Native cutover and certificate decision

- `world/remake/child_warp_returns.toml` now owns the same exact rule as `6dca38b2` for all
  native seeds: usable adult Hookshot or playable Minuet/Serenade/Nocturne/Prelude. The
  child arm still requires a safe song; Hookshot cannot be used as child. Native age/ocarina
  permissions remain authoritative. Requiem alone, Farore, Hovers and bean do not qualify.
- Removed the paired-only arrival table and `apply_overrides` path from entrance compilation,
  plus its now-unneeded extra cached loader. Existing `mouths()` cache/parser convention
  restored; **one native source**, no duplicate requirement, compatibility alias or mode flag.
  Mouth permutations, physical routing/prefetches, blockers and all walking edges are untouched.
- **Certificate covers every seed too**, not only paired mode: add **DMC Central Local,
  DMC Fire Temple Entrance, Fire Temple Lower** to the native evidenced-region list. The
  physical hazard does not depend on shuffle. This catches future entry regressions and
  external placements instead of allowing the same trap merely because the option is off.
  Paired attachment still adds its other front components; no wider claim about Pierre,
  ladder drops or every internal Fire room. Unverified Hover/bean walking alternatives are
  not newly vouched for by this bounded acceptance certificate.
- Player-facing plain warning is in `docs/logic.md`'s warp/hazard section, including **Requiem
  alone is not a way out** and keeping an earlier safe exterior save. `r18-logic.md` records
  both Kareem's physical fact and his new every-seed decision.
- No actor/resource writer, schema, setting, preset or version bump. This is a native
  **logic tightening**; OFF placements/spheres can change. Public versioning belongs to Claude.
  Existing played/staged outputs and saves are never regenerated or silently repaired.

### Tracker confirmation

`tracker.logic.load_world` uses `patch.logic_world.logic_world` → shared `prepare` →
native world rules; `SeedLogic.search` runs the same Search over that world and saved counts.
No tracker-specific warp rule needs editing. New public tracker-search tests load a real
native/paired recipe, supply an adult-pull inventory with Time Ocarina/Bolero/Tunic but no
escape, and require **Sheik in Crater and Fire Temple Near Boss Chest closed**. Adding held
Hookshot must open those checks. This tests the consumer, not a source-text/wiring assertion.

### Test/fixture audit and changed cases

Grepped **all `tests/`, including `*_dump.py`**, for Bolero, central Crater, Fire entrance/lower
and bean references. Actual free-adult-arrival assumption was in:

- `test_dungeon_entrances.py::test_bolero_cannot_reach_crater_or_its_own_escape_reward_without_a_return`:
  its old native/OFF free-arrival assertion now requires denial, matching paired mode.
- `test_softlock_warps.py`: existing safe-song arrival cases expanded to both ages and
  both ocarinas; adult positive cases now explicitly have an adult-usable instrument and
  pre-held safe song. New native Bolero cases isolate child/adult phases and verify no
  return, Requiem, Farore, Hover-only and even enabled bean capability do not supply escape;
  adult Hookshot/Longshot do. The landing's own reward is not borrowed.
- `test_dungeon_entrances.py`: added the native/paired tracker consumer regression above.
- `test_dungeon_entrances_fill_dump.py`: added native/OFF **25008022,25008052,25008087**
  first-attempt fill regressions, reusing canonical native pool/palettes (routing does not
  alter the pool), with explicit independent Crater audits. No patch steps/output builds.
  The original15 paired cases remain unchanged; no new free-arrival prerequisite there.

Audited but **no prerequisite repair needed**: `test_world_data.py`'s vanilla oracle already
supplies Hookshot; `test_world_remake_adult_fire.py` deliberately starts inside Fire and
already uses grapple for its progression routes; `test_world_rupee_routes.py` checks local
equipment predicates/explicit approaches, not a free adult Bolero. `test_tracker_state.py`
and `test_tracker_track.py` use Bolero as an item identity, not a Crater reachability assertion.
`test_containers_dump.py`, `test_event_models_dump.py`, `test_scene_handoff_dump.py` are
presentation/serialized-grant fixtures, not warp traversal; they were not built/run here.
No unrelated fixtures gained invented inventory to hide a failure.

### ON preservation and expected orchestrator sweep

Before editing, captured paired semantic world signatures for **25008022 (identity)** and
**25008061 (swap)**. After the native move, **both compare equal**, using the existing
`test_logic_world.signature` and normalizing only certificate-list order (sets are identical).
Rule text, exits/events, locations/items, starts/goal/settings all agree. This is observed
graph-equivalence proof, **not a measured new ON placement sweep**. No entrance RNG or fill
algorithm changed, so paired placements/spheres should match `6dca38b2`.

| Arm | Expected comparison to its old stored rows |
|---|---|
| Broad OFF | Some placements/spheres may move under the tighter assumed/reachable searches; no exact moved count is predicted |
| Defaults OFF | Likely unchanged in the stored sample: fixed Bolero normally follows an already available walking/grapple approach; not a universal no-change guarantee |
| Recommended OFF | May remain unchanged, but zero old canonical gaps does not prove zero assumed-fill changes |
| ON, any recipe | Expect **zero moved placements and zero changed spheres** versus `6dca38b2`; semantic world is preserved |

Crater-centre/Sheik, Fire-front/near-boss and dependent progression can leave an **early**
Bolero-only sphere and appear later, after verified escape. No location IDs/checks are removed;
changed fill choices may cascade to other areas. The old **35 owned/16 playable** Broad
four-safe-song frontier exposures are not a prediction of the number of placement changes.
Acceptance remains no exhausted seeds, beatable/return-safe outputs and no evidenced traps.
Claude owns the actual sweep and full gate; none is run here.

### Native cutover proof and FROZEN handoff

- Scoped Ruff format/check on `generate/entrances.py` and the **three touched test files**:
  **4 files formatted / all checks passed**.
- One sequential BelowNormal/windowless wrapper, **`-n2 --dist loadfile`**,
  `CLAWSHOT_WORKERS=1`, ephemeral frozen pytest-xdist3.8.0:
  - `tests/test_softlock_warps.py tests/test_dungeon_entrances.py`: **99 passed,52.66s**.
  - `tests/test_dungeon_entrances_fill_dump.py::test_native_bolero_exposure_seeds_generate_with_verified_returns`:
    **3 passed,75.24s**, all three exact native exposure seeds succeeded with `attempts=1`.
    `OOT_ROMFS=E:/Games/Hookshot/romfs`, read only. One worker owned that entire fill file;
    stages were sequential, never concurrent fills across test files.
- Logs: `work/r25-entrances/native-bolero-unit.log` and `native-bolero-three-seeds.log`.
  No failing test, unchanged retry, full synthetic/dump gate, placement sweep or patch build.
  The old15 paired regressions were not regenerated; paired preservation was the two-map
  pre/post semantic oracle above. Temporary oracle removed after proof.
- Tracker public-query negatives and Hookshot positives passed in both native and paired
  modes. No source changes to the tracker were required; it already uses shared native rules.
- **FROZEN for Claude's review/sweep**; this is an intentional native/OFF logic/output
  tightening, not a continued OFF-equality claim. Expected ON equality is against `6dca38b2`.


## 0.3.2 review fixes S3/S4 — Claude's 2026-12-01 triage

Separate `r25/entrance-review-fixes`, exact base `4c4d92dc931541dd3e87bb6f5dd0473cd5ec2bd7`.
Frozen r26 head `dc7c357472` and its seed/save packet remain untouched. Claude approved
S3/S4 now; S1/S2 stay deferred to a distinct r26 hardening slice, not this release fix.

- **S3:** time-of-day shortcut compiles `can_play(Suns_Song)` once using the world's
  ordinary policy and tracked item dependencies, not raw song/instrument possession.
  Child Fairy and either age's Time instrument retain their shortcut; adult Fairy-only
  does not supply the opposite time. Existing reached time bits still work without a
  song; Dampé time still has no song shortcut. No instrument policy or world data changed.
- **S4:** schema accepts an optional seed number and prepares that actual map before
  return validation. Paired settings-only previews defer the map-dependent veto; native
  previews keep their existing refusal. Generation HTTP preflight, real app worker,
  numbered share import, CLI exclusion validation and tracker rebuild pass their number.
  Gift/exclusion recompilations keep it too. Missing/tampered tracker maps remain refused.
  `docs/settings.md`'s early-Door paragraph now describes numbered-map admission.

### Sweep interpretation — supersedes the earlier unconditional ON-equality expectation

Fresh no-fill probes: supported native OFF/closed and OFF/open both have
`ensure_tod_access=False`; paired has True. Native override policy rejects
`logic={"ensure_tod_access": True}`. A direct/custom logic world can set that flag even
with entrances OFF, but this is **not an admitted native public recipe**.
Thus **no supported public OFF setting enables S3's helper**, and S3 adds no ordinary
OFF sweep delta. This is not an OFF-equality claim against old main: batch-3's existing
native Bolero/giver changes are separate and retain their earlier expected deltas.

ON may change spheres, assumed-fill choices, placements and return witnesses when a
frontier previously borrowed adult Fairy-only Sun's Song. Existing night/day access or
an age-playable instrument need not move. Map RNG, age classes, native route/preload
transforms and resource bytes **for equal placements/settings** are unchanged by this
slice; no old-candidate byte sweep is claimed here. S4 changes recipe admission/replay,
not the generator's map selection or fill algorithm. Claude owns the updated sweep/gate.

### Release-note known limits and merge prerequisites

Release-note text for the experimental option (S1/S2, intentionally **not fixed here**):
the writer recognizes supported actor/field shapes but does not yet fully validate
arrival-event and preload-resource identities; do not treat a modified/unfamiliar dump
as certified. Paired logic reports Forest's native boss-warp landing as KF Outside Deku
Tree rather than Kokiri Forest. Those adult regions are connected; no lost check was
proved. Runtime boss-warp resources remain native. Both limits need the separate
hardening slice, not suppression or an equality waiver.

**Merge prerequisite for r26:** after `r26/test-speed` merges, rebase as Claude directs,
then add the `paired_shadow_spirit` matrix row. **Do not edit `tests/test_pack_nup_dump.py`
today**; cs25e owns it. New-value folder/cache equivalence remains unclaimed until that
row passes. EN-02 adult10min and EN-03 child10min BOOT REQUEST is queued with Claude;
the immutable natural baselines/fresh-run policy stay unchanged. No agent boot/play.

### Focused verification and handoff

- Successful player-process queries returned **0** before each pytest attempt; failed/
  blank queries were not treated as permission. BelowNormal, windowless, fill workers1.
- Scoped Ruff format/check passed on all ten touched Python files. First formatting
  failure printed the private helper signature's wrapping; first lint failure printed
  SIM102. Fixed those exact causes before pytest ran.
- First pytest:89 passed/1 failed; the new refusal test expected incidental word “fixed”.
  Printed payload correctly named `age_return_guarantee`. Corrected that diagnostic
  assertion, not product behavior; rechecked that file's style.
- Final: **132 passed,74.79s** with
  `CLAWSHOT_WORKERS=1 uv run --frozen --with pytest-xdist==3.8.0 pytest -n 2 --dist loadfile
  tests/test_world_rules.py tests/test_world_clock.py tests/test_dungeon_entrances.py
  tests/test_ui_sharing.py tests/test_app_schema.py -q -x --tb=short`.
- Eleven added cases: day/night/Dampé × both ages; paired preview; actual return conflict/
  tracker maps0 and6; real HTTP shared-import/generation paths0 and6. The real worker's
  deliberately empty source fails dump validation **after** numbered settings validation;
  this proves no seed0 false veto, not successful native generation. No fake worker.
- Actual managed Chromium: Chest-only/open-Door/paired **seed6 imported successfully**;
  same recipe **seed0 showed its return refusal**. No generation button pressed.
  Private screenshots `work/r26-entrances/review-seed{6-accepted,0-refused}.webp`;
  proof server/tab closed. Logs `review-fixes-check{,-2,-3,-4}.log` retain printed failures.
- No additional native seed packet, dump-tier run, sweep, gate, runtime start, save edit,
  merge, push or version bump. No new play row for these model/validation fixes; existing
  EN-02/EN-03 remain queued/unplayed. Ready for Claude's release gate, not a new game proof.

