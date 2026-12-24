# Settings and restrictions

This is the command-line and developer reference. Start with the [README](../README.md) or
[seed-pack guide](seed-pack.md) to play. Status below distinguishes in-game observations from
implementation tests; an enabled option is not proof that every combination has been played.
Evidence: [the roadmap index](../plans/00-roadmap.md) plus the linked play records,
[player answers](../plans/playtest/answers.md) and [decisions](../plans/decisions.md).

## Settings strings and reproducibility

```sh
uv run python -m clawshot --shuffle Chest Shop Gift --print-settings
uv run python -m clawshot --romfs C:/Games/OoT/romfs --seed 7 --settings CS1 --out C:/Clawshot/seed-7
```

`--print-settings` prints a shareable `CS1` string and exits without opening the dump. `CS1` alone
means defaults; replace it with the complete printed string to replay custom choices. Explicit
command-line options override its fields, and `--logic name=value` overrides individual logic values.
The spoiler records both effective settings and their replay string. Use `--help` for the full CLI.

Native seeds accept only supported `--logic` overrides. Unchanged world defaults
remain valid; supported non-default values cover free time travel, the return
guarantee, and the derived key/forest/Mido/door modes and return-kit tables.
Prefer `--dungeon-items`, `--forest` and `--door-of-time` for those modes.
Conflicting forest/door fields are still refused. Effective return-kit fields
are regenerated from the selected mode; stored copies cannot override the world.
Versioned seed-replay checks are unchanged; the app's separate, explicit settings carry-over is described below.

For normal play, leave the **Advanced** fields alone. Free time travel and bag bombs have their own
World switches; unsupported tricks are refused. A short playtest uses game-file area codes and a finish
condition instead of the whole game. The three destination controls limit where chosen items may go,
reserve kinds of checks for them, or restrict replacements at floor drops, boss hearts and Skulltulas.
They don't make an unsupported reward safe to give.

Bag bombs without the Bracelet is also supported, off by default:
`--logic bombs_without_bracelet=true` (app: **Bag bombs without the Bracelet**).
It lowers only the ordinary bag bomb's lift requirement and removes strength from the shared `Bombs`
logic predicate. The Bomb Bag is still necessary, including for Bombchus. Bomb Flowers and strength-gated
rocks keep their native requirements; this does not open Dodongo's Cavern's child entrance with bag bombs.
It was played on Longshot 3.2.0 (2026-11-25): in a New Game with the Bomb Bag and Boomerang but no Bracelet,
bag bombs worked and so did the Boomerang, while Goron City's Bomb Flowers still could not be picked up. After
reloading, bag bombs still worked. Not every route the logic opens with bag bombs has been played
([played results](../plans/rounds/r22-games.md#played-results-2026-11-25-longshot-320)).

OoT-only access overrides such as `open_kakariko=open`, `gerudo_fortress=open`,
`scarecrow_behavior=free` and `skip_child_zelda=true` are refused: no native patch
makes them true. The same policy applies to CLI settings strings, app validation
and native seed generation; new imported OoT keys are not implicitly supported.
The CS1 codec and standalone logic-model APIs remain generic for research.

**Adult Rolling Goron Din's Fire trick withdrawn (0.3.1).** An in-game check on
Longshot3.2.0 failed: the cast was too slow even to hit the rolling Goron. The logic no longer
counts it. `logic_link_goron_dins=true` was already refused by0.3.0's CLI/app/native seed policy
with “isn't supported in the remake yet”; there was no UI switch to enable it. Explicit `false`
in old settings remains accepted; enabled input is refused, never silently changed to off.
Bombchus with the Bomb Bag remain valid: one stopped him in the played check.
At the Lost Woods shortcut, the Bow failed to ignite the Bomb Flower. Din's Fire opened the
shortcut from both sides. These are separate from stopping the rolling Goron. A child can't
pick up the flowers on that wall with the Bracelet, but a lit Deku Stick works from Goron City.
[Earlier checks](../plans/rounds/r24-goron.md#031-played-follow-up) · [Child route](logic.md)

Reproduction needs the same seed, settings, generator source/version and world data. Generator
defaults are in `src/clawshot/data/settings.toml`; logic defaults are in `src/clawshot/data/world/`.
A version label alone does not identify the exact source. The generator reads an extracted RomFS;
the pack workflow additionally accepts `.nup` and `.nx` input. Output is changed files under `romfs/`, plus
`spoiler.json` and `play-note.md`, never a copy of the whole game.

The [Tracker's in-logic view](tracker.md#in-logic) works within these limits. It rebuilds a seed's logic from
the spoiler's settings string only when the spoiler's `generator` is this installed Clawshot version and every
location the spoiler names exists in this version's world, since one version label can cover different world
data. Otherwise in-logic is off with the reason shown and item tracking continues
([logic reference](logic.md#tracker-in-logic-contract)).

## Saved presets and updates

On **Seed settings**, choose **Save these settings…**, give the preset a name, then **Save preset**.
Your saved presets appear beside **Defaults** and **Recommended**. Choose a name to load it;
**Overwrite** replaces that preset with your current validated choices, and **Delete** removes
only the preset. Both ask first. Names are case-insensitive, up to 80 characters; the two built-in
names cannot be replaced. Presets contain settings, including inactive and Advanced choices,
not a seed number, game files or output folders. Startup still selects Recommended: there is
no automatic last-used restore.

Presets live in `presets.json`, beside the existing `paths.json`, outside the extracted app:
the Clawshot roaming application-data folder on Windows, Application Support/Clawshot on macOS,
or the `clawshot` directory under an absolute XDG config home (otherwise the home config directory)
on Linux. Updating or unzipping into a new folder does not remove them. Older Clawshot releases
ignore this separate file, so opening an old version does not replace your presets or add unknown
keys to its folder preferences.

When you load an older preset, supported choices carry over. A plain **Settings carried over**
report lists removed options and unsupported values, declared renames, and newly added options
at their current Defaults. Supported members of a partly outdated selection stay selected.
Loading never overwrites the saved original; use **Overwrite** only when you want to keep the
updated choices. If supported choices now conflict with each other, they remain visible for you
to correct, and generating or saving stays disabled until the error is fixed.
The report uses the same choice names as the controls, **On/Off** for switches and **None** for
empty selections. Default-valued internal options are left out; nondefault Advanced values use
plain labels and readable values, without JSON notation.
A switch already shown in the form is not listed again as an Advanced choice. Reloading a
current-version preset does not report unchanged choices; an explanation of an unavailable
setting can still appear.

Settings strings still include their generator version. **Apply** and **Enter a shared seed**
keep exact-version checks; they do not silently translate an old seed recipe.
To reuse choices from an older string, paste it under **Seed settings → Share settings** and choose
**Use these settings in this version**. The same report explains anything that could not carry.
Reusing choices from another version does not guarantee the same item placements; use the original version to recreate its seed.
This action does not change your seed number, start generation or rewrite any existing seed.

CS1 strings omit values equal to that release's defaults. For released versions, Clawshot uses
bundled source-default snapshots to recover those omitted choices before checking them against
the current options. For an unrecognized older development version, it can recover only recorded
values: omitted settings use current Defaults, with an explicit **Not recorded in the source**
notice rather than a claim that those options were newly added. Malformed strings are refused.
After a successful load, the displayed share string names the current generator version; use the
original version and original recipe when you need exact reproduction.

## Dungeon entrances (experimental)

`--dungeon-entrances off|paired` (app: **Dungeon entrances (experimental)**) defaults to `off`
in both presets. **Experimental, Forest/Fire only.** Adult front routing, spawns and Save/Continue
passed on Longshot 3.2.0 ([EN-01](../plans/rounds/r25-entrances.md));
this is not a full shuffled playthrough or a boss-clear/blue-warp check.

`paired` selects one deterministic, reciprocal front-mouth map shared by both ages:

- Only Forest and Fire mouths can swap; both require supported adult entry and clear.
- Deku and Dodongo stay fixed because their entry/clear age contracts differ.
- Shadow, Spirit, Jabu, Water, Ice, Well, Training Ground, Ganon and all other mouths stay native.

Fixed points are possible and listed. The inside front return leads to the paired outside mouth;
it is not an independently randomized one-way exit. Source blockers stay at the source; keys, checks
and dungeon completion stay with their dungeon. Spirit's hand routes stay native.
Boss doors, blue warps, songs, owls, grottos, interiors and time-travel mechanics are not shuffled.
**A blue warp still lands at its native location, not the shuffled outside.** No new age gates,
forced era changes, starting equipment or free time travel are added.

Complete supported worlds only: playtest `--areas` recipes are refused. Real time-of-day access and
the moved graph drive fill, first-pull/adult-return and arrival/front-return certificates.
The legacy OoTR entrance flags are not a substitute for this setting; do not enable them or override
its derived `ensure_tod_access`. Native/off settings strings and output metadata omit this option.

On-mode spoilers and play notes include a versioned complete map, including reciprocal returns,
supported ages and native blue-warp landings. Tracker reconstruction validates it against the seed,
settings and generator; a missing/mismatched map disables in-logic, not ordinary item tracking.
The Checks tab shows connections only after **Show locations and entrances (spoilers)** is confirmed.
OBS never receives this map. [Played front-door checks and remaining limits](../plans/rounds/r25-entrances.md).

Use a complete, unmodified supported game dump. Before writing a swapped front, the writer
refuses altered native arrival/start/intro contracts and front-preload resource identities;
the error names the game dump as the cause. This is not a certification of every game resource.
Forest's native blue warp is reported as **Kokiri Forest** in paired and entrances-off logic,
spoilers and tracker. The game's warp is unchanged; this adds no new played landing proof.

## Excluded locations

In the app, **Excluded locations** groups checks by area. Search by check name, world name or area.
The list leaves out fixed progression sources and [things that aren’t separate checks](#what-enters-the-shuffle).
If an older list includes a name no longer offered, it stays under **Other** so you can remove it.
A valid exclusion still works even if the app no longer offers it. Excluded checks never hold progression;
they still receive ordinary or priority non-progression items. Nothing is excluded by default.
This filters the picker's suggestions, not checks in the tracker, placed items or supply routes.
The CLI accepts exact world check names:

```sh
uv run python -m clawshot --shuffle Chest Gift --exclude-locations "ZR Frogs Ocarina Game" "Kak 100 Gold Skulltula Reward" --print-settings
```

`--exclude-locations` without names clears a list loaded from `--settings`. The list travels in
CS1, `spoiler.json` and `play-note.md`. Unknown names and insufficient compatible non-progression
capacity are refused with an explanation. An unshuffled progression reward cannot be excluded:
shuffle that kind or remove the check. An unshuffled non-progression reward may stay in the list.
Existing song, shop, dungeon-item, pickup-palette and delivery holds still apply; exclusions never
override those restrictions or the adult-return/beatability proofs. Fill failures name the list;
no output is written for a seed that cannot be proved. This changes generation only, not the game.

## What enters the shuffle

`--shuffle` selects kinds; default is `Chest`. Checks excluded for unresolved access or unsafe
grants stay unchanged even when their kind is selected. Upgrade chains are always progressive,
in chests, floor pickups and some gifts; see [Progressive items](#progressive-items).

**What to shuffle** lists the groups below.
Point at a card for its description. A large reward in a small chest worked in play.
For the Kokiri Shop price and purchase checks, see [Shops and scrub prices](#shops-and-scrub-prices).

New seeds keep Fire Temple cell chests available after you finish the temple. Before then,
talk to each freed Goron first; in older seed folders, do so before defeating Volvagia.
[Fire Temple cell advice](fire-temple-cells.md).

**Not separate checks.** A second copy of a chest, the wrong answer to the Goron City signs
and Dampé’s repeat rupee prizes don’t add rewards to find. Trap chests have no item.
In the Treasure Chest Game the owner’s key and the five pairs of room boxes are part of each game;
only the first grand prize counts. Mask loans, repeat Scrub sales and renewable supplies such as fish,
bugs, fairies and Blue Fire stay available in the usual way. One-time sales, ordinary shop shelves
and Great Fairy gifts can still be shuffled.

**Treasure Chest Game: first prize.** Chest shuffle includes only the first prize, in both
**Defaults** and **Recommended**. Logic requires child Link at night after time can flow,
a usable Lens, magic and 10 rupees. It follows the Lens-revealed key choices,
never lucky guesses or six permanent keys. The starting wallet covers the fee; the logic assumes
you can gather the rupees, not that your current balance is already enough.

The Lens preview and the owner's line still promise a Piece of Heart; the opened chest gives
its assigned reward. If a hint names the prize it uses the assigned item; the tracker reveals it
after collection or with spoilers on. A Boomerang was obtained, used and kept after reload on
Longshot 4.1.0. The repeat game refused another entry, so its payout was not played; the two
quick-select sorts were not reported separately. On Longshot 4.1.0 a Giant Wallet, double magic,
a first Bomb Bag and the Slingshot (with the Bullet Bag (50) kept) were each also received here once.
The Bomb Bag and the Slingshot were kept after saving and reloading; a reload was not reported
for the wallet or the magic. The Slingshot was not fired.
Untried prizes here rest on reading game files, not play at this chest.
Songs, ocarinas, spells, Ice Arrows and Light Arrows can appear
when the chosen settings already let them shuffle. The Lens cannot be its own prize in a
generated seed: logic needs it to reach this check. Fire Arrows stay at their native source.
The eight upgrade sets are allowed here under the existing pool and logic rules: Hookshot/Longshot,
strength, scales, wallets, Bomb Bags, Bow/quivers, Slingshot/bullet bags and magic meters.
Defaults and Recommended cannot put Hookshot/Longshot, strength upgrades or Bow/quivers here:
every copy is kept on the adult side, and this shop is child-only. **Free time travel** removes
that placement restriction. The usable-Lens rule still needs magic before this prize.
Of these, one wallet, one magic meter, one Bomb Bag and the Slingshot were received at this chest;
the Bomb Bag and the Slingshot were kept after saving and reloading. The Slingshot was not fired. Other upgrades have not all been tried here.
Progressive Strength was also received at the Treasure Chest Game's first prize, once: with the Silver Gauntlets already owned and no Goron Bracelet, the child got the Goron Bracelet, the Silver Gauntlets stayed, and both were still there after saving and reloading. Lifting with it was not tried there.
The separate [progressive-prize record](../plans/rounds/r31-tcg-progressives.md) lists what was played.
Dungeon keys or key rings, boss keys, maps, compasses and Fortress jail keys remain held here:
a limit of this build, not of the game. That additional limit does not restrict Defaults or
Recommended, which already keep dungeon items in their own dungeon and leave jail keys native.
Other destination restrictions still apply. The tracker reads the native first-win state,
not possession of the reward or the ordinary chest-open flag.

| Kind | Scope and acceptance |
|---|---|
| `Chest` | 178 of 184 ordinary chests plus the Treasure Chest Game's first prize: 179 shuffled chest checks. Changed chest grants work in game. Includes the played bridge bean, ranch Hookshot, late windmill Longshot, Field/Lake, four-torch Lake grotto, Valley grottos, Fortress underground, Fountain scarecrow and Well hidden-hole routes. Goron City's sign-puzzle platform is reached and left with the adult's short Hookshot (tested on Longshot 3.2.0); its Time Block is absent. The Well requires the Lens conservatively. Duplicate/failure copies and repeat chests stay unchanged. The Treasure Chest Game's ten room boxes, keys and later red-rupee prize stay native. |
| `Shop` | Ordinary shop shelves, native-display items only; slot swaps, restock and Castle Town purchases have in-game evidence. Bought goods (refills, ammo, Bombchus, bottle contents, hearts and magic jars) go only to shop shelves in every seed; no setting moves one to a chest, gift, scrub, floor pickup or Skulltula. Mask loans stay unchanged. |
| `Gift` | Eligible NPC and song gifts, including Great Fairies, Kokiri shopkeeper, the adult Rolling Goron's and King Zora's tunic gifts, all seven frog checks and, by default, the first paid item from Medigoron, Granny and the Wasteland carpet seller. These families have in-game evidence, not every individual swap. The shopkeeper's late window passed. See the remaining held checks below. |
| `Scrub` | Four kinds of one-time Deku Scrub sale. Repeat stock is not shuffled. The adult Mirror Shield purchase that previously froze now finishes; other item/age combinations are not all played. |
| `BossHeart` | Eight boss-heart checks, off by default. Limited to the floor palette below. King Dodongo's Hylian Shield grant/no-respawn was observed; not every combination. |
| `Freestanding` | Fourteen anchored floor Heart Pieces, off by default; the same floor palette below. The Fairy Ocarina is admitted again: the Kakariko Impa's-house Heart Piece spot that gave an empty roof as original child in an earlier build passed on 2026-12-02. Ranch tower Hylian Shield collected/equipped with its saved Hash set; other surfaces, underwater pickup and complete reload coverage are not all verified. |
| `Token` | All 100 native Gold Skulltulas, off in both presets; needs `Chest` (Token alone is refused). Admitted rewards: native tokens, fixed Boomerang/Hammer, shields/swords/boots/tunics, new empty/Milk bottles, all rupee colours, Heart Pieces/Containers, fixed Nut/Stick capacity, ordinary arrow/bomb/nut/stick bundles, Bombchus, magic jars/spells/arrows, Lens, Echo Gem, Double Defense, Scrub Business Seed, both ocarinas and (with `--songs anywhere`) the twelve songs. Core, packets 1–3 and the separate first-Time-ocarina part passed on rc.3; each catalogue member still needs its own native structural check, not every member/boundary was played. See `src/clawshot/data/token_rewards.toml`. Tokens spill only into shuffled chests; non-token grants add no token. The Field and ranch trees work by day, the ranch tower needs night/retrieval, and wetlands needs the child wall kill before the adult crate. |
| `Rupee` | **Freestanding rupees (experimental)**: off by default and in both presets. All 109 ordinary green/blue/red/purple sources keep their saved `Hash` across all 167 child/adult/Alternative copies; completion is the source, never `IsGet.<reward>`. Pots, crates, enemy/scrub drops and silver rupees stay unchanged. The full delivery palette is the floor palette below, plus all rupee colours; **not arbitrary raw major-item actors such as Hookshot**. Every source admits that palette on every surface class (dry, shallow and deep water, river current, Dampé's race, the scripted Lake letter pair). Five sessions across spot types and a second player's later item tests did not cover every spot and reward together. “Native rupee colours only” means rupee rewards only, not a rupee model secretly granting another item. Missing/held/uncatalogued sources block global admission before native I/O; area slices may contain fewer checks only after global admission. [Source-family evidence and session limits](../plans/rounds/r24-rupees.md), [later pickup plays](../plans/world-pickups.md#first-phase-2-run-wp13-2026-12-03). |

**Great Fairy heart rewards:** all six fountains have a completed automated visit using
Clawshot **0.3.7 on Longshot 3.2.0**: Death Mountain summit, Hyrule Castle, Zora's Fountain,
Desert Colossus, Death Mountain Crater and Ganondorf's Castle. Selected Container/Piece cases
verified one award, healed hearts, farewell and movement afterward. These are **automated,
not played by hand; none ran on Longshot 4**. They do not prove every reward/age combination
or natural access route; Crater used a deliberately adjusted private arrival fixture.
[Detailed coverage](../plans/rounds/r28-great-fairies.md).

A player later collected shuffled Heart Containers at the summit, Hyrule Castle, Crater and
Ganondorf's Castle on Longshot 4.0.0 (2026-12-07). The summit did not repeat its reward on a second
visit. Ganondorf's Castle showed a false Double Defense outline on the older hearts until pause.
A later visit there with a fixed fee of 10 gave a Heart Container without that outline or a late
card, and control returned (8 December; [played fee visit](../plans/rounds/r29-fairy-fees.md#human-fixed-10-row--played)).
Zora's Fountain, Desert Colossus, other rewards/languages and natural Crater travel are not thereby played. [Earlier visits](../plans/rounds/r29-fairy-text.md#played-results).

**Dampé's digging tour, in every seed:** his first completed paid dig at the instructed spot
gives its prize once, with the correct appearance; normal fees still apply. There is no setting.
At tour start he directs you to the Royal Tomb: face out and dig just past the middle grave
in the first row of seven. Without Gift shuffle this is the vanilla Piece of Heart; if the
shuffled check is excluded it gives its assigned non-progression reward. Other soils and
later digs have ordinary results. A player checked the directions, an unshuffled Piece of Heart and an
ordinary result after Save and Continue on Longshot 4.0.0 (2026-12-08). Earlier Boomerang/Hammer appearances passed;
song appearances and the remaining payment/interruption cases are unplayed ([coverage](../plans/rounds/r29-digging.md#played-results-on-the-shipped-flow)).
On Longshot 4.1.0 with game version 1.1.1, the shuffled Boomerang rose without the Piece of Heart glow.

**Dampé's race:** rupees you take stay gone, so you can rerun the race to collect the rest.

**Zora's River current:** in play, rewards lying in the current stayed where they were
instead of drifting. At a rupee spot, walk into the reward or fetch it with the Boomerang
or Hookshot. You don't need to press the pick-up button, even if you see a Piece of Heart.
The button is for rewards at the original heart spots, not rupee spots.

The windmill floor check is in logic only through its adult approach from Dampé's grave, not
child Boomerang retrieval. The cow-shed roof pickup remains a separate native check, not the
rooftop man's gift. These source-logic corrections do not expand the floor palette or certify
every surface ([ranged pickup audit](../plans/rounds/r20-audit.md)).

With Gift and Token selected, played bottles, Double Defense, the Echo Gem and gold rupees may also reach
Skulltulas. With Gift selected, eight gift items may also be found in shuffled chests: Light Arrows, Nayru's Love,
Farore's Wind, the Echo Gem, Double Defense, Biggoron's Sword, an empty Bottle and Rupees (200); they never go
to one-time scrub sales. Fixed Deku Stick and Nut capacity upgrades may be found in chests as well as at one-time
scrub sales and, with Token on, at Skulltulas. On Longshot 3.2.0 (2026-11-25), a player checked each of these chest
rewards (right model and text, and the item works) and the Stick upgrade from a Skulltula; the Nut upgrade's
Skulltula pickup passed earlier on rc.3 ([evidence](../plans/rounds/r22-lifts.md)).
Din's Fire can appear in a chest, but not at a one-time scrub sale, a grotto scrub or the
Master Sword pedestal. It can still come from its usual gift or a Gold Skulltula. The
Skulltula pickup was checked separately from the chest.
Token placement retains the existing seeded random ordering; there is no target percentage or weighting.
Reachability, container requirements, pool composition and earlier fill stages still limit the result.

Skulltula ammo requires its existing container before the source; refills never grant a bag or weapon.
**D25:** Bombs and Bombchus require an independent Bomb Bag at every shuffled destination, not only Skulltulas.
Arrow and stick bundles retain their container screens, at Skulltulas and at the three floor kinds; the native new game already has an empty Nut Bag.
The legacy labels **Deku Nuts (5)** and **Deku Stick (1)** each deliver the native bundle of **3**.
Scrub Business Seed is not an ammo bundle or N64 Magic Bean: the played pickup added one seed; using it
without buying anything **does not consume it**, which is native behavior.

**Bottles on the ground.** Turn on **Gifts and songs** to mix three empty bottles and one bottle of milk
into the shuffle. They can replace boss hearts, loose Heart Pieces or loose rupees if you shuffle those spots.
**Recommended** already shuffles gifts and boss hearts. **Defaults** shuffles chests only. Ruto's Letter
stays at its own spot. If you already own all five bottle slots, an extra bottle disappears and the tracker
still marks the spot collected. An ordinary seed has no sixth bottle.

**Picking up ammunition and rupees again.** The spot decides how to collect the reward: press the pick-up
button at a heart, or walk into a loose rupee's replacement or fetch it. The game decides what you see next.
Picking up the same ammo again may show just the count, or you may get the item card again.
At the Kokiri Forest pool, fetching the second bundle of Deku Nuts with the Boomerang gave another card.
Walking into the second bundle on another run showed just the count. The runs also differed in when the
player saved, so the Boomerang may not be the reason. With a full Bomb Bag the bombs still disappeared
and the count stayed at 30. After saving and reloading, all three spots were empty.

**Gold Skulltulas are different.** They keep the full pickup each time, even for a repeat, so the spider
stays defeated. This rule also covers full bags, not yet checked in play at a spider. Two ranch Skulltulas
gave five Bombchus each with two full hold-ups. Other checks on Longshot 4.1.0 included an empty bottle
at King Dodongo's heart and milk at the ranch Heart Piece. Both spots stayed empty after reloading, and
drinking the milk left half a bottle. [Pickup checks and limits](../plans/rounds/r31-pr51.md#row-30-wp51-king--17-december-2026)
and [earlier runs](../plans/world-pickups.md#played-rows).

**Excluded at Skulltulas:** songs unless `--songs anywhere`; progressive copies and their fixed tiers; keys, maps and
compasses; every `Buy*`/shop-stock item (including refills and bottle contents); trade items; and Gerudo Pass
(Gerudo Membership Card). Their existing destination/pool holds remain unchanged. Fire Arrows and other
out-of-pool items are not silently added.

With Gifts and songs, the 10, 20, 30, 40 and 50-token House rewards can hold needed items. The 100-token
reward cannot by default, even with token shuffle off. This rule doesn't limit the Rainbow Bridge's token count.

`--shuffle-100-token-reward` (app: **100-token reward**, under Items) is a separate
default-off opt-in for [#12](https://github.com/hiKareeem/Clawshot/issues/12); both presets keep it off.
It needs `Gift` shuffle (an effective spoiler string's `NPC` also counts) and is refused otherwise.
When on, only that automatic non-progression rule is lifted: the first 100-token reward may hold a
progression item, so a seed can require collecting all 100 Gold Skulltula tokens. The threshold stays 100
and other destination holds and exclusions still apply. `--no-shuffle-100-token-reward` overrides a
settings string; CS1 stores the choice. The shuffled reward is the father's first `GatheringTokenGold`
grant (Event215), gated by the quest's native completion; his later repeat 200-rupee payout (Event471)
is not a check and stays native (native trace:
[section 35](../plans/03-game-data.md#35-round-8-gift-checks-native-identities-and-success-only-merchant-sales-cs8d)).
Played on **Longshot 3.0.0 stable, 2026-11-20**: the first reward gave Hammer at 100 tokens,
then the native repeating 200-rupee gold payout. This does not certify every possible replacement
([100-token reward checks](../plans/rounds/r19-tokens.md)).

Cows, pots, crates, recovery hearts and silver-rupee puzzles stay unchanged;
loose rupees change only with `Rupee` above. Dungeon rewards have
their own default-off option below. Earlier pot and ground-rupee
experiments are not seed options: grants were observed, but a thrown pot stranded and lost its
reward. Completion and recovery are not solved by a destruction flag.
Cow work remains research only: no cow locations, option or production patch shipped
([cow research](../plans/rounds/r19-cows.md)).

Forced diagnostic placements are not shuffle options or beatable seeds. Their core, reward-family,
route and first-Time-ocarina parts provide the played evidence for this explicit catalogue; they do not
establish every item, full-capacity case or route combination.

Maintainer packet/checker tools live in `tools/token_packets/`, outside the release package.
From the repository root, run `uv run python -m tools.token_packets.token_family_packet`
with `--manifest`, `--baseline`, `--save` and `--phase` to check a staged family or route packet read-only.

**Ocarinas and songs at Skulltulas and on floors.** Both instruments use generated
`Obj_Clawshot_Ocarina_*` actors; songs use `Obj_Clawshot_Melody_*`. These packs are selected by settings:
a Gift kind plus an admitted destination for that instrument (`Token`, `BossHeart`, `Freestanding` or `Rupee`, for either ocarina); additionally `--songs anywhere` for songs.
The native moat `Obj_Ocarina_Time` is not their world donor. Pickups float above the original spot;
ocarinas glow warm white, songs use their own effect, and every non-token Skulltula reward spins.
The H1/H2/TG2/TB3/TB4/SP1 records span Longshot 3.1.1 and 3.2.0, not every source/reward pair.
Not every song/source pair was individually played; other admitted songs are accepted by analogy.
**Known issue:** after a Time Skulltula pickup while Fairy is active, Fairy's model/sound may remain
until Save/Continue. Time is owned/selected; a player confirmed both instruments function identically and
accepted this as cosmetic. Individual historical observations and remaining checks are recorded in the
[integration evidence](../plans/rounds/r22-pr42-integration.md); they are not a pass of every floor pickup,
song, source or collection order.

At Queen Gohma's heart, both ocarinas worked. Prelude of Light was picked up there and used to warp,
including after Continue. Zelda's Lullaby was picked up there and did not return; using it was not
separately demonstrated. At freestanding spots, Prelude and Bolero were used in play and Lullaby
was picked up. Prelude and Lullaby from Skulltulas were both used in play. Several songs also came
from chests. Other combinations are supported by analogy, not individual play checks.

The Fairy Ocarina can be at **Token, BossHeart, Freestanding and Rupee**; supported chest/NPC
delivery is unchanged. In daylight, the Market GS gave a spinning Fairy, full item-get animation, playable
instrument and updated D-pad. The same child's shed roof gave Bolero with a Time-ocarina model/red VFX;
Bolero was playable and Fairy stayed selected. These passes were on7968343, before the ineffective
generated-Fairy Large override was reverted. Final-head Token artifact comparison/replay is tracked in the
integration record; this play does not prove the reverted classification. The empty Fairy roof did not
recur: a 2026-12-02 run at the same Kakariko Impa's-house Heart Piece spot, as original child,
showed the Fairy Ocarina with the full get, and it was gone after save, title and load.

Neither shield pickup added health: King Dodongo's replacement shield gave no extra heart and did
not return, and the shield at the ranch tower could be equipped without adding a Piece of Heart.

All three floor kinds (`BossHeart`, `Freestanding`, `Rupee`) hold **Heart Container, Piece of Heart, Deku Shield,
Hylian Shield and red rupee**, the **Boomerang**, the **Megaton Hammer** and **both ocarinas**. Songs need
**Gifts and songs** on and **Song placement** set to **Anywhere supported**. Floor Heart Pieces and rupee spots also admit fifteen fixed rewards: **Iron Boots, Hover Boots,
Mirror Shield, Kokiri Sword, Biggoron Sword, Lenses of Truth (Lens of Truth), Echo Gem (Stone of Agony), Din's Fire, Farore's Wind,
Nayru's Love, Gift of Halved Damage (Double Defense), Ice Arrows, Light Arrows, Goron Tunic and Zora Tunic**. All fifteen are also admitted at boss hearts. How a pickup is
collected follows the spot, not the item: at boss hearts and floor Heart Pieces everything, shields and tunics
included, is picked up with the pick-up button and cannot be fetched with the Boomerang or Hookshot, like the heart it
replaces, a red rupee included; at rupee spots everything, hearts and heart pieces included, is collected by walking
into it, with the item's own get, and can be fetched, like a rupee. No separate Boomerang,
Hammer or additional-item option is needed. Shuffle the items' source kinds to put them in the pool, and enable the
floor kind where they may appear. Recommended already enables boss hearts; Defaults shuffles chests only.
Floor Heart Pieces and rupee spots remain off in Defaults and Recommended. A player tested the additional rewards during development on Longshot 3.2.0:
each of the fifteen at a Rupee spot; Kokiri Sword, Din's Fire, Light Arrows and Goron Tunic at floor Heart Pieces;
and Lenses of Truth, Ice Arrows, Nayru's Love and Zora Tunic at boss hearts. Other newly admitted item/kind pairs are inferred, not individually played ([played rows and limits](../plans/world-pickups.md#played-rows)).

The three floor kinds also hold ordinary ammo and two capacity upgrades: **Arrows (5), Arrows (10), Bombs (5), Bombchus (5),
Deku Nuts (5), Deku Stick (1), Deku Nut Capacity and Deku Stick Capacity**. Despite their names, the nut and stick
bundles each give three. The capacity upgrades show the full pickup. Full bags need care: a spot can be used
up without adding ammo, as seen with arrows and bombs. Arrows and sticks are never
placed at a floor spot that can be reached before their container (a stick picked up without a stick bag would be lost); bombs and
Bombchus need a Bomb Bag (D25); nuts need nothing. A player collected these rewards on Longshot 4.1.0 (2026-12-09): Bombs (5), Bombchus (5),
Deku Nuts (5) and Deku Stick (1) at rupee spots; Arrows (10), Bombchus (5) and the red rupee at a floor Heart Piece; Bombs (5) and
both capacity upgrades at boss hearts. Another player collected Bombchus (5) by walking into a shuffled rupee spot
on Longshot 3.2.0 during development. Arrows (5) and the remaining pairs do not have individual play checks.

For loose rupees, each of the fifteen additional rewards was tried once at one spot. A second player
tried each kind of spot, including the river current, not every spot or reward. Each spot stays collected
across ages.

At the Gerudo Valley waterfall, in an earlier build, uncollected Light Arrows disappeared after a reload made beside them and came back after leaving the valley. The 2026-12-08 runs on Longshot 3.2.0 no longer showed this there or at the ranch tower.

Arbitrary raw major-item actors remain unsupported on the floor and can crash.

An external placer using Clawshot's Python API can supply **Nothing** or **another player's item** at supported checks.
These use the letter model and their own text without granting local inventory; foreign text is location-specific.
The app and CLI cannot import a placement list, and ordinary seeds never contain either reward.
A player tested the Lost Woods target examples during development on Longshot 3.2.0, not other gifts or the gift's reload; other custom gift combinations are built, not played.
Heart Containers from chests have no recorded in-game acceptance.

**Item-get fanfare.** Every seed gives the Fairy Ocarina and the twelve songs the Large get type
the Ocarina of Time always had. Full fanfare was seen at the played item/source pairs: boss hearts, a
freestanding Heart Piece spot, freestanding rupee spots, a Gold Skulltula drop, chests and three gifts (the Lost
Woods target prize, Anju's prize, the Hyrule Castle Great Fairy). In the Saria farewell check there
was no standard full item get; Impa's checked unshuffled lesson looked unchanged. These are individual
observations, not a promise about every scene: the existing farewell-skip and instrument-stock rules
still apply ([scene handoffs](#scene-handoffs-experimental)). Not every source was played
([played rows](../plans/world-pickups.md)).

### Starting inventory (experimental)

Empty/off by default; new games only. Existing saves are never changed.
Starting item choices remain experimental; the separate full-wallet switch does not carry that label.
`--starting-items "Kokiri Sword" "Slingshot" "Ocarina of Time" "Zeldas Lullaby"`
chooses audited native items. The app lists the supported choices, including all twelve songs and
each ordinary dungeon's map/compass. `--starting-items` alone clears a settings string's selection.
`--starting-hearts 3` adds three hearts to the usual three; valid extras are 0–17.
`--starting-full-wallet` starts with 200 rupees, or 500/1000 with the selected Adult/Giant Wallet;
`--no-starting-full-wallet` overrides an imported string.

Choose a concrete upgrade tier, not a number of copies: Longshot includes Hookshot, Golden Gauntlets
include the child Bracelet and Silver Gauntlets, and Quiver/Bullet Bag upgrades include Bow/Slingshot
and their containers. Lower selections in the same family do not add extra tiers.
Native bag grants supply their declared ammunition; a Bomb Bag never invents Bombchu ownership.
Bombs still require age-appropriate strength unless **Bag bombs without the Bracelet** is on. Other equipment is owned, not forcibly worn:
equip sword/shield in the pause menu. The selected ocarina is active (Time wins if both are chosen).
With the adult-return guarantee, starting strength no longer proves the child learned Saria's Song.
If that song remains at its fixed child source, also start with it, enable Gift/song shuffle, or enable
free time travel; otherwise validation refuses the combination rather than assume a safe return.

Logic owns the initial items before its first check. Each selected item or progressive-prefix copy
actually present in the shuffled pool becomes a red rupee; extra hearts replace pooled Heart Containers
when present. Pool size stays fixed; unshuffled native rewards remain. Missing songs leave junk in
song slots, not extra copies of other songs. A starting spell/arrow's native magic floor counts as
one initial magic copy and removes one pooled magic copy too.

Starting ownership does **not** complete the corresponding lesson, source, dungeon or story quest.
Impa's real send-off, Malon's source for Epona, the Ice Cavern chest, Forest completion/Prelude and
pedestal age transitions remain separate. A prelearned Storms song retains the Windmill's first lesson.
Starting with the Kokiri Sword natively replaces Saria's first event door with a plain door.
That start therefore inherits the existing Saria fast-start state (opening histories, open door,
talked-to flag and Kokiri map visit). Later song lessons and Saria's bridge farewell remain separate.
Trade items, bottles, masks, Lens, raw ammo, keys, tokens, dungeon rewards and arbitrary names are refused;
they need additional source/slot/active-equipment contracts, not guessed save values.
The broad inventory, Continue and Time-ocarina lessons passed in play. On Longshot 3.0.0 (2026-11-21),
a New Game with Kokiri Sword, Deku Shield, Boomerang, Slingshot, Bomb Bag, Goron Bracelet, Hookshot, Ocarina of
Time, Zelda's Lullaby, Song of Storms, Adult Wallet, Deku Tree map/compass, 6 hearts and 500 rupees had those
items, songs, hearts and rupees present and working; Impa's Lullaby and the Windmill's Storms lessons still
played with the songs owned; the Ocarina of Time stayed equipped after Saria's gift; and the Master Sword pull
worked. After the Saria-state fix, that starting Kokiri Sword's Kokiri Forest pause map, Deku Tree map/compass
and Hyrule Field big map also worked. Other choices retain their documented evidence limits.
Evidence and provisional pool policy: [starting inventory record](../plans/rounds/r20-start.md).

### Progressive items

Every upgrade chain is progressive, OoT Randomizer style, and there is **no setting** to turn it
off (2026-11-13):

| Family | Tiers, in order |
|---|---|
| Progressive Hookshot | Hookshot, Longshot |
| Progressive Strength | Goron Bracelet, Silver Gauntlets, Golden Gauntlets |
| Progressive Scale | Silver Scale, Golden Scale |
| Progressive Wallet | Adult Wallet (500), Giant Wallet (1000); the 200-rupee wallet is starting equipment |
| Progressive Bomb Bag | Bomb Bag, Bomb Bag (30), Bomb Bag (40) |
| Progressive Quiver | Bow, Quiver (40), Quiver (50) |
| Progressive Slingshot | Slingshot, Bullet Bag (40), Bullet Bag (50) |
| Progressive Magic | Magic Meter (Single), Magic Meter (Double) |

**Where a copy can be.** In a chest, at a floor pickup (rupee spots, heart pieces, boss hearts)
and at some gifts, each when its kind is shuffled. Shops, scrubs and Gold Skulltulas cannot hold
one, so the fill never places a copy there.

- **Chests.** The chest event reads what Link owns and chooses the next tier before the get
  window, so the window's name and text and the granted item are that tier; the model rising
  from the chest stays the family's first tier ([section 47](../plans/03-game-data.md)).
  Every physical chest linked to a check must have a supported source-bound opening.
  Unreviewed variants remain eligible for ordinary fixed rewards, but not progressive
  copies; the generator applies that exclusion before fill rather than failing at write time.
- **Floor pickups.** The pickup lying in the world is always the family's first tier (a Hookshot,
  a Goron Bracelet, a small Bomb Bag and so on), and so is the model Link holds up; the text and
  the item received are the next tier. In a seed with a copy at a floor pickup, every floor
  pickup's get starts three frames later (no pause was noticed in play).
- **Gifts.** With gifts shuffled and no starting ocarina, 13 of the 62 gifts can hold a copy.
  Examples include Anju, the Lost Woods target, the Hyrule Castle Great Fairy and the man on
  the Kakariko roof. Starting with either ocarina and allowing songs anywhere brings the
  total to 23, or 22 when the courtyard skip actually runs and Impa's lesson stays out. The castle moat
  item and the lost dog reward stay out regardless of starting items. Some gifts are included
  because another gift gives its reward in the same way.

On Longshot 4.1.0 (2026-12-21 and 22, on the 0.3.12 code), one player tried all eight families at rupee
spots, four at loose heart pieces and three at boss hearts.
He tried seven different gifts. His notes don’t establish whether he had an ocarina for Malon, Impa or the moat, so we don’t know which scene ran.
The Light Arrows cutscene is included by analogy with Impa’s normal handover, not a direct test.
Some families were collected repeatedly at rupee spots. Two successive copies at boss hearts
weren't tested. Not every family was played at every kind
([record](../plans/world-pickups.md)).


**Native upgrades are bonuses.** Wherever a native check still gives a fixed upgrade (Darunia's
Bracelet, a Great Fairy's magic, a Skulltula wallet, a minigame bag or scale), the shuffled checks that can hold a copy also
hold the full set of copies, one per tier, each replacing an ordinary filler item, and the logic
counts only the copies. No play order between native rewards and chests is assumed or needed.
A native reward never downgrades: where the native grant would not keep a higher tier, it is
skipped when that tier or a higher one is already owned.

**Child-strength exception.** Logic requires Darunia's native Bracelet route: his door, Zelda's
Lullaby and Saria's Song. That gift adds no copy tier. The pool starts with three strength copies, minus any tiers you start with. Adult strength stays copy-only.
An early copy Bracelet physically works out of logic, but
logic never relies on it for child strength. Darunia stays unshuffled even with free time travel.


**Which tier.** The next tier above the highest one owned. A copy opened when its family has no
tier left (for example after a native bonus) is a **harmless leftover**: it gives the last tier
again and no tier becomes unobtainable. Progressive Strength gives child Link's Goron Bracelet
first whenever it is missing, even to adult Link, because adult gauntlets do not supersede it
across time travel (2026-11-12). Progressive Quiver and Slingshot give their weapon first,
then capacity; a fixed bag upgrade alone is not the weapon. Progressive Magic gives the double
meter once Link has any magic, including the meter a spell, the Lens of Truth or magic arrows
open. Logic counts only copies: the Nth copy is tier N ([logic reference](logic.md)).

**Progressive Bomb Bags:** With no bag, the first chest upgrade in a new seed gives 20, not 30.
On Longshot 4.1.0, a player confirmed the first bag's message, appearance and capacity. Later
upgrades can still show the small bag even when the message and capacity change. The 40-bomb
upgrade's appearance was not checked with this fix. Earlier seeds and saves are unchanged.

**Names.** Hints, `spoiler.json` and `play-note.md` name the family ("Progressive Hookshot"),
never a tier. The spoiler's `progressive_grants` and the note's Progressive items table list each
copy's tiers in order and the tier it gives in one canonical replay of the seed's search spheres,
marking leftovers. That depends on collection order: it is not a play order and not a promise for
another route.

Status: played on Longshot (2026-11-13). Mido's chests gave Hookshot then Longshot and
Silver then Golden Scale; separate chests gave every remaining top tier (Bomb Bag 40, Quiver 50,
Bullet Bag 50, Golden Gauntlets, Giant Wallet, double magic); Darunia's dance with the Bracelet
already held kept Silver Gauntlets and gave no duplicate. Get windows name the tier received;
the rising chest model still shows the base item. A seed puts one copy in a chest; several copies
granted inside one chest event read stale ownership, so that is not supported.

### Gifts: enabled versus held

`Gift` includes five frog song prizes contributing **Rupees (20)** each, the Storms prize and the
bug game. All seven passed the frog experiment. The two deterministic Bombchu Bowling
prizes (first win, second win, then the usual rupees) and both normal shooting-gallery prizes
are confirmed in game ([minigame play records](../plans/playtest/answers.md)).
With **Gifts and songs**, the attendant names each shuffled prize before you play. On Longshot
4.1.0, the player saw the right offers for the first two wins, then a Red Rupee offer. That last
offer can match the second prize. That check did not cover a third payout or the prize on display.
Rental weapons do not become inventory rewards. Both expert galleries remain unshuffled:
native expert wins pay repeatable wallet rupees, with no separate first-win prize.

In every seed, **LW Ocarina Memory Game** gives its prize on the first completed won round and sets the
native once-flag: the shuffled reward with `Gift`, or the vanilla Heart Piece without it.
It then keeps the native post-prize session state and repeat payouts. Failure or declining gives nothing.
No setting: this matches the other minigames' first-win policy. Its all-five-ocarina-buttons logic
requirement is unchanged. It was played on Longshot 3.2.0 (2026-11-25) with a shuffled prize: declining or
missing gave nothing, the first won round gave the prize, the Skull Kid then said there were no more prizes, a
later win paid a Blue Rupee, and after reloading the prize was still owned and not given again. The unshuffled
Heart Piece case was not played separately ([played results](../plans/rounds/r22-games.md#played-results-2026-11-25-longshot-320)).

With `Gift` selected, the child Market Potion Shop bottle tutorial and Dampé's graveyard
digging prize give shuffled rewards. Both passed their in-game checks on 2026-11-10
([play records](../plans/playtest/answers.md)). Accept the shop owner's offer by day; the shuffled
gift skips the bug-catching lesson. Without `Gift`, the free bottle and lesson stay unchanged,
and logic still counts that bottle. The digging prize now uses the appearance described above.
Market expert wins pay 30 rupees and Kakariko expert wins 70, including the first win. Clawshot's
held first-expert-check experiment would add a new once-only prize; it is off under every setting.

With `Gift`, the adult Rolling Goron's tunic gift and thawed King Zora's tunic gift are shuffled checks. Their
usual requirements stay: stop the Rolling Goron as adult, or thaw King Zora with Blue Fire. Both were played on
Longshot 3.2.0 (2026-11-25): Ice Arrows and the Mirror Shield came in place of the tunics, neither gift repeated,
and Goron City's doors and story continued as usual ([shop and gift checks](../plans/rounds/r22-shops.md)).
The Goron and Zora Tunics themselves can still be found in shops and chests.

In every new seed, with or without `Gift`, adult Link gets the Rolling Goron's scene on his first
visit from Death Mountain Trail if he hasn't seen it yet. You still have to stop the Goron yourself.
If the city introduction hasn't played, it waits for child Link's first visit from the trail.
A community tester's save on Longshot 4.3.1 recorded the scene on the first adult entrance. The tester
also reported seeing the Goron rolling, without saying which visit. Stopping him, his reward and the
child's later introduction were not tried
([23 December play record](../plans/rounds/r32-rolling-goron.md#played-results-23-december-2026)).
In older seed folders, leave and come back if you see the city introduction instead of the Goron.

**Expensive merchants** (`--expensive-merchants`) controls Medigoron, Granny and the Wasteland carpet seller together:

- **Follow Gifts and songs** (`follow_gifts`, default): each sells one shuffled item if `Gift` is on.
- **Normal sales only** (`vanilla`): none of the three sells a shuffled item, even with `Gift` on.
- **Shuffle first purchase** (`shuffle`): each sells one shuffled item, even with `Gift` off.

**Merchant prices** (`--merchant-prices`) defaults to **Usual prices** (`vanilla`). Pick **50 rupees each**
(`affordable`) for the shuffled purchases only, even if the shuffle happens to give a seller their usual item.
Declining or coming up short keeps that offer open. After buying it, normal sales return at normal prices;
saving and continuing does not give another shuffled reward. Neither option changes shop shelves or scrubs.

| Seller | Usual price | Afterwards |
|---|---:|---|
| Medigoron | 200 rupees | Sells a replacement Giant's Knife only after the Knife breaks. An intact Knife does not unlock another purchase; “come back if it breaks” is dialogue only. |
| Granny | 100 rupees | Refills an existing empty bottle with Blue Potion for 100 rupees. She does not give an extra bottle. |
| Wasteland carpet seller | 90 rupees | Sells his normal Bombchus for 90 rupees. |

When the first purchase is shuffled, **Rupees (5)** enters the pool instead of Granny's Blue Potion.
That doesn't mean Granny always sells five rupees. With normal sales only, she keeps her refill and
adds nothing to the pool. She still needs an empty bottle for either purchase.

If you shuffle the three without other NPC gifts, the carpet seller's **Bombchus (10)** can go in a chest
that requires a Bomb Bag. A chest reachable without the bag, even by another route, cannot hold the pack.
Other shuffle choices do not give this pack a chest slot.

On 23 December 2026, a community tester on Windows, Longshot 4.3.1 and game 1.1.1 played with
**Shuffle first purchase** and **50 rupees each**, with **Gifts and songs** off. Medigoron asked
for 50. The tester kept all 50 rupees after declining, then bought Ice Arrows for 50. Granny sold the Giant's Knife
for 50 without filling the empty bottle, then Blue Potion for 100 after a save and title-screen
reload. The carpet seller sold a Piece of Heart for 50, then ten Bombchus for 90 after the same
return. Medigoron's usual 200-rupee offer also returned. With **Normal sales only** and
**Gifts and songs** on, Granny's first purchase stayed Blue Potion for 100.
Ten Bombchus also arrived from a bag-gated chest; the tester used one and had nine left, but did
not report the item text. These merchant and chest visits were part of seven short checks on prepared,
edited saves, not a whole seed or proof of the routes to the sellers. A whole seed on 4.3.1 has not been played, and 4.2
has not been tried
([played results and limits](../plans/rounds/r32-expensive-merchants.md#played-results-23-december-2026)).

Medigoron needs **no wallet upgrade**: the starting wallet holds his 200-rupee price. His adult
room-access requirement remains. Approach the carpet seller from the Gerudo Fortress side.
Clawshot counts Hover Boots or the Longshot for the sand crossing.

A player confirmed the shuffled purchases, saved returns and normal repeat sales on Longshot 3.2.0
(2026-11-27), including Blue Potion refills without extra bottles and Medigoron's replacement
Knife after a normal break. All three purchases worked ([play record](../plans/rounds/r22-merchants.md)).
On Longshot 4.1.0 with game version 1.1.1, Medigoron took 200 rupees from a full wallet before the shuffled rupee
reward paid out, with no repeat. The carpet seller's equivalent full-stock purchase was not played.

The Skulltula House's 10- and 40-token reward swaps passed; the 20-token preview was observed,
not every later threshold.
With `Gift`, the 40-token reward contributes **Bombchus (20)** to the pool and gives its
assigned item, using the usual forty-token requirement and collected state. Without `Gift`,
it stays the usual twenty-Bombchu bundle. The changed reward passed in play on Longshot rc.7
on 2026-11-19; this does not certify every House reward or every possible replacement.
By default, the Weird Egg, Zelda's Letter and the adult trading items stay at their
native checks. Gift shuffle still changes Biggoron's final reward, which requires
the native Claim Check.

**Trade items anywhere (experimental)** (`shuffle_trade_items`, CLI
`--shuffle-trade-items`) offers `off` and `child`; the default is `off`.
**Only the child trade chain is available. The adult trade chain is not available
yet.** Child needs shuffled chests and gifts, and shuffles Cucco and Zelda's
Letter directly, without an Egg or hatching wait. Malon gives only her assigned reward.
Choose held trade items in the **RB quick-select strip** (By Type or Recently
Selected); the Items grid does not expand or borrow native equipment cells.
Recipients retain their actual-item, age and access requirements. English get
messages and captions are adjusted in USen/EUen only. Adult and both-family
requests are refused. On 16 December 2026 on Longshot 4.1.0, a player found the Cucco
in a chest, woke Talon and kept Zelda’s Letter. In another visit the guard first refused,
then opened the gate for 10 rupees after Link was caught. The player kept both items.
The gate was still open after continuing that time, but don’t count on it staying open. See the
[played scope and limits](../plans/rounds/r31-trade-cucco.md).

The Gerudo Membership Card stays at the captain under every preset and setting, never in the
shuffled pool. Rescue four carpenters normally, or one with [Fast Fortress](#gerudo-fortress-carpenters),
then receive it from her: the native hand-over advances the quest checked by the guards, desert gate,
Training Ground and horseback archery entry NPCs. The one-rescue Card and Save/Continue were played on
Longshot 3.2.0; that report does not qualify patrols, the bridge or Training Ground entry.
See the [native trace](../plans/rounds/r13-gerudo-card.md) and [played scope](#gerudo-fortress-carpenters).

Older Gift seeds could move the card without clearing the guards. Finishing their carpenter/captain
sequence still advances the quest even if its reward differs (same static trace). Existing seed
folders and saves are not retroactively repaired.

### First ammo containers

Newly generated seed mods add a missing small bag before the shared item grant: 10-stick capacity
for Deku Sticks, 20-nut capacity for Deku Nuts, a 30-seed Bullet Bag for the Slingshot and a
30-arrow Quiver for the Bow. The ranged bags use their native full-stock grant; sticks and nuts
keep the original bundle quantity. A bag already owned, including a larger tier, is not replaced
or refilled. A bag upgrade does not grant its weapon.

This covers shared chest/shopkeeper grants, direct NPC hand-overs, successful scrub purchases and
literal source gifts; refused or cancelled purchases grant nothing. Chest Deku Sticks and the Kokiri
counter-gift Slingshot passed pickup, use and Save and Quit → Continue (2026-11-12).
Scrub/Goron and other companion paths have native-data/test coverage, not individual played acceptance.
Older seed folders and saves are not retroactively changed. New-game empty nut-slot initialization remains 0/20.

### Songs and chest-only evidence

With `--shuffle Chest Gift`, `--songs song` (default) keeps songs on song checks;
`--songs anywhere` releases all twelve for chest placement, subject to other destination restrictions.
With Gift shuffle, songs show an ocarina with their own effect rather than a green rupee; ordinary songs
use Fairy and warp songs use Time. Without Gift, songs stay at their native sources.
Both chest ocarinas work and show their model in small and big chests. Gift shuffle, or any of its expanded
gift kinds in effective settings, always includes the ocarina get model, even without Chest shuffle or when
neither instrument lands at a display hand-over. This settings-based build rule is reported in the spoiler's
`patch.steps`; uncovered ocarina placements and unavailable model inputs are refused.
The progressive pool needs enough eligible checks and filler, not necessarily chests. Gold Skulltula
shuffle still requires shuffled chests.
Small and big chests were tested in play on Longshot v3.1.1
(2026-11-22, [chest ocarina record](../plans/chest-ocarina-model.md)). A second player
played small chests in both orders on Longshot 3.0.0 (2026-11-23): the Ocarina of Time stayed the equipped
one, also after Save and Continue, and Saria's farewell, Zelda's escape and the moat looked as before
([chest ocarina check](../plans/rounds/r21-pr40.md#played-results-kareem-longshot-300-2026-11-23-pass)).
The Ocarina of Time plays songs. Din's Fire, Adult's Wallet and the eight gift items
[listed above](#what-enters-the-shuffle) have chest evidence.
Other gift actors remain subject to the sourced chest allowlist and destination holds, not blanket
permission for every gift to go in a chest. Authoritative restrictions: `data/settings.toml`.

Clawshot changes how both instruments are displayed when Link receives them, keeping their
original models. On Longshot 3.2.0 (2026-11-25), a player received both ocarinas at the child
Market Shooting Gallery. Without the display change, the Ocarina of Time crashed the game there.
On Longshot 3.1.1 (2026-11-24), another player got both ocarinas
from the Kokiri shopkeeper and the Lost Woods scrub, in both orders. Not every handover was tried.
Only gifts with a verified way to give Link the instrument are eligible. Chests and direct
story gifts remain available under the same settings.
Shops never sell an ocarina or a song. See the [played scope and limits](../plans/rounds/r22-lifts.md).

On Longshot 3.2.0 (2026-12-01), the first player also received both instruments from Saria's lesson, the moat,
Skull Kid, the frogs and the adult Lost Woods scrub. The lesson and moat gave text-only grants, without
an item-get model or pose; Skull Kid, frogs and the scrub showed the full item-get. Both instruments
were usable, and Fairy after Time kept Time usable. Only the two Saria-lesson rows explicitly report
no repeat after reload. Adult Shooting Gallery, Windmill and skip-farewell hand-overs remain unplayed;
these checks do not qualify them ([hand-over audit](../plans/rounds/r25-audit.md)).

Ocarinas remain separate fixed items, **not progressive copies**. Newly generated seeds still give the
Fairy Ocarina when found, but keep the Ocarina of Time selected if it is already owned, at either age.
The child and adult checks passed on Longshot rc.7 on 2026-11-19: adult Sun's Song worked,
and Time stayed selected after Continue. In the unchanged adult check, Sun's Song also worked while
holding Fairy, with Time also owned. On Longshot 3.2.0 (2026-12-01/02), using a private edited adult save
with only Fairy preselected, a player got Sun's Song recognition in Hyrule Field, then the expected effects
from Epona's Song, Song of Storms at an unopened hole and Zelda's Lullaby at a Great Fairy.
Logic counts either instrument for lessons and every other adult song use, without an extra setting.
Automated checks reached the Prelude and Minuet destinations, not every warp escape. Song of Time blocks,
Saria's Song at Mido, Scarecrow summons, gossip-stone fairies and choosing a newly acquired Fairy from
an empty instrument slot remain unplayed. A controlled day/night change was not separately checked
([song evidence](../plans/rounds/r26-adult-fairy-ocarina.md#policy-nine-response-switches)).
A player opened the closed Door on Longshot 4.1.0 with only the Fairy Ocarina, all three stones
and the Song of Time after Zelda's escape and the moat lesson. On a separate visit, a player got
a green rupee at the moat, learned the Song of Time, opened the Door and pulled the Master Sword
without ever getting the Ocarina of Time. Shuffling dungeon rewards changes the Door: it checks
for the Ocarina of Time itself.
The separate [scene handoff](#scene-handoffs-experimental) handles zero stock of both instruments.
Existing seed folders and saves are not repaired.

### Finding equipment at either age

Age restrictions govern **use**, not ownership. There is no blanket matching-age placement rule.
Native shops still refuse child tunic purchases; unsupported shelf displays and the
boss-heart/floor palette remain restricted. Trade items stay in their usual places unless you
turn on **Child trade items**, which shuffles the Cucco and Zelda’s Letter.

In new seeds, a scrub adds the shield to your inventory, waits one frame and then resumes the
usual steps to finish the sale, even if Link can't equip a shield. This covers adult Link owning only the Deku Shield
(issue #33), an adult buying a Deku Shield and a child buying a Mirror Shield. The change doesn't
force Link to equip a shield or let him use one at the wrong age. Owning, selecting and equipping
a shield are separate. You can equip it yourself at the right age. A player confirmed the adult Mirror Shield
purchase on Longshot rc.7 on 2026-11-19. Other shield/age combinations are not all played;
old generated folders are not repaired.

Other chest/gift/pickup paths do not use that scrub-only equipment wait. They retain their existing
native grants and admission rules, not a claim that every item/age pair has been played.
The [equipment audit](../plans/rounds/r18-equipment.md) separates played results, native-data evidence
and unverified boundaries. Wrong-age item-bar precautions remain [below](#hints-models-and-age-warnings).

An attempted late lesson bypass was withdrawn. A comparison on 2026-11-20
established that adult Link **can** play the native Minuet lesson with the Fairy Ocarina and
receive its shuffled reward, consistent with the earlier adult Sun's Song check.
Lesson logic therefore accepts either ocarina at either age; the no-instrument physical guard
uses the early caller handoff described below ([scene checks](../plans/rounds/r19-scenes.md)).

## Shops and scrub prices

| Option | Behavior |
|---|---|
| `--shop-prices vanilla` | Default: original slot prices. |
| `--shop-prices affordable` | Exactly 10 rupees for each selected shuffled shelf. |
| `--cheap-deku-shield` | Provisionally on: an actual Deku Shield in Kokiri shop costs 10 even without Shop shuffle. |
| `--no-cheap-deku-shield` | Disables that independent discount. |
| `--shop-slots 0..8` | Default 8: first N native shelf indices in each ordinary shop; remaining stock unchanged. |
| `--scrub-prices vanilla` | Default: keep native prices for one-time sales and the summoned scrub. |
| `--scrub-prices fixed --scrub-price 10` | With **One-time scrub sales** on, pay the chosen fee (0–1000 rupees) for each of the four one-time sales and every offer from the scrub summoned by a Scrub Business Seed. |
| `--fairy-prices vanilla` | Default: retain the six Great Fairy fees, 25/50/100/200/300/500 rupees. |
| `--fairy-prices fixed --fairy-price 10` | One fee, 0–1000 rupees, at **all six fountains**, even without Gift shuffle. Unlike scrubs, unshuffled fairy gifts change too. |

Exact prices replace conditional discounts. Affordable prices affect selected shelves only; the
independent cheap shield rule still applies with zero shuffled shelves. Logic uses the patched wallet
requirement and the native 200/500/1000 wallet capacities, retaining release, refill and adult-only
gates. These fields replay through CS1. The 10-rupee Kokiri shield/nuts purchase and restock were
observed. That purchase did not test partial shelves or fixed scrub fees.
The discount doesn't force the Kokiri Shop to stock a shield.

With **One-time scrub sales** off, even a saved fixed fee has no effect. The summoned scrub keeps its
usual stock and purchase requirements. Its offers are not guaranteed supplies in logic or the tracker.
Other repeat vendors keep native prices, including the price of buying a Scrub Business Seed.
On an adjusted save on Longshot 4.1.0 with **Fixed fee** set to 10, a player saw every offer
priced at 10. Declining returned the seed without taking any rupees. Summoning again showed
the same offers. Buying a Red Potion filled the bottle, spent the seed and cost 10 rupees.
This check did not cover every stock choice or fee.
[Summoned prices and play limits](../plans/rounds/r30-scrub-seed-prices.md).

Great Fairy prices replay through CS1 and use the same 200/500/1000 wallet capacities.
Fixed fees retain Lullaby, Din's Fire and entrance requirements; logic assumes rupees can be replenished,
not a cumulative spending budget. A fee of 0 keeps the native offering choice and displays 0.
The number is shared by the localized offer, shortfall message, wallet check and actual payment.
At Courage (Ganon's Castle), a player tried a fixed fee of 10 on Longshot 4.0.0 on 8 December:
10 was asked and taken, a heart was awarded without a card or defense outline, and control returned.
Other fees (including the fee-0 prompt), wallet upgrades and the other five fountains remain
unplayed. Random fees are not implemented.

**Potion shops:** A 0.2.6 report of a Kakariko Potion Shop shelf that would not sell a shuffled Deku
Shield, with no prompt, has not been reproduced. On Longshot 3.2.0 (2026-11-25), with no potion-shop change,
that shelf sold the Deku Shield to an adult who had never owned one and had the Mirror Shield equipped, also with
the original player's 0.2.6 seed and no bottle ever owned; another test sold the shield and both tunics. A proposed
message fix for non-bottle potion-shop sales is not included. Buying Deku Nuts into a part-full bag at the Market
Potion Shop, and the refusal once the bag was full, were played only with that unshipped fix
([shop checks](../plans/rounds/r22-shops.md)).

**Scrub offer wording:** newly generated shuffled one-time sales name their actual
reward and effective price (English in all16 languages). HF and DMC have separate
offers even though their native pitch shares one message. On Longshot 3.0.0 (tested
2026-11-21) all four supported offers named their real item: the Lost Woods bridge scrub, the two-scrub
grotto's front scrub, the Hyrule Field password scrub and the Death Mountain Crater ledge scrub
([hints play record](../plans/rounds/r20-hints.md)). Not every reward or price has been played.
Repeat vendors are not shuffled; their native weapon/magic/bottle gates can hide every offer.
The no-offers guard for [#26](https://github.com/hiKareeem/Clawshot/issues/26) ends that
conversation before opening an empty shop menu. It applies even without Scrub shuffle.
Before the fix, a player got stuck on the second conversation on Longshot rc.3. On 2026-11-14
the player tried again with the fix: repeated conversations with no offers, Song of Storms for 10 rupees,
a normal seed refill and Save/Continue worked. Declining and then leaving, and a refusal at full
capacity, weren't tried.
Existing seed folders are not changed.

## Forest and fast start

`--forest closed` is the vanilla-like default: Mido guards the Deku Tree and the bridge exit stays
closed until Gohma. `closed_deku` opens just the bridge; `open` also bypasses Mido. The bridge-only
option has in-game evidence with Mido still blocking (R6-CLOSEDDEKU). Mido skip and fast start also
have recorded in-game results. Legacy `--skip mido` aliases `--forest open`; conflicting explicit
forest choices are refused. Forest flags compose with gift save flags.

With Mido kept, his post-Zelda schedule waits until his saved wall blocker has actually cleared.
This preserves the native sword-and-shield conversation after an early castle visit instead of moving
him beyond a still-closed wall ([#35](https://github.com/hiKareeem/Clawshot/issues/35)).
Only that completed-castle schedule is guarded; open/Mido-skipped mode is unchanged.
The repair passed in play on Longshot rc.7 on 2026-11-19: sword-only Link was refused, adding the shield
opened the passage and tree mouth, and both stayed open after reloading. Do not regenerate a played seed
or reset story quests to repair it.

The opening-movie skip is on by default. It removes the movie entirely, not just its skip-button
restriction; Navi waking Link and normal new-game initialization still run. Movie removal
**passed the new-game check on 2026-11-12**. `--skip intro saria deku_tree kaepora`
chooses skips separately from shuffles and forest access. Skipped shortens a scene; Plays keeps it. `--skip` alone skips none.

**Story-dialogue skipping is not available yet.** It is withdrawn for 0.2.3: the option is hidden
and requests to enable it are refused.

The Kaepora skip also marks the skipped first-field panorama complete, ending its native
music-suppression window. The previous preset could leave Hyrule Field silent during the day.
This changes **new games only**, not existing saves. A player confirmed the repaired field
music and the story/escape checks on Longshot on 2026-11-13
([section 46](../plans/03-game-data.md#46-round-14-child-story-and-field-music)).
The skip now also preserves `IsVisitLocation.HyruleField`, normally supplied by the panorama's
location UI and required for the Field map. Like the Saria skip's Kokiri Forest visit flag, this
also reveals the area's pause map before the first visit. This new-game minimap/full-map correction
still awaits in-game verification; existing saved visit state is not migrated.

**Skip Kaepora's introductions** is experimental and off in both Defaults and Recommended.
It skips the later introductions, including the camera moves and fly-aways, but keeps flight offers
and travel. The following 3.0.0 observations describe the earlier, shorter conversations.
On Longshot 3.0.0 stable (2026-11-19/20), a player tried the castle arrival: no speech, a short
stop/fly-away, with banner/map/Malon preserved. The Field owls near Kakariko and the Lake approach
also passed: no speech, a short look-and-fly-away. The summit and Lake travel owls kept a short offer and working flights.
With **Skip Kaepora's introductions** on, a player confirmed on Longshot 4.1.0 with game version 1.1.1 that
**Princess of Hyrule Castle** had readable quest text after Gohma's blue warp and the Deku Tree farewell.
This does not repair existing affected saves.
On Longshot 4.1.0, a player entered the Lost Woods from Goron City and saw no owl on either
pass through the tunnel. That trip did not check the Kokiri Forest approach or Zora's River.
The skip doesn't remove route or item requirements. Not every owl encounter has been tried.

Every new seed refuses Dampé's race without an owned Hookshot or Longshot: he explains the requirement
before race setup, then fades out and returns Link to the surface. With either tool, the first race and its
chest remain available until that chest is opened; an unopened retry and old second-race saves are supported.
The first race has no one-minute prize condition. After collection, the native second race/timed prize resumes.
A player confirmed refusal, retry, both prizes and old-save recovery on Longshot 3.2.0 (2026-11-24); the first chest
now accepts progression under the usual item restrictions. This replaces 0.2.7's non-progression workaround.
New generation does not rewrite old seed outputs, which may retain the item-based second-race-only bug.

Every new seed enables the D-pad HUD shortcuts from the start, independently of fast-start
choices (including `--skip` with no selections): **Navi, Ocarina, Boots and Masks**.
This sets the saved `ActionGuide_IsEnd.Navi` initial value; it does not grant an item or
complete a story quest. Intro/Saria/Deku-talk skips alone do not set it. A player checked
the HUD after the first Boomerang pickup, before entering the Deku Tree, and after
Save → title → Continue on 2026-11-12. Boomerang and ordinary items use the right-bumper
item menu, not these D-pad shortcuts. Existing saves are not migrated.

Skipping the Deku Tree's talk does **not** bypass kept Mido: equip the Kokiri Sword and
a shield, then talk to him. His early quest state, idle schedule, Talk initialization and
blocker clear remain native; only that clear applies the skipped tree-talk state. Bypassed
Mido instead keeps the initial completed-meeting preset. Saria's skip preserves the forest
visit flag normally set by her area banner; the forest pause map opens in the same played check.
That opening skip gives no item and does not open a route out of the forest.
The first Mido repair **hung in game and was replaced**. A player confirmed the native-clear
replacement: normal middle position, sword-only refusal, clear after adding a shield, and
no Deku Tree talk with its mouth open. Reload also passed: after Continue, Mido's dialogue
finished normally and the Deku Tree's mouth was open. Shuffled own-dungeon map/compass
credit is a separate bug, not a failure of this map-access correction.

## Scene handoffs (experimental)

`--skip-deku-tree-story` (app: **Shorten the Great Deku Tree's story after Gohma (experimental)**)
is off by default.
On the first blue warp, it skips the Tree's opening speech, the two story scenes and the dialogue
before the reward. It also cuts the later path conversation with Mido, Saria and Navi.
The animation, actual dungeon reward, menu and Tree's farewell remain.
Collect the separate boss heart pickup in Gohma's room; the warp won't give it to you.
This does not skip the first meeting with the Tree or Saria's bridge farewell.
`--no-skip-deku-tree-story` restores the full story. On Longshot 4.1.0 with Skip cinematics
off, a player received the Emerald normally and a different dungeon reward when shuffled.
You may see brief cuts between Link and the Tree before the reward. The final scene was
skippable. Saria's farewell still played on the way to Hyrule Field. Taking the warp again
with shuffled rewards repeated neither the story nor the rewards. The two dungeon rewards were
checked in separate games. The path-conversation cut was played on Longshot 4.1.0 with Skip
cinematics off, once on a closed-forest save and once with the forest set to open on a save where
Link had already visited Zelda: a short fade replaced the conversation, Mido's later talk worked, and nothing
repeated after Save and Continue. On the closed-forest save the bridge farewell then played. The
second was not a fresh open-forest playthrough. The cut does not change
Mido's schedules. The first Hyrule Field owl meeting after this cut has not been played.
These visits don't establish what happens with Skip cinematics on.
With this option off, the path conversation is unchanged. Before the cut, with the option on, Mido
once spoke from off screen on a save where Link had already visited Zelda but the forest was still
closed. The cause is unknown.
[Earlier story shortening](../plans/rounds/r30-story-skips.md);
[path-cut scope and play rows](../plans/rounds/r30-mido-path-cut.md).

`--skip-saria-farewell` (app: **Skip Saria's bridge farewell (experimental)**) is off by default.
It skips both the bridge farewell movie and its animated gift, then gives that location's
actual reward through the normal get window. It preserves the source's completion flags
and native travel/lighting continuation. `--no-skip-saria-farewell` restores the native sequence.
This is separate from fast start's Saria **opening** scene and from skippable dialogue.
On Longshot 3.0.0 the item text matched the reward, and Link entered Hyrule Field directly without
the farewell movie.

`--skip-zelda-courtyard` (app: **Skip Zelda and Impa sequence (experimental)**) is off by default.
During development, a player received Zelda's Letter with either Zelda's Lullaby or a shuffled
song on Longshot 4.0.0 (Skip cinematics on) and 4.1.0 (off). On 4.0.0 the rewards did not repeat after
Save/Continue. On 4.1.0 the player played the shuffled song in Hyrule Field, declined the warp and kept
both rewards after reloading. Music and the day/night cycle worked after visiting the Market.
At the normal courtyard arrival,
it replaces the Zelda scenes and Impa lesson/send-off with the two checks' actual rewards
and the native transfer to Hyrule Field. Egg, Talon and courtyard guards remain; nothing
is granted at New Game. Story progression, time-flow prerequisites and Door of Time modes
retain their existing requirements. `--no-skip-zelda-courtyard` keeps the native sequence.
This does not enable the withdrawn story-dialogue Skip button or the unsupported
`skip_child_zelda` logic override.
With **Child trade items** on, the app disables this switch and keeps the full sequence.
If a settings string or saved preset requests both, the app keeps both choices and explains
why the skip won’t apply. Turn off **Child trade items** to use the skip again.

An always-on softlock guard replaces song lessons with a normal item get only when **both**
Fairy Ocarina and Ocarina of Time have zero pouch stock. Either instrument keeps the entire
native lesson at either age, regardless of the selected instrument or historical `IsGet` flags.
Shuffled lessons give the placed reward, not an additional vanilla song; native quest,
scene-history and once-only effects remain. The moat's item and Time-song reward are distinct
and both survive its replacement.

On the morning of **2026-11-20**, on **Longshot 3.0.0 stable**, adult Link played the Minuet
lesson with just the Fairy Ocarina and got the Boomerang in the earlier main build. The first
version of the change skipped that lesson even with the Fairy Ocarina. Both Minuet and Impa
gave the Boomerang without a lesson. Impa kept her usual Hyrule Field dialogue.
With `skip_saria_farewell` on, Saria gave
the correct item text and Link went straight to Hyrule Field without the farewell movie. Saria's
brief appearance is cosmetic ([what the player saw](../plans/rounds/r19-scenes.md#played-results-and-stock-only-correction--2026-11-20)).

The player tried the corrected version from 14:10 to 14:16 that day, also on Longshot 3.0.0 stable.
With only the Fairy Ocarina, adult Link played the usual Minuet lesson and got the Boomerang.
With neither ocarina, he got the Boomerang immediately. Both times the text was
correct and the save recorded the reward and the completed visit. Link didn't also learn Minuet,
and neither instrument changed. The player didn't report reloading or returning. With the Fairy
Ocarina, the lesson and saved reward indicated that the change worked. Two expected lines were
missing from the log, so it didn't confirm that directly. The reason is unknown.
[Minuet play record](../plans/rounds/r19-scenes.md#minuet-v2-played-pass-and-accepted-logger-gap)

Logic still requires **an ocarina** for lessons. **Short first Master Sword pull (experimental)**
skips the long Rauru scene,
not his reward. The lesson safeguard itself changes no other story or Great Fairy scenes and
does not remove any other lesson requirements.

`--skip-first-master-sword-pull` (app: **Short first Master Sword pull (experimental)**)
is provisional, off by default and separate from Fast start. It replaces the first pull, Chamber of Sages and
first adult Sheik scenes with short handoffs, retaining the native age change, travel,
healing and story progress. Rauru gives the reward assigned to his slot, not an extra
Light Medallion. The pedestal and Rauru rewards remain separate; the skip does not
move either grant, finish the Forest Temple or add another reward. Prelude is a separate, later meeting and
is not granted early. Later pedestal travel is unchanged.
`--no-skip-first-master-sword-pull` restores the long first sequence.
During development on Longshot 4.0.0 with Skip cinematics on, a player saw Rauru's reward and
regained control as an adult both with the sword and without it when shuffled. The player also learned
Prelude later.
On Longshot 4.1.0 with Skip cinematics off, the shortened pull gave the usual sword but not
Prelude, even after reloading. On a separate visit after Forest Temple, the lesson played and
Prelude worked. With the sword shuffled and the pedestal notice shown, the player returned to child
and pulled again without the sword. Neither reward nor its message repeated. Link may face away
during the messages. The option stays off in both presets.
[First pull](../plans/rounds/r30-first-pull.md) · [Return trip](../plans/rounds/r30-pedestal-window.md)

## Items shown in events

`--event-item-models` (setting `event_item_models`, app: **Show shuffled items in events**) is **on** by default; `--no-event-item-models` turns
it off. It changes only the models scenes show: the item each check gives and the texts below are the same either
way. Gift and reward scenes that show the vanilla item show the item the seed gives there instead: Saria presents
it at the forest bridge and hands it over, Zelda throws it into the moat and Link holds it when he takes it from the
water, the scrub at the Lost Woods target, Biggoron and the Light Arrows scene hold it, and with dungeon reward shuffle
the boss and sage scenes show the reward placed there, as does the stone Ruto finds in Jabu-Jabu's Belly. A song shows
its ocarina with the song's own effect (Sun's Song's effect does not follow a moving item: see the known issues);
Nothing and another player's item show Zelda's Letter, as Link's get pose does. The item takes the scene's native pose
and place, so a big item can clip or sit oddly: that is intended. Link's hold at the moat is the exception: he holds
the item by the centre of its model. It spins only where the scene spins its item (the Light Arrows scene), never
idles, and it cannot be picked up: the grant is unchanged. The moat's water
object stays the pickup and only changes its look. The scenes for Darunia’s Bracelet and the Claim Check,
the scene for Zelda’s Letter with child trade off, and played instruments (Saria's own ocarina,
Sheik's harp, Link's ocarina in song lessons) keep their models. Whatever the setting, Saria's bridge
farewell shows a single ocarina; the unmodified game draws a second
one there before Gohma.

For upgrades, hints and marked dialogue use the English family name (such as “Progressive Hookshot”) in all 16 languages; the get window names the exact upgrade in your language.

Whatever the setting, these texts name the given item when a check is shuffled and gives another item: the get window
and the Zelda's Notes target of Saria's farewell and the moat, the Deku Tree's farewell and the Key Items screen after
it, Ruto's line in Jabu-Jabu's Belly, and the marked NPC lines that name the item as the gift or prize, such as the
shooting galleries', bowling's and Anju's. Song lessons change only marked lines naming the song taught, among them the
closing lines of Requiem's and Nocturne's lessons. When a Great Fairy gives a different shuffled
reward, her separate explanation of the original gift is omitted; Hyrule Castle's forced Spin Attack
card is omitted too. Her grant, other animation, recovery and farewell remain. Sister advice keeps
its words. The Bowling offers and the [House of Skulltula previews](#hints-models-and-age-warnings)
have their own wording. Other lines that only describe, remind you of or offer an item again keep
their words. Elsewhere, only the marked words naming the vanilla item are replaced in each language,
with no grammar fix or re-wrapping; a language whose line does not name the item (it uses a pronoun,
or names it only in another box) keeps that line.

Not renamed on purpose: Medigoron, Granny and the Wasteland carpet seller do not name the shuffled item in their
first offer. Only the price they quote for it can change. When Talon's Cucco prize moves, his lines
about the first prize become neutral English in every language and name no prize; his repeat prize and milk sale keep
their lines and still give milk.

Known issues:
- Sun's Song's effect does not follow a moving item: at Saria's farewell and during Zelda's throw into the moat it
  shows in the wrong place or not at all.
- In the moat scene Link holds the given item and, beside it, his own equipped ocarina: his animation shows it.
- Lines that describe an item without naming it keep their text (Darunia's line about what the bracelet lifts; his gift is never
  shuffled today).
- Ruto's line in Jabu-Jabu's Belly keeps its own words in Chinese, Japanese and Korean, which name the stone
  differently from the quest log.
- The Zelda's Notes targets are changed but cannot be checked: Longshot does not connect to the Nintendo Switch App.
  Ruto's Notes screenshot in Jabu-Jabu's Belly keeps its own target.

Played on Longshot 3.2.0 (2026-11-25/26): Saria's farewell (Biggoron Sword, Piece of Heart), the Deku Tree's
farewell and Key Items screen (Light Medallion), the Lost Woods target (Rupees (20)), Anju's prize lines and gift
(Hylian Shield), Ruto's stone and line in Jabu-Jabu's Belly and Ruto's thanks after Barinade (Spirit Medallion), and
the moat (Piece of Heart: Zelda's throw, the moat object's glow and pickup, Link's hold, the get text), Rauru (Kokiri
Emerald), Impa's and Nabooru's awakenings (Zora's Sapphire, Shadow Medallion) and the Light Arrows scene (Bolero of
Fire: the ocarina spins with Bolero's effect); unchanged with their vanilla item: Darunia, Zelda's Letter, King Dodongo
and Phantom Ganon's rewards. The final run (2026-11-28, setting on and off) passed 29 of 30 checks, and the
reruns passed the earlier Great Fairy item-name edits, not the later explanation removal. Not played:
Biggoron, the Eyedrops trade, Volvagia's and Morpha's rewards
with another item; they are checked against the written files only ([record](../plans/event-items.md)).
Before the change was merged, a second player repeated Saria's farewell, Zelda's moat throw and
Gohma's heart on Longshot 3.2.0.

## Dungeon rewards and Ganon's Castle bridge

`--dungeon-rewards` (app: **Dungeon reward shuffle (experimental)**) is off by default.
It shuffles the three Spiritual Stones and six medallions only among their nine reward
slots, including Rauru's Light Medallion on the first sword pull. Rewards cannot go
to chests, gifts, shops or Skulltulas, and other items cannot occupy reward slots.
The first pull keeps the usual story scenes unless **Short first Master Sword pull (experimental)**
is on. Either way it grants the sword unless the separate Master Sword shuffle option is on.
Placement obeys reachability: in a normal closed-Door seed the three Stones must
come from Gohma, King Dodongo and Barinade, in a seeded order, before adult rewards.

With reward shuffle on, the **closed Door checks the three owned Spiritual Stones**,
not child dungeon completions. The Door also checks for the Ocarina of Time, the learned Song of Time
and Impa's send-off. Open and song-only keep their existing clock/send-off
gates. An early opening cannot strand the later native escape or moat rewards.
Boss deaths, blue warps, sage scenes, world restoration, carpenters/card and reverse
time travel remain completion-driven. Prelude follows Forest completion; Light Arrows
follow the Shadow and Spirit awakening scenes, not their medallions. Logic matches
these separate ownership and completion predicates.
Lesson logic requires either ocarina at either age without another switch. The zero-stock guard
is described above. The moat item precedes its Time-song lesson, so that item check needs no instrument.
With **Show shuffled items in events** off, the native animated emblem in each sage/stone scene remains its source
symbol; with it on (the default) the scene shows the shuffled reward. The acquisition window, owned reward and Zelda
Notes target follow the shuffled item either way.

`--bridge vanilla` is the default native story route. The experimental count modes
`--bridge stones --bridge-count N`, `--bridge medallions --bridge-count N`, and
`--bridge rewards --bridge-count N` count unique owned rewards, respectively 0–3,
0–6 (including Light), and 0–9. Vanilla requires count zero. Invalid combinations
are refused. These settings open **only the bridge**: they give no Light Arrows,
complete no sages and skip none of the six native Light Arrow trial cores.
With Gift shuffle, the native Light Arrow story still runs even if its gift moved.

`--bridge tokens --bridge-count N` (0–100) is experimental. On Longshot 3.0.0 (2026-11-21), a
16-token bridge on a 15-token adult save stayed closed at 15; the 16th token came from a shuffled chest, the
rainbow bridge scene played at 16 and the bridge persisted after Save/Continue
([trials play record](../plans/rounds/r20-trials.md)). Other counts are not individually played.
It compares the native Gold Skulltula token counter, including tokens found in shuffled
chests; defeating a Skulltula that gives a different item does not add a token. Tokens
are not spent. The bridge scene and permanent latch remain native. This setting does
not skip trials, grant Light Arrows or change the Skulltula House thresholds.

The Longshot rc.7 checks on 2026-11-19 confirmed the shuffled first-pull reward, a medallion-count
bridge staying closed below its count and opening at the count, and the closed Door opening with all
three Stones owned while Dodongo and Jabu were unfinished. The Door stayed open; no escape or moat
scene played. On Longshot 3.0.0 stable (2026-11-19/20), with only Emerald and Ruby owned, the Door
stayed closed and no opening scene played; the saved state confirmed both Stones and the closed Door.
Other shuffled boss rewards, stones/combined bridge counts, late story order and a full playthrough
are not certified by those checks. Both options remain experimental.
Detailed evidence: [dungeon rewards and bridge](../plans/rounds/r18-rewards.md).

The Temple of Time Light Arrows scene is an ordinary `Gift` check, already included
when Gift shuffle is selected. It may give another eligible gift item; without Gift
shuffle it still gives Light Arrows. In every mode its trigger remains the completed
Shadow and Spirit awakening scenes, not owned medallions. The vanilla bridge follows
that Temple story even when its reward is not Light Arrows; the six trials and finale
still require usable Light Arrows. Ganon's boss key is never awarded by this scene:
it follows the ordinary boss-key placement rules below. In new seeds, the first Forest Temple exit and first
Prelude of Light lesson no longer roll back a later sages' quest step. The Light Arrows scene and its reward
are unchanged. The two late orders were checked against the game files, not played in that order. Existing
affected saves are not repaired ([Light Arrows scene research](../plans/rounds/r19-lacs.md),
[story-order fix](../plans/rounds/r30-lacs-guard.md)).

## Ganon's trials remaining

`--trials-count N` (app: **Ganon's trials remaining (experimental)**) accepts 0–6.
**Six is the native default** and leaves trial state/text unchanged. Zero clears all;
one to five leaves a deterministic, seed-selected subset. Selection uses a separate
random stream, so fill retries cannot change it. The spoiler's `ganon_trials.remaining`,
play note and first tower-barrier-view dialogue name the trials that remain.

This is **new games only**. It initializes only existing native
trial completion flags and the matching remaining counter. Zero also initializes the
native all-barrier-clear flag and the barrier-clear scene history that enables the tower lift;
it does not add a quest step.
Partial counts retain the real last-core scene. Remaining trials still need their usual
route and Light Arrows. The tower boss key and finale are unchanged.
Zero trials passed on Longshot 3.0.0 (2026-11-21): the barrier was gone and, after the lift fix,
the tower lift was down, rode up, returned and persisted after Save/Continue. That check was played on an
adjusted save, not a fresh new game.
Count one passed end to end on Longshot 3.0.0 (2026-11-23) in two parts. A new game showed one beam and
the line naming the remaining trial. Then the player's castle save, adjusted to one remaining trial, finished that
trial: the barrier-breaking scene played, the barrier went down, four pots appeared inside the barrier by the
elevator and the lift carried Link up. Count two passed for its first trial: that beam went down while the other
beam and the tower barrier stayed. Counts 3–5 are **built, not played**.
Evidence: [trials play record](../plans/rounds/r20-trials.md), [count 1 and 2 checks](../plans/rounds/r21-checks.md#played).

## Gerudo Fortress carpenters

| Option | Effect |
|---|---|
| `--gerudo-fortress normal` | Default and native: rescue all four jailed carpenters, each behind its guard's jail key; the Gerudo Membership Card scene follows the last rescue. Existing settings strings keep their bytes. |
| `--gerudo-fortress fast` | Experimental. Only the carpenter in the yard-level cell is rescued in play: the first door on the left after dropping from the prison window (OoT Randomizer's one-torch, bottom-left jail; native guard 04, check **Gerudo Fortress Jail Key 04**). The other three cells are **empty and stay locked**, with no carpenter, guard or key. Their three jail-key checks and keys are not in the seed, including pool, hints and tracker, so [Fortress jail keys](#what-enters-the-shuffle) (`--shuffle-hideout-keys`) moves one source and one key. The card, captain step, patrols and Valley bridge still come from the native captain scene after that one rescue; the card is never a starting item. |

A New Game converts on its first Fortress arrival. An existing save converts on its next arrival only while no
carpenter has been rescued; a save with one to four rescues done stays a normal four-rescue save.

**Played on Longshot 3.2.0, 2026-11-30:** one rescue (guard fight, key drop, cell and talk)
gave the Gerudo Membership Card at once. The other three cells were empty and stayed locked.
**Save → Continue: everything stayed as is and nothing repeated.** This report does not establish shuffled-key mode,
other arrival paths or the patrol/bridge continuations.

App: **Gerudo Fortress carpenters**, under World. The translated logic already models both modes: fast needs
one jail key and that one rescue. `prepare()` sets the world's `gerudo_fortress` logic value from this
setting. A raw `--logic gerudo_fortress=fast` stays refused, so only the top-level setting selects fast. A raw
`normal` that contradicts `--gerudo-fortress fast` is refused by app validation and generation; like other
conflicts, `--print-settings` only encodes it.
`open` is not offered. Played scope and the provisional locked-cell decision are recorded in the
[Fortress evidence](../plans/rounds/r25-qol.md).

## Fishing prizes from any fish

`--fishing-prize-any-size` (app: **Fishing prizes from any fish**, under World) lets a kept fish of any size,
caught with the normal lure, earn that age's first fishing prize when you finish fishing. This applies to the
native prize or the seed's shuffled reward. You still rent the rod, catch a fish and keep it; talking without a
kept fish gives nothing. Sinking-lure catches remain disqualified.

**On in Recommended; off in Defaults.** `--no-fishing-prize-any-size` overrides a settings string.
Presets derived from Defaults, including the maintainers' Broad and QoL recipes, remain off unless they select
this option. Earlier saved presets and settings strings do not silently turn it on.

Records, the record board, the separate loach route and later rupee prizes keep their usual rules. English
first-prize instructions and five rental/explanation lines change (US and European English); other languages keep
their original size wording. The normal-lure loach's native size lines still describe its large catch. The seed's
fishing rules already require reaching the pond at the right age, not a fish size, so this setting changes no logic, pool,
placements or tracker collection flags. Automatic fishing collection readings remain unconfirmed.

On Longshot 4.1.0, a child 28 cm catch gave the Piece of Heart; the adult got the Golden Scale and then a blue
rupee on the repeat. Each save showed the first prize earned for that age. The record sizes stayed the same.
The child repeat was not played, and reloading was not confirmed. The new introductory wording has not been played
([evidence and limits](../plans/rounds/r32-fishing-any-size.md#played-21-december)).
Older settings strings leave this option off. With it off, the fishing size rules and instructions stay as usual.

## Big Poe count (experimental)

`--big-poe-count N` (app: **Big Poe count (experimental)**, under World) accepts 1–9. **Five is the native
count** and the default; at five this option leaves the native sale threshold unchanged.
The adult Poe Collector gives his bottle reward on the Nth sale. The location keeps its N64 name,
**Market 10 Big Poes**, and holds the shuffled item there when gifts are shuffled. Every sale keeps its native
effects: the sold bottle is emptied and he pays the usual rupees and adds his usual 100 points. His lines that
name the reward's point total follow the count. There is no free reward; the reward still comes from his native gift.
His separate 1000-point reward (the tenth sale) stays native.

Zero is refused because it would need a separate free-reward design. Ten is refused because it would collide
with that 1000-point reward. Booleans, fractions and text are refused as well, in settings strings, on the command
line and in the app. Logic: the remake's collector rule reads `big_poe_count`, which `prepare()` sets from this
setting; adult Link and Big Poe hunting stay required. A raw `--logic big_poe_count=N` override never selects
the count: only the native value 5 passes the logic policy, and app validation and generation refuse even that
unless it agrees with `--big-poe-count`.
**Experimental. Played on Longshot 3.2.0, 2026-11-30, at count 1:** one hunted/bottled Big Poe
sale gave the bottle reward at 100 points; decline worked, the sale paid the native 30 rupees, and
repeat talk gave no additional reward. Its 1000-point golden-reward line remains accurate.
**Save → Continue: everything stayed as is and nothing repeated.** Other counts have no new play claim.
Evidence: [Big Poe evidence](../plans/rounds/r25-qol.md).

**Fixed in 0.3.4:** in 0.3.2 and 0.3.3, with **Gifts and songs** on and **Big Poe count (experimental)**
set to 1–4 or 6–9, writing stopped if the collector's **Market 10 Big Poes** check was set to give
something other than Bottle. **Write and verify the mod** stopped with “the line is not the one marked”.
No seed was written, so this could not produce a broken seed. Found by the project lead.
The fix needs no new settings: tested on the game files in every language, not yet played.
On 0.3.3, set **Big Poe count (experimental)** to 5 to avoid this failure
([fix record](../plans/rounds/r27-big-poe-lines.md)).


## Master Sword shuffle

`--shuffle-master-sword` (app: **Master Sword shuffle (experimental)**, under Items) is experimental
and off by default, including both presets; `--no-shuffle-master-sword` overrides a settings string.
Off, the first pull grants and equips the Master Sword natively, and existing settings strings and
spoiler settings keep their bytes.

On, the Temple of Time pedestal's first pull becomes its own check, **Temple of Time Pedestal**
(`Master Sword Pedestal` in the spoiler's placement keys). It gives one ordinary shuffled item
instead of the sword; progressive copies cannot go there. The item goes straight into your pouch
before the age change. Rauru's reward message then names the pedestal item separately. This adds
no extra item or separate window. A vanilla Master Sword at the pedestal adds no line. On Longshot
4.1.0, the player saw both rewards named in English with the short first pull enabled and Skip
cinematics off. Returning to child and back gave no repeat. Quitting between the pull and the
message was not checked. Master Sword shuffle alone does not change Rauru's reward, shorten the scenes or change
when the Door of Time counts as complete.
The pedestal notice with Skip cinematics on is unconfirmed.
Unless you start with it, the **Master Sword** (`Weapon_Sword_Master`) goes only to shuffled chests. The pedestal still moves
Link between ages in both directions, and changing age neither gives nor removes the sword: adult
Link has no Master Sword until he finds it. Logic models that adult without a blade; an owned
Biggoron Sword still counts where a sword is needed, and the final battle requires the owned Master
Sword. The breakable Giant's Knife is preserved as equipment, but logic does not rely on its
unmodelled durability to reach another check.
The chest shows a separate item-get presentation of the Master Sword, rather than its equipped
weapon actor. Finding it as a child does not make it usable before adulthood. On Longshot 4.1.0,
the player saw the sword just above child Link's raised hands and the correct message. This did not
establish saved ownership, child or adult use, or reloading. The pedestal and equipped sword
look the same as before.

It requires two existing settings ([Master Sword play record](../plans/rounds/r19-sword.md)):

- **Chests**. Without `Chest` the settings are refused everywhere: a settings string, the
  command line, `--print-settings` and the app.
- **Free time travel** (`--logic free_time_travel=true`, or the app's **Free time travel**
  switch). Natively an adult returns to child only after the Forest Temple, which an
  adult without a sword may be unable to clear; free travel keeps that return open instead of a new
  fill guarantee. App validation and seed generation refuse Master Sword shuffle unless the effective
  logic has `free_time_travel=true`. `--print-settings` only encodes the string and does not check
  this requirement, so a printed string can still be refused when you generate.

**Played pass, Longshot 3.0.0 stable, 2026-11-20 at 16:21.**
A player completed the first pull without Master Sword,
returned to child, then passed the second unowned pull that had frozen in an earlier test build. Zora's River chest granted
and immediately equipped a usable Master Sword; the owned child/adult round trip also passed.
The player tried two pulls without owning the sword, not three. With the sword in its usual place,
the player also received it at the pedestal, returned to child and became an adult again with the sword.
These visits didn't cover a full playthrough or a refusal at the finale.
That played build credited the pedestal silently; the deferred source-naming text above is new
and not covered by that pass. No item window is inserted into the white-faded handoff. Design,
deviation and evidence: [Master Sword play record](../plans/rounds/r19-sword.md) and
[Master Sword design](../plans/rounds/r18-master-sword-design.md).

## Market at night and Prelude

Child Link can walk from the Market to Hyrule Field at night when Zelda's escape is not pending.
The night-exit rule changes what the seed counts, not the drawbridge in the game.

In new seeds, approaching the raised drawbridge from town while Zelda's escape is pending
starts the escape and leaves child Link outside, including after using Prelude of Light to get
into town. Take the item in the moat and finish the lesson before saving. Reloading the older
town-side save plays the escape again.

Older seed folders keep the old behaviour. See Zelda flee from the Hyrule Field side before
using Prelude to get into town, and keep a separate save outside.

## Door of Time and returning to child

| Option | Requirement / effect |
|---|---|
| `--door-of-time closed` | Default: finish Impa's send-off and the three stone quests, visit the moat after Zelda's escape, then play the Song of Time at the altar on either ocarina. With rewards shuffled, finish the send-off, own all three Spiritual Stones and the Ocarina of Time, then play the learned Song of Time. The Door itself doesn't check the moat visit. You still need to go there if that's where you get the Ocarina of Time or learn the song. The Door checks which stones you own, not which dungeons you finished. Owning stones does not complete the dungeons. |
| `--door-of-time song_only` | Field-arrival clock state and Impa's real field send-off, then either child ocarina and the learned Song of Time. No stones needed to open the Door. |
| `--door-of-time open` | The Door waits for Field-arrival clock state and Impa's real field send-off, then opens without songs or stones; the first-pull pedestal has no extra item gate. |
| `--logic free_time_travel=true` | Default off: adult return before Forest completion. The app's **Free time travel** switch is the same override. Required by [Master Sword shuffle](#master-sword-shuffle). |

Door mode and reverse travel are independent. The default return guarantee proves an adult can
unlock return from the minimum mandatory first-pull inventory and adult checks; optional child
errands are not assumed. Early-door settings can be refused with unshuffled child-only prerequisites.
There is no automatic free-travel override. Both early modes keep the escape and both moat rewards
available after an early sword pull: finish the required stone route, return as child, then approach the
Market from Hyrule Field and collect the moat pickup. Logic still assumes all three stone quests; the
native repair follows the Fire/Water counter and adds no Forest condition. All Door modes defer that
counter until the real Impa send-off, recount there, and ignore calls after escape. This also covers
closed mode when shuffled songs allow stones before Zelda. The native courtyard Step01 reset remains;
early-mode post-pull callbacks do not roll the completed Door quest back.
A player passed the open-mode send-off gate, early-pull escape/moat order repair and immediate
child-return clock clear on Longshot rc.7, and reports the day/night clock working as expected in later
seeds (2026-11-21). The first-arrival lighting repair below has not been checked separately in game;
the [evidence review](../plans/rounds/r18-docs.md#review-corrections-after-3e31f160cb) retracted the broader pass claim.
The late first Forest-exit ordering (send-off before the first bridge departure, panorama never played) has
no separate played check ([time record](../plans/rounds/r16-time.md#late-first-forest-exit-guard)).

**For new seeds; no save-repair pass.** Both early modes read the
arrival flag and the real send-off history. Kaepora fast start now preserves the skipped owl's
arrival effect; the actual send-off restores it if a different route missed the owl. Independently,
that send-off clears a leftover first-arrival environment, waits one frame and rebuilds its palette.
The Forest exit does not re-enable that environment once the Field panorama or real send-off has played.
Returning to child through the Temple clears the pending first-adult clock hold without changing
the native first-adult scenes or the adult Market exit.
An adult who warps out before walking Market → Hyrule Field keeps the native first-night hold; walk that exit or return to child through the Temple to clear it.
Rebuilding an old seed can change output; do not replace a played seed or assume save compatibility.

**The three stones alone do not trigger Zelda's escape.** Visit the child castle courtyard and
finish Impa's send-off too. Talon still needs the Cucco to reach that route.
With child trade off, Malon's Egg follows its native hatch; with child trade on,
find the shuffled Cucco instead.
Both moat rewards, Saria's song source and every Door mode require the completed
courtyard/Impa sequence in logic, even if ocarinas or songs were shuffled elsewhere
(`Met Child Zelda` models the completed send-off). Zelda's Letter stays at Zelda
with child trade off (D31), but can move when **Child trade items** is enabled.
No child-Zelda quest-precompletion patch is offered. The native-data trace is
[section 46](../plans/03-game-data.md#46-round-14-child-story-and-field-music).
The Longshot story checks passed on 2026-11-13, including Saria before Darunia and escape/reload.

With the return guarantee enabled, native-entrance Chest-only seeds with `song_only` or
`open` are refused: the return-kit bound needs movable ocarinas and Saria's Song, but those
remain at child gifts. Paired entrances check this bound on the **requested seed's map**;
a different map can have a valid kit. Settings-only paired previews defer that check until
a seed number is supplied. App generation, shared-seed import and tracker rebuilding use
the same numbered map. A refusal names fixed checks and offers a closed door or Gift shuffle.
This is a construction limitation, not proof that no physical route exists; the unshuffled
Time-song gift's logic already requires all three stones.
Free time travel replaces that return proof, so with it on all three door modes are accepted
with Chest only. Early open-mode return, preserved moat rewards and the immediate-child-return
clock clear passed on rc.7.
The escape and moat sequence hasn't been tried in every Song-only combination. The child sword
repair also passed on Longshot rc.7. These changes do not repair old saves.

An open-bridge, early-door seed can validly require adult Link before Gohma. Its play note
explains when no child-only opening guide exists instead of rejecting the beatable seed.

Free travel keeps Temple Sheik through both first-arrival scenes, then hides him until Forest quest
completion. Forest completion, not its medallion, controls Prelude even when rewards are shuffled.
Early return, repeated age changes, the post-Forest Prelude and the fixed first adult arrival have
recorded in-game acceptance ([time-travel records](../plans/playtest/answers.md)). Default stays off.
Early travel can leave adult Link with only Fairy. A player confirmed Sun's Song recognition that way,
then Epona's Song, Song of Storms and Zelda's Lullaby at the sites described above. Automated checks
reached the Prelude and Minuet destinations; other responses and escape situations remain inferred.
The logic already counts either ocarina, without a separate song-response option. Free travel does
not teach songs, grant an instrument or change what the closed Door checks.

The app shows this override as the **Free time travel** switch under World, not as a
separate generator setting. On writes the same settings string as `--logic free_time_travel=true`;
turning it Off removes the override (the default meaning). Importing a CLI or spoiler string sets
the switch from its value. Explicit overrides, including `free_time_travel=false`, keep their exact
settings string through unrelated form edits. Editing the switch replaces its old override; editing
the advanced logic JSON resynchronizes the switch from that explicit value.

`--dungeon-items own_dungeon` keeps dungeon items in their dungeon and is the default; both UI
presets keep it. While it is set, the two chests on the Desert Colossus statue's hands cannot
hold Spirit Temple keys, maps or compasses: a generic grant there would credit the wrong
dungeon or nothing.

In every mode, small keys, boss keys, maps and compasses go only to chests, even inside
their own dungeon (2026-11-23). Other pickup types do not generally write the dungeon's
ownership flag. An own-dungeon map/compass writer for gifts and song lessons is built, but the
Ice Cavern Sheik map/compass checks remain unplayed and held, so the chest-only rule stays.
The one exception is a released floor-key source holding its own native key.

`--dungeon-items anywhere` (the UI choice **Small keys anywhere**) moves **small keys only**,
into shuffled chests whose access and native opening contracts permit it, including other dungeons
and the overworld. An off-dungeon key is delivered as a named chest grant; no other shuffled kind can grant one.
Both release modes include the Well floor key and require Chest shuffle.
Its floor source keeps its own key or gives a red rupee; the replacement retains a key-shaped
model and native room retirement wiring. Other dungeons' keys, majors, hearts and shields
are not floor-key rewards. On Longshot rc.7 on 2026-11-19, a player left the Well replacement,
recovered it, collected its silent +20 rupees, and confirmed it stayed collected after leaving,
returning and Continue. This proves the checked Well pickup, not every scripted floor key.
Own-dungeon mode leaves it untouched. The Shadow Temple floor key stays in its usual place
under every setting ([floor-key record](../plans/rounds/r19-keys.md)).

`--shuffle-hideout-keys` (UI: **Fortress jail keys (experimental)**) is off by default in both presets;
`--no-shuffle-hideout-keys` overrides a settings string. Chest shuffle is required.
Normally four jail keys take part; Rescue one has one. A key can move to a shuffled chest or stay at its guard.
A replacement on the floor is a red rupee that still looks like a key and keeps the key's get-event/window,
not silent rupee collection. Each guard's drop, staged event pickup and resting pickup remain one check.
That completion writes the source's native once-only Bool; an earlier silent replacement repeated
after re-entry and was repaired. A player confirmed one guard fight and rescue and the repaired 20-rupee drop,
including leaving/returning and Continue, on Longshot rc.7 on 2026-11-19. Chest keys credit only
Fortress inventory, not guard defeat, source collection, carpenter rescues or Spirit progress.
Talk to the Valley carpenter boss and answer Yes before the jailed carpenters; this enabled the
guard in the played check. On Longshot 3.0.0 (2026-11-21) the option also passed four keys from
four chests, the guards' 20-rupee drops, all four rescues, the captain's unchanged card (D39) given once and
Training Ground entry with its 30-rupee fee ([Fortress play record](../plans/rounds/r20-cows.md)).
That is a bounded check, not a full playthrough, so it stays experimental. The card alone does not clear guards.

The jail sources use stable native actor/Hash identities. The four-fight logic applies only in normal
Fortress; Rescue one needs only its one-torch guard fight before relying on that shuffled jail-floor reward.
Native jail-door spending remains unchanged.
**Known issue:** [a guard's reward can be lost](../README.md#known-issues). The original report
of a reward that never appeared has not been reproduced on either version. Leave
**Fortress jail keys (experimental)** off for new seeds unless you accept that risk.
Seeds made before 0.3.10 are not repaired; no workaround for a seed in progress is known.
A defeated guard's reward can count as collected even if it never appears. That can cost a jail key
if it stayed with the guard. The repair addresses one cause found in the game files, not every possible
cause of a missing reward.

The 0.3.10 repair separates the data used by different guards' rewards, without changing the
item pool, access rules or when a pickup counts as collected. In one check on **Longshot 4.0.0**
(9 December 2026), a player tried the same two pickups in the same order: Clawshot 0.3.9 ended
20 rupees short, while the repair paid the expected total; both ended with one key held.
Which pickup lost the rupees, and whether this shares the original no-appearance fault's cause,
are not established. [Played evidence and limits](../plans/rounds/r29-fortress-guards.md#played-paired-follow-up--9-december-2026).

`--dungeon-items all_anywhere` (UI: **All dungeon items anywhere (experimental)**) also
releases maps, compasses and boss keys, including Ganon's Castle's boss key, into supported
shuffled chests. It is off in defaults and both presets. Source-bound grants write only the
intended dungeon's saved ownership flag, never the standing dungeon's. Both pickup messages
name the item and its target dungeon in English in every language. An off-area boss key
does not animate the standing dungeon's boss-key indicator. Map/compass display passed the
Longshot rc.7 check on 2026-11-19; an earlier remote Forest boss key opened its normal door.
These checks do not cover every source/target combination or a whole playthrough. The option remains
experimental; it does not shuffle dungeon-completion rewards or change the bridge.

In either anywhere mode, the statue's two hand chests may hold a named small key.
Only `all_anywhere` allows named maps, compasses and boss keys there.

Dungeon-item delivery uses the native grant where it already works: own-dungeon small keys
in small chests and all four families in big chests. Moved small-chest maps and compasses
use source-bound ownership writes; own-dungeon boss keys reuse the native boss-key action
and pickup indicator on existing actors. A get message or HUD icon alone does not prove
saved ownership. Native pickup text and unchanged placements are preserved.
Map/compass saves and pause menus, and boss-key credit, pickup indicator and normal boss-door
opening passed in-game. Boss-door reload persistence is untested: the arena prevents saving.
Read the dungeon name in the pickup message: the counters show only the dungeon you're standing in.
Shadow's floor key stays put pending a play check.

Previously generated seeds can lose these three items from small chests. Rebuilding a mod
does not re-award a chest already opened in an existing save.

Every physical copy of a destination must support its source-bound opening. The Hyrule Field
heart-piece chest, which a fairy note's scene opens, can hold off-dungeon keys, maps and compasses.
One player tried keys there on Longshot 4.1.0 (2026-12-21, on the 0.3.12 code).
He saw the Training Ground small key. The second save showed the Fire Temple boss key, but his report repeated the first check’s label.
Maps, compasses and Fortress key credit are by analogy. The progressive chest reward has changed
since that test, so this chest cannot hold progressive copies.

A key found outside its dungeon names that dungeon in both pickup messages — for example
"Small Key (Forest Temple)" and the caption "Opens one locked door." / "Dungeon: Forest Temple" —
in English in all 16 language archives; dungeon names are read from your dump, not bundled with Clawshot.
There is no new in-game key list: the standing HUD, pause-map counters and floating notices show only the
dungeon you are in. A key credited to another dungeon can show no notice or no counter change
where you stand (in the played gates an overworld pickup showed no increment and an Ice Cavern
one no notice, both with the saved count correct); the notices do not track the key's target
dungeon. The [Tracker tab](tracker.md) shows per-dungeon held and found keys from that seed's own
save, with a compact OBS view; it is separate from the game's current-dungeon counters.

Acceptance: Gates 1–4 passed in game — native and named key chests of both sizes, in-dungeon
and out, child and adult, correct remote credit, door spending and reload persistence, ending
with a whole generated anywhere seed ([dungeon-item play record](../plans/rounds/r12-keys.md)). That is not every
source/target combination or a complete playthrough.

## Hints, models and age warnings

The mask option requires child Link to wear the Mask of Truth. **Strong** favours clues about required
routes and barren areas over jokes. **Very strong** puts even more emphasis on required routes and
less on random locations. With **Useless hints**, you get only jokes.

Gossip Stones give English hints in all 16 language archives. `--hints always` is the default;
`--hints mask` restores the Mask of Truth requirement. The balanced distribution includes required-route,
barren-area and item hints. Location hints never name junk. Hints naming a rupee in Zora's River, Domain
or Fountain use the [same numbers as Checks](tracker.md#checks). The no-mask lines and corrected highlight
reset were observed in game; that is not certification of every distribution. Sheik's two repeat
Hookshot directions and the first adult-arrival passage name the same copy as Dampé's diary:
the Hookshot or Progressive Hookshot in the earliest sphere of the seed's logic playthrough.
Ties use the check's fixed internal name, not its display label. A placed Longshot is not a target.
With a Hookshot-family starting item, Sheik stays neutral and the diary keeps its starting-item notice.
If copies exist but none appears in the playthrough, both give neutral directions rather than guess.
This also covers free time travel, when Sheik leaves after the arrival scene.
A player checked the useful-area arrival line
on Longshot 4.0.0 (2026-12-07); it fitted its box ([played check](../plans/rounds/r29-small-fixes.md#gate-and-play-result)). Neutral/start-item branches and other languages
remain unplayed.

The generator also accepts `--hint-distribution strong`, `very_strong` and `useless`.
Very strong allows up to six required-route and six barren-area clues about dungeons,
compared with two and one respectively for Balanced and Strong. No distribution
changes placements, item eligibility or D29's no-junk location clues; an exhausted useful
hint pool still falls back to jokes. All four are app choices. Very strong was played in one new game on
Longshot 3.0.0 (2026-11-23): all ten Gossip Stone texts checked were correct.

**Static text (partially played):** with dungeon rewards shuffled or a count-mode
bridge, the Temple of Time altar lists reward regions and the selected Door/bridge
conditions. Ganondorf's battle-intro subtitle names the Light Arrow's region; this is
not an earlier interactive hint, and the unchanged native trials normally need the
Light Arrow already. Its timed subtitle stays within two 35-character rows.
With **Gifts and songs**, each cursed son in the House of Skulltula tells you his own reward.
From the fifth son to the first, the targets are 10, 20, 30, 40 and 50 tokens. At zero tokens,
talk to the father twice. He names the next unclaimed reward and the first 100-token reward.
After you claim the first five, he names just the 100-token reward. **100-token reward** lets
that prize be progression; you can still hear about it with the option off. Freed sons still
name their actual rewards. These previews can name junk and are separate from Gossip Stone
location hints. On Longshot 4.1.0, a player spoke to the five sons and their father with no
tokens. This did not cover later visits or payouts.
[First visit](../plans/rounds/r30-skulltula-house-hints.md#played-results)

The five non-Death-Mountain-Trail fountains'
shared refusal now says their gift waits on owning Din's Fire, not a visit to the
summit. Both existing hint modes retain normal NPC/sign access. New custom text is
English in every language; spoken audio and all event timing remain native.
Each reward and region stays on one complete altar line. Door requirements form one
cumulative sentence across pages, followed by the Rainbow Bridge condition; these
condition lines are at most36 characters. Page breaks never split a reward/region.
A player confirmed the Fairy refusals, House advice (including after the cure),
legible Ganondorf subtitle, and bridge-scrub price/grant. On Longshot 3.0.0 (2026-11-21)
the other three scrub offers (Lost Woods grotto front, Hyrule Field password, Death Mountain
Crater ledge) also named their real items, and the revised altar passed: one reward per line,
the Door of Time as one sentence and the Rainbow Bridge line. Ganondorf's subtitle shows during
his skippable voiced line ([hints play record](../plans/rounds/r20-hints.md)). Other Door and
bridge modes and languages are not each played.

**Additional static hints (partially played):** Dampé's adult diary names the area of the same
earliest Hookshot copy as Sheik, or says when you start with one. With the respective checks
shuffled, child ranch Malon's invitation and pre-lesson repeats name her seed reward,
and the frogs' first-game offer names its first prize. Like the House previews, these
source-bound previews may name junk; D29 still filters location hints. Malon keeps the
play-along cue and the separate frog explanation/repeat-prize text stays unchanged.
The altar also explains standalone `song_only`/`open` Door settings without requiring
reward shuffle or a count bridge. All use English in every language archive; native
access, choices, grants and timing stay unchanged. Saria and warp confirmations are unchanged.
A player read Malon's invitation and one repeat, the diary's placed-tool area, the Open Door altar and
the frogs' junk-prize offer on Longshot 3.2.0 (2026-12-01), with no clipping reported.
The Song-only altar, starting-tool and no-tool diary branches, every repeat/reward branch and other
languages were not separately played ([reading evidence](../plans/rounds/r25-hints.md)).

**Wrong-age pickups:** the note lists shuffled age-locked rewards reachable by the wrong age at their
first search frontier, including ties. Optional later pickups can differ from that order. Progressive
Hookshot, Quiver and Slingshot warn like their weapon, which any copy can give.
New games initialize the native small Nut Bag and zero Deku Nuts (0/20); a player confirmed a child
Bow-first pickup followed by working Boomerang use without reloading on 2026-11-12.
Existing saves are unchanged: in saves started with older builds, Save and Continue before using
other items after an age-unusable reward. Changing areas does not clear that older item-bar jam.
Only the child Bow → Boomerang case above is game-confirmed; it does not show that every other wrong-age lock
is gone in new saves. Adult Sticks, Slingshot or Boomerang jamming is expected but untested,
so those warnings are precautions.

Changed rewards omit the old item's acquisition-only Navi reaction. Where that reaction
shares a wrapper with room or quest progress, a source-bound clone removes only the stale
comment and retains the story writes. Native unchanged rewards retain their original event.

On Hookshot 2.0.12+, clear `HOS_FS_OVERLAY` and load through mods; the old overlay route crashes.
The game's Switch button icons then appear in ordinary text; the separately drawn ocarina note
interface keeps its own controller prompts. See [loading instructions](seed-pack.md).

## Developer layout

Python 3.12+ with uv; rationale and product choices: [decisions](../plans/decisions.md).

| Path | Responsibility |
|---|---|
| `src/clawshot/formats/` | BYML, SARC, zstd dictionaries, EVFL, MSBT and resource size table |
| `src/clawshot/census/` | Finds locations in the player's dump |
| `src/clawshot/world/` | World loader, rule language and search |
| `src/clawshot/data/world/` | Regions, items, helpers, settings and remake overrides |
| `src/clawshot/generate/` | Fill, spoiler and play-note generation |
| `src/clawshot/patch/` | Changed-resource plans and writer |
| `src/clawshot/pack/` | Source-only seed packs and local dump handling |
| `tests/` | Synthetic fixtures; tests marked `dump` need `OOT_ROMFS` |
| `plans/` | Architecture, format specification, evidence and decisions |

For porting, see [logic reference](logic.md). Credits: [NOTICE](../NOTICE), including OoT Randomizer
`526b4c8d` and Archipelago `Fill.py` at `1041167c` (`generate/fill.py` safe swap). Licence: [MIT](../LICENSE).
