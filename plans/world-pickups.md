# World pickups: any item at any location type

Record of the `world-pickups` feature (branch `feature/world-pickups`, off `main` at `6d19b05`), started 2026-12-01 by
BBender with Claude. Its spec and plan (`docs/specs/world-pickups/`, cited as W1–W16, criteria `1.1`–`8.3` and plan
tasks) stay outside the repository; the decisions are copied below. It builds on Kareem's round 25 Boomerang slice
(`plans/rounds/r25-world-pickups.md`, merged in `c5c407a`), PR #42 (ocarina and song floor actors) and the round 24
rupee port (`plans/rounds/r24-rupees.md`).

Rules for this work: no commits before BBender confirms (W16); the dump is read-only; in-game rows are played by a
maintainer and a failed or unplayed row leaves its pairing unadmitted (6.6).

## Who does this work

- BBender asked Kareem on 2026-12-01 whether BBender takes this work over. The work goes ahead on the assumption that
  he agreed. **Kareem's answer** (note "World-pickups spec: notes from Kareem's side", 2026-12-01, with section 18 of
  `plans/rounds/r25-world-pickups.md`): W7, W10 and W13 agreed. He asks that P1 starts from main after the batch
  carrying his Megaton Hammer slice merges (head `58d122ed`, played row WP-H; he passes on the commit), and for one
  pull request per phase (W30). The note speaks of "your P1" and his side holds all new world-pickups commits, but
  his record still calls implementation ownership unconfirmed: an explicit yes is still to be asked. He has not seen
  W18–W34; W31 is to be put to him. (W34 restores the W10 he agreed to, so W17 no longer needs his view.) W47 (four
  pull requests for the six phases, P6 before P5) changes his W30 and is to be put to him as well.
- The Hammer branch (`r25/world-pickups-hammer`, `58d122ed`) was not on `origin` or the fork on 2026-12-01, so the
  rebase BBender asked for the same day could not be done yet.
- Under that assumption this work replaces the "next slice" proposal in `plans/rounds/r25-world-pickups.md` section 16
  and answers its section 8 questions: 2 (W6), 3 (W5), 4 (W10, W14), 5 (W11).
- The baseline is not rerun: `main` at `6d19b05` is Kareem's gated merge.

## Decisions

| # | Decision | Proposed by |
|---|---|---|
| W1 | Feature name `world-pickups`. | BBender |
| W2 | Both layers: one generated actor per item plus one source adapter per location type, joined by a declared capability contract. Work grows as items + location types, not items x location types. | Claude, accepted by BBender |
| W3 | Item scope: everything, but only technically. Every pool item becomes technically placeable. Logic and gameplay restrictions stay as they are, unless the restriction exists only because the game could not do it. | BBender |
| W4 | Location scope: Freestanding, Rupee, BossHeart, Token, Gift and Chest. Shops and scrub sales are out of scope. | Claude, accepted by BBender |
| W5 | Progressive upgrades: game files only. A tier-picking step before the pickup's own grant is built from game files (event flow, actors, tables). No Longshot hook. If it cannot be done, progressive stays chest-only and the record holds the limit with the printed cause. | BBender |
| W6 | Keep native floor actors where they work (rupees, Piece of Heart, Heart Container, Deku and Hylian Shield). Only items without a played native floor actor get a generated one. | Claude, accepted by BBender |
| W7 | Admission is automatic in the existing shuffles. A proven pairing joins the public palette of its existing shuffle setting. No new setting and no private flag once proven. | Claude, accepted by BBender |
| W8 | Play proof per item plus per adapter. Each item is played once at one floor source; each location type once with one generated item; each special grant type (bundle, bottle, progressive) gets one extra row per location type. Other pairings are admitted by combining those proofs, and this record says which were inferred. | Claude, accepted by BBender |
| W9 | Dungeon keys, maps, compasses, stones, medallions and the Master Sword are a separate follow-up spec: their credit is bound to their source and needs its own mechanism. | BBender |
| W10 | *(Replaced by W67 on 2026-12-10.)* Every generated pickup uses the full item get (hold-up pose, Large get), consumables included. Amounts and grants stay native. | Claude, accepted by BBender |
| W11 | Pots: interface only. This work fixes what a pot adapter can rely on; no pot code, pot checks or pot logic. | Claude, accepted by BBender |
| W12 | Phases by grant difficulty (P1 table, builder and floor adapters; P2 equipment and single items, foreign items; P3 ammo and fixed capacity; P4 bottles; P5 progressive; P6 tokens). Each phase ends with played proof. All phases ship in one pull request. | Claude; one pull request by BBender |
| W13 | Songs and ocarinas move onto the shared builder, and the Fairy Ocarina is re-played on the Impa roof heart piece. If it works its Freestanding exclusion lifts; if not it stays a recorded exception. | Claude, accepted by BBender |
| W14 | The ammo container rule is policy and stays. Ammo becomes technically placeable everywhere, but the fill still avoids ammo before its container. Ammo never grants a container. | Claude, accepted by BBender |
| W15 | Another player's item and "Nothing" get a generated pickup so multiworld placements can use floor sources, tokens and gifts, not only chests. | Claude, accepted by BBender |
| W16 | In-game checks are played by a maintainer (BBender or Kareem); Claude prepares seeds and instructions. No commits before BBender confirms. | BBender (standing rule) |

### Decisions made during the work

| # | Decision | Proposed by |
|---|---|---|
| W17 | *(Replaced by W34 on 2026-12-01.)* A generated pickup keeps the **item's native get type** (registry `PouchGetType` and the pouch component's `GetType` agree, both copied from the game's own row), so Ocarina of Time stays Large and the Fairy Ocarina and the twelve songs stay Small, as the dump's rows say. This narrows 2.4 / W10 for songs and ocarinas, and 2.2 holds unchanged. Whether W10's Large override applies to items whose native get is Small, Medium or Heart (P2 spells and Double Defense, P3 consumables) is asked when that phase starts. | BBender, 2026-12-01 (the get type comes from the game files, not from a project decision) |
| W34 | **Replaces W17: songs and both ocarinas get the Large get too**, so W10 holds for every generated pickup without exception: they are major finds in a playthrough. The generated pouch component's `GetType` and the generated registry row's `PouchGetType` are both written Large (songs and the Fairy Ocarina write neither today); native rows stay unchanged, so chests and gifts are not affected. This is a listed 2.2 difference for the twelve song pickups and the Fairy Ocarina pickup (the Ocarina of Time is Large already). Their played rows were with the Small get, so each is replayed before the change reaches public seeds. Known risk: the same two-field change on the generated Fairy Ocarina (`179600d`, round 22) "changed nothing observable" in its played cases and was reverted (`plans/rounds/r22-pr42-integration.md`, "Accepted line26 diagnosis"), so the two fields may not be enough to produce the full get; the replay shows it. | BBender, 2026-12-01 |
| W18 | **Packs are chosen by settings, not placements** (replaces 2.7): a seed writes the generated packs and rows for every item its settings can place at a world source, as PR #41 option 2 does for songs and ocarinas today. Existing seeds keep their output. | BBender, 2026-12-01 |
| W19 | **P6 token donors:** one general builder makes every *generated* donor, with per-item options where an item needs its own behavior (song effects, the ocarina receipt). The game's own world actors that tokens already wrap stay where they are played (W6), so their Token output does not change. | BBender, 2026-12-01 (on Claude's reading of his proposal) |
| W20 | **P5 includes Token.** The tier-picking research and the progressive rows also cover the Gold Skulltula drop (lifts R11 when played). | Claude, accepted by BBender 2026-12-01 |
| W21 | **The Fairy Ocarina needs its own Rupee row** (R6): a pass on the Impa roof lifts Freestanding only; Rupee is admitted only after the Fairy is played at a freestanding rupee, not by inference. | BBender, 2026-12-01 |
| W22 | **The chest side of R15 is in scope:** gift-only items held off chests for lack of a played chest receipt (`gifts.held_items`, `[chest_verified]`) get chest rows in this work (plan task 20). | BBender, 2026-12-01 |
| W23 | **R20 is in scope:** an ocarina at a gift whose flow lacks an audited receipt is lifted in this work by auditing and building those receipts (plan task 21). | BBender, 2026-12-01 |
| W24 | **R21 joins P5:** chests opened by an event without a source binding are covered by the tier-picking work as well. | BBender, 2026-12-01 |
| W25 | **R22 is in scope:** the non-heart `Freestanding` world rows (loose rupees and refills that stay vanilla today) are investigated for a verified link to a remake actor and, where one is found, become shuffleable sources (plan task 22). | BBender, 2026-12-01 |
| W30 | **One pull request per phase** (replaces the "one pull request" part of W12). Each phase is complete on its own (played, admitted, documented) before the next starts; Kareem's ocarina hand-over work builds on the merged P1. Tasks 20 and 22 get their own pull requests. | Kareem (request, 2026-12-01), accepted by BBender 2026-12-01 |
| W31 | **Play proof (narrows W8, settles 6.5 against 6.6):** each generated item's own row is played at a Freestanding heart piece, the location type where the Fairy Ocarina failed while passing at BossHeart and Token. Rupee and BossHeart are then inferred from that row plus the adapter's row. A failed row for a specific pairing always overrides inference; 6.6 applies to the rows this rule requires. Not yet agreed by Kareem, whose record plays every item at every location type. | Claude, accepted by BBender 2026-12-01 |
| W32 | **The Fairy Ocarina's roof replay (6.4) changes one builder option**, since the byte-identical move (2.2) would replay the files that already failed (AGENTS.md rule 9). First the Boomerang's heap reservation (`heaps = "summed"` instead of `"body"`); if that fails, the animation (native instead of code-built). The Large get was tried and reverted (`179600d`) and is not retried. The replay is a test seed; an option that passes becomes a listed 2.2 difference. Heaps are a lead, not a diagnosis: the Ocarina of Time uses the arrow's heaps and works. | Claude, accepted by BBender 2026-12-01 |
| W33 | **Ocarinas at gifts (W23, plan task 21) move out of this work**, to after Kareem's hand-over change (Saria's lesson, Zelda's throw) is merged; both touch the ocarina gift flows. R20 stays a remaining limit here; the 21.1 research below is kept for that later work. | Claude, accepted by BBender 2026-12-01 |
| W47 | **Proposal for Kareem: four pull requests for the six phases, in a new order** (changes the grouping of W30, which was his request, so it holds only if he agrees; until then W30 stands). (1) P2 as it is. (2) P3 and P4 together: each adds one grant type to the builder and plays the same kind of rows at Freestanding, Rupee and BossHeart, so one run list covers both. (3) P6 with the pot interface (plan task 18), moved before P5: both make adapters read the table, with byte identity as the main proof, and P5's tier picking at tokens is then built once on the unified Token adapter. (4) P5 alone: it rewrites the shared get flows and has the largest play list. Tasks 20 and 22 keep their own pull requests, and the close (task 19) runs last. Phase names and task numbers stay. No played row is saved: each pairing is still admitted only by its own row (6.6). That P6 does not depend on P5 is read from the plan, not checked in the code. | Claude, accepted by BBender 2026-12-03; not yet put to Kareem |
| W48 | **The location type decides how a floor pickup is collected; the item decides only its model, effects, get pose and grant.** What each location type's behaviour is stays open until phase 3: first the game's own behaviour is looked into for every kind of check (plan task 23), then it is decided. BBender leans to keeping the game's own behaviour at each location type. An earlier "touch everywhere" (Kareem, 2026-12-04) rested on Claude's wrong statement that the game's heart pieces are collected by touch, and is withdrawn. Nothing in phase 2 changes. Evidence: "Who decides how a floor pickup is collected" below. | BBender (idea and the approach), Claude (wording); Kareem agreed to the principle and to this approach, 2026-12-04 (the second passed on by BBender) |

## Disagreements between the code and the spec

Found by Claude reading the code and plans at `6d19b05` (plan task 1.4), raised with BBender before coding.

1. **Rupee "generated items explicitly refused" (spec Current state).** The Rupee writer and palette accept the
   generated `Obj_Clawshot_Ocarina_Time` and all 12 `Obj_Clawshot_Melody_*` (`rupees.py:3-7,40`; r24-rupees.md:1242-1245,
   1477-1486; `test_generated_time_and_songs_reuse_the_floor_lift_without_changing_source_identity`). Refused are
   only Fairy, Boomerang (not in `drops.PICKUPS`) and raw majors. The 9 / 21 counts are right (5 native + 3 more
   colours + Time = 9; + 12 songs = 21).
2. **2.4 (every generated pickup Large in both fields) vs 2.2 (songs/ocarinas byte-identical) and r25.** Song pickups
   keep the song row's GetType Small and no pouch GetType (`songs.py:482-487`, `pickup_pack` has no `pouch_fields`);
   the Fairy pickup keeps native Small (`ocarina_pickup.py:137-146`; `token_rewards.toml:254`). The generated-Fairy
   Large normalization `179600d` was played, failed and **reverted** (r25 §2 "Round22 lesson", lines 86-96: "No global
   Large rewrite"; ocarina plan line 459). Applying W10/2.4 to songs and Fairy contradicts 2.2 and re-tries the
   reverted change; this needs a maintainer call before task 6, and likely affects 6.4's Fairy replay.
3. **2.7 (write only the packs for items actually placed) vs the settings-selected rule.** Songs and ocarinas are
   built by settings, not placements (PR #41 option 2, maintainers; I12/I14 in `plans/ocarina-song-drops-everywhere.md`
   approved by BBender 2026-11-25; `patch/__init__.py:228-247`; r25 §4 "Keep settings-selected construction
   (PR41 option2)"). `world_pickups.build` builds Boomerang whenever the private flag is on, placed or not.
   Moving songs/ocarinas onto the builder (W13) under 2.7 would change existing seeds' output (also 5.5). Product call.
4. **Gift "what blocks the rest" lists only progressive.** Other existing Gift blocks: Nothing / another player's
   item are chest-only (`patch/__init__.py:466-468`); Deku Stick/Nut Capacity held to Chest/Scrub/Token
   (`patch/scrubs.py:329-336`); Gold Skulltula Token held to Chest/Token (`generate/tokens.py:43`); an ocarina at a
   gift needs an audited receipt (`patch/__init__.py:408-414`). See wp-restrictions.md.
5. **Chest "none (reference)".** Chests have restrictions: event-opening chests without a source binding exclude
   progressive copies and off-area dungeon items (`patch/plan.py:185-219`; `tests/test_key_model.py::test_progressive_copies_need_a_played_opening_in_every_physical_copy`);
   gift-vanilla items without a chest receipt are held off chests (`gifts.held_items` `:1473-1486`, `data/settings.toml:65-123`).
6. **P6 / 3.4 (token donors from the shared builder) vs W6 (keep played native actors).** 38 native token donors
   (`Item_Boomerang`, `Item_Hammer`, `Item_HeavyBoot`, `Item_DinFire`, ... ; `token_rewards.toml`) are played or
   structurally admitted as native drops; r25 §8 Q2 recommends "common donor/display with the protected token
   wrapper", not replacement. The spec does not say whether P6 replaces those native donors (byte change for every
   Token seed) or only adds generated donors for items tokens do not admit. Also `generated_donors` today reads only
   song/ocarina deliveries (`patch/__init__.py:254`).
7. **Rupee palette is coupled to `token_rewards.toml`.** `rupees.ITEMS` takes the rupee colours from
   `generate.tokens.REWARDS` (`rupees.py:31,43`); 3.4 ("token_rewards.toml no longer admits items") must keep those
   rows or move them, or the Rupee 9/21 ceiling changes. Not a contradiction, but plan A4.1 does not mention it.
8. **BossHeart writer has no per-kind ocarina check.** Freestanding checks `KINDS` (`freestanding.py:69-73`), Rupee
   subtracts Fairy (`rupees.py:40`), BossHeart relies on `drops.PICKUPS` (`drops.py:90`). Consistent with today's
   admissions (both ocarinas at BossHeart), but it is a second hand-kept palette shape the 1.2 test must cover.
9. **Progressive at Token (P5 scope).** P5 / 4.1 / 4.3 name "floor sources and gifts"; Token also refuses progressive
   (`generate/tokens.py:87-88`), and spec 3.5/6.3 list Freestanding, Rupee, BossHeart, Gift only. Whether P5 or P6 lifts
   Token's progressive hold is unstated.
10. **Boomerang evidence limits.** r25 §15: leave-and-return and heart-piece count were **not reported** for WP-L/WP-K,
    and both packets were built on `a16763a`, not current main. Plan 8.2 already re-checks these; spec 6.1's pass list
    includes them, so the two rows alone do not meet 6.1. Consistent with the plan, noted for 9.1 admission.
11. **Fairy at Rupee.** 6.4 plays Fairy only at a Freestanding heart; Fairy is also held at Rupee (`KINDS`,
    `rupees.py:40`; r24-rupees.md:1193 "Fairy stays excluded"). The spec does not say whether a 6.4 pass lifts Rupee.

No other contradictions found: BossHeart palette (native 5 + both ocarinas + songs anywhere), Freestanding palette,
ocarina per kind, `world.toml:162` `destinations = ["Chest"]`, `PRIVATE_WORLD_PICKUPS` at `patch/__init__.py:92`,
the receipt at `ocarina_pickup.py:308-328` and merge `c5c407a` all match the spec and plan.

## Existing restrictions on the in-scope location types

Read at `6d19b05` by Claude (plan task 2). Paths relative to `src/clawshot/`. **Technical** = the sole reason is that the game could not deliver the item there; **Policy** = a logic, settings or fill choice, unchanged by this work. `(?)` marks a row whose marking BBender confirms before any palette is widened (A2.2).

### Technical

| id | where | type(s) | restricts | reason (quoted) | class | lifted by |
|---|---|---|---|---|---|---|
| R1 | `patch/drops.py:29-48,68-79` (`NATIVE_ITEMS`, `OCARINA_PICKUPS`, `PICKUPS`, `floor_items`); fill via `drops.seed_setup:150-154` | BossHeart (and the shared ceiling of Freestanding, Rupee) | every item except the native five, the kind-admitted ocarinas and songs | "accept the explicit native palette ... plus the ocarinas' and songs' world actors ..., never inventory-only Item_* actors or the bare known-crashing Obj_Arrow_Fire" (`drops.py:3-5`) | Technical | P1 Boomerang, Hammer; P2 fixed equipment/singles, foreign/Nothing; P3 ammo/capacity; P4 bottles; P5 progressive; keys/maps/compasses/stones/medallions/Master Sword: out of scope (W9); `Buy ...`: out of scope (shops) |
| R2 | `patch/drops.py:90-91` (`changes`) | BossHeart | raw writer refuses any actor not in `drops.PICKUPS` | "not a supported boss-heart pickup" | Technical | as R1 (writer side) |
| R3 | `patch/freestanding.py:58-76` (`accepted = PICKUPS`, `:64`); `seed_setup:134` | Freestanding | same palette as R1 for `kind="Freestanding"` | module doc `:1-2` "D27's native pickup palette, plus the ocarinas' and songs' world actors" | Technical | as R1 |
| R4 | `patch/freestanding.py:64,135-136`; `patch/__init__.py:109,124-125,243-247` | Freestanding (Rupee, BossHeart: no path at all) | Boomerang only with `make_seed(..., private_world_pickups=True)` | "unplayed Boomerang requires explicit private opt-in" (`:61`); r25 §6 "No BossHeart/Token admission changes" | Technical | P1 (task 9.1; flag removed per 5.4) |
| R5 | `patch/ocarina_pickup.py:51-53` (`KINDS`); enforced `freestanding.py:69-73`, `drops.py:70-74` | Freestanding | Fairy Ocarina | "Kareem, d'2026-11-27: Fairy Token PASS; BossHeart keeps Gohma PASS. Empty child roof holds Freestanding." | Technical | P1 (W13, criterion 6.4) |
| R6 | `ocarina_pickup.py:53` (`KINDS`); `patch/rupees.py:40` (`- PICKUPS[FAIRY]`) | Rupee | Fairy Ocarina | `rupees.py:7` "Fairy Ocarina and raw major-item actors never enter this writer's palette"; r24-rupees.md:1193 "Fairy stays excluded" | Technical | P1 (?) spec 6.4 plays Freestanding only; unstated whether a pass also lifts Rupee |
| R7 | `patch/rupees.py:40,43,256-260` (ceiling), `:195-196` (writer) | Rupee | everything beyond the 9 (21 with songs anywhere) items, incl. Boomerang (not in `drops.PICKUPS`, r25 §5/§11) | "Full native floor palette, generated Time and songs; Fairy and raw major items are excluded" (`:41-42`) | Technical | as R1 |
| R8 | `patch/world_pickups.py:60-65,112-127,146-157,208-209` | Freestanding (only consumer today); every future floor/token use of the builder | items without a `PICKUPS` entry; bundles; pouch granting another actor; native GetType or registry PouchGetType not Large; animation set not the arrow body's `AS/Item_Common` | "An item whose native get is not Large, a bundle, or a pouch granting another actor is refused" (`:26`) | Technical | P1 (single Large items); P2 (non-Large gets: spells/Double Defense are `Heart`, other AS sets e.g. boots/bow, A10.2); P3 (bundles, A12.2); P4 (bottles) |
| R9 | `patch/songs.py:607-628` (`songs_can_move`, `pickups_possible`); `patch/ocarina_pickup.py:190-199` (`pickups_for`); refusals `patch/__init__.py:233-242` | Freestanding, Rupee, BossHeart, Token | songs/ocarinas as world pickups need a Gift kind shuffled (and songs `= anywhere`) | "Keep PR #41's settings-selected rule: a Gift kind plus an admitted destination" (`ocarina_pickup.py:193-194`) | Technical (?) | P1 (W13) (?) a build-selection coupling, not a delivery limit; in practice songs/ocarinas only enter the pool with Gift shuffled |
| R10 | `data/token_rewards.toml` (`[families]`, `[rewards]`); `generate/tokens.py:45-99,172-180`; writer `patch/tokens.py:829-832,999-1000` | Token | every item without a `[rewards]` entry (e.g. Arrows (30), Bombs (10/20), Bombchus (10/20), Deku Seeds, fixed Bomb Bag/Quiver/Bullet Bag tiers, Recovery Heart, Blue Potion, trade items, masks, Gerudo card, Nothing/foreign) | "a family not listed here is not admitted" (toml `:4-6`); "the only items a Token check may give" (`tokens.py:100`) | Technical | P6 together with each item's phase (P2–P4); W9 items out of scope; trade items/masks/card: see note N1 |
| R11 | `generate/tokens.py:87-88` (`_load`) | Token | progressive copies and fixed tiers | "progressive copies and tiers go only to chests" | Technical | P5 (?) P5 names floor sources and gifts only; Token not listed in 3.5/4.1/6.3 |
| R12 | `generate/tokens.py:43-44,183-194` (`TOKEN_DESTINATIONS`) | Gift, Freestanding, Rupee, BossHeart | Gold Skulltula Token item (only Chest, Token) | "no exact-one native grant is proven for gifts, scrubs, shops or floors" | Technical | (?) no phase names the token item; P2 (single item) is the closest fit |
| R13 | `data/world/world.toml:146-162` (`destinations = ["Chest"]`); `generate/progressive.py:76-92`; `generate/fill.py:441-443` | Gift, Freestanding, Rupee, BossHeart, Token | the eight progressive copies | "Copies go only to `destinations`: a chest event reads the owned tiers before the get window, gifts, shops, scrubs and floor pick-ups cannot" (`world.toml:146-147`) | Technical | P5 (per type after its play, criterion 4.3); Token (?) see R11 |
| R14 | `generate/progressive.py:114-143` (`normalize_pool`) | Chest (filler source) | missing copies replace ordinary filler only in `destinations` kinds | "Each copy still missing replaces one ordinary filler item of a shuffled destination check (a chest)" (`:101-102`) | Technical (?) | P5 (?) follows R13 automatically; widening `destinations` also changes which filler is replaced (pool/byte change), not only where copies go |
| R15 | `patch/gifts.py:1473-1486` (`held_items`); `data/settings.toml:65-123` (`chest_verified`) | Chest, Freestanding, Rupee, BossHeart (Token unless in `REWARDS`) | gift-vanilla items whose actor is no vanilla chest's and has no `chest_verified` receipt (held to gift types); receipts with `destinations = ["Chest"]` (Din's, Nayru's, Farore's, Light Arrows, Agony, Double Defense, Biggoron, Bottle, Rupees (200)) add only Chest | "Non-song gifts still need a vanilla chest actor or a sourced `chest_verified` catalog entry for chests" (`:1463`) | Technical | floors: P2 / P3 / P4 by item; Chest side (?) no phase lifts an unplayed chest receipt; the exact item list is dump-dependent (chest actors) |
| R16 | `patch/gifts.py:1243-1296,1321-1325` (`movable_checks`, `seed_checks`, `restrict_spec`) | Gift (source level) | gift checks without a `swap`/`rewrite` rule or whose steps' actor differs stay vanilla (no item can go there) | "gift shuffle: not changeable yet (gift_rules.toml, plans/03-game-data.md section 19)" | Technical (?) | (?) source qualification, not an item pairing; no phase |
| R17 | `patch/gifts.py:1326-1335`; `data/settings.toml:128-130` (`[hand_over] excluded_items = []`) | Gift (show-item hand-overs), scrub sales | nothing today (list empty); the mechanism still applies any listed item | "both ocarinas PASS only with PR40 packs and ActorInfo" (`settings.toml:130`) | Technical | already lifted (empty); the mechanism must stay table-derived (1.2) |
| R18 | `patch/scrubs.py:329-336` | Gift, Freestanding, Rupee, BossHeart | Deku Stick Capacity, Deku Nut Capacity (held to Chest if verified, Scrub, Token) | "Played Medium actors may also use chests, through the actor-specific chest verification catalog" (`:323-325`) | Technical | P3 |
| R19 | `patch/__init__.py:461-468` (`custom_step`) | Gift, Freestanding, Rupee, BossHeart, Token | "Nothing" and "Archipelago Item" | "Nothing and other players' items go only to chests so far" | Technical | P2 (W15, criteria 2.8, A11.1) |
| R20 | `patch/__init__.py:408-414` | Gift | an ocarina at a gift whose steps lack an audited receipt | "ocarina gifts lack an audited receipt; native-pack hand-overs are unsafe" | Technical (?) | (?) no phase; gift receipts are not part of P1's floor work |
| R21 | `patch/plan.py:185-219` (`restrict_event_openings`) | Chest (event-opening chests without a source binding) | progressive copies; dungeon items outside their target area; Fortress keys | "Exclude source-bound rewards before fill unless every physical copy supports their opening" | Technical (?) | dungeon items/keys: out of scope (W9); progressive copies (?) no phase (P5 covers floors and gifts) |
| R22 | `patch/freestanding.py:30-51` (`restrict_spec`) | Freestanding (source level) | non-heart `Freestanding` rows (rupees/refills) stay vanilla | "freestanding shuffle: no verified physical remake pickup link (section 36)" | Technical (?) | (?) source qualification, not an item pairing; no phase (Rupee kind covers placed rupees) |

### Policy (unchanged by this feature; pinned by existing tests)

| id | where | type(s) | restricts | reason | class | tests that pin it |
|---|---|---|---|---|---|---|
| R23 | `patch/drops.py:151-154`, `patch/freestanding.py:137-140`, `patch/rupees.py:254-260` | BossHeart, Freestanding, Rupee | a given `location_type_items` palette narrows the ceiling | "intersecting a palette already given" (`drops.py:136-137`); "explicit palettes still intersect this ceiling" (`freestanding.py:120`) | Policy (user `location_type_items`) | `test_freestanding.py::test_boss_heart_and_floor_destination_policies_intersect`; `test_floor_ocarinas_songs.py::test_a_replayed_palette_without_the_new_items_stays_native`; `test_rupees.py::test_a_given_palette_only_narrows_the_native_rupee_palette`; `test_private_world_pickups.py::test_private_opt_in_does_not_bypass_explicit_palette_or_fairy_hold` |
| R24 | `generate/tokens.py:172-177,183-186` | Token | explicit palette or hold naming non-`REWARDS` items refused; may only narrow | "Explicit settings may narrow these, never widen them" (`:12-13`) | Policy (user `location_type_items`) | `test_generate_tokens.py::test_explicit_settings_cannot_widen_what_a_skulltula_may_give`, `::test_effective_settings_replay_to_the_same_constraints_and_seed` |
| R25 | `patch/gifts.py:1417-1425,1470-1472`; `generate/fill.py:450` (`exclusive_location_types`) | all in-scope types | with `songs = song`: songs only at Song checks, Song checks only songs | "Songs-on-songs by default; anywhere releases the whole song family" (`:1460`) | Policy (`songs = song`) | `test_ocarina_song_limits.py::test_with_songs_on_song_lessons_no_song_reaches_another_kind`, `::test_with_songs_anywhere_the_kind_matrix_holds_for_songs_and_ocarinas`; `test_settings_songs.py::test_song_mode_respects_observed_chest_allowlist_in_actual_fills` |
| R26 | `generate/tokens.py:165-169,178-179` | Token | songs only with `songs = anywhere` | "Songs leave the song lessons only with songs = anywhere (spec 1.3, 1.5)" | Policy (`songs = song`) | `test_generate_tokens.py::test_with_songs_on_song_locations_a_song_never_takes_a_skulltula`, `::test_the_token_palette_takes_the_fairy_ocarina_and_songs_only_anywhere` |
| R27 | `patch/drops.py:75-78` (`floor_items`) | BossHeart, Freestanding, Rupee | songs only with `songs = anywhere` | ocarina plan line 21 "Songs reach the new kinds only with `songs = anywhere`" | Policy (`songs = song`) | `test_floor_ocarinas_songs.py::test_the_floor_palette_takes_admitted_ocarinas_and_songs_only_anywhere`; `test_rupees.py::test_full_palette_has_time_and_only_anywhere_songs_never_fairy_or_raw_major_items` |
| R28 | `generate/start.py:49-58` | Gift (Song) | with starting songs and `songs = song`: Song checks take songs or junk | "Missing songs leave junk, never extra copies of other songs" | Policy (`songs = song`) | `test_starting_inventory.py::test_starting_song_leaves_pool_and_its_vacated_song_slot_accepts_junk` |
| R29 | `generate/fill.py:65-79,844-869` (`_container_forbidden`), `:872-908` | all (bombs/Bombchus); Token (other ammo) | ammo where its container is not guaranteed | "Refills never become containers in the counterfactual (D25; Claude, 2026-11-14)" | Policy (W14) | `test_generate.py::test_ammo_seed_requires_bag_even_with_every_other_item`, `::test_bag_requirement_excludes_aliases_and_all_other_ammo_packs`; `test_generate_tokens.py::test_skulltula_ammo_requires_its_container_even_with_an_unrelated_bypass`, `::test_skulltula_palette_refuses_ammo_when_every_source_can_bypass_its_container`, `::test_existing_empty_nut_bag_allows_a_refill_without_a_capacity_upgrade`; `test_from_placements.py::test_a_supplied_bomb_pack_needs_a_guaranteed_bag_even_when_the_bag_is_remote`, `::test_supplied_skulltula_ammo_needs_its_container_here_or_in_another_world`; `test_gifts_fill.py::test_type_held_ammo_still_requires_an_independent_bag` |
| R30 | `generate/fill.py:911-952` (`tier_forbidden`), `:421` | all | a higher fixed tier where it is reachable without a lower one | "a higher fixed tier goes only where every lower tier the seed holds is mandatory" (`:963`) | Policy (logic) | `test_world_tiers.py::test_a_higher_tier_screen_forbids_every_spot_reachable_without_a_lower_tier`, `::test_the_fill_puts_each_higher_tier_behind_every_lower_tier`, `::test_every_copy_of_the_lower_tier_is_withheld` |
| R31 | `generate/fill.py:439-440` | Missable | progression items | (OoT Randomizer rule) | Policy (`Missable`) | `test_ocarina_song_limits.py::test_missable_checks_still_refuse_ocarinas_and_songs`; `test_gifts.py::test_chestless_actors_and_songs_respect_destination_and_missable_policies` |
| R32 | `generate/rewards.py:68-78`; `generate/fill.py:432-436` | all (both directions) | stones/medallions only at DungeonReward slots; slots take only them | "Reward-only means both directions" (`fill.py:433`) | Policy (`dungeon_rewards`) | `test_dungeon_rewards.py::test_rewards_are_exclusively_reward_slots`; `test_ocarina_song_limits.py::test_dungeon_rewards_stay_pinned_to_their_checks` |
| R33 | `generate/key_families.py:83-88,183-216` (`PALETTES`) | KeyPickup, HideoutKeyPickup (not in-scope types) | own native key or Rupees (20) only | "No major, progressive copy or other key goes to a key source before an in-game proof" (`:27-28`) | Policy (key palettes, per spec 1.3) (?) code reason is delivery proof (technical), but the types are outside this feature | `test_key_families.py::test_native_source_palettes_and_remote_key_destinations_cannot_be_widened`, `::test_internal_key_source_types_cannot_be_used_to_bypass_settings` |
| R34 | `generate/swords.py:117-152` (`pedestal_items`) | SwordPedestal (not in-scope) | plain single `Item` grants only | "the plain single grants its standard GetPouchContentByActorName route can give" (`:25`) | Policy (pedestal palette, per spec 1.3) | `test_master_sword_logic.py::test_on_master_sword_goes_only_to_chests_and_the_pedestal_takes_only_plain_grants`, `::test_explicit_settings_may_narrow_the_holds_and_agreeing_logic_is_kept`; `test_settings_songs.py::test_played_chest_lifts_refuse_unplayed_scrub_and_pedestal_destinations` |
| R35 | `generate/prepare.py:112-129` (`_exclude_locations`) | all | progression at player-excluded locations | "Compile player exclusions into the same immutable destination constraints every placer reads" | Policy (user exclusions) | `test_excluded_locations.py::test_excluded_checks_never_take_progression_and_stock_and_goal_survive`, `::test_external_assignment_cannot_bypass_exclusion_or_existing_delivery_rules` |
| R36 | `generate/fill.py:419`; `patch/rupees.py:267`; `world/load.py:486-490` | all (Rupee re-checks in its step) | items in a location's world `excluded_items` (no world data uses it today; r24 removed the 80 surface holds) | "excluded_items forbids unsafe delivery combinations during fill" (`world/model.py:52`) | Policy (world/user exclusions) | `test_rupees.py::test_river_sources_admit_the_full_palette_unless_an_explicit_world_exclusion_narrows_it`; `test_generate.py::test_normal_filler_respects_location_item_exclusions_without_shop_shuffle` |
| R37 | `world/load.py:491-497`; `data/world/remake/gifts.toml:100`; `generate/tokens.py:107-129` | Gift (Kak 100 Gold Skulltula Reward) | progression unless `shuffle_100_token_reward` | "reachability must not implicitly opt into progression" (gifts.toml:100) | Policy | `test_house100.py::test_every_production_progression_item_is_refused_at_house100`, `::test_external_assignments_cannot_opt_house100_into_progression`, `::test_opt_in_retains_explicit_exclusions_and_other_junk_checks` |
| R38 | `generate/tokens.py:165-171` | Token | a `REWARDS` entry that is a dungeon item or not type Item/Token/Song is refused | "which keeps its own holds" | Policy (?) a data guard; it would block adding W9 or non-Item types to a token table | none by name (`test_generate_tokens.py` uses it via `UNADMITTED`/`CARD` examples) |

### Out of scope

| id | where | type(s) | restricts | reason | lifted by |
|---|---|---|---|---|---|
| R39 | `generate/fill.py:60-64,437-438`; `generate/prepare.py:132-148`; `generate/tokens.py:89-90` | every non-Shop type | `Buy ...` goods | "a purchase's grant ... has no proven equivalent at a chest, gift, scrub, floor pickup or Skulltula" | out of scope (shops) (?) the reason is technical, but these items exist only with Shop shuffle and the spec excludes new pool entries |
| R40 | `generate/fill.py:37-49,452-462` (`CHEST_HELD_DUNGEON_TYPES`, `HIDEOUT_KEY_DESTINATIONS`, released dungeon items) | all non-chest types | small/boss keys, maps, compasses, Fortress keys | "Another kind grants the generic item with no DungeonInfo.<target> write, unplayed" (`:43-44`) | out of scope (W9) |
| R41 | `generate/swords.py:50,153-164` | all but Chest | Master Sword | "no gift, shop, scrub, floor or Skulltula grant of a Weapon_* actor is proven" (`:24`) | out of scope (W9) |

### Notes

- N1: trade items, masks and the Gerudo card are excluded from Token as "keep their existing holds"
  (`token_rewards.toml:15`) and from floors by R1. Whether that is Technical (no grant proof) or Policy (trade/timer
  contracts, r25 §3 last row "Not made shuffleable merely because a renderer can be built") is for BBender; most are
  not shuffled pool items today, and the spec adds no pool entries.
- N2: `hand_over` (R17) is empty, so it restricts nothing now; listed because A2.1 names it.
- N3: R4, R5, R6, R7, R8 and R13 are the rows criterion 1.2's "no second hand-kept palette" test must replace.

### Counts

Technical 22 (R1–R22), Policy 16 (R23–R38), out of scope 3 (R39–R41). Marked uncertain `(?)`: 13
(R6, R9, R11, R12, R14, R15, R16, R20, R21, R22, R33, R38, R39).

### Markings confirmed by BBender (A2.3, 2026-12-01, row by row)

| Row | Confirmed marking |
|---|---|
| R6 | Technical; lifted only by its own played Rupee row (W21). |
| R9 | Policy (PR #41 settings rule), unchanged. |
| R11, R13 | Technical, P5, Token included (W20). |
| R12 | Technical, P2 (a generated pickup and one played row). |
| R14 | Technical; follows R13 when a type joins `destinations` in P5. |
| R15 | Technical; floors lifted per phase (P2–P4), chest side lifted too (W22). |
| R16 | Technical; not lifted here, a remaining limit. |
| R20 | Technical; lifted in this work (W23). |
| R21 | Technical; part of P5 (W24). |
| R22 | Technical; investigated in this work (W25). |
| R33 | Policy, unchanged (key spots are outside W4; keys are the W9 follow-up). |
| R38 | Policy. It was added by Kareem in `c5ed4e5` (round 15) so that a token reward entry cannot let Skulltulas hold items kept elsewhere by their own rules (`dungeon_rewards`, key families, `songs = song`). Songs were let through in `c1683a2` after their Skulltula rows. The table keeps the same guard. |
| R39 | Out of scope (shops, W4). |
| N1 | Trade items, masks and the Gerudo card: Policy, not widened. |

All other rows keep the marking in the tables above.

## Compatibility table

Plan task 4 (Claude, 2026-12-01): `src/clawshot/data/world_pickups.toml`, read by `src/clawshot/patch/pickup_table.py`,
tested by `tests/test_pickup_table.py`. Not yet read by any writer (task 5). Choices made, all proposed by Claude:

- **Grant types** from each actor's PouchActorInfo shape as `data/token_rewards.toml` cites it (a native `BundleActor`
  count above one is a bundle): Rupee (1) `single` (no BundleActor); Rupees (5), (20), (50) `bundle` (green x5, x20,
  x50); Heart Container and Piece of Heart `single`; Deku and Hylian Shield `equipment`; both ocarinas, the twelve
  songs and the Boomerang `single`. Hence Freestanding, Rupee and BossHeart each `provides = [single, equipment,
  bundle]` (Rupees (20) is admitted at all three as a native actor; a generated bundle stays a builder limit, R8).
- **Evidence**: native five at BossHeart from D27 and the King Dodongo Hylian Shield row (r18-equipment); at
  Freestanding from r8-freestanding and the Ranch Hylian Shield row; at Rupee from r24 RUP00/01/02 and the letter
  arms A/B/C plus the r24 family authorization; the other three colours at Rupee only, as the sources' own colour
  inferred from RUP00 (their citations now live in this table, answering disagreement 7); ocarinas and songs from
  `plans/ocarina-song-drops-everywhere.md` rows F1, F1B-1, F3, F4, G1, TG1, TG2 and the 2026-11-27 kind cutover,
  unplayed pairings written "inferred from" (W8); songs at Rupee inferred from arm C (Time) and the song floor rows.
- **Boomerang** is a `trial` entry at Freestanding (WP-L/WP-K), in no public palette until task 9.1. `trial` is a
  table of location type -> evidence, like `admitted`, so its evidence is validated too.
- **Glow user**: a song's is `Clawshot_Song_<Song>` (`songs.user_name`), every other generated pickup's is its name
  without `Obj_`; the brief's single rule would have renamed the songs' ELink users (2.2).
- **Order**: palettes keep file order, which equals today's BossHeart and Freestanding order. The Rupee ceiling keeps
  today's order through `rupees.ITEMS` (the source colours first, by name, as `generate.tokens.REWARDS` sorted them),
  pinned by `test_the_rupee_ceiling_keeps_todays_order`. `Settings` sorts every `location_type_items` tuple
  (`generate/fill.py:207`), so the order does not reach the settings string either way.
- **Task 5** (Claude): `drops`, `freestanding`, `rupees` and `ocarina_pickup` (`PICKUPS`, the floor part of `KINDS`)
  derive from the table; the writers refuse with their old message plus the 1.4 reason. Not derived yet:
  `songs.PICKUP_KINDS` (it cannot import the table, which imports `songs`; a test pins it to the table) and
  `world_pickups.PICKUPS` / `LOGICAL_ITEMS` (the Boomerang builder's input, replaced by the shared builder in task 6;
  no writer or palette reads them now).

## Output oracle (byte identity)

A matrix of 27 seed cases (each in-scope shuffle with Chest, songs anywhere and song; all six together; the floor
kinds with Gift; the private Boomerang; nothing shuffled; repeats on other seeds) is built in full by a script outside
the repository (`ootr/work/wp-output-oracle/build_outputs.py`) and compared file by file (sha256). `main` `6d19b05`
built twice compares identical, so the oracle itself is deterministic.

| Compared | Result |
|---|---|
| `main` `6d19b05` vs plan task 5 (palettes and writers from the table, uncommitted tree, 2026-12-01) | all 27 cases identical (A5.1) |
| `main` `6d19b05` vs plan task 6 before W34 (songs, both ocarinas and the private Boomerang built by `pickup_builder`; `world_pickups.py` deleted, `ocarina_pickup.py` reduced to names, kinds, the settings rule and the receipt; label `wp-task6`, 2026-12-01) | all 27 cases identical (2.2: no difference to list for the move itself) |
| `main` `6d19b05` vs plan task 6 with the Large get (W34; label `wp-task6-w34`, 2026-12-01) | 16 cases identical, 11 different, only in the files listed below |

Listed differences (2.2), all from W34 and only in seeds whose settings build these pickups: the twelve
`Obj_Clawshot_Melody_*` packs (their own pouch member now writes `GetType` Large; 7 cases, `songs = anywhere` with a
floor or Token kind), `Obj_Clawshot_Ocarina_Fairy.pack.zs` (the same; 10 cases), `RSDB/PouchActorInfo` (the generated
rows' `PouchGetType` Large; 11 cases), the resource size table (the changed files' sizes; 11 cases), and the Skulltula
drop packs composed from those donors (`Obj_GoldSkulltulaDrop_Obj_Clawshot_Melody_*`, 5 files, and
`..._Ocarina_Fairy`, 4). `Obj_Clawshot_Ocarina_Time`, the private Boomerang and every seed without Gift (16 cases)
are unchanged. So the Large get also reaches songs and the Fairy Ocarina dropped by Skulltulas; those rows are
replayed with the floor ones.

The first W34 build refused three cases (seeds 6001-6003, a song at a Gold Skulltula): `patch/tokens.py` classified
the generated song donor's row as no family, since its `song` family required `PouchGetType` Small
(`native grant family None, not the declared 'song'`, with the row printed). The family now accepts Small or Large,
as the `ocarina` family does (Claude, 2026-12-01; a change in the token module, to be named in the pull request).

## Fill failure baseline

Measured by Claude on 2026-12-01 (plan task 3) on unchanged `main` `6d19b05`, dump 1.1.1: seeds 1–200, settings
`{"shuffle": ["Chest", "Gift", "Token", "BossHeart", "Freestanding", "Rupee"], "songs": "anywhere"}`, everything else
default. Each seed runs what the app's seed job runs before writing (`schema.validate`, `gifts.seed_setup`,
`patch.make_seed`: the fill with its retries, the beatability search and patch planning). The script stays outside the
repository (`ootr/work/wp-fill-baseline/fill_baseline.py`), with one JSON result per run:

```sh
uv run --project <worktree> python fill_baseline.py --repo <worktree> --label <commit> --start 1 --end 200 \
    --jobs 14 --romfs <romfs> --out <label>.json
```

| Head | Seeds | Failures | Rate |
|---|---|---|---|
| `main` `6d19b05` (before P1) | 1–200 | 0 | 0.0 % |

With 0 failures in 200, criterion 5.2 holds for a phase only if its batch of the same seeds also has 0 failures.

## Progressive tiers outside chests: research (plan task 14)

Research by Claude (Fable), 2026-12-01, from the dump 1.1.1 only; no game run. The full report with every printed
node and value, and the scripts that print them, stay outside the repository
(`ootr/work/wp-progressive-research/REPORT.md`, `out/`). Every mechanism here is on paper until its rows are played.

- **Chests today** (`patch/progressive.py`): the chest's opening calls `GetPouchContent` with the item as a literal
  `ActorName`; a chain of `IsGet.<tier>` switches before that call picks the tier (Magic by `PlayerStatus.MPMax`,
  `first` chains by a last switch on tier 0). The rising model stays the base item.
- **World pickups** (Freestanding, Rupee, BossHeart, and the token drop, which runs the same flows): the get event is
  chosen by the engine, not the pickup (`Dm_SY_Get` is named only in `ResidentEventList` and three RSDB tables; pickup
  bodies have no `GetEventName`). The grant is `PouchContentGuestPerformer.EventTriggerAddOwnToPouch`, which takes no
  parameter and occurs only in `Dm_SY_Get:PouchAddItem` (Event35) and `Dm_SY_Get_WithoutPlayer` (Event0). The window
  text (`GetPouchContent:OpenGetWindow`, Event40 / Event4) runs before it and reads the message target latched by
  `EventTriggerSetOwnNameToMessage` (Event38 / Event2). That is the last point where a step can choose both text and
  grant.
  - **W1 (chosen):** one generated pickup per chain on tier 1 (`PlayGetEventManyTimes`, `IsPlayGetEventPouchMax`); in
    both flows, after `SetOwnNameToMessage`, a String64 switch on `UI_MessageTargetActorName` sends chain pickups to the
    chest's `IsGet` selector, then `GetPouchContentByActorNameForTreasureBox {ActorName: <tier>}` and the pick-up
    window with the literal tier, skipping the own-add. Other pickups keep the native path. An in-memory prototype
    grows `Dm_SY_Get` 187 -> 262 events and `Dm_SY_Get_WithoutPlayer` 17 -> 92; both encode and read back equal, and a
    walk of all 76 ownership cases per flow gives 0 mismatches against `clawshot.progressive.next_tier`, one grant and
    one window each.
  - Unknowns only play can settle: R1 whether collection (the source staying gone) is tied to the skipped own-add;
    R2 whether the get event starts when tier 1 is already owned; R5 `IsGet` latency for two pickups in a row.
  - **W1b (fallback if R1 fails):** keep the own-add on a pouch identity that adds nothing (`NotPushToPouch`, as
    `patch/custom_items.py` does for Nothing) and grant the tier by name.
  - Rejected **W4** (one placed actor per tier behind presence flags): N save flags for one location (rule 5), and no
    presence expression can read the Bool64bitKey that says "collected here".
- **Gifts:** every gift step names its item as a literal; the game itself picks tiers this way
  (`MiniGame_BombchuBowling` Event76, `Dm_LostWood_0040` Event83). G2: wrapper entries in the shared callee
  (`GetPouchContent`, `Dm_SY_GetInEvent`, `NpcCommon`) for sub-flow steps; G1: a switch and one step copy per tier in
  the flow itself for the 18 direct adds. 21 gift flows have no `GameDataActor` query yet; it is added there.
- **Event-opened chest:** only one chest copy lacks a source binding, `Obj_TBox_A_01_memo11` (Hyrule Field, id
  2967378296224661060, event `HrlField_Note_11_Treaurebox_D_T`). Today's `progressive.compile_bindings` compiles it
  unchanged; the missing parts are the `source_for` row and the Banc `GetEventName`. Whether the compiler's NaviChat
  hand-off inside the event's fork or a direct `Success_` clone plays right is decided by its row.
- **Nothing found impossible.** Remaining limit: at world pickups the floor model and the model held up stay tier 1,
  as at chests today; text, popup and grant follow the tier.
- **Rows** (per Freestanding, Rupee, BossHeart, token drop, hand-over gift, direct-add gift, memo11): P1 two copies in
  a row, P2 a pre-owned higher tier, P3 a `first` chain, P4 the top-tier cap, P5 Magic, P6 retirement after re-entry
  and Save and Continue (R1), P7 tier 1 owned before first contact (R2), P8 the WithoutPlayer path, P9 a non-chain
  regression, P10 two in quick succession (R5); each with the runtime's load line for the changed flows.

### Choices for P5 (criterion 14.4)

| # | Decision | Proposed by |
|---|---|---|
| W26 | World pickups and token drops use **W1**; the tier-1 model on the floor and in the hand is accepted, as at chests. | Claude, accepted by BBender 2026-12-01 |
| W27 | If R1 fails in play, **W1b** is built and played instead; its first step adds nothing, so it is not the second grant r25 warns about. | Claude, accepted by BBender 2026-12-01 |
| W28 | A fixed tier-1 world pickup is **refused** for any chain the seed has progressive (the switch could not tell them apart). | Claude, accepted by BBender 2026-12-01 |
| W29 | Gifts use **G2 / G1**; the `GameDataActor` is added to the 21 flows without it, timeline flows included, and each flow shape is admitted only after its played row. | Claude, accepted by BBender 2026-12-01 |

## Gift-only items held off chests (plan task 20.1)

Listed by Claude, 2026-12-01, by running `gifts.seed_setup` and `prepare` on the dump (read only; Chest and Gift
shuffled; scripts outside the repository, `ootr/work/wp-gift-research/`). All twelve are held off chests entirely (no
chest destination; only Boss, Cutscene, NPC, and Song with `songs = anywhere`), and none has a `[chest_verified]` row.
The cause is the same for each: its actor is no vanilla chest content in the dump (the chest rows that exist are the
Small bomb bag, Small bomb and bombchu bundles and the Kokiri Sword). Goron and Zora Tunic are not held (skipped by the
code); ocarinas, Adult's Wallet, the Medium stick and nut bags have receipts without destinations and are not held.

| Item | Native actor | Native gift | Grant type (dump row) |
|---|---|---|---|
| Bomb Bag (30) | Item_BombBag_Medium | Bombchu Bowling first prize; GC Rolling Goron as child | fixed capacity (Bomb 30; also the bombchu bag); a chain tier |
| Bullet Bag (40) | Item_BulletBag_Medium | LW Target in Woods; Market Shooting Gallery | fixed capacity (Deku Seed 40); a chain tier |
| Quiver (40) | Item_Quiver_Medium | GF Horseback Archery 1500; Kak Shooting Gallery | fixed capacity (Arrow 40); a chain tier |
| Giant Wallet | Item_Wallet_Large | Kak 30 GS Reward | fixed capacity (Rupee 1000); a chain tier |
| Bombchus (10) | Item_BombchuBundle_Medium | Wasteland salesman; Bowling | bundle (Bombchu 10) |
| Bombchus (20) | Item_BombchuBundle_Large | Kak 40 GS Reward | bundle (Bombchu 20) |
| Bottle with Milk | Item_Bottle_Milk | LLR Talon's chickens | bottle (Milk) |
| Giants Knife | Item_Sword_Giant | GC Medigoron | equipment |
| Silver Scale | Item_Scale_Silver | ZD diving game | special (`DiveDepthUP`; no existing grant family); a chain tier |
| Golden Scale | Item_Scale_Gold | LH adult fishing | special (`DiveDepthUP`; no existing grant family); a chain tier |
| Magic Meter (Single) | Item_FairyBless_MP | HC Great Fairy | special (`MPMaxUP`, 24; no existing grant family); a chain tier |
| Magic Meter (Double) | Item_FairyBless_MPDouble | DMC Great Fairy | special (`MPMaxUP`, 48; no existing grant family); a chain tier |

The chain tiers reach the pool as fixed tiers only when their chain is not progressive; the scales and magic meters
need a chest shape of their own (no grant family covers `DiveDepthUP` / `MPMaxUP` fairy blessings).

## Ocarinas at gifts (plan task 21.1)

Traced by Claude, 2026-12-01, on the dump (same scripts). **The refusal R20 cannot fire in a normal seed:** it fires
when a gift check placed with an ocarina has no census gift steps, and the fifteen gift checks without steps (Gift
from Sages, the nine cows, LH Sun, LH Underwater Item, LH Loach Fishing, Market Bombchu Bowling Bomb, Market Treasure
Chest Game Salesman) are all held vanilla by `gifts.restrict_spec` (R16). It is a fail-closed guard, tested only by
monkeypatching (`tests/test_getitem_ocarina_dump.py`). Every shuffled gift check's grant ends in the shared
`GetPouchContent` Event0 (an `ActorName` argument grant), which `ocarina.patch_grants` already binds to the keep-Time
receipt; two native flows with a literal grant (`Dm_MelodyGet_Time`, `Dm_Kokiri_0155`) are bound by `_NATIVE_FLOWS`.
So what W23 still needs is played proof per flow shape, not new receipts:

| Shape | Examples | Played with an ocarina |
|---|---|---|
| S1 `GetPouchContentByActorName` direct | Sheik songs, ToT Light Arrows | no |
| S2 `Dm_SY_GetInEvent` variants, then GetPouchContent | KF Shopkeeper Gift, Great Fairies, Biggoron, Big Poes, Zora King, Frogs in the Rain | KF Shopkeeper only (H1/H2) |
| S3 `NpcCommon_HandOver_NpcToPlayer_NoDisplay`, then GetPouchContent | Anju as child, shooting galleries, fishing (first step), Lab dive, Talon's chickens, Bowling prizes, Lost Dog | no (wiring probes only); NpcCommon itself holds no grant, the riskiest shape |
| S4 `GatheringTokenGold:TakenReward_Common_Event*` | Kak 10–100 GS rewards | no |
| S5 `MiniGame_FrogTenors` | ZR Frogs songs and Ocarina Game | no |
| S6 `SimpleShop` purchase wrappers | Wasteland salesman, GC Medigoron | no |
| S7 direct literal add | HF Ocarina of Time Item, LW Gift from Saria | native flows |
| S8 bottle-shop path | Kak Granny | no pouch add; no ocarina receipt needed |

## Non-heart Freestanding rows (plan task 22.1)

Researched by Claude, 2026-12-01, on the dump (read only; scripts outside the repository,
`ootr/work/wp-freestanding-rows/`). 169 world rows are `Freestanding`; 14 heart pieces are sources, and **155 stay
vanilla** under the section 36 hold (94 rupees, 58 recovery hearts, 3 bombs; 12 of them already `n64_only`: GV Octorok
Grotto 8, Ice Cavern 4). **None can be linked with the rupee port's rigor** (one definition, one census row, area
agreement, a save flag, a script fingerprint, rule 5):

| Result | Rows | Cause (printed) |
|---|---|---|
| No remake actor of that kind in the area | 90 | No placed rupee in Lost Woods, Goron City, Shadow Temple, Bottom of the Well, Dodongo, Forest, Water, Gerudo Valley or Ice Cavern (silver rupees only); no blue rupee in DMC, no red in Zora's River; no placed recovery heart in ten dungeons or DMT. Ganon's Castle and Shadow Temple hearts come from unsaved `SpawnDropsPeriodically` timers (600–2700 frames), renewable, not placed pickups. |
| Only actors that already are Rupee sources | 44 | Dampe Race 1–8 (8 Dampe Course rupees), ZF Bottom Green 1–18 (16 sources), LH Underwater (6 greens, 2 script-bound), LH Lab Dive (1 red), DMC Child Red (1), KF greens and blues. Binding an N64 row to them would count one actor twice; matching by count or position is ruled out (rule 5, r24). |
| A saved actor exists but has no census kind | 21 | 22 ungated `Obj_Heart` / `Obj_Heart_InWater` (one reset GameData row each, no Presence, no group references) in Kokiri Forest (14 Hashes, separate per age, vs 7 rows), Deku Tree (3 + 3 vs 5) and Fire Temple (2 vs 9). The census has no kind for them, and their per-age Hashes do not map one to one to the N64 rows. |

Neither adapter takes those 22 hearts as written: the Freestanding writer qualifies heart pieces only (its Gyaml-only
transform would fit), the Rupee writer qualifies rupee actors only. Making them sources would mean a census kind, 22
definitions by Hash and 22 new sourced checks (as `rupee_routes.toml` adds rupees), with Recovery Heart entering the
pool (the spec's out-of-scope list excludes new pool entries); the KF land heart, the Deku underwater heart and the
Fire room heart are separate shapes, one played row each.

Open for BBender: whether the 90 rows without an actor become `n64_only` with this cause; whether the 44 rows whose
only candidates are Rupee sources become `n64_only` pointing at those sources; whether the 22 recovery hearts become
new checks (a new pool entry, so a spec change); and confirming that no N64 row is bound to a Hash by count alone.

## Shared builder (plan task 6)

Paused on 2026-12-01 for the review of Kareem's notes, resumed the same day on the current base (`6d19b05`; the
rebase onto Kareem's Hammer batch follows when it is reachable). Nothing committed.

- **Built:** `src/clawshot/patch/pickup_builder.py` makes every generated pickup (the Arrow-body pack, the three
  rows, the glow, `build(romfs, actors, with_static) -> Delivery(changes, new_files, receipt)`, `native_inputs`,
  `trial_actors`, `generated_actors`). Builder options are declared in the table (`[builders.item|song|ocarina]`, an
  item's `builder` key; `pickup_table.BuilderOptions`). `songs.py` builds its pickups through it; `make_seed` builds
  the ocarinas and the private trial through it in the order they had; `pack/source.py` takes the working set from
  `pickup_builder.native_inputs`. `patch/world_pickups.py` is deleted. `patch/ocarina_pickup.py` keeps what is the
  ocarinas' alone: the names, the kinds, the settings rule and the receipt, which `make_seed` composes at its old
  place when the delivery asks for it (Kareem's note, section 5). The canonical get models (`patch/getitem.py`) are
  not the builder's and are untouched.
- **Megaton Hammer** is a table entry (generated, single, builder `item`, nothing admitted, no trial) until the
  rebase, when it becomes a `trial` entry with Kareem's WP-H as evidence and its pack is compared with his.
- **The move changes no output:** the output oracle compares all 27 cases identical to `main` (table above).
- **The Large get (W34)** is a separate step on top: a third value `pouch_get_type = "large"` for `[builders.song]`
  and `[builders.ocarina]`. The pickup's own pouch member writes `GetType` Large unless the chain it inherits already
  gives Large (so the Ocarina of Time pickup stays byte-identical), and the generated registry row's `PouchGetType`
  is Large. Native packs and rows are unchanged.
- **Tests:** the old Boomerang tests are ported into `tests/test_pickup_builder.py` and `tests/test_world_pickups.py`
  is deleted; the ocarina and song tests call the builder. A fixture finding: the builder checks that a `GetType`
  written in a pickup's pouch chain is its registry row's `PouchGetType`, which the old ocarina code did not check.
- **Dump tests** (dump 1.1.1, 2026-12-01): the pickup dump tests of `tests/test_pickup_builder.py` (the Hammer pack
  from the dump with no builder change, A6.2; the Boomerang with the ocarinas) and
  `tests/test_ocarina_song_drops_dump.py` pass, 13 tests, with the Large get: in the dump the Fairy Ocarina's own
  chain names no `GetType`, Time's gives Large, and the Fairy pickup as a Skulltula donor resolves to Large.
- **Still open in task 6:** the full synthetic suite and the whole dump suite, run once at the end of development
  (BBender, 2026-12-01).
- **Findings to carry:**
  - Song and Fairy Ocarina native items write no `GetType` anywhere in their pouch chain; the registry row says
    Small. Time, the Boomerang and the Hammer write Large in both places.
  - A song pickup's ActorInfo row now always sets `AnimationResources`; before, it was set only when the arrow's row
    had one. The dump's arrow row has one, and the oracle shows no byte change.
  - The Hammer is Large, not a bundle, with the arrow body's animation set (`AS/Item_Common`). Its own get-pose
    offset is Y 0.4 and its radii 70/70/170, but the built pickup uses the arrow's (Y 0.23, 45/45/145), as the
    Boomerang's does; Kareem's WP-H saw it visible and collectable (his record, section 17).
  - The builder orders actors by pickup name within one call. `make_seed` calls it once per family (songs, ocarinas,
    trial), so the glow users keep their order; one call for several families would put `Obj_Clawshot_Item_*`
    before the ocarinas.

## Play seeds (plan task 8)

Prepared 2026-12-01 (Claude, on BBender's "start on the play seeds"); nothing played yet.

- **Repository change:** generated items outside the song and ocarina families get their packs from the settings
  (W18): `pickup_builder.items_for(settings.shuffle, trial=private_world_pickups)` selects those the table admits
  at a shuffled location type (with the private flag, also their trial types); `make_seed` builds them in one call
  and names the step `world_pickups` (public) or `private_world_pickups`. Today the table admits none, so public
  output is unchanged; the private Boomerang seed builds the same pack as before. Proposed by Claude; needed so that
  an admission in task 9.1 is a table change only. Test:
  `test_other_items_are_built_by_settings_where_the_table_admits_or_trials_them`.
- **Seeds are QA builds outside the repository:** `ootr/work/world-pickups/tools/wp_qa_seed.py` copies
  `src/clawshot` and admits, in the copy's table only, Boomerang and Megaton Hammer at Freestanding, Rupee and
  BossHeart and the Fairy Ocarina at Freestanding and Rupee; `--fairy-heaps summed` gives the Fairy Ocarina alone a
  copy of `[builders.ocarina]` with that one option changed (W32). No trial entries were added to the table for
  unplayed pairings (Claude's choice: a trial entry cites a played row, and these have none yet).
- **Rows and instructions:** `ootr/work/world-pickups/RUNS.md` (WP-R1..R3 Rupee, WP-B1..B3 BossHeart, WP-F1/F2 Impa
  roof, WP-T1 Skulltula drop of a song), with the save for each, chosen by reading the library saves' flags.
- **Not covered:** a Time Ocarina Large-get replay; Hammer and Boomerang leave-and-return at a Freestanding heart
  piece (Kareem's rows WP-H, WP-L/WP-K).

### Played rows

| Row | Result | Evidence |
|---|---|---|
| WP-R1 Boomerang at KF Kokiri Shop Back Corner Rupee (Hash 14381003020707329822) | PASS | BBender, Longshot 3.2.0, 2026-12-01, seed WP1 (base 7101, QA table), new game: "all passes" on the 6.1 checklist (model and glow, one Large get, use, leave and return, save and continue). Log: `mods: Pack/Actor/Obj_Clawshot_Item_Boomerang.pack.zs` 23:23:48. Save readback (slot 00): `IsGet.Item_Boomerang` set, source flag set. |
| WP-R2 Fairy Ocarina at KF Training Enclosure Northeast Rupee (Hash 6618764049130440222) | PASS | same run and statement. Log: `Obj_Clawshot_Ocarina_Fairy.pack.zs` 23:23:26. Save: `IsGet.Item_Ocarina_Fairy` set, source flag set. First Fairy Ocarina row at a Rupee (W21): pickup and ownership passed; the Large get was not demonstrated (played before W35; shown later by WP-R7). |
| WP-R3 Sun's Song at KF Training Enclosure Southwest Rupee (Hash 16647730239269178270) | PASS | same run and statement. Log: `Obj_Clawshot_Melody_SunSong.pack.zs` 23:25:15. Save: `IsGet.Item_Melody_SunSong` set, source flag set. First song row at a Rupee: pickup and ownership passed; the Large get was not demonstrated (played before W35; shown later by WP-R5). |
| WP-B1 Megaton Hammer at Forest Temple Phantom Ganon Heart (Hash 18379569660496940670) | PASS | BBender, Longshot 3.2.0, 2026-12-01, seed WP2 (base 7201, QA table), save adult-forest-temple-phantom-ganon-beaten: "all passes" (model and glow at the heart's spot, one Large get, swing, blue warp and reward scene, save and continue). Log: `mods: Pack/Actor/Obj_Clawshot_Item_Hammer.pack.zs` 23:32:31; bridge `IsGet.Item_Hammer` 0 to 1 at 23:32:43. Save readback (slots 00 and 03): `IsGet.Item_Hammer` set, heart source flag set. First launch of this row started the game's opening (launcher put the save where v3.2.0 does not read it; `launch.sh` fixed, row replayed from the save). |

Note (Claude): the bridge showed the ocarina and the song becoming owned within 16 s of each other (23:25:26 to
23:25:42); BBender's "all passes" covers both, he was asked whether they were two separate gets and did not answer
that separately.

| Row | Result | Evidence |
|---|---|---|
| WP-B2 Fairy Ocarina at Deku Tree Queen Gohma Heart (Hash 17948245526767051747), Large-get replay | Large get FAILED; everything else passed | BBender, Longshot 3.2.0, 2026-12-01, seed WP3 (base 7301), save child-deku-tree-gohma-beaten: "the pickup animation was the same as it was so far ... the one you get when first picking up a rupee or ammo ... everything else passed". Log: `Obj_Clawshot_Ocarina_Fairy.pack.zs` 23:35:57; `IsGet.Item_Ocarina_Fairy` 0 to 1 at 23:36:19. |

W34 is not met by the two fields it changed. Values printed from the WP3 output (Claude, 2026-12-01): the pickup's
own pouch component has `GetType` Large and its `PouchActorInfo` row `PouchGetType` Large, exactly as the Hammer
pickup (which shows the Large get); what differs is the granted item: `Item_Ocarina_Fairy`'s own row says Small and
its component names no GetType (the Hammer's and the Time Ocarina's say Large in both), and a row
`Pouch_Ocarina_Fairy` also says Small. Same outcome as r22 `179600d`. Next test, one change: seed WP3b = WP3 with
`Item_Ocarina_Fairy`'s (and the songs') own `PouchActorInfo` row set to Large (QA code change in the copy only; the
two seeds differ in that one file). This would change the item's get wherever the game reads that row, not only at
floor pickups: a product question for BBender if it works. WP-R2 and WP-R3 (Fairy Ocarina, Sun's Song at rupees)
were reported "all passes" before this was noticed; their Large get is to be taken as not shown.

| Row | Result | Evidence |
|---|---|---|
| WP-B2b Fairy Ocarina at Queen Gohma's heart, seed WP3b (= WP3 with the item's own `PouchActorInfo` row Large) | Large get PASS | BBender, Longshot 3.2.0, 2026-12-01, same save: "correct fanfare". The two seeds differ in `RSDB/PouchActorInfo` only. |

**W35 (BBender, 2026-12-01; replaces the mechanism of W34):** the Large get of the Fairy Ocarina and the songs is
set on the granted item's own `PouchActorInfo` row (`PouchGetType` Large), which is what the game reads; and it is
wanted at every check type, not only floor pickups ("i agree this should be for other check types and songs
too"). Cause found by Claude from printed values, proven by WP-B2b. To build after the run list (run-suite-first
rule): the native rows become Large in every seed, independent of whether pickups are built; chest, gift and
Skulltula-drop gets of these items then need their own played rows, since only the BossHeart floor pickup is shown.
Until then the remaining seeds of this list are rebuilt with the QA flag `--native-row-large` (WP4b, WP5b, WP6b,
WP7b), which gives the same registry rows.

| Row | Result | Evidence |
|---|---|---|
| WP-B3b Song of Storms at Dodongos Cavern King Dodongo Heart (Hash 5936534468710061389), seed WP4b (base 7404, native row Large) | Large get PASS | BBender, Longshot 3.2.0, 2026-12-01, save child-dodongos-cavern-king-dodongo-beaten: "fanfare played". Log: `Obj_Clawshot_Melody_StormSong.pack.zs` loaded; `IsGet.Item_Melody_StormSong` 0 to 1 at 23:58:00. Warp and save/continue not repeated (BBender: shown by WP-B1 and WP-B2; songs at boss hearts were played in ocarina-song-drops-everywhere). |

| Row | Result | Evidence |
|---|---|---|
| WP-F1b Fairy Ocarina at Kak Impas House Freestanding PoH (Hash 17926402522258180222), original child, seed WP5b (base 7502, native row Large, builder options unchanged: heaps body, ocarina animation) | PASS | BBender, Longshot 3.2.0, 2026-12-02, save child-kokiri-forest-bridge (walked to Kakariko): "fanfare played, spot empty after save,title,load". Log: `Obj_Clawshot_Ocarina_Fairy.pack.zs` 00:01:57; `IsGet.Item_Ocarina_Fairy` 0 to 1 at 00:03:03 in KakarikoVillage_Child. |

The r22 failure at this spot did not recur on the shared builder with the item's row Large; no builder option was
changed, so W32's summed-heaps seed (WP6b) was not played. What fixed it is not isolated (Claude): the differences
from the failed r22 build are the shared builder's pack and the Large get. Leave-and-return by entering a building is
not a test in the remake (BBender: buildings are part of the same world, not a new loading zone); the check here was
save, title, load.

| Row | Result | Evidence |
|---|---|---|
| WP-T1b Zelda's Lullaby as the drop of Market GS Guard House (Hash 8942465719711548237), seed WP7b (base 7701, native row Large) | Large get PASS | BBender, Longshot 3.2.0, 2026-12-02, save child-castle-malon: "passed" (asked: big fanfare with the song's effects and text). Log: `Obj_GoldSkulltulaDrop_Obj_Clawshot_Melody_ZeldaLullaby.pack.zs` 00:06:31; `IsGet.Item_Melody_ZeldaLullaby` 0 to 1 at 00:06:42. |

Run list of 2026-12-01/02 finished: WP-R1..R3, WP-B1, WP-B2 (Large get failed) and WP-B2b, WP-B3b, WP-F1b, WP-T1b.
Not played: WP6/WP6b (not needed), the original WP4, WP5, WP7 (replaced by the b seeds).

## Phase 1 close (plan task 9), prepared overnight 2026-12-02

BBender, 2026-12-02 (before going to bed): wait until Kareem's batch is on main, rebase, open the first pull
request so Kareem can look; "if you need decisions based on the main changes make them yourself but mark them as
pending". Everything below marked **pending** was decided by Claude and waits for BBender's (and where named,
Kareem's) confirmation.

- **W35 built:** `pickup_builder.patch_large_gets` / `large_get_changes`; `make_seed` adds it to every seed. A seed
  built from the repository without the QA flag (WP8: Chest and Gift only, no pickup step) writes Large on
  `Item_Ocarina_Fairy` and the twelve songs' rows; `Item_Melody_ScarecrowSong` and `Pouch_Ocarina_Fairy` stay Small
  (not in the table; the fanfare passed without them). **Pending:** applied in every seed, also with every
  floor shuffle off (so criterion 5.5 "shuffles off = byte-identical to the release" no longer holds for
  `RSDB/PouchActorInfo`; BBender asked for the fanfare at every check type). W35 by itself does not change the
  resource size table: 13 of the 395 rows change, `PouchGetType` only, and the file's required size stays 49672
  (corrected after Kareem's review, 2026-12-02; values printed from the 1.1.1 dump by Claude). Chest and
  gift gets of these items with Large are not played yet (seed WP8 is built for it: Mido's top-left chest Fairy
  Ocarina, top-right chest Zelda's Lullaby, Saria's gift Epona's Song).
- **Admitted (9.1, 8.5, 8.7):** Boomerang and Megaton Hammer at Freestanding, Rupee and BossHeart; Fairy Ocarina also
  at Freestanding (WP-F1b) and Rupee (WP-R2). Each table entry cites its row. **Pending (W31, Kareem has not
  answered):** Boomerang at BossHeart and Hammer at Rupee are inferred, not played. **Pending:** the Hammer's
  Freestanding entry cites Kareem's WP-H from his note; his record (section 17) is not on main yet.
- **Private flag removed (9.3):** `make_seed(private_world_pickups=...)`, the step name `private_world_pickups` and
  the freestanding writer's parameter are gone; the public step is `world_pickups`. **Pending:** the table parser
  still accepts `trial` entries (none exist) as a place to note partly played pairings; no seed builds them.
- **The fanfare rows WP-R2, WP-R3 (rupees) were played before W35** and so showed the small get; their Large get is
  inferred from WP-B2b, WP-B3b, WP-F1b and WP-T1b (same registry rows). **Pending.**
- **Leave and return:** in the remake a building is not a loading zone, so "all passes" on WP-R1..R3 stands for
  save, quit, continue, not for a map change (Claude's reading of BBender's later remark). **Pending.**
- **Fill batch (9.4):** seeds 1..200, shuffle Chest, Gift, Token, BossHeart, Freestanding, Rupee, songs anywhere, on
  the working tree with the admissions (base `6d19b05`, before the rebase): 200 successes, 0 failures
  (`ootr/work/wp-fill-baseline/p1-admitted.json`); main's baseline was 0 of 200.

### Rebase onto main `109d8cb` (release 0.3.2), 2026-12-02 night

Kareem's batch landed (`8d45321` Megaton Hammer private slice, head `58d122e`; `4c4d92d` his section 18 on this
spec in `plans/rounds/r25-world-pickups.md`). The three phase 1 commits were rebased onto it. Decisions Claude made
in the rebase; all **pending** BBender's confirmation:

- **`patch/world_pickups.py` stays deleted**, his Hammer additions with it; the Hammer is built by
  `pickup_builder` from its table entry. Oracle (`ootr/work/wp-output-oracle/hammer_compare.py`, dump read only):
  main `109d8cb`'s `world_pickups.build` and this branch's `pickup_builder.build` for Boomerang and Hammer give the
  same bytes for both packs and for all five changed files (ActorInfo, GameActorInfo, PouchActorInfo, ELink,
  static); heaps Hammer 238480/13136, Boomerang 260840/29192, as his record states. So WP-H's played pack is the
  pack this branch builds.
- **`tests/test_world_pickups.py` stays deleted** (its cases were ported to `tests/test_pickup_builder.py` before
  the rebase; his new Hammer cases are covered by the byte comparison above, not ported one by one).
  `tests/test_private_world_pickups.py` became `tests/test_world_pickup_items.py`; his two-items-in-one-file case
  is kept there without the private keyword.
- **`make_seed(private_world_pickups=...)` removed** although his merge keeps it as the only switch ("private
  keyword only: no app/CLI/public option"). Kareem agreed to W7 (no setting); his section 18 says the removal still
  needs "the scheduled implementation/gate". This pull request is that implementation; the gate is his review.
- **His section 18 holds new world-pickups code commits "until Claude says otherwise"** and calls implementation
  ownership unconfirmed (plan 19.5 is still open). BBender asked for this pull request so Kareem can look; nothing
  is merged by it.
- **His section 18 notes** that the Large get for every generated pickup is a deliberate output change (agrees with
  W35 above, which goes further: the item's own row, every seed), that WP-L/WP-K/WP-H did not report every 6.1
  subcheck (the table cites them as they were reported; nothing was backfilled), and that the ocarina floor receipt
  must survive the old module's retirement (it does: `ocarina_pickup.receipt_changes`, unchanged tests).
- **Docs conflicts** (`docs/settings.md`, `app/settings.toml`): this branch's wording for the floor kinds was kept
  over 0.3.2's "Fairy at a freestanding roof remains excluded" and "never the Fairy Ocarina".
- The Hammer's Freestanding entry now cites a record that is on main (his section 17); that pending point is closed.

### BBender's answers to the pending points, 2026-12-02

BBender, asked point by point: "i agree to your picks. For things that just havent be tested yet, lets do another
run before opening this pr for review". So:

- Confirmed: W35 in every seed (the spec's 5.5 "shuffles off = byte-identical" gives way for `RSDB/PouchActorInfo`;
  the size table is not changed by W35, see the correction above); the private keyword's removal; Kareem's Hammer test cases covered by the byte comparison and
  ported only if he asks; this branch's docs wording; save, title, load as the leave-and-return check.
  **Maintainer note, 2026-12-03:** save, title and load prove persistence, not a separate map unload.
  WP9's actual Kokiri Forest–Hyrule Field round trip is recorded below; it does not extend WP-R1–WP-R3's checks.
- **The `trial` category is removed** from the table reader, the builder and the tests (a `trial` key is now an
  unknown key). Undone the same day after Kareem's review, see the last section.
- **Another run before review** (the pull request is a draft until then): seed WP9 (new game, built from head
  `1c00380`, no QA change): Fairy Ocarina and Zelda's Lullaby in Mido's chests and Epona's Song from Saria (the
  Large get at a chest and a gift), Megaton Hammer at the Kokiri Shop rupee (the inferred Rupee pairing), Sun's
  Song and Song of Storms at the training enclosure rupees (the Large get at a rupee). Seed WP10 (save
  child-deku-tree-gohma-beaten): Boomerang at Gohma's heart (the inferred BossHeart pairing). Results follow below.

| Row | Result | Evidence |
|---|---|---|
| WP-C1 Fairy Ocarina in KF Midos Top Left Chest, seed WP9 (base 7903, head `1c00380`, no QA change), new game | Large get PASS | BBender, Longshot 3.2.0, 2026-12-02: "1-5 passes". Bridge: `IsGet.Item_Ocarina_Fairy` 1. First chest get with the item's own row Large (W35). |
| WP-C2 Zelda's Lullaby in KF Midos Top Right Chest | Large get PASS | same run and statement. `IsGet.Item_Melody_ZeldaLullaby` 1. |
| WP-R4 Megaton Hammer at KF Kokiri Shop Back Corner Rupee | PASS | same run and statement. Log: `mods: Pack/Actor/Obj_Clawshot_Item_Hammer.pack.zs`. `IsGet.Item_Hammer` 1. The Hammer's Rupee pairing now has its own row (was inferred). Not swung (child). |
| WP-R5 Sun's Song at KF Training Enclosure Northeast Rupee | Large get PASS | same run and statement. Log: `Obj_Clawshot_Melody_SunSong.pack.zs`. `IsGet.Item_Melody_SunSong` 1. The Large get at a rupee (WP-R3 was played before W35). |
| WP-R6 Song of Storms at KF Training Enclosure Southwest Rupee | Large get PASS | same run and statement. Log: `Obj_Clawshot_Melody_StormSong.pack.zs`. `IsGet.Item_Melody_StormSong` 1. |
| WP-G1 Epona's Song as LW Gift from Saria | PASS, no Large get by design | BBender: "6 didnt have a big fanfare but sarias gift never has the standard pickup animation. When playing the cutscene its an in scene text box and when skip is enabled its similar, no special pickup animation. I consider this passing". `IsGet.Item_Melody_EponaSong` 1. So W35 does not change this gift's presentation; other gifts (ones that do show a get pose) are not played with it. |

Leave and return for this run (BBender, 2026-12-02, asked afterwards): "rupee spots stayed empty, in that run i went
to hyrule field and returned, then did save and title screen check". So WP-R4, WP-R5 and WP-R6 have both a real
map change (Kokiri Forest to Hyrule Field and back) and save, title, load, each with the spots empty. Claude reads
"that run" as this one (WP9); for the first run's rupee rows (WP-R1..R3) the check stays save, title, load as
recorded above.

| Row | Result | Evidence |
|---|---|---|
| WP-B4a Boomerang at Deku Tree Queen Gohma Heart, seed WP10 (base 8001, head `1c00380`), save child-deku-tree-gohma-beaten, **Boomerang already owned** | PASS as a repeat pickup | BBender, Longshot 3.2.0, 2026-12-02: model and glow pass; "no fanfare, simple ui over link like when he picks up ammo he already picked up before, but i think this is normal behavior if the item is already owned"; throw passes. The library's walk saves all own a Boomerang (`IsGet.Item_Boomerang` 1 in the save file; found when BBender asked). |
| WP-B4 the same seed, save child-deku-tree-gohma-beaten-no-boomerang (copy edited by Claude, `ootr/work/world-pickups/tools/save_unown.py`: `IsGet`, `HavePlayedGetEvent` and `PouchData...StockNum` of `Item_Boomerang` set to 0; bridge at start: both flags 0) | PASS | BBender: "all passes" (not owned at start, model at the heart's spot, Large get with text, throw, save, title, load: spot empty, still owned). Log: `mods: Pack/Actor/Obj_Clawshot_Item_Boomerang.pack.zs`. Bridge after: `IsGet.Item_Boomerang` 1, `HavePlayedGetEvent.Item_Boomerang` 1. The Boomerang's BossHeart pairing now has its own row (was inferred). |

The two previously pending major-item pairings now have their own receipts: the table's entries for Boomerang
at BossHeart (WP-B4) and Megaton Hammer at Rupee (WP-R4). Still unplayed with W35: gifts that show a get pose, and
the Fairy Ocarina's Large get at a rupee spot (its row WP-R2 predates W35; songs at rupees are shown by WP-R5, WP-R6).

### Third run, 2026-12-02: gifts with a get pose, an unshuffled lesson, the Fairy Ocarina at a rupee

Seeds built from head `ea94ce9`, no QA change; BBender, Longshot 3.2.0. Every run's log shows
`mods: RSDB/PouchActorInfo.Product.111.rstbl.byml.zs` (the file W35 changes).

| Row | Result | Evidence |
|---|---|---|
| WP-L1 Zelda's Lullaby taught by Impa, **unshuffled** (seed WP12, base 8201, shuffle Chest only, songs at their lessons), save child-castle-courtyard-impa | PASS, lesson unchanged | "lesson looked the same". Bridge: `IsGet.Item_Melody_ZeldaLullaby` 0 before, 1 after. So the Large row does not change a native lesson scene. |
| WP-R7 Fairy Ocarina at KF Training Enclosure Northeast Rupee (seed WP11, base 8103, shuffle Chest, Gift, Rupee), new game | Large get PASS | "fanfare played". Log: `Obj_Clawshot_Ocarina_Fairy.pack.zs`. Bridge: `IsGet.Item_Ocarina_Fairy` 1. Closes WP-R2's open fanfare. |
| WP-G2 Song of Storms as LW Target in Woods, seed WP11, save child-lost-woods-target-stump | Large get PASS | "all passes"; asked about the fanfare: "fanfare played, the one before that too". Bridge before: `IsGet.Item_Melody_StormSong` 0; the read after did not answer (no flag evidence). |
| WP-G3 Bolero of Fire as Kak Anju as Child, seed WP11, save child-kakariko-anju-last-cucco | Large get PASS | "fanfare played". Bridge before: `IsGet.Item_Melody_FireBolero` 0; the read after did not answer (no flag evidence). |
| WP-G4 Nocturne of Shadow as HC Great Fairy Reward, seed WP11, save child-castle-great-fairy | Large get PASS | "fanfare played, all passes". Bridge: `IsGet.Item_Melody_ShadowNocturne` 0 before, 1 after. |

With this the Large get of W35 is played at every delivery kind phase 1 touches: boss heart, floor heart piece,
rupee spot, Skulltula drop, chest, three gifts with a get pose, and an unshuffled lesson (unchanged). The gifts
played are songs; an ocarina at a gift stays out of this phase (W33).

**Maintainer note, 2026-12-03:** full fanfare was observed at the listed item/source pairs, not every source
of each kind. WP-L1 is an unchanged-lesson regression check, not a Large-get presentation pass; WP-G1 retained
Saria's scene without a Large get. Neither counts as evidence of full fanfare.

### Kareem's review of pull request 44, 2026-12-02

Kareem's review (prepared by Claude for him, posted 15:57 UTC on head `1c00380`) and his later comment (20:58 UTC)
are on the pull request. He takes phase 1 by merge and asks for no rebase. What it asked and what was done, in a
worktree of `feature/world-pickups` (Claude, on BBender's "go ahead, do the fixes"):

- **Hold Boomerang at BossHeart and Megaton Hammer at Rupee as `trial` until he plays them.** Overtaken on both
  sides: BBender played both after the review (WP-B4, WP-R4 above), and Kareem played both the same day on Longshot
  3.2.0. His words, from his comment: Hammer at a rupee: "Hammer was fine visually spinning on the ground, picked up
  with itemget, immediately usable, drop doesn't return on reload" (his saves: adult, owned, source collected, with
  autosave and manual save; other rupee spots not covered). Boomerang at a boss heart: "Spinning boomerang, full
  itemget, correct model/text, immediately usable." (his autosave: owned, source collected, still child in Dodongo's
  Cavern; reload and blue warp not verified by him). Both table entries now cite his play next to BBender's row.
  **The `trial` category is back** (BBender, 2026-12-02, after the review: "you can add it again, we might use it
  in the future"): the removal of `0d0998a` is undone, as Kareem's point 9 recommends. A `trial.<Kind>` entry notes a
  pairing that is built but not yet played; no seed builds or places it until it moves to `admitted`. No item has
  one at present: both rows above are `admitted`, so there is nothing to move "from trial to played".
- **The W35 claim went further than what was played.** Covered by the second and third runs above (chests, gifts
  with a get pose, an unshuffled lesson, the Fairy Ocarina at a rupee) and the wording of `docs/settings.md`, both
  from after the reviewed head. No further change.
  **Maintainer note, 2026-12-03:** the additional plays do not justify a universal presentation promise.
  WP-G1 showed no standard Large get; Impa's unshuffled WP-L1 lesson looked unchanged. These are
  individual observations, not a general promise attributed to BBender. The existing farewell-skip and
  instrument-stock rules still apply; see [scene handoffs](../docs/settings.md#scene-handoffs-experimental).
- **The evidence record:** WP-R2 and WP-R3 are relabelled (pickup and ownership passed, Large get not demonstrated
  there; shown by WP-R7 and WP-R5). The size-table claim is corrected: W35 changes 13 of the 395 `PouchActorInfo`
  rows, `PouchGetType` only, the decompressed file stays 49380 bytes and its required size 49672 (printed from the
  1.1.1 dump by Claude, 2026-12-02; now a dump test). The Hammer's Freestanding entry names both commits: the played
  seed was built on `b45f3be8`, `58d122ed` is the source head of his Hammer batch on main. The docstring of
  `patch/rupees.py` no longer says the Fairy Ocarina is not admitted.
- **Test coverage lost in the port** (BBender's answer of 2026-12-02 was "ported only if he asks"; he asked):
  - `tests/test_pickup_builder.py`: the Hammer has its own synthetic shape again, as in main's retired
    `tests/test_world_pickups.py` (no `PouchActor` in its pouch, two animation resources, a weapon table, a render
    heap below the arrow's), and the pack, grant, refusal, row, glow and step cases run for both items; the dump
    test covers both items.
  - `tests/test_world_pickup_items.py`: forced placements, missing world membership and restrictive palettes run
    for both items, plus the unadmitted `Obj_Clawshot_Item_HeavyBoot` at both floor writers.
  - `tests/test_ocarina_song_drops_dump.py`: its docstring says the fixture composes the pickup steps alone; two
    new dump tests show W35 as a seed writes it (a default Chest-only seed: exactly those 13 rows change, only
    `PouchGetType`) and that the change alone leaves the size entry as it is.
  - `tests/test_drops_seed_dump.py`: the Chest + BossHeart seed 7 accepts every item the table admits at a boss
    heart and checks a generated pickup's lift.
- **His other recommendations** (points 4 to 8: the private keyword removed with no shim, the Hammer fixture kept,
  the docs wording, WP-R2/WP-R3 as collection evidence, save, title, load as the persistence proof) match what the
  branch has; they are his review's recommendations, not yet his rulings.

Checks (Claude, 2026-12-02, worktree on `c4f5e05` plus these changes): the dump tests of the three changed test
files, 16 passed with `OOT_ROMFS` set (run before the `trial` category was restored); ruff format and lint clean;
the synthetic suite passed after it. The whole dump suite was not rerun.

**Maintainer note, 2026-12-03:** Kareem approved taking this PR by merge, with our follow-up fixes and a passing
gate: "Yes that sounds good, we can take it and merge it after a gate, we're expecting the seeds to change so it's fine".
The integration preserves contributor head `1e3c1ad3`; no rebase or rewrite is requested. Recommended seed
changes are accepted. This approval is not a report that the integration gate has run.

## Phase 2 (plan tasks 10 and 11), branch `feature/world-pickups-p2`

Started 2026-12-02 on BBender's word ("start on phase 2, in a new branch"), off `feature/world-pickups` (`ea94ce9` +
the third-run record); nothing committed. Phase 1 is pull request #44.

### Survey of the dump (plan 10.1), 2026-12-02

Script and output outside the repository: `ootr/work/world-pickups/p2-probe/` (`probe.py`, `report.txt`,
`summary.json`; run by a Sonnet helper, values read by Claude). With phase 1's `[builders.item]` only the Stone of
Agony built. Printed refusals and their values:

| Items | Refusal | Values |
|---|---|---|
| Iron Boots, Hover Boots, Kokiri Sword, Biggoron Sword, Lens of Truth, Mirror Shield, both tunics | `its ActorName is '<X>', not its own` | ActorNameRef and ActorInfo `ActorName` name the equipment or view actor: `Armor_Adult_HeavyBoot`, `Armor_Adult_HoverBoot`, `Weapon_Sword_Kokiri`, `Weapon_Sword_Biggoron`, `Armor_GlassTruth`, `Weapon_Shield_Mirror`, `Armor_Adult_Goron`, `Armor_Adult_Zora`. The pouch names no `PouchActor` (boots, swords, Lens) or that same actor (Mirror Shield, tunics). All `PouchGetType` Large. |
| Din's Fire, Farore's Wind, Nayru's Love, Double Defense | `its pouch GetType is U32(3333041785), not the Large get` | `PouchGetType` Heart (3333041785 is the hash of "Heart"). |
| Fire, Ice, Light Arrows | `Obj_Arrow_Fire: the pack already holds Component/AnimationParam/Obj_Arrow_Fire...` | their `AnimationRef` is the arrow body's own AnimationParam, byte-identical in both packs. |

Every item's `ASRef` is `?AS/Item_Common.root.asb`, the arrow body's: the differing animation set that plan 10.2
expected (boots, bow) does not occur among these items.

### What was built (plan 10.1 to 10.3)

Decisions by Claude, **pending** BBender's confirmation:

- **W36, `identity = "canonical"`** (builder option): an item named for another actor keeps that name, and its
  pickup's pouch grants that actor. This is what the native item does when its pouch names no grant and what the
  Skulltula donors already do (`tokens.pouch_grant`; Kareem's played Lens token row owned `Armor_GlassTruth`). The
  `PouchActorInfo` row with its Adult/ChildEquipment targets is the item's own, copied unchanged (spec 2.5).
  `[builders.equipment]`: Iron Boots, Hover Boots, Mirror Shield, Kokiri Sword, Biggoron Sword, Lens of Truth.
- **W37, the spells and Double Defense keep their native `Heart` get** for the first play
  (`[builders.native_get]`: `large_get = false`, `pouch_get_type = "explicit"`); their own rows are not changed.
  W10 asks for the Large get on every generated pickup, and phase 1 showed the game reads the granted item's own
  row (W35), so a Large get here would mean changing these four native rows in every seed, which also changes the
  Great Fairies' own reward scenes. To decide after the Heart get is seen on the floor.
- **W38, the tunics use the game's own floor actors** `Obj_Armor_Goron` and `Obj_Armor_Zora` (W6), table entries
  with `representation = "native"`, as the Deku and Hylian Shield. Compared with `Obj_Shield_Hylian`: same item
  base, same `PouchContent_PickUpItem` performer, same animation set, GameActorInfo row identical but for its name;
  they differ in having a Capture reference and no SLink, adult equipment only, and the Zora Tunic borrowing the
  Goron Tunic's animation and ELink. Never played on the floor.
- **W39, Fire Arrows get no entry.** "Fire Arrows" is a logic item (the vanilla reward of `LH Sun`, an NPC row no
  shuffle moves) with no actor in `data/item_actors.toml`; nothing can place it. Giving it an actor there would
  also change what chests may hold, which is a product call. Its pack was not built for that reason, not for a
  builder refusal (a test pins this).
- **W40, `model_variation = "native"`** (builder option): the pickup's ActorInfo row takes the item's
  `ModelVariationFmabName` / `ModelVariationFmabFrame` and its GameActorInfo row the item's `ModelVariationAnims`
  where it has them. Farore's Wind and Nayru's Love are Din's Fire's model at frames 1.0 and 2.0; without this
  all three would show Din's colour. The Biggoron Sword has a variation name too. Phase 1 builders declare
  `"none"`, so their output is unchanged.
- **Shared members** (not an option): a member the item shows that the arrow body's pack already holds with the
  same bytes stays the body's copy; other bytes are refused. This lets Ice and Light Arrows build on
  `[builders.item]`.

Table: thirteen generated entries (the six above, Stone of Agony on `[builders.item]`, the three spells and Double
Defense, Ice and Light Arrows) and the two native tunic entries, **none admitted** (spec 6.6). No palette, writer
or seed changes: `pickup_builder.items_for` builds only admitted items.

Tests: `tests/test_pickup_builder_p2.py` (synthetic: entries, each option, identity checked both ways, the native
get, the variation fields, the shared member; one dump test). Dump 1.1.1, 2026-12-02: all thirteen packs build and
their rows apply; printed (actor, name and grant, get, members): boots `Armor_Adult_HeavyBoot` /
`Armor_Adult_HoverBoot` Large 51; Mirror Shield `Weapon_Shield_Mirror` Large 53; swords `Weapon_Sword_Kokiri` 51,
`Weapon_Sword_Biggoron` 52 Large; Lens `Armor_GlassTruth` Large 51; Stone of Agony own name Large 51; the three
spells own names Heart 51; Double Defense Heart 52; Ice and Light Arrows Large 50. Phase 1's Boomerang and Hammer
output is still byte-identical to main `109d8cb` (`hammer_compare.py`).

Not shown by any of this: what the game does with these pickups. Each needs its played row (plan 10.4, 10.5).

BBender, 2026-12-02, on the decisions above: W36 "agree"; W38 "yes"; W40 agreed once told it is the game's own
setup (the vanilla rows of Farore's Wind and Nayru's Love name Din's Fire's model with variation frames 1.0 and
2.0); W37 "will check it out" (open until the run). W39: "can we prepare for it technically so when we decide to
shuffle it we know it can be displayed elsewhere?" Done as a dump test, without making Fire Arrows placeable:
`test_dump_fire_arrows_would_build_once_a_shuffle_places_them` gives the builder a test-only table entry (the Ice
Arrows' shape, actor `Item_Arrow_Fire`) and builds `Obj_Clawshot_Item_Arrow_Fire` from the dump with its rows
(Large get, pack 38224 bytes). So an `item_actors.toml` line and a table entry are all that is missing; not played.

### Found while building the first phase 2 run seed (WP13), 2026-12-02

Admitting an item in the table is not enough to place it on the floor when it comes from a gift. With Gift
shuffled, `gifts.held_items` keeps every gift item that no vanilla chest holds and that has no `chest_verified`
receipt at gift locations (`item_location_types`). Thirty base seeds refused the forced placements with, for
example, `KF Fado Perch Rupee: may not hold 'Light Arrows'`, `KF Kokiri Shop Back Corner Rupee: may not hold
'Nayrus Love'`, `KF Training Enclosure Northeast Rupee: may not hold 'Dins Fire'`, `... 'Farores Wind'`. The run
seed releases the hold for its forced items in the QA copy only (`wp_qa_seed.py --release-holds`). **Open for plan
10.6:** when a played item is admitted at a floor kind, the hold has to learn it (a receipt with `destinations`, as
the Fairy Ocarina's, or the table as its source). Not changed here.

### Plan task 11: "Nothing" and another player's item on the floor (W15), 2026-12-02

Probe (outside the repository, `ootr/work/world-pickups/p2-probe/custom_probe.py`, `letter_anim.py`): the custom
actors a seed makes from Zelda's Letter were refused by phase 1's builder with `its animation set
'?AS/Item_OnHand.root.asb' is not the arrow body's '?AS/Item_Common.root.asb'`. The letter's AnimationParam lists
`Item_Common_Animation` and `Item_ZeldaLetter_Animation`, the same shape as the Boomerang's; only the set differs.
Its pouch names no `PouchActor` and has the Large get. This is the animation-set case plan 10.2 expected.

Decisions by Claude, **pending** BBender's confirmation:

- **W41, `animation_set`** (builder option, every builder declares it): `"same"` keeps phase 1's refusal;
  `"body"` lets the pickup play on the arrow body's set whatever the item's own is. `[builders.custom]` uses it.
  Whether the letter then spins or stands still on the floor is not known until played.
- **W42, table entries for the custom items**: `"Nothing"` (`Item_Clawshot_Nothing`) and `"Archipelago Item"`
  (`Item_Clawshot_AP`), grant `foreign`, builder `custom`, not admitted anywhere. Another player's item is one
  actor per location, so the one entry stands for every `Item_Clawshot_AP_NNN` and each gets its own pickup.
  Pickup names drop `Item_Clawshot_`: `Obj_Clawshot_Nothing`, `Obj_Clawshot_AP_000`.
- **W43, nothing is granted because the pickup's registry row is the custom actor's** (`PouchSpecialDeal =
  NotPushToPouch`, as in a chest). Not proven for a floor pickup until played.
- **W44, a `Gift` location type in the table**, providing only `foreign`: a gift gives by event and needs no
  pickup, but the table is where "may a custom item sit here" is answered with evidence. Every other item's gift
  rules stay in `patch.gifts`. `gifts.seed_setup` takes the seed's `foreign` so a gift location gives its own actor.
- **W45, the seed refuses a custom item outside chests unless the table admits it at that location type**
  (replaces "go only to chests so far"). With the repository's table nothing changes: no kind admits them.
- The three floor kinds now also provide `foreign`. The floor writers take `location_pickups` (location -> the
  pickup of that location's foreign actor); `make_seed` builds the pickups of the custom actors that sit at floor
  sources from the packs it has just made (`pickup_builder.build(item_packs=...)`).

Tests: `tests/test_custom_pickups.py` (table, pack, rows; dump: both pickups build on the seed's custom actors,
animation set `?AS/Item_Common.root.asb`, 52 members each) and `tests/test_custom_placements.py` (written by a
Sonnet helper to Claude's description: with a synthetic admission the Freestanding and BossHeart palettes hold both
items, the source actor becomes the pickup, is lifted, and no other actor changes; a foreign placement without a
named pickup is refused; the repository's table keeps both out of every palette). Not yet covered by a test: the
Rupee writer with a custom item, the gift step, and `make_seed` end to end (the run seed WP14 exercises them).

First end-to-end build, seed WP14 (QA copy with both custom items admitted at Rupee, Freestanding, BossHeart and
Gift; base seed 8404), 2026-12-02: `make_seed` took Nothing at a Kokiri rupee and Gohma's heart and another
player's items at a second Kokiri rupee, Impa's house heart piece and the Lost Woods target gift, and wrote
`Item_Clawshot_AP_000..002`, `Item_Clawshot_Nothing`, `Obj_Clawshot_AP_000`, `Obj_Clawshot_AP_001` and
`Obj_Clawshot_Nothing` (the gift's actor has no pickup). Two faults found on the way, each from its printed cause:
the event-models step looked up an item actor for the gift's custom item (`no actor for the item 'Archipelago
Item'`; it now takes the location's custom actor, which shows the letter), and the writer refused a pickup whose
copied members named the seed's own actor as their source (`... is copied from
Pack/Actor/Item_Clawshot_AP_000.pack.zs, which the romfs lacks`; they now name the letter's pack, pinned in the dump
test). Built, not played.

Plan 11.2's remaining synthetic cases were added to `tests/test_custom_placements.py` by a Sonnet helper (the Rupee
writer and the gift step with a custom item, their refusals without a named actor, the repository's Rupee palette
without both items); 16 tests in that file. State of the uncommitted branch, 2026-12-02: `ruff format --check` and
`ruff check` clean, `uv run pytest` 6114 passed, 1029 skipped. The dump suite has not been run as a whole on this
branch; only the builder's and the custom pickups' dump tests.

### First phase 2 run (WP13), 2026-12-03

BBender played seed WP13 (base 8302, new game as a child) in Longshot v3.2.0; the log shows the seed's files loading
(`mods: RSDB/PouchActorInfo... <- runs/wp13-mods`). Ownership read by Claude through the bridge after the pickups.

| Item | Spot (type Rupee) | Floor model | Get scene | Owned (bridge) |
|---|---|---|---|---|
| Ice Arrows | KF Village Pool Southwest Stones Rupee | right | held up, passes | `IsGet.Item_Arrow_Ice` 1 |
| Light Arrows | KF Fado Perch Rupee | right | held up, passes | `IsGet.Item_Arrow_Light` 1 |
| Din's Fire | KF Training Enclosure Northeast Rupee | right | held up, Great Fairy sound; usable | `IsGet.Item_DinFire` 1 |
| Farore's Wind | KF Training Enclosure Southwest Rupee | right | as Din's Fire | `IsGet.Item_FaroreWind` 1 |
| Nayru's Love | KF Kokiri Shop Back Corner Rupee | right | as Din's Fire | `IsGet.Item_NayruLove` 1 |
| Double Defense | KF Village Pool West Stepping Stone Rupee | right | held up, Great Fairy sound | `IsGet.Item_FairyBless_DefenseDouble` 1 |

- **W37 is answered by the run:** with the native `Heart` get the four fairy rewards play the Great Fairy's sound and
  Link holds the item up. BBender recorded these rows as passed.
- **The nine `KF Waterfall Ledge Rupee` rows, same run as adult.** These spots are adult-only (`is_adult and
  here(can_plant_bean)`, `KokiriForest_Adult_Dynamic`); BBender switched to adult (free time travel) and reported
  all nine as passed: Iron Boots (north), Hover Boots (northeast), Mirror Shield (east), Kokiri Sword (southeast),
  Biggoron Sword (south), Lens of Truth (southwest), Stone of Agony (west), Goron Tunic (northwest), Zora Tunic
  (center). The seven generated pickups are taken with the pick-up button; the two tunics (the game's own
  `Obj_Armor_Goron` and `Obj_Armor_Zora`) are collected by walking into them. Bridge after the pickups:
  `IsGet.Item_AgonyStone` 1; the six pieces of equipment and the Lens read `null` under `IsGet.<actor>` (no flag
  of that name), so their ownership is BBender's report.
- Seed WP13b (the same items at the child's Kokiri Forest spots, built before the adult pass) was not needed and
  was not played.
- **Save, title, load (BBender):** all fifteen pickups are still gone.

### Second phase 2 run (WP14): "Nothing" and another player's item, 2026-12-03

BBender played seed WP14 (base 8404) in Longshot v3.2.0 from the library save `child-deku-tree-gohma-beaten`
(slot 03); the log shows the seed's files loading (`mods: ... <- runs/wp14-mods`). All five rows reported as passed.

| Location | Type | Holds | BBender's result |
|---|---|---|---|
| Deku Tree Queen Gohma Heart | BossHeart | Nothing | passes; taken with the pick-up button |
| KF Waterfall Ledge Rupee (north) | Rupee | Nothing | passes (as adult) |
| KF Waterfall Ledge Rupee (center) | Rupee | Kareem's Morph Ball | passes (as adult) |
| Kak Impas House Freestanding PoH | Freestanding | Kareem's Hookshot | passes |
| LW Target in Woods | Gift (NPC) | Kareem's Power Bomb | passes; a bigger Bomb Bag was owned and played no part |

- **Save, title, load (BBender):** the four floor spots are still empty.
- The letter on the floor "looked normal" (BBender): its animation set is the arrow body's (W41).

### Phase 2 close (plan 10.4 to 10.6, 11.3), 2026-12-03

Decisions below are Claude's unless marked, and are pending until BBender confirms them.

- **Admissions (spec 6.6: one played row, one kind).** The fifteen items of WP13 are admitted at `Rupee` only; no
  row was played at a heart piece or a boss heart, so `Freestanding` and `BossHeart` stay closed for them.
  "Nothing" is admitted at `BossHeart` and `Rupee`, another player's item at `Freestanding`, `Rupee` and `Gift`:
  exactly the rows of WP14. Each `admitted` line in `data/world_pickups.toml` cites its row.
- **W46, the gift hold follows the table.** `gifts.held_items` kept every unverified gift item (the spells, Double
  Defense, the Light Arrows, the Biggoron Sword, the Stone of Agony) at gift types and chests, so an admission alone
  could not put them on the floor (found building WP13). It now also allows the floor location types the table
  admits the item at (`gifts.floor_kinds`, the table's `Gift` left out: it is no location type). The QA build's
  `--release-holds` did the same for the played seeds by hand.
- **Consequence for seeds with Rupee shuffle:** thirteen more pickup packs are built (as the Boomerang's and the
  Hammer's are, W18). With songs anywhere the Rupee ceiling grows from 24 to 39 ordinary items plus the two
  custom items; with songs on lessons it is 29 including customs. The wider effective palette changes the
  settings string; settings sort palette entries, so table iteration order is not the cause. Placements can change
  when a newly eligible reward is in the shuffled pool.
- **The tunics are collected by touch**, the generated pickups with the pick-up button (BBender, WP13). Left as it
  is: they are the game's own floor actors (W6). (Reopened by W48, 2026-12-04: decided in phase 3.)
- **Plan 10.4 and 10.5 (BBender, 2026-12-03: "tick them"):** equip and unequip of the equipment, and no unrelated
  capacity or meter change for the spells and Double Defense, are confirmed by BBender for the rows of WP13.
- **BBender's answers, 2026-12-03:** the phase 2 pull request targets the phase 1 branch until pull request 44 is
  merged ("agree"); the Rupee help text "sounds good"; the fifteen items are to be played at heart pieces and boss
  hearts too, "so we can admit without holding anything back".
- **Build from the repository's own table (WP15, base 8302, `--shuffle Chest,Gift,Shop,Rupee`, no `--admit-kind`, no
  `--release-holds`; `sheet.json` `qa_table_changes: []`):** Nayru's Love, the Biggoron Sword and the Light Arrows
  forced at Kokiri Forest rupee spots, `wrote 248 files`. The same three were refused before W46 (`may not hold
  'Nayrus Love'`, found building WP13). Not played: the played rows are WP13's.
- The Rupee help text (`app/settings.toml`) now names the phase 2 items; the wording is Claude's proposal.

### Third phase 2 run: one item per build type at heart pieces and boss hearts, 2026-12-03

BBender chose (2026-12-03, asked by Claude with the cost of each option) to play **one item of each build type** at
a heart piece and at a boss heart, and to admit the others of the same build type on that row: about ten pickups
instead of thirty-two. The build types: `equipment`, `item`, `native_get`, the game's own tunic, `custom`.

**Part 1, heart pieces (seed WP17, base 8503, new game, Longshot v3.2.0; log `mods: ... <- runs/wp17-mods`).**
A first attempt (WP16, late-game save) was dropped: the save owned the sword, Din's Fire and the tunic, and an
owned Kokiri Sword is collected without the hold-up (BBender: "this i believe is normal behavior").

| Location (type Freestanding) | Holds | Build type | BBender's result |
|---|---|---|---|
| Kak Impas House Freestanding PoH | Kokiri Sword | equipment | passes |
| LLR Freestanding PoH | Din's Fire | native_get | passes |
| GV Waterfall Freestanding PoH | Light Arrows | item | passes on the second pickup, see the finding |
| DMT Freestanding PoH | Goron Tunic | native tunic | passes |
| GV Crate Freestanding PoH | Nothing | custom | not a floor row: a chest in the remake ("contained nothing", looked normal) |

- **Finding, GV Waterfall Freestanding PoH (vanilla actor `Obj_GerudoValley_Heart_Piece`):** the first pickup
  played no hold-up. BBender then loaded his earlier save (made at Lon Lon Ranch): the arrows were at the spot
  again, as they should be. He saved there, went to the title and loaded: the arrows were gone without a pickup.
  Read by Claude from the run's save (`runs/wp17-user/.../slot_00/progress.sav`): the location's key
  16129198288828948135 is not set and `IsGet.Item_Arrow_Light` is false, so the game counted no pickup; the object
  was not at its place. After a map change (Death Mountain Trail and back) the arrows were there again and the
  pickup played the hold-up. So a generated pickup at this spot can be missing after loading a save made next to
  it, and returns with a map change. Not looked into yet (after the runs); it concerns every generated pickup at
  this spot, phase 1's included. Phase 1 knows the class: the song pickup that fell at the waterfall ledge until
  its origin was raised.
- Claude's mistake: `GV Crate Freestanding PoH` is a chest in the remake, so "Nothing" at a heart piece is still
  unplayed. Seed WP18 puts it at `Kak Impas House Freestanding PoH`.

**Part 2, boss hearts (seed WP18, base 8503; each row loads a library save in front of the boss's blue warp).**

| Location | Type | Holds | Build type | Save | BBender's result |
|---|---|---|---|---|---|
| Deku Tree Queen Gohma Heart | BossHeart | Lens of Truth | equipment | child-deku-tree-gohma-beaten | passes |
| Kak Impas House Freestanding PoH | Freestanding | Nothing | custom | same launch | passes |
| Dodongos Cavern King Dodongo Heart | BossHeart | Ice Arrows | item | child-dodongos-cavern-king-dodongo-beaten | passes (2026-12-04) |
| Jabu Jabus Belly Barinade Heart | BossHeart | Nayru's Love | native_get | child-jabu-jabu-barinade-beaten | passes, Great Fairy sound (2026-12-04) |
| Forest Temple Phantom Ganon Heart | BossHeart | Zora Tunic | native tunic | adult-forest-temple-phantom-ganon-beaten | passes, "walked into it" (2026-12-04) |
| Fire Temple Volvagia Heart | BossHeart | Kareem's Morph Ball | custom | adult-fire-temple-volvagia-beaten | passes (2026-12-04) |
| LW Target in Woods | Gift | Nothing | custom | child-lost-woods-target-stump | passes (2026-12-04) |

The pass criteria Claude gave for each boss row: the model in place of the heart container, taken with the pick-up
button and held up with its text (the tunic: by touch), the item in the inventory (the custom items: nothing
received, the text naming the player and item), and the blue warp still working. For the gift: the scene as usual,
the letter held up, the text "Nothing", no bigger seed bag, no second gift. Runs `wp18b` to `wp18f`, each log with
its `mods: ... <- runs/wp18?-mods` lines. **Collected-item persistence (save, title and load)** was played at one
of these rows (run `wp18g`, 2026-12-04, King Dodongo's room again: Ice Arrows picked up, save, title, load;
the arrows kept, the pickup gone; BBender: "12 passes") and at no other row of WP17 and WP18. It was played
at every Rupee row of WP13. All five WP14 grants passed; save/title/load confirmed the four floor spots stayed
empty, not the gift's persistence. WP17's save beside the uncollected waterfall item is a separate observation.

**Looked into the GV waterfall finding (Claude, read-only from the 1.1.1 dump, 2026-12-03; nothing changed yet).**

- The placement is ordinary (`GerudoValley_{Child,Adult}_Static`, Hash 16129198288828948135, Translate
  4.85 / 59.16 / -78.16, no parameters). `Obj_GerudoValley_Heart_Piece` is `Obj_Heart_Piece` with one change:
  its `LiftableRef` is empty (`$parent` `Obj_Heart_Piece`, 46 pack members against the same list).
- The audit of the song-drops work (`ootr/work/ocarina-qa/f1b/audit.py`, bounding boxes, coarse) puts this origin
  inside the boxes of `Land_GerudoValley_SmallShrine_A_01` and `_B_01`, with and without the 0.3 m floor lift
  (local Y -0.64 and -0.34 in `_A_01`); without the lift also `Land_GerudoValley_Cliff_K_03`. The same record
  named this spot as open: "Gerudo Valley's `SmallShrine`, which may need a larger lift"
  (`plans/ocarina-song-drops-everywhere.md`, 18 F1-b).
- Known from F1-b: the generated pickups stand on the `Obj_Arrow_Fire` body, which collides with everything
  (layer Object, mass 25); the game's heart piece hits only the player (`HitOnlyPlayer`, mass 1200). A body that
  starts inside or against a prop can be pushed away.
- Working explanation, unverified: walking in, the shrine is loaded before the pickup and the pickup rests on it;
  loading a save made beside it, the order differs and the body is lost, until a map change places it again.
  The first pickup without a hold-up is not explained by this.
- Options, for BBender and Kareem (nothing chosen): (a) keep generated pickups away from this one location until
  it is solved; (b) give the generated pickups a body that hits only the player, as the heart piece's does, which
  changes every generated pickup and needs its own played rows; (c) a larger lift for this location, to be tried
  in game. It is phase 1 behaviour as much as phase 2's: the Boomerang, the Hammer, the ocarinas and the songs
  are admitted at heart pieces already.

**Suites on the phase 2 head (uncommitted, on `1e3c1ad`), 2026-12-03:** `ruff format --check` and `ruff check`
clean; `uv run pytest -q`: 6197 passed, 1031 skipped. `pytest -m dump` on the 1.1.1 dump: 955 passed, 68 skipped and
3 errors, all `tests/test_event_items_working_set_dump.py` (`romfs folder is missing
Pack/Actor/Item_Clawshot_AP.pack.zs`): `pickup_builder.generated_actors` listed the custom items, whose packs the
seed makes itself. Fixed (the custom items are left out, `tests/test_custom_pickups.py`); that file rerun alone:
3 passed. The whole dump suite was not run again after the fix.

### Admissions after the third run (plan 10.6), 2026-12-04

Claude's, on BBender's choice of 2026-12-03 (one played row per build type); pending until he confirms.

- **The fifteen items are admitted at `Freestanding` and `BossHeart` too.** The item played at a row cites it
  (`BBender, WP17 PASS` / `WP18 PASS`); the others of its build type are admitted as `inferred from` that row
  (W8, spec 6.5), and say so in the table:

  | Build type | Items | Heart piece row | Boss heart row |
  |---|---|---|---|
  | `equipment` | Iron Boots, Hover Boots, Mirror Shield, Kokiri Sword, Biggoron Sword, Lens of Truth | Kokiri Sword, Impa's house | Lens of Truth, Gohma |
  | `item` | Stone of Agony, Ice Arrows, Light Arrows | Light Arrows, GV waterfall (with the finding); also Kareem's Hammer row WP-H | Ice Arrows, King Dodongo |
  | `native_get` | Din's Fire, Farore's Wind, Nayru's Love, Double Defense | Din's Fire, Lon Lon Ranch | Nayru's Love, Barinade |
  | the game's own tunic | Goron Tunic, Zora Tunic | Goron Tunic, Death Mountain Trail | Zora Tunic, Phantom Ganon |

- **The custom items are admitted at all four kinds, each on its own row:** "Nothing" at `Freestanding` (WP18,
  Impa's house) and `Gift` (WP18, Lost Woods target) in addition to WP14's `BossHeart` and `Rupee`; another
  player's item at `BossHeart` (WP18, Volvagia) in addition to WP14's `Freestanding`, `Rupee` and `Gift`.
- **Consequences:** seeds with Freestanding or BossHeart shuffle now build the thirteen phase 2 packs as seeds with
  Rupee shuffle do (W18). With songs anywhere both ceilings are 38 entries including customs; with songs on lessons
  they are 26. Wider effective palettes change the settings string and can move placements when new entrants are
  in the pool, not because of palette iteration order. Through W46 the held gift items may now also go to heart
  pieces and boss hearts. Gift-only settings can also change effective hold metadata without moving solo placements.
- **The light arrows' heart-piece row is the GV waterfall's**, where the finding was made. The build type `item` is
  admitted at `Freestanding` all the same: the Megaton Hammer, of the same build type, passed at Impa's house
  (Kareem, WP-H), and the finding is about the place, not the item (see "Looked into the GV waterfall finding").
  The location itself is left as it is. **BBender, 2026-12-04:** the finding and the other open points are to be
  tested in a future pull request; he thinks it came from how he loaded saves in that run (his assessment, not
  verified). The help text does not name it.
  **BBender, later the same day:** the first report above is the correct sequence (arrows present after loading
  the earlier save; gone after a save, title and load made next to them; back after a change of area: "the load
  fixed it"). A shorter account he gave in between is dropped at his word. To be tested in the future pull request
  with that sequence written down step by step, at this spot and at one other heart piece.
- **Help texts** (`app/settings.toml`, `BossHeart` and `Freestanding`): now name the phase 2 items, which of them
  were played there. The wording is Claude's proposal.
- The frozen expectations of the tests follow (`tests/test_pickup_table.py`, `test_pickup_builder.py`,
  `test_pickup_builder_p2.py`, `test_custom_pickups.py`, `test_custom_placements.py`); a new test pins that every
  build type has a played row at a heart piece and at a boss heart.

**Suites on the final phase 2 state, 2026-12-04:** `ruff format --check` and `ruff check` clean. `uv run pytest -q`:
a first run gave 6239 passed, 1031 skipped, 3 failed: two expectations of the earlier state
(`tests/test_floor_ocarinas_songs.py`: the native palette now holds the two tunics; `tests/test_world_pickup_items.py`:
the Iron Boots' pickup is admitted now, the case uses the Fire Arrows' instead) and
`test_the_table_is_loaded_once_and_is_deterministic`, which failed because Claude edited the table while the suite
ran. After the two updates: **6243 passed, 1031 skipped**. The dump suite was not run on this state (BBender,
2026-12-04: "dont run the dump suite, kareem will do that anyway"); its last run is the one recorded above, before
the admissions at heart pieces and boss hearts.

**Rebase onto main `f8daa66` (release 0.3.4), 2026-12-04 (Claude):** pull request 44 was merged on 2026-12-04, so
phase 2 targets `main`, not the phase 1 branch. The three phase 2 commits were rebased onto it; one conflict, in
this file (the maintainer note at its end and the phase 2 section: both kept). On the rebased head: ruff format and
lint clean, `uv run pytest -q`: **6563 passed, 1054 skipped**. The dump suite was not run on it.

### Who decides how a floor pickup is collected: principle agreed, behaviour open for phase 3 (2026-12-04)

Asked by BBender; looked into by Claude, read-only (code, world data and this record; nothing run in game, nothing
changed). The state is at the end of this section; two statements of the first version were wrong and are
corrected in place.

- **What is so today.** At heart pieces, boss hearts and rupees the item decides. Played: both tunics are
  collected by walking into them, the generated pickups (Boomerang, Hammer, ocarinas, songs, the phase 2 items)
  with the pick-up button (WP13, WP17, WP18). (Corrected 2026-12-04: the first version said all of the game's own
  floor actors, heart pieces and heart containers included, are collected by touch. That was assumed, not looked
  up, and the data says otherwise; see "First read of the data" below.) At Gold
  Skulltulas and the floor small keys the location decides: every reward keeps the source's mechanism. The token
  writer sets touch collection on each reward's pouch (`patch/tokens.py`, `POLICY`: `DefaultAutoGet`), and Kareem
  played a Boomerang fetch from a high source (ranch tower, Hylian Shield, 2026-11-14).
- **Why.** No decision chose the difference. It follows from W6 (Claude, accepted by BBender) and W38 (Claude); the
  phase 2 close left it as it is ("they are the game's own floor actors"). No decision of Kareem's on the tunics'
  collection was found.
- **Where logic may depend on it: no shuffled check today (corrected 2026-12-04, Claude).** The first version of
  this point, and the comment on pull request 45, named four rules that count on a Boomerang fetch. That was read
  from the ported base rules without the remake's overrides, and it is wrong for the seeds we build:
  `Kak Windmill Freestanding PoH` and `Graveyard Freestanding PoH` have had no Boomerang branch since round 20
  (`world/remake/ranged_pickups.toml`: the game's heart piece cannot be carried by the Boomerang); the Ice Cavern
  ledge rupees are not in the remake (`n64_only`, `world/remake/child_ice_cavern.toml`); the Lost Woods underwater
  rupees have no census location (Kareem pointed this out). None of the 109 rupee rules names the Boomerang or the
  Hookshot as a fetch (`world/remake/rupee_routes.toml`; the three Longshot rules use a post to get there). What
  stays true: the game's own rupees can be carried by the Boomerang and its heart pieces cannot (round 20 audit),
  and whether a generated pickup can be fetched has not been played. A related record: in river current the player
  holds position and presses the button (r24-rupees, B3).
- **Proposal (BBender's idea, Claude's wording).** The location type decides collection everywhere: touch and fetch
  as the game's own pickup at that spot. The item decides only its model, effects, get pose and grant. Not checked:
  whether the pouch field the token writer sets is enough on the arrow body. It would need one played row per floor
  type and one Boomerang fetch of a generated pickup at a rupee spot. The body question of the GV waterfall finding (option b: a body that
  hits only the player) points the same way and could be decided with it.
- **Questions put to Kareem (pull request 45):**
  1. Should the location type decide collection everywhere, the item only model, effects and grant?
  2. If yes: touch for every item, major items with the full hold-up included, or the button kept somewhere on
     purpose?
  3. Until it is built and played: keep generated pickups out of the spots whose rule needs a Boomerang fetch, or
     first play one to see whether the fetch already works?
  4. Its own pull request after phase 2, together with the GV waterfall body question?
- **Kareem's answers (Discord, 2026-12-04, passed on by BBender; their meaning, not his words):**
  1. Yes: the location type decides how a pickup is collected.
  2. Touch everywhere, and major items keep the full hold-up. He also asked whether it can be set per location:
     the underwater rupee spots should be touch whatever item lies there. Claude's reading: with touch at every
     floor type that wish is already met, and per location would only matter if touch everywhere turns out not to
     work. To confirm with him if it comes to that.
  3. No direct answer to "hold back or play first". He noted that the Lost Woods underwater rupees are not in the
     remake, or not shuffled yet; with the correction above no shuffled check needs a fetch, so nothing is held
     back.
  4. Yes: its own pull request after phase 2, together with the GV waterfall body question.
- **First read of the data (Claude, 2026-12-04; 1.1.1 dump, read-only, script outside the repository; nothing
  played for it).** Each pickup actor's attention sender, pouch component, lift reference and body, with their
  parent chains:

  | Actor | Attention sender | Pouch `DefaultAutoGet` | Lift reference (Boomerang, Hookshot) | Body collides with |
  |---|---|---|---|---|
  | `Obj_Heart_Piece`, `Obj_GerudoValley_Heart_Piece` | `PickUpItem` | not set | empty | player only |
  | `Obj_Heart_Container` | `PickUpItem_Heart_Container` | not set | empty | player only |
  | `Obj_Rupee_Green` to `_Purple` | `AutoPickUpItem` | true | set, with a hook position | ground and objects |
  | `Obj_Token_Gold` | `AutoPickUpItemLockOn_Token_Gold` | true | set, with a hook position | no mask given |
  | `Obj_Dungeon_SmallKey`, Fortress keys | `AutoPickUpItem` | true | set, with a hook position | ground and objects |
  | `Obj_Shield_Deku`, `Obj_Shield_Hylian`, `Obj_Armor_Goron` | `AutoPickUpItem` | true | set, with a hook position | ground and objects |
  | `Obj_Arrow_Fire` (the generated pickups' body) | `PickUpItem` | not set | set, with a hook position | no mask given |

  The two played cases fit it: the tunics (`AutoPickUpItem`, `DefaultAutoGet`) are touch, the arrow body
  (`PickUpItem`, no `DefaultAutoGet`) needs the button. So, as an inference from the data, **the game's own heart
  pieces and heart containers are taken with the pick-up button, its rupees, tokens and keys by touch.** If so, a
  generated pickup already behaves as the game does at a heart piece and a boss heart and differs at a rupee
  spot, and the game's own shields, tunics and rupees differ when they lie at a heart piece or a boss heart. Not
  looked at yet: chests, shop slots, scrubs and gifts (no pickup actor), `Obj_Armor_Zora`, and whether the
  generated pack keeps the arrow's lift reference. Phase 3 completes this and has it played.
- **State (BBender, 2026-12-04; Kareem agrees with this approach, passed on by BBender):** the principle stands
  (W48). What each location type's behaviour is stays open. Phase 3 first looks into the game's own behaviour for
  every kind of check (plan task 23), then it is decided there; BBender leans to keeping the game's own behaviour
  at each location type. Kareem's "touch everywhere" (answer 2) was given on the wrong statement above and is
  withdrawn; his wish for touch at underwater rupee spots is what the game does at rupees by this data. Answer 4
  (a pull request of its own) is replaced: the work is part of phase 3. Nothing in phase 2 changes for it.
- **What it touches later (plan):** the behaviour is decided before the bundle and bottle rows are played (12,
  13); the tier-picking step must run however the location type collects (15, 16); the token's own contract moves
  into the table unchanged (17); a pot adapter declares its own (18); newly linked floor rows declare theirs (22).

## Phase 3

Branch `feature/world-pickups-p3`, off the phase 2 head `cff9b5e` (BBender, 2026-12-04: branch off phase 2 for now,
rebase once phase 2 is merged into `main`). It starts with plan task 23 (W48).

### How each kind of check is collected: the game and a shuffled seed today (plan 23.1, 23.2), 2026-12-04

Read by two Claude subagents for Claude, read-only: one from the 1.1.1 dump with printed values (scripts and the
full print outside the repository, `wp-collection-research/`, rerun with `run_all.py` from the repository root),
one from the code and this record. Nothing was played for it and nothing in the repository changed. "Read" below
is a printed value or a cited line; "inferred" is marked.

**How the values were read.** Each actor's parameter file is followed down its `$parent` chain; members missing
from the actor's own pack come from `Pack/ResidentCommon.pack.zs`. Collision masks are decoded with the layer
tables of `Phive/Config/PhiveConfig.byml` (bootup pack). The masks named below: `HitToBlockable` (objects, ground,
player and characters; not water), `HitOnlyGroundAndObject` (objects, ground, water and fluid; not the player),
`HitOnlyPlayer` (the player only).

**The two attention senders do not say "button" or "touch".** `PickUpItem` (client `Item_Catch`) and
`AutoPickUpItem` (client `Auto_Item_Catch`) both have attention type Action and action type Take. They differ only
in their area checks: a 120 degree fan of 1.2 m against a 180 degree fan of 0.7 m (adult) or 0.6 m (child), doubled
in water, with a blackboard check `IsEnableAttention`. The only field that literally says automatic is the pouch
component's `DefaultAutoGet`. On every pickup of the table below the sender and `DefaultAutoGet` agree, so the
data cannot say which of the two makes a pickup touch. They disagree on four actors no check uses as a floor
pickup: `Obj_Ocarina_Time` and `Obj_MiniGame_SmallKey` (auto sender, no `DefaultAutoGet`), `Obj_Heart_InWater` and
`Obj_Bottle_Letter` (a `PickUpItem_InWater*` sender, `DefaultAutoGet` set).

**Fetching.** The Boomerang (`LifterParam/Item_Boomerang`) and the Hookshot's hook (`Shootable_Hook`, inherited by
the Longshot's) carry an actor through its lift reference; the hook uses the lift's `Shootable_Hook` position.
Inferred: an actor with an empty lift reference cannot be fetched (played for the heart piece and the Boomerang,
BBender 2026-11-20).

| Kind of check | Actor | The game collects it | Attention sender | Pouch (`DefaultAutoGet`, get events) | Boomerang, Hookshot | Body |
|---|---|---|---|---|---|---|
| Chest | `Obj_TBox_*` | open (read) | `Obj_TBox`, action OpenTreasureBox | none; the opening flow grants | no lift | `HitToBlockable`, mass 10000 |
| Treasure Chest Game box, reward | `Obj_HrlCity_Shop_TBox_A_01`, `_A_02` | open (read) | own senders, OpenTreasureBox | as chest | no lift | as chest |
| Gold Skulltula | drops `Obj_Token_Gold` (drop table, count 1) | touch (inferred) | `AutoPickUpItemLockOn_Token_Gold` (parent `AutoPickUpItem`, 0.65 m) | set; `PlayGetEventManyTimes`; get type Medium | both (played, round 15) | contact `HitToBlockable`; rigid body small object, no mask, kinematic |
| Floor heart piece | `Obj_Heart_Piece`, `Obj_GerudoValley_Heart_Piece` | pick-up button (inferred) | `PickUpItem` | not set; `PlayGetEventManyTimes`; Medium; performer `PouchContentUtuwa` | neither: lift empty | contact `HitToBlockable`; rigid body `HitOnlyPlayer`, kinematic, mass 1200; its AI changes the mask at run time |
| Boss heart container | `Obj_Heart_Container` | pick-up button (inferred) | `PickUpItem_Heart_Container` (0.75 m; no attention type on its chain) | not set; `PlayGetEventManyTimes`; get type Heart | neither: lift empty | as heart piece; no sensor |
| Rupee | `Obj_Rupee_Green` to `_Gold` | touch (inferred) | `AutoPickUpItem` | set; `IsPlayGetEventPouchMax`; performer `PouchContent_PickUpItem_EnableWarp` | both (Boomerang played, round 20) | `HitOnlyGroundAndObject`, small object, dynamic |
| Dungeon floor small key, Fortress keys | `Obj_Dungeon_SmallKey`, `..._GerudoFortress_01` to `_04` | touch (inferred) | `AutoPickUpItem` (from `Obj_Item_Base`) | set; `PlayGetEventManyTimes`; Large; `..._EnableWarp` | both | `HitOnlyGroundAndObject`, small object, dynamic |
| Shop slot | `Shop_*` | talk, then buy (read) | none on the slot; the shopkeeper's Talk | the slot holds the item's pouch | no lift | `HitToBlockable`, kinematic |
| Deku scrub | `Enemy_Scrub_Business` | talk, then the sale flow (read) | Talk | granted by the flow | none | none |
| NPC gift, song, cutscene gift | none: an event flow step (104, 26, 26 in the census scan) | event (read) | none | granted by the flow | none | none |
| Shields, tunics (W6 palette) | `Obj_Shield_Deku`, `_Hylian`, `Obj_Armor_Goron`, `_Zora` | touch (tunics played, WP13, WP17, WP18) | `AutoPickUpItem` (from `Obj_Item_Base`) | set (`AutoPickShield`, `ArmorDefault`); Large | both | `HitOnlyGroundAndObject`, small object, dynamic |
| Ammo and refill drops | `Obj_ArrowBundle_*`, `Obj_Bomb`, `Obj_Bombchu`, `Obj_DekuNut`, `Obj_DekuSeed`, `Obj_DekuStick`, `Obj_Heart`, `Obj_MagicJar_*` | touch (inferred) | `AutoPickUpItem` | set **at the `Obj_` level**, not the `Item_` level; `IsPlayGetEventPouchMax` (not `Obj_Bombchu`) | both | `HitOnlyGroundAndObject`, small object, dynamic |
| The generated pickups' body | `Obj_Arrow_Fire` | pick-up button (played: WP13, WP17, WP18) | `PickUpItem` | none of the three; Large | both by the data (lift `Obj_Item_Arrow_Fire` with a hook position); not played | contact `HitToBlockable`; rigid body object layer, no mask, kinematic, mass 25 |

**The first read above, checked.** Its rows hold, with these corrections: "player only" for the hearts is the
rigid body's mask, the contact mask is `HitToBlockable`; "no mask given" for the token and the arrow is the rigid
body, their contact mask is `HitToBlockable` too; `Obj_Armor_Zora` reads as the Goron tunic. That the game's heart
piece and heart container need the button stays an inference: they share the played arrow body's sender and its
missing `DefaultAutoGet`, nothing more. (The rupee round had read the same, `plans/rounds/r24-rupees.md` "Heart
Piece ... A attention".)

**A generated pickup (read from `patch/pickup_builder.py`, printed for all 29 built in memory).** It keeps every
arrow component but the three dropped ones, so its attention sender, lift reference, body and event performer are
the arrow's (116 of 116 references equal). Its pouch member's parent is the **item's** own pouch member, not the
arrow's, with only the get type written; none of the 29, and not the letter the custom items use, carries
`DefaultAutoGet` or either get-event field. So today the item also decides `DefaultAutoGet`, and a phase 3 bundle
built from an `Item_` pouch would not carry it, one built from the `Obj_` pack would (inferred; bundles are refused
today).

**What a shuffled seed does today, against the game at that spot.**

| Location type | What lies there | Collected today | Evidence | Against the game there |
|---|---|---|---|---|
| Freestanding (heart piece) | heart container | button (inferred) | data | same |
| | shields, red rupee, tunics | touch | WP17 (Goron Tunic); shields: mode not recorded | **differs**: touch, can be fetched, other body |
| | generated and custom pickups | button | WP17, WP14, WP18, WP-L, WP-K, WP-H, F1, G1 | same button; **differs**: can be fetched by the data, other body (the GV waterfall finding) |
| BossHeart | heart piece | button (inferred) | data | same |
| | shields, red rupee, tunics | touch | WP18 (Zora Tunic) | **differs**, as above |
| | generated and custom pickups | button | WP18, WP14, WP-B1, WP-B4 | same button; **differs** in fetch and body |
| Rupee | other colours, shields, tunics | touch | WP13 (tunics) | same |
| | heart piece, heart container | button (inferred; in current "A fights it and B picks up", r24 B3) | data | **differs**: button, cannot be fetched |
| | generated and custom pickups | button | WP13, WP14, WP-R1, WP-R2, WP-R4 | **differs**: button |
| Token | any reward (wrapper `Obj_GoldSkulltulaDrop_<donor>`) | touch, fetched (Kareem, Hylian Shield, ranch tower) | `patch/tokens.py` `compose`, `POLICY` | same: the token's mechanism for every reward |
| Floor small key (Well), Fortress keys | the red rupee as the only reward | touch (inferred; the played rows do not name the mode) | `patch/floor_keys.py`, `patch/jail_keys.py` | same: the key's mechanism |
| Chest, shop, scrub, gift, song, cutscene gift | no floor pickup | open, buy, talk, event | their writers | same |

The Treasure Chest Game is not shuffled (D17). Played rows that do not name the collection mode: the shields and
the red rupee at the floor types, the hearts at rupee spots, both key donors, the token rewards.

**Where the collection fields live (read from the code).** All of them (attention sender, lift reference, body,
pouch fields, registry rows) are in the actor's pack and rows, keyed by the actor name and shared by every
placement of the item. A placement carries only the actor name and its height (`drops.place`; "lift" in the code
and the table is that 0.3 m height offset, not the carry). So one actor per item cannot serve two contracts:
different behaviour by location type needs an actor per item and contract, as plan 23.6 foresees and as the token
wrapper, the floor key actor and the Fortress key packs already do. The token and Fortress key writers put the
three pouch fields (`POLICY`) only on bodies whose sender is already the auto one; no code sets them on a
`PickUpItem` body, so whether the pouch fields alone make the arrow body touch is unknown. Putting them on the
shared song or ocarina pack would change the token output (the token writer would stop writing its derived pouch).

**Code against plan and spec.**

1. The spec's design has one representation per item, used at every floor type, and the adapter owning how the
   spot is collected. In the code the adapters change only the actor name and the height, so W48 with different
   contracts needs the second actor per contract (23.6).
2. A23.5 has the loader refuse a location type without a contract. The table's types today are BossHeart,
   Freestanding, Rupee and Gift; Gift has no pickup, and the plan does not say what it declares (Claude's
   proposal: `event`). Token is not a table type until phase 6 (17.6).

**What only a played run can settle (for 23.3).**

1. Button at one heart piece and one boss heart container; touch at one rupee and one Skulltula token.
2. Which of the two, sender or `DefaultAutoGet`, makes a pickup touch (decides how a touch contract is built on a
   generated pickup).
3. A Boomerang and a Hookshot fetch of a generated pickup, and whether the fetched pickup is then collected by
   itself or still needs the button; the Hookshot on a game heart piece.
4. Full pouch and missing container at a touch pickup (12.7, 13.3).
5. The effective collision of the arrow body (no rigid body mask) against the heart piece's (`HitOnlyPlayer`,
   changed by its AI), for the GV waterfall question (23.7).

### Probe run WP19: what makes a generated pickup touch, and the Boomerang fetch (plan 23.3), 2026-12-04

A probe, not an admission. Seed and tool outside the repository (`world-pickups/seeds/WP19`,
`tools/wp_probe_seed_p3.py`, built by a Claude subagent; only the seed's copy of the source is changed). Four
generated pickups at Kokiri Forest rupee spots, all on the arrow body with the Large get and the arrow's lift
reference, differing only in the two candidates: the pouch's three fields of the token writer's `POLICY`
(`DefaultAutoGet`, `PlayGetEventManyTimes`, `IsPlayGetEventPouchMax`) and the attention sender (the rupee's
`AutoPickUpItem`, copied into the pack with its two clients). New game, Longshot v3.2.0; the four packs, the
Kokiri placement file and `PouchActorInfo` loaded from the seed (`mods:` lines in the run log). Played by BBender.

| Row | Pickup | Pouch fields | Sender | Result (BBender) |
|---|---|---|---|---|
| R | native blue rupee (reference) | game's | game's | collected by touch |
| P0 | Megaton Hammer, unchanged | none | `PickUpItem` | the Boomerang carried it back and it was collected normally; in a second new game: not collected by walking in, collected with the button |
| P1 | Ice Arrows | all three | `PickUpItem` | collected by walking in; no button prompt seen before |
| P2 | Lens of Truth | none | `AutoPickUpItem` | not collected by walking in; button prompt shown; normal pickup with the button |
| P3 | Kokiri Sword | all three | `AutoPickUpItem` | collected by walking in; fanfare and text, but **Link did not hold the sword up and it was not visible during the fanfare** |

Leave and return and save, title, continue: passed for all spots. The flags were not read through the bridge (it
gave no sample in 5 s when asked after the run); the result rests on what BBender saw.

What it shows: **the pouch fields make a pickup touch, the sender does not** (P1 against P2). The sender decides
the prompt. A generated pickup **can be fetched with the Boomerang** and is then collected. Not separated: which of
the three pouch fields is needed (`DefaultAutoGet` by its name; inferred). Open: P3's missing hold-up, which is
either the two changes together or the Kokiri Sword under touch (its button row WP17 held it up); and whether
P1's get was the full hold-up (asked). Not covered: the Hookshot (child seed).

BBender's answers the same day: P1's get was the normal hold-up; P0's Hammer was collected by itself when the
Boomerang arrived with it. So touch with the full get works with the pouch fields alone on the arrow body (P1),
and P3's missing hold-up is not explained by the pouch fields.

**The game's own heart container (row H, run `wp19b`: the WP19 seed, where BossHeart is not shuffled, from the
save `child-deku-tree-gohma-beaten`; BBender):** not collected by walking in, collected with the pick-up button.
The inference of the first read holds for the heart container.

**The game's own heart piece (row HP, run `wp19c`: the WP19 seed, Freestanding not shuffled, from the save
`child-kakariko-anju-last-cucco`, the heart piece in Impa's cow pen; BBender):** not collected by walking in,
collected with the pick-up button. **Skulltula tokens:** collected by touch (BBender, from his own play, not a
row of this run). With row R (rupee, touch) the four cases of plan 23.3 are answered: the game's heart piece
and heart container take the button, its rupees and tokens are touch. Still open from 23.3: the Hookshot on a
game heart piece and on a generated pickup (needs an adult save).

### Decision: the behaviour of each location type (plan 23.4), 2026-12-04

Put to BBender by Claude with the list above and the rows of WP19, H and HP; decided by BBender. Not yet put to
Kareem, who agreed to the principle and the approach (W48) but has not seen these four answers.

| # | Decision | Proposed by |
|---|---|---|
| W49 | **Each location type has the game's own behaviour.** Freestanding and BossHeart: the pick-up button. Rupee: touch, with the full hold-up kept (W10). Gift has no pickup; its contract is `event` (Claude's proposal, confirmed by BBender 2026-12-04; it says only how the item is collected, not which model an event shows). Token and the key sources keep their own mechanism and enter the table in phase 6 (17.6). | Options by Claude; BBender chose (his leaning of W48) |
| W50 | **The game's own floor actors (W6) follow the location type too**, as a variant actor per native item and contract where the item's own behaviour is not the contract (shields, tunics and the red rupee at heart spots; heart piece and heart container at rupee spots). Each variant needs its own played row; one whose row fails stays a recorded limit. | Options by Claude; BBender chose |
| W51 | **Fetching follows the location type**: a pickup at Freestanding or BossHeart cannot be fetched with the Boomerang or the Hookshot, as the game's hearts cannot; a pickup at a rupee spot can. So the heart-spot packs of every admitted generated pickup change as well (their lift reference goes) and are replayed (23.9). Claude had recommended leaving them fetchable. | BBender |
| W52 | **The GV waterfall finding is reproduced first** (the written sequence, there and at one other heart piece, in the next run list); the body is decided with that result (23.7). | Claude, accepted by BBender |

What follows for the build (Claude): the contract is `collect` (`button`, `touch` or `event`) and `fetch` (yes or
no) under `[location_types.<Kind>]`. A generated item gets one actor per contract, named from the item and the
contract; the adapters pick the actor by location type. Touch is the three pouch fields on the pickup's own pouch
member (WP19 P1); no fetch is an empty lift reference, as the game's hearts write it (not yet played on a
generated pickup). How a native item's variant is made is probed before it is built (run WP20).

### The collection contract in the table and the builder (plan 23.5, 23.6 for generated pickups), 2026-12-04

Built by a Claude subagent on Claude's brief, reviewed by Claude; uncommitted until BBender confirms. Not played
yet (23.9); the mechanisms are those of WP19 P1 (touch) and of the game's hearts (empty lift reference, probed
on a generated pickup in run WP20, row N1).

- **Table.** Each `[location_types.<Kind>]` states `collection = { collect, fetch, evidence }`: BossHeart and
  Freestanding `button`, no fetch (rows H and HP); Rupee `touch`, fetch (rows R and P1); Gift `event`. The loader
  refuses a type without one, an unknown `collect`, a `fetch` that is not a boolean, `event` with fetch, missing
  evidence and unknown keys. No item entry and no builder option names a collection behaviour (keys closed, tested).
- **One actor per item and contract.** The (button, no fetch) actor keeps today's name; another contract appends a
  suffix made from the contract alone: `_Touch`, `_Fetch`, `_TouchFetch` (so a rupee spot shows
  `Obj_Clawshot_Item_Hammer_TouchFetch`; another player's item `Obj_Clawshot_AP_007_TouchFetch`). The naming is
  the subagent's proposal on Claude's rule. An item's actors share one glow user, so no effect entries are added.
- **Builder.** The contract reaches `pickup_pack` as the location type's data. Touch writes the three `POLICY`
  fields on the pickup's own pouch member, the sender stays the arrow's; no fetch writes `LiftableRef = ""` at the
  pickup's own level, the arrow's lift member staying in the pack unreferenced. Everything else is byte-identical
  between an item's contracts (tested). A button pickup is refused when the item's pouch chain already sets
  `DefaultAutoGet`. Packs follow settings (W18): only the contracts of the shuffled kinds that admit the item are
  built, plus the plain actor as the Skulltula donor of songs and ocarinas.
- **Adapters.** Freestanding, BossHeart and Rupee write their kind's actor (`Table.world_actor(entry, kind)`) and
  refuse another contract's, naming the item, the kind and both contracts. The 0.3 m height offset applies to
  every generated actor.
- **Token output unchanged.** The token writer takes identity, display and pouch from its donor, never the lift
  reference, and writes its own derived pouch only when the donor's lacks the fields; with the plain actor as
  donor its output is byte-identical (tested with the donor's lift reference set and empty).
- **The game's own floor actors are unchanged for now** (W50): a seam in `Table.world_actor` waits for run WP20.
- **Differences in a seed's output (2.2 again, 23.8), all intended:** every generated pickup's heart-spot pack has
  an empty lift reference; every Rupee placement of a generated pickup names its `_TouchFetch` actor, whose pack
  and three registry rows are new. With every in-scope shuffle off nothing changes. Not yet shown on the output
  oracle.
- **Changed test expectations:** the Rupee names (`test_pickup_table`, `test_custom_placements`, `test_rupees`,
  `test_world_pickup_items`, `test_pickup_table_writers`), the empty lift reference in the expected components
  (`test_pickup_builder`, `test_ocarina_pickup`, `test_songs`), `collection` in the synthetic tables. New:
  `tests/test_pickup_contracts.py` (67 cases).
- **Help texts** (`app/settings.toml`, `docs/settings.md`): how a pickup is collected at heart pieces, boss hearts
  and rupee spots. The wording is the subagent's proposal, not yet confirmed by BBender.
- **Suites:** ruff format and lint clean; `uv run --with pytest-xdist pytest -n auto -q`: **6643 passed, 1054
  skipped**. The dump suite was not run. Not checked against the dump: that the closure check accepts the arrow's
  unreferenced lift member (WP20's N1 pack was built from the dump that way by the probe tool, not by this code).

### Probe run WP20: no fetch, the sword under touch, and variants of the game's own actors (W50), 2026-12-04

A probe, not an admission. Seed and tools outside the repository (`world-pickups/seeds/WP20`,
`tools/wp_probe_seed_wp20.py`, built by a Claude subagent from a clean export of `cff9b5e`; only the seed's copy
of the source is changed, `sheet.json` lists each change). Six pickups at Kokiri Forest rupee spots, the Boomerang
from Mido's chest. New game, Longshot v3.2.0; the six packs and the Kokiri placement file loaded from the seed
(`mods:` lines in the run log). Played by BBender; each row: the Boomerang first, then walking in, then the button.

| Row | Pickup | How it is made | Result (BBender) |
|---|---|---|---|
| N1 | Megaton Hammer | today's generated pickup with `LiftableRef = ""` | as expected: not carried by the Boomerang, collected with the button |
| N2 | Kokiri Sword | generated, the three pouch fields, sender unchanged (WP19's P1 variant) | as expected: touch, the sword held up and visible |
| N3 | Deku Shield | a leaf on the game's `Obj_Shield_Deku` (its body and sender), pouch `DefaultAutoGet` false, lift empty | as expected: button, not carried. **It has no hitbox** |
| N4 | Hylian Shield | the shared builder from `Obj_Shield_Hylian`'s own pack on the arrow body, pouch `DefaultAutoGet` false, lift empty | as expected: button, not carried. **It has a hitbox, like a heart pickup** |
| N5 | Piece of Heart | a leaf on the game's `Obj_Heart_Piece`, the three pouch fields, the green rupee's lift reference | as expected: carried by the Boomerang, touch, the heart piece's get |
| N6 | Heart Container | the same leaf on `Obj_Heart_Container` | touch as expected; **not carried by the Boomerang** |

Leave and return and save, title, continue: as expected for all six. The flags were not read through the bridge.

What it shows:

- An empty lift reference stops the fetch on a generated pickup (N1): W51's mechanism holds.
- WP19 P3's missing hold-up came from the swapped sender, not from the sword (N2). The builder keeps the arrow's
  sender.
- Both ways make a native shield a button pickup that cannot be fetched (N3, N4). They differ in the body: the
  wrapper keeps the shield's (`HitOnlyGroundAndObject`: the player walks through it), the generated one stands on
  the arrow body, which the player bumps into as into the game's hearts.
- The game's hearts become touch pickups with the pouch fields (N5, N6). The heart piece can then be fetched
  with the rupee's lift reference; the heart container cannot. A likely cause, read from the data and not
  verified: the heart container has no sensor at all, where the heart piece has a target sensor.

Decided by BBender on these rows, 2026-12-04 (options by Claude):

| # | Decision | Proposed by |
|---|---|---|
| W53 | **A native item away from its own kind is built on the generated body** (row N4's way): the shared builder makes it from the item's own floor pack, with its location type's contract, the 0.3 m height, the glow and the arrow body's hitbox. The wrapper on the game's own actor (N3) is not built. Only the Hylian Shield was probed; each other item needs its pack to build and its own played row. | Claude, accepted by BBender |
| W54 | **The Heart Container at rupee spots is tried on the generated body too**, since its wrapper is touch but cannot be fetched (N6). If that row fails, it is decided again. | BBender |

Claude's reading for the build: with W53 and W54 both hearts at rupee spots go through the shared builder as well
(touch, fetch), so no wrapper mechanism is built at all; the heart piece's wrapper (N5, passed) stays the
fallback if its generated row fails. To confirm with BBender with the run list.

### The game's own floor actors follow the location type (plan 23.6, W50, W53, W54), 2026-12-04

Built by a Claude subagent on Claude's brief; uncommitted until BBender confirms. Not played as built: the
mechanism is run WP20's row N4 (the repository's `Obj_Clawshot_Shield_Hylian` equals that row's pack after
renaming: 52 members, equal values).

- **Table.** A native item lists the location types where the game's own actor is used (`native_at`; the name is
  the subagent's proposal): the hearts at BossHeart and Freestanding, shields, tunics and the red rupee at Rupee.
  It names location types, never a behaviour (A23.5); the build reads the native pack and refuses when its own
  contract is not that of every `native_at` kind (checked against the dump for all seven: each reads as the table
  says). Everywhere else the item is a variant on the generated body, built by the shared builder from the item's
  own floor pack: `Obj_Clawshot_` + the world actor without `Obj_` + the contract suffix. Two builder blocks:
  `native_equipment` (as `equipment`) and `native_heart` (the heart's own animation on the arrow body's set, its
  own get type).
- **Builder.** A button pickup over a pouch chain that sets `DefaultAutoGet` writes `DefaultAutoGet: false` on its
  own pouch member (row N4), which replaces the refusal of the first step. Variants follow settings (W18) and get
  the 0.3 m height; the game's own actors do not. Token, floor key and Fortress key output is untouched.
- **Built from the dump (script outside the repository, `wp-collection-research/native-variants/`):**

  | Item | Variant | Reads back |
  |---|---|---|
  | Heart Container | `Obj_Clawshot_Heart_Container_TouchFetch` | touch, fetch; grant `Obj_Heart_Container`; get type Heart |
  | Piece of Heart | `Obj_Clawshot_Heart_Piece_TouchFetch` | touch, fetch; grant `Obj_Heart_Piece`; get type Medium |
  | Deku Shield, Hylian Shield | `Obj_Clawshot_Shield_Deku`, `_Hylian` | button, no fetch (explicit false, lift empty); grant `Weapon_Shield_*`; Large |
  | Goron Tunic | `Obj_Clawshot_Armor_Goron` | button, no fetch; grant `Armor_Adult_Goron`; Large |
  | Rupees (20) | none: refused, "a bundle, whose grant a world pickup would change" | stays the game's own actor everywhere |
  | Zora Tunic | none: refused, its pouch chain also names `Armor_Adult_Goron` | stays the game's own actor everywhere |

- **Remaining limits for now** (`NATIVE_LIMITS`): the red rupee and the Zora Tunic stay touch and fetchable at
  heart spots. The red rupee waits for bundle support (plan task 12). The Zora Tunic would build if the builder's
  check compared the pickup's actual grant instead of refusing every other actor its pouch chain names: open, for
  BBender.
- **Open, for BBender:** (1) the heart variants keep the game's get (Heart, Medium), not the Large get of W10;
  (2) they are granted through the arrow body's performer `PouchContent_PickUpItem`, where the game's hearts use
  `PouchContentUtuwa`; hearts at Skulltulas already go that way and raised the life meter (Kareem, rc.3), but at a
  rupee spot it needs its own row; (3) the heart piece variant plays on the arrow body's animation set.
- **Changed test expectations:** the frozen palettes, actor lists and lifted sets now hold the variants
  (`test_pickup_table`, `test_floor_ocarinas_songs`, `test_pickup_builder`); a shield at a heart spot and a heart
  piece at a rupee spot are their variants (`test_freestanding`, `test_drops`, `test_rupees`,
  `test_pickup_contracts`); the button-over-auto-get case expects the explicit false. New cases in
  `test_pickup_table` (resolution, about 15 loader refusals) and `test_pickup_contracts`.
- **Help texts** (subagent's proposal, not confirmed): everything at a heart piece or boss heart takes the button
  and cannot be fetched, except a red rupee and the Zora Tunic; everything at a rupee spot is touch and can be
  fetched. The river advice to press the pick-up button was removed; touch in river current has not been played.

Decided by BBender on this build, 2026-12-04 (options by Claude):

| # | Decision | Proposed by |
|---|---|---|
| W55 | **The hearts keep the game's own get at rupee spots** (Piece of Heart Medium, Heart Container Heart), as built. W10's Large get applies to items that had no floor actor of their own. | Claude, accepted by BBender |
| W56 | **The builder's grant check compares the pickup's actual grant**, not every actor named higher in its pouch chain, so the Zora Tunic (whose chain inherits the Goron Tunic's) gets its variant for heart spots. It needs its own played row there; no other item's refusal may change by it. | Claude, accepted by BBender |

**W56 built, 2026-12-04 (Claude subagent; uncommitted).** The changed check is the builder's closure check
("names the actors ..., not only its grant"): a `PouchActor` value higher in the pickup's pouch chain that a
nearer member overrides is no longer counted; any other reference to another actor still refuses, and the two
comparisons of the actual grant with the item's stay strict. Built from the dump for every table item and
contract before and after (script outside the repository, `native-variants/build_list.py`): 84 lines, the only
difference is the Zora Tunic, now built as `Obj_Clawshot_Armor_Zora` (button, no fetch, explicit
`DefaultAutoGet` false, lift empty, grant `Armor_Adult_Zora`, Large); the red rupee is the only remaining limit.
The variant has the builder's light glow, where the game's own Zora Tunic uses the Goron Tunic's effect; left so,
to be looked at in its played row. Targeted tests (19 files): 1210 passed, 21 skipped; ruff clean. The full suite
was not run on this state (BBender, 2026-12-04: the full suite is for the finished branch, not mid development);
the last full run, before a fix to `tests/test_drops.py`, had 8 failures, all in that file, which passes alone
since.

### Replay seeds WP21 to WP24 (plan 23.9), and a write failure they found, 2026-12-04

Built by a Claude subagent outside the repository (`world-pickups/seeds/WP21` to `WP24`,
`tools/wp_replay_seed_p3.py`): the working tree's source unchanged, only placements forced; each `sheet.json`
names the commit and the dirty tree. The run list is Claude's proposal (rupee spots per builder type and both
hearts; heart spots with a generated item and the four variants; the Hookshot, under water and river current;
the GV waterfall sequence), shown to BBender, who asked for WP21 to be launched. Every forced row's written
values read back as its location type's contract.

**Open defect, not fixed: a seed that shuffles Gift and Rupee together does not write.** The first WP21 build was
refused by the writer: `Pack/Actor/Obj_Clawshot_Ocarina_Fairy_TouchFetch.pack.zs: new member
Component/AnimationParam/Obj_Clawshot_Ocarina_Fairy_TouchFetch.engine__component__AnimationParam.bgyml: the size
table already has entry 43400 for its CRC32 0x91ac45e7`. Read from the dump by the subagent: that CRC32 is a hash
entry of the size table without a name, and the only game path with it is
`Model/Land_Zora_PillarAdult_D.Land_Zora_PillarAdult_D_21.bfres.zs`, so the new member's name collides with a game
resource. The ocarina pickups are built for every contract of a shuffled floor type whenever a gift type is
shuffled, so the failure does not depend on a placement. The synthetic suite cannot see it (no size table). The
fix (another name for that variant, or a rule for collisions) is open, for BBender. WP21 therefore has no song and
no ocarina row; those rows are owed after the fix.

### Replay run WP21: rupee spots with the repository's code (plan 23.9), 2026-12-04

New game, Longshot v3.2.0; the seven `_TouchFetch` packs and the Kokiri placement file loaded from the seed
(`mods:` lines in the run log). Played by BBender; the Boomerang first, then walking or swimming in.

| Row | Rupee spot | Pickup | Result (BBender) |
|---|---|---|---|
| A1 | village pool, west stepping stone | Piece of Heart (variant) | as expected: fetched, touch, the heart piece's get |
| A2 | village pool, south-west stones | Light Arrows | as expected; the touch triggered while he was "still quite far away" |
| A3 | village pool, north-west, under water | Din's Fire | collected, also with the Boomerang; taken from the water's surface before he could dive |
| A4 | Fado's perch | Heart Container (variant) | as expected, **fetched with the Boomerang** (the wrapper of WP20 N6 was not); radius "rather large" |
| A5 | pool by Mido's gate, under water | Nothing | collected by diving, not very deep; the Boomerang also worked |
| A6 | Kokiri Shop, back corner | Kokiri Sword | as expected; radius "quite large" |
| A7 | training enclosure, north-east | another player's item (Kareem's Morph Ball) | as expected; radius large again |
| A8 | all | leave and return; save, title, continue | as expected |

Two findings, noted and the list continued:

- **The touch radius is larger than a rupee's.** Not measured. A likely cause, read from the data and not verified:
  the pickups keep the arrow's sender `PickUpItem`, whose client reaches 1.2 m in a 120 degree fan, where the
  rupee's `AutoPickUpItem` client reaches 0.7 m (adult) or 0.6 m (child), doubled in water. The rupee's sender
  itself is not an option as it stands: with it the hold-up was lost (WP19 P3). Whether the radius is accepted or
  narrowed (a sender of the pickup's own with a smaller fan would need a probe) is open, for BBender.
- **A collected pickup stayed gone after loading an earlier save without going through the title** (A7: taken
  with the Boomerang, then a save from just before it loaded: the item was gone; quit to title and the same save
  loaded: the item was there). BBender points to the GV waterfall finding. Not known: whether the game's own
  pickups do the same. To be tried with a game rupee in the same way.

### Replay run WP22: heart spots with the repository's code (plan 23.9), 2026-12-04

Seed WP22 (BossHeart, Chest and Freestanding shuffled), one launch per library save, Longshot v3.2.0. Played by
BBender. Rows are added as they are played.

| Row | Launch, save | Spot | Pickup | Result (BBender) |
|---|---|---|---|---|
| B1 | `wp22a`, `child-kakariko-anju-last-cucco` | Kak Impas House Freestanding PoH | Megaton Hammer | as expected: button, the hold-up. No Boomerang in this save: the fetch is not tested here |
| B2 | `wp22a` | DMT Freestanding PoH | Goron Tunic (variant) | as expected: button, the hold-up; it has a hitbox. Reached with the debug noclip, not by a route |
| B3 | `wp22b`, `child-deku-tree-gohma-beaten` | Deku Tree Queen Gohma Heart | Deku Shield (variant) | as expected: button, the get; the spot empty after reload (B6) |
| B4 | `wp22c`, `child-dodongos-cavern-king-dodongo-beaten` | Dodongos Cavern King Dodongo Heart | Hylian Shield (variant) | as expected: button, the spot empty after reload (B6). **The get was the normal one although the save already owned the shield** (the variant inherits `PlayGetEventManyTimes` from the game's own shield, read from the written pack; not verified as the cause) |
| B5 | `wp22d`, `child-jabu-jabu-barinade-beaten` | Jabu Jabus Belly Barinade Heart | Zora Tunic (variant, W56) | as expected: button, the Zora Tunic's get; the spot empty after reload (B6). Nothing odd reported about its glow |

The five heart-spot packs each loaded from the seed in their launch (`mods:` lines in the run logs).

### Replay run WP23: the Hookshot and water with the repository's code (plan 23.3, 23.9), 2026-12-05

Seed WP23 (Chest, Freestanding and Rupee shuffled), one launch per library save, Longshot v3.2.0; the Hookshot
from `ZR Open Grotto Chest`. Played by BBender. Rows are added as they are played.

| Row | Launch, save | Spot | Pickup | Expected, and the result (BBender: "everything as expected") |
|---|---|---|---|---|
| C1 | `wp23a`, `adult-kakariko-windmill-music-man` | ZR Near Open Grotto Freestanding PoH | the game's own heart piece | the Hookshot does not pull it; the button |
| C3 | `wp23a` | ZR Middle South Channel rupee | Light Arrows | the Hookshot pulls it and it is collected on arrival, the full hold-up |
| C5a | `wp23a` | ZR Middle North Channel rupee (river current) | Mirror Shield | touch while walking in the current, the full hold-up |
| C2 | `wp23a` | Kak Impas House Freestanding PoH | Hover Boots | the Hookshot does not pull it; the button, the full hold-up |
| C4 | `wp23b`, `adult-lake-hylia-fire-arrows-spot` | LH Lab Tank Floor Rupee (northeast), under water | another player's item (Kareem's Gravity Suit) | as expected: touch under water with the Iron Boots, the full hold-up under water; the radius "quite large"; the spot empty afterwards (C6). The Hookshot was not tried there |
| C5c | `wp23c2` (relaunch of `wp23c`), `child-hyrule-field-before-drawbridge` | ZR Lower Bend rupee (river current), as a child | Ice Arrows | as expected: the Boomerang carries it back and it is collected on arrival, the full hold-up; the spot empty after leave and return and after save and load (C6). Touch in the current was not tried as a child (it was already collected); the adult row C5a covers touch in the current |

### Replay run WP24 (the GV waterfall sequence, W52)

Seed `seeds/WP24/seed`, save `child-lon-lon-ranch-malon`, played by BBender on 2026-12-08. The sequence and the
values are in the run sheet (`RUNS-p3.md`, run D).

| Row | Launch | Spot | Pickup | Result |
|---|---|---|---|---|
| D1 | `wp24a` | GV Waterfall Freestanding PoH | Light Arrows (button, no fetch) | **the WP17 finding is reproduced, twice.** At first sight (ranch save loaded, walked there) the arrows are at the spot. After a save made 2 to 3 m from them, title and Continue, Link stands where he saved and the arrows are missing; walking over the spot does nothing. After a map change (Hyrule Field and back) they are there again. The Boomerang does not carry them, walking in does not collect them, the button gives the full hold-up, once. BBender then died by accident and loaded the save of step 2 again: the arrows were missing again, back after the map change, and the rest as before. After the pickup the spot is empty after leave and return and after save, title and load. |

- Unlike WP17, the first pickup here played the hold-up; in WP17 the first pickup had none.
- The log shows each file once (`Banc/GerudoValley/GerudoValley_Child_Static.bcett.byml.zs`,
  `Pack/Actor/Obj_Clawshot_Item_Arrow_Light.pack.zs`), at the first visit: the game does not load them again after
  the later loads, so the log does not say why the object is missing.
- Claude did not read the flags at step 2 (the steps were played through in one go). The pickup worked normally
  after the map change, which fits WP17's reading: no pickup counted, the object not at its place.
- Not played: the comparison with a save made in Hyrule Field (step 3b).

| Row | Launch | Spot | Pickup | Result |
|---|---|---|---|---|
| D2 | `wp24b` | LLR Freestanding PoH | Ice Arrows (button, no fetch) | **the same loss as D1.** At first sight the arrows are at the spot. After a save made 2 to 3 m from them, title and Continue, they are missing. Read by Claude at that point: `IsGet.Item_Arrow_Ice` is 0 in the running game (bridge), and the location's key 9814903750835309225 is not in the save just made (`runs/wp24b-user/save/.../slot_03/progress.sav`), so the game counted no pickup. After a map change they are back; the Boomerang does not carry them, walking in does not collect them, the button gives the full hold-up, once; the spot is empty after leave and return and after save, title and load. |

- Cross-check of the key read: the waterfall's key 16129198288828948135 is in the `wp24a` save made after its
  pickup, and in neither save before a pickup.
- **What D1 and D2 show together (W52 answered):** the loss is not the waterfall spot's. A generated pickup on the
  arrow body at a heart piece spot is missing after a save made beside it is loaded from the title, and returns
  after a map change. No pickup is counted and the later pickup is normal. Whether the same holds at rupee spots,
  for the game's own actors and for the variants on the generated body is not played yet.
- The WP17 detail "no hold-up on the first pickup" did not recur in either row.

### Research after WP24: why a generated pickup can be missing after a load (dump, Claude's subagent, 2026-12-08)

Scripts and output: `C:/Users/bened/ootr/work/wp-collection-research/load-loss/` (outside the repository). Read
from the dump (build 1.1.1) and the WP24 seed; the mechanism is not shown by the data, only narrowed.

- The symptom (gone until a map change, no save key, `IsGet` 0) fits an actor that died for a reason other than
  `PickedUp`: in the death table the floor collectibles share (`DeathParam/DropItem`), only `PickedUp` clears the
  respawn flag; `PhysicsKinematicCollision`, `SideCrushed`, `UpperCrushed`, `FallIntoAbyss` and `LifeCondition`
  remove the actor and leave it. Which reason applies is not in the data.
- Ruled out by the data: the RSDB rows, the placement entries (only `Gyaml` and the 0.3 m lift differ), the AI
  graphs' drop nodes, and the game's own event tie of the Fire Arrows (it lives in the map, not in the pack).
- Candidate 1 (inferred, most likely): the collision body. The heart piece family uses `Heart_Body_0` (kinematic,
  `EnableLayerHitMask: HitOnlyPlayer`); the arrow body `Obj_Arrow_Fire_0` has no hit mask, so it collides with
  props. Both spots have `Land_` props nearby.
- Candidate 2 (inferred): no life condition. The heart piece family and the gold token carry
  `GameLifeConditionRef` (`Landmark100m`, `Landmark300m`); the arrow, the rupees and the generated pickups carry
  none.
- Candidate 3 (effect unknown): the generated pack's effective `GameParameterTable` is `Obj_Item_Base`'s, whose
  file is not in the generated pack.
- Next: a probe with one variant per candidate, the game's own heart piece as the control, and a generated pickup
  at a rupee spot; at each: save beside it, title, Continue.

### Probe run WP25: which difference loses the pickup on a load (played by BBender, 2026-12-08)

Seeds `C:/Users/bened/ootr/work/world-pickups/seeds/WP25/{a..e}` (tool `tools/wp_probe_seed_wp25.py`, sheet in
`RUNS-p3.md`, "Probe run WP25"). Every row at the ranch stands at LLR Freestanding PoH (Hash 9814903750835309225),
the spot of WP24 D2, from the save `child-lon-lon-ranch-malon`. Each row: see the object, save 2 to 3 m from it,
title, Continue, look again. The variants are probe-only changes to the written pack; the repository's builder is
unchanged.

| Row | Launch | Object at the spot | Change against the builder's pack | After the load |
|---|---|---|---|---|
| V0 | `wp25a` | Ice Arrows, `Obj_Clawshot_Item_Arrow_Ice` | none (byte-identical to WP24's pack) | **missing** (baseline reproduced) |
| K | `wp25e` | the game's own `Obj_Heart_Piece` | not ours | there (the game's own actor is not lost) |
| V1 | `wp25b` | Light Arrows | own rigid body with `EnableLayerHitMask: HitOnlyPlayer` (own PhysicsParam and ControllerSet) | **missing**; the pack loaded from the seed |
| V2 | `wp25c` | Megaton Hammer | `GameLifeConditionRef` = the heart piece's `Landmark100m` | **missing**; the pack loaded from the seed |
| V3 | `wp25d` | Stone of Agony, `Obj_Clawshot_Item_AgonyStone` | own `GameParameterTable` holding `Obj_Item_Base`'s `GamePhysicsControllerParam` | **there**; collected with the button, the get as expected; the pack loaded from the seed |
| R | `wp25r`, save `child-kokiri-forest-bridge` | Lens of Truth, `Obj_Clawshot_Item_GlassTruth_TouchFetch`, at KF Kokiri Shop Back Corner Rupee | none | there |
| RN | `wp25r` | the game's blue rupee at KF Village Pool West Stepping Stone Rupee | not ours | there |

- **Reading:** the collision mask and the life condition are not the cause. A pickup whose pack holds its own
  parameter table survives the load. The builder drops the arrow's table reference, so the pack inherits
  `GameParameter/GameParameterTable/Obj_Item_Base`, whose file is in no generated pack.
- Limits of the probe: V3 was played with another item than the lost ones (the arrows); the unfixed pickup at one
  rupee spot (R, touch and fetch contract, Kokiri Forest) was not lost, and whether that is the spot or the
  contract is not shown. The fix is to be replayed with the arrows at LLR and at the GV waterfall.
- The size-table entry of the new table (5592 = rounded size + 5128 + 48 per component) follows every table the
  probe's author read in the dump; it is not yet a checked formula in the repository.
- Naming, BBender: the remake calls the item "Echo Gem", not "Stone of Agony"; the item list still uses the old
  name (open, not changed here).

### The fix and replay run WP26 (played by BBender, 2026-12-08)

**W57, the pickup's own parameter table (proposed by Claude from probe WP25 row V3; built by Claude's subagent,
reviewed by Claude; BBender has not yet confirmed the change).** Every pack the builder makes on the arrow body
holds a `GameParameterTable` member of its own, named for the pickup, with `Obj_Item_Base`'s
`GamePhysicsControllerParam`, and its ActorParam names it (`pickup_builder.PARAMETER_TABLE`, `table_member`). The
size entry follows a new formula in `formats/rstb.py` (rounded size + 5128 + 48 per own component: 5464 for this
table). Probe V3 was played with 5592 (the probe took the larger of the formula and the green rupee's entry); WP26
plays 5464.

- Also changed by this: Skulltula tokens built from a song or ocarina donor now name the donor's own table. Their
  synthetic tests pass; not played.
- Tests: the targeted files only (1255 passed, 5 skipped); ruff clean on the changed files. A dump test for the
  formula over every `GameParameterTable` in the dump is written (`tests/test_rstb_dump.py`) and not yet run. The
  full suite and the dump suite are owed before the PR.

Seed `C:/Users/bened/ootr/work/world-pickups/seeds/WP26/seed`, built by the repository's code with no probe changes
(BossHeart, Chest, Freestanding and Rupee shuffled). Each row: see the object, save 2 to 3 m from it, title,
Continue, look again, collect, leave the map and return. Every row's pack loaded from the seed (`mods:` line).

| Row | Launch, save | Spot | Pickup | Result |
|---|---|---|---|---|
| E1 | `wp26a`, `child-lon-lon-ranch-malon` | LLR Freestanding PoH | Ice Arrows (lost in WP24 D2, WP25 V0) | there after the load; collection as expected; the spot empty after the map change |
| E2 | `wp26b`, same save | GV Waterfall Freestanding PoH | Light Arrows (lost in WP17, WP24 D1) | there after the load; collection as expected; the spot empty after the map change |
| E3 | `wp26c`, same save | ZR Near Open Grotto Freestanding PoH | Hylian Shield, the variant on the generated body | "passes" |
| E4 | `wp26r`, `child-kokiri-forest-bridge` | KF Kokiri Shop Back Corner Rupee | Nayru's Love, touch and fetch | "passes" |

- The WP17 finding (GV waterfall) is closed by E2: the cause was the missing parameter table, not the spot.
- E4's get type `Heart` is the game's own value for `Item_NayruLove` (read from the pouch chain in
  `seeds/WP26-verify.log`), not something the builder sets.

### W58, a new file whose name shares its CRC32 with a game file, and replay run WP28 (2026-12-08)

**W58 (BBender, 2026-12-08: "go with your recommendation", Claude's recommendation being to handle the collision
in the writer; built by Claude's subagent).** A seed that shuffled Gift and Rupee together did not write: the new
member `Component/AnimationParam/Obj_Clawshot_Ocarina_Fairy_TouchFetch...` has the CRC32 0x91ac45e7 of the game's
`Model/Land_Zora_PillarAdult_D.Land_Zora_PillarAdult_D_21.bfres.zs`. The writer now does what the game's own table
does for its five such pairs (10 name entries, none of their CRC32s with a hash entry): the owner's entry moves
unchanged into the name-keyed table, the new path joins it, the hash entry goes (`rstb.ResourceSizeTable.add`,
`write._CrcOwners`). It still refuses an unproven or wrong owner, an existing name and a name too long.

- Read from Longshot 3.2.0's source (`restbl_merge`), not run: the runtime copies a mod's name entry only when the
  game's table has nothing or a smaller size for it by name and then by CRC32. For this member it finds the model's
  43400, so in the game the member gets 43400 (it needs 5464). WP28 therefore shows the pickup working, not that
  the game reads a mod's name entries.
- Left as it was (the subagent's choice): a member added to an existing pack whose CRC32 is already taken uses the
  other path's entry.
- Tests: targeted files only (453 passed); ruff clean; two dump tests written in `tests/test_rstb_dump.py`, not run.

Seed `C:/Users/bened/ootr/work/world-pickups/seeds/WP28/seed` (Gift, Rupee, Freestanding, Chest and BossHeart
shuffled), launch `wp28a`, save `child-kokiri-forest-bridge`, played by BBender; the three packs loaded from the
seed. These are the song and ocarina rows at rupee spots owed since WP21.

| Row | Spot | Pickup | Result (BBender: "all as expected, spots empty after return") |
|---|---|---|---|
| F1 | KF Kokiri Shop Back Corner Rupee | Fairy Ocarina, `Obj_Clawshot_Ocarina_Fairy_TouchFetch` (the colliding name) | touch, the ocarina's get, once; empty after the map change |
| F2 | KF Village Pool West Stepping Stone Rupee | Zelda's Lullaby, `Obj_Clawshot_Melody_ZeldaLullaby_TouchFetch` | touch, the song's get, once; empty after the map change |
| F3 | KF Village Pool Northwest Underwater Rupee | Ocarina of Time, `Obj_Clawshot_Ocarina_Time_TouchFetch` | touch, the ocarina's get, once; empty after the map change |

### Probe run WP27, launch wp27a: the touch distance and the game's rupee after a load (BBender, 2026-12-08)

Seed `C:/Users/bened/ootr/work/world-pickups/seeds/WP27/seed` (tool `tools/wp_probe_seed_wp27.py`, sheet and the
dump research in `RUNS-p3.md`, "Probe run WP27"; built from a snapshot of the source with W57). New game, Kokiri
Forest rupee spots, contract touch and fetch; the variants are probe-only changes to the pack's Catch client. All
four packs loaded from the seed.

Read from the dump: a generated pickup keeps the arrow's Catch client (`Item_Catch`: fan 120 degrees, 1.2 m, the
client's size counted); the game's rupee uses `Auto_Item_Catch` (five checks; fan 180 degrees, 0.7 m adult, 0.6 m
child, size ignored).

| Row | Spot | Pickup | Catch client | Result |
|---|---|---|---|---|
| RN | KF Training Enclosure Southwest Rupee | the game's green rupee | the game's | the reference distance. Saved beside it, collected it, loaded the save without the title: the rupee was back; after title and Continue: back as well |
| T0 | KF Training Enclosure Northeast Rupee | Light Arrows, unchanged | `Item_Catch` | collected at about three times the rupee's distance; the full hold-up |
| T1 | KF Fado Perch Rupee | Megaton Hammer | the arrow's client with the fan radius 1.2 -> 0.6 only | "quite large radius"; the full hold-up |
| T2 | KF Kokiri Shop Back Corner Rupee | Ice Arrows | the rupee's area check in place of the arrow's, the arrow's other checks kept | the rupee's distance; **no hold-up, only the text** |
| T3 | KF Village Pool Southwest Stones Rupee | Lens of Truth | the rupee's five checks | the rupee's distance; **the full hold-up** |

- T3 is the candidate for the builder: a `PickUpItem`-shaped sender of the pickup's own whose Catch client holds
  the rupee's check list. WP19 P3 (the whole sender swapped to `AutoPickUpItem`) lost the hold-up; T3 did not, so
  the loss there was not the rupee's checks.
- T2's missing hold-up is not explained (the area check alone, with the arrow's other checks); to be repeated in
  wp27b, where the row is still uncollected, before it is relied on.
- The radius alone (T1) does not bring the distance down: the counted client size or the fan's angle matter too.
- RN answers the A7 question for the game's rupee: it is back after a load without the title. WP21 A7 (a generated
  pickup stayed gone after such a load) was played before W57; to be replayed with a pickup that has its own table.

Launch `wp27b` (save `child-kokiri-forest-bridge`, which owns the Hylian Shield), BBender, 2026-12-08:

| Row | Spot | Pickup | Result |
|---|---|---|---|
| T2 again | KF Kokiri Shop Back Corner Rupee | Ice Arrows, the rupee's area check only | over several tries the hold-up sometimes plays and sometimes does not. BBender suspects a small ledge at this spot that leaves Link airborne at the moment of the pickup, and proposes to ignore it for now. Not verified; T2 is not the build candidate |
| A7 replayed | the same pickup (it has its own table, W57) | | saved beside it, collected it, loaded the save without the title: the arrows were back; after title and Continue: back as well. WP21 A7 did not recur |
| S | KF Village Pool West Stepping Stone Rupee | the game's own `Obj_Shield_Hylian`, the shield already owned | a small popup, no hold-up (as Kareem's r24 RUP-05). WP22 B4, the variant on the generated body at a boss heart, played the normal get for an owned shield: the variant differs from the game's actor here. Read from the dump: both have `PlayGetEventManyTimes` true; they differ in `DefaultAutoGet`, the sender, the body and the lift. Open |

**W59, an owned shield or tunic at a heart spot (BBender, 2026-12-08: "accept the normal get").** The variant on
the generated body plays the normal get for an item already owned (WP22 B4); the game's own actor at a rupee spot
gives a small popup (WP27 S). Accepted as a known difference for this phase: nothing is lost or given twice. The
cause is not known.

**W60, a touch pickup is taken at a rupee's distance (BBender, 2026-12-08: "go with your recommendation", Claude's
being to narrow the distance if a probe keeps the hold-up; probe WP27 T3 did; built by Claude's subagent).** Every
pack on the arrow body with `collect = "touch"` gets an attention sender and a Catch client of its own, named for
the pickup: the sender is `PickUpItem`'s with the own client in place of `Item_Catch`; the client is `Item_Catch`
with the check list of the game's `Auto_Item_Catch`, read from the dump's `Obj_Rupee_Green` pack at build time.
Button pickups are byte-identical to before (WP28's 33 button packs rebuilt and compared). The two size entries
follow new formulas in `formats/rstb.py` (ClientParam: rounded + 5152 + 3088 per own check; sender: rounded + 5120
+ 8 per client), as played in T3 (27248, 5520).

- The subagent's choices: the donor is `Obj_Rupee_Green`; the sender's client list is derived from `PickUpItem`'s;
  the button-identity test holds frozen digests of the synthetic fixtures' packs.
- Tests: targeted files only (740 passed, 25 skipped; 724 passed, 3 skipped in the other files using the changed
  fixtures); ruff clean. Dump tests written, not run.
- Replay seed WP29 is built (`seeds/WP29/seed`, sheet in `RUNS-p3.md`); not yet played.

### Replay run WP29: touch pickups with the builder's own catch client (W60), BBender, 2026-12-08

Seed `C:/Users/bened/ootr/work/world-pickups/seeds/WP29/seed`, built by the repository's code (Chest, Gift and
Rupee shuffled), launch `wp29a`, new game, Kokiri Forest rupee spots, contract touch and fetch. BBender: "all rows
as expected, spots empty after return". The rows' packs loaded from the seed.

| Row | Spot | Pickup | Expected, and passed |
|---|---|---|---|
| RN | KF Training Enclosure Southwest Rupee | the game's green rupee | the reference distance |
| G1 | KF Training Enclosure Northeast Rupee | Light Arrows | taken at a rupee's distance (about three times that in WP27 T0); the full hold-up |
| G2 | KF Village Pool Southwest Stones Rupee | Fairy Ocarina | the Boomerang carries it back, collected on arrival; the ocarina's get |
| G3 | KF Village Pool West Stepping Stone Rupee | Piece of Heart, the variant | a rupee's distance; the heart piece's get |
| G4 | KF Fado Perch Rupee | another player's item (Kareem's Varia Suit) | a rupee's distance; its get |
| G5 | KF Mido Gate Pool Underwater Rupee | Heart Container, the variant | taken under water; the heart's get |
| G6 | KF Village Pool Northwest Underwater Rupee | Din's Fire | not taken from the water's surface (it was in WP21 A3); taken when dived to |
| G7 | all seven spots | | empty after leaving the forest and returning |

The distance finding of WP21 and WP23 (A2 to A7, C4) is closed by this run.

### Replay run WP30: generated pickups at boss heart spots, BBender, 2026-12-08

Seed `C:/Users/bened/ootr/work/world-pickups/seeds/WP30/seed`, built by the repository's code (BossHeart, Chest,
Freestanding, Gift and Rupee shuffled). Contract button, no fetch, the own parameter table (W57). Each save stands
in the boss room with the boss beaten (the saves of WP22 B3 to B5) and owns the Boomerang. Each row: the pickup
lies where the heart container appears; the Boomerang does not carry it; walking in does not collect it; the
button gives the get, once. Each row's pack loaded from the seed.

| Row | Launch, save | Spot | Pickup | Result |
|---|---|---|---|---|
| H1 | `wp30a`, `child-deku-tree-gohma-beaten` | Deku Tree Queen Gohma Heart | Megaton Hammer, `Obj_Clawshot_Item_Hammer` | as expected |
| H2 | `wp30b`, `child-dodongos-cavern-king-dodongo-beaten` | Dodongos Cavern King Dodongo Heart | Song of Storms, `Obj_Clawshot_Melody_StormSong` | as expected: the first song played at a heart spot. Read by Claude from the save made afterwards (`runs/wp30b-user/save/.../slot_03/progress.sav`): `IsGet.Item_Melody_StormSong` is 1 and the location's key 5936534468710061389 is set. BBender did not see the song on the quest screen and is not sure it should show there (the save owns the Fairy Ocarina and Zelda's Lullaby); not followed up |
| H3 | `wp30c`, `child-jabu-jabu-barinade-beaten` | Jabu Jabus Belly Barinade Heart | another player's item (Kareem's Screw Attack), `Obj_Clawshot_AP_000` | as expected |

- No ocarina row: every save at a boss heart owns the ocarinas already.
- The bridge gave no answer in `wp30b` ("no answer from the game in 5 s", as once in WP19); the save was read
  instead.

### The branch moved onto main (2026-12-08)

Asked by BBender. Phase 2 (PR #45) is in main since round 27, and the branch's base `cff9b5e` was an ancestor of
main, so the branch was fast-forwarded to `9de2b53` (release 0.3.9) and the uncommitted phase 3 work reapplied on
top (a backup of the work: `C:/Users/bened/ootr/work/world-pickups/p3-backup-pre-main-rebase/`, and the stash "p3
work before moving onto main 9de2b53").

- Conflicts only in the help texts (`src/clawshot/app/settings.toml`, `docs/settings.md`), which main had reworded
  for 0.3.7. Main's wording is kept; Claude re-added what phase 3 changes (the spot decides how a pickup is
  collected; the rupee spots' advice to press the button in the current is replaced; the Gerudo Valley waterfall
  note now says the loss no longer shows). Proposals, not confirmed by BBender.
- Main's new writer-pair registry (`tests/writer_pair_registry.py`) needed the two new read-only calls
  `pickup_builder.seed_contracts` and `pickup_builder.variants_for` declared as non-writing.
- Targeted tests after the move (pickup, song, token, size table, writer pairs, dig, app schema, settings): 1441
  passed, 51 skipped, then the writer-pair file alone 7 passed after the declaration. The full suites are owed at
  the end of the phase.

## Phase 3, task 12: ammo and the fixed capacity items on the floor

### Research (dump and code, Claude's subagent, 2026-12-08)

Scripts and output: `C:/Users/bened/ootr/work/wp-collection-research/bundles/` (`out/dump.txt`, `out/pool.txt`,
`out/placements.txt`), outside the repository.

- In a seed's pool (code, seeds 1 and 2): Arrows (5) twice, Arrows (10), Bombs (5) three times, Bombchus (5) three
  times, Deku Nuts (5) twice, Deku Stick (1), Deku Nut Capacity, Deku Stick Capacity. Today they land only at Chest,
  Token and Scrub. `Rupees (20)` lands at Freestanding and BossHeart already, as the game's own touch red rupee
  (`NATIVE_LIMITS`). Never in a pool: Bombs (10) and (20), Arrows (30), Deku Seeds, Deku Nuts (10); Bombchus (10)
  and (20) are gift-only; the bag, quiver and bullet bag tiers are progressive and held to Chest. **Scope of 12.1:
  the pooled items above; the others are recorded here as out of scope** (Claude).
- The grant actors (dump): all on `Item_EventObject_Base` with the common item animation set; none names a
  `PouchActor`. Bundles: `TBox_DekuNutBundle` 3 nuts, `Item_DekuStickBundle_Small` 3 sticks,
  `Item_BombBundle_Small` 5 bombs, `Item_BombchuBundle_S` 5, `Obj_ArrowBundle_Medium`/`Large` 5/10 arrows (the
  Token donor), `Obj_Rupee_Red` 20 green rupees. GetType Small in the registry, except the Bombchus (Large). The
  capacities (`Item_NutBag_Medium`, `Item_StickBag_Medium`) are not bundles (Large; cap 30 and 20, the stock filled).
- The game's own floor actors (dump): the arrow bundles, `Obj_Bombchu` and `Obj_DekuSeed` are touch pickups that can
  be fetched, never placed in a map, only dropped: that they retire by placement Hash is unproven. No floor actor
  for Bombs (5), or for nuts or sticks in threes.
- Without the container (record): arrows and seeds are lost; bombs are the D25 case; a floor pickup grants through
  its own performer, so nuts and sticks bring no bag, as at a Skulltula reward (code, inferred).
- Full container (dump): nothing refuses a grant; `IsPlayGetEventPouchMax` only decides whether the get plays. The
  full case was never played for a bundle.

### Decisions (BBender, 2026-12-08, each Claude's recommendation)

| No. | Decision |
|---|---|
| W61 | An ammo bundle on the floor shows the full get at every floor type (W10 holds for bundles; the game's own Small get is not kept). |
| W62 | Arrows and Bombchus lie on the generated body like every other item, not on the game's own drop actors (their staying collected is unproven). |
| W63 | The token rule at a full container at every floor type, button spots included: the bundle can be collected, the get plays, the source is retired, nothing is added (`PlayGetEventManyTimes`, `IsPlayGetEventPouchMax`). To be played on purpose (12.7). |
| W64 | Deku Nuts stay exempt from the container screen at the floor types, as at Skulltula rewards; arrows, seeds and sticks are screened there (bombs are screened everywhere already). |

**W65 replaces W61 and narrows W10 (BBender, 2026-12-09: "this feels more consistent"; the rule is his, put to
Claude as a question).** The spot decides how a pickup is collected (W49); the item decides how its get looks. A
consumable on the floor shows the game's own get for that item: bombs, nuts, sticks, arrows and the red rupee the
small popup, Bombchus the Large get the game gives them. Items whose own get is Large (the capacities, equipment,
single items) are unchanged. Songs and both ocarinas stay Large by W34 (major finds), which is not reopened here.
The hearts were already so by W55. Chests, gifts and cutscenes are not affected. W10's "consumables included" no
longer holds; W63 (the token rule at a full container) stands, its get being the item's own.

### Output oracle for task 23 (plan 23.8; Claude's subagent, 2026-12-08/09)

Base: `git archive` of main `9de2b53`. Head: a copy of the working tree's `src` frozen at about 23:27 on
2026-12-08, that is task 23 with W57, W58 and W60 and **before** the task 12 changes (fingerprint
`head/src-manifest.sha256`). Scripts, the per-case listing (`summary.txt`) and the classified differences:
`C:/Users/bened/ootr/work/wp-output-oracle/p3/`. The comparison is owed again for the phase's final head.

- 35 cases built on both sides. **No unexplained difference.** The 12 cases with no in-scope floor shuffle (Chest,
  Gift, Token, the default, and Chest+Shop+Scrub+Token, two seeds each) are byte-identical. A case with nothing
  shuffled is refused by the settings check on both sides.
- Head built twice is identical in three cases (291, 231 and 289 files).
- The differences in the other 23 cases, by reason: the per-contract actors (W49, W51: each `X_TouchFetch` pack
  equals the base `X` apart from W57's table, W60's sender and client and the three touch pouch fields; new rows
  equal the base rows apart from the name); the own parameter table (W57), which also reaches the Skulltula
  wrappers built from a song or ocarina donor (50 changes in 6 cases); the own catch client and sender (W60:
  27248 and 5520); the size entries of changed and new files; the native variants (W50, W53, W54, W56) with their
  placements 0.3 m higher and their glow users; the plain actor not built where no contract needs it; the empty
  `LiftableRef` (W51); placements naming the contract actor; and the name collision (W58: the hash entry 91ac45e7
  becomes two name entries, 43400 and 5464).
- Not listed before: with another player's item at a floor spot, each such item gets every contract the settings
  need, so one pack per such floor location is written that no placement names (a plain one at rupee spots, a
  `_TouchFetch` one at heart piece spots), with its rows and size entries. It follows the per-seed contract set as
  built; the placements name the right actor.
- **Correction to W58's description:** Gift and Rupee together write on main. The collision exists only with
  phase 3's name `Obj_Clawshot_Ocarina_Fairy_TouchFetch`, so "did not write" was a defect of this branch before
  W58, never of a release.

### Task 12 built (Claude's subagent, reviewed by Claude; 2026-12-09), not yet played

- **Table:** a builder option `bundle` ("keep" or "refuse") and `pouch_get_type = "inherited"`. Two new builders,
  `[builders.bundle]` and `[builders.native_bundle]`, keep the bundle and write no GetType, so the registry row
  keeps the game's own get (W65). Every other builder refuses a bundle; the loader refuses a bundle on a refusing
  builder and a keep builder on a non-bundle. Eight new entries: Arrows (5), Arrows (10), Bombs (5), Bombchus (5),
  Deku Nuts (5), Deku Stick (1) on the Skulltula writer's actors, and the two capacities on the `item` builder.
  `Rupees (20)` uses `native_bundle` (the variant `Obj_Clawshot_Rupee_Red` at heart spots, `native_at = ["Rupee"]`
  kept); `NATIVE_LIMITS` is removed, nothing else used it. **The eight items are admitted nowhere yet** (as phase 2
  did before its runs); only the run seed's copy of the table admits them.
- **Builder:** in keep mode the pickup's own pouch member holds `$parent`, the contract's fields and W63's two
  fields, and never `PouchActor`, GetType, `GetDemoOffsetPos` or a bundle field; the effective pouch is checked
  equal to the native one apart from those fields; a keep-mode bundle naming a `PouchActor` is refused. The
  override rule of W56 now also covers `BundleActor` and `SmallBagActor` (the red rupee's empty `SmallBagActor`
  hides the wallet its parent names). Generated names drop a leading `Obj_` (`Obj_Clawshot_ArrowBundle_Medium`).
- **Fill (W64):** arrows, seeds and sticks are screened at Token, Freestanding, Rupee and BossHeart; nuts exempt.
- **Scrubs:** the capacities' hold gains a floor type only where the table admits the capacity and the seed
  shuffles it.
- Tests: targeted files only (1559 passed, 13 skipped, 23 files); ruff clean. The dump test over the table's
  bundles is written, not run.
- The subagent's choices, for BBender to confirm: the name rule, admitting nowhere before the runs, the wider
  override rule, the refusal of a `PouchActor` in keep mode.
- Run seed WP31 is built (`C:/Users/bened/ootr/work/world-pickups/seeds/WP31/seed`, sheet in `RUNS-p3.md`, "Run
  WP31"); its copy of the table admits the eight items and lifts the container screen at the forced spots only.
  It also places the game's own `Obj_Bombchu` at two rupee spots as a comparison for the Bombchu get.

### Run WP31 on Longshot 4.1.0 (BBender, 2026-12-09)

BBender updated to Longshot v4.1.0; the run tools moved to its profile layout (seed as `mods/seed` of a run profile,
saves under `<profile>/saves`). 4.1.0 raises size entries for pack members itself ("515 for the members of 53 packs"
on the WP29 seed; 3.2.0 raised none), so a run on 4.1.0 is no evidence for our member size formulas: the 3.2.0 runs
(WP26, WP28, WP29) stay that evidence. `wp29r` (WP29's seed on 4.1.0): the game starts, the seed's files load, the
Boomerang chest gives the Boomerang; the other rows were not replayed (BBender's call).

`wp31a` (new game; counts read by Claude from `slot_00/progress.sav` after BBender's save):

| ID | Result (BBender) | Save |
|---|---|---|
| BC1 | the game's `Obj_Bombchu`, first Bombchus: full hold-up with the fanfare | spot flag set |
| BC2 | the game's `Obj_Bombchu`, second: small popup, as other ammo | Bombchus 10 after it; spot flag set |
| A2 | our Bombchus (5): full hold-up with the fanfare, though Bombchus were owned | Bombchus 15 |
| A3 | Bombs (5), bag full: small hold-up with the small sound | bombs 20; spot flag set |
| A4 | Deku Nuts (5): carried by the Boomerang, small hold-up | nuts 3 |
| A5 | Deku Stick (1), no stick bag: small hold-up, nothing gained | sticks 0, `Item_StickBag_Small` 0; spot flag set |
| A6 | spots empty after leave and return and after save, title, Continue | all six flags set |

Findings. (1) The inference "BC2 is collected without a get" was wrong: the game's own Bombchu drop plays the Large
get the first time and the small popup afterwards. Our bundle plays the Large get every time (W63's
`PlayGetEventManyTimes`), so A2 differs from the game on a repeat pickup. (2) A stick collected without a stick bag is
lost and the spot is used up: the fill's container screen for sticks at floor types (W64) is needed, as built.

`wp31b` to `wp31c` (library saves, Longshot 4.1.0; a 3.2.0 library save loads there):

| ID | Result (BBender) | Save |
|---|---|---|
| B1 | Deku Nut Capacity at Queen Gohma's heart: button prompt, full hold-up, as expected | not read: the run's save was never rewritten before Claude closed the game |
| C1 | Bombs (5) at King Dodongo's heart: button, small hold-up, spot empty afterwards | bombs 21 to 26 |

C1 did not test a full bag: the save holds `Item_BombBag_Medium` (capacity 30), which the sheet missed. It shows
ammo at a button spot with room. The full container at a button spot rests on F2 (arrows 30 of 30).

| ID | Result (BBender) | Save |
|---|---|---|
| D1 (`wp31d`) | Deku Stick Capacity at Barinade's heart: button prompt, full hold-up, as expected | sticks 5 to 20, `Item_StickBag_Medium` 1, `IsGet.Item_StickBag_Medium` 1 |
| E1 (`wp31e`) | our red rupee at the ranch heart piece spot: button, a small hold-up (Link holds it up with the small sound; not the text-only popup) | rupees 18 to 38; spot flag set |
| F1 (`wp31f`) | Arrows (10) at Kak Impas House Freestanding PoH: button prompt, small hold-up, as expected. Before it a pot's arrow drop (the game's, 5 by BBender's impression) was taken, also with a small hold-up | arrows 9 to 22; spot flag set. 9 + 5 + 10 would be 24: the two missing are unexplained until BBender says whether arrows were shot |
| F2 (`wp31g`) | the same spot, arrows 30 of 30: the button collects it, small hold-up followed by the small popup | arrows 30; spot flag set |

Notes from BBender on the gets (2026-12-09): the ammo's "small" get is a small hold-up (Link holds the item up, the
small sound) followed by the small text popup, at every ammo row of this run; "full hold-up" is the one with the
fanfare. F1: our bundle gave 10 (BBender); the pot's drop before it therefore gave 3 (9 + 3 + 10 = 22), a count of the
game's own drop that is not looked into. All WP31 rows played on Longshot 4.1.0, build 1.1.1.

Standing after WP31: the full container at a touch spot (A3) and at a button spot (F2) is collected, used up, nothing
added (W63 as built). Open: the Bombchu get on a repeat pickup (finding 1 above), and B1's count.

### W66 (proposal by Claude after WP31; confirmed by BBender 2026-12-09): Bombchus play their Large get once

BBender asked (2026-12-08) whether the game's Bombchu drop really plays the Large get every time; WP31 BC1/BC2
showed it does not. Built by Claude's subagent (2026-12-09, uncommitted): a keep builder option `repeat_get`
(`pickup_table.BuilderOptions.repeat_get`; required on `bundle = "keep"` builders, refused elsewhere) and a builder
`[builders.bundle_first_get]` (= `[builders.bundle]` with `repeat_get = false`) that "Bombchus (5)" uses. With it the
pickup's own pouch member leaves out `PlayGetEventManyTimes` (absent, not false; a chain that sets it true is
refused) and keeps `DefaultAutoGet` (touch) and `IsPlayGetEventPouchMax`: the chain shape of the game's `Obj_Bombchu`
plus the full-container field. Every other bundle pack and every table change is byte-identical before and after
(hash list over all bundles at both contracts, `tools/wp_bundle_packs_hash.py`, outside the repository). Targeted
tests 712 passed, 10 skipped, and 161 passed, 3 skipped; ruff clean; the dump test follows the option, not run.

Open with it: (a) the Skulltula writer still writes `PlayGetEventManyTimes` on a Bombchu token reward
(`tokens.POLICY`), so a token's Bombchus play the Large get every time: left as it is, a question for the
maintainers; (b) a touch pickup without `PlayGetEventManyTimes` is new (touch was proven with all three fields, WP19
P1); (c) a full Bombchu count with `IsPlayGetEventPouchMax` alone is unplayed. Run WP32 plays (b) and (c): seed
`seeds/WP32/seed`, base 3202, "check_beatable passed with 22 spheres", 201 files, verify "problems: none"; five
"Bombchus (5)" at Kokiri Forest rupee spots (25 against a capacity of 20) and "Bombs (5)" as the unchanged control
(its pack byte-identical to WP31's).

`wp32a` (new game, Longshot 4.1.0, BBender, 2026-12-09; no save written yet, counts unread):

| ID | Result (BBender) |
|---|---|
| BC1 | our Bombchus (5), first: full hold-up with the fanfare, as expected |
| BC2 to BC4 | small get, as the game's drop on a repeat pickup |
| BC5 | bag full (20): still collected, as expected |
| BB | Bombs (5), bag full: small hold-up, then the small popup (the first loose bombs of this file) |

Save (`slot_00`, read by Claude): Bombchus 20, bombs 20, all six spot flags set. So with W66 a fifth bundle at a full
count is collected, used up and adds nothing, and a touch pickup without `PlayGetEventManyTimes` plays (W66 (b), (c)).

### The ammo and the capacities admitted (plan 12.6; BBender, 2026-12-09)

BBender: bottles (task 13) are phase 4, not this PR; the inferred admissions are accepted, except that Bombchus at a
button spot get one played row first (run WP33, a second Bombchu pickup at a heart piece spot).

Built by Claude's subagent (uncommitted): the eight items ("Arrows (5)", "Arrows (10)", "Bombs (5)", "Bombchus (5)",
"Deku Nuts (5)", "Deku Stick (1)", "Deku Nut Capacity", "Deku Stick Capacity") are admitted at BossHeart, Freestanding
and Rupee and nowhere else; each line names its played row of WP31/WP32 or says "inferred from" and the row, by the
phase 2 rule (one played row per build type, BBender, 2026-12-03). "Rupees (20)" gains row E1 at its two button
lines. Targeted tests over 39 files: 2075 passed, 26 skipped (dump tests); ruff clean.

What changes for an ordinary seed: every seed that shuffles a floor type can place the eight items there (the same
seed number gives other placements than before, the settings string lists them), and writes their packs whether
placed or not (W18: built by settings). The container screen is unchanged code and now applies to them at the floor
types (test over the real Freestanding setup: arrows, sticks, bombs and Bombchus refused before their container,
nuts accepted). The scrubs' capacity hold gains the shuffled floor types. In eight Recommended-like fills about one
of these items per seed landed on a boss heart.

Inference only, accepted by BBender: "Arrows (5)" (played nowhere, from "Arrows (10)"); a stick bundle's amount with a
stick bag; Deku Nut Capacity's count (B1's save unread, from D1); the capacities at Rupee and Freestanding (the item
builder's rows). Open: none of the eight packs was played on Longshot 3.2.0, and 4.1.0 sizes pack members itself,
so their member size entries rest on the formulas proven by other packs on 3.2.0 (WP26, WP28, WP29) and on the dump
tests owed at the end of the phase. The help texts (`app/settings.toml`, `docs/settings.md`) name the new items
in Claude's wording (written after this section; BBender to confirm).

**Open question for the maintainers (BBender, 2026-12-09):** do we ensure that phase 3's new packs work on Longshot
3.2.0 (a played row there, since 4.1.0 corrects member size entries itself and 3.2.0 does not), or is 3.x
compatibility disregarded from here on? Until answered, the phase 3 ammo packs are played on 4.1.0 only.

### Run WP33: Bombchus at a button spot (BBender, 2026-12-09, Longshot 4.1.0)

Seed `seeds/WP33/seed` (base 3301, "check_beatable passed with 23 spheres", 200 files, verify "problems: none"; the
repository's table unchanged, the bomb-family container screen lifted for the two forced spots only). Launch `wp33a`
from the save `adult-kakariko-entrance-before-nocturne` (Bombchus 0).

| ID | Result (BBender) | Save |
|---|---|---|
| K1 | Kak Open Grotto Chest, Bombchus (5): the chest's get, as expected | |
| K2 | Kak Impas House Freestanding PoH, our Bombchus (5) (`Obj_Clawshot_Item_BombchuBundle_Small`, button): as expected: not by touch, the button, only the small get on this second pickup | Bombchus 10; spot flag set |

The table's line for Bombchus at Freestanding now cites K2; BossHeart is inferred from it (same button contract).
W66 stands as played at touch (WP32) and at a button spot (WP33).

### End of phase 3 checks (Claude, 2026-12-09, uncommitted tree on main 9de2b53)

`uv run ruff format --check`: 801 files already formatted. `uv run ruff check`: all checks passed. Full synthetic
suite (`pytest -n auto`): 7620 passed, 1136 skipped (the dump tests) in 613 s. The dump suite is not run here
(BBender, 2026-12-09: Kareem runs it himself); the dump tests this branch adds or changes (size formulas for the own
parameter table, the touch sender and client, the bundles) have never been run.

### Output oracle for the final head (plan 12.6 and 23.8; Claude's subagent, 2026-12-09)

Base: main `9de2b53`, the outputs of the task 23 comparison reused after every file hash was recomputed against the
stored manifests. Head: a copy of the working tree's `src` taken 2026-12-09 15:48 (`head/src-manifest.sha256`);
Claude compared it with the tree after the run: no difference. Scripts, `summary.txt` and the classified
differences: `C:/Users/bened/ootr/work/wp-output-oracle/p3-final/`.

- 35 cases. **No unexplained difference.** The 10 cases that shuffle no floor type are byte-identical to main; the
  25 floor cases differ (143 to 263 files on main, 159 to 313 here; +16 KB to +501 KB per seed).
- To tie each difference to one change, the 25 cases were built in three steps: the head without the 24 admission
  lines (same fill as main in all 25), the head with that fill forced in, and the head.
  - **Code, same fill:** the task 23 classes with exactly the earlier counts, plus the red rupee variant
    `Obj_Clawshot_Rupee_Red` (W63, W65): its pack, rows and size entries (189), its placements 0.3 m higher (209)
    and its glow user (21).
  - **Admissions, same placements:** the eight items' packs (312), their rows (936), size entries (1848) and glow
    users (200), the size entries of the grown files (100), and the settings in the spoiler (78). The packs are
    written whether the item is placed or not: 61 to 68 KB for one contract set, 129 KB for two.
  - **Fill:** in 19 cases the admissions change the fill and everything else follows it; in 6 the fill is unchanged
    and the output is byte-identical to the forced one.
- Pack checks on every new pack: generated arrow body (W62), own table (W57), no fetch at button spots, own sender
  and client at touch spots (W60), the pouch parent is the native bundle's pouch, `IsPlayGetEventPouchMax` true
  (W63), `PlayGetEventManyTimes` true except Bombchus where it is absent (W66), no GetType, PouchActor or bundle
  fields (W65). The pouch rows equal the dump's native rows apart from the name.
- Determinism: 8 cases rebuilt, all byte-identical. Beatability: all 33 generated seeds pass; the 2
  Archipelago-style seeds run no search (as on main) and pass `check_beatable` on their placements.
- Container rule: 13 arrow, bomb and Bombchu placements at floor spots, all at BossHeart, each after its container
  by sphere and unreachable in a search without the family's providers. Nuts are exempt (W64).
- Size table: all 333 task 12 packs (17958 paths) have an entry for the pack and every member; no new name
  collides (only W58's known one). This checks that entries exist, not their values.
- **Limits of this matrix:** arrows, bombs and Bombchus reach no Freestanding or Rupee spot in the 25 cases, Deku
  Stick (1) reaches no floor spot at all, and the capacities are never on the floor (they are in the pool only with
  Scrub shuffled, and no case combines Scrub with a floor type). Their packs are written and checked; the
  placement paths for these combinations rest on the unit tests and the forced QA seeds (WP31 to WP33).

## Phase 4, task 13: bottles on the floor

Branch `feature/world-pickups-p4`, off phase 3's head `e26bfaa` (pull request 49 not yet merged; to be moved onto
main after Kareem merges it with his fixes).
Pull request 49 was merged on 2026-12-11; the branch was moved onto main `1a30b6f` (0.3.12) on 2026-12-15, see "The
branch moved onto main" below.

### Research (dump and code, Claude, 2026-12-10)

Scripts and output: `C:/Users/bened/ootr/work/wp-collection-research/bottles/` (`out/dump.txt`, `out/pool2.txt`),
outside the repository.

- In a seed's pool (six seeds, gifts shuffled through `gifts.seed_setup`): Bottle three times, Bottle with Milk
  once; they land at Chest, Token and the gift types today. Without Gift in the shuffle no bottle is in the pool.
  Ruto's Letter stayed at its own source (`LH Underwater Item`, not shuffled) in every seed and has no actor in
  `data/item_actors.toml`; no other bottle content is in a pool. **Scope of 13.1: Bottle and Bottle with Milk**
  (Claude). The pool survey of task 12 (`bundles/pool.py`) did not call `gifts.seed_setup`, so it never shuffled a
  gift; its statements about gift-only items came from the code, not from that survey.
- The grant actors (dump): `Item_Bottle` and `Item_Bottle_Milk` are on `Item_EventObject_Base` with the common item
  animation set, the Large get in chain and row, `SpecialDeal` Bottle, no bundle and no `PouchActor`. Their chain
  sets `DefaultAutoGet` and `PlayGetEventManyTimes` themselves. The contents are the registry row's `BottleItem`
  (none for the empty bottle, `MaxMilk`); both rows name `AssignableItem` BottleA. The milk's chain
  (`Item_Bottle_NoAutoSave` > `Item_Bottle`) is whole in its own pack.
- Slots: the save holds five (`BottleA` to `BottleE`, `tracker/state.py`). A generated seed has at most five
  bottles (four in the pool and Ruto's Letter), so a pickup with every slot owned can only come from given
  placements.
- The game's own floor bottle is `Obj_Bottle_Letter` only (in water, its own sender); not used.

### Built (Claude, 2026-12-10), not yet played

- **Table:** two entries, `Bottle` and `Bottle with Milk`, grant `bottle`, generated, on `[builders.item]`. No
  builder change and no new builder option: both packs build from the dump as the Megaton Hammer's did. **Admitted
  nowhere, and no floor type provides the grant type `bottle` yet** (spec 6.6); only the run seed's copy of the
  table has both.
- **Tests:** synthetic, both bottles at both contracts: the pickup grants the native bottle actor once, its
  effective pouch is the native one but for the offset, the named grant and the contract's fields, and its registry
  row is the bottle's own renamed (`BottleItem`, `AssignableItem`, `PouchSpecialDeal` kept: spec 2.5).
  `test_dump_every_table_bottle_keeps_its_native_contents` says the same over the dump; it was run for both
  bottles and passed (38 s). Targeted files only: 1293 passed, 12 skipped; ruff clean.
- Run seed WP34 (`C:/Users/bened/ootr/work/world-pickups/seeds/WP34/seed`, base seed 3402, sheet in `RUNS-p4.md`):
  its copy of the table admits both bottles at the three floor types and adds `bottle` to their `provides`. The
  forced bottles are placed directly (no Gift in the shuffle, so none is in the pool).
- For BBender to confirm (Claude's choices): the scope (two items, Ruto's Letter out), the `item` builder with no
  option of its own, admitting nowhere before the run, and that a button spot leaves `IsPlayGetEventPouchMax`
  unset (the touch contract writes it): what a button pickup does with every slot owned is to be seen in row F2.

### W67: the item decides its get on a repeat pickup too, and the decisions reviewed against it (2026-12-10)

**The rule (BBender, 2026-12-10, his words: the checks determine "how does one trigger pickup", the items determine
"how does the pickup behave after the trigger").** It is W48 and W65 said for everything after the trigger: which
get plays, whether it plays again on a later pickup, what happens at a full container. BBender on the game's ammo: the
first pickup is a small hold-up without the fanfare, later ones only the popup. He asked whether our ammo does this;
it did not, and he asked for the change in phase 4 and for a review of the earlier decisions (below).

**W67 (the rule BBender's; the build Claude's proposal, "add the change to phase 4" by BBender): no table bundle
writes `PlayGetEventManyTimes`.** It replaces that half of W63 and widens W66 from the Bombchus to every bundle.

- Before: `[builders.bundle]` (arrows, bombs, nuts, sticks) and `[builders.native_bundle]` (the red rupee's variant
  at heart spots) had `repeat_get = true`, so their pickup played its small hold-up on every pickup (read from the
  table and the builder; a second pickup of one of them in one file was never played).
- Read from the 1.1.1 dump (task 12's research output, `wp-collection-research/bundles/out/dump.txt`; Claude,
  2026-12-10): no bundle's own chain sets `PlayGetEventManyTimes` (`TBox_DekuNutBundle`,
  `Item_DekuStickBundle_Small`, `Item_BombBundle_Small`, `Item_BombchuBundle_Small`, `Obj_ArrowBundle_Medium`,
  `Obj_ArrowBundle_Large`, `Obj_Rupee_Red`), and none of the game's floor ammo does (`Obj_Bomb`, `Obj_DekuNut`,
  `Obj_DekuStick`, `Obj_DekuSeed`, `Obj_ArrowBundle_*`, `Obj_Bombchu`, the rupees). So the build's refusal of a chain
  that sets it true meets no table bundle. The game's floor ammo and rupees set `IsPlayGetEventPouchMax` themselves,
  `Obj_Bombchu` excepted; the chest bundles of bombs, nuts, sticks and Bombchus do not.
- Built (uncommitted): both keep builders have `repeat_get = false`; `[builders.bundle_first_get]` is removed and
  "Bombchus (5)" uses `[builders.bundle]` (its pack is unchanged by this). The option stays in the loader and the
  builder, with no builder declaring true. `IsPlayGetEventPouchMax` stays on every bundle (the other half of W63:
  collected at a full container, as WP32 BC5 played without `PlayGetEventManyTimes`).
- What changes in a seed: the packs of Arrows (5), Arrows (10), Bombs (5), Deku Nuts (5), Deku Stick (1) at both
  contracts and of `Obj_Clawshot_Rupee_Red` lose one pouch field. Not shown on the output oracle.
- Checks: `ruff format --check` and `ruff check` clean; the 63 test files touching the pickup code, 2278 passed, 107
  skipped. The full suite and the dump test over the bundles were not run.
- **Not played.** The admissions of these five items and the red rupee's variant cite rows played with the field
  (WP31 A3 to A5, C1, E1, F1, F2; WP32 BB). For the pack as it is now they rest on the Bombchus' rows with the same
  pouch shape (WP32 BC1 to BC5 at touch, WP33 K2 at a button spot). Left admitted for now; whether they stay so before
  plan 13.6 is played is BBender's call (6.6).

**Review of the decisions against the rule (Claude, 2026-12-10; read from this record, the spec, the table and the
builder, nothing played).** Not listed: decisions about scope, phases, fill policy, files and names, which say nothing
about a get.

| Decision | Against the rule? | What is so |
|---|---|---|
| W63, `PlayGetEventManyTimes` on every bundle | yes, changed by W67 | above |
| W49's touch as built (`TOUCH_FIELDS` = `tokens.POLICY`) | **yes, open** | The touch contract writes three fields; only `DefaultAutoGet` is the trigger. `PlayGetEventManyTimes` and `IsPlayGetEventPouchMax` say what happens after it, so every non-bundle item differs between a rupee spot (both written) and a heart spot (its own chain's). Seen from it: the phase 4 bottles (touch writes `IsPlayGetEventPouchMax`, a button spot leaves it unset); probably "Nothing" and a second copy of any single item. Touch without `PlayGetEventManyTimes` is played (WP32, Bombchus); touch without `IsPlayGetEventPouchMax` is not, and WP19 P1 proved touch with all three. Changing it changes every `_TouchFetch` pack and needs their rows again |
| W59, an owned shield or tunic at a heart spot | **yes, open** | The variant plays the normal get, the game's own actor at a rupee spot a small popup (WP22 B4, WP27 S): the same item behaves differently by spot. Accepted as a known difference, cause unknown. Both chains have `PlayGetEventManyTimes`; they differ in `DefaultAutoGet`, the sender and the body, so the trigger's mechanism may itself change the get (WP19 P3 lost the hold-up with the rupee's sender). If so the rule has a limit in the game and that should be recorded as such |
| The token writer's `POLICY`, W66's open point (a), plan 17.6 | **yes, open (Kareem's area)** | A Skulltula reward gets all three fields, so every ammo reward there plays its get on every pickup, Bombchus the Large one. Plan 17.6 writes "get events on repeated and full-pouch pickups" into the Token type's contract, that is, into the trigger side; A17.1 asks for unchanged token output. One of the two gives |
| W10, W49 "the full hold-up kept (W10)", spec 2.4, 6.1, plan 23.6, 23.9 | wording only | W10 says every generated pickup has the Large get. W37, W55 and W65 already replaced it by "the item's own get" for the spells, the hearts and the consumables; what is left of it is W34/W35 (songs, the Fairy Ocarina), which is a rule about those items at every check type and fits. Spec 2.4 still asks for Large in both places for every pickup |
| W34, W35 | no | the item's own row, at every check type |
| W37, W55, W65, W66 | no | each is the rule for one group of items |
| W48, W50, W51, W53, W54, W60 | no | collection, fetch and distance: the trigger |
| W6 with W50 (the game's own actor at its own type, a variant elsewhere) | no by intent | two actors for one item are where W59's difference comes from |
| W26 (P5, tier 1 pickup with both fields) | not judged | the tier step runs in the get; a property of progressive items at every spot, to be looked at when P5 is built |

Proposals for the open rows (Claude; none built, plan 13.7): the touch contract writes `DefaultAutoGet` alone, with
one probe row for touch at a full pouch first; W59 gets a probe that tells the sender's effect from the pouch's; the
token question goes to Kareem with this table.

### W67 as decided, and what follows for phase 4 (interview with BBender, 2026-12-10)

The section above was written before this interview; where the two differ, this one holds. Its rows marked "open"
are decided here.

**W67 (BBender; the wording Claude's, confirmed by him).** The location type decides how a pickup is triggered:
by touch or with the button, whether it can be fetched, and from what distance. Everything after the trigger is
the item's: which get plays, and what plays when the item is picked up again. The reference is the primary way
the item is obtained in the unchanged game. One project rule applies on top, at every location type alike: a
check can always be collected, also with a full container (`IsPlayGetEventPouchMax`, the kept half of W63).

- Note on the reference (BBender): for ammo the primary way is its loose drop (a small hold-up the first time, the
  popup afterwards). For shields and tunics it is the chest get; the loose actors a Like Like gives back are "not
  the usual item get" and are not the reference.
- Scope (BBender, 2026-12-10: "such a type of check should overwrite the after trigger behavior"): W67's "the
  item decides" holds where the check is a pickup lying in the world (Freestanding, BossHeart, Rupee, a Gold
  Skulltula's reward). Where the check is given by an event (the Gift types: NPC, song, cutscene and boss gifts;
  a chest's opening), the event owns what is shown after the trigger and overrides the item's get, as today:
  Saria's gift shows its in-scene text box and no hold-up whatever the item (WP-G1). This was already so by W49
  (the Gift contract is `event`) and W65 ("chests, gifts and cutscenes are not affected"); nothing in plan 13.5
  to 13.10 touches an event's presentation.
- W67 replaces W10 (and spec 2.4's "full item get"), the repeat half of W63, and takes in W66 and W65. W34 and
  W35 stand: the Large get of the songs and the Fairy Ocarina was decided for those items at every check type.

| Question | Decision (BBender, 2026-12-10) | Claude's recommendation |
|---|---|---|
| `IsPlayGetEventPouchMax` on every bundle | stays: a check can always be collected, also with full ammo | the same |
| The touch contract's two get fields | `PlayGetEventManyTimes` goes, `IsPlayGetEventPouchMax` stays; bottles at a button spot with every slot owned are settled by their own row | the same |
| When, and the admissions meanwhile | both changes in phase 4, one run list with the bottles; the ammo and the red rupee's variant stay admitted on the branch; the pull request only after the rows pass | the same |
| The ammo change already built in the shared working tree | kept; the plan says so (13.5) | the same |
| W59, an owned shield or tunic | reopened. The reference is the chest get; a chest row with the item already owned is played, then the representation that differs is fixed, the fix decided after the row | Claude had recommended keeping W59 accepted; the reference is BBender's |
| Gold Skulltula rewards | into phase 4, Kareem asked in the pull request ("i think he will agree"). Unchanged: the Skulltula comes back when its reward was not picked up, the reward can be fetched with the Boomerang and the Hookshot, it is collected by touch; after the trigger the item decides | Claude had recommended phase 6 |

- Read from the records for the reference: in the unchanged game a chest whose shield is already owned gives rupees
  instead (Kareem, the shield grave, `plans/rounds/r7-overview.md`); in a seed a changed chest gives the placed item
  on both branches (`plans/rounds/r5-seeds.md`). No played row says what that get looks like with the shield owned,
  so the chest row is needed.
- **Built:** the ammo change only (the section above). **Not built:** the touch contract (plan 13.6), the token
  writer (13.7), anything for shields and tunics (13.9), the help texts (13.10). BBender, 2026-12-10: another agent
  is working on phase 4 in this working tree and builds them from the plan; the agent of this review made no
  further code change after the ammo one.
- Plan tasks 13.5 to 13.10 (`docs/specs/world-pickups/plan.md`) replace the 13.5 to 13.7 written before the
  interview. Spec 2.4 and the W10 rows are reworded.
- Consequence not yet looked at: the token writer's `POLICY` is also the builder's `TOUCH_FIELDS`
  (`pickup_builder.TOUCH_FIELDS = tokens.POLICY`), so 13.6 and 13.7 may be one change in the code; and jail keys
  check `PlayGetEventManyTimes` on their source pouch (`patch/jail_keys.py`), which 13.7 must not break.

### Plan 13.6 and 13.7 as built (Claude, 2026-12-10): one change, the two-field policy

`tokens.POLICY` is `DefaultAutoGet` and `IsPlayGetEventPouchMax`; `PlayGetEventManyTimes` is no longer in it.
`pickup_builder.TOUCH_FIELDS` is that policy, so the touch contract (13.6) and the Skulltula reward pouch (13.7) change
together. Jail keys keep their three fields in a constant of their own (`jail_keys.KEY_POLICY`): they are keys with a
count, not world pickups in W67's sense, and their output is unchanged.

Differences in written files against the phase 3 head (deliberate, W67):

- every `Obj_Clawshot_<actor>_TouchFetch` pack (rupee spots): the pickup's own pouch member holds two fields where it
  held three. Whether the get plays on a repeat pickup is now what the item's own pouch chain says (the bottles set it,
  the bundles and single items do not).
- every Gold Skulltula reward pack (`tokens.build`): the same, on the reward's derived pouch member.
- button packs (`Obj_Clawshot_<actor>`, heart spots): byte-identical; the frozen digests in `tests/test_pickup_table.py`
  did not move.

Tests: `tests/test_pickup_contracts.py` (the touch fields are the two; a touch pickup of each builder type writes no
repeated get; an item's own value stands at a touch spot, set or not set), `tests/test_tokens.py` (the policy is the
two; a reward's own value is inherited); the Skulltula mechanism tests (return, fetch, touch, token assignment) are
unchanged and pass. 47 synthetic test files, 3459 passed, 108 skipped; ruff clean. No dump test was run.

Open for Kareem (PR): the Skulltula rewards played and admitted before this change (rc.3 families, R22 packets) were
played with the repeated get written. Rows S1 to S4 of run WP35 replay the ammo case.

Run seeds WP35 and WP36 (`RUNS-p4.md` in the run folder) replace WP34, which was built before this change and never
played. The remake's Lon Lon Ranch has three shuffled Skulltulas (Tree, Tower, House Window), so the 13.8 Skulltula
rows are three rewards there.

### The branch moved onto main (2026-12-15)

Pull request 49 was merged with its three commits unchanged, so the move was a fast-forward of the branch to main
`1a30b6f` with the uncommitted phase 4 tree stashed and restored. One conflict, in `patch/jail_keys.py`: main added
`SHARED_PARENT` and this branch `KEY_POLICY` at the same place; both are kept (Claude). After it: ruff clean; the 52
synthetic test files that touch the pickup, token and jail key code, 1891 passed, 205 skipped. No full suite, no dump
test.

Both run seeds were rebuilt from the moved tree (`seeds/WP35-main`, base seed 3503 after the tool's retries;
`seeds/WP36-main`, base seed 3611). Every generated pickup pack of the rebuilt WP35 (`Obj_Clawshot_*`) is
byte-identical to the one in the first build, so the rows played before the move were not replayed (Claude).

### Runs WP35 and WP36 (plan 13.3 and 13.8; played by BBender on Longshot 4.1.0, 2026-12-10, 11 and 15)

Sheet and per-launch results: `C:/Users/bened/ootr/work/world-pickups/RUNS-p4.md`. Launches wp35a to wp35d ran on the
first build (tree on `e26bfaa`), wp35e, wp35f and both wp36 launches on the rebuilt seeds. Counts, slots and flags
were read by Claude from each run's save; the gets are BBender's words.

| Row | Where, what | Result |
|---|---|---|
| wp35a T1 to T3 | Bottle, Bottle with Milk, Bottle at rupee spots (one fetched) | touch, full hold-up; three slots in pickup order, the milk kept |
| wp35a N1, N2 | Deku Nuts (5) twice at rupee spots | small hold-up, then the popup only; nuts 6 |
| wp35a BF | Bombs (5) at a rupee spot, bag full | small hold-up, collected, bombs unchanged, spot empty |
| wp35a T6, T7 | a bottle at a rupee spot with five slots owned | collected with the full get and lost; no slot changed |
| wp35a T8 | map change, and save, title, Continue | every collected spot stays empty, bottles kept |
| wp35b B1 | Bottle with Milk at King Dodongo's heart | button, full hold-up; the save's bottle intact, the milk in the next slot |
| wp35c F1 | Bottle at the ranch heart piece | button, full hold-up, first slot |
| wp35c S1, S3 | Skulltula rewards: first Bombchus (5); Deku Nuts (5) fetched from the window | full hold-up; small hold-up; both sources closed |
| wp35c S2a | reward left lying, ranch left and entered | the Skulltula is back |
| wp35c S2b, S4, wp35c3 S5 | a second Bombchus (5) from a Skulltula | **failed**: popup only, Bombchus granted (10, then 15), but the reward stays lying, the source's two records stay unset and the Skulltula returns. No detour before S5 |
| wp35d F2 | Bottle at a heart piece with five slots owned | full get, collected and lost; no slot changed |
| wp35e H1, H2 | Arrows (10) twice at heart spots | small hold-up, then the popup only; arrows 9 to 29 |
| wp35f H3 | Arrows (10) at a heart spot, 30 of 30 | small hold-up, collected, arrows 30, spot flag set |
| wp36a P1 to P6 | one first pickup per builder type at rupee spots (item, song, ocarina fetched, equipment, native_get, custom) | each its own get, by touch; all spot flags set. P4 (Kokiri Sword, shop back corner) played text and sound without the hold-up pose |
| wp36a P7, P8 | an owned Boomerang and an owned Kokiri Sword at rupee spots | small popup, spot empty (BBender: passing) |
| wp36b R1, R2 | the red rupee's variant twice at heart spots | small hold-up, then the popup only; rupees 28 to 68 |
| wp36b X1, X2 | an owned Hylian Shield and an owned Goron Tunic from chests (13.9's reference) | the full hold-up, both |

Found:

1. **A Gold Skulltula reward that plays only the popup is not used up** (S2b, S5). Rewards that played a get event
   closed their source. The token mechanism completes on the pickup's death reason 10 (`PickedUp`, `patch/tokens.py`);
   a popup-only pickup evidently does not end that way. Rupee spots are not affected (N2). It comes from plan 13.7.
   Not fixed yet.
2. The hold-up pose is missing at `KF Kokiri Shop Back Corner Rupee` (wp35a T6, wp36a P4; other spots with the same
   kind of pickup played it). BBender, 2026-12-15: it looks like a touch pickup taken while airborne, so probably a
   small ledge at this spot. Cause not shown.
3. A bottle picked up with every slot owned is collected and lost at both contracts. A generated seed has at most
   five bottles (research above), so only given placements reach it.

### Research and probe run WP37: why a popup-only Skulltula reward is not used up (Claude, BBender; 2026-12-15)

BBender, 2026-12-15, asked for a real fix to be researched before the repeated get is given back to the rewards.
Scripts and output outside the repository: `C:/Users/bened/ootr/work/wp-collection-research/token-popup/`. The token
graph was decoded there with dt-12345's `ainb` (GPL-2.0), unmodified, in `C:/Users/bened/ootr/work/third-party/`;
nothing of it is in the repository.

- Read from the 1.1.1 dump: `Item_Token_Gold.root.ainb` (SHA256 as pinned in `patch/tokens.py`) asks
  `QueryDeathIsDead`; when dead, an integer selector on `DeathReason` sends the value 10 to the sequence
  `OneShotGoldTokenDeadAfter`, `ExecuteDeathSignalDeathProcedure`, and every other value to
  `ExecuteGenericSetResultNone`. The selector has this one case. The token's death table differs from the loose
  drops' (`DropItem`) in `PickedUp`: `IsWaitForSignal` true.
- Probe seed WP37 (`probe_seed.py`): a copy of `seeds/WP35-main` in which the selector's default names the
  completion sequence too (one 4-byte value at file offset 0x7e4, 6 to 8), in every pack of the seed that holds the
  graph, the dump's `Obj_Token_Gold` pack added with the same change. Sizes unchanged.
- Run wp37a (BBender, Longshot 4.1.0, from the save of wp35c3: Bombchus 15, tower Skulltula open): the tower's
  Bombchus (5) played the popup only and **the reward disappeared**; the save holds Bombchus 20 and both records of the
  source (Hash 2730878115209290675 and its xor 2) set. The log shows the reward pack's `mods:` line.
- So a popup-only pickup does end the reward with a death, of a reason other than 10. The graph ignores it and the
  `PickedUp` procedure's wait for the signal fits the reward left lying, visible and dead (Claude's reading; which
  reason either pickup path uses is not shown by the files).
- Rest of wp37a (BBender): the tower Skulltula stayed gone after going to the Market and back, and after save, title,
  load.
- Not a fix as probed: with the default changed, every death of the reward closes its source, also one that grants
  nothing (a fall into an abyss), where today the Skulltula returns.

### Decisions after the run list (BBender, 2026-12-15; each Claude's recommendation unless said)

| Question | Decision |
|---|---|
| Plan 13.9, owned shields and tunics | Accepted as it is. The reference (wp36b X1, X2): an owned Hylian Shield and an owned Goron Tunic from a chest play the full hold-up. At heart spots the variant plays the normal get (WP22 B4); at rupee spots an owned one gives the small popup (WP27 S), as every owned item does there (wp36a P7, P8, which BBender passed). Nothing is built; W59's difference stays accepted. |
| A bottle with every slot owned | Recorded as a known limit, no fill rule: collected and lost at both contracts; a generated seed holds at most five bottles. |
| The bottles' admission (plan 13.3, 13.4) | Both admitted at Freestanding, Rupee and BossHeart. |
| The Skulltula reward that plays only the popup | A real fix to be researched first (BBender's choice; Claude had recommended giving the repeated get back). Research and probe above; how to go on is open. |

Built for the admissions (Claude, 2026-12-15, uncommitted): `data/world_pickups.toml` (the three floor types provide
`bottle`; each bottle's three admissions cite its WP35 rows, the pairing not played itself reads "inferred from");
`tests/test_pickup_table.py`, `tests/test_pickup_builder.py`, `tests/test_pickup_table_writers.py` (the pinned
palettes hold the two bottles last; the test that kept them unadmitted now asks for the three admissions). Ruff
clean; the 52 pickup, token and jail key test files, 1897 passed, 205 skipped. No full suite, no dump test.

### The Skulltula rewards keep the repeated get; rerun WP38 (BBender, Claude; 2026-12-16)

Decision (BBender, 2026-12-16, Claude's recommendation, "option C"): the repeated get is given back to the Gold
Skulltula rewards now, and the real fix (a reward that may end with the popup alone and still closes its source) is
proposed to Kareem in the phase's pull request, not built here. This takes plan 13.7 back: W67 holds at the floor
types and does not reach the Skulltula rewards. W66's open point (a) stays as it was before phase 4: a Bombchu reward
from a Skulltula plays its Large get on every pickup.

Built (Claude, uncommitted):

- `patch/tokens.py`: `POLICY` is main's three fields again (`DefaultAutoGet`, `PlayGetEventManyTimes`,
  `IsPlayGetEventPouchMax`), with the reason beside it; `patch/jail_keys.py` is main's file again (it imports that
  policy).
- `patch/pickup_builder.py`: `TOUCH_FIELDS` is its own constant of two fields, no longer the token policy. The floor
  packs are unchanged by this.
- Tests: `test_tokens.py` (`test_the_pickup_policy_keeps_the_repeated_get_that_closes_the_source`: a reward whose
  own pouch says false still resolves to true), `test_pickup_contracts.py` (the touch tests read `TOUCH_FIELDS`; the
  two constants are pinned apart). Ruff clean; the 52 pickup, token and jail key test files, 1897 passed, 205 skipped.
- Output: the Skulltula reward packs are main's again for the same placements, so phase 4 changes no token output
  (A17.1 holds again). Seed `WP38` (WP35's settings and forced placements, base seed 3503) against `WP35-main`: only
  the 14 `Obj_GoldSkulltulaDrop_*` packs and the size table differ, every other file is byte-identical.

Run wp38a (BBender, Longshot 4.1.0, 2026-12-16, seed `WP38`, save child-lon-lon-ranch-malon; sheet in `RUNS-p4.md`):

| Row | Result |
|---|---|
| S1 tree, Bombchus (5), first | as expected: touch, full hold-up |
| S2a tower, reward left lying, Market and back | as expected: the Skulltula is back |
| S2b tower, second Bombchus (5) | as expected: full hold-up again, the reward is gone |
| S3 house window, Deku Nuts (5), fetched with the Boomerang | as expected: carried back, collected, small hold-up |
| S4 Market and back | as expected: all three gone |
| SV (Claude, from the save) | Bombchus 10, nuts 3; each source's two records set: Tree 341792603838029977 and ...979, Tower 2730878115209290675 and ...673, House Window 15889002414176907668 and ...670 |

Issue 1 is closed by this for phase 4. The floor rows were not played again: no file they load differs.

For Kareem (pull request): the finding (a Skulltula reward's source closes only on a death of reason 10, the one a
get event ends in; probe WP37), the possible fix and what it needs (a second case or a reward-own death table so that
a reward lost into an abyss does not close its source; an AINB written or patched; its size), and plan 17.6's wording,
which keeps "get events on repeated and full-pouch pickups" for the Token type.

Plan 13.10: spec 2.4 and W10 already read "the item's own get"; `docs/settings.md` got a paragraph on repeat pickups
at the floor kinds and at Gold Skulltulas and on the bottles. The command line's one-line help for `--shuffle` is
unchanged (it names the kinds only).

End of phase 4 checks (Claude, 2026-12-16, uncommitted tree on main `1a30b6f`): `ruff format --check` and
`ruff check` clean; the full synthetic suite, 8063 passed, 1186 skipped, 3 failed. Two were
`test_world_rupee_routes.py`'s pinned rupee palette, which lacked the two bottles (added; the file passes, 52). The
third, `test_tracker_supply_words.py::test_each_source_renders_without_raw_region_or_rule_names`, fails the same way
on a clean checkout of main `1a30b6f` on this machine ("collect in Dampé's grave" not in the rendered words) and
touches nothing of this phase. No dump test was run in this session.

## Phase 5, tasks 15 and 16: progressive copies outside chests

Branch `feature/world-pickups-p5`, off phase 4's head `e847515` (pull request 51, open). W47 proposed phase 6 before
phase 5; BBender asked for phase 5 now (2026-12-16), so the Token part is built on the Token adapter as it is.
**State (2026-12-22): built, played by BBender on Longshot 4.1.0 and admitted** at rupee spots, heart pieces, boss
hearts, seven gift shapes and the event-opened chest ("Played" sections below). One fault was found in play and
fixed (the name read too early, run wp39a). Skulltula rewards stay with phase 6 (W74). Until the admissions the
branch's output was the same as phase 4's (output oracle below, 2026-12-17); with them it differs wherever a
destination kind other than Chest is shuffled.

### Decisions (Claude's proposals, 2026-12-16; BBender's answers, 2026-12-21, below the table)

| # | Decision | Proposed by |
|---|---|---|
| W68 | **A chain is one table entry and one generated pickup per chain** (W26), on the first tier's actor, with identity `named`: the pack is the first tier's own, the registry row keeps the name of its pack, and the pouch fields `PlayGetEventManyTimes` and `IsPlayGetEventPouchMax` are written for the grant type `progressive` whatever the contract says, since every copy must run the get flow. A fixed tier-1 world pickup is refused by the table's loader (W28). | Claude |
| W69 | **The dispatch is written only into seeds that place a chain at a world pickup or a Skulltula**, and only for those chains (`progressive_pickup.placed`). Every other seed keeps the two get flows byte for byte. | Claude |
| W70 | **The dispatch copies what the flow runs between its own add and its pick-up window** (in `Dm_SY_Get`: the tag check that opens the magic meter) for each tier, with the tier's name in the window copy, and **lists every new call in the entry points that reach it**. A call an entry point does not list failed in game before (`data/fast_start.toml`, round 13). Not run for a chain pickup: the flow's own add and `EventTriggerGetFirstExpansionMaxNumActor`'s answer for the pickup's own name (the tier's grant goes through `GetPouchContentByActorNameForTreasureBox`, as at chests). Whether a capacity tier then shows its count as at a chest is a played question (rows with Bomb Bag, Quiver, Slingshot). | Claude |
| W71 | **Gifts: one mechanism, in the step's own flow.** The gift's add or call is copied once per later tier with the tier's name, behind the chest's tier selector (`progressive.tier_selector`, now shared), as the game's own tiered prizes do. This replaces W29's wrapper entry in the callee flow (G2): built first, it was refused at 51 of 150 gift steps, whose callee uses an entry-local actor the wrapper cannot bind. With the copies all 150 steps compile. | Claude |
| W72 | **A gift takes a chain only when its shape is admitted** (`settings.toml [progressive_gifts.shapes]`, empty now; `gifts.restrict_progressive`). A shape is the step's call or add, plus `+query` or `+actor` when the step's flow lacks the Bool query or the `GameDataActor` and the patch adds it. 62 shuffled gift checks have 29 shapes (`p5-probe/gift_shapes.txt`). Whether one played gift admits its shape for all gifts of that shape, or each gift is its own row, is BBender's call (W31 is the precedent for inference). | Claude |
| W73 | **The event-opened chest** (`Obj_TBox_A_01_memo11`, `Hyrule Field Chest (Obj_Heart_Piece)`, opened by `HrlField_Note_11_Treaurebox_D_T`) binds through its own event once `chest_openings.PLAYED_EVENT_OPENED` names it; empty until its row is played. Lifting it also lifts the dungeon key hold at that chest (`restrict_event_openings`); no key was looked at there. | Claude |
| W74 | **Skulltula rewards: the dispatch is in place, the reward rows are not.** `generate/tokens.py` refuses chains, and five of the eight first tiers match no existing reward family (probe `p5-probe/token.py`: Hookshot is `fixed_major`, Wallet and Bomb Bag `fixed_capacity`, the others none). The run seed adds Hookshot and Wallet at run time; rows and families for all eight are left to the Token work of phase 6 or to a decision after the played rows. | Claude |

BBender's answers (2026-12-21, asked one by one with the alternatives):

- **W68: confirmed, with an open wish.** One pickup per chain on the first tier's model, every copy plays its get. To
  revisit later: the floor model showing the tier the player will get (a model switch at run time; not researched,
  its own task).
- **W69: confirmed, by placement.** BBender first recalled W18 (by settings). Kareem's decision of 2026-12-10
  (`plans/rounds/r29-pr49.md`, commit `ff053959`) replaced W18 for world-pickup packs and rows with placed-only
  construction; with that shown, BBender chose placement for the get flows as well.
- **W70: confirmed; the played rows decide.** A wrong or missing count at a capacity tier (Bomb Bag, Quiver,
  Slingshot) is noted as an issue and fixed after the runs.
- **W71: confirmed.** The in-flow copies replace W29's wrapper for all gift steps.
- **W72: by shape.** One played gift admits every gift of its shape; a shape without a played gift stays closed.
- **W73: changed.** Not one row for both: what a dungeon key needs at this chest is checked, a key row is added to
  the run list, and the chest is released for chains and keys only after both rows pass.
  Checked the same day (Claude): a key at this chest goes through the same compiled binding as a chain
  (`keys.changes` with the chest's event as source). New dump test
  `test_dump_the_event_opened_chest_binds_every_dungeon_item_family_through_its_own_event`: a named small key, a
  hideout key, and a named boss key, map and compass each bind (passed, targeted run). Nothing more was built.
  Run seeds `WP41` (Small Key (Gerudo Training Ground); a Forest Temple key there is refused by the return
  guarantee, since the chest needs the return to child) and `WP42` (Boss Key (Fire Temple)) hold the key in the chest, rows
  G1 and H1 of `RUNS-p5.md`, both from a save kept in run wp40f just before the chest is opened. Map and compass
  take the boss key's step (a saved Bool) and have no row of their own: inference, Claude's proposal.
- **W47, asked again 2026-12-21:** BBender asked whether to pause and do phase 6 first. Claude advised against: the
  tier picking is in the get flows, not in the Token adapter, and the reward rows are deferred (W74). The three
  Skulltula rows of this phase are an early signal and admit nothing; the admitting rows are phase 6's.
- **W74: phase 6, all eight.** The three Skulltula rows are played now as proof of the dispatch; reward rows and
  families for all eight chains are built with the Skulltula adapter in phase 6. Plan 15.6 stays open in this
  phase's pull request, with this reason.

### Played: runs wp39a and wp39b (BBender, 2026-12-21, Longshot 4.1.0, new game, Kokiri Forest rupee spots)

- **wp39a (seed WP39, base 3902): failed, and showed the cause.** `mods:` lines for both get flows in the log. Rows
  A1 to A4 looked right (Hookshot, Longshot, Goron's Bracelet, Silver Gauntlets). A5, the third Strength copy
  (walked into, not fetched): the text said Goron's Bracelet, nothing new granted (save: Silver 1, Gold 0). A6, a
  Magic copy: the text said Golden Gauntlets on the Magic model. A7, Magic: the first meter. Every row fits one
  cause: the dispatch's String64 switches, placed right after `EventTriggerSetOwnNameToMessage`, read the name the
  pickup taken **before** left in `UI_MessageTargetActorName`; the latch's own name is not stored yet at that
  point. A1 to A4 passed only because two copies of one chain lay next to each other.
- **Fix (Claude):** `patch_dispatch` puts an `EventSystemActor.EventWait` of `SETTLE_FRAMES` = 3 frames (the
  flows' own short waits are 1 and 3) between the latch and the first switch. In a seed with the dispatch every
  pickup waits those frames, chain or not. The synthetic walk now models the late name (`before=`, and the name
  taking effect at a wait or a window): the old dispatch fails it as the game did. Not shown: why the name is
  late (a deferred action or a later writer), and that fewer frames would do.
- **wp39b (seed WP39B, base 3902, the fix, no two neighbouring spots of one chain): A0 to A9 as expected.**
  Hookshot, Goron's Bracelet, Longshot, magic meter (shown), Silver Gauntlets (fetched with the Boomerang), double
  meter, Golden Gauntlets; menus agree; all seven spots empty after the Lost Woods and back; no pause noticed
  before the hold-up. Save read by Claude: `IsGet` 1 for Hookshot, Longshot, the three Strength tiers, both Magic
  items; `PlayerStatus.MPMax` 480 (the sheet's expected 48 was Claude's wrong unit; wp39a's save had 0 before any
  Magic grant). World and hold-up models are the first tier's at every copy, as W68 says.
- This shows plan 15.7 for touch spots: a chain pickup starts the get flow and the dispatch picks the tier. Which
  of the two flows ran is not told apart by these rows.
- Open from this: the ocarina receipt (`ocarina_pickup.patch_receipt`) reads the same name after the own add; in
  `Dm_SY_Get` a get window lies between, in `Dm_SY_Get_WithoutPlayer` it was not checked whether anything that
  takes time does. Not looked at further here.

### Played: phase 5, runs wp40b to wp43j (BBender, 2026-12-21 and 2026-12-22, Longshot 4.1.0, build 1.1.1)

Seeds `WP40` (base 4013, rebuilt with the fix), `WP41` (4101), `WP42` (4201), `WP43` (4301); sheets in
`C:/Users/bened/ootr/work/world-pickups/RUNS-p5.md`. Every run starts from a library save. After each run Claude read
the flags from the run's `progress.sav` (`ootr/work/world-pickups/tools/save_probe.py`; the bridge of earlier phases
does not answer on Longshot 4). "As expected" below is BBender's word for what was shown; the flag is Claude's
reading. Before each launch Claude read the save and corrected the sheet's expected tier where the save index had
been read wrongly (B1, C2, D4, D5, F4).

| Row | Run | Where (type) | Chain, owned before | Shown and granted | Save read |
|---|---|---|---|---|---|
| B1 | wp40b | LLR Freestanding PoH (Freestanding, button) | Bomb Bag, the 30 one owned | Bomb Bag 40 | `IsGet` 1 |
| B2, B3 | wp40b | LLR GS Tree, LLR GS Tower (Skulltula) | Hookshot, none | Hookshot, then Longshot | both 1 |
| B4 | wp40b | LLR GS House Window (Skulltula, fetched) | Wallet, none | Adult's Wallet | 1 |
| B5 | wp40b | Song from Malon (gift) | Scale, none | Silver Scale, scene ends as usual | 1 |
| B6, B7 | wp40b | | | spot and Skulltulas gone after Hyrule Field and back; menus agree | |
| C1 | wp40c1 | Deku Tree Queen Gohma Heart (BossHeart) | Strength, none | Goron's Bracelet | 1 |
| C2 | wp40c2 | Dodongos Cavern King Dodongo Heart (BossHeart) | Slingshot, the 40 bag owned | Bullet Bag 50 | 1 |
| C3 | wp40c3 | Jabu Jabus Belly Barinade Heart (BossHeart) | Magic, a meter owned | double meter | `MPMax` 240 to 480 |
| D1 | wp40d1 | Kak Anju as Child (gift) | Wallet, none | Adult's Wallet | 1 |
| D2 | wp40d2 | Song from Impa (gift) | Scale, none | Silver Scale | 1 |
| D3 | wp40d3 | LW Target in Woods (gift) | Strength, none | Goron's Bracelet | 1 |
| D4 | wp40d4 | HF Ocarina of Time Item (gift) | Bomb Bag, the 30 one owned | Bomb Bag 40 | 1 |
| D5 | wp40d5 | HC Great Fairy Reward (gift) | Magic, a meter of 240 owned (no Magic item flag in that save) | double meter | `Item_FairyBless_MPDouble` 1, `Item_FairyBless_MP` 0, `MPMax` 480 |
| E1 | wp40e | Kak Impas House Freestanding PoH (Freestanding) | Quiver, the Bow owned | Quiver 40 | 1 |
| E2 | wp40e | DMT Freestanding PoH (Freestanding) | Strength, the Bracelet owned | Silver Gauntlets | 1 |
| F4 | wp40f | Hyrule Field Chest (Obj_Heart_Piece), opened by its own event | Slingshot, the 40 bag owned | Bullet Bag 50 | 1 |
| G1 | wp41g | the same chest | Small Key (Gerudo Training Ground) | a small key, the text names the Training Ground | its `SmallKeyNum` 0 to 1, `TotalNum` 1, `IsGetSmallKeyOnce` 1; every other dungeon 0 |
| H1 | wp42h | the same chest | Boss Key (Fire Temple) | a boss key | `DungeonInfo.FireTemple.IsGetBossKey` 1, every other boss key flag 0 |
| J1, J2 | wp43j | Kak Impas House Freestanding PoH, Kak Windmill Freestanding PoH (Freestanding) | Scale, none | Silver Scale, then Golden Scale | both 1 |
| J3, J4 | wp43j | Kak Anju as Child, Kak Man on Roof (gifts) | Wallet, none | Adult's Wallet, then Giant's Wallet | both 1 |

- **Nothing failed.** World and hold-up models are the first tier's at every copy (W68). No count was wrong at a
  capacity tier (W70: Bomb Bag, Quiver, Slingshot).
- D5, while played: the screen showed a single meter before the fairy's gift, as the save says.
- G1: the key counter appeared on screen and did not go up (BBender: Link is not in that dungeon's area). Not
  compared with a key from an ordinary chest outside its dungeon. The save holds the right count.
- H1: BBender's message named the row G1; Claude takes it as H1, since the save of run wp42h holds the Fire Temple's
  boss key flag.
- J2: Claude's row said to fetch the windmill heart piece with the Boomerang. The remake's heart pieces cannot be
  fetched (`data/world/remake/ranged_pickups.toml`, BBender 2026-11-20); BBender reached it as a child with a glitch
  (infinite stick hovering), so the adult-only logic rule stands. No fetch row
  exists at a button type, and none is needed (the contract says `fetch = false`).
- **A gap in Claude's first run list, found 2026-12-21:** runs B to F played "a higher tier pre-owned" at heart
  pieces, boss hearts and gifts, but "two copies in a row" (spec 6.3) only at rupee spots and Skulltulas. Asked,
  **BBender chose one more launch** (wp43j: two heart pieces, two gifts) and **admits boss hearts without a
  two-in-a-row row**: a boss heart takes the same get flow and the same pick-up button as a heart piece, and one
  save reaches one boss room. That is BBender's decision, not a played row.
- The seven gift shapes played, by row: `GetPouchContent:GetPouchContentByActorName+query` (B5),
  `NpcCommon:NpcCommon_HandOver_NpcToPlayer_NoDisplay` (D1, J3), `GetPouchContent:GetPouchContentByActorName+actor`
  (D2), `Dm_SY_GetInEvent:GetInEvent_NotLookatObjectTurnOff` (D3),
  `PouchSystemActor.EventTriggerAddOrRemovePouchContent` (D4),
  `Dm_SY_GetInEvent:GetInEvent_Demo_NotLookatObjectEntry` (D5), `Dm_SY_GetInEvent:GetInEvent` (J4). By W72 they
  admit 25 of the 62 shuffled gifts (`p5-probe/gift_shapes.txt`); 22 shapes, 37 gifts, stay closed.
- The Skulltula rows B2 to B4 used the game's own Hookshot and Wallet actors as the reward's donor, in the seed's
  copy only. They show the dispatch at a Skulltula and admit nothing (W74).

### Played: run wp44k, and what is admitted (2026-12-22)

- **A second gap in Claude's run list, found while writing the admissions:** the Wallet's generated pickup had lain
  on no floor (row B4 used the game's own wallet actor as the Skulltula's reward; D1, J3 and J4 are gifts), which
  spec 6.1 asks of every generated item, and no library save could show Bomb Bag, Slingshot or Quiver with none
  owned. Asked, **BBender chose one more launch.**
- **wp44k (seed WP44, base 4401, new game, Kokiri Forest rupee spots, Longshot 4.1.0): K1 to K8 as expected**
  (BBender). `mods:` lines for the get flows and the five packs in the log. Save read by Claude:

  | Row | Spot | Chain | Given | Save |
  |---|---|---|---|---|
  | K1, K2 | KF Training Enclosure Northeast, Southwest Rupee | Wallet | Adult's, then Giant's Wallet | `Item_Wallet_Medium` 1, `Item_Wallet_Large` 1 |
  | K3, K5 | KF Village Pool Southwest Stones, KF Fado Perch Rupee | Slingshot | the Slingshot, then Bullet Bag 40 | `Weapon_Range_SlingShot` 1, `Item_BulletBag_Medium` 1, `Large` 0 |
  | K4 | KF Village Pool West Stepping Stone Rupee | Bomb Bag | the first Bomb Bag | `Item_BombBag_Small` 1, `Medium` 0 |
  | K6 | KF Mido Gate Pool Underwater Rupee | Scale | Silver Scale | `Item_Scale_Silver` 1, `Gold` 0 |
  | K7 | KF Village Pool Northwest Underwater Rupee | Quiver | the Bow (as a child) | `Weapon_Range_Bow` 1, `Item_Quiver_Medium` 0 |

  The first Bomb Bag from a floor pickup is the bag of 20. The chest's known fault (a first copy announcing 30,
  README "First progressive Bomb Bag") did not show here.
- **Admitted, data only** (BBender's rows; where a pairing has no row of its own, the entry says what it is inferred
  from, W8):
  - `data/world_pickups.toml`: all eight chains at Rupee, Freestanding and BossHeart. Own rows: every chain at
    Rupee (wp39b, wp44k); Strength, Scale, Bomb Bag and Quiver at Freestanding; Strength, Slingshot and Magic at
    BossHeart. Inferred: Hookshot, Wallet, Slingshot and Magic at Freestanding; Hookshot, Scale, Wallet, Bomb Bag
    and Quiver at BossHeart. BossHeart without two copies in a row: BBender's decision above. The chain entries now
    stand before the custom items in the table, so the palettes keep the custom items last.
  - `data/world/world.toml` `[native_progressive] destinations`: Chest, Rupee, Freestanding, BossHeart, NPC, Song,
    Cutscene, Boss. Not Token (W74).
  - `data/settings.toml` `[progressive_gifts.shapes]`: the seven shapes above.
  - `chest_openings.PLAYED_EVENT_OPENED`: the Hyrule Field chest (rows F4, G1, H1), which also lifts its dungeon
    key hold; maps and compasses by inference from H1 (Claude's proposal).
- **What changes for a seed, for the maintainers to see** (Claude's reading of `generate/progressive.py`, no new
  code): a seed no longer has to shuffle Chest to hold the chains, any destination kind will do; the missing copies
  replace ordinary filler of every shuffled destination kind in world order (rupees first), so with Rupee shuffled a
  copy can take a rupee spot's rupee. The "Token shuffle requires shuffled Chest checks" wording of that error is
  now only right when no destination kind is shuffled.
- **Not played, and open:** a rupee spot as adult; two copies in a row at a boss heart; 22 gift shapes (37 gifts);
  Saria's gift; the Skulltula reward rows (W74, plan 15.6); whether fewer than 3 frames would do; the ocarina
  receipt's read of the same name in `Dm_SY_Get_WithoutPlayer`; the key counter not going up at row G1 compared
  with an ordinary chest; W68's wish (the floor model showing the tier).

### Checks on the admitted tree (Claude, 2026-12-22)

- **Fill batch (5.2):** `ootr/work/wp-fill-baseline/fill_baseline.py`, seeds 1 to 200, shuffle Chest, Gift, Token,
  BossHeart, Freestanding, Rupee, songs anywhere: 200 passed, 0 failed (`p5-admitted.json`), as the baseline. In
  seeds 1 to 3 of that batch the 24 copies each lie at: Chest 29, Rupee 16, Freestanding 7, NPC 3, Song 3,
  Cutscene 1, BossHeart 1.
- **Dump tests, run by name only** (not the full dump suite; Kareem runs it): the walk of the two real get flows
  in `tests/test_pickup_builder_p5.py` (adapted to the wait node), the dump tests of `tests/test_progressive_gift.py`
  and `tests/test_progressive_events.py` (the event-opened chest with chains and with every dungeon item family),
  and `test_flow_and_event_table_writers_keep_prior_edits_on_shared_native_units` in
  `tests/test_writer_pairs_dump.py`: all passed.
- **Output oracle not rerun:** with the admissions the output differs from phase 4 by intent, also with only Chest
  shuffled (the Hyrule Field chest takes chains and keys now). The comparison of 2026-12-17 below shows the code
  alone changes nothing.
- **Synthetic tests changed for the admissions:** the frozen palettes and ceilings (`test_pickup_table.py`,
  `test_pickup_table_writers.py`, `test_pickup_builder.py`, `test_world_rupee_routes.py`), the destinations
  (`test_progressive_logic.py`, `test_shop_logic.py`, `test_from_placements.py`, where a shop now stands for "no
  destination"), and the released chest (`test_key_model.py`, `test_dungeon_item_plan.py`, where an unknown chest
  actor now stands for "no played opening").
- **Full synthetic suite:** 8253 passed, 1192 skipped, 2 failed: the known
  `test_tracker_supply_words.py::test_each_source_renders_without_raw_region_or_rule_names` (fails on clean main on
  this PC) and `test_dungeon_entrances_ui.py::test_revealed_http_connections_never_reach_obs`, an HTTP timeout under
  the parallel run (its file and `test_tracker_http.py` pass alone, 14 passed). Ruff check and format clean.
- Plan: 15.3, 15.7, 16.1, 16.2, 16.3 ticked. Open: 15.6 and 16.6 (Skulltula rewards, W74; the event-opened chest
  half of both is done), 16.4 (not triggered: a mechanism was found).

### Built

- `patch/progressive_pickup.py` (new): `placed`, `patch_dispatch`, `changes`. After `EventTriggerSetOwnNameToMessage`
  in `Dm_SY_Get` and `Dm_SY_Get_WithoutPlayer`: a String64 switch per chain on `UI_MessageTargetActorName`, the tier
  selector, the named grant, the copied steps and window (W70). `make_seed` composes it after the ocarina receipt and
  before the ocarina's keep-time guard; the writer registry and its audit know the pair.
- `patch/progressive_gift.py` (new) and `patch/gifts.py`: W71, W72. `seed_setup` applies the gift restriction only when
  a gift type is in `destinations`, so today's seeds are unchanged.
- `patch/pickup_builder.py`, `patch/pickup_table.py`, `data/world_pickups.toml`: W68; eight chain entries admitted
  nowhere; the floor types provide `progressive`.
- `chest_openings.py`: W73.
- Admission is data only from here: a chain in a floor type's admissions, the type in `destinations`, a shape in
  `[progressive_gifts.shapes]`, the chest in `PLAYED_EVENT_OPENED`.

### Plan 15.7: the path a touch pickup takes (dump, printed nodes; `p5-probe/touch_path.txt`, `between.py`)

- `EventTriggerAddOwnToPouch` exists in two flows only, `Dm_SY_Get` and `Dm_SY_Get_WithoutPlayer`. A generated
  pickup's pack names no get event of its own (only `EventPerformerRef`), under either contract: the contract changes
  how the pickup is taken (button or touch, W48), not which flow gives it. The dispatch is in both flows.
- `Dm_SY_Get` after the name latch: Event40 `GetPouchContent:OpenGetWindow`, Event43 (tag switch), Event39
  `EventTriggerGetFirstExpansionMaxNumActor`, Event35 own add, Event181 `EventQueryCheckTagOnPouchActor` (case 1:
  Event176, the flow's own `MPOpen`), Event45 pick-up window, Event8. `Dm_SY_Get_WithoutPlayer`: Event4, Event9,
  Event3, Event0 own add, Event11 window, Event1.
- Not shown from the dump: which of the two flows the game's code starts for a touch pickup, and that it starts one
  at all for a chain pickup. The dump holds no caller to print (the start is in code); run A's rupee spot rows show
  it or fail.

### Tests and checks (Claude, 2026-12-16)

- Synthetic: all eight chains at every ownership set (none, each middle tier, the top, a higher tier without its
  first), Magic by `MPMax`, in both get flows and at gifts (call and direct add, with and without the query and the
  actor); one grant and one window per pickup, the own add skipped, other pickups unchanged; the copied meter step
  and the listed calls; refusals; the builder's rows; composition with the ocarina writers.
- Dump, run: the two real flows walked for 72 ownership cases each (`Dm_SY_Get` 187 to 302 events, 40 calls listed,
  the meter opened for tag 1 only; `Dm_SY_Get_WithoutPlayer` 17 to 92, 20 listed); every chain pickup built at every
  contract; all 150 gift steps take a chain; the event-opened chest binds all eight chains; the shared-unit
  composition test of the get flows (2 passed).
- New dump tests, run only as named above (not the full dump suite): in `tests/test_pickup_builder_p5.py`,
  `tests/test_progressive_gift.py`, `tests/test_progressive_events.py`, and the `progressive_pickup` step in
  `tests/test_writer_pairs_dump.py`.

### Output oracle for phase 5 (plan 15.5; Claude, 2026-12-17)

`C:/Users/bened/ootr/work/wp-output-oracle/build_outputs.py`, labels `p4-e847515` (a worktree at phase 4's head) and
`p5-worktree` (this branch's uncommitted tree), then `--compare`: **all 24 cases identical**, file for file (chest
only, each in-scope type alone, all six types, songs anywhere and song; 128 to 255 files a case). So the chest's
progressive output and every other output are unchanged while nothing is admitted. The tool's three "private" cases
are not part of this: they pass `private_world_pickups`, an option `make_seed` no longer has, and fail the same way
on both sides.

### End of the build part, and the run seeds (Claude, 2026-12-17), not yet played

- Full synthetic suite on the uncommitted tree: 8210 passed, 1191 skipped, 1 failed
  (`test_tracker_supply_words.py::test_each_source_renders_without_raw_region_or_rule_names`, which fails on clean
  main on this PC as well). Ruff clean.
- Plan: 15.1, 15.2, 15.4 and 15.5 ticked. Open: 15.3 (no gift shape admitted), 15.6 (the Skulltula reward rows, W74),
  15.7 (the dump does not show which flow the code starts for a touch pickup), all of task 16.
- Run seeds, built with `ootr/work/world-pickups/tools/wp_replay_seed_p3.py` from this tree; sheets in
  `C:/Users/bened/ootr/work/world-pickups/RUNS-p5.md`. `WP39` (base 3902): Hookshot twice, Strength three times and
  Magic twice at Kokiri Forest rupee spots, one fetched. `WP40` (base 4013): chains at heart pieces and boss hearts,
  Hookshot and Wallet as Skulltula rewards, six gifts of six shapes, the event-opened chest. Each seed's copy of the
  source holds the admissions its rows need; the repository holds none.
- Found while building them: a seed whose only Hookshot copies lie on child-only spots is refused by the return
  guarantee (`Search.return_safe`: an adult who skipped them cannot beat Phantom Ganon and return). That is the
  generator's existing rule and held unchanged with `Rupee` among the destinations. The run seeds therefore place an
  extra copy on each test spot and leave the pool's copies where the fill put them; a seed accepted more copies of a
  chain than it has tiers.
- Not in the run list: the Fairy Ocarina gift from Saria (the run seeds skip her farewell), an adult rupee spot, 23
  of the 29 gift shapes.

### Rebased onto main 0.3.16 (Claude, 2026-12-23, asked for by BBender)

Phase 5 was built and played on the phase 4 head `e847515a` (0.3.12). PR #51 was merged meanwhile and main moved
259 commits to `ae01d560` (0.3.16). The three commits were rebased; the old head is kept locally as
`backup/world-pickups-p5-pre-rebase` (`591633d8`). **Every played row above is from the tree before the rebase.**

- **`patch/progressive.py`.** Main replaced the chest's mechanism: the tier is now picked once at the source's entry
  (`_Compiler._select`, a snapshot with its own `GameDataActor`) and the Bomb Bag has a chest-only carrier
  (`patch/progressive_carriers.py`). Resolution: main's file, plus the shared `tier_selector` this phase needs. It
  takes the query lookup as an argument, so `_select` calls it with its own actor and the floor and gift writers
  with the chart's. The chest's output is main's, switch for switch. Claude's choice; the alternative was a second
  copy of the policy for floors and gifts.
- **`patch/gifts.py`.** Both sides added an argument to `patch_flowchart`, `flow_transform` and `file_changes`
  (`tiered` here, `bowling_previews` on main): both kept.
- **`tests/test_writer_pairs_dump.py`, `tests/writer_pair_registry.py`.** Main's rows with `progressive_pickup`
  added to the two get flows.
- **README and `docs/settings.md`.** Main no longer names testers in player text
  (`tests/test_player_words.py`): the phase's sentences say what was played and on which code, without names.
- **Found in the rebase and fixed, own commit:** with trade items shuffled, a trade source is a shuffled NPC check
  that the trade writers change, not the gift step, so a chain placed there would have had no tier picking.
  `restrict_progressive` now closes every location of a gift type without an entry in the shapes it is given, and
  `seed_setup` gives it only the checks the gift step writes. On the dump: 25 of 62 gifts open with trade off, the
  same 25 as before; 25 of 64 with child trade, the two trade sources closed.
- **Nothing was played on the rebased tree.** Open for a maintainer's call: the Hyrule Field note chest (rows F4,
  G1, H1) was played with the old chest mechanism and now goes through main's snapshot selection; a Progressive Bomb
  Bag in that chest would use main's carrier. The floor and gift writers are unchanged by the rebase.
- **Checks on the rebased tree:** ruff check and format clean. Synthetic suite: 9835 passed, 1433 skipped, 2 failed:
  the known `test_tracker_supply_words.py::test_each_source_renders_without_raw_region_or_rule_names`, and
  `test_player_words.py::test_player_words_do_not_name_testers`, which reads every `docs/**/*.md` and trips over
  BBender's local, untracked `docs/specs/`; the tracked docs hold no tester name outside its exemptions (grep).
  This phase's dump tests, run on their own: `test_pickup_builder_p5.py`, `test_progressive_gift.py`,
  `test_progressive_events.py`, `test_progressive_pickup.py` (7 passed) and
  `test_writer_pairs_dump.py -k "real_get_flows or shared_native_units"` (3 passed). Fill batch, seeds 1 to 20,
  all six shuffles, songs anywhere: 20 pass. The full dump suite and the 200-seed batch were not run on this head.
