# Logic reference for ports and trackers

Clawshot's access model is reusable data, not a claim that N64 rules match this remake. This guide
maps the data and contracts for a tracker or a possible Archipelago world. Paths below are relative
to the repository root. The detailed specification is [world format](../plans/04-world-format.md);
licences and exact upstream revisions are in [NOTICE](../NOTICE).

## Data map

| Path | Contract |
|---|---|
| `src/clawshot/data/world/world.toml` | Start region, goal, file list, overrides, local settings/items/helpers and progressive tiers. |
| `src/clawshot/data/world/port.toml` | Translation inputs, Banc area mapping and pinned OoT Randomizer commit. |
| `src/clawshot/data/world/*.toml` region files named by `port.toml` | Translated regions, exits, events and location metadata. Do not hand-edit these generated files. |
| `src/clawshot/data/world/helpers.toml` | Named and parameterized rule helpers, translated from OoT Randomizer. |
| `src/clawshot/data/world/items.toml` | Item types/classes, aliases and properties used by search. |
| `src/clawshot/data/world/settings.toml` | Translated settings, tricks and world flags used by rules. Not the generator's user-facing defaults. |
| `src/clawshot/data/world/remake.toml`, `src/clawshot/data/world/remake/*.toml` | Sourced remake corrections, exclusions, new regions/checks, items and helpers. |
| `src/clawshot/data/settings.toml` | Generator defaults and placement restrictions; distinct from translated logic defaults. |
| `src/clawshot/data/locations.toml` | Placement identity definitions and links to world location names. |
| `src/clawshot/data/location_names.toml` | Player-facing labels, directions, physical IDs and map-floor descriptions. Presentation is not a new identity or access rule. |
| `src/clawshot/patch/gift_rules.toml` | Event grant identities and patch policies for supported gifts. |
| `src/clawshot/patch/logic_world.py` | The one dump-free builder of the world a seed's search ran on, shared by the seed pipeline and the tracker; see [Tracker in-logic contract](#tracker-in-logic-contract). |
| `src/clawshot/data/tracker_logic.toml` | Tracker save cells → logic item names, story-step save flags, and an `unmapped` table giving a reason for every other progression name. |

Sources: `plans/04-world-format.md` sections Files, Overrides, Items/helpers/settings and Replayable
generator settings; `plans/03-game-data.md` sections Readable location names and Event gifts;
`NOTICE` for the provenance of translated data and algorithms. The world translation tool is
`src/clawshot/world/translate.py`; its inputs must match `port.toml`'s pinned commit, and the
translation comparison is in `tests/test_world_translate.py`.

### Overrides and evidence

`src/clawshot/world/load.py` applies `remake.toml` first, then `remake/*.toml` in sorted name order.
A location, exit, event, region, key count or item cannot be set in two override files. New regions
are added before their contents are resolved. A changed rule states `was` as well as `rule`; upstream
changes must not silently invalidate the correction. Overrides carry a `source` explaining the
ported file/line or remake evidence. See `plans/04-world-format.md`, Overrides.

The same specification defines `n64_only` (not a remake check), `keep_vanilla` (present but not
shuffled), `vanilla_fixed` (a concrete tier), and `new = true` (a remake addition). Preserve those
meanings in a port. Do not turn a held check into a randomized check just because it has a rule.
These fields aren’t a list of work left to do. [Non-checks](../src/clawshot/data/non_checks.toml)
include things that still matter to logic: you can borrow a mask, gather supplies or use a key
during a minigame without earning another one-time prize. The list affects the app’s exclusion
choices and the census report, not the world or the items a seed places.
The current acceptance boundary is in [settings](settings.md), with observations in
`plans/playtest/answers.md` and the [roadmap index](../plans/00-roadmap.md) plus its linked play records.
Cow work remains research only; no cow shuffle option or production check shipped
([cow research](../plans/rounds/r19-cows.md)).

**Ranged pickup audit:** the windmill platform pickup requires the existing adult
Dampé approach; child Boomerang retrieval failed in a reported test and the native Heart Piece
actor has no liftable component. The Graveyard Heart Piece's disabled Boomerang trick is also
removed. The cow-shed pickup does exist, with its own actor and map anchor in all three village
variants; its owl/Hookshot roof route is unchanged. The nonexistent Ice Cavern loose blue rupee
is excluded. Native tokens have a different, liftable pickup contract: this is not a blanket
Boomerang ban. [Per-rule evidence and unplayed alternatives](../plans/rounds/r20-audit.md).
Dodongo's torch-room route accepts plain adult arrows through its permanently lit candle: a player
played that method on Longshot 3.2.0 (0.2.6), without Fire Arrows. Child Sticks and Din's remain valid
**for those candles**. Its three candles open the room-8 door to the room-9 floor switch, which opens
the staircase door; they do not directly open the latter. The adult lobby archway bypass and unverified
Climb→Bomb Bag ledge Hover/Longshot shortcuts are closed; the lower-Lizalfos/candle and
upper-Lizalfos/timed-eye approaches remain. Din's is not admitted as staircase Bomb Flower-chain
startup: its ignition-to-manager timing is unproved. Normal explosives and carried flowers
remain; no Hammer startup or disabled movement trick is newly admitted.

**Gerudo Training Ground lobby eye:** the short Hookshot activated the entrance eye and
spawned its Blue Rupee chest (GTG-LOBBY-EYE-HS, Longshot3.2.0, reported2026-12-01). Only
`Gerudo Training Ground Lobby Left Chest` (native Hash2436665354602612279) gains the Hookshot alternative.
In supported seeds adult Link can use the Bow or Hookshot for this chest; logic still requires the Lens and magic.
The other lobby chest remains unchanged; no timed-statue or hidden-eye Hookshot method is inferred.
[Played result and scope](../plans/rounds/r25-audit.md#gtg-lobby-eye-hs-played-pass-and-dc-closed--2026-12-01).

**Shadow Temple's absent Time Blocks:** the reverse Before Boss→SoT Block edge and two
Invisible Blades recovery-heart rules are closed. The remake places no Time Blocks
in this dungeon. Its forward block-to-boss bypass was already closed; neither that guard,
the ordinary bomb bridge, the fifth-key Boss Key chest nor the boss-key door is loosened.
The unsupported heart rules gain no new physical pickup link.

**Sacred Forest Meadow's upper hole:** `can_blast_or_smash` matches Zora's Domain's cover
predicate, as approved on 2026-11-30 for the same native bomb-cover class.
On 2026-11-09, adult Link opened it with ordinary bombs. Logic also accepts the Hammer and
child Link's bombs by analogy, plus Bombchus. Those three methods weren't tried there.
The chest and Gossip Stone still require **adult Link and the Song of Time** to clear the way;
child entry alone isn't enough. The Song of Storms opens only the separate Wolfos hole.
The usual Bomb Bag and lifting requirements still apply, and only adults can use the Hammer.

**Forest Temple's blue warp:** first-clear and repeat escapes land in **Kokiri Forest**,
not Sacred Forest Meadow. Native `Dm_SY_BancChange_EscapeDungeon` Event209 and
Event212 both reserve `KokiriForest_Adult`, named start `WarpFromForestTemple`; first clear
visits the Sage Room before that final hop. The inherited direct Meadow edge is closed,
so completion no longer bypasses the ordinary Lost Woods/Mido approach. This corrects the
graph only: boss-defeat/day predicates, native warp resources and the existing clock model
are unchanged. Native-file provenance and the unplayed position-precedence limit are in
[the audit record](../plans/rounds/r25-audit.md#bw1--forest-blue-warp-native-landing).

**DMT cavern-roof Heart Piece:** adult Link must ride the bean sprout. The rule retains
`here(can_plant_bean and (plant_beans or has_explosives or Progressive_Strength_Upgrade))`,
including access to the planting spot; neither damage/backflips nor Hover Boots substitutes for it.
This requirement was confirmed in play on 2026-11-27. Child Link can plant the bean but can't
collect the Heart Piece. Logic doesn't assume a movement trick.

**Deku Sticks and Nuts: pots are not a source.** A child has sticks in logic from held or bought
Deku Sticks (`Buy Deku Stick (1)`/`(5)`, or a shuffled `Deku Stick (1)`) or from a child Kokiri Sword
kill of a Deku Baba (`Deku Stick Drop` in KF Outside Deku Tree, the Deku Tree Lobby and the Forest Temple's
two courtyards). Adult Baba kills never supply sticks: the native drop-unlock table gates dropped sticks
on childhood, with green-rupee replacements. The Boomerang's stick yield is unproven and is not counted.
On Longshot 3.2.0 with Clawshot 0.2.6 (2026-11-24), a player saw sideways sword kills give sticks and Bow/bomb kills
give nuts, including as an adult with no sword. Adult nut sources accept those real kill methods even
with Master Sword shuffle; an unowned sword never counts. Nuts have a forest-story unlock, not the stick's
childhood gate. They also come from shops or shuffled `Deku Nuts (5)`/`(10)`.
OoT Randomizer's "Stick Pot" (Goron City, Zora's
Domain, Bottom of the Well) and "Nut Pot" events are closed (`remake/pot_drops.toml`): in testing, Goron
City's pot gives one stick, refilled only by leaving and re-entering; the remake's other stick pots are the
same kind, Bottom of the Well has none, and no pot holds a fixed nut (a pot without a set drop gives one only
by chance). Loose sticks outside pots (Deku Tree grass, a Lake Hylia floor stick) are not in logic: unplayed.
The tracker's in-logic view rebuilds the same world, so it follows.
[Pot-source evidence](../plans/rounds/r21-sticks.md), [Baba drop audit](../plans/rounds/r22-tracker.md).

**Child Gold Skulltulas need a kill.** The Lon Lon Ranch and Zora's Fountain tree tokens and
Kakariko's four night tokens retain `can_child_attack` (`remake/child_gs_kills.toml`,
`remake/child_kakariko.toml`; [audit](../plans/rounds/r21-sticks.md)).
**Market Guard House is the local-pot exception:** a player broke its crate, killed the popped-out
Skulltula with a pot thrown from the same room, and walked into the token (2026-12-06, Clawshot
0.3.8 / Longshot 4.0.0). It requires only `is_child and can_break_crate`, not a carried weapon.
The native child room contains 44 liftable pots; this does not loosen either tree rule.

For the Gold Skulltula in the Deku Tree's basement back room, burn the web and deal with the
ordinary Skulltula. You don't need to blast a separate wall. Logic still requires the Boomerang
for child Link to retrieve the reward. [Back room route](../plans/rounds/r30-logic-0313.md)

Inside the Graveyard's Shield Grave, child Link can open the chest from the side past the living
ReDead without a weapon.

**Megaton Hammer as explosives and as an adult weapon (0.2.6):** every cracked wall, cracked floor
and boulder actor inherits `WallCrack`, whose damage table gives the Hammer the same rate as bombs
(100; arrows, the Hookshot, fire and most other attacks 0); bomb-grotto covers share that table.
A player broke walls of that actor, boulders and bomb grottos with the Hammer on 0.2.5. Rules whose
explosives open one of those actors read `can_blast_or_smash` (explosives or the adult's Hammer);
`remake/hammer.toml` holds the translated ones, and each entry names its actor. Ordinary enemy
fights read the world helper `adult_weapon`
(a durable blade or the Hammer), which matters only with Master Sword shuffle on. The ground Beamos
(`Enemy_Beamos`, Spirit Temple's Beamos hall and Gerudo Training Ground's Beamos room) also takes the
Hammer: a single Hammer hit destroyed one (Longshot 3.0.0, 2026-11-23). The adult's
Mirror Shield also kills it by **redirecting its beam back onto it**, not merely blocking (tested on
Longshot 3.2.0, 0.2.6); only Beamos-kill predicates gain that alternative, not cracked walls. The project lead approved
extending that kill to Spirit Anubis Room → Beyond Anubis, GTG Beamos Chest and GTG Lobby → Lava Room Front
(2026-11-25); their other fight and heat requirements stay, and no high Beamos or unidentified target gains it
([Mirror Shield evidence](../plans/rounds/r22-logic.md)).
The Spirit Temple's Silver Gauntlets chest and the exit onto the right hand both require a way to
defeat the Iron Knuckle. Five Spirit keys can open the doors but cannot clear the fight.
In the Spirit Temple's adult boulder hall, one of the five diamonds starts inside a Song of Time
block. The chest waits for the playable song; individual diamond sphere entries do not identify the blocked one.
King Dodongo (bombs, or Bomb Flowers with the Bracelet), the Shadow Temple skull pots and webs
(Hammer rate 0), eye switches, in-place Bomb Flower chains, high-Beamos Hammer reach and boss
fights keep their prior requirements. [Hammer evidence](../plans/rounds/r21-hammer.md).

**Adult Bomb Flowers:** audited Dodongo's Cavern local flower routes admit a fixed Goron Bracelet
as adult Low lift without inventing a progressive strength copy. The same played capability now
opens Goron City's Lost Woods shortcut and stops its adult Rolling Goron; other Goron City flower
routes remain conservative. In Dodongo's Cavern, ordinary adult arrows also kill the Lizalfos pairs,
so Bracelet + Bow reaches the Bomb Bag without bag explosives or a durable sword. Flowers must be
carried to each cited wall; a Hammer hitting a growing fruit does not imply transport or a working
staircase chain. No global strength/rock policy changes. [Per-rule audit](../plans/rounds/r22-logic.md).

**Lost Woods ↔ Goron City shortcut:** A normal arrow won't light the Bomb Flowers. On Longshot 3.2.0,
Din's Fire opened the shortcut from both sides. Logic accepts Din's Fire with magic, the Hammer
as an adult, usable bag bombs or a found Bombchu pack with a Bomb Bag. An adult can carry a
Bomb Flower with the Bracelet, but a child can't pick up the flowers on this wall.
On Longshot 4.1.0, a player opened the shortcut from Goron City as a child with a lit Deku Stick.
For the stick route, logic requires reaching the fire in Darunia's room as a child by playing
Zelda's Lullaby. Din's Fire still doesn't count as a way to stop the rolling Goron.
[Earlier checks](../plans/rounds/r24-goron.md#031-shortcut-results) · [Child route](../plans/rounds/r30-gc-woods-logic.md)

**Adult Rolling Goron (0.3.1):** Bow alone no longer stops him in logic. Repeated arrows
and Hammer swings with no strength did not stop him (Longshot 3.2.0, 2026-11-28); Hammer was never
in this event's rule. During development on 2026-11-29, one Bombchu stopped him with a Bomb Bag
and no strength upgrade. Din's Fire was too slow to hit him. That doesn't mean he's immune to fire.
Logic still counts Bombchus but no longer counts Din's Fire. The command line and app refuse
`logic_link_goron_dins=true`; there's no switch for it. Older settings with `false` still work.
The tunic gift still requires adult Link after the persistent stop event; the same stop rule gates
adult shop and Darunia's chamber access, without changing their child routes.
In new seeds, adult Link gets the Rolling Goron's scene on his first visit from Death Mountain Trail
if he hasn't seen it yet. If the city introduction hasn't played, it waits for child Link.
Older seed folders keep the old behaviour. On Longshot 4.3.1, a community tester's
save recorded the scene on the first entry. The tester also saw the Goron rolling, without saying
which visit; stopping him and his reward were not tried
([first-visit play record](../plans/rounds/r32-rolling-goron.md#played-results-23-december-2026)).
[Evidence and audit](../plans/rounds/r24-goron.md).
The same native-age audit makes King Zora's thaw gift, eight adult trade hand-ins and Granny's
potion sale adult-only after their persistent events, and Saria's bridge farewell child-only.
Trade holds, story prerequisites and physical-world state events are unchanged; unresolved native
giver ages are listed in the audit rather than inferred from an actor's name alone.

**Bombchus need the Bomb Bag (0.2.9).** In testing (Longshot 3.2.0, a 0.2.6 seed, 2026-11-24): Bombchus
bought before the Bomb Bag showed a count of 0 and could not be used, also with the Goron's Bracelet,
and no strength refusal played; the bought amount appeared once Link had the bag. Every Bombchus helper
requires `Bomb_Bag` whatever `free_bombchu_drops` says (`has_bombchus` and `found_bombchus` in
`remake/bombchus.toml`, `can_refill_bombchus` in `shops.toml`), so `has_explosives` and
`has_both_explosives` count Bombchus only with the bag; none needs lift strength. The setting, on in
every seed, still picks the supply: on, a found Bombchus item (and only then are Bombchus explosives);
off, a purchase, with `found_bombchus` the bag alone. Before, a Bombchus item held without a bag
counted as explosives: in the tracker, a bought stock read from the save; in generation, a pack that
stayed vanilla (the Wasteland Bombchu Salesman, then held vanilla in every seed, and the 40-token reward
unless gifts were shuffled). Shuffled packs already went only where the bag is guaranteed (D25); with Gift
shuffle the salesman's pack is now one of them (merchants below). The tracker's in-logic view rebuilds the
same world, so it follows. [Decision D30](../plans/decisions.md).

**Bomb sales and Bombchu Bowling.** In new seeds, any Bomb Bag lets you buy bombs at an
accessible shop shelf without first beating King Dodongo. You still need room and enough rupees.
The bag requirement follows the bombs, not the old Bazaar shelf. Child Link still needs the
Bracelet to use them unless **Bag bombs without the Bracelet** is on. The separate Bombchu Shop
shelves still wait for King Dodongo. At Bombchu Bowling, child Link needs a Bomb Bag and 10 rupees
to play. The alley lends ten Bombchus; you don't need your own or the Bracelet. Unlike the ten
on loan, the Bombchus you win can open routes outside the alley. Logic can now count on them
before you get the Bracelet or beat King Dodongo.
On Longshot 4.1.0, a player bought bombs at the Kokiri Shop and Market Bazaar. At the Goron Shop
the player saw 30/30 and 40/40 and was refused more at 30/30.
Without a bag, both the Bazaar bomb sale and Bowling were refused. With a bag, Bowling worked.
[Shop and Bowling checks](../plans/rounds/r30-story-gates.md#played-results)

**Expensive merchants.** `GC Medigoron`, `Kak Granny Buy Blue Potion` and `Wasteland Bombchu Salesman`
follow Gift shuffle by default. You can instead keep all three normal or shuffle just their first purchases
independently of Gift. The shuffled prices are normally 200, 100 and 90 Rupees; you can lower them to
50 each. The check is saved only after a completed purchase, and later visits run
the untouched native sale. Afterwards Granny fills an existing empty bottle with Blue Potion for 100 and
never adds a bottle, the carpet seller sells Bombchus for 90, and Medigoron sells a replacement Giant's Knife
only after a genuine Knife breaks (with an intact Knife, "come back if it breaks" is dialogue, not a sale).
On Windows, Longshot 4.3.1 and game 1.1.1 (23 December), a community tester bought each shuffled
first item for 50 with **Gifts and songs** off. The tester kept their rupees after declining Medigoron's
offer, and the ordinary offers returned after saving and going through the title screen. With **Normal sales only** and
**Gifts and songs** on, Granny first sold her usual Blue Potion for 100. These were prepared,
edited starts, not evidence for the approach routes or a whole seed
([played purchases](../plans/rounds/r32-expensive-merchants.md#played-results-23-december-2026)).
Medigoron's rule is `is_adult and can_blast_or_smash`
(his room access stays) and Granny's keeps her empty bottle and Odd Mushroom trade prerequisites; neither
requires `Progressive_Wallet`, because both prices fit the default 200-Rupee wallet. On Longshot 3.2.0,
unmodded with no wallet upgrade (2026-11-26), a player bought the Giant's Knife (rupees 200→0,
`Weapon_Sword_Giant` 0→1) and Granny's Blue Potion (100→0, an empty bottle filled); on test seeds
(2026-11-27) the same player bought shuffled items from all three (200→0, 100→0, 90→0), then their native repeat sales.
Owning the Biggoron Sword does not block Medigoron's check: the patch neutralises his sword-ownership reads
until it is bought (static trace, not played). The carpet seller adds only its inherited `can_jumpslash` to
the shared Wasteland gate, unchanged from 0.2.9: the Gerudo Fortress side, then usable Hover Boots or
Longshot, or the opt-in `logic_wasteland_crossing` trick (default off) that already gates the other Wasteland
and Colossus checks. There is no merchant-specific trick. Granny's plain Blue Potion is a refill, not a bottle,
so it never enters the pool. When shuffled, her sale contributes one `Rupees (5)` instead; otherwise
she keeps her normal refill and contributes nothing.
[Player summary](settings.md#gifts-enabled-versus-held), [play record and traces](../plans/rounds/r22-merchants.md).

**Bag bombs without the Bracelet (default off):** `bombs_without_bracelet` is paired with
`patch.bombs`, which lowers only `Item_Bomb`'s required lift grade. `remake/bombs.toml` then requires the
Bomb Bag but no strength for `Bombs`; `can_use(Bombs)`, explosives and both Octorok bomb shortcuts inherit it.
Bomb Flowers, child Dodongo's Cavern entrance and other local lift routes retain strength; Bombchus remain
independent and still need their bag. It was played on Longshot 3.2.0 (2026-11-25): with the Bomb Bag and
no Bracelet, bag bombs worked, also after a reload, while Goron City's Bomb Flowers still could not be lifted.
[Native trigger chain and play record](../plans/rounds/r22-games.md).


**Water Temple source gate (0.2.2): confirmed by a played save-edit control.** Entry requires
access to the real Ice Cavern end chest as well as Hookshot and Iron Boots, independent of where
Boots or Serenade are shuffled. This precaution dates from 2026-11-17.
A player tested unmodded rc.7 as a Debug-made adult with Hookshot and Iron Boots at adult Lake Hylia.
With the quest at `Ready` and `SageOfWater_GetWaterSerenade=false`, the Hookshot did not latch.
On the same save, setting the Ice end-chest wrapper's writes, `SageOfWater_GetWaterSerenade=true`
and `Step_SageOfWater=Step05`, made the switch work and the door open. This confirms that the
Ice end-chest state enables entry; which of the two values matters was not separated. It is a
played save-edit control, not a normal-progression or modded Clawshot certification. See
[the Water gate evidence](../plans/rounds/r16-water-gate.md).

Adult Link's route between Zora's Domain and Zora's Fountain no longer requires Ruto's Letter; the child's route and each check's own requirements are unchanged.

**Zora's River entrance rocks:** In 0.3.16, reaching the passage to Zora's Domain could count the
rocks as cleared. Now, in either direction, either age must be able to reach that side and use bombs
or Bombchus, or adult Link can reach it and use the Megaton Hammer. Clearing the rocks counts for
both ages. This can put the path in logic earlier or later. The Bomb Bag and strength requirements
described above still apply. On Windows, Longshot 4.3.1
and game 1.1.1, one community tester broke both as an adult and crossed as a child. The saves kept
both breaks; the tester did not report the number of rocks seen as a child
([23 December play record](../plans/rounds/r32-river-rocks.md#played-results-23-december-2026)).
The Lost Woods dive still works, but swimming through with Iron Boots as an adult doesn't open
the child's path from the Field.
The [November comparison](../plans/rounds/r14-steps.md#confirmed-mismatch-field-side-zora-river-entry)
tested the invisible walls with both rocks already broken.

**Zora's Domain hidden hole (0.3.1):** `Zoras Domain -> ZD Storms Grotto` requires
`can_blast_or_smash`, not Song of Storms, at either age. The internal region name is historical.
A player reported bomb/Hammer entry on Longshot3.2.0; native cover
`Land_Zora_HidingHoleCover_A_01` Hash13590128656727522529 inherits the bomb-breakable
WallCrack class, with Bomb/Hammer rates100 and no ocarina sensor. Edit the existing
`remake/child_zoras_domain.toml` exit only; the tracker rebuilds that same shared world.
Its six dry-room blue sources now share that existing exit when experimental Rupee shuffle is
selected; there is no added local item requirement and no rupee-only entrance workaround.
[Native evidence and audit](../plans/rounds/r24-goron.md#031-zoras-domain-hidden-hole).


**Jabu Jabu's Compass chest needs no Ruto.** It stays `True` inside `Jabu Jabus Belly Depths`, which already
requires the Boomerang. On Longshot 3.2.0 (2026-11-26), on a test seed, the room-12 chest opened both with Ruto
left in the entryway and with her carried into the room. That is one played purple-rupee reward, not every
reward or save state.
The room-9 Boomerang chest is a different reward: all four Stingers must die before it appears.
The Boomerang opens the entrance switch but does no damage to them; the Slingshot works.

## Freestanding rupee routes (experimental)

All109 identities have remake file/Hash bindings, not imported N64 rupee ordinals. Native-route
observations were reported by a player on Longshot3.2.0; the conservative rules and their limits are in
the [route evidence](../plans/rounds/r24-rupees.md#final-native-route-observations-and-implementation-authorization--2026-11-30).

- Field's nine waterfall-pool rupees need only child access, without a Scale.
  Kokiri's six singles, including its two shallower pools, need
  only child access. The adult Kokiri ring uses child-planted bean history, no Forest-clear term.
- The Lake letter pair uses child + Silver Scale: native depths5.397888/5.807098m leave
  0.602112/0.192902m inside Silver's6m limit. The played fixture owned Gold; Silver is a
  data-backed decision, not a claimed Silver-only play. The adult islet requires the existing
  lake-refill event; its unplayed low-water Scarecrow alternative is not admitted.
- Fountain's sixteen sources require adult + Iron Boots + Zora Tunic. Tunic was worn throughout,
  so its necessity remains untested and conservatively retained. River sources need no local
  equipment at either age; the region's existing wall/entrance gates remain.
- Crater gully uses adult + Goron Tunic + Longshot: ordinary post entry and return were played.
  The ridge additionally requires a playable Scarecrow's Song. It was scouted and checked
  against the game's files, but not played through. Logic requires the Longshot, not the
  short Hookshot.
  No child, bean or summit-drop alternative is inferred.
- All eight Dampé course sources retain the existing Hookshot entry/windmill-return envelope.
  The two questioned branches were collected in a later race, so none is first-race-only.
  Collected rupees stay gone; rerun the timed race to get the rest.

Reward choice does not change these routes. Every source admits the full floor/Time/song palette
(songs only with `--songs anywhere`; the palette also holds the Boomerang, the Megaton Hammer and both ocarinas) on every surface class, including shallow
and deep water, the river current, Dampé's race and the Lake letter pair. Five sessions
supported the earlier rupee palette. The later world-pickup checks added the Fairy Ocarina, Boomerang
and Megaton Hammer. Neither set of checks covers every source/reward pair.

## Rule language

Rules are parsed expressions, **not Python to execute**. The compiler validates and folds settings
once; the remaining predicate reads items, events, age and time. Implementation:
`src/clawshot/world/rules.py`; syntax/lookup/unsupported branches:
`plans/04-world-format.md`, The rule language.

| Form | Meaning |
|---|---|
| `True`, `False`, `and`, `or`, `not`, parentheses | Boolean requirements. |
| `Kokiri_Sword`, `'Kokiri Sword'` | Item identifier; quoted names can also name events. Identifier normalization follows the compiler, not a new port-specific naming scheme. |
| `(Progressive_Hookshot, 2)` | Required count. Counts can also refer to a setting. |
| `is_child`, `can_use(Bow)`, `can_play(Song_of_Time)` | Helpers resolved from helper data and remake overrides, not hard-coded N64 assumptions. |
| `open_forest == 'open'`, `'Deku Tree' in dungeon_shortcuts` | Setting comparisons/membership; tables use their declared data shape. |
| `age == 'child'`, `at_day`, `at_night` | Age/time predicates; time semantics depend on settings. |
| `here(rule)`, `at('Region', rule)` | Region-scoped subrules represented as persistent events; not arbitrary teleports. |
| `has_bottle`, `has_stones(n)`, `has_medallions(n)` | Built-in inventory predicates. The specification lists all supported built-ins. |

Names resolve through built-ins, helpers, items, settings and events as specified by the compiler;
unknown names, helper recursion and unsupported live features fail rather than becoming true.
An inactive constant-folded branch can contain an unsupported name; do not eagerly evaluate it in a
port. N64 tricks default false and cannot be enabled without remake verification.
Sources: `src/clawshot/world/rules.py`, `src/clawshot/world/load.py`, and the rule-language and
Items/helpers/settings sections of `plans/04-world-format.md`.

Items have types and classes (progression, priority, normal), aliases and optional properties such
as bottle/stone/medallion. Dungeon items belong to their declared dungeon. Fixed tiers count toward
the progressive names read by imported rules. Starting items and event grants also participate in
search; the remake has no free starting Fire Temple key. Sources: `plans/04-world-format.md`, Fixed
or progressive items, Items/helpers/settings and Reachability; `src/clawshot/world/load.py`.

**Progressive copies (2026-11-13; `plans/03-game-data.md` section 47).** Generated seeds
always place the eight native chains of `src/clawshot/progressive.py` (`CHAINS`) as counted
copies, with no setting: Progressive Hookshot, Strength, Scale, Wallet, Bomb Bag, Quiver,
Slingshot and Magic. A copy may be held by the kinds of `[native_progressive] destinations`
(`world.toml`): chests, floor pickups (Rupee, Freestanding, BossHeart) and the gift types, a gift
only when its way of giving is played (`settings.toml` `[progressive_gifts.shapes]`); shops,
scrubs and Skulltulas cannot select a tier. Wherever a
native fixed-tier source stays vanilla, the pool holds the full set of copies (N copies for N
tiers, extras replacing ordinary filler) and **logic counts only the copies**: the Nth copy is
tier N. The native reward is a bonus outside that count, so no order between it and the chests
is assumed; it never downgrades, and a copy that finds no tier left is a harmless leftover. The
fixed-tier placement rule applies only to items that stay fixed.

**Deliberate child-strength exception (2026-11-13):** child capability requires Darunia's
native source via his door, Lullaby and Saria's Song, never a copy Bracelet. The gift adds no
copy tier; all three copies remain, adult strength stays copy-only, and Darunia stays native even
with free time travel. An early copy Bracelet
can physically work out of logic. The first adult copy is not assumed in the return-kit lower
bound; the kit must place it. See the [progressive-chest record](../plans/rounds/r14-progressive.md)
for an unplayed post-boulder Darunia source-lock finding.
Progressive Quiver and Slingshot establish the weapon before any capacity; a fixed bag upgrade is not the weapon.
A spell, the Lens or magic arrows open the native meter; at run time that makes the first magic copy give the
double meter, never an extra copy. A port must model these as counted chain items, not as their
first tier's fixed item.

**Where Din's Fire can appear:** The spell was found in a chest during play. This doesn't
allow it at a scrub sale or the Master Sword pedestal. It can still come from its usual gift
or a Gold Skulltula, where it was checked separately. These limits affect placement, not how
the spell opens the magic meter.

Fixed strength levels **MAX-combine**, never add: Bracelet plus Silver is strength 2, not 3.
**Played evidence (2026-11-12, 21:15):** switching ages with Silver/Golden Gauntlets
does not replace child Link's Goron Bracelet; the child keeps it. The Bracelet is separate
child equipment, not an adult downgrade predecessor. `downgrade_tier_exemptions` therefore
excludes it from both the placement screen and finished-seed order replay.
The conservative **adult Silver → Golden** and **Silver Scale → Golden Scale** restrictions
remain; actual downgrade behavior within those pairs is not game-proven.
[INFERENCE] Adult use of Bracelet strength follows vanilla's Forest-before-Spirit order;
the played age-switch check did not test that ability directly.


## Identity: model names are not physical IDs

A placement is identified by **source file and actor `Hash`**, never its array index, position or
translated N64 actor number. Child/adult/Alternative copies of one check must receive the same patch.
Event gifts use **flow and grant node**. Keep the world key, physical identity and player label distinct.
Sources: `AGENTS.md` rules 4–6; `plans/01-architecture.md`; `plans/03-game-data.md`, How collected
checks are recorded; `src/clawshot/data/locations.toml`; `src/clawshot/patch/gift_rules.toml`.

`oot_randomizer_name` links a known corresponding check; an empty link is not permission to infer
one by list order or distance. Remake-only checks use sourced additions. Floor labels come from map
metadata and describe directions, not identity. Pots and other age-dependent actors can have distinct
Hashes at matching positions. Sources: `plans/04-world-format.md`, Overrides;
`plans/03-game-data.md`, Readable location names, Pause-map floors and Pots/crates/ground rupees.

For a tracker, preserve world keys for placements/rules and use `location_names.toml` for display.
Do not allocate Archipelago network IDs from mutable array order; an eventual port needs an explicit
stable mapping from these identities. That network-ID mapping is a port requirement, not an existing
Clawshot feature (architecture: `plans/01-architecture.md`; current scope: [roadmap](../plans/00-roadmap.md)).

## Search and seed acceptance

The search repeatedly collects every reachable reward, updates events/inventory and explores exits
until nothing changes. Child/adult reachability is separate, with time tracked when enabled. The
configured goal must hold before a generated seed can be written. Sources:
`src/clawshot/world/search.py`, `src/clawshot/generate/__init__.py`,
`plans/01-architecture.md`, The beatability search, and `plans/04-world-format.md`, Reachability.

Before adult return unlocks, child reachability uses an independent pre-pull inventory/event view;
it cannot borrow later adult finds. Native return follows Forest **quest completion**, not owning
a shuffled medallion. The default first-pull guarantee separately proves adult return from mandatory
pull prerequisites and adult checks, without assuming optional child errands. Free travel changes
both logic and native patches; do not copy the search assumption without that patch contract.
Sources: `plans/04-world-format.md`, Ages; `src/clawshot/world/search.py`;
`src/clawshot/data/world/remake/sheik.toml`; `plans/playtest/answers.md`, R9-FREE-TRAVEL and
R10-FIRST-PULL-FIXED. Open-mode early return and preserved escape/moat rewards passed on rc.7.
The Hyrule Field day/night clock reportedly worked as expected in later seeds (2026-11-21); the
first-arrival lighting repair has not been checked separately in game. The earlier broader clock-pass claim was
retracted in the [evidence review](../plans/rounds/r18-docs.md#review-corrections-after-3e31f160cb).
See [settings](settings.md).

**No save warp.** The remake autosaves room changes; an older manual save is not a logic escape.
The Slingshot Room's entry now requires its existing usable Slingshot/Boomerang/Bow exit condition as well
as the scrub's shield condition. Neither room chest can supply its own first escape tool. A Slingshot copy
may still be there when another usable exit tool is already available.

`world/softlocks.py` checks returns at the initial frontier and each full collection sphere, preserving
age-specific inventory and arrival time. Targets are physical safe anchors: child Link's House or Kokiri
Forest, adult Temple of Time, never the abstract `Root`. Generated and external placements are refused
when the data's `softlock_verified_regions` certificate fails. Its evidenced scope covers the played
Slingshot Room and Dampé traps, warp-only Colossus and the Crater centre/Fire-front component in
**every seed** (decision, 2026-12-01), not the whole world.
Unscoped `audit(world, placements)` reports unresolved graph returns for triage; an absent ordinary
edge is not physical-trap proof. Held warp songs count as returns indoors too (played 2026-11-17),
through the same age/instrument rules as normal travel. Farore's Wind ownership proves no saved escape point.

**One-way arrivals.** Dampé's whole grave descent requires usable Hookshot before entry;
neither race reward can supply it. There is no reverse race return, and the windmill climb uses Hookshot,
not the N64 Song of Time. Ordinary windmill access from Kakariko is unchanged. The no-Hookshot
check on Longshot rc.7 (2026-11-19) refused the race and faded back in front of Dampé, with normal
movement and the existing warp back up usable. It did not return Link to the surface; newer seeds do (below).

**Dampé's first race (0.2.9, played).** The first prize has no one-minute condition: finish the course
and open its chest. Descent/admission still requires a usable Hookshot (either tier). The race stays available
until `IsTreasureBoxOpen.16041366920820397198` is true, including old second-race saves and an unopened retry.
After collection the native second race and its timed prize resume. These paths were played on Longshot
3.2.0 (2026-11-24), so the first chest now admits progression under the ordinary item-family restrictions.
Without either tool, Dampé explains the requirement before race setup, then returns Link to the surface.
[Native trigger chain and played evidence](../plans/rounds/r22-dampe.md).

**Crater boulders and conservative arrival safety.** The left grey rock blocks the summit path;
the right independently blocks the Great Fairy. New-seed logic counts **adult usable Hover Boots
in both directions** past the left rock, or a usable Hammer going up. The summit-side Hammer
alternative also requires a usable **Goron Tunic** and `can_take_damage`; the Hover alternatives need
neither. The Fairy keeps its
independent Hammer entrance/return, with no free summit-side connection. This is not the Trail's
bombable-rock rule.

A player reached Goron City from the Bolero island with Hover Boots on Longshot 3.2.0 (2026-12-01).
The first summit check had the rocks already broken. On 2026-12-02, on the unmodified game with restored
rocks, the player passed the standing left rock with Hover Boots **both ways**, broke it with a jumping Hammer
hit followed by a nonfatal void-out to the takeoff side, and reported that the Fairy rock needs the Hammer.
On 2026-12-03 the player confirmed crossing after the break ("I jumped across and could access the other side
fine"), then met the route in the player's own seed with the Hammer and no Goron Tunic: the void-out "wasn't a
problem", but breaking the rock and reaching the lower grotto before the heat ran out was.
The Goron Tunic requirement is a conservative logic decision prompted by that heat report, not a
ruling that the Tunic is physically mandatory. A Tunic-worn descent in a seed remains unplayed.
The Hammer descent uses the model's damage-survival check. Released seeds use normal damage, so it
imposes no extra item requirement. The standalone model's one-hit-KO branch is not a supported seed option.
The Hover alternatives credit neither child possession nor a trick. Bridge, heat, direct Longshot and
bean clauses are unchanged; bean exits remain unplayed.

Keep an earlier safe save outside the Crater. Death opens the load-save menu, not a safe respawn.
For every seed, adult Bolero arrival still requires usable Hookshot or an already adult-playable Minuet,
Serenade, Nocturne or Prelude. Child Link still needs one of those four playable songs; he cannot use
Hookshot. The played Hover route is not yet accepted by this arrival guard. Farore's Wind ownership
proves no saved point, and bean escapes remain unverified. This changes logic, not the game's warp menu
or a physical blocker.
Both-age Requiem and the final one-way Wasteland leg require one of those four playable songs.
Colossus is treated as warp-exit-only: reverse desert walking is impractical. Neither hazardous arrival
rescues the other, and a destination reward cannot provide its own first escape.
The generator and tracker compile the same native rules for all new seeds, including Defaults.
[Crater rule record](../plans/rounds/r26-crater-exits.md);
[arrival evidence](../plans/rounds/r18-logic.md).

New seeds also validate the incoming native era-change Kokiri Sword equipment candidate against pouch
ownership before equipping it. An absent sword clears only that candidate; no item is granted and logic
does not gain a sword from time travel. The child-return repair passed on Longshot rc.7
on 2026-11-19; this is not a claim that every equipment/age combination has been played.

Experimental, default-off Master Sword shuffle requires Chest shuffle and free time travel.
Sword-dependent adult rules then require an owned Master Sword or durable Biggoron Sword, and the finale
requires the owned Master Sword. Two unowned pulls, chest acquisition/equip/use and the owned age round
trip passed on Longshot 3.0.0 stable, 2026-11-20 at 16:21; that does not certify every combat gate or
finale refusal ([Master Sword play record](../plans/rounds/r19-sword.md#final-acceptance--candidate-v4-played-pass--ready)).

Imported Gerudo Fortress rules treat `Gerudo_Membership_Card` as friendly access. In the remake the guards,
desert gate, Training Ground entrance and horseback archery check Spirit quest progress, which the
captain's native hand-over writes after giving the card. D39 keeps `Hideout Gerudo Membership Card`
`keep_vanilla` under every preset and setting, so the card is never in the pool and owning it implies all
four carpenter rescues and that hand-over; the card rules stay unchanged. A port that moves the card
must model completing the captain's source instead: a moved card writes no quest progress. The arrest
route that accepts Longshot where the game checks the Hookshot itself is a separate open review.
Sources: `src/clawshot/data/world/remake/gifts.toml`; D39 in `plans/decisions.md`;
`plans/rounds/r13-gerudo-card.md` (static data trace, not a played route check).

With Fortress jail-key shuffle enabled, one guard/rescue and the repaired once-only 20-rupee drop
passed on Longshot rc.7 (2026-11-19), after the carpenter boss's Yes. On Longshot 3.0.0 (2026-11-21),
four keys from four chests, all four rescues, the card once and Training Ground entry with its 30-rupee fee
also passed with that option ([Fortress play record](../plans/rounds/r20-cows.md)); no new pre-rescue access
is inferred.
The Well floor replacement passed recovery and once-only leave/return/Continue checks.
Shadow's floor key always stays in its usual place, under every setting
([floor-key record](../plans/rounds/r19-keys.md)). See [key placement limits](settings.md#door-of-time-and-returning-to-child).

Child Link can pass King Zora both ways after delivering Ruto's Letter. Fish is needed for Jabu-Jabu,
not for the Fountain or the walk back. Coming from Lake Hylia can leave the River owl and the
River-side Domain introduction for later. In new seeds, neither first visit nor a late diving win
resets the quest from the Letter-reading step onward. The first prize and win record are unchanged.
On Longshot 4.1.0, a player reproduced the blockage before the fix. With the fix the player could pass
after a late diving win, and the late child visit from the River also worked. Existing blocked
saves are not repaired. On older seeds, take the River route and
win the diving game **before** handing over the Letter
([story order and limits](../plans/rounds/r30-king-zora.md)).

With dungeon rewards shuffled, the closed Door uses the three owned Stones rather than child boss
completion. This version of the Door also checks ownership of the Ocarina of Time, the learned Song
of Time and Impa's send-off. A player opened it before Dodongo and
Jabu were done, with no escape/moat scene. With only Emerald and Ruby owned, the Door stayed closed
and no opening scene played; the saved state confirmed the two Stones and closed Door. The first-pull
shuffled reward and a medallion-count bridge below/at its count also passed. These are bounded checks, not a
complete reward-shuffled playthrough. Other completion gates stay native; see [reward settings](settings.md#dungeon-rewards-and-ganons-castle-bridge).

Link doesn't need to wait for night to return from the castle grounds to the Market, lift the rock
outside the Great Fairy's fountain with the Golden Gauntlets, or enter Ganon's Castle from the ledge.
The Rainbow Bridge still controls access to the ledge. The search still treats arrival on Ganon's
grounds as night. These [route rules](../plans/rounds/r32-castle-clocks.md) come from reading the
game files, not a daytime playthrough.

The Light Arrows scene (LACS) and vanilla bridge follow completion of the Shadow and Spirit awakenings,
not owned medallions, including with default settings. The six trials and finale still require usable Light Arrows.
In new seeds, the first Forest Temple exit and first Prelude of Light lesson no longer roll back a later sages'
quest step. The Light Arrows scene and its reward are unchanged. The two late orders were checked against the
game files, not played in that order. Existing affected saves are not repaired
([Light Arrows scene research](../plans/rounds/r19-lacs.md), [story-order fix](../plans/rounds/r30-lacs-guard.md)).
The castle collapse needs the Longshot for the 3F grapple. The nearest measured point on the connected
approach is 17.01 m horizontally from the target centre, beyond the short Hookshot’s 10 m range.
Logic checks this before the one-way Ganondorf fight and again for victory. This is a route measurement,
not a played short-versus-long test.
In the Light trial, the six boxes already on the room-12 floor do not require a fight. The spawned
chest and the shutter to room 13 require killing the Skulltula and all three Keese. This gates both
room-13 rewards and the route to the boulder room; the one small-key lock is unchanged.
A swordless adult can use the Bow with an active Lens to aim at the invisible enemies.

The persistent `Met Child Zelda` event models the **whole courtyard/Impa lesson and accepted
send-off through DoorOfTime Step02**, not first courtyard contact. Both moat rewards, Saria's
song source and **every** Door mode require it; shuffled items do not advance native quests.
Its route is Malon's fixed Egg / Chicken (the shuffled Cucco with Child trade items on), Talon, the
courtyard, Impa and an Ocarina.
`Field Owl Arrival` models the saved arrival effect, not literal owl history: native owl play or the real send-off's
missing-arrival restoration supplies it. `Time Flows` and both early Door rules require both events.
Child Link needs that clock for the [night Skulltulas under Gerudo Valley's first bridge and on
the Guay cliff at the Desert Colossus](../plans/rounds/r32-night-guards.md), even on Defaults and
Recommended. Adult Link's night route to the cliff with the Longshot is unchanged.

The temporary first-adult clock hold is clearable at the native adult Market exit or a genuine
Temple return to child; it is not a persistent search prerequisite. The Market Bombchu Shop also
requires Dodongo's completion and available night. Sources: `remake/child_hyrule_castle.toml`,
`remake/child_hyrule_field.toml`, `remake/child_sacred_forest_meadow.toml`,
`remake/child_market.toml`, `remake/child_temple_of_time.toml`;
[native trace](../plans/03-game-data.md#46-round-14-child-story-and-field-music) and
[clock audit](../plans/rounds/r16-time.md#rc7-played-results-and-clock-follow-up-2026-11-17).
Tests confirmed Saria before Darunia and the Step03 escape/reload controls on Longshot on
2026-11-13; Bombchu Shop's entrance correction remains native-data evidence.

**Kakariko and Lon Lon Ranch at night.** The search lets child Link glide into Kakariko's backyard
with a Cucco after dark. It still counts the second glide to the roof by day. The Kakariko Potion
Shop front is for adults by day, not children. Child Link must be able to wake Talon at the castle
to count his ranch house. If the door is shut, take the Wake-Up Cucco to Talon first. The search
counts the house at night once he can come home, but his Cucco game is daytime only.
[The early refusal was played; the hours are from recollection](../plans/rounds/r32-day-night-doors.md).
Defaults and Recommended ignore hours, not age or the castle route.

**Market back alley.** Child Link can enter [both ordinary houses by day or night](../plans/rounds/r32-day-night-doors.md).
The doors don't require the clock to have started. Richard's quest and the Bombchu Shop still need night.

**Child Market night exit and the raised drawbridge.**

Child Link can leave the Market for Hyrule Field at night when Zelda's escape is not pending.
The remake exit rule removes the inherited daytime restriction; it does not change shop hours,
the real drawbridge or Zelda's escape. The route search does not model the temporary story closure.

New seeds also let the escape start from the town side when child Link approaches the raised
drawbridge with Zelda's escape pending, including after a Prelude warp into town. The scene leaves
Link outside. Take the moat item and finish the lesson before saving; reloading the older town-side
save plays the escape again.

Older seed folders keep the old behaviour: see Zelda flee from the Field side before warping
into town, and keep a separate save outside. This is separate from the route search's night-exit rule.

**Kakariko's mountain gate.** After adult Link walks from Kakariko onto Death Mountain Trail,
child Link can use the open gate in either direction once he can return to childhood. Merely reaching
the Trail another way doesn't count. `Adult Kakariko Gate Crossing` opens only that passage.
`Kakariko Village Gate Open` still means showing Zelda's Letter to the guard, which the Mask Shop
requires even with Child trade items on. The [late hand-in](../plans/rounds/r33-adult-gate.md)
is supported by the game files but hasn't been tried after an adult crossing. Existing seed folders
and saves don't change.

**Richard and Cojiro.** In new seeds, Richard can be found at night once the world clock has started.
Neither Zelda's Letter nor opening the Kakariko mountain gate is required. Richard's quest enables the owner's
normal search schedule and the roaming dog without opening the mountain gate. For the first reward,
any white dog following you will do. With the clock set to night on Longshot 4.1.0, a player
found the owner at her search spot and got the reward once. In a separate development build
the player tried the white dog on the Market entrance road. The owner accepted it, the dog stopped
following and the shuffled reward arrived. She refused a brown dog. She leaves after the reward, so the player
could not bring her a second white dog. Later rewards still require Richard.
[Quest access](../plans/rounds/r30-story-gates.md) · [White dogs](../plans/rounds/r30-richard-white-dog.md)
`Cojiro Access` also requires `Epona`: in play,
woken adult Talon stays until Epona is freed from Ingo. Sources: `remake/child_market.toml`, `remake/gifts.toml`.

**Song lessons and no-instrument safety.** Logic conservatively requires an Ocarina for all twelve
`Dm_MelodyGet_*` checks: either instrument at either age. On 2026-11-18, before the fix,
a player got stuck at Minuet without an ocarina but could finish the lesson with one. On the
morning of 2026-11-20, on Longshot 3.0.0 stable with the earlier main build, adult Link
completed the [Minuet lesson](../plans/rounds/r19-scenes.md) with only the Fairy Ocarina and
received the Boomerang. Earlier, adult Link played Sun's Song with the Fairy Ocarina selected
while also owning the Ocarina of Time ([issue #34](../plans/rounds/r18-equipment.md#check13-acceptance-and-combined-integration)).
Lessons accept either instrument at either age. The rules for playing songs outside lessons are
separate. Age, story, source and weapon prerequisites still apply.
Shuffled gifts retain the native lesson when either instrument has pouch stock.
The post-lesson Impa send-off and Ice Cavern Water-quest event share the requirement; the moat Ocarina
and Iron Boots chest rewards are given before their lessons, so those reward rules are not gated.
The physical guard now replaces the lesson with a normal get only when **both instruments have zero
pouch stock**, independently of age, selection or historical ownership. That fixes the former
no-ocarina lesson-freeze known issue without relaxing the model's conservative instrument requirement.
In the first version of the change that morning, Minuet skipped the lesson even with the Fairy
Ocarina. Both Minuet and Impa gave the Boomerang without a lesson. Impa kept her usual Hyrule
Field dialogue. With `skip_saria_farewell` on, Saria gave the correct item text and Link went
straight to Hyrule Field without the movie. Saria briefly appeared on screen.
With the corrected version on Longshot 3.0.0 stable (2026-11-20, 14:10–14:16), adult Link
played the Minuet lesson with just the Fairy Ocarina and then got the Boomerang. With neither
ocarina, he got the Boomerang immediately. The player
didn't report reloading or returning. The [play record](../plans/rounds/r19-scenes.md#minuet-v2-played-pass-and-accepted-logger-gap)
explains what was inferred from the lesson and saved reward rather than confirmed by the log.

The fixed `Ocarina` alias MAX-combines Fairy tier1 and Time tier2; it is not a count of two progressive
copies. Issue #34 showed that picking up the Fairy Ocarina later can change the selected instrument
while logic still counts the Ocarina of Time. In new seeds, if Link already owns the Ocarina of
Time, it stays selected when he gets the Fairy Ocarina. This doesn't change the inventory or
the saved record of whether he got the item. The child and adult checks passed on
Longshot rc.7 on 2026-11-19: adult Sun's Song worked and Time remained selected after Continue.
**Adult Fairy Ocarina, Longshot 3.2.0, 2026-12-01/02.** On the unmodified game with a private edited adult
save, a player took out a preselected Fairy Ocarina without owning Time. Sun's Song was recognized in
Hyrule Field. The player then played Epona's Song in Hyrule Field, Song of Storms at an unopened hole and
Zelda's Lullaby at a Great Fairy, each with its expected effect. Choosing a newly acquired Fairy from
an empty instrument slot, the first adult return and a controlled day/night change were not played.
Automated checks reached the Temple with Prelude and the Meadow with Minuet, the latter from indoors;
these are not human play checks or proof of every warp escape. Ordinary unmodified progression never
leaves an adult with only Fairy, but a seed can.

**What the solver counts vs what was played.** Either owned ocarina counts for learned songs at either
age, including puzzles, scene triggers, warps and safe escapes. No extra player setting is needed.
Song of Time blocks, Saria's Song at Mido, Scarecrow summons and gossip-stone fairies remain inferred,
not played with an adult holding only Fairy. The sampled horse, Storms and Great Fairy responses do not
prove every site. An early-Door seed can rely on an adult-Fairy warp escape not individually checked.
With dungeon rewards in their usual places, logic accepts either ocarina at the closed Door.
[A player opened it](../plans/playtest/answers.md#L18) as a child on Longshot 4.1.0 with only
the Fairy Ocarina, three stones and the Song of Time, after the escape and moat lesson.
In a second game, a player went from Zelda’s escape through a green rupee at the moat and the
usual lesson to opening the Door and pulling the Master Sword, still with only the Fairy Ocarina.
Neither visit tested opening it earlier or without all three stones.
[Played scope and remaining responses](../plans/rounds/r26-adult-fairy-ocarina.md#policy-nine-response-switches).
Older seeds can still select Fairy after Time. Logic counts the Ocarina of Time if owned, even when not selected.

The independent adult-return proof retains compulsory child story events using the same
count-cap test as items; optional history is excluded. Both early-door construction bounds include
`Met Child Zelda` and `Field Owl Arrival`; the closed kit retains its native inventory/story minimum.

The fill uses seeded assumed fill, placement restrictions and safe swaps, then an independent
collection search on the completed placement. Item pool preparation uses actual remake identities,
not the untranslated N64 vanilla pool. Shops, floor pickups and gifts have destination restrictions;
held/excluded checks remain fixed sources for logic where applicable. Sources:
`src/clawshot/generate/fill.py`, `src/clawshot/generate/__init__.py`,
`plans/04-world-format.md`, Generating a seed and Replayable generator settings; attribution: `NOTICE`.

The default non-progression restriction at the first 100-token House reward is lifted only by the
separate `shuffle_100_token_reward` opt-in, which requires Gift shuffle. Hammer at the first 100-token
reward followed by the native repeating gold rupee passed on Longshot 3.0.0 stable, 2026-11-20
([100-token reward checks](../plans/rounds/r19-tokens.md)). This does not certify every replacement.

Determinism requires the same source/world data, seed and effective settings. Tests include changed
Python hash seeds; unordered placement iteration and timestamps are forbidden. A passing search is
proof of **this model**, not of unplayed remake routes. The earlier Slingshot-room softlock exposed an
N64/remake mismatch; player answers remain essential. Sources: `AGENTS.md` rule 4;
`plans/04-world-format.md`, Generating a seed; [early mini-seed result](../plans/rounds/r3-overview.md);
`plans/playtest/answers.md`, DT01/DT02.

## Paired dungeon topology (experimental)

**Experimental, off by default; Forest/Fire only.** Adult front routing/spawns and Save/Continue
passed in EN-01; no full shuffled playthrough is claimed. `generate/entrances.py` compiles
`data/dungeon_entrances.toml` before fill and tracker search. Canonical `World.entrances` pairs bind
outer mouth IDs to inner dungeon IDs; their inverse binds front returns. Every age copy shares
the map, but only Forest/Fire's adult-entry/adult-clear class can move. Deku/Dodongo stay fixed;
Shadow, Spirit and all other mouths remain native. No physical age blocker, boss door or warp is changed.

Source access rules remain at the outer mouth; dungeon traversal, locations and key ownership remain
inside. Native Spirit hand routes remain separate. Blue warps do not use the inverse shuffled returns.
Paired and entrances-off logic retain Forest's native **Kokiri Forest** landing, including
its rule/clock metadata; unexpected native warp targets are refused, not replaced.
The game's warp is unchanged; the exact landing hasn't been checked in play.
Existing first-clear clock metadata is retained; it is not a claim that repeat warps reset the clock.

On mode enables actual time-access predicates without enabling inherited OoTR entrance shortcuts.
First-pull and return-kit searches see the moved graph; Forest behind Fire also stages the Bomb Bag
and Goron Tunic approach families, never assumes they are already held. The no-save-warp certificate
adds admitted front-arrival/return components to the native scope, including identity maps;
it does not certify every unmodeled ordinary room. The Crater centre/Fire-front certificate and
verified-return Bolero arrival rule now belong to the native world for **all seeds**, not to paired
mode. There is one shared arrival guard, not a separate paired-mode shortcut.
The crater's Hammer gates and conservative arrival guard apply here too. Hover Boots reached Goron
City and bypassed the summit rock in game, but logic does not count them as the initial Bolero escape;
bean returns remain unplayed. Arrival rewards cannot supply their own first escape, and pooled sphere
checks are not an exhaustive certificate for every optional pickup order. Keep an earlier safe save.
For logic, an adult's escape is an already usable Hookshot/Longshot or already playable Minuet,
Serenade, Nocturne or Prelude. Requiem alone, Farore's Wind, Hover Boots, beans or the arrival's own
reward do not establish that certificate.

The writer validates native actor Hash/type/routes, destination starts and era layers, then transplants
whole compatible arrival bundles in both directions. It changes front prefetch resource pointers while
preserving source bounds/radii/gates and native boss/side preloads. Resource-size support for loose
GameBancParam files was checked against all 80 native allocations; shapes, not guessed padding, determine
their size. Pack inputs include the destination/start registries and those parameter files.
Before producing a swapped front, the writer checks exact supported starts, arrivals and
first-intro pairs. Front preload scene paths must match their physical Banc references and
GameBancInfo entries, with the native MQ role. Altered contracts fail with a game-dump error.
Use a complete, unmodified supported dump; unrelated game resources are not certified here.
[Contracts, evidence and pending play](../plans/rounds/r25-entrances.md).

## Spoiler contract

The JSON is local generated output: **do not upload or distribute it**. The producer is
`src/clawshot/generate/__init__.py` (`spoiler`, `spoiler_json`); metadata specification:
`plans/04-world-format.md`, Generating a seed; physical descriptions:
`src/clawshot/data/location_names.toml`. Consumers should handle nullable/optional descriptive data.

| Top-level field | Meaning |
|---|---|
| `generator` | Generator name and package version (`clawshot <version>`); not an exact source revision by itself, so the tracker's in-logic gate also checks the spoiler's locations. |
| `seed` | Seed number. |
| `settings` | Effective settings mapping. |
| `settings_string` | Replayable CS1 representation, requiring the same source/world data. |
| `placements` | World-location key → item for shuffled checks only, not a complete list of fixed rewards. |
| `locations` | Descriptions keyed by those world keys, with catalogue fields and applicable shop/scrub metadata. Custom worlds can lack physical IDs. |
| `opening_route` | A proved child-only opening witness (`name`, `event`, `region`, `steps`), or null. Steps carry kind, location, requirements and alternatives. Not the entire game's route; adult-first seeds can lack this guide while remaining beatable. |
| `opening_route_unavailable` | Null, or `name`, `event`, `region`, `reason` explaining why no child-only opening is listed. No invented pre-pull purchases; the full beatability search remains the seed-validity oracle. |
| `age_locked_pickups` | Wrong-age first-frontier item information, including ties. Not a required play order or a complete pickup-timing analysis. |
| `spheres` | World-keyed progression pickups grouped by search collection sphere; empty progression spheres omitted. Not every collected filler item. |
| `hints` | Stone, where, message label, kind, rendered text, area, location and item; some target fields can be null. |
| `item_names` | Logic item → the name the player sees, for placed items (and the tiers of placed progressive families) whose name differs. A progressive family always keeps its own label. |
| `progressive_grants` | `note` (the route disclaimer) and `locations`: world key → `family`, `possible_tiers` (in order), `canonical_sphere`, `given_in_canonical_sphere_replay` and `leftover_in_canonical_replay` (that tier was already owned); the last three are null where the search never collects it. |
| `entrances` | Paired mode only: schema `version` and canonical `connections` (mouth/dungeon IDs and names, entry/clear ages, fixed reasons and native blue-warp landings). Front returns are the map's inverse. Missing or mismatched metadata disables tracker in-logic. |

Age-usability source: `src/clawshot/generate/itembar.py`, `plans/03-game-data.md`, Item-bar assignment.
Older-save child Bow failure/recovery: `plans/playtest/answers.md`, R8-SEED8-BOWLOCK/R9-LICHII.
New-game prevention passed the Bow-first/Boomerang check on 2026-11-12
(`plans/rounds/r13-item-grants.md`); existing saves are unchanged.
Do not reconstruct the complete search using only the progression-filtered `spheres`: include fixed
rewards and the actual world/settings instead (`plans/04-world-format.md`, Reachability).

`progressive_grants` replays the full search spheres in order (native bonuses included as owned
tiers, `clawshot.progressive.next_tier` for each copy, no randomness); `canonical_sphere` counts every
full-search sphere, as the play note does, so it can exceed the length of `spheres`. The tier is
**route dependent**: the child view before return is an independent search prefix, and another
collection order gives other tiers. It is a labelled witness, not a play order or gameplay proof.
Unshuffled ownership-dependent capacity prizes replay their native Medium/Large choice from
that ownership state; a shuffled fixed reward remains its literal assignment.

## Tracker in-logic contract

The Tracker tab's in-logic view and manual marks (contributed by BBender in PR #36) rebuild a seed's
logic offline and search it with what the save holds. Design record and decisions D1–D18:
[tracker in logic](../plans/tracker-in-logic.md); player guide: [tracker](tracker.md#in-logic);
implementation: `src/clawshot/tracker/logic.py` and `src/clawshot/tracker/marks.py`.

**Shared logic-world builder (D15).** `clawshot.patch.logic_world.logic_world(settings, spec=None)` returns
`(settings, world)` for the world the seed's beatability search ran on, without the dump. `validate` plus
`prepare` alone is not that world: before `prepare` the seed pipeline applies two spec steps that change
reachability. `gifts.logic_spec` (Gift or NPC shuffled) applies `gifts.shopkeeper_spec`, which turns the
Kokiri shopkeeper's free Deku Shield event into a placed check that the search would otherwise grant on
reaching the shop. Its only other change gives Granny's Blue Potion sale `Rupees (5)` as its pool item,
unless a `keep_vanilla` pin keeps her native refill.
`scrubs.logic_spec` (Scrub shuffled) adds each one-time sale's wallet tier to its rule. The pipeline
(`gifts.seed_setup`, and `make_seed` through `scrubs.seed_setup`) takes both steps from these same
functions, so a tracker and the generator cannot drift. The other pre-`prepare` changes only hold checks
vanilla, exclude items or set fill palettes. A port rebuilding a seed should use this builder, not a copy
of its steps. Equivalence and no-dump tests: `tests/test_logic_world.py`.

**Version gate (D14).** Logic is rebuilt once per loaded seed, only when the spoiler's `generator` equals
`clawshot <installed version>`, its `settings_string` validates and builds, and every location the spoiler
names exists in the rebuilt world. `generator` carries no commit, so two builds with one version label can
differ in logic. Otherwise `logic.available` is false with a human-readable `logic.reason`, no check
carries in-logic data, and item tracking is unchanged.

**Inventory (D1–D4, D16–D18).** Built only from the tracker's save-read cells through
`src/clawshot/data/tracker_logic.toml`, never from the spoiler's placements; the world's starting items are
added by the search. Per logic name the largest grant of any cell counts, never a sum, and names the world
lacks are dropped.

- Tier cells grant counted chain copies, as seeds count them: a held Longshot is two Progressive Hookshot.
  Bow and Slingshot are their chains' first tiers; quiver and bullet-bag tiers count only while that weapon
  is held. The Ocarina cell grants Fairy Ocarina or Ocarina of Time.
- Trade items, masks, the three shields, Bombchus and Ruto's Letter count when held now **or** their
  acquired-once `IsGet` flag is set. Bombchus additionally require a held Bomb Bag. Every other item counts
  only while held. Deku Sticks and Nuts count only as held stock: a new game sets the nut `IsGet` with no nuts held.
  Magic beans count as held now.
- Bottles follow `has_bottle`: each owned slot without the letter is one `Bottle`; a slot holding Ruto's
  Letter is one `Rutos Letter`, never also a bottle. Contents are not mapped.
- Hearts beyond the starting three count as four `Piece of Heart` each; loose saved pieces are not
  added. Gold Skulltula tokens use the native stock.
- Per dungeon, small keys are the found count including spent keys; boss keys, maps and compasses are
  their saved flags.
- Silver-rupee groups read native saved completion Bools from `[silver_rupees]`: true grants the group's five,
  false grants none, absent is unknown. All sixteen live groups are mapped, including all four castle puzzles.
  GTG lava uses its unique all-five unlock event's history; the other fifteen use room-clear Bools.
  Partial puzzles are not counted; pouches are not invented.
- `Field Owl Arrival` reads `HyruleField_ArriveEntrance` and `Met Child Zelda` reads
  `HavePlayedEvent.Dm_HrlField_0020` (Impa's send-off). Other events and the remake story steps without an
  audited save flag are listed in `unmapped` and derived by the search. A test fails when a progression
  item is neither mapped nor listed there (`tests/test_tracker_logic_data.py`).
- A cell the save cannot read (`?`) counts as not held and is named in `logic.unknown_items`, so the result
  can be more cautious than the game.

**Search.** The inventory goes to `Search(world, items)` as constructor items, the way the generator feeds
assumed items, so the child view behind a closed return gate behaves as in generation. Each name is fed as
the save's count less the starting count (floored at zero), so it counts as the larger of the two. Each
open check carries `in_logic`: `child` and `adult` from `can_access(location, age)`, `either` from
`can_access(location)` with no age; each area counts all three. In the current search `either` equals
child-or-adult, but a port should keep the no-age call. The search is rebuilt only when the inventory
changes. The page's age choice (Either by default, Follow save, Child or Adult) drives the styling, area
counts and **Show only in-logic** filter. Follow save uses `logic.save_age`: `child` or `adult` from the
saved `Sequence_IsChildhood` Bool, or null when it cannot be read, which shows Either with a note.
Longshot's debug age switch does not change that Bool.

**Open checks and manual marks (D5–D10).** A check is open when the save reads it as not collected, or
cannot read it and it is not marked. Only checks the save cannot read (`collected` is null) can be marked,
through POST `tracker-mark` (`check`, `marked`) and POST `tracker-clear-marks` (`confirmed: true`) behind
the local server's token/Host/Origin checks. A marked check is `marked: true`, counts as done, carries no
`in_logic`, adds nothing to the inventory and keeps its item hidden unless spoiler mode is on. When a later
save reads that check either way, the save wins and the mark is removed. Marks live in `tracker-marks.json`
in Clawshot's preferences folder, keyed by seed identity (the manifest's `output_sha256`, else the spoiler
file's SHA-256) and save folder, never in seed, save or game folders. The OBS payload (`tracker-obs`) has
no logic, marks or marks warnings.

Evidence: synthetic-fixture tests (`tests/test_tracker_logic*.py`, `tests/test_tracker_marks.py`). The
maintainers' in-game acceptance (design record, plan item 15) is not recorded. In-logic proves reachability
in **this model**, like every search result here, not a played route.

## What a multiworld port still needs

Clawshot currently generates a static RomFS mod, not a live multiworld client. Archipelago remains
future scope ([roadmap index](../plans/00-roadmap.md), Milestones; decision D8 in `plans/decisions.md`). Reusing the logic does not
automatically provide a playable multiworld integration.

An integration would still need a stable network item/location mapping, check-completion reporting,
connection/session handling, and **items delivered during play**, including durable receipt/reconnect
semantics. A static RomFS mod cannot receive arbitrary items from a network by itself: delivery needs
a hook/API in the runtime plus a client. Runtime code hooks are explicitly a separate future layer in
`plans/01-architecture.md`; these requirements are not shipped interfaces. Keep data licensing
attribution from `NOTICE`, and verify remake routes/grants rather than assuming another runtime or
N64 behavior supplies them. Clawshot's own tracker reads saved games, not live memory
([contract above](#tracker-in-logic-contract)); any other tracker likewise needs its own observation/import
mechanism, and the spoiler is an offline description, not a live state feed.

## Experimental Rupee sources

The native rupee catalog and world admission are separate. A `Rupee` world location must bind to
one saved native source, with its exact file/Hash copies; eight position variants also require
their audited float32 checksum. Neither coordinates nor imported N64 rupee ordinals are identities.
All 109 native sources have catalog labels and source-Hash metadata. The project lead chose
[all 109 together](../plans/rounds/r24-rupees.md#selected-admission--all-109), not a partial
data-backed subset. Per-spot route and delivery qualification still blocks admission.
Selecting the option without admitted sources refuses output, never silently shuffles zero checks.

Setup supplies the full admitted palette before placement: native floor hearts, shields and rupee colours,
the Boomerang, Megaton Hammer and both ocarinas. Songs need **Gifts and songs** on and **Song placement** set to **Anywhere supported**.
The fifteen additional rewards are: boots, Mirror Shield, Kokiri and Biggoron Swords, Lenses of Truth, Echo Gem, the three
spells, Gift of Halved Damage, Ice and Light Arrows, and both tunics. Boss hearts and loose Heart Pieces
require the pick-up button even for tunics. At loose rupee spots, walk into the reward or fetch it.
Repeat ammo can show just the count or another item card. Skulltulas keep the full pickup to finish the check.

With **Gifts and songs**, three empty bottles and a bottle of milk can move to any of those three floor
kinds you shuffle. Ruto's Letter stays separate. Logic can require a bottle, not a sixth bottle. Picking up
an extra one with all five slots owned spends the spot without giving another bottle. The tracker follows
the spot, not the contents of your inventory. [Played examples and limits](../plans/rounds/r31-pr51.md).

Supplied Nothing/foreign placements use custom letter bodies and
location-specific text; the solo fill never places them. See the [full palette](settings.md#what-enters-the-shuffle)
and [development plays and inferences](../plans/world-pickups.md#played-rows). Source/body-family admission and
per-item evidence are distinct; neither is every-pair play proof.
The writer preserves the source Hash, instance parameters, audited group wiring and every age copy;
generated replacements use the existing floor lift. Untraced instance parameters or unaudited script
bindings refuse output, rather than falling back to rupee colours. The Lake letter pair has audited
bindings and is supported. A seed's explicit palette and exclusions can only narrow delivery.
These file checks preserve the source and apply the shared lift. They do not establish persistence,
visible pickup height, water behaviour or the generated actor's own behaviour for every reward at every spot.
A set source Hash means collected. An unset Hash or a missing placement list means unknown, not
uncollected. Owning the replacement doesn't settle it.
