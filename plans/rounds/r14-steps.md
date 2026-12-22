# Round 14: quest-step audit (cs14e, issue #25)

Branch `r14/steps`; baseline main 0.2.0 (published 2026-11-13). No version change.

## Scope and safety

Read-only audit of supported build `e0f3ccfa`: direct AINB/EVFL step reads and writes,
GameData expression dependency closure, and resource consumers. Reproducers and full
machine tables live under `E:/OOTRemake/work/r14-steps/`, never in this repository.
GPL sources/decoders supply facts only; no code is copied into Clawshot. No agent
game start, merge, push, hc/herdr, original-save modification, or writes to game/
Longshot folders. Disclosed control-save copies stay under the external work folder.

Track C retains Zelda/Door of Time/Kaepora and Hyrule Field/Market/Castle world files
and `fast_start.toml`. Track D retains `world.toml`/`bombs.toml`. Findings in those areas
are requests, not overlapping edits. Section 48 and `tests/test_story_steps*.py` belong here.

## Method and work in progress

- Native AINB census, including packed modules: `work/r14-steps/ainb/`.
  11,707 occurrences / 5,036 distinct streams, zero decode errors.
- Native EVFL reads/writes, entry/branch effects and hand-over continuations:
  `work/r14-steps/evfl/`; 914 files, 901 active versions, 676 step-read rows,
  332 write rows (316 active), 502 schedules, zero decode errors.
- GameData dependency closure and BYML/resource consumers: `work/r14-steps/`.
  The corrected pass decoded 149,463 BYML resources, including 1,432 v5 Effect
  resources and binary Tag/BGM values, with zero errors in 53.781s. It examined
  3,060 opaque blocks (1,021,808,198 bytes), retaining three aligned-hash candidates
  as unproven references. Research-only reader; production formats unchanged.
- Supplementary lexical surfaces: `other-reference-coverage.json` and
  `other-reference-candidates.json`; zero errors in 23.016s, 171 candidates.
  The three resolved quest-expression strings occur only in compression
  dictionaries, not execution sites. Motion/UI/message names remain labelled
  lexical candidates; none is promoted into the joined consumer table.
- Compare gates against translated world plus remake overrides and fast-start presets;
  distinguish actual mismatches from source-bound continuation preserved by gift swaps.

`classified-all.json|csv`: 5,226 joined rows; 4,209 read occurrences, 332 EVFL
writes, 116 AINB write/action rows, 522 configuration rows and 43 literal/binary
references. Read classes: a 2,935; b 513; c 761. The 799 review markers include
configuration, linked values and missing scene attribution; these are not
silently promoted to per-row safety proofs. The AINB report separately retains
30 linked/blackboard parameters, 11 unmapped sink instances, 38 dead outputs and
three decoder warnings. EVFL retains 11 unresolved non-step operand hashes.

Played evidence is attributed to Kareem via Claude. The river pair below has
now been played; static decoding alone still does not establish engine behavior.

## Preliminary findings and rejected leads

- All 45 Challenge rows resolve to saved `Step_<challenge>` enums. There are 329
  expressions directly reading those enums and 391 in their transitive BoolExp
  dependency closure. Checking only names containing `_IsAfter_` misses composites
  such as Zora water/alternate-scene and Kakariko burning predicates.
- RSDB adds 182 per-step participant schedule bindings and eight automatic
  `ForceProgressGameData` conditions. The field's engine transition semantics have
  not been executed: the audit records containing step and condition, not an
  invented next-step write.
- **Rejected Minuet self-lock lead:** `SacredForestMeadow_Adult_Prefab_03df`
  requests `ForestTemple_SageOfForest_MelodyGet` from player contact and unplayed
  `Dm_MelodyGet_Forest`, not Forest progress or Hookshot ownership. The nearby
  `SacredForestMeadow_Common_751d` after-Step04 predicate has no consumer.
  `UnderTheGrave_Prefab_6971` really does write Forest Step04 from exact Step03
  plus `IsGet.Item_Hookshot`; this fact alone does not imply a Minuet gate.
- Kokiri short-stock/full-stock appearances are opposite polarities of
  `Meet_DekuTree_IsAfter_Step02_Exp`, not missing shops. Native indices 2/6/7
  (world slots 3/7/8) are available before the meeting; indices 0/1/3/4/5 have
  the release predicate. `shops.toml` already models this through the corrected
  Mido event, including the Mido-skip abstraction. No new shop fix follows.
- **Rejected Saria farewell lead:** the post-Gohma village Saria (Hash
  `7299789031121947235`, group `..._e163`) is not the bridge gift participant.
  The gift's group `KokiriForest_Child_Level_All_02_ddcd` requests its event
  directly on player contact until `Dm_Kokiri_0150` has played; the event's own
  Bool creates bridge Saria (Hash `1660754835063030086`). It has no quest gate.
  `Goto_HyruleCastle:KokiriForest_ArriveLostWood` then plays `0150`/`0155`;
  `0155` Event68 grants the Fairy Ocarina. A proposed Gohma prerequisite failed
  three exploratory model assertions, but those expectations were disproved by
  the complete actor/event trace and the speculative test file was removed.
  No unsupported Gohma requirement is added to the world.
- Track C received the baseline Malon/Talon/ranch-airwall and Zelda/Impa
  presence consumers. They are not edited here.

## Confirmed mismatch: Epona source progression

Proposed by cs14e from native EVFL; Claude approved ownership/implementation on
2026-11-13. `Get_Epona/AfterGetEponaSong` has one writer,
`Dm_MelodyGet_Epona` C07/Event82, after the Song from Malon source reward.
Adult Ingo Event12/Event90 and adult Malon Event178/Event86 require progress past
`ReadyForGetEponaSong`. A remotely found Epona song cannot execute that source
write. Gift rewriting skips only the shared pouch-add demonstration Event60;
the source tail, including Event82, stays intact.

Change: existing `remake/child_lon_lon_ranch.toml` adds `Malon Song Source Cleared`
with the existing child/day/instrument/Talon-wake source rule. Both `Epona` and
`Links Cow` additionally require this event, retaining playable adult Epona song
and day. Translated `lon_lon_ranch.toml` is intentionally unchanged, following
the world-format override contract. No item, quest default or new skip is granted.
This changes logic/fill/output for affected seeds; version is not bumped here.

`tests/test_story_steps_epona.py`: **before 3 failed / 4 passed**, with the
incorrect adult Epona/Cow counts printed; **after 7 passed in 2.44s**.
The tests distinguish source completion from its shuffled reward, preserve
instrument/Talon requirements, and do not let source progress replace the song.
Full suites and public generation sweep remain queued.

## Confirmed mismatch: Darunia's missable source

Proposed by cs14e; Claude approved option 1 on 2026-11-13 (Kareem may overturn).
`fire_quest.py --cache evfl/cache/decoded.pkl` reproduces the native trace;
`fire-quest-trace.json` records exact nodes, payloads, branches and step order.

- `DeathMountainTrail_Child_Prefab_ffa7` node8 writes `DungeonStart` on boulder
  death while the quest is earlier. It does not require Darunia's dance.
- `SariaMelodyPlay` is step15; `DungeonStart` is step17. `Get_StoneOfFire`
  Event39 takes true/case0 to repeat Event42 after step15, rather than
  false/case1 Event31 → `Dm_Goron_0030` → gift Event127. Early bombs/Bracelet
  can therefore pass the source's reward cutoff.
- Boss entry Event4 writes `BossBattle`; defeat Event8 writes `EscapeDungeon`.
  The blue-warp completion checks only not-Complete, plays the native Darunia/
  Fire Stone scenes, then writes Complete (Event46). No dance prerequisite
  appears in that chain. This is static evidence, not an executed game route.

Options requested by Claude, in preference order:

1. **Approved:** gate the gift by its own collected Bool
   `HavePlayedEvent.Dm_Goron_0030` (existing saved Bool, default false), explicitly
   write it after Event127, and guard Event121 so the quest only moves forward.
   Remote strength ownership must not count as source collection.
2. Suppress/defer the boulder step jump. Insufficient alone: boss entry/defeat
   also pass the cutoff; rock deletion/persistence is coupled to later steps.
3. Keep only non-required filler at this check, move required strength elsewhere
   and remove the D20 source anchor. Early-opening players could lose its
   optional reward. Not selected.

Approved D/E contract: E's source-once/forward121 transform first; D's
`progressive_bonus` transform second, reading prior changes. D owns only the
Event127 wrapper and preserves its next pointer; E owns Event39, Event121 and
the post-gift Bool. Grant parameters stay native. D merged at `cbc7f26`;
Claude authorized E's real rebase and combined proof. The resolved pipeline
runs E's `darunia.changes()` first, then D's `progressive_bonus.changes(...,
prior_changes=changes)`. Combined written-native behavior now passes below;
actual late-NPC availability and save persistence still need the staged play.

The wider decoded audit covered all 37 active gift-bearing step reads and
1,517 AINB sink rows. No further confirmed source-loss mismatch: trade retries
cover both sides, source-local Complete writers retain their rewards, and
bridge Saria remains ungated. Granny Blue Potion was a rejected polarity lead:
`Npc_Hylia_053_Adult` Event3 true/case0 (`>Step05_01`) unlocks the sale.
`gift-step-cutoffs.json` retains per-case gift effects. Hash-only references,
dynamic bindings and opaque binary payloads are not treated as proven reads.

## Confirmed mismatch: field-side Zora River entry

**Correction, 21 December.** This adult-only comparison was contaminated
for the physical rocks. Its checklist disclosed an already-cleared source;
both actor death records remained set in all five staged and played saves.
Changing the separate rock Bool did not restore either rock. The comparison
isolates the air walls, not passage with intact rocks. The Domain alternative
below is historical, superseded by the two-way rock rule in
[game data, section 48](../03-game-data.md#48-round-14-quest-step-readwrite-audit-cs14e-issue-25).

**Paired Longshot result (Kareem via Claude, 2026-11-13; saves verified by Claude).**
Both native probe resources loaded, with no crash:
`Banc/ZoraRiver/ZoraRiver_Adult_Static.bcett.byml.zs` and
`Logic/ZoraRiver_Common_08f0.logic.module.ainb`. No visible rocks in either control.

| Control | `Step_Get_StoneOfWater` | `Zorariver_BrokenRock_Broken` | Observed result, also after reload |
|---|---|---|---|
| Negative | Ready (enum value `398436934`) | false | Large invisible wall at the Hyrule Field doorway, spanning the river to the other bank; no glitchless way around |
| Positive | Step03 (enum value `1871805950`) | false | No invisible wall; passage open |

The named values persisted across Claude's verified snapshots. The diagnostic
copies changed only that enum and the rock Bool; neither control proves the
rock-true branch in play. No agent launched the game.

### Exact native predicate and rock branch

`ZoraRiver_Common_08f0` has seven wall nodes, with two placed age variants each:
nodes `1/3/4/10/11/12/13`, instance suffixes
`a664/ce56/949e/d780/95d7/afa6/2c3b`. Every `Logic_Create` is node 8's
`OperateOR.False` output:

```text
NOT(Zorariver_BrokenRock_Broken
    OR Get_StoneOfWater == Step03
    OR Get_StoneOfWater > Step03)
```

All seven `Logic_Delete` and `RespawnTrigger` inputs are unconnected false
defaults. Node 5 reads the saved rock Bool; node 9 supplies equality/after.
Nodes 0/2 bind entrance rocks `Obj_BrokenRock_A_01_71ea`/`_c155`;
their `Dead`/`IsDeathProcedureComplete` outputs feed OR node 7, then node 6
`TriggerGameDataSetBoolTrue(Zorariver_BrokenRock_Broken)`. No weapon-type
condition qualifies that write. The walls are **not step-only**.

The river rocks use `Obj_BrokenRock_A_01`, inheriting `WallCrack`. Its
`CrackStoneObject` damage table accepts Hammer (`85358548`) at rate `100.0`,
with finite life; `StaticCrackObject` supplies `ReactionForHammerAttack`.
The `Weapon_Hammer` pack identifies that same Hammer enum. Hammer shockwave
damage is disabled here: the supported alternative is direct strikes, not a
ranged slam. Kareem confirms Hammer breaks rocks generally; the river Hammer
alternative is actor-data evidence, not a newly played third control.
Only those two actor packs were read for this follow-up, not a native sweep.

### Step03 source and original rule (superseded)

The exact writer is `Dm_SY_BancChangeArrive:Goto_ZoraDomain`: Event48 plays
`Dm_Zora_0000`, then Event46 reads `Get_StoneOfWater_MeetImpa`. False/case1
goes to Event44 (`Step03`); true/case0 goes to Event45 (`Step03_Impa`, later
than Step03). Both use `EventExecuteProgressChallengeStep` with
`IsIgnoreCompletedChallenge=true`. No Water step has `ForceProgressGameData`.
Both river-to-Domain entrance actors (`8680147983491088093` child,
`4848284814404943915` adult) bind `InitEventName=Goto_ZoraDomain` and
`InitEventFlag=HavePlayedEvent.Dm_Zora_0000`.

cs14e proposed the source-bound event; Claude approved the rule conditional
on confirming the rock predicate, then requested the Hammer alternative
after Kareem's report. Both conditions were checked and posted before the
implementation/commit. `child_zora_river.toml` now adds persistent event
`Zora River Domain Arrival` at `ZR Behind Waterfall`, rule `True`: that
region has the free transition into the Domain. The field-side edge is:

```text
can_blast_or_smash or 'Zora River Domain Arrival'
```

The existing helper means usable explosives or usable adult Hammer. This
does not grant the event merely for owning a song, reaching the river or
being adult. Lost Woods entry and reverse Domain/waterfall exits stay intact.
A first-visit child can still break the rocks with usable explosives; a
diving Lost Woods entry also remains available where its existing rule allows.

### Affected model and fixture impact

- Changed rules: only `ZR Front -> Zora River` plus the new source event.
- River checks inheriting that route: Open Grotto Chest; both freestanding
  Heart Pieces; all seven frog checks; Magic Bean Salesman; four Skulltulas.
  Existing age, item, once-only and shuffle-policy restrictions remain.
  The frogs' initial/retry grant definitions group to one Ocarina Game check.
- Downstream Domain/Fountain/Ice access can occur later when the field route
  was the only early-adult route. Their local rules are not changed; alternate
  entry remains valid. No check IDs, pool contributions, native file edits,
  GameData presets or new resource requirements are introduced.
- Placements/spheres/spoilers and seed hashes can change, especially with
  early pulls. Default closed-door prefixes already visit the Domain; no
  universal hash-neutrality claim is made. Rebuild combined generated-output
  fixtures after rebase; the unchanged native input working set can be reused.
  No old golden hash is repinned. Release/version decisions remain Claude's.

Focused consumer regressions: **8 failed / 6 passed before the rule**, with
printed inventories/source state; **14 passed in 2.00s after**. Coverage:
blocked early adult, insufficient Bomb Bag alone, usable bombs before the
source, adult Hammer, child Hammer refusal, saved source without tools,
both age variants, Lost Woods alternative and reverse Domain route.
Compiled public-search smoke exercised six corresponding scenarios and
the actual Open Grotto Chest access. Its initial harness incorrectly used
`holds()` for an externally assumed saved event; the printed state showed
the route open, and using the rule's public `counts` state fixed that harness.
No product change was made to mask that diagnostic.

At the river commit, full gates awaited D's merge and E's rebase; final
acceptance is now recorded below. Research evidence and smoke output are external
`river-rock-actor.json`, `river-rock-Weapon_Hammer.json`,
`river-logic-smoke.json` and `river-stage-proof.json`; decoded data stays out
of the repository.

## Decision: refuse unpaired advanced logic settings

The baseline public validator accepted these OoT-derived overrides without a
paired native quest/flag patch:

- `open_kakariko='open'`: model bypasses the child mountain gate; native shutter
  uses Fire quest progress from the guard's Letter hand-over.
- `gerudo_fortress='open'`: model bypasses native rescue/clearance; D39 retains
  the captain and Spirit-step sequence rather than implementing an open fortress.
- `scarecrow_behavior='free'`: model precollects Scarecrow Song; native custom-song
  registration/quest is untouched.
- `skip_child_zelda=true`: model source rules can bypass the Talon/Egg route;
  C's actual courtyard/quest patch is not a Skip Zelda implementation.

Reproducer/result: external `unpaired-logic-settings.json` (actual public
`validate` + `prepare`, all four accepted). Defaults are not changed by this
observation. No new native skip is proposed.

**Decision (Claude, 2026-11-13, under Kareem's standing rule): REFUSE.**
Track E owns the validation cutover. `data/settings.toml` explicitly lists
supported non-default values: free travel, return guarantee, key/forest/Mido/
door modes, plus world-derived return-kit values written into effective recipes.
Unchanged world defaults remain allowed; new OoT non-default keys are refused.

The policy covers CLI overrides/printed recipes, app dict/string validation and
native seed generation. The CS1 codec and standalone `generate`/`prepare`
remain generic for synthetic/custom logic models; they do not write a game mod.
No settings serialization, preset or community recipe is changed. Regressions
cover every unpaired Boolean key, explicit unimplemented access modes, supported
modes and effective door-recipe replay. Malon's new source rule no longer has a
`skip_child_zelda` branch. Allowlist-only commit `a153327` was cherry-picked
alone onto published `9f67400` as detached scratch commit `b258fa3`.
Gated real UI-job regenerations passed on that checkout: standard
`3EA5D532A06B` (146 resources), keys `14B0424D9E97` (148 resources).
Both shares validated; both full SHA-256 digests matched the published output.
Per-file comparison found zero added, removed or changed files in either.
Separately, the combined build must still report new hashes and per-file
differences: Darunia changes mod files.

Integration diagnostic: D's current kit replaces the old strength-family count
with native Bracelet ownership. Checking the stored effective kit would refuse
both old in-branch recipes even though `prepare()` replaces it. The policy
therefore ignores only the two fields it can prove that compiler path always
regenerates. Mode-table overrides remain checked. Claude confirmed this narrow
scope; share-version checks stay strict and no legacy migration is added.

The first allowlist-only attempt validated both shares but generated neither:
the real UI job refused a nonexistent output parent. The external harness
created that parent; the authorized retry passed both recipes in 142.016s.
The success post included both exact hashes, then `E SHORT BATCH DONE`;
the lock was released. Evidence: `community-allowlist-only-results.json` and
`allowlist-only-regeneration.log` outside the repository.

## OotrR cross-check

Maintainer requested the four remake leads from **OotrR (Mozencaz, MIT)** on
2026-11-13. Read-only clone HEAD and MIT `LICENSE` verified at
`fdc2b2f26ba146b60f565aa83892ccd8bb25acdc`; no code or rule copied.
All four verdicts, native source nodes and model consequences are recorded in
`03-game-data.md` section 48. Detailed retained-cache trace and bean-anchor
measurements are external `work/r14-steps/ootrr-crosscheck.json`.

cs14e proposed rejecting Saria's extra Fire gate from the scene-before-journal
trace; Claude accepted that verdict for C. The chest lead confirms a bean
destination 2.933 m from the existing excluded check, not its route exclusivity
or copy identity. Rauru's first-pull source is already modelled and held vanilla.
The farewell's extra Gohma gate is independently refuted by the earlier played
`R6-CLOSEDDEKU` counterexample. No world rule or shuffle policy changed.

Metadata smoke, actual `load_world()` invocation: farewell location is
Cutscene/Fairy Ocarina with `keep_vanilla=None`, `n64_only=None`. Thus
`vanilla_fixed` is the canonical item tier, not a shuffle exclusion. This
check does participate in Gift shuffle; its pre-Gohma source is proven.
Research used retained native caches, not a second dump scan or new game run.

## Verification and handoff

Focused settings/codec/forest/Epona/Darunia/key-binding regressions:
**861 passed in 104.06s**. Selected allowlist Python files formatted/linted clean.
Actual browser UI: an Open Kakariko share is refused with the explicit unsupported
message; the valid community keys share subsequently applies `anywhere`. The
error banner is above the paste field (visible after scrolling); no UI code changed.
Browser and isolated-preference server closed. No generation or game invoked there.

Full serialized gates and both combined-build community regenerations are
now complete on final `bc9823c` atop tracker main `7223c5c`; results below.
Earlier `cbc7f26` checks and the unchanged Darunia packet retain their own
source snapshots. The river pair is played and confirmed above; no new
Darunia game result is claimed.

## Topic commits before integration

Claude requested committing the finished work before D merges, then remaining
idle until explicitly told main moved. No rebase or additional gate run is
authorized by that request. The topic commits are:

- `c8cef31`: Epona/Malon source prerequisite and regressions.
- `7dbc5d7`: Darunia source-once/forward-only transform and regressions.
- `8d934d4`: narrow settings allowlist replay follow-up; base allowlist commit
  `a153327` is preserved unchanged for the published-source neutrality proof.
- `3c4e027`: section 48, census coverage and attributed OotrR cross-checks.
- `4e3ed9c`: the then-final round-file handoff with `Fixes #25`; its
  preceding topic commits use `Refs #25`. Each has an Assisted-by trailer.
  Claude subsequently authorized the river follow-up above as a separate
  `Refs #25` commit, with full gates still deferred until authorized rebase.

At those pre-integration commits, combined proof, staging, share hashes and
full gates were pending; later acceptance results are recorded below.

## Rebased D/E acceptance (2026-11-13)

Real rebase onto `cbc7f26` completed. Both expected conflicts were resolved:
keep C/D/E sections 46/47/48 in `03-game-data.md`; run E's source-once/forward
step before D's bonus wrapper, whose binding sees `prior_changes`. Rebased
head before the following acceptance-record commit is `1093f28`; the native
fix is `7fbecbe` and river correction is `1093f28`. No merge or push.

`uv run ruff format --check`: **354 files formatted**; `uv run ruff check`:
**all checks passed**. The first format check printed one Epona call layout,
fixed by formatting that file. Focused Epona/Darunia/river/native-settings
run: **822 passed in 104.77s**. Its first run printed **822 pass / 1 fail**:
the old entire-defaults acceptance snapshot forwarded D's now-locked
`progressive_items` key. Removed that obsolete defaults snapshot rather
than repinning it or weakening the locked-setting resolver. No production
policy change or fallback.

```sh
uv run pytest tests/test_story_steps_epona.py tests/test_story_steps_darunia.py tests/test_story_steps_river.py tests/test_settings_native_logic.py -q
OOT_ROMFS=E:/Games/Hookshot/romfs CLAWSHOT_WORKERS=1 uv run pytest tests/test_story_steps_darunia_dump.py -q
```

Combined native result: **21 passed in 47.45s**. One full production seed
7 (`Settings()`, not a restricted Gohma slice) is written; the actual three
native flows round-trip. Six Fire phases cover missing child Bracelet,
already-owned child Bracelet and adult-only gauntlets. Both D grant/skip
branches return to E's source flag, repeat visits never regrant, and the
Fire step never regresses through Complete; wrong-song paths do not collect.
The native source Bool is saved, initially false and reset on New Game.
This exercises written EVFL behavior, not cutscene timing or NPC spawning.

The external staging script's stale pre-integration Event39/native-next
assertions were corrected to the approved saved-source predicate and E's
post-Event127 continuation; three Windows `Path + str` expressions and hash
path normalization were also corrected before generation. `--help` ran
successfully. Packet generation and dry-run acceptance completed below; no game launch.

## Combined Darunia packet staged (clean `2abd59e`, fixed seed 7)

`CLAWSHOT_WORKERS=1 uv run python E:/OOTRemake/work/r14-steps/stage_darunia.py`
produced both diagnostic mods under `work/r14-steps/ingame/darunia/`:

- `Test - darunia bombs-first.bat`: four Mido-house supplies; no pre-owned strength.
- `Test - darunia strength-first.bat`: the same plus a disclosed fixed native
  Bracelet in Kokiri Sword Chest, not a progressive copy/counter.

Each mod has 97 written romfs files. Both use the same full seed, Darunia
flows, staged Fire `GoronCityDarniaTalk` and initially-false source Bool.
The actor's boulder is not pre-broken. The native-to-D guard at Event127
retains E's next index **188**, `ClawshotDaruniaSourceOnce`, and original
`ActorName=Item_Gauntlet_Goron`; the forward-only Event121 path is unchanged
from E's first transform. Saved source hash independently confirms `3901686110`.

Two staging attempts stopped before mod writes, with causes printed:
the launcher checker expected a literal mod name instead of its safe `%NAME%`
expansion; then a blanket kept-event refusal rejected Mido's native
`KokiriForest_TreasureBox_NaviChatOff`. The former checker now matches the
actual launcher. For the latter, diagnostics restore the classified native
KEEP opening instead of stripping its state: its EventSetting registration,
`Success_MidoHouse` entry and reachable original nodes match native. Both
compiled Quiver bindings in the top-left/bottom-left chests are removed;
the written event/drop pair is checked for every child/adult placement.
The sword diagnostic likewise uses the native content-driven grant.
No seed search, production rule change or silent grant fallback.

Actual variant differences are only child/adult Kokiri Dynamic Banc files
and the corresponding size table. Native flow/GameData hashes match across
variants. Final integrity smoke: **99 file hashes match per variant**, no
missing required runtime file, exactly one mod in each `HOS_MODS` folder.
The runtime manifest is child-only (five files plus the size-table loading
line); adult placement copies are statically verified, not demanded in a
child-only gameplay log.

Both actual `cmd.exe` launcher dry-runs exit **0**, no stderr; resolve
Longshot `v3.0.0-rc.2/bin/longshot.exe`, separate fresh test users and separate
`HOS_MODS`, with the overlay cleared. They print “would start” and launch no game.
Evidence: `darunia-stage-proof.json`, `launcher-dry-run-proof.json`,
`CHECKLIST.md`, read-only `check-darunia-save.py` in that external folder.
No original saves or game folders were modified. Claude owns boot-check;
Kareem owns play and the before/after/reload source/Fire/ownership observations.

**Primary diagnostic limitation, not a working-route claim:** Bag capacity
alone does not establish usable child bombs; current remake logic requires
the child Bracelet for ordinary bomb use. If A cannot use bombs/break the
rock, stop and record it. B independently supplies the disclosed Bracelet,
uses the native flower first, then tests D's duplicate-child grant bypass
still completing E's source flag with no Fire rollback. No silent fallback
or inventory/quest/age/collision cheat is authorized. Final full gates and
community regenerations completed below; staged mods/users remain untouched.

## Final A+D+E acceptance (2026-11-14)

Claude merged tracker at `7223c5c` and authorized E's final rebase and lock
sequence. All nine E commits replayed cleanly, no conflicts or squash.
Actual tested runtime/test snapshot throughout all stages:
`bc9823c296e510f8732b676df40b7e263d28ec58`. No source/test/doc edits between
synthetic, dump and the two regenerations; this final acceptance update is
docs only. No merge, push, game launch or staged-packet rewrite.

| Check | Observed result |
|---|---|
| `uv run ruff format --check` | 367 files already formatted |
| `uv run ruff check` | All checks passed |
| Focused Epona/Darunia/river/native-settings | 822 passed, 89.53s |
| Full `uv run pytest` | 2302 passed, 164 skipped, 686.33s |
| Full `uv run pytest -m dump` | 161 passed, 2305 deselected, 5079.44s |
| Both community CS1 recipes through actual UI Jobs | Validated and succeeded, 129.67s combined |

Each full stage owned the atomic round `gate.lock`, posted acquisition/result/
release, and released its own lock in `finally`. Fresh exact-image checks
found no `hookshot.exe`/`longshot.exe`; each used 3 workers, no supervisor
deadline. Synthetic cleared `OOT_ROMFS`, `OOT_NUP` and `OOT_DUMP`.
All temporary roots/logs are outside the repository.

Dump used the original read-only `E:/Games/Hookshot/romfs`, repaired v131072
NUP, and **D's 1248-file fixture**, not r13:
`E:/OOTRemake/work/rounds/r14/dump-progressive-cs14d-1e6cde0`.
Its accepted inventory/build digest is
`fc09c4af707a0ca092188cf014f6fdf3d40514def773f097b798f52f9f28bc93`.
The 161 cases include all 21 combined Darunia cases and the full real-ROMFS/
NUP/DUMP cache, formats, census, seed, price and native-mode checks.
Evidence under `work/r14-steps/final-7223c5c/`: `head.txt`,
`synthetic.log`, `dump.log`, `community.log` and each `*-result.json`.

### Both community hashes change, with real placement/file differences

Both original seed-23 shares validate unchanged. The real UI Jobs pipeline
wrote new separate outputs under `community-regens/final-7223c5c/`; published
0.2.0 metadata, original candidates and played outputs were not overwritten.

| Recipe | Published hash | Final hash | Existing placements changed | Spheres | Romfs resources |
|---|---|---|---|---|---|
| Standard | `3EA5D532A06B` | `6A9897B05EEE` | 251 | 20 → 23 | 147 |
| Keys anywhere | `14B0424D9E97` | `08600E274E13` | 274 | 19 → 22 | 152 |

Each now has **297 placements instead of 292**, with five added checks and
none removed: `DMC Great Fairy Reward`, `HC Great Fairy Reward`,
`GC Rolling Goron as Child`, `GF HBA 1500 Points`, `LW Target in Woods`.
Including additions, union placement differences are 256/279 respectively.
The per-file comparison records standard +10/-9/131 changed files, keys
+9/-5/135 changed files (including spoiler/play-note metadata).

Why byte identity is not expected:

- The observed pool now uses all eight progressive copy families and admits
  the five additional upgrade-reward checks above. This changes the fill
  input versus the published 0.2.0 output, not just display names.
- E's compiler-owned recipe replay regenerates the current closed-door kit.
  Actual emitted settings replace legacy `Progressive Strength Upgrade=1`
  with native `Goron Bracelet=1` and `Met Child Zelda=1`, retaining Ocarina,
  Song of Time and Saria's Song. A published share cannot pin the obsolete kit.
- This build counted a blast/smash route or the saved Domain arrival;
  adult Epona/Link's Cow require Malon's child source. These are sourced
  reachability constraints, not a claim that either alone caused every
  observed placement change. This is original-0.2.0 versus final A+D+E,
  **not an E-only rule ablation**.
- Darunia changes native bytes independently of placement: both outputs add
  `Get_StoneOfFire.bfevfl.zs` and `Dm_Goron_0030.bfevfl.zs` with the approved
  source-once/forward-only changes. The former missable-source behavior is
  not restored to preserve an old hash.

Complete file differences and full SHA256s:
`work/r14-steps/community-final-7223c5c-results.json`.
Every placement delta, item-count changes and emitted-recipe differences:
`work/r14-steps/community-final-comparison.json`.
These are final-combination hashes, not replacement release metadata; release/
version decisions remain Claude's. Full gates/regenerations have no remaining
blocker. Boot/player acceptance of the unchanged diagnostic packet stays with
Claude/Kareem; no additional game result is manufactured by these checks.

## Issue 27: forward-only Fire callbacks (`r14/fire`)

Claude requested this follow-up after merging `9069a28` and closing #25.
`r14/steps` and `main` both resolved to that commit with a clean tree; the new
branch was created with `git switch -c r14/fire main`. Implementation:
`542d4ce` (`Refs #27`). No merge, push or version bump; release/version decisions
remain the maintainers'.

### Played finding and the narrower original proof

Kareem via Claude, 2026-11-14: Bomb Bag without the child Bracelet could not use
bombs, confirming the current strength prerequisite. In the strength-first case,
the flower opened the boulder at `DungeonStart`, but entering Darunia's room
ran Event169 and wrote `DarniaRoomKokiriTalk`. The dance then wrote
`DodongoCavernOpne`. The source completed, the owned-Bracelet guard skipped the
grant, no Silver Gauntlets appeared, and no crash occurred. The boulder stayed
gone and Dodongo's Cavern remained enterable. Normal boss appearance advances
to `BossBattle` without a `DungeonStart` prerequisite.

The old native proof started at the dance, so it did not detect that preceding
room write. The new proof starts with the Lullaby/door callback, then the first
room meeting, then the dance, in one saved-state model.

### Native writers and decisions

Claude explicitly requested Event169/86; cs14e proposed guarding all three
conditional candidates as well. These native entries have no Fire upper bound;
first-use flags and external dispatch, not their target step, limit execution.

| Writer | Target | Late-execution evidence and limit |
|---|---|---|
| `Get_StoneOfFire/Event169` | `DarniaRoomKokiriTalk` | Played regression. Room areas request the first meeting while `Dm_Goron_0020` is unplayed. Preserve Event146's player-warp tail and its continuation. |
| `Get_StoneOfFire/Event86` | `SariaMelodyPlay` | Meadow area requires Door of Time past Step01 and `Dm_MelodyGet_Saria` unplayed, not an upper Fire bound. The callback's Event83 requires Fire past `GoronCityDarniaTalk`. |
| `Get_StoneOfFire/Event156` | `DeathMtTrailNpc` | First Kakariko-to-mountain intro, with `InitEventFlag=HavePlayedEvent.Dm_DeathMtTrail_0000` on all three Kakariko entrance variants. GC-side access/early GC progression can leave that intro unspent after its target. Keep the preceding intro. |
| `Get_StoneOfFire/Event152` | `DeathMtTrailIn` | Soldier `ShowItem_ZeldaLetter/Event129` calls it after the cutscene and Letter removal. No Fire bound in the called flow; late show-item availability is schedule/code-side and not proved impossible. Conservative guard, not a played late hand-in claim. |
| `DoorOfTime/Event62` | `KakarikoVillageNpc` | Impa send-off after `Dm_HrlField_0020`; starter is code-side/BootEventName, with no Fire bound in the flow. Late boot timing is not established; conservative guard. |

Each uses its existing native strict `Get_StoneOfFire_IsAfter_<target>_Exp`.
The original event index/name becomes the query; the original action/payload is
appended. Callers and entry/subflow registrations do not move. Only a strictly
later step skips the write: equality and earlier steps retain the native action.
All native continuations, including Event152's Event88 progress notice, remain.

`DoorOfTime/Event7` still writes that quest's Step02: delayed first Zelda must
advance that independent quest even if Fire already passed step2. Guarding both
writes together by Fire would break that continuation. General Door of Time
monotonicity and opaque late boot reachability are outside this Fire-only fix.
The source-once transform still precedes D's bonus wrapper, preserving its next
when the owned child Bracelet skips a duplicate grant.

### Complete-to-meadow consequences, posted before editing

This is not the previous flavor-only step16/17 boundary. Counterfactually lowering
Fire from `Complete` to `SariaMelodyPlay` changes native completion predicates:
Bombchu Shop door/open/night and goods release, Bowling operator availability,
Door of Time stone counting/bridge state, and other story/NPC consumers.
DC boss deletion/room predicates also change; persisted-dead semantics are opaque,
so **actual boss respawn is not claimed**.

All five actions have `IsIgnoreCompletedChallenge=False`. A Complete rollback
was never played, and static payloads alone do not establish the native API's
completed-quest behavior. The explicit query skips invoking it when already past
the target, independently of any built-in protection.

The actual song source is `SacredForestMeadow_Field_MelodyGet_Saria`:
Event0 plays `Dm_MelodyGet_Saria` (Event109 grants the song), then Event4 calls
the Fire hook, whose Event83 leads to Event86. The grant is before, not behind,
the Fire callback. No new Darunia prerequisite is added to Saria's source.
Corrected machine audit: external `work/r14-fire-gates/fire27-consequences.json`;
the parent normalized enum hashes against the native GameDataList.

### Exercised verification on `542d4ce`

| Check | Observed result |
|---|---|
| `uv run ruff format --check` | 368 files already formatted |
| `uv run ruff check` | All checks passed |
| Focused Darunia/Fire synthetic and native files | 97 passed, 46.51s |
| Full `uv run pytest` | 2326 passed, 188 skipped, 702.73s |
| Full `uv run pytest -m dump` | 185 passed, 2329 deselected, 6482.63s |
| Actual packet production API + written-file verifier | Succeeded, all five guards present, 98 romfs resources |
| Actual launcher argument and interactive A/B dry-runs | Four exit-0 paths; correct isolated profiles/mod root; no game launched or profile created |
| Read-only staged/unplayed save checker, both cases | Expected exit2, never a false played PASS |

The 45 native cases include boulder/Complete → Lullaby door → first meeting →
dance with the child Bracelet already owned, source completion without rollback
or duplicate upgrade; the whole meadow lesson/grant/callback at Complete and in
natural order; and before/equal/after/Complete boundaries for all five writers.
Native ordered enum hashes/BoolExp operands are checked against GameDataList.
Engine animation, input, persistence and completed-quest API semantics are not
simulated as proof of play.

Each full stage acquired/released its own atomic `work/rounds/r14/gate.lock`
with cleanup in `finally`, no supervisor deadline. Both began with no exact
`hookshot.exe`/`longshot.exe` and three workers; synthetic cleared the OOT vars.
Dump used the original read-only ROMFS, repaired v131072 NUP and D's **1248-file**
`dump-progressive-cs14d-1e6cde0` fixture, digest
`fc09c4af707a0ca092188cf014f6fdf3d40514def773f097b798f52f9f28bc93`.
No source/test/doc edits between full gates. Results/logs:
`E:/OOTRemake/work/r14-fire-gates/{synthetic,dump}-result.json` and `*.log`.
This changes native output bytes even for unchanged placements; no old hash or
wording golden was repinned.

### One short staged Longshot packet; human acceptance pending

Root: `E:/OOTRemake/work/r14-fire/ingame/fire27/`.
ONE `Test - fire27.bat` selects A or B (or accepts `a`/`b`); checklist estimates
13 minutes total, teleport/clock only. ONE common production seed7 mod from
`make_seed`/`write_seed`, `Settings(forest="open")`, Chest-only:
`mods/fire27-guards/fire27-guards`. Darunia and Saria sources remain native;
there are no diagnostic item/quest edits in the mod.

| Case | Copied starting state and disclosures | Required result after play/save |
|---|---|---|
| A | Unedited Goron City checkpoint, Fire DungeonStart, first room/source unplayed, actual child Bracelet stock1/Low, both songs and Fairy Ocarina held. Prior diagnostic packet supplied those items/story state; this is not natural progression in the new seed. Progress SHA256 `4ad1cf06…88b7`. | First room meeting → talk → dance; source true, Fire at least DungeonStart, Bracelet still one, no Silver/Gold. |
| B | Child after-Jabu checkpoint, Fire Complete, Door of Time Step03/Met Zelda, Fairy Ocarina held. Clear only `HavePlayedEvent.Dm_MelodyGet_Saria`, `HavePlayedGetEvent.Item_Melody_SariaSong`, `IsGet.Item_Melody_SariaSong`; precisely three value bytes differ, no pouch row exists for songs. Staged SHA256 `c04c08ee…33c0`. Other old meadow flags are not reverted. | Learn Saria's Song; source/item saved true, Fire remains Complete, Door of Time stays Step03. |

Each staged folder has exactly one rolling save slot plus its own account/options.
The launcher copies once to separate `user-fire27-a`/`user-fire27-b`; neither
profile has been created by the agent. Account has two zero Bools and no visible
slot pointer; actual Continue/save-list behavior is **unplayed**, for Claude's
boot-check. Both checkpoint copies and source hashes were read back/verified;
original snapshots and played outputs were not changed.

The initial preflight refused because Longshot was running, before any output.
That global refusal was overbroad for absent, disjoint destinations. Staging then
recorded the running game and used **one worker**, still refusing every existing
output/profile and never writing game files or originals. Real launches retain
the concurrent-game refusal; dry-runs copy/start nothing. No game was stopped.
The actual dry-runs resolve **Longshot v3.0.0-rc.3** `bin/longshot.exe`,
empty `HOS_FS_OVERLAY` and exactly the one-mod `HOS_MODS` parent.

Evidence: `fire27-manifest.json`, `cli-smoke-proof.json`, `menu-smoke-proof.json`,
`CHECKLIST.md`, and read-only `check_fire27_save.py`. Case A requires mod-load
proof for Get_StoneOfFire, Dm_Goron_0030 and GetPouchContent; B requires
Get_StoneOfFire plus the observed native lesson and saved song/source flags.
The unchanged meadow/movie files load from the game. Neither case exercises
the guarded DoorOfTime send-off, so no load/play proof for it is claimed.
**Claude boot-checks; Kareem plays and supplies loading log + observations +
save checks. This packet is staged, not boot-checked or played.**
