# Experimental settings — evidence audit

## Audit scope and approved wording

Audit dated 12 December 2026, against `e37819352690a408e1abd4d398669c15c232df90`.
The original receipts and stale-text observations preserve that pre-change snapshot; the 12 December
player report below updates the evidence and recommendations without inventing versioned passes.
Kareem subsequently approved removing the experimental wording for **free time travel**, **bag bombs
without the Bracelet**, **100-token reward** and **starting full wallet**, plus correcting stale
unplayed claims to bounded historical played evidence. The follow-up changes presentation only:
no settings defaults, validation, logic, placements or runtime patches change. The other thirteen
setting families retain their experimental wording and the coverage limits below.

**Updated recommendations: 17 setting families — 4 DROP, 3 KEEP, 10 KEEP-UNTIL.** The original audit
had 2 KEEP / 11 KEEP-UNTIL and 132 retirement minutes. The new owl report changes O to **KEEP**:
its 15-minute packet is diagnostic, not an automatic label-retirement pass.
The remaining retirement packets total **117 hand minutes**, each independently stoppable within
15 minutes. O is a separate, optional 15-minute diagnostic, for 132 minutes if all are requested.
Preparation and dump checks are maintainer work, not player errands. Nothing was built or staged
for this audit. These are estimates/caps, not measured completion times; unfinished rows stay unproven.
The highest-value packets are **P (pedestal, 15 minutes)**, **S (farewell, 9 minutes)** and
**B (bridge modes, 12 minutes)**: two exercise changed code behind older played claims; the
third closes two wholly unplayed count modes. Fortress jail keys are the higher-severity risk,
but their unreproduced missing-reward fault cannot honestly be retired by a short ordinary-path pass.

## Player playthrough evidence

**PLAYER REPORT — 12 December 2026; version UNSTATED.** Kareem reports using the latest Clawshot
and Longshot available whenever he starts a run; exact versions/revisions per seed and individual
play dates were not stated. His furthest runs reached several bosses; **no seed was completed**.
Source: Kareem's report of 12 December, relayed by the maintainer; this is informal first-person play
evidence, not a packet with a retained build identity or mod-load receipt. No player seed or save was read.

Reported settings: `all_anywhere`, `dungeon_rewards`, `shuffle_master_sword`, `shuffle_hideout_keys`,
`free_time_travel`, `big_poe_count=1`, kaepora owl skips, Rupee shuffle, songs anywhere, and open
Door of Time/forest. The exact forest mode is unstated.

- **all_anywhere:** small keys **and boss keys** found outside their own dungeons opened the right doors.
  Targets, current preload/opening chains and map/compass behavior were not itemized.
- **Master Sword:** found in a chest and worked. This does not describe the current pedestal's first
  stick/nut bag grant, repeat unowned handoff or finale refusal.
- **Dungeon rewards:** swapped rewards granted correctly, including Rauru's normally Light Medallion
  slot being randomized. No reward contents, individual boss list or full story-order pass is inferred.
- **Fortress jail keys:** working after the earlier fix. Exact pickup order, reload, repair revision
  and original lost-key trigger were not stated.
- **Kaepora:** janky: scene opening plays, dialogue skips, then the ending with the owl flying away.
  Lake Hylia, Kakariko and Zora looked roughly normal; Gerudo Valley's fly-away looked odd.
  This does not identify both separate Zora flows or all flight/state branches.
- **Hyrule Field owl absent entirely — UNCLEAR:** consistent with suppression by first-talk flags,
  **or a regression**. Neither cause is established by the report. Do not call the absence intended
  or repaired without a controlled first-talk/story-state comparison.
- Other listed settings have **reported use only**, not new setting-specific acceptance observations.

These observations materially strengthen the named played paths. Their staleness is **UNCLEAR**:
“latest each time” cannot be pinned before or after the commits below, and does not establish a
3.2.0 / 4.0.0 / 4.1.0 pass individually. Historical VOID certificates stay VOID; the new report is
additional evidence, not another failed or void pass. No full-playthrough claim follows.

**Re-evaluation:** keep D/R/P **KEEP-UNTIL** their remaining branch-specific packets, rather than
claim those settings were never played. Keep J **KEEP**: successful keys after a fix do not isolate
the earlier lost-reward trigger. Change O to **KEEP** because the reported result remains visibly
partial/janky and Field absence is unresolved; its packet diagnoses those issues and cannot by
itself approve that presentation. G stays **DROP** as approved; Q and U retain their specific
unplayed gaps. Songs anywhere and the early Door/forest modes are not extra experimental families.

## What “cutscenes” and “open pedestal” mean

- **Opening cutscenes:** `fast_start` choices `intro`, `saria`, `deku_tree`, `kaepora`.
  Only **kaepora** is still explicitly experimental. `saria` here means the opening greeting,
  not her bridge farewell. Default fast start is `intro` only.
- **Saria's bridge movie:** `skip_saria_farewell=false`, a separate experimental switch.
- **Other story speech:** `skippable_story=false` is hidden and enabling it is refused.
  It is withdrawn, not a working experimental cutscene option.
- **Open the adult pedestal / return before Forest:** `logic.free_time_travel=true`, app
  **Free time travel**. This is not opening the Door of Time and not moving the sword.
- **Open the front Door:** `door_of_time=open` (or `song_only`); default `closed`.
  Neither early-Door choice currently says experimental. Both still require the real Zelda/Impa send-off.
- **Move the sword elsewhere:** `shuffle_master_sword`, requiring Chest and free time travel.
  The pedestal still changes age and its first pull becomes a check.
- **Rauru / boss emblems:** `dungeon_rewards` moves the nine rewards, Rauru included;
  it does not skip their story scenes. `event_item_models=true` changes scene appearances,
  not grants, and is not labelled experimental.

Sources: [app metadata](../../src/clawshot/app/settings.toml), sections `fast_start`,
`skip_saria_farewell`, `free_time_travel`, `door_of_time`, `shuffle_master_sword`,
`dungeon_rewards`; [defaults](../../src/clawshot/data/settings.toml), `[defaults]`;
[settings reference](../../docs/settings.md), “Forest and fast start”, “Scene handoffs”,
“Master Sword shuffle”, “Door of Time and returning to child”.

## Reading the verdicts

- **VALID:** the stated, bounded played mechanism has no subsequent relevant product-path change
  found in Git history through the audited head. Not a whole-current-seed or cross-runtime certificate.
- **VOID:** later product changes touch the exercised implementation; the old observation remains
  historical but cannot qualify the changed path. The invalidating commit is named below.
- **UNCLEAR:** source revision, runtime, loading proof or the exercised branch is insufficiently recorded.
- **DOCUMENTED / OBSERVED / UNTESTED** classify runtime evidence separately. An old valid 3.x
  receipt does not become a played 4.x receipt. Synthetic execution, dump inverses, generation sweeps,
  title boots and automated gameplay are never counted as Kareem's hand play.

History was inspected with date-stamped, non-merge `git log` over the setting's patcher/data,
preparation and delivery dependencies, and `git show` for later changes. Shared-file edits were
classified by the actual edited branch, not merely by the file's latest date. No claim here means
that all of `fill.py`, all world logic or all generated output has stayed unchanged since November.

The inventory covers literal “experimental” in [app settings](../../src/clawshot/app/settings.toml),
[CLI](../../src/clawshot/__main__.py), [default comments](../../src/clawshot/data/settings.toml),
[fill contracts](../../src/clawshot/generate/fill.py), and
[play-note generation](../../src/clawshot/generate/__init__.py), `play_note`.
The last is a **play-note heading**, not the JSON spoiler heading. Repeated surfaces count once;
`bridge_count` belongs to `bridge`. Extra starting hearts are covered with starting inventory below,
but have no experimental wording of their own and are not an eighteenth label-removal recommendation.
No tracked CHANGELOG exists at this revision; release history is in README, settings docs and round records.

## Setting-by-setting decision table

Evidence IDs link to detailed receipts, historical checks and packets. The [player report](#player-playthrough-evidence)
supplements the dated receipts without claiming a known build. Defaults are generator Defaults;
these experimental switches also remain off in Recommended.

| Setting / choice | What it does; default | Played evidence | Staleness at audit head | Material gap | Recommendation; smallest packet; dump first? |
|---|---|---|---|---|---|
| `dungeon_items=all_anywhere` | Chest-only remote small/boss keys, maps and compasses, including Ganon boss key; default `own_dungeon` | [D](#d--all-dungeon-items-anywhere): remote Forest door/maps; PLAYER REPORT: remote small **and boss** keys opened correct doors | Old compiler certificate VOID `d5fd8d3f`; new report version UNSTATED, continuity UNCLEAR | Ganon target, current nested opening and menus not identified; no full playthrough | **KEEP-UNTIL D**, 9 min; yes, family/target/opening sweep |
| `shuffle_hideout_keys` | Shuffle Fortress key sources with chests; false | [J](#j--fortress-jail-keys): dated rescue/repair rows; PLAYER REPORT: keys working after fix | Old adapter VOID `881c7d58`; Dec 8/9 fixed rows VALID narrowly; new report continuity UNCLEAR | Original lost-reward trigger not isolated; report does not identify order/reload | **KEEP**; no short pass establishes a universal cure |
| `shuffle_100_token_reward` | Permit progression at the first House100 gift, retain native repeat; false, needs Gift | [H](#h--100-token-reward): Hammer at 100, then repeat gold rupee, Kareem 3.0.0 | VALID policy/Hammer receipt; no later House100-specific grant change found | Not a natural 100-token collection run, child check or every reward | **DROP**; retain the explicit 100-token/grind description; no new hand packet |
| `dungeon_rewards` | Permute stones/medallions within nine slots; false | [R](#r--dungeon-rewards): dated Door/scenes; PLAYER REPORT: swapped grants, including random Rauru slot | Old scene receipts VOID `d68d0664`; Door-only gate VALID; new report version UNSTATED | Fire/Water and LACS story-order branches not itemized; no completed seed | **KEEP-UNTIL R**, 12 min; yes, all nine grants/readers |
| `shuffle_master_sword` | Chest sword, silent pedestal first reward; false, needs Chest/free travel | [P](#p--master-sword-shuffle): dated pulls/age trips; PLAYER REPORT: chest sword found and usable | Old first-pull certificate VOID `02808136`; new report version UNSTATED, continuity UNCLEAR | Chest use reported; current first stick/nut bags, repeat handoff and finale refusal still not described | **KEEP-UNTIL P**, 15 min; yes, current first-pull/cut/registration cases |
| `bridge` / `bridge_count` | Vanilla story/0; optional owned stones 0–3, medals 0–6, combined 0–9, tokens 0–100 | [B](#b--bridge): rc.7 medals below/at; 3.0.0 tokens 15/16/reload | Medals writer VOID `bed90b1b`; token mechanism VALID | Stones/combined unplayed; late story order; current runtime | **KEEP-UNTIL B**, 12 min; yes, ownership subsets/101 token bounds |
| `trials_count` | Seed-selected 0–6 remaining; default 6 | [T](#t--trials): 0 adjusted save/lift; 1 entry/final; 2 non-final, Kareem 3.0.0 | Original zero VOID `cb56d1bc`; corrected zero and Forest 1/2 VALID within scope | 3–5 unplayed; count2 final/Continue; no fresh-zero adulthood proof | **KEEP-UNTIL T**, 15 min; yes, all subsets/defaults/text |
| `dungeon_entrances=paired` | Reciprocal Forest/Fire fronts only; default off | [E](#e--dungeon-entrances): adult fronts/spawns/Continue, Kareem 3.2.0 | VOID current qualification/warp description `fa05d2e8`, `c9e05a75` | Other mouths intentionally excluded; boss-clear/native warp landing unplayed | **KEEP**: genuinely partial feature, not retired by replaying two mouths |
| `gerudo_fortress=fast` | One actual yard-cell rescue, other cells empty/locked; default normal | [F](#f--fast-fortress): guard/key/cell/Card/Continue, Kareem 3.2.0 | VALID normal-key fast path `649c839e`; shuffled-key combination not certified | Alternate arrivals, partial-save refusal, patrol/bridge/entry continuation | **KEEP-UNTIL F**, 9 min; yes, arrival/composition and one-key pool |
| `big_poe_count` | Bottle on sale N, 1–9; default native 5 | [Q](#q--big-poe-count): count1 hunt/decline/sale/repeat/Continue, Kareem 3.2.0; PLAYER REPORT: count1 used only | VALID native-Bottle threshold; moved composition VOID `e253f49f`; new report version UNSTATED | Other thresholds, moved reward/count and separate tenth sale not newly observed | **KEEP-UNTIL Q**, 9 min; yes, every count/language/moved name |
| `logic.free_time_travel` | Return before Forest after first Sheik scene; false | [G](#g--free-time-travel): dated repeated trips/arrival/Prelude/repair; PLAYER REPORT: used only | Repaired ordinary-travel mechanisms VALID; new report version UNSTATED | Not an old-save repair; no new story-order or runtime-specific acceptance | **DROP** as approved for ordinary free travel; not a blanket sword-shuffle pass |
| `logic.bombs_without_bracelet` | Bag bombs without strength; flowers unchanged, bag still required; false | [A](#a--bag-bombs-without-the-bracelet): bag bombs/flower refusal/reload, Kareem 3.2.0 | VALID `bombs.py` and remake bomb rule unchanged since `b64f9592` | Not every newly available route; not proof of correct first Bomb Bag capacity | **DROP**; bounded mechanic is tested, wider route/runtime notes remain |
| `starting_items` | Audited native New Game inventory/tier prefixes; empty | [I](#i--starting-inventory-and-extra-hearts): broad start, lessons, maps; Kareem 3.0.0 | Initial Sword/map claim VOID `5f37734f`; repaired map receipt VALID; other choices unplayed | Other upgrade families/spells/maps; latest chest Bomb Bag defect does not test starts | **KEEP-UNTIL I**, 12 min; yes, all choices/tier/container and pool compensation |
| `starting_full_wallet` | Fill selected wallet once at New Game, not on upgrades; false | [W](#w--starting-full-wallet): 500 at broad start/Continue, Kareem 3.0.0 | VALID scalar initialization; no later wallet-start implementation change | 200/1000 not individually hand-played; no continuing-save refill promised | **DROP**; retain New Game-only and capacity wording |
| `skip_saria_farewell` | Plain actual reward instead of bridge movie/animated gift; false | [S](#s--sarias-farewell-skip): Time ocarina text/direct Field, Kareem 3.0.0 | VOID `97e0304d`, `a20e1ab7`; later non-skip scenes are not a replay | Heart heal/count, once-only/reload, changed Saria actor, skip with instrument rewards | **KEEP-UNTIL S**, 9 min; yes, stock/heart/source/production-order handoffs |
| `fast_start` contains `kaepora` | First-talk flags plus nine later owl-flow speech trims, retain flights; absent | [O](#o--owl-skips): dated flights; PLAYER REPORT: Lake/Kakariko/Zora roughly normal, Valley odd, Field owl absent | VALID historical later-flow trimmer `de36c43c`; new report version UNSTATED; Field absence UNCLEAR | Partial/janky cuts remain; Field suppression versus regression unresolved; not every flow/quest text | **KEEP**; O is a 15-min diagnostic, not retirement; dump/state comparison first |
| `shuffle` contains `Rupee` | All 109 saved floor-rupee sources/167 copies, admitted palette; absent | [U](#u--freestanding-rupees): dated routes/bodies/runtime receipts; PLAYER REPORT: used only | Old delivery/build certificates VOID at named commits including `ff053959`; new report version UNSTATED | No new named current-output, surface, reload or natural-ridge observation | **KEEP-UNTIL U**, 15 min; yes, all sources/copies/contracts/member sizes |

## Runtime differences that apply to every row

Public release notes were read as documentation only, not runtime source. References are the Longshot
release pages titled **v3.2.0**, **v4.0.0**, **v4.1.0**, sections “What's new” and their detailed
Features/Fixes lists. Canonical public references (documentation, not source):
`https://git.magicbean.dev/MagicBeanDev/Longshot/releases/tag/v3.2.0`,
`https://git.magicbean.dev/MagicBeanDev/Longshot/releases/tag/v4.0.0`,
`https://git.magicbean.dev/MagicBeanDev/Longshot/releases/tag/v4.1.0`.
Repository corroboration is linked below.

- **DOCUMENTED, 3.2.0:** repairs the first-adult-night clock when loading outside Field, old-save
  deletion/read handling, and movie shape/timing. Thus a successful clock or skipped-movie check on
  3.0.0 cannot isolate Clawshot's behavior on 3.2.0. No documented rewrite of Clawshot's inventory/count
  predicates was found; that is not proof of equivalence. See also [clock record](r16-time.md).
- **DOCUMENTED, 4.0.0:** rebuilt builder/game side; RomFS read directly from NUP; profile-managed mods,
  changed mod ordering/loading and save slots; game waits for save commit at shutdown. First adult-night
  clock also clears inside Field. Debug inventory now supplies some containers, and a Debug cinematic
  skip was added. These can mask bad fixture state, missing declarations or scene behavior. Record
  debug/cinematic settings and do not use inventory cheats in acceptance rows.
- **OBSERVED, 4.0.0:** Kareem's app Play/new seed/save/Continue/tracker checks on 6 December establish
  that loading route, not each experimental setting. The Fortress reports on 8/9 December establish
  a real bounded regression/repair result. [Longshot 4 record](r28-longshot4.md), “Played results”;
  [Fortress pair](r29-fortress-guards.md), “Played paired follow-up”.
- **DOCUMENTED, 4.1.0:** adult Lost Woods sound-lock crash fix (reported since 3.0.0), new builder-window
  default, Save/Restart/Quit behavior, and script actor/physics/storage repairs. Clawshot's RomFS settings
  do not thereby use that script API. Lost Woods/farewell/entrance traversals and save/reload remain
  relevant retests, not assumed failures.
- **OBSERVED, 4.1.0:** BBender reports automatic pack-member size correction where 3.2.0 corrected none.
  His WP31–33 rows are actual 4.1.0 pickup plays, not app Play qualification or evidence for 3.2.0 size
  formulas. [World pickups](../world-pickups.md), “Run WP31 on Longshot 4.1.0” and “Run WP33”.
- **UNTESTED:** except the explicitly named pickups, there is no setting-specific 4.1.0 played pass in
  the audited public record. Plain-build detection is not scene/grant acceptance;
  [plain-build advice](r29-longshot-advice.md), “Evidence” / “Verification boundary”.

DROP means the mechanic no longer needs a generic experimental badge on the available evidence, **not**
that every runtime is certified. KEEP-UNTIL packets below target the maintainer's selected current 4.x
runtime, with its exact version pinned in the receipt; do not record “Longshot 4” alone. U additionally needs
its stated 3.2.0 comparison while that runtime remains supported. No migration or old-seed repair is implied.

## Detailed receipts, history and packets

### D — All dungeon items anywhere

- **Played:** Kareem, 12 November, Hookshot 2.1.0: same-dungeon small-chest Map/Boss Key losses;
  repaired child Deku map/compass menu and saved ownership; repaired Forest boss key/indicator and
  normal boss-door opening. Literal-Bool boss variant lacked the indicator; post-door save/reload was
  not established. [Round 13](r13-dungeon-items.md), “Played defect”, “Fixed child”, “Native boss candidate”.
- **Played:** Kareem, 18 November, runtime not stated in the track's paragraph: remote Forest
  map/compass saved, but debug-adult map unavailable; remote Forest boss key opened its normal door.
  Do not erase the map failure: the fixture lacked native adult UI readiness.
  [Round 18 dungeon items](r18-dungeon-items.md), §2 “Off-area pause map grant”.
- **Played:** Kareem, 19 November, rc.7: map/compass display accepted. The summary does not identify
  every source/target, so that breadth is **UNCLEAR**, not a full family matrix.
  [Round 18 overview](r18-overview.md), “Played results”, map/compass row.
  Named small-key gates also include outside/inside-dungeon credit, spending, reload and whole-seed
  presentation; [key record](r12-keys.md), “Gate 3” and later presentation records. These are prior
  mechanisms, not additional dated all-anywhere passes.
- **PLAYER REPORT, version UNSTATED:** [12 December report](#player-playthrough-evidence) confirms
  remote small keys and boss keys opening their correct doors in real runs. This is stronger than
  isolated fixture evidence, but no targets, opening chain or runtime were identified. Continuity
  against `d5fd8d3f` is **UNCLEAR**, not a new current-compiler pass. **KEEP-UNTIL D** remains for
  the specific Ganon/menu/nested-opening gaps; it is no longer accurate to call remote keys unplayed.
- **Staleness:** all old current-compiler certificates **VOID** at `d5fd8d3f` (5 December), which changes
  generated nested preload declarations in `patch/keys.py`. The newer Jabu three-arm run is **automated**
  by the maintainer on 3.2.0, not Kareem's all-anywhere replay; it tests one Giant Wallet chain.
  [Jabu preload](r27-jabu-preload.md), “Played evidence”. No subsequent remote-key hand matrix found.
- **Built/unplayed:** Mido remote Forest kit, clean child remote Deku menu control, and untried
  Ganon/other target-opening combinations. Historical coverage: 600 all-anywhere seeds, zero exhausted,
  3322 synthetic / 375 dump passes at `ab6b66da` in [Round 18](r18-dungeon-items.md), §1 / §2.
  These prove neither current preload behavior in game nor a complete playthrough.
- **D packet, 9 minutes:** D1 remote map+compass already beside unopened chests, enter the target
  normally and inspect menu (3); D2 remote Ganon boss key at an accessible chest, then normally open
  its prepared locked boss door (3); D3 current nested Jabu opening plus Save/Continue/credit (3).
  Dump first: all released families × targets × actual opening chains, with the emitted nested declarations.
  Prepared independent checkpoints replace long travel, not the actual grants or door actions.

### J — Fortress jail keys

- **Played:** Kareem, 19 November rc.7, after real Valley boss Yes: one rescue and red-rupee
  replacement, leave/return/Continue once-only. [Round 18 overview](r18-overview.md), “Played results”.
- **Played attempt:** Kareem, 20 November 3.0.0: red-rupee drops seen, keys not found; incomplete
  checklist, not four-rescue acceptance. [Round 19 keys](r19-keys.md), “Fortress: staged four-rescue continuation”.
- **Played:** Kareem, 21 November 3.0.0: four keys from four chests, four guard rupee rewards/rescues,
  card once and 30-rupee Training Ground entry. Earlier source01 net-zero allegation was withdrawn
  as a discontinuous-save measurement gap, not silently counted as a bug.
  [Round 20](r20-cows.md), “Played acceptance — 2026-11-21”.
- **Staleness:** those adapter passes **VOID** for the repaired output at `881c7d58`, 8 December:
  sibling key-pack inheritance is now isolated. **Played/VALID:** Kareem, 4.0.0, 8 December: candidate
  and released control each paid +20 on the ordinary guard013 path. 9 December: same two-reward order
  ended with one key in both arms; released wallet ended 20 lower, fixed wallet paid correctly.
  No retained intermediate save attributes that loss to either pickup. Original invisible-pickup fault
  remains unreproduced. [Guard report](r29-fortress-guards.md), “Played follow-up” and “Played paired follow-up”.
- **PLAYER REPORT, version UNSTATED:** [12 December report](#player-playthrough-evidence) says
  Fortress jail keys work after the earlier fix. This corroborates repaired ordinary use; it does
  not identify the repair commit or reproduce/isolate the invisible/lost-reward condition.
  Staleness of this new report is **UNCLEAR**; **KEEP** remains for that unresolved failure class.
- **Built/static:** 16 native/replaced configurations × 24 pack orders; 62 focused synthetic, 17 native
  matrix and 3 native writer-consumer passes; 129 off-mode output files identical. No runtime all-order
  proof follows. Untaken recovery, fixed repeat/reload and adverse publication order remain unplayed.
- **KEEP:** a short check of both pickup orders/reload would add evidence, but cannot truthfully promise
  retirement of a warning about an unreproduced key-loss path. No retirement minutes are claimed.

### H — 100-token reward

- **Played/VALID:** Kareem, 20 November 3.0.0 stable: control repeats Gold200; candidate gives usable
  Hammer at 100, then native repeat Gold200. Fixture changes only token stock to 100: not natural
  collection of 100, not child, and no separately claimed played-save inspector pass.
  [Round 19 tokens](r19-tokens.md), opening verdict, “Native first versus repeat”, final gameplay hold.
- **History:** `_house_reward_spec` in `generate/tokens.py` retains the `7d0bb0f1` policy; later
  `c1683a24` admits song/ocarina token rewards, not this House100 branch. The Hammer first/repeat sites
  remain native-gated, not a new once-only writer. Shared gift-display changes do not add a House100
  display site. No later House100-specific behavior change found. This is a policy/grant-scope VALID,
  not a certificate for newly admitted gift items.
- **Automated/built:** 100/100 model collection; 400 accepted seeds, no exhaustion, including 95
  option-on progression-at-House100 placements; first/repeat exact native inverse and CLI/schema
  coverage; 103 refresh-focus passes, historical 499 dump passes. The original synthetic run had a
  listener setup error followed by isolated success; it was not a clean first pass.
  [Same record](r19-tokens.md), “Locked production-pool sweep” / “release-main refresh”.
- **DROP:** lifting a deliberate junk-only policy is no longer an unplayed runtime experiment.
  Keep the explicit requirement that a seed may demand all 100 tokens and the ordinary gift-palette limits.

### R — Dungeon rewards

- **Played:** Kareem, 19 November rc.7: first-pull shuffled reward and owned-three-Stones Door opening
  with Dodongo/Jabu unfinished, stayed open/no escape or moat; 19/20 November 3.0.0: two-Stone refusal,
  saved closed Door. [Settings reference](../../docs/settings.md), “Dungeon rewards and Ganon's Castle bridge”;
  [Round 18 overview](r18-overview.md), “Played results”. Door v1 was blocked by already-open test chests,
  not a feature failure; v2 passed. [Rewards record](r18-rewards.md), “Door v2 PLAYED PASS”.
- **Staleness:** grant leaf `patch/rewards.py` remains `743c71b3`; owned-Stones Door leaf remains
  `47c625b2`. The bounded Door checks are **VALID**. The old whole reward-scene certificate is **VOID**
  at `d68d0664` (28 November): models/Notes and scene composition changed.
- **Later human presentation evidence:** BBender, 25/26–28 November, 3.2.0: Gohma→Light,
  Barinade/Ruto→Spirit, Rauru→Emerald, Impa/Nabooru awakenings→Sapphire/Shadow; King Dodongo/Phantom
  Ganon vanilla controls. Final suite 29/30 passed; Volvagia/Morpha changed rewards unplayed.
  Kareem, 29 November 3.2.0: Gohma's Light model/caption/Key Items and Rauru's native reward observed.
  [Event items](../event-items.md), “Result” / “Evidence”;
  [PR43 integration](r24-pr43.md), “Kareem's tier1 play report”. Source-pin continuity of contributor
  pre-integration presentations is **UNCLEAR**, not automatic final-head qualification.
- **PLAYER REPORT, version UNSTATED:** [12 December report](#player-playthrough-evidence) adds
  correct swapped grants in real runs and explicitly random Rauru-slot behavior. It supplies no
  boss list or LACS/awakening-order result, and cannot be pinned around `d68d0664` (**UNCLEAR**).
  **KEEP-UNTIL R** remains for Fire/Water and ownership-versus-awakening branches, not for a claim
  that randomized reward grants or Rauru have never worked.
- **Built/unplayed:** Forest post-warp diagnostic, absent natural child-warp/late-LACS controls,
  and Round21 P6 late-story packet (hours, not a short requested row).
  Historical 300 reward/count-bridge seeds, 3768 synthetic / 486 dump passes; 512 ownership subsets
  and native completion-reader inverses. [Rewards](r18-rewards.md), “Frozen implementation checks” /
  “READY — final counting”; [LACS](r19-lacs.md); [checks](r21-checks.md), “Result in one table”.
- **R packet, 12 minutes:** R1 changed Fire reward/awakening from a boss-finished pre-warp checkpoint (3);
  R2 changed Water reward/restoration (3); R3 finding Shadow/Spirit medals without their awakenings
  must not trigger LACS (3); R4 both real awakenings complete, approach native LACS and then bridge
  with its gift moved, without pretending medal ownership completes bosses (3).
  Dump first: all nine grants, closed-Door and LACS/completion readers, props off/on composition.
  These are independent prepared states, not a full randomized playthrough.

### P — Master Sword shuffle

- **Played failures:** Kareem, 20 November 3.0.0: v2 froze on first white-faded handoff; v3 first pull
  and child return passed but second unowned pull froze. **VOID** at repairs `ee3f37ec` and `66b5b7e6`.
  V4 control native grant/return passed. V4 candidate 16:11–16:21: first unowned pull, child return,
  second unowned pull, chest grant/immediate equip/use and owned round trip passed. Exactly two unowned
  pulls; third accepted by path equivalence, not observed. No finale-refusal/reload/full-playthrough pass.
  [Sword record](r19-sword.md), “played failure”, “v3 played repeat-pull failure”, “Final acceptance”.
- **Staleness:** v4 pose/era guards unchanged, but full first-pull pass **VOID** for current grant code
  at `02808136` (3 December), adding missing stick/nut bags. Later writer compositions also differ.
- **PLAYER REPORT, version UNSTATED:** [12 December report](#player-playthrough-evidence) adds a
  chest-found, usable sword during actual runs. Chest acquisition/use is not an unplayed feature.
  The report does not qualify the changed pedestal bag path at `02808136`; revision continuity
  stays **UNCLEAR** and **KEEP-UNTIL P** remains for bags, handoffs and finale refusal.
- **Automated/built:** 300 option-on seeds; v4 415 native-cut and 14 registration checks, integrated
  4007 synthetic / 749 dump passes. Later bag guard has native/synthetic first-pull and repeat controls.
  The three 10/10/5-minute follow-up suggestions were **not staged**, not played; no existing executable
  packet can be promised. [Writer pairs](r27-writer-pairs.md), “Authorized pedestal follow-up” /
  “State at round close”.
- **P packet, 15 minutes:** P1 first pull with no Stick Bag and a stick reward, silent handoff/usable bag (3);
  P2 nuts with the ordinary existing Nut Bag, no second processing/heal/grant (3);
  P3 repeat unowned travel, no accidental sword and normal control (3);
  P4 chest sword, use and owned age trip (3); P5 finale admission refuses unowned Master and accepts owned
  Master from separately prepared approach states (3). Maintain the cinematic handoff, not a diagnostic
  shortcut around it. Dump first: both ownership states, bag tiers, all repeat cuts, actual registrations.
  If a first-pull movie exceeds its cap, retain the label rather than call a partial movie a pass.

### B — Bridge

- **Played:** Kareem, 19 November rc.7: medals below/at threshold. Old writer receipt **VOID** at
  `bed90b1b` (20 November), which adds token mode and changes threshold-row serialization. The medals
  output is intended to remain equivalent; no fresh medals play is implied by that intent.
- **Played/VALID:** Kareem, 21 November 3.0.0: 16-token bridge shut at 15, chest token gave 16, native
  bridge scene, persisted after Save/Continue. `patch/reward_bridge.py` has no later change. This is a
  stock counter, not killed-Skulltula count. [Trials record](r20-trials.md), current bridge verdict;
  [settings](../../docs/settings.md), “Dungeon rewards and Ganon's Castle bridge”.
- **Built/unplayed:** stones and combined reward thresholds; late Light Arrow story order. The historical
  paired controls and old token diagnostic are not current-runtime packets. Synthetic oracle covers all
  512 reward ownership subsets and thresholds, duplicates/refusal, all 101 token boundaries; native
  inverses retain latch/story tail. [Rewards](r18-rewards.md), “Frozen implementation”; [Trials](r20-trials.md),
  “Ordered acceptance”. No new sweep is needed just to establish numeric comparison; focused native
  sweep of emitted modes should precede hand time.
- **B packet, 12 minutes:** B1 stones below/at, no token/reward spending (3); B2 combined stones+medals
  below/at, no double counting (3); B3 medals below/at (3); B4 chest token below/at plus one saved
  reload of the open bridge (3). Stage natural threshold-crossing pickups immediately beside each
  approach; record actual counters and loads. R4 separately closes late-story ordering.

### T — Trials

- **Played:** Kareem, 21 November 3.0.0: initial zero had no barrier but no usable lift; **VOID** zero
  implementation at `cb56d1bc`. Corrected TEST-COPY sets age and 0090 history, lift down/ride up/return
  and Save/Continue passed. **VALID corrected lift mechanism; not a fresh New Game initializer pass.**
  [Trials](r20-trials.md), “Exhaustive reader census and zero-only fix” / “4b gameplay PASS”.
- **Played/VALID:** Kareem, 23 November 3.0.0: P1 fresh-game one beam/text, incomplete trial due to
  missing setup gear; S1 adjusted castle save completed final Forest trial, barrier scene/pots/lift;
  S2-a Forest cleared, Shadow beam/barrier stayed. S2-b could not finish without Golden Gauntlets.
  Save/Continue after count1 barrier was not reported. Counts3–5 **not played**.
  [Checks](r21-checks.md), “Played”. Selection/default writers unchanged after these passes;
  `a4363f4b`/`dc5aaa3f` later change **Light trial access logic**, not those played Forest cores.
- **Built/unplayed:** S3–S5 save-route packets and optional six-trial controls; P2–P5 fresh routes
  intentionally not recommended (hours, incomplete starting kit). P6 LACS remains separate.
  Historical 500 accepted seeds, all20 three-trial subsets; native 0–6 initial-value/last-core trace,
  default6 all-file parity; corrected gate 4196 synthetic / 816 dump passes. Later combined starts
  were built, not played. [Trials](r20-trials.md), “Ordered acceptance”, “Rebased lift follow-up”,
  “Integration with merged starting inventory”.
- **T packet, 15 minutes:** T1/T2/T3 count3/4/5 from independently prepared correct core-ready
  snapshots: check named beams, clear one real non-final core, tower still shut (3 each);
  T4 final remaining core at count2, scene/lift/pots (3); T5 zero barrier/lift and a saved reload (3).
  Dump first: all64 subsets, initializer/default6 identity, selected trial text and current Light rules.
  This retires the finite counter mechanism, not a claim of five natural full routes to adulthood.

### E — Dungeon entrances

- **Played:** Kareem, 30 November 3.2.0, EN-01: swapped Forest/Fire adult front approaches, correct
  entry/return spawns and Save/Continue. [Entrances](r25-entrances.md), EN-01 played report;
  [settings](../../docs/settings.md), “Dungeon entrances”. No child/boss-clear/blue-warp acceptance.
  Kareem also played private Shadow/Spirit fronts both ways, adult and child, with reported reload
  persistence on 1 December 3.2.0. Those mouths **did not ship**; their pass cannot qualify the
  public Forest/Fire option or imply the held set is complete.
  [Round26 outcome](r26-overview.md), “Outcome”.
- **Staleness:** **VOID** as a current end-to-end qualification at `fa05d2e8` (1 December: native
  contract refusal and Forest blue-warp region) and `c9e05a75` (3 December: missing inputs/composition).
  These mostly harden/refuse inputs, not proof the played front was wrong. The source-return observation
  stays historical; no fresh swapped-front current-head run was found.
- **Built/automated:** WALK-01 Deku/Dodongo was built/dry-run and title-booted, not a played child
  route. Reciprocal graph/age/certificates, 80/80 allocation oracle, 196 repaired focus, 99 synthetic
  plus3 native Bolero checks, and later hardening 152 plus1 dump checks are recorded in
  [Entrances](r25-entrances.md), “Private prototype” and later verification, and
  [Hardening](r26-entrance-hardening.md), verification/scope. The later
  [Round27](r27-overview.md) gate is not a new entrance play. No public target-specific3.0.0,
  4.0.0 or4.1.0 hand receipt was found. Paired can choose fixed points; no child, first-entry story,
  death/void/cold-restart, boss clear or blue warp was certified by EN-01.
- **KEEP:** only Forest and Fire are deliberately admitted. Replaying them cannot make the option a
  whole-dungeon shuffle. Boss doors and blue warps remain native, Forest warp landing unplayed.
  Do not attach a small packet to an implied promise that the other mouths are done.

### F — Fast Fortress

- **Played/VALID:** Kareem, 30 November 3.2.0: one retained guard/key/cell/talk gives Card, skipped
  cells empty **and locked**, result unchanged after Save/Continue. Product `649c839e`; `fortress.py`
  has no later product edit. The proposed open-cell repair was never applied; the actual locked state
  was explicitly accepted provisionally. [QoL](r25-qol.md), “Provisional ship decision” /
  “Continue confirmation”. CLI still promises empty **open** cells and says unplayed: both are stale.
- **Built/automated:** 1055 focused synthetic, 18 native and a broad registration pass; combined QoL
  200 seeds, zero exhausted, one key/source04, no skipped checks. Alternate arrival entry points,
  existing partial-save refusal, patrol/Valley bridge and Training Ground continuation were not played.
  Fast + shuffled jail keys is not covered by the normal-key fast pass; the jail warning remains separate.
- **F packet, 9 minutes:** F1 Wasteland-side fresh zero-rescue arrival, skipped cells/one live rescue/Card (3);
  F2 use Card for Training Ground and observe bridge/patrol continuation, saved reload (3);
  F3 a private already-one-rescued normal-mode save entered with fast selected must remain normal (3).
  Dump first: every entry writer, zero/partial-rescue guard and one-source key pool, native grants composed.
  Do not retire the separate jail-key warning by doing this packet.

### Q — Big Poe count

- **Played/VALID native-Bottle branch:** Kareem, 30 November 3.2.0, count1: hunted/bottled Poe,
  decline, sale pays native30 and100 points, bottle gift, repeat no duplicate, Continue retains result.
  [QoL](r25-qol.md), “Kareem's played report”, “Continue confirmation”. Count patch `big_poes.py`
  remains `649c839e`; no other count has an individual hand receipt.
- **VOID for current moved-reward composition:** `e253f49f` (3 December) fixes count text plus marked
  gift names. Kareem reported a **build-time** failure for non-Bottle prizes at non5 counts; no broken
  seed was written. [Big Poe lines](r27-big-poe-lines.md), problem/verification sections;
  [settings](../../docs/settings.md), “Big Poe count”.
- **Built/automated:** 57 synthetic and5 every-language dump cases cover count/name composition,
  inverse preservation of native sale and separate tenth milestone. A writer-pair public-generation
  probe forces count1 plus moved Boomerang. [Big Poe lines](r27-big-poe-lines.md), verification;
  [Writer pairs](r27-writer-pairs.md), N6 / “Verification”. These are not played collector rows.
- **Q packet, 9 minutes:** Q1 non-Bottle shuffled gift at count2: decline then first sale, no premature
  gift (3); Q2 next sale exactly one named/usable gift, repeat/Continue no duplicate (3);
  Q3 count9 prepared at eight sales, ninth gift and tenth native milestone remain distinct (3).
  Dump first: N1–9 × moved/native prize × every language and untouched sale/refusal/repeat branches.

### G — Free time travel

- **Played:** Kareem, 9 November Hookshot, exact per-row version unrecorded: early return/repeated trips/Continue and patched
  Prelude; initial first arrival had invisible Sheik. That old presence variant is **VOID** at
  `462955f4`. Repaired first arrival same day showed Sheik, then immediate child return.
  [Answers](../playtest/answers.md), R9-FREE-TRAVEL, R9-PRELUDE-PATCHED, R9-FIRST-PULL, R10-FIRST-PULL-FIXED;
  [age record](r10-agetravel.md), §1. Runtime is **UNCLEAR** at the exact-build level, not invented
  Longshot3 evidence. Kareem, 17 November rc.7, P4: immediate early child return cleared the clock
  hold; later ENV/late-first-exit repairs were not separately hand-verified. That clock caveat does
  not become a missing ordinary pedestal mechanic. [Time record](r16-time.md), “v4 played closure”
  and later v5/late-first-exit sections.
- **Staleness:** early return certificates also predate `bcf36a2f`/`81bf50f8`/`e78b214b` clock/door
  repairs and `b9d88ed5` child equipment repair. **VOID** as the present combined path. Kareem's
  19 November rc.7 child return and 20 November 3.0.0 sword-control normal owned round trip exercise
  the repaired path and are **VALID**: `age.py` last changed at `05df7c4e`, `equipment.py` at
  `b9d88ed5`, and ordinary Door code at `47c625b2` (owned-Stones branch only).
  [Round18 overview](r18-overview.md), “Played results”; [Sword](r19-sword.md), “Reported v4 boot / played control”.
  The 20 November candidate swordless trips are additional historical combined-setting evidence,
  not qualification of the later changed pedestal grant.
- **Later evidence:** Kareem, 7/8 December 4.0.0: corrected first-arrival Hookshot direction fits its
  box; not a new free-return/Prelude test. `cc6ee081` and later `b1d98016` alter clue text/selection,
  not pedestal binding/Sheik-presence/equipment mechanics. [Small fixes](r29-small-fixes.md), “Gate and play result”.
- **Automated/built:** age Banc/GameData inverse, pre-Forest return/first-scene/Prelude guards,
  Door chronology and ownership-safe child equipment cases. R9 final733 synthetic/86 dump;
  R10 age/Door786/90; [Round10](r10-agetravel.md), “Final four-command gates”;
  [Round9](r9-sheik.md), “Final single-worker gates”; [Round16](r16-time.md), clock/door verification.
  Old first-arrival/return packets are historical runtime-specific artifacts, not current requests.
- **DROP:** the distinct ordinary free-return mechanic has repeated corrected acceptance, not a partial
  implementation. Keep the new-seed-only, Prelude-after-Forest and runtime clock qualifications.
  Do not extend this recommendation to Master Sword shuffle or claim 4.1.0 play.

### A — Bag bombs without the Bracelet

- **Played/VALID:** Kareem, 25 November 3.2.0, frozen `e86687a`: Bomb Bag/no Bracelet, bombs usable,
  Boomerang works, Goron City flowers refused; after relaunch/Continue bombs still work and Bracelet
  stock/lift grade remain absent. [Games](r22-games.md), “Played results”. `patch/bombs.py` and
  `data/world/remake/bombs.toml` have no change after feature commit `b64f9592`.
- **Automated/built:** 350 paired seeds per arm including starting Bag cohort, zero exhausted;
  option-off preset placements/spheres identical; 4429 synthetic / 844 dump passes, plus native
  one-parameter inverse and source parity. [Same record](r22-games.md), “Gate and sweep receipts”.
  Earlier candidate/control packets are played only for the stated row; not every route is tested.
- **DROP:** the exact optional bomb-strength bypass, including its important flower negative control,
  is proved. A separate first-Bomb-Bag capacity defect reported in December is not evidence that
  this bypass fails; starting or finding a correct bag is a different contract.

### I — Starting inventory and extra hearts

- **Played:** Kareem, 21 November 3.0.0: New Game starts with Kokiri Sword, Deku Shield, Slingshot,
  Boomerang, bombs/Bracelet/Hookshot, Time ocarina, Lullaby/Storms, Adult Wallet, Deku map/compass,
  six hearts/500; items and lessons work, Time retained after Saria, adult pull and Continue pass.
  Missing pause maps were a failure, not part of that pass. **VOID original Sword-start map state**
  at `5f37734f`; the later A-v2 map follow-up passed, **VALID**, no later `start_items.py` change.
  [Starting record](r20-start.md), “Post-play” / “Starting-Sword follow-up”; [Round20 outcome](r20-overview.md),
  starting inventory; [settings](../../docs/settings.md), “Starting inventory”. The track's final
  play-held paragraph predates the later accepted outcome: do not treat it as a new failure.
- **History/coverage:** `starting.py` / `generate/start.py` retain `a3ee1b26`; start patch last relevant
  change `5f37734f`. Starting items do not complete lessons/story. Historical pool prefix compensation,
  native initializer oracle, bounds/refusals, option-off all-file parity and 44 follow-up native/synthetic
  passes; 300 initial starts-on generations accepted on their first attempts in “Frozen-source parity,
  sweep and gate receipt”. Broad A/B/A-v2 do not individually exercise every tier, spell or dungeon map.
  A-v2's map result does not independently itemize another Continue or main-control play.
  Optional Q-MAP/Q-WAL were proposed, not staged acceptance; [QoL](r25-qol.md), “Evidence ledger”.
- **Extra hearts:** unlabelled `starting_hearts=0`, valid0–17. Six-heart start/Continue is the played
  numeric case; maximum20 and no-refill-existing-save remain parameterized/native checks, not new play.
  It is not a separate experimental label counted above.
- **Private-note reconciliation:** `hand-results.json`, `row_17`, initially called a small-Bag result a
  baseline confound. **Superseded** by `pending.md`, 12 December 03:50/05:40: small-Bag chest gave30
  with progressive OFF and ON on released0.3.11. That proves the tested chest defect, not a failed
  New Game starting Bag. The starting path is separate (`patch/start_items.py`, `transform`), and has
  no current capacity retest. Do not infer safety or failure from the other entry point.
- **I packet, 12 minutes:** I1 fresh minimal first-Bag start, exact20 capacity/ammo/no Bombchus,
  no strength, actual bag use and save (3); I2 fresh highest-tier bundle (Longshot/strength/scale/
  quiver/bullet bag/magic) ownership plus representative usable action (3); I3 same start's songs
  leave real lessons available, non-Deku map/compass accessible after real target entry (3);
  I4 independent maximum-heart/Giant-wallet start, Continue and an existing-save control not refilled
  by selecting starts (3). Dump all admitted choices/prefixes/initializer/pool copies first.
  If a live bag defect remains unresolved, I1 cannot retire the label by accepting the wrong capacity.

### W — Starting full wallet

- **Played/VALID:** the same 21 November 3.0.0 broad New Game and Continue hold500. The later Sword
  map repair does not alter wallet initialization. `start_items.py`'s wallet handling and `starting.py`
  wallet selection have no subsequent wallet change. [Starting record](r20-start.md), “Post-play”;
  [settings](../../docs/settings.md), “Starting inventory”.
- **Built:** native sequence selects the wallet and adds its capacity after setup; bounds and
  default/off parity are in the starting oracle. 200/1000 and every start combination are not
  individually played. Later trial+Giant-wallet combined output was built, not played.
  [Trials](r20-trials.md), “Integration with merged starting inventory”.
- **DROP:** no new grant family, continuing-save writer or upgrade-time refill. Retain that exact
  contract; I4 is optional cross-runtime/boundary evidence, not required to relabel this scalar control.

### S — Saria's farewell skip

- **Played:** Kareem, 20 November 3.0.0: actual Time ocarina text then direct Field, no movie;
  brief Saria pop-in accepted cosmetic. Minuet and Impa morning checks, then Minuet stock-v2 at
  14:10–14:16, are separate always-on no-instrument lesson guards, **not farewell reruns**.
  Native-Fairy Minuet has accepted inference for two missing load lines; Continue/re-entry not reported.
  [Scenes](r19-scenes.md), “Played results” / “Minuet v2 PLAYED PASS”.
  A second **played** skip-on receipt exists: Kareem, 23 November3.0.0, PR40 arm07,
  no movie/visible ocarina, correct Fairy text and ownership. Optional07b lacks an individually
  itemized result. This pass is also **VOID** at the later heart/Saria changes below.
  [PR40](r21-pr40.md), “Played results”, arm07.
- **Staleness:** farewell plain-get **VOID** at `97e0304d` and `a20e1ab7` (24 November), adding then
  correcting post-grant heart recovery. `d68d0664` also replaces bridge Saria's actor/schedule.
  Later Kareem/BBender normal farewell appearance/fanfare passes, including 29 November single-ocarina
  on/off, use the movie path and do not replay `skip_saria_farewell=true`.
  [Event items](../event-items.md), “Saria's farewell”; [World pickups](../world-pickups.md), played scene rows.
- **Automated/built:** stock matrix, native source-once/heart handoff and production-order composition;
  historical corrected gate533 dump passes and300 seed sweep; full synthetic run had a startup error
  followed by three isolated passes, not a clean full run. Old farewell/lesson pairs exist, but need
  current output rather than unchanged replay. [Scenes](r19-scenes.md), “Corrected gate”.
- **S packet, 9 minutes:** S1 skip on with Heart Piece while injured: exact piece increment, heal,
  normal Field continuation/no movie (3); S2 instrument reward skip on, correct ownership/active Time
  precedence (3); S3 save/title/Continue and cross bridge again: no duplicate, no repeated scene (3).
  Dump first: actual selected stock/heart branches and current Saria/scene-model writer composition.

### O — Owl skips

- **Played/VALID later-flow trims:** Kareem, 19/20 November 3.0.0 stable: castle short fly-away/no
  speech with banner/map/Malon retained; Kakariko/Lake-approach short look/fly-away; summit/Lake
  short offers and working flights. Some older prose attributes castle to rc.7; the later correction
  explicitly says **stable for the owl checks**. [Round18 overview](r18-overview.md), “Played results”;
  [docs intake](r18-docs.md), “Later release intake”; [settings](../../docs/settings.md), “Forest and fast start”.
- **History:** `owl_skips.py` remains `de36c43c`. Earlier first-Field music/arrival/visit preset
  changed at `016d5501`, `e68f9b26`, `c8a11cde`; Kareem's13 November rc.2 music pass therefore
  does **not** qualify the later preset (**VOID** for first-Field initialization). The17 November
  rc.7 natural-owl control had speech/map/clock and closed Door: not skip-on map proof.
  [Fast-start reference](../../docs/settings.md), “Forest and fast start”;
  [minimap record](r16-minimap.md), “Staged handoff”; [time](r16-time.md), played results.
- **Coverage after the PLAYER REPORT:** Valley's fly-away and Zora-area scenes were seen, so they
  must no longer be described as wholly unplayed. Exact correspondence to `Dm_HrlField_0040`,
  `Dm_ZoraRiver_0000` and `_0005` is **UNCLEAR**; later Woods `Dm_LostWood_0000` still has no
  identified player receipt. The [owl patch](../../src/clawshot/patch/owl_skips.py), `SCENES`, lists
  nine later flows. Projection preserves non-speech/choices/state; historical coverage was
  3606 synthetic/465 dump passes, not every owl played.
  [Story](r18-story.md), “Kaepora audit and safe extension”, final verification;
  [Round18 overview](r18-overview.md), engineering evidence.
- **PLAYER REPORT, version UNSTATED:** [12 December report](#player-playthrough-evidence) describes
  opening/movie-ending fragments with dialogue omitted; Lake/Kakariko/Zora roughly normal, Valley
  visibly odd, and Field owl absent. Later-flow revision/runtime continuity is **UNCLEAR**.
  Field absence is separately **UNCLEAR**: first-talk flags may intentionally suppress that actor,
  or the absent actor may be a regression. No controlled on/off or first-talk comparison was reported.
- **KEEP**, changed from KEEP-UNTIL: real use confirms the presentation remains partial/janky.
  Retain the experimental label. A clean diagnostic cannot alone decide that visible cuts are
  acceptable; that acceptance is the maintainer's product call, not an invented played pass.
- **Unresolved report:** Threads of Time quest entry showed `MsgNotFound` after kaepora skip plus
  the Deku blue warp. Date/runtime/exact packet are **UNCLEAR**; no independently recorded repair
  was found. Do not call this a reproduced current fault or silently ignore it.
  [Event items](../event-items.md), “Open questions and known issues”, final bullet.
- **O diagnostic, 15 minutes; not label retirement:** O1 Valley fly-away plus Field's owl, pause
  map and clock from matched pre-first-talk states with skip off/on (3); O2 later Woods (3);
  O3 first Zora scene (3); O4 second Zora scene and saved reload (3); O5 prepared pre-Gohma
  blue warp, then inspect Threads of Time's quest entry (3). Compare actual trigger/actor state,
  not just whether Field's owl was visible. A reproduced absence must be classified as intended
  first-talk suppression or repaired regression before any retirement decision.
  Stage directly before each trigger; dump nine-flow inverses, initial flags and quest text first.
  Reported jank still needs explicit maintainer acceptance or a separately played presentation fix.

### U — Freestanding rupees

- **Early probes/UNCLEAR runtime:** Kareem,9 November Hookshot, exact version unrecorded:
  Kokiri blue→Heart Piece and Field blue→Hylian Shield granted. Return/reload not itemized;
  the separate thrown-pot lost reward is not a Rupee failure.
  [Answers](../playtest/answers.md), R10 pot/rupee rows;
  [pot research](r10-pots.md), played observations, lines284–312.
- **Played native bodies:** Kareem,29 November3.2.0: RUP-00 red+20/full get/revisit/reload,
  RUP-01 Heart Piece/persistence/no stacked currency, RUP-02 Hylian Shield/equip/retirement,
  RUP-05 already-owned shield small popup/no money; RUP-05 reload not reported. The apparently
  absent second blue was already collected in the baseline, not a defect.
  [Rupees](r24-rupees.md), RUP play record, lines659–697 and1272–1296.
- **Played source routes:** Kareem,29–30 November3.2.0:
  R1 **Field** pool9/9 with Silver/reload; R2/R2b Dampé race reruns and both uncertain bends,
  eventually all8 source flags; R3 six child **Kokiri** singles; R4 nine adult Kokiri ledges
  after Forest, no proof of an actual bean ride/pre-Forest access; R5 Crater noclip evaluation
  only, R5b natural Longshot gully entry/return3/3; ridge still **evaluated plus data, not played**.
  R6 adult **Fountain** Boots, Tunic worn/not isolated,14/15 fresh; R7 child River current20/20;
  R8 adult wading/no drift,7/10 fresh; R9 **Lake** letter pair2/2 with Gold, Silver only structural;
  R10 refilled-Lake islet1/1, pre-Water approach unproved; R11 Domain Hammer cover/six blues/no respawn.
  [Rupees](r24-rupees.md), “Kareem's R1–R5 observations”, subsequent R6–R11/R2b/R5b sections,
  lines809–926 and1081–1168. Private `pending.md`,29 November–1 December entries, confirms the
  withdrawn gully-PLAYED claim and later actual R5b pass; it does not turn the ridge scout into play.
- **Later route/VALID bounded correction:** Kareem,4 December3.2.0/Clawshot0.3.4: all9 Field
  pool rupees collected **without a Scale**;0.3.5 removed that route's Scale gate only.
  [Waterfall pool](r27-waterfall-pool.md), played observation/decision. Other lower-gear opinions
  remain unplayed. Current delivery changes do not erase that native route observation.
- **Played B-series old-body surfaces:** Kareem,by30 November3.2.0: B1 shallow dive/grant/reload5/5;
  B2 deep Boots4/5, Deku Shield not clearly seen; B3 current button/no drift5/5, no Continue;
  B4 race area/reset persistence but **no Continue and no5 replacement flags saved**;
  B5 letter survives bottle, five replacement flags/letter event across A/B/C, native-green controlC
  not confirmed. These are not complete untouched-reward or cross-age tests.
  [Rupees](r24-rupees.md), B-series follow-ups, lines1298–1335,1410–1489,1512–1530.
- **Played generated bodies:** BBender,1–2 December3.2.0, WP-R1 Boomerang/R2 Fairy/R3 Sun
  at rupee spots with source retirement/save-title-load; initial Fairy/Sun “all passes” did not
  demonstrate full fanfare. WP-R4–R6 Hammer/Sun/Storms gave real-map return/reload (Hammer not swung);
  WP-R7 Fairy full fanfare. Kareem separately used/reloaded Hammer at a rupee spot on2 December;
  WP-L/WP-K/WP-H earlier human floor probes do not establish every Boomerang reload/blue warp.
  [World pickups](../world-pickups.md), “Played rows” and later phase1 replays, lines482–542,605–667;
  [Round26 outcome](r26-overview.md), world-pickup evidence.
- **Played palette/touch development:** BBender,3–5 December3.2.0: WP13 all15 fixed Rupee rewards,
  all gone after reload; WP14 both external-only rewards at adult Rupee spots/reload. Those do not
  admit external rewards to ordinary seeds. WP19/20 touch/fetch/body probes: native Container wrapper
  did not fetch; WP21 generated heart did, but seven generated touch probes exposed excessive radius
  and one earlier-save disappearance. WP23 adult Hookshot-fetched Light Arrows, adult current touch
  Mirror Shield, deep-water touch external reward, child current Boomerang-fetched Ice Arrows,
  persistence. Child-current **touch** and underwater Hookshot remain unplayed.
  [World pickups](../world-pickups.md), “First phase2 run”, “Second phase2 run”, WP19–23,
  lines860–903,1264–1304,1365–1406,1492–1548.
- **Played reload/physics repairs:** BBender,8 December3.2.0: WP24 uncollected generated arrows
  disappeared after nearby reload at waterfall **and ranch**, map change restored them; WP25 native
  controls survived. W57/WP26 own parameter table repaired both arrow replays, generated shield and
  Rupee Nayru. WP28 Fairy/Time/Lullaby touch once, gone on map return, including the colliding Fairy
  resource name. WP27 native green restored when loading an earlier uncollected save; native owned
  shield popup. W60/WP29 own Catch client: rupee-distance touch, Fairy fetch, both generated hearts,
  underwater Din's Fire requires dive, all empty on return. WP30 is boss-heart button/no-fetch,
  **not Rupee or an ocarina replay**.
  [World pickups](../world-pickups.md), “Replay run WP24”, “Probe run WP25”, “fix and replay WP26”,
  WP27/28/29/30, lines1549–1779.
- **Played4.1.0:** BBender,9 December: WP29 rerun is boot/load and **Boomerang chest only**, not all
  old rows. WP31 native Bombchus first/full and repeat/small versus generated repeated-Large defect;
  Rupee full-bag Bombs retire without gain, fetched Nuts give3, stick without bag retires/gives0.
  Control button rows: red rupee+20, arrows with room/full, boss Bombs+5, Nut Capacity presentation
  only, Stick Capacity5→20. WP32/W66 fixes touch Bombchus first/full, repeat/small, full fifth
  consumed/no gain; full-Bombs control. WP33 second Bombchu button Heart Piece small, saved flag set,
  **not another Rupee source**.4.1 corrects pack-member sizes itself, unlike3.2.
  [World pickups](../world-pickups.md), “Run WP31 on Longshot4.1.0”, “W66”, “Run WP33”, lines1894–2018.
- **Played4.0.0:** Kareem,recorded10 December, PR49 Bombchu touch: spinning model/two-page get,
  +5/source retirement/gone on return. Required3.2 new-ammo check paused on harness failures,
  not a product failure or pickup pass. No target-specific Rupee3.0.0 pass was found.
  [PR49](r29-pr49.md), “Maintainer decisions — 2026-12-10”.
- **Staleness:** early probes/old bodies are **VOID** as current delivery certificates after
  `2e1f4236` shared builder, `cb4d27db` equipment expansion and `8f7e52d1` touch/button/ammo cutover.
  Later W57/W60/W66 repairs supersede their documented failed development variants. Even their
  positive replays and Kareem's4.0 Bombchu pass are **VOID** as current complete-build qualification at
  `ff053959`,10 December: final output now selects only **placed** item/contract packs. Individual
  pack correctness does not certify final-seed selection. Contributor packet-to-merged-source
  continuity without a pinned identity comparison is **UNCLEAR**, never an invented final-head pass.
  Native route-only observations remain valid where their route code/requirements were unchanged;
  they cannot prove the changed pickup body, earlier untouched-save restoration or unseen child touch.
- **Built/unplayed:** RUP-03 cross-age/independent-Hash and RUP-04 untouched Continue;
  RUP-06 full-wallet parked unbooted, RUP-09 not selected. AREA/BODY boots are automated.
  Current source scope is all109/167, not a partially admitted subset. Current Rupee contract is
  **touch/fetch**; the old river pick-up-button tip describes the old bodies, not current behavior.
  [Rupees](r24-rupees.md), staging/surface closures; [World pickups](../world-pickups.md), phase2 close.
- **Automated:** R24 382 synthetic plus6 registration; release5478 synthetic/970 dump and
  300-per-arm sweep, zero exhausted. Phase2 final rebase6563 synthetic/no dump there;
  phase3 7620 synthetic/no full dump there. Review PR49 7820 synthetic/1139 dump, five old body/lift
  assertions corrected,18 targeted native passes; current placed-only output has nine synthetic
  write-through cases. Keep each revision's result separate.
  [Rupees](r24-rupees.md), gate receipts, lines581–658,1272–1296,1494–1605;
  [World pickups](../world-pickups.md), final phase2/phase3 checks;
  [PR49](r29-pr49.md), verification/placed-only sections.
- **U packet,15 minutes:** U1 current placed-only Boomerang/Fairy/song touch cluster and use (3);
  U2 first/repeat/full Bombchu cluster, exact amounts/source retirement and no extra bag (3);
  U3 same generated cases on3.2.0, real load lines/member sizes and usable grant (3);
  U4 independent natural adult Crater ridge route with Tunic/Longshot/playable Scarecrow,
  no flight/noclip (3); U5 child **touch in the current**, adult shared-source absence and saved
  reload, no duplicate (3). Stage the required surfaces beside the checkpoints; do not substitute dry
  touch for current touch. Dump all109 sources/167 copies, current selected-contract/member-size
  matrix and untouched-source restoration first. Other item/source pairs remain accepted by analogy,
  not all hand-played; retirement would qualify mechanism classes plus the known route/surface holes.

## Packet discipline and acceptance

Each numbered row above is **three minutes**, including its stated hand actions; all packets are9–15 minutes.
All inputs must be named in a maintainer's private checklist before staging: immutable code revision,
settings, generated packet digest, exact runtime, library-baseline identity and slot, permitted fixture
edits and the expected before/after state. No personal seed/save is needed. No executable packet is
claimed here; old built-but-unplayed packets cannot be reused without revision/fixture review.

Checkpoints may remove travel, but not the mechanism being tested. Distinguish natural New Game state,
scripted writer output and deliberately adjusted test saves. An adjusted castle save cannot become
proof of natural initialization. Shader preparation/building is completed by the maintainer before
hand staging; no player should be asked to wait through an unready runtime inside a three-minute row.
If loading or a movie exceeds the cap, stop and keep the relevant label: the 117-minute retirement
total is bounded, not a promise that all ten KEEP-UNTIL labels can go. O adds an optional 15-minute
diagnostic but remains KEEP even if its state/quest checks pass.

Every played pass needs the runtime's actual mod-load proof and the visible effect, plus real saved
state where the row promises persistence. A title boot, screenshots without grant state, an unobserved
third pull, or a cancelled/incomplete row never closes it. DROP recommendations retain specific scope/
compatibility descriptions; KEEP-UNTIL recommendations are contingent on the whole named packet,
its dump prerequisites and resolution of any discovered fault. A new bug can change the recommendation.
Drop optional cross-runtime/boundary reruns for already-DROP controls first; do not delete negative
controls or persistence steps from a required packet to make the clock fit.

## Audit verification and limits

This work reads repository code/history/docs and permitted private narrative/hand-result records only.
It does not inspect game data, current player outputs, real saves or runtime source. Private notes are
cited by basename/date or record key, never linked or copied with private filesystem paths. Their latest
corrections take precedence over earlier pending/built wording; private chest experiments do not
establish the starting inventory path.

The original audit ran no pytest, Ruff, seed generation, dump/native sweep, game, launcher, driver or
gate. Its verification was a static inventory/link/packet-arithmetic/private-path check; historical
pass counts belong only to their cited revisions.

The approved wording follow-up passed focused synthetic settings/app/UI and play-note caller tests:
`pytest -n 2 -m "not dump"` across 22 selected test files returned exit 0, with one Clawshot worker,
BelowNormal priority and all three dump variables removed. No new tests were added; existing
carry-over/preset assertions now use the approved label. The windowless subprocess did not retain
pytest's individual-test summary, so no individual pass/skip count is claimed.

Scoped `ruff format --check` and `ruff check` passed for all seven touched Python files.
The real `--help` output passed wording checks. Headless Edge rendered the actual Settings surface:
all four approved labels were visible without experimental wording, while Master Sword kept its
badge. The site rendered the approved House reward/free-travel headings without badges and retained
the other experimental headings. Six screenshots were viewed: `app-bombs_without_bracelet.png`,
`app-free_time_travel.png`, `app-shuffle_100_token_reward.png`, `app-starting_full_wallet.png`,
`site-keys.png` and `site-world.png` (private evidence, not committed).

The round record passed relative-link/heading-anchor and private-path checks. No dump/native check,
real seed build, game, launcher, driver, gate or full test suite ran. The subsequent player report
was incorporated without reading seeds: progress and bounded observations are now recorded, while
per-run dates/revisions/runtime versions and exact mode/branch details remain unstated.
