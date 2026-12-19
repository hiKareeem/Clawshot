# World format

Round 2, track B (cs2b); round 3, track C (cs3c) ported the whole world and added the remake's overrides. The logic
is data (AGENTS.md rule 6): regions joined by exits, with locations (checks) and events in them, each guarded by a
requirement in a small rule language. The syntax and the meaning are OoT Randomizer's (`data/World/*.json`,
`RuleParser.py`, MIT), so its region files translate by a tool, rule text unchanged; where the remake differs, a
hand-written overrides file says so, apart from the translation. Code: `src/clawshot/world/` (`rules.py` compiles
rules, `load.py` reads the files and applies the overrides, `search.py` answers reachability, `translate.py` ports
OoT Randomizer). Data: `src/clawshot/data/world/`.

## Files

| File | Holds | Written by |
|---|---|---|
| `world.toml` | `start` (region), `goal` (a rule), `files` (the region files to load), `overrides` (the overrides file); Clawshot's own `[settings]`, `[items]`, `[helpers]`, and `[progressive]` (tiers) | hand |
| `<area>.toml` | `[[region]]` entries, then a `[locations]` table | `translate` (from `port.toml`), never by hand |
| `remake.toml` | the remake's differences and Clawshot's per-location facts (below) | hand |
| `helpers.toml` | `[helpers]`: named rules, some with parameters | `translate` (`LogicHelpers.json`) |
| `items.toml` | `[items]`: every item the logic can name, with its type and class | `translate` (`ItemList.py`) |
| `settings.toml` | `[settings]`, `[tricks]`, `[flags]`: every name a rule may test | `translate` (OoT Randomizer defaults) |
| `port.toml` | which OoT Randomizer regions go into which file (with its Banc `area`), and the commit | hand |

Round 3 ports every region of `Overworld.json`, `Bosses.json` and the twelve vanilla dungeon files (Master Quest
is left out): 35 region files, 342 regions, 1370 locations. A boss room goes with its dungeon's file.

### A region

```toml
[[region]]
name = "Kokiri Forest"
scene = "Kokiri Forest"        # optional: OoT Randomizer's scene, hint area, dungeon
hint = "KOKIRI_FOREST"
area = "KokiriForest"          # the remake's Banc folder (the census `area`), from port.toml
source = "Overworld.json:154"  # where the region came from
# dungeon = "Deku Tree"        # a dungeon's own keys, maps and compasses stay in its regions
# time_passes = true           # both day and night are reachable here
# provides_time = "day"        # entering sets this time (a blue warp)

[region.events]
"Showed Mido Sword & Shield" = "is_child and Kokiri_Sword and Deku_Shield"  # Overworld.json:158

[region.locations]
"KF Kokiri Sword Chest" = "is_child"  # Overworld.json:161

[region.exits]
"KF Outside Deku Tree" = "is_adult or open_forest == 'open' or 'Showed Mido Sword & Shield'"  # Overworld.json:207
```

Every requirement notes where it came from: the translator writes OoT Randomizer's file and line as a comment
(and copies OoT Randomizer's own comments above it).

An **event** is something that, once done, stays done; it is held as an item of its name. Several regions may
define the same event; it is held once any of them passes. A rule names an event by a quoted name
(`'Showed Mido Sword & Shield'`) or a capitalised identifier (`Time_Travel`).

`[locations]` gives each location's OoT Randomizer type (`Chest`, `GS Token`, `NPC`, ...), its vanilla item (an
`items.toml` name) and its `LocationList.py` line. Location names are OoT Randomizer's; the census
(`src/clawshot/data/locations.toml`) links them to the remake's IDs through `oot_randomizer_name`.

### Overrides (`remake.toml` and `remake/*.toml`)

The translated files stay exactly what the translator writes (`tests/test_world_translate.py` compares them byte
for byte); everything written by hand is in `remake.toml` and the files of `remake/` (round 4: `child_<area>.toml`
and `adult_<area>.toml`, one per area and logic track), applied by the loader after the translated files:
`remake.toml` first, then `remake/*.toml` sorted by name (`load.apply_overrides`). One location, exit, event,
region, key count or item may be set in one file only; a second file setting it stops the build, naming both files.
New regions are added before any exit, event or location is applied, so a file may use a region another file adds.
Each entry needs a `source` (who or what says so):

```toml
[locations."Fire Temple GS Boss Key Loop"]
rule = "can_use(Megaton_Hammer)"   # the remake's requirement
was = "True"                       # the translated rule it replaces: a change upstream stops the build
source = "03-game-data.md section 9 (Kareem and the Eurogamer guide, 2026-11-07): ..."

[regions."Deku Tree Upper Floors"]  # a remake room OoT Randomizer folds into another region
area = "InsideTheDekuTree"
dungeon = "Deku Tree"
source = "..."

[exits."Deku Tree Lobby"."Deku Tree Upper Floors"]
rule = "can_use(Slingshot)"
new = true                         # an exit the translation lacks; a changed one gives `was` instead
source = "..."

[key_counts]
"Small Key (Water Temple)" = { count = 4, source = "census: 4 key chests (N64: 6); 8 chain locks = 4 doors" }

[items."Dins Fire"]
alias = ["Magic Meter", 1]         # collecting Din's Fire also counts as one Magic Meter
source = "PouchActorInfo Item_DinFire: ExpansionAvility MPMaxUP, MPMax 24"
```

| Table, field | Meaning |
|---|---|
| `[locations."<name>"]` | a location of the translated world |
| `rule` + `was` | the remake's requirement, replacing the translated one (which `was` repeats) |
| `region` | the region the location moves to (translated or from `[regions]`), its rule unchanged unless `rule` is given |
| `type` | the remake's kind of check, as an OoT Randomizer type (the Dampé race heart piece is a chest here) |
| `vanilla` | the item the remake gives here, where it differs (the swapped Great Fairies) |
| `vanilla_fixed` | with fixed items, the tier a check whose vanilla item is progressive gives (`LW Gift from Saria`: `Fairy Ocarina`) |
| `n64_only` | the check does not exist in the remake; the reason gives the evidence. Neither shuffled nor placed; set only with evidence |
| `area` | the census area, where the remake places the check outside its region's Banc folder (`Location.area`) |
| `keep_vanilla` | the check keeps its vanilla item though its type is shuffled (D17: the Treasure Chest Game room boxes) |
| `excluded_items` | Item names this location cannot deliver. The fill checks these before reachability and during swaps/filler; unlike a logic setting, a settings-string override cannot remove them. |
| `nonprogression_only` | When true, the compiler adds every progression-class item (including generated fixed tiers) to the location's exclusions. Normal/priority items remain eligible. All fill/swap and external-placement paths enforce it; it is data policy, not an overridable logic setting. |
| `[regions."<name>"]` | a region the translation lacks, with `area`, `dungeon`, `scene`, `hint`, `time_passes`, `provides_time` |
| `[exits."<region>"."<target>"]`, `[events."<region>"."<event>"]` | `rule` with `was` (a change; `"False"` closes it) or with `new = true` (an addition) |
| `[key_counts]` | the remake's number of a dungeon's small keys, where it has fewer than N64: a rule asking for more asks for that many |
| `[items."<name>"]` | `alias = ["<item>", count]`: collecting the item also adds that many of another (an item without an alias of its own); the search counts both |
| `[helpers."<signature>"]` | `rule` + `was` + `source`: replace an existing helper (including parameterized signatures); the same helper cannot be overridden twice |

Remake-only checks use `[locations."<census definition name>"]` with `new = true`, `region`, `type`, `vanilla`,
`rule` and `source` (no `was`). The name must not already exist. They live in `remake/extra_<area>.toml`; a check
whose route is unresolved carries `keep_vanilla` with the specific reason rather than an invented access rule.
Gossip Stones are `[locations."<name>"]` too: an OoT Randomizer stone the remake lacks gets `n64_only`, a remake-only
stone `new = true` with `region`, `type = "HintStone"`, `rule` and `source` and no `vanilla`
(`remake/hint_stones.toml`). `census.hints.stone_labels()` ties each live stone to the message label it speaks.
The chest patch linker uses a definition's readable name when it has no OoT Randomizer name.
Existing region metadata can be set with `[regions."<name>"]`, `new = false` and `source`; exits, events and
locations stay intact. The tower explicitly belongs to `Ganons Castle` for dungeon-item placement.

**Key counts.** The census finds fewer small keys in three dungeons (Bottom of the Well 2 of 3, Water Temple 4 of
6, Ganon's Castle 1 of 2), and the remake's locked doors (`Obj_DoorChainLock_A_01`, one on each side of a door)
match those counts. Which N64 doors are gone is not known, so a rule's count is capped at the remake's: as long as
the remake's locked doors are N64 doors, no door needs more keys than OoT Randomizer's worst-order count or more
than the dungeon holds, so the cap never asks for fewer keys than a door needs.

`tests/test_world_census.py` checks every link’s kind and area, even for a duplicate or a loan.
For the types in `COVERED`, an unlinked world key is *pending* unless it is `n64_only` or listed
in [non_checks.toml](../src/clawshot/data/non_checks.toml). The report fails above `MAX_PENDING`.
The register distinguishes world names, repeat actors by Hash and translated refill labels.
Only world keys (including confirmed repeat-seller matches) are subtracted from the pending and
exclusion lists. Subtract these same keys when auditing `keep_vanilla` for future work.
Never use the register to delete a rule, change a placement or reject an older settings string.

### Fixed or progressive items

**Native progressive chains (Round 14, issue #13; decision Kareem, 2026-11-13; `03-game-data.md` section 47).**
Every generated seed uses the eight chains of `clawshot.progressive.CHAINS`, always on, with no user setting:
Progressive Hookshot (Hookshot, Longshot), Progressive Strength (Goron Bracelet, Silver Gauntlets, Golden
Gauntlets), Progressive Scale (Silver, Golden), Progressive Wallet (Adult 500, Giant 1000; the 200-rupee wallet is
starting equipment), Progressive Bomb Bag (Bomb Bag, 30, 40), Progressive Quiver (Bow, Quiver 40, 50), Progressive
Slingshot (Slingshot, Bullet Bag 40, 50) and Progressive Magic (single, double meter). A shuffled check's own
upgrade enters the pool as a raw copy of its family. Wherever a native fixed-tier source stays vanilla (Darunia's
Bracelet, the bag, quiver, wallet, scale and magic gifts), the pool holds the full set instead: N copies for N
tiers, each extra replacing one ordinary filler item. Copies are held to `Chest`: only a chest event can read owned
tiers before the get window (`patch.progressive`), so gifts, shops, scrubs and floor pickups never receive one,
through every fill stage, swap and filler step. `generate.progressive.normalize_pool` completes each chain the world
gives deterministically: chest rupees first, then other plain junk, each in world order, never a key, shop or refill
item, type-held item or progression item. A seed that shuffles no chests, or has too little such filler, is an
error, never a short or fixed chain. The default Chest shuffle has seven chest sources and thirteen replaced chest
rupees: twenty copies.

Logic counts only the copies: the Nth copy is tier N. A native fixed reward is a bonus outside that count, so the
fill assumes no order between it and the chests ("fixed baselines precede copies" is not a safeguard: players can
open the chests first). The bonus never downgrades: where its native path would not keep a higher tier it is
guarded to skip the grant when that tier or a higher one is owned. A copy that then finds no tier left is a
harmless leftover; no tier becomes unobtainable. A copy grants `progressive.next_tier` of the saved canonical
identities: the next tier above the highest owned (capped at the last), except that Progressive Strength gives the
missing child Goron Bracelet first (adult gauntlets do not supersede it across time travel, Kareem 2026-11-12),
Progressive Quiver and Slingshot give the missing weapon before capacity (a fixed bag upgrade is not the weapon),
and Progressive Magic gives the double meter once a spell, the Lens or magic arrows (`MAGIC_SOURCES`) opened the
native meter, never counting them as a copy.
A seed's world gets this from `[native_progressive]` `copies_only`, which `prepare_spec` sets: the loader makes
every fixed tier, and every other alias to a chain's logical item (Bomb Bag 30/40, a spell's Magic Meter), a plain
item. Names still read (a spell is still the spell), but only copies count, so `tier_forbidden` finds no
native-chain tiers to order there.
Fixed base items that share a logical counter name (`Bow`, `Slingshot`, `Bomb Bag`)
do not add that reserved counter either; only their raw-copy aliases may add it.
Native acquisition still appears in the collection/presentation record, not as a tier.

**Deliberate child-strength exception (Claude, 2026-11-13):** the world-header helper
`Progressive_Strength_Upgrade` reads native `Goron Bracelet` as child capability in seed worlds;
the quoted counted form still reads raw copies. Child bombs likewise require that native source.
Darunia's Lullaby/Saria/door route stays unshuffled even with free time travel, adds no copy tier,
and all three copies remain. Adult strength
stays copy-only. An early copy Bracelet physically works out of logic; logic never relies on it.
The return-kit minimum uses native Bracelet, not an invented first adult copy. E's native
post-boulder Darunia source-lock finding remains a dependency recorded in `rounds/r14-progressive.md`.


Presentation keeps the family label everywhere (hints, `spoiler.json`, `play-note.md`, `patch.text.item_names`,
which reads no actor pack for a family). The chest's rising model stays the family's first tier; the get window
and grant are the selected tier. Concrete tiers are collection-order dependent, so the spoiler's
`progressive_grants` lists each copy's ordered tiers, the tier given in one canonical sphere replay and whether it
was a leftover (Generating a seed), explicitly not a promise for another route.
Unshuffled capacity prizes use their native ownership-dependent Medium/Large reward in that replay;
shuffled fixed rewards stay literal. `clawshot.progressive.TIERED_GIFTS` is shared with the gift patcher.

The loader's own mechanism stays for direct `build_world` use: `world.toml`'s `progressive_items` (default `false`,
D16) and `[progressive]` tiers (`"Progressive Hookshot" = ["Hookshot", "Longshot"]`) make each fixed tier an item
that raises the logical family to at least that tier (the highest fixed tier held counts, never a sum: Goron
Bracelet plus Silver Gauntlets is 2, not Golden's 3; genuine copies still add one each), so every OoT Randomizer
rule (`Hookshot` = `Progressive_Hookshot`, `Longshot` = `(Progressive_Hookshot, 2)`) reads both kinds unchanged. A
location whose vanilla item is progressive must say its native tier (`vanilla_fixed`), or the world does not build.
Ordinary `alias` entries (a Heart Container's four Pieces of Heart, a spell's Magic Meter, key rings) still add.

`downgrade_tier_families` names conservative native-slot order constraints (adult gauntlets, scales) for items
that remain fixed; progressive copies are not subject to it.
`downgrade_tier_exemptions` excludes age-separated items: Kareem's played 2026-11-12 age-switch check
preserved child Goron Bracelet alongside adult Silver/Golden Gauntlets. Bracelet is not an adult downgrade
predecessor; MAX logical strength is unchanged. Silver → Golden and scale order remain conservative,
not gameplay proof of a downgrade. Within each remaining chain, the fill makes every lower tier mandatory:
the screen (`generate.fill.tier_forbidden`) assumes shuffled pool items and collects fixed rewards through
their real prerequisites, withholding the tested lower tier, target, later tiers and genuine family copies.
The finished seed is replayed with every location giving each lower tier withheld (`tier_order_violations`).
Native and shuffled pairs follow the same rule; an earlier collection sphere is not enough.

### Items, helpers, settings

`items.toml` lists every OoT Randomizer item: `type` (`Item`, `Song`, `SmallKey`, `Shop`, `Event`, `Drop`, ...),
`class` (`progression`, `priority` or `normal`: OoT Randomizer's advancement flag), and `bottle`, `medallion`,
`stone`, `alias` (a Heart Container also counts as four Pieces of Heart) where they apply. A `Map`, `Compass`,
`SmallKey`, `SmallKeyRing`, `BossKey` or `SilverRupee` named `... (<Dungeon>)` belongs to that dungeon.

The world header may add `[helpers]` with the same sourced rule form as the translated table.
As with its local settings/items, a duplicate generated name is rejected; existing translated
helpers are changed only through the `remake` override with its `was` guard.


`settings.toml` has three tables, merged into one namespace for rules:

- `[settings]`: OoT Randomizer settings the rules name, at its defaults (`open_forest = "closed"`, ...). A seed's
  settings may override them (`Settings.logic`), except `open_forest` / `skip_mido`, derived from `Settings.forest`.
- `[tricks]`: N64 tricks and glitches, all `false`. Turning one on is an error until it is verified in the remake
  (rule 6); the check is in `load.resolve_settings`.
- `[flags]`: OoT Randomizer `World` attributes derived from its settings (`entrance_shuffle`,
  `ensure_tod_access`, ...), at their values for its defaults: no entrance shuffle. Two are random in OoT
  Randomizer's `World` and are fixed by the translator: `skipped_trials` (all six trials active, its default
  `trials = 6`) and `selected_adult_trade_item` (`Pocket Egg`, where the unshuffled game starts the trade).

**Usable bombs (D30).** `remake/bombs.toml` guards `Bombs` with the Bomb Bag and age-appropriate
Low-or-higher lift strength: the actual fixed Goron Bracelet as child, any strength upgrade as adult.
In seed worlds the approved child-capability exception requires the native Darunia source, not a
copy Bracelet; adult strength counts copies. `can_use(Bombs)` and the Octorok bomb shortcuts share that predicate.
Bombchu helpers separately require the Bomb Bag, regardless of `free_bombchu_drops` (D30 corrected by Kareem,
Longshot 3.2.0, 2026-11-24). Local strength-gated Bomb Flowers are unchanged. This is logic, not a bag/strength grant
or gameplay patch (sections 30–31; round 22 tracker).

## The rule language

A rule is a Python expression, parsed with `ast` and never run as Python. It is compiled once, when the world is
built for a set of settings, into a test of (items held, age, time of day).

| Form | Meaning |
|---|---|
| `True`, `False` | always, never |
| `a and b`, `a or b`, `not a`, `( )` | as in Python |
| `Kokiri_Sword` | holds the item `Kokiri Sword` (spaces become `_`; `'()[]-` are dropped: `Rupees_5`) |
| `'Kokiri Sword'`, `'Showed Mido Sword & Shield'` | a quoted item, or an event if no item has that name |
| `(Progressive_Hookshot, 2)`, `(Gold_Skulltula_Token, bridge_tokens)` | holds at least that many (a number or a setting) |
| `is_child`, `can_use(Bow)` | a helper from `helpers.toml`; arguments are substituted into its text |
| `open_forest == 'open'`, `'Deku Tree' in dungeon_shortcuts`, `plant_beans` | settings: constants |
| `age == 'child'`, `age == starting_age` | the age the rule is evaluated for |
| `at_day`, `at_night`, `at_dampe_time` | the time of day the rule is evaluated at (see below) |
| `here(rule)` | an event in this region, held once `rule` passed here for either age |
| `at('Region', rule)` | the same, in another region |
| `has_bottle`, `has_stones(n)`, `has_medallions(n)`, `has_dungeon_rewards(n)`, `has_hearts(n)`, `can_live_dmg(h)`, `has_soul(x)`, `had_night_start` | built-ins, as OoT Randomizer's `State` defines them |
| `has_all_notes_for_song(s)`, `has_ocarina_buttons(n)` | `True` while `shuffle_individual_ocarina_notes` is off (OoT Randomizer then holds every button from the start); an error with it on |
| `region_has_shortcuts('R')` | `False` while `dungeon_shortcuts` is empty; an error otherwise |
| `skipped_trials[Forest]` | an entry of a setting that is a table (underscores become spaces) |
| `Time_Travel`, `Links_Cow` | a capitalised name that is not an item, helper or setting: an event |

A name is looked up in this order (OoT Randomizer's `visit_Name`): time-of-day built-ins, helpers, items, settings
(with tricks and flags), the other built-ins, events. Anything else is an error that names the rule
(`region 'X', location 'Y': unknown name Z`), raised when the world is built. So are syntax errors, a helper that
calls itself, a wrong number of helper arguments, comparing `age` with anything but an age, and a setting holding
text used as a condition.

**Settings fold.** Settings are constants, so `open_forest == 'open'` becomes `True` or `False` and the rule
around it shrinks. An `and`/`or` stops at the first operand that decides it, as in OoT Randomizer: a branch a
setting switches off is never compiled, so it may name a built-in this engine lacks (`has_item_goal`, ...);
reaching one in a live branch is an error.

**`here()` and `at()`** are OoT Randomizer's subrules: each becomes an event named `<Region> Subrule <n>`, held
once its rule passes in that region for either age. That is how "a bean planted as child lets the adult ride the
platform" works: the adult's rule asks for the event the child set.

## Reachability

`Search(world, items)` (ported from OoT Randomizer's `Search.py`): from the start region, child and adult are
searched separately. Before adult return unlocks, child uses an independent pre-pull item/event view; adult also
uses adult finds. After return, they share inventory. A region is reached for an age at day, at night or both.
An exit is taken when its rule passes for that age at that time; the target is reached at the same time, both
times if `time_passes`, or its `provides_time`. Events are done whenever their rule passes in a reached region, and
the search repeats until nothing changes. Collecting more items only adds, so the search resumes where it stopped.
An exit, event or location whose rule failed is tried again only once a count its rule reads grows (the compiler
records the item and event names each rule reads, `Rule.reads`), or, for an event or location, once its region is
reached at a new age or time of day.

**Start items.** `World.start_items` are held before any check: the five ocarina buttons when notes are not
shuffled, and Scarecrow's Song when `scarecrow_behavior = "free"`. The remake gives no starting dungeon keys.
The N64 free Fire Temple key is not carried over; its eight real keys must be collected from checks.

**Ages.** OoT Randomizer's start region `Root` is reached by both ages, and its exit to `Root Exits` needs
`is_starting_age or Time_Travel`. The other age therefore starts only once the event `Time Travel` is held, which
the Temple of Time's Master Sword Pedestal gives (an `Event` location in OoT Randomizer, an event here).

The remake gates reverse travel on Forest quest completion. `world.toml` settings `age_return_event` and
`age_return_region` name the completion event (`Defeat Phantom Ganon`, not the shuffled medal) and adult
pedestal (`Beyond Door of Time`). Until both hold, child checks/events can use only starting inventory and
items obtainable in a child-only prefix, never adult finds or their aliases. That prefix can finish before
the chosen first pull; already-collected checks can join it without granting their item twice.
An adult start has no child prefix before return. A partial world's missing gate stays closed.

`age_return_guarantee = true` (provisional default, reviewer, round 5) adds a separate acceptance proof:
cap each acquired item and declared event count in child-only collection to find mandatory minima
for `age_pull_event` (`Time Travel`), then prove adult can open return with only those counts,
starting inventory and adult checks. A compulsory child story flag persists across the pull even
when its source cannot be revisited as adult; optional history is not assumed.
This includes the pull route's child prerequisites, not optional errands. Alternative routes may yield a
conservative intersection and rejection. Off retains temporal correctness but does not promise safety after
an early pull. Child-only goals that never open travel need no return proof.

`free_time_travel = false` by default. With it on, the search shares inventory and skips the
extra return proof; `make_seed` pairs that assumption with `patch.age`. Temple Sheik stays for
the 0050 introductory timeline AND 0055 dialogue, disappears after 0055, and returns for Forest
completion/Prelude. A non-saved BoolExp supplies Presence; native Prelude deletion remains.
`remake/sheik.toml` gates the check on adult Forest completion, not medal ownership.
No quest/reward/saved default is forced. First-arrival gameplay acceptance remains pending.

`Settings.door_of_time = closed | song_only | open` (D35, default closed) is separate.
`prepare` derives its matching logic constant; contradictory `--logic door_of_time` is refused.
The child-temple override requires stones + Ocarina2 + playable Time song when closed.
Both early modes require `Met Child Zelda` (the completed Impa field send-off) and `Field Owl Arrival`
(saved `HyruleField_ArriveEntrance`, not literal owl history). Song-only additionally requires either
child ocarina + learned Time song; open requires no items. Kareem chose the open-Door physical gate
on2026-11-16; Claude approved both-mode clock protection and the complete arrival predicate
on2026-11-17 (`rounds/r16-time.md`).
`patch.door` supplies matching physical/altar gates using one unsaved A AND S expression.
Open reuses the ungated attention module for first/repeat pulls and skips the native opening scene.
Song-only retains its learned-song/melody/scene/once and Step06 path after both clock prerequisites.
All modes defer the native Fire/Water stone counter until the real Impa send-off, recount there,
and ignore later counter calls after the escape history is played. This covers stones before Zelda,
including closed mode with shuffled songs, without inventing completion or history.
Both early modes additionally extend escape/moat actor predicates through late Door states with the
native counter's Fire/Water completions and source-history guards, not an added Forest prerequisite.
Nine late Door writes are forward-only. The courtyard's native forced Step01 reset remains untouched
so stone-before-Zelda orders still reach Impa's exact-Step01 lesson; it cannot undo an actual early pull,
which needs the send-off. Bridge raising waits for send-off and cannot repeat after escape.
Closed's item gate remains native. Every mode receives the shared ordering repair, a missing-arrival
restoration only at the real send-off, and a conditional first-adult-hold clear only in the Temple's
`Market_Adult_Field_AdultToChild` transition. The native0055 set and adult Market→Field clear remain
unchanged; an adult who only warps away retains the native hold. Kaepora fast start preserves the
arrival effect omitted by its skipped owl. The clock fixes add no inventory or unrelated completion/scene history.
This is prevention for new seeds, not a save-repair pass. Kareem passed the open gate and escape/moat
order on rc.7; the additional clock corrections await four new controls.

The data-defined return kit's lower-bound inventory and staged families vary with door mode.
Both early-mode minima retain compulsory `Met Child Zelda` and `Field Owl Arrival`, matching the
clock-ready gate; earlier pulls still cannot assume optional child Saria/strength/Time-ocarina finds.
The independent first-pull oracle remains mandatory and may refuse combinations with unshuffled child-only
prerequisites. No automatic free-travel or guarantee override. The solver counts either instrument for a
learned song at either age, including Saria's Song for adult Mido. For an adult with only Fairy each response
kind is a switch (`adult_fairy_*` in `world.toml`, consumed by `remake/adult_fairy_ocarina.toml`):
FAIRY-ADULT (Kareem) played Sun's Song recognition and then Epona's Song, Song of Storms and Zelda's Lullaby
with their effects; warp arrivals are headless-verified; the rest stay inferred. Claude's 2026-12-02 ruling
keeps all nine on. The closed Door checks Time ownership separately.
See [the adult Fairy record](rounds/r26-adult-fairy-ocarina.md#policy-nine-response-switches).

**Time of day.** Without entrance shuffle OoT Randomizer assumes any time of day can be reached from wherever the
player stands, and `at_day`/`at_night` are `True` (`RuleParser.at_day`: unless `world.ensure_tod_access`). Clawshot
keeps that: `ensure_tod_access` is `false` in `[flags]`. With it `true`, the rules test the time the region was
reached at, and playable Sun's Song (`can_play(Suns_Song)`; adult Fairy only while `adult_fairy_clock` is on)
turns day to night and back; `at_dampe_time` is night (OoT
Randomizer's `TimeOfDay.DAMPE` bit, which `provides_time = "dampe"` names).

**Goal.** `world.toml`'s `goal` is a rule over items and events, without age: `Triforce`, the event of beating
Ganon (round 2's partial port used `'Defeat Queen Gohma'`).

**Key logic and the vanilla placement.** OoT Randomizer counts a dungeon's small keys for the worst order in which
its doors could be opened, so its own vanilla key layout is not always provably enough: the Spirit Temple's Silver
Gauntlets chest asks for 5 keys, and the vanilla child side holds 2. The all-check oracle holds each dungeon's small
keys, Slingshot and Hookshot from the start: vanilla puts the Slingshot and Dampé's Hookshot behind their own
no-save-warp entry guards. Separate regressions prove those refusals; generated seeds exercise normal placement.

**Dungeon-item placement modes (Round 17, #14).** `own_dungeon` retains physical Banc
attribution. `anywhere` releases ordinary small keys only; `all_anywhere` also releases
maps, compasses, boss keys and Ganon's boss key. Released items remain chest-only outside
their own Banc, with every physical copy checked against the source-opening contract. From round 21
every mode holds those types to chests inside their own Banc too (`fill.CHEST_HELD_DUNGEON_TYPES`;
a released floor-key source may keep its own native key): another kind's generic grant writes no
`DungeonInfo` flag (`rounds/r21-placement-audit.md` section 6; Kareem, 2026-11-23).
The new mode normalizes `keysanity=true` metadata; no live remake rule reads it. Existing
`anywhere` recipes retain their released metadata. The translated Fire non-keysanity
shortcut is overridden by an unconditional eight-key requirement in the remake. Boss-door rules require each dungeon's
specific boss key, so no completion-based shortcut is substituted. Source-bound event
graphs write exactly `DungeonInfo.<target>.IsGetMap/IsGetCompass/IsGetBossKey`, even when
the source chest's generic actor is unchanged. The default and presets stay own-dungeon.
Off-area boss-key/map/compass grants have partial played evidence, not every source/target pairing or a full
shuffled playthrough; see `rounds/r18-dungeon-items.md` and README's recent in-game checks.

**No-save-warp return certificate (Rounds 16–18).** Native data names `softlock_anchors` by age
(child Link's House or Kokiri Forest, adult Temple of Time), `softlock_virtual_regions` for nonphysical
spawn/song dispatchers, and evidenced physical `softlock_verified_regions`: the played Slingshot Room and
Dampé traps, plus Kareem's warp-only Colossus ruling. Slingshot Room entry preserves its shield rule and requires
the usable Slingshot/Boomerang/Bow exit tool; a room reward cannot provide its own entry tool.

`Search.collect_spheres(..., observe=...)` calls the observer at every inventory frontier, including the
initial state and the final fixed point. `Search.inventory(age)` exposes the correct child-prefix/shared
view. `world.softlocks.reachable_traps` reverses currently usable edges over `(region, time)` per age;
waiting is allowed where `time_passes`, never by borrowing another age's items. Reaching any physical
anchor for that age suffices. Ownership alone supplies no Farore's Wind point. Since Kareem's played
2026-11-17 indoor-song result, `softlock_warp_regions` names the song dispatchers usable from physical
regions: the checker reuses their compiled `Root Exits` rules, retaining instrument, age and time.
Neither spawn dispatcher nor Farore's Wind is in that list. The unscoped `audit` is a diagnostic ledger,
not proof that every missing graph return is a physical trap; `regions=` restricts a certificate.

`remake/child_warp_returns.toml` guards child Bolero and both-age Requiem arrivals on a held playable
Minuet, Serenade, Nocturne or Prelude. Walking arrival has the same guard before `Wasteland Near Crate ->
Wasteland Near Colossus`, not after that one-way leg. Colossus's reverse Wasteland edge is closed: Kareem
ruled it warp-exit-only at either age (2026-11-18). Child crater has no walking escape (Kareem, played).
A destination cannot supply its own escape song, the hazardous arrivals cannot rescue one another,
and adult items cannot rescue a child prefix. No walking exit is invented.

`remake/dampe_returns.toml` guards the whole grave descent with adult-usable Hookshot. The translated grave
region covers race start/course and both co-located goal rewards; neither chest can supply its own escape.
There is no reverse race return. Its windmill exit and access event require Hookshot, not the N64 Song of Time.
Ordinary `Kak Windmill` access from the village is unchanged. Native boundary facts and unresolved whole-world
audit questions are in `rounds/r18-logic.md`.

All twelve song-lesson checks conservatively require either Ocarina at either age. Kareem's
2026-11-20 adult-Fairy Minuet control played the native lesson and gave its shuffled reward;
r18 issue34 also observed adult Fairy playing Sun's Song, with Time also owned. The former adult Time-only
lesson restriction was therefore removed; source/age/story/combat prerequisites stay intact. This lesson
admission is independent of the ordinary-song `adult_fairy_*` switches.
The post-lesson `Met Child Zelda` send-off and `Ice Cavern End Chest Access` event match the lesson guard.
The moat Ocarina item and Iron Boots chest reward precede their lessons and remain ungated by it.
The Door's item requirements are independent of lesson admission. Lesson evidence: `rounds/r19-scenes.md`.

Every solo goal proof also refuses failures in the native verified-region scope. External placements,
which still skip the solo goal/first-pull proofs, run that same scoped physical-trap refusal. This changes
placements even with Token off, including Defaults; no settings string can opt out of the native policy.

## Generating a seed

`python -m clawshot --romfs <dump> --seed <n> --out <dir>` uses `clawshot.generate` and writes changed
resources under `<dir>/romfs/` plus `<dir>/spoiler.json`:

1. The world is built for the seed's logic settings; the locations whose OoT Randomizer type is in
   `Settings.shuffle` (default `Chest`, M2's chest shuffle), that have a vanilla item and are neither `n64_only` nor
   `keep_vanilla` are shuffled, every other location keeps its vanilla item. The pool is the vanilla items of the
   shuffled locations.
2. The fill (`generate/fill.py`, OoT Randomizer's assumed fill with `random.Random(seed)`), stage by stage. Each
   stage puts an item only where it can be reached holding the items a later stage places by reachability (never
   junk, whose delivery restrictions still apply without a reachability proof, and never the bomb and Bombchu
   packs before their own stage):
   1. Own-dungeon items (`dungeon_items = "own_dungeon"`) of every dungeon the return kit does not draw from:
      small keys first, then boss keys, then maps and compasses (the remake's Fire Temple needs small keys in its
      three first chests; OoT Randomizer takes boss keys first).
   2. With the return guarantee on and free travel off, the return kit: `age_return_fill_families` forward-placed
      at adult-reachable checks from `age_return_fill_inventory` plus adult pickups. Sources in
      `age_return_bypass_families` additionally need strictly adult-only destinations: strength tiers otherwise
      bypass the child's Saria/bracelet dependency and strand adult at Mido. Small keys bootstrap first, boss keys
      last. The independent first-pull oracle checks the finished placements, not just this construction. Then the
      own-dungeon items of the kit's dungeons (the Forest Temple's map and compass).
   3. Non-Skulltula location types of `Settings.location_type_items` (D27's native floor pickups:
      BossHeart/Freestanding), each filled from the first pool items it may take, as OoT Randomizer fills shops first.
   4. Type-held items (`item_location_types`: songs, shop refills, gift items), most constrained first, as one
      stage retried on its own up to 15 times (OoT Randomizer's `fill_ownworld_restrictive` for songs and shops).
      Progression items whose holds include Token remain in shared progression instead; normal held items keep
      this constrained stage so general tokens cannot consume their last compatible destinations.
      With Gift and Token enabled, the chest-safety-derived holds also include Token for independently admitted
      `token_rewards.toml` members, without admitting their chest path. Songs keep their holds. Fixed Nut/Stick
      capacities admit Scrub and Token (played Nut native30 family, structurally checked Stick native20 sibling);
      their chest hold remains (`rounds/r22-lifts.md`).
   5. D25's bomb and Bombchu packs, only where the Bomb Bag is needed.
   6. Shared progression, native-display items first (with Shop, so the second shield finds a way past Mido), then
      the tokens held to chests and Skulltulas, then the rest in seeded order (round 21: placed in seeded order,
      the last tokens found every reachable chest and Skulltula taken by earlier tokens).
      Skulltula rewards and spilled tokens participate in this same assumed fill, with the same `allowed` predicate
      and stage-local swaps; no earlier Token palette commits progression while borrowing later openers.
      Each item's candidate locations keep the seeded random order; no weight or reserved quota. Once the empty
      chests are no more than the items only a chest takes (this stage's and the filler's: released keys, maps and
      compasses), other items try their non-chest candidates first (round 21: flexible progression took the last
      chests from late maps and compasses).
   7. Remaining Skulltulas: a seeded deterministic bipartite match from the non-progression pool. Each item copy
      has edges only to locations accepted by `allowed`, including existing container screens. Match mandatory
      Token-only copies first, then optional copies in shuffled-pool order. Augmenting paths preserve capacity
      when flexible rupees compete with scarce ammo slots; excess optional ammo stays in the pool for other checks.
      No cohort is committed by a per-item existential fit, and no filler item becomes a container or progression.
   8. Priority items (restriction only), then the rest anywhere; with Shop, all filler uses restriction checks,
      native-display items last. The combined Shop stack still places priority maps/compasses before ordinary
      filler, so flexible rupees cannot consume their remaining chest destinations (Round 18, Track C).
   During restrictive stages other than the return kit, an item with no reachable location left takes one its
   stage filled earlier, if that location is reachable without the item there, which is placed again under the
   same rules (Archipelago's safe swap, `Fill.py` at `1041167c`; each item name displaced at most twice).
   A failed fill is retried with the same generator, up to 10 times.
3. The beatability search on the result: collect sphere by sphere from the start; the goal must hold. A seed that
   fails is never returned.
4. The spoiler log, JSON: `generator` (with version), `seed`, `settings`, `settings_string`,
   `placements` (shuffled locations, world order), `spheres` (the progression items collected in each sphere;
   spheres with none are left out), and `progressive_grants`: a route disclaimer `note` and, per location holding a
   progressive family, `family`, `possible_tiers` (in order), `canonical_sphere`,
   `given_in_canonical_sphere_replay` and `leftover_in_canonical_replay`. That replay walks the full search spheres
   in order (each in world order), records native bonuses' canonical identities as owned and gives each copy
   `progressive.next_tier`; no randomness.
   The search's child view before return is an independent prefix, so the replay is a labelled witness, not a play
   order or gameplay proof. `play-note.md` renders the same table.

Same seed, settings, data and generator version give the same bytes: the generator is the only randomness, and the
fill walks lists in world-file order, never a set (a test compares two interpreters with different hash seeds).

### External placements (Python callers only)

`generate.from_placements(spec, seed, settings, placements, vanilla=...)` and
`patch.make_seed(..., placements=...)` accept exactly the prepared world's shuffled
locations, with known items satisfying `fill.allowed` under the same precomputed tier/container screens as the
fill. The screen pool includes each item as many times as either the normalized generator pool or supplied
assignments provide; a remote lower tier/container is obtainable, never assumed guaranteed before its gate.
An unbuildable progressive pool is refused. Data exclusions cannot be widened by supplied assignments.
House100 remains non-progression-only unless `Settings.shuffle_100_token_reward` explicitly opts in
with Gift/NPC shuffle; its threshold100 and all explicit item/delivery exclusions remain intact.
Unshuffled sources retain their native rewards.
These calls deliberately skip local goal/age-return proofs: the external placer must prove its whole world
or multiworld. They still refuse evidenced physical traps in the native scope. They choose no hints, have no
spheres and report a null opening route; they are not certified solo seeds.
Ordinary CLI/app generation still fills and proves the seed.

Native progressive preparation and chest-only copies, source-bound key/progressive
compilers, quest-step repairs and Darunia's native bonus guard still apply.
`Nothing` and `Archipelago Item` are chest-only placeholders. For the latter,
`make_seed(foreign={location: custom_items.Foreign(player, item, own=False)})`
supplies its window text. `own=True` says “your” but remains a placeholder: no native
item is granted locally. A directly placed native progressive family instead grants
the selected tier normally. `possessive_text=True` covers the shuffled placements and every possible native tier
of their progressive families, not unshuffled native rewards.

`receive_event=True` adds the opt-in native receive event; it does not implement a
network connection, external client, slot format or progressive-selection protocol.
Caller-specific saved flags use `extra_steps`. Custom transforms compose before
native grant compilers, and new files pass through the normal guarded writer and
resource-size table. None of these optional switches changes an ordinary solo seed.

### Replayable generator settings

Generator defaults live in `data/settings.toml`, separate from the translated `data/world/settings.toml`.
`Settings.to_string()` / `from_string()` and CLI `--settings` / `--print-settings` use versioned canonical `CS1`
strings; explicit CLI options override a supplied string. Effective gift restrictions are rebuilt on replay.
The same generator/world data and seed are required; strings do not promise cross-version compatibility.

`forest=closed` is the vanilla-like default (D24, Kareem). Advanced opt-ins `closed_deku` and `open` open the
bridge only or bridge plus Mido. Legacy `--skip mido` aliases `forest=open`. The GameData bridge-control flag
and Mido flag are separate; the logic derives the corresponding `open_forest` and `skip_mido` constants.
Initial-value transforms compose before gift-added saved Bools, preserving both sets of GameDataList changes.

`songs=song` keeps songs on song checks; opt-in `anywhere` releases all twelve. Non-song gift-only items
require the sourced chest actor allowlist before leaving gifts. Native Shop displays remain mandatory.
Shop wallet predicates use the same effective-price decision as the overlay: `shop_prices=affordable`
prices shuffled offers at 10; provisional default-on `cheap_deku_shield` prices the actual Kokiri shop shield
at 10 even without Shop shuffle. Stock/release, refill and adult-only rules stay intact.
Flag sources, inference limits and pending player checks: `03-game-data.md` section 21.

Gift setup derives per-location `excluded_items` from the census grant wrappers:
direct pouch-add and ordinary GetPouchContent scenes remain eligible; show-item
hand-overs and Scrub sales exclude both ocarinas (`data/settings.toml`, source
`rounds/r11-ocarina.md`). Time Ocarina joins the existing chest allowlist from
R8-GETITEM's recorded usable chest pickup. This is a constraint inside fill and
its safe swaps, not a repair after the beatability search. Native story grants
remain possible when chests are not shuffled; existing song-only exclusivity
still applies.


The overlay writer's `make_seed` supplies the remake's actual chest pool through census actor identities and
`item_actors.toml`, not the untranslated N64 chest contents. Native shops use their catalog.
Gift checks require matching native actors, except accepted variable frog-song and first-expert
gallery prizes (fixed Rupees (20)) and explicit minigame tier families normalized to medium upgrades.
Bowling's Bomb Bag 30 counts as the bag ability; gallery Bullet Bag 40/Quiver 40 are capacity only,
not Slingshot/Bow ownership. Unresolved upgrade tiers stay vanilla. Shuffled bowling removes
the old extra native refill rows from the prepared world: two first-win prizes, then filler.

`--shuffle Freestanding` (off) adds only the fourteen anchored floor Heart Pieces (round 8,
scope confirmed by Claude). `patch.freestanding.restrict_spec` copies the spec and retypes those
census-linked `Collectable` checks; it holds original unlinked N64 floor rows vanilla rather
than treating translated counts as remake identities. Existing access rules and exclusions stay.
The five-native base palette follows D27, with later generated ocarina/song donors extending supported kinds;
Fairy Ocarina is admitted at BossHeart, not Freestanding. D27's historical floor-crash reason concerns the
specific Fire Arrow actor, not a demonstrated ban on all majors. Per-item destination intersections still apply.
Keys and event/digging hearts retain their original kinds; all age/Alternative copies of one physical floor
Hash receive the same native pickup. Section 36 records persistence limits.

## Porting OoT Randomizer

```sh
uv run python -m clawshot.world.translate --ootr E:/OOTRemake/work/r2-world/OoT-Randomizer
```

Reads `port.toml`, checks the checkout is at its `ootr_commit`, and rewrites the region files, `helpers.toml`,
`items.toml` and `settings.toml`. What it does with OoT Randomizer's data:

- Region fields `scene`, `hint`, `dungeon`, `time_passes`, `provides_time` are kept, and `area` is added from
  `port.toml`; `savewarp`, `is_boss_room` and `alt_hint` (entrance shuffle and hints) are dropped for now; any other
  field stops it.
- Locations of type `Drop` and `Event` (Deku Baba sticks, gossip stone fairies, the Master Sword Pedestal's
  `Time Travel`) become events named after the item they give; two in one region merge as `(a) or (b)`.
- `HintStone` locations (Gossip Stones) hold nothing: they are written with their rule and type `HintStone`, no
  vanilla item, and the loader builds them into `World.hint_stones` (a place to read a hint), not `World.locations`,
  so the fill and the beatability search never see them. `Hint` locations (the altar, Ganondorf) are left out.
- `settings.toml` gets every name the written rules (and all helpers) test that OoT Randomizer resolves to a world
  attribute, a setting or a trick, at OoT Randomizer's defaults, plus the few the engine always reads.
- `[flags]` values that OoT Randomizer's `World` draws at random are fixed (above).
- Its report (printed as JSON) lists `regions_not_ported`: regions of OoT Randomizer's files that `port.toml` names
  in no file (Master Quest files aside).

`test_world_translate.py` translates `port.toml` into a temporary folder and compares the result with the
committed files byte for byte, and checks no region of OoT Randomizer's world is left out, when `OOTR_DIR` points
at the checkout. Nothing in a translated file is edited by hand: the remake's differences are in `remake.toml`.

## Not carried over yet

- Savewarps, entrance shuffle.
- `logic_no_night_tokens_without_suns_song` (an `at_night` special case for Gold Skulltulas).
- Built-ins `has_item_goal`, `has_full_item_goal`, `has_all_item_goals`, `guarantee_hint`, `item_name`, `won`
  (hints and goals), and `has_all_notes_for_song`/`has_ocarina_buttons`/`region_has_shortcuts` with the settings
  that make them depend on the seed: errors if a live rule reaches them.
- Upgrade tiers beyond the explicitly mapped families (Hookshot, strength, scales, wallets,
  ocarinas and the medium minigame bags/quiver), including the second magic meter. Unmapped
  ownership-dependent grants remain vanilla; medium capacity items have no new chest admission.
