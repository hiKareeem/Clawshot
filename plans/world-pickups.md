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
| W10 | Every generated pickup uses the full item get (hold-up pose, Large get), consumables included. Amounts and grants stay native. | Claude, accepted by BBender |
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
