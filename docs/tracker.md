# Item tracker

The **Tracker** tab reads the selected seed and a saved game. Dungeon keys come first: **Held**
is the number available to spend now; **Found / total** is the acquired count, including spent
keys, out of that seed's dungeon total. Keys found outside their dungeon still appear under the
correct dungeon. Boss key, map and compass are separate saved flags.

At 1100 pixels wide or more, keys and inventory sit side by side. In a narrower window, inventory
follows keys. Warnings appear above both. Use **Read more** or **F1** for the key counts and save help.

The **Gerudo Fortress** row includes the four jail keys, including keys found in remote chests
with the separate experimental jail-key option. The four guard-floor checks and the Well/Shadow
floor-key checks read their native saved collection Bools, not actor-Hash records. Defeating a
guard or finding a jail key elsewhere does not by itself complete its floor-reward check.
These new source adapters and their played tracker updates still await in-game acceptance.

New seeds call the waterfall-wall Skulltula **Zora River: Waterfall Ivy Skulltula**; seeds made
before 0.3.10 keep their generated names. The project lead accepted this proposed name and the Blue Fire
bottle wording on 9 December 2026. The review covered one Checks-tab screenshot, not a game; the renamed
check has not been checked in a newly generated seed with **Gold Skulltula tokens** on
([app review](../plans/rounds/r29-names-wording.md#kareems-app-review--9-december-2026)).

## Start tracking

1. Choose **Select and track** after making a seed or on **My seeds**. **Play** switches Tracker,
   Checks and OBS too. Making a new seed alone never interrupts tracking. Switching starts with spoilers off.
2. For an output elsewhere, open **App settings → Tracker & saves**. Browse to, or paste, the
   seed's output folder and press **Track seed**. Both `output/seed/spoiler.json` and a raw
   generator folder containing `spoiler.json` are accepted.
3. Leave **Save folder** empty for this seed's own Play saves (`output/profile/saves` on Longshot 4,
   `output/user` on Longshot 3.x or Hookshot). Tracking creates
   or changes nothing in your game, seed or save folders. Clawshot keeps your preferences and manual
   marks separately. Before a new game is saved, the Tracker tab says **No save loaded yet**
   and names the folder it is watching; items, keys and checks fill in about a second after the first
   save.
4. The newest `slot_NN/progress.sav` by modification time is selected automatically. Use
   **Slot** on Tracker to pin another slot; choose **Newest saved slot** to follow the newest again.
5. Save in the game. The page polls once a second and updates without reloading. This is
   saved progress, not live process memory: unsaved pickups will not appear yet.

   If Ruto's Letter has not appeared, save with **Save and Continue** and follow **Newest saved slot**.
   The tracker reads bottle contents and `IsGet.Item_Bottle_Letter`; restarting Clawshot against the same
   unchanged save cannot reveal an unsaved pickup.

Items show current holdings and tiers, songs, stones, medallions, hearts/pieces and Gold Skulltula
tokens. Bottles show the number owned and each slot's current contents, not every content ever
acquired. An acquired-once flag is not proof a consumed trade item or broken shield is still held.
Plain boots have no saved pouch row; the tracker shows Iron/Hover Boots, not an invented normal-boot
ownership flag. Hearts are the meter's capacity; pieces are the raw saved stock, not a claimed
lifetime total. `?` means the field is unknown, not zero. The check list is on its own **Checks** tab
(below); repeatable purchases and unaudited event gates cannot be treated as permanently collected.
A partial/unreadable save keeps the previous good state with a warning until it can be read again.

With Gold Skulltula tokens shuffled, each Skulltula is one check, however many age copies it has. It
counts as collected once its reward has been picked up, whatever that reward is: the game saves two
records for that Skulltula, and the tracker needs both. Killing it without collecting the drop does not
count. The **Gold Skulltulas** number is the game's own token count, so it rises for a token found in a
chest or at a Skulltula and stays the same for any other reward at a Skulltula. Beside it, **Skulltula checks**
counts collected Skulltulas out of the seed's total (in brackets, how many are unknown), in the tab and in
every OBS view that shows the quest group, labels on or off; seeds without Token shuffle don't show it.
A Skulltula shows `?` when only one of its two records is set, or when the save is not the save layout
those records were checked on.

## Checks

The **Checks** tab lists each area's checks by name; their rewards stay hidden unless spoiler mode is
on. Under an area's heading the list drops the area part of a name. All 100 Gold Skulltulas
now have landmark names. For example, **Zora's River: Waterfall Ivy Skulltula** appears as
**Waterfall Ivy Skulltula**. Checks can also supply missing names for older seeds without
rewriting them or moving your marks. Areas flow in two columns, or one if there is not
room for both. Click an area's name to fold it away; **Collapse all** and **Expand all** do
every area. Clawshot remembers which areas you fold, even with reopening off.
Point at a check (or move to it with ↑ ↓)
to read its name and directions. **Check details** or **F1** opens the side panel (below the list
in narrow windows). **Esc** returns to the check. The panel says how your save tracks it, whether it is
in logic, what supplies its route needs and why (including any items the save could not read,
which count as not held).
When only one age can collect a check under the seed's rules, the panel says **Child only**
or **Adult only**. The other age might still have to do something first. If only one age can reach
it now but both can collect it, the panel says the other age can't reach it yet.

In Zora's River, Domain and Fountain, matching rupees have fixed numbers instead of long IDs.
Count west to east, except in the River's Top Pool and the Domain grotto (north to south) and
around the Fountain's lakebed ring (clockwise from north). A lone rupee needs no number.
Hiding finished checks or changing age never renumbers the others.

Each check's look shows its state; the one-line legend above the list repeats it (hover a word for
more). A filled green dot is collected (your save shows it), a filled amber dot is marked done by you,
a ring is open: green and highlighted when in logic, dimmed when out of logic. A square instead of a ring
means your save can't show that check, so you mark it yourself (below). A struck-through name is a check
you chose to skip. Every open check (not collected, not marked done and not skipped) is shown **in logic**
when it is reachable with what your save holds, or once you fetch the supplies its amber diamond names
(below). This uses the seed's rules with the held-Bracelet and per-spot bean adjustments below.
Otherwise it is **out of logic**.
Each area heading counts its finished checks, "N in logic" and, when there are any, how many of those
need supplies. Within each area, in-logic checks with nothing to fetch come first, then in-logic checks
that need supplies, then other open checks, then finished checks.
**All in logic** marks an area with at least one remaining listed check and every remaining listed check
in logic for the selected age. Like the "in logic" count, it includes checks that need supplies first, so it
does not mean every supply is already on hand: the diamonds and the side panel say what is missing. It
includes visible vanilla rows, but is not a promise of one-trip clearance. Filtering to **Open and in logic**
keeps checks that need supplies, and does not make a partially reachable area fully clearable.

**Supplies.** An amber diamond beside an in-logic ring means that, for the selected age, the route depends
on supplies. Hollow and filled diamonds distinguish supplies to fetch from stock already on hand.

- A hollow diamond, **Needs supplies**: the route needs something your save does not hold now. That is
  either too few Deku Sticks, Deku Nuts, Magic Beans or rupees, or a resource the logic expects you to get
  from a reachable source (a drop, bugs or a vanilla purchase) rather than stock your save holds. Point at
  the check: the side panel's **Needs supplies** row lists each shortfall, with how many you hold, how many
  the route needs and how many you are short, and where you can restock. For an assumed source,
  it says what to fetch, where to get it and whether to go as child or adult, rather than showing
  internal event names and rule expressions. For bottled resources it says **Bottle available:**
  **yes (empty it first if needed)**, **no** or **unknown in this save**. If a route depends on
  freeing Ruto's Letter's bottle, it tells you to deliver the letter to King Zora in Zora's Domain
  as child. A listed source means the logic expects you can get it, not that you carry it now.
  It shows one sufficient route; alternatives may exist.
- A filled diamond, **Supplies on hand**: the route uses Deku Sticks, Deku Nuts, Magic Beans or rupees your
  save holds enough of now. Using them up (your last stick, nut or bean, or spending below a price) closes
  that route until you restock. The side panel's **Supplies on hand** row names them, with what you hold and
  what the route needs. When the route is also missing a supply, only the hollow diamond shows.

Deku Sticks, Deku Nuts, Magic Beans and rupees are the only supplies counted this way. Empty sticks and nuts
need a reachable drop or vanilla purchase; held stock needs no source.

**Magic Beans.** A bean spot your save shows planted stays planted, so the checks it opens no longer need a
bean. Any other bean route needs one bean you hold. With none, it needs supplies while the bean seller in
Zora's River still has beans and you can reach him: the side panel shows his next price (he sells ten, one at
a time, from 10 to 100 rupees) and any rupees you are short. Once he has sold all ten, a route still needing a
bean is out of logic. Beans are never assumed beyond what your save holds or the seller still has.
His ten beans cost 550 rupees total (150 for the first five, 400 for the last five); the starting
200-rupee wallet can pay every individual price, with rupees earned between visits.
Unreadable seller stock is not assumed to be available. A saved planting counts only at that
spot. To plant elsewhere, you still need to reach that spot as a child. These tracker adjustments
do not change seeds.

A rupee shortfall means earning more; the tracker does not model where you earn those rupees.

Rupees count against a price. With shop shuffle off, a source may be a vanilla purchase, shown with its shop
and price, using saved rupees when readable, otherwise wallet capacity. A shop check is also short of supplies
while your saved rupees are below its price; it keeps its square (below) with the diamond beside it. A price
above your wallet's capacity still needs the bigger wallet, so no restock helps and that check stays out of
logic. Like the generator, the tracker assumes reachable vanilla stock can be bought; it does not mark the
shelf bought or add a shuffled reward.

Only what your save holds now counts, never the most you ever held: once a save shows your last stick, nut or
bean used, or rupees spent below a price, the diamond turns hollow (or the check goes out of logic), until a
save shows the stock again. A count the save cannot read never becomes a shortfall of zero: like any unknown
field, it counts as not held. Other fixed progression pickups still need saved ownership. The diamond follows
the age selector, and it never asks you to fetch an item you already hold (see **Goron's Bracelet**). There is
no setting for supplies.

A player tested the 0.3.7 download on 2026-12-06 with prepared saves and the unmodified game on Longshot
3.2.0. One bought bean showed **Supplies on hand**; after planting it at Zora's River, saving and reloading
with no beans held, that ledge pickup needed no supplies while the Lost Woods bridge chest still needed
them. Other bean plots remain built, not played; this is not a play of every supply combination
([played results](../plans/rounds/r27-tracker-seed.md#played-results)).

Clawshot remembers **In logic for**, **Show**, **Hide finished areas** and which areas you folded.
The same choices apply to every seed, even after you close and reopen the app.

**Show** chooses the rows: **All checks** (the default), **Open checks** (collected, marked and skipped checks
leave the list) or **Open and in logic**. Areas with nothing left to show fold away, and **Hide finished
areas** also hides an area whose every check is done.
Before any save is read, the tab lists the seed's checks with a **No save loaded yet** line and nothing
can be marked.

- **What counts as held.** Only what your save holds: items, upgrades, songs, stones and medallions,
  hearts, Gold Skulltula tokens, bottles, magic and dungeon items, plus the seed's starting items.
  The spoiler's placements are never used, so in-logic gives nothing away.
  An adult holding only the Fairy Ocarina (possible only in a seed) counts as able to use a learned song,
  as the seed logic does. On Longshot 3.2.0, a player got Sun's Song recognition, Epona's Song's effect,
  Storms opening a hole and Lullaby calling a Great Fairy. Automated checks reached the Prelude and
  Minuet destinations. Song of Time blocks, Mido, Scarecrow summons, gossip-stone fairies and other
  warp escapes still count without individual play checks
  ([song evidence](../plans/rounds/r26-adult-fairy-ocarina.md#policy-nine-response-switches)). This is
  automatic, not an extra tracker switch. The tracker accepts either instrument at the ordinary closed
  Door. With dungeon rewards shuffled, it counts only the Ocarina of Time for that Door.
- **Used-up items.** A trade item, Ruto's Letter or a shield counts once the save shows you got it,
  even after you traded it on, delivered it, or lost the shield. Bombchus count once found, even when
  used, but only with a held Bomb Bag. Bought Bombchus without the bag are not explosives.
  Other items count only while you hold them; for Deku Sticks, Deku Nuts and rupees see **Supplies**.
- **Small keys** count every key you found in that dungeon, spent ones included. Boss keys, maps and
  compasses count once you have them.
- **Silver rupees.** All sixteen live puzzle groups count as five rupees once their saved completion flag is set,
  including all four silver-rupee trial puzzles in Ganon's Castle. Fifteen use the room's own clear Bool; the Gerudo
  Training Ground lava room uses its unique all-five unlock event's saved history, not its encounter event.
  A readable unfinished flag adds no saved rupees. For in-logic only, the tracker can count a complete group
  when all five of its fixed vanilla rupee places are reachable, just as the seed's search collects them.
  Clearing one reachable puzzle can open the next. Missing flags stay unknown; nothing is projected for them.
  The side panel's **After** row names the required puzzles for the selected age: reachable puzzles, not
  recorded as solved. This may increase the in-logic count, but never marks a puzzle solved or changes a
  check's collected state, collection marker or collected total. Already-saved clears count as before.
  If the seed shuffles silver rupees, projection is disabled for the whole seed and a line above the areas
  explains that only saved clears count. Ordinary rupee shuffle does not shuffle silver rupees.
  Silver-rupee shuffle is not offered in the app or as a CLI `--shuffle` choice. The documented developer
  `--settings` option can still accept a hand-crafted CS1 recipe containing it; that is not a supported
  play option. The note describes the recipe's policy and remains even when every puzzle has a saved clear.
  These are logic counts, not extra item tiles or individual pickup checks
  ([flag audit](../plans/rounds/r22-tracker.md)).
- **Bottles.** Each bottle you own counts as a bottle, except one holding Ruto's Letter, which counts as
  the letter only: as in the seed's logic, the letter is not also an empty bottle.
- **Hearts** count whole hearts; loose Pieces of Heart are not added.
- **Story steps.** Meeting Zelda (Impa's send-off), the owl's arrival in Hyrule Field, defeating Queen Gohma,
  and showing Zelda's Letter to the Kakariko guard are read from the save. At Gohma, Checks
  can count the heart, dungeon reward and blue warp as reachable if you can win the fight,
  even before you win it. Closed-forest exits still wait for saved Gohma completion. Keaton
  Mask access waits for the saved letter-show event, not merely the letter.
  A night check can be **in logic** before the clock starts. If you can meet Zelda now and the
  selected age needs that step, **Check details** says **After: Meet Zelda and finish Impa's lesson**.
  The line disappears when your save shows you finished the lesson. If Clawshot can't read that
  step, it won't say you still need it.
  An area blocked solely by one undone event can show an **After:** hint. Other story steps are worked
  out from the logic itself; the generator's reachability is unchanged.
- **Shop shelf releases.** Point at an out-of-logic shelf to see **Shelf release** in the side
  panel when its own stock-release requirement is unmet for the selected age. For example,
  five Kokiri shelves say **Opens after Mido lets you past** as child. This note disappears
  once the release is satisfied; a price or route failure alone does not blame the story.
  For example, the Market Bombchu Shop shelves still open after King Dodongo. Buying ordinary bombs
  instead requires a Bomb Bag, wherever they are sold. Adult-only shelves and those that wait
  for you to acquire Blue Fire have their own guidance. The note itself changes no search
  result, availability, price or placement.
- **Goron's Bracelet.** A child's Bracelet your save shows you own counts for child strength wherever
  you found it, including a chest. Adult Silver or Golden Gauntlets alone do not count as the child's
  Bracelet. This is a tracker-only adjustment: the seed's own logic still relies only on Darunia's gift.
  When a check needs that adjustment, its side panel says **Tracker adjustment** and explains the
  difference; it does not say you still need to obtain a Bracelet you already hold. The note follows
  the selected age and is absent when that age has another route or Darunia's gift is already recorded.
  It can also appear on a check that needs supplies.
  This display change is built, not played.
  The adult physical Bracelet still enables Dodongo's Cavern's Bomb Flower routes; the higher route
  needs its separate combat/projectile equipment. While the child Bracelet is already owned,
  Darunia's vanilla bonus is shown as **Empty bonus**, not falsely recorded as a collected gift.
  This is inferred from current child-Bracelet stock, not adult gauntlets or a permanent mark; if that
  ownership disappears or becomes unreadable, the inference disappears. A saved completed gift still
  shows as collected. An unreadable Bracelet stock does not hide a readable unfinished gift: its
  bonus stays open, without inferring an empty reward.
- **Unknown fields.** Anything the save cannot show counts as not held, and the side panel's **In logic**
  row names it for the check you point at: in-logic may then be more cautious than the game.

**In logic for**, beside the list, chooses the age: **Either age** (the default: a check counts when either age can reach
it, as the seed's logic does), **Follow save**, **Child** or **Adult**. Follow save reads the save's
`Sequence_IsChildhood` flag, which normal play keeps right but Longshot's debug age switch does not
change. When the save does not say, Follow save shows either age and says so.
Styling, area counts, the details panel and the **Show** filter all follow it.

**Do I need the other age first?** **Either age** shows **First, as child:** or
**First, as adult:** under a check only when neither age can collect it directly.
Open **Age route** in the details to see which age finishes the trip. This is one
route, not necessarily the only way. For example, the child can light the candles
in Dodongo's Cavern and collect the chest. The row stays plain on **Either age**,
but the details explain how to open the way for an adult without a Bow or Din's Fire.
Simply becoming the age that collects a check does not get a label.
The tracker still checks what you need to do before you can change age.
For example, an open Door of Time doesn't skip Impa's send-off.

The age filters don't change which checks count for **Either age**. One separate
correction affects that list too: the waterfall ledge in Kokiri Forest uses the bean
planted in the village, not the one by the bridge. If you have no more beans, the
tracker now counts the ride only for the right plot.
If the save can't show whether you planted a bean, an empty pouch alone
doesn't prove the platform is missing. Check the plot first. If the seller
is your only source, you started with no beans, you have none and the seller
has sold none, the tracker knows you still need to buy one.

**Child**, **Adult** and **Follow save** leave a check out of **Open and in logic** if that
age needs the other to do something the save shows is unfinished. Try **Open checks** or
**All checks** and look at **Age route** in the details, or switch to **Either age**.
Save after doing the step: for example, opening the staircase room or opening the shortcut
between Goron City and the Lost Woods can put checks back in the other age's list.
In Dodongo's Cavern, defeating the first Lizalfos opens the way to the candles.
Lighting them opens the way to the switch; only the switch opens the staircase room.
Going through Kakariko's mountain gate as an adult can also open the way for the child.
The tracker checks whether the gate is open separately from showing Zelda's Letter:
walking through doesn't unlock the Keaton Mask.
If Clawshot can't tell whether a step is done, the check stays in logic. In **Child**,
**Adult** and **Follow save**, hover over the check or open its details to see the note.
Only **Either age** puts a step under the check. This includes **Follow save** when it
falls back to **Either age**. A mark or skip doesn't complete a step. The age filters don't change the seed or check
off any rewards. These route labels haven't been checked in play yet.

In-logic needs a seed made by this same Clawshot version, whose settings rebuild into the seed's logic
and whose every location is in this version's world. Otherwise the age control and filter are greyed
out with the reason, and the rest of the tracker works as before. A save, not live play, is read: pick
something up and save before it counts.

The shuffled **Temple of Time Pedestal** appears under **Temple of Time**, not **Other**. Its former
missing-area warning was a tracker catalogue omission, not a seed/world mismatch. This grouping fix
does not add a saved collection record: mark that check by hand. Genuine unknown checks still appear
under **Other**. If the seed and tracker versions differ, use the Clawshot version that made the seed.
If the versions match and checks are missing from their areas, please report it. In-logic is
unavailable if Clawshot cannot rebuild the seed’s logic.

**Marking checks done.** Some checks the save cannot show (a square): shop items, a few gifts, some
floor pickups. Click such a check once you have it, so it leaves the open list; click it again to undo.
If **Open checks** hid a check you clicked by mistake, switch to **All checks** and click it again. A
marked check shows as marked by you, not as collected, never adds its item to what you hold, and keeps
its reward hidden in spoiler-free mode. If a later save does show that check, the save wins and the
mark is removed. Marks are kept per seed and per save folder (the game writes each save to its next
slot, so they follow you from slot to slot), survive a restart of Clawshot, and **Clear my marks**
removes this seed and save folder's marks after asking. They live in
`tracker-marks.json` in Clawshot's preferences folder: `%APPDATA%/Clawshot` on Windows,
`~/Library/Application Support/Clawshot` on macOS, `$XDG_CONFIG_HOME/clawshot` (default
`~/.config/clawshot`) on Linux. If that file cannot be read, the tracker warns, shows no marks and
leaves the file alone until you change a mark.

**Review marks and skips.** An **Unconfirmed** badge means you marked a check whose save record still
says it wasn't collected. The record may be wrong. If you did the check, keep the mark. Checks shows
how many such marks would be in logic for the selected age and counts reachable skips separately.
Use **Review marks and skips** (or **Review marks** / **Review skips** if only one kind qualifies) to see
just those rows, even in folded or hidden finished areas. **Back to checks** restores your view. Reviewing
doesn't undo anything or change the open counts. Marks on checks without a readable record, like shop
slots, don't need review.

**Skipping checks.** A check your save does show, but which you do not mean to get (a windmill rupee, a
heart piece you can do without), can be skipped: click it and it leaves the open list and the "in logic"
counts; click it again to undo. A skipped check is shown struck through, never counts as collected, and
keeps its reward hidden. Unlike a mark, a skip stays when a later save is read; if you collect the check
anyway, the save wins and it shows as collected. Skips are kept beside the marks, per seed and save
folder, and **Clear my marks** removes them too. The OBS view never shows them.

**Gifts read automatically.** Many gifts are read from records the game itself keeps once it gives
them: minigame and NPC prizes (the Skull Kid's games, the archery and shooting galleries, fishing,
bowling, the diving game, Anju's Cuccos, Talon's Cuccos, the Gold Skulltula rewards up to 50, the frogs),
song and cutscene gifts (Saria, Malon, Impa, Sheik, the Ocarina of Time, the Light Arrows, Zelda's
Letter, Darunia), and a few quests (the Lost Dog, Biggoron). Once one reads as given, it counts as
collected and shows its reward even in spoiler-free mode, as an opened chest does. Others still need
marking by hand: the trade hand-ins, shops, and the gifts whose records do not tell (such as the 10 Big
Poes and the 100 Gold Skulltula reward). Until each of these records has been confirmed in a played
game, a gift it reads as not given yet keeps the square and can be marked done, and your mark on it stays
(and keeps its reward hidden) until the record reads given. Such a mark gets the **Unconfirmed** badge.
Ten records are confirmed so far: each read as given after the player got that gift on Longshot 3.0.0
(2026-11-23). They are the Zora's River frogs' prizes for Zelda's Lullaby, Saria's Song and Sun's Song, the
Hyrule Field moat item and the Song of Time, Malon's song, Talon's Cuccos, Sheik at the Temple of Time, the
Kakariko Shooting Gallery prize and the man on the Kakariko roof. These show no square.
Reading these records needs a seed made by the same Clawshot version. For older seeds the tracker
still reads gifts as before. If the tracker can’t tell whether you got a gift, use the square
beside it to mark it done ([design record](../plans/tracker-auto-checks.md)).

**Dungeon rewards.** For the eight bosses and Rauru, Checks looks for the saved reward scene,
not whether you hold the item, beat the boss or took its heart. This applies to shuffled and
vanilla rewards from this version. If a reward you took still looks open, you can mark it
yourself. These save records still need confirmation in play.

**Merchants.** Expensive merchants follow Gifts and songs unless you choose otherwise. When shuffled,
Medigoron (**Medigoron's Blade**), Granny (**Granny's Blue Potion Sale**) and the Wasteland carpet seller
(**Mirage Desert Carpet Merchant**) each sell one shuffled item once. Directions show the price for that
purchase, including the optional 50-rupee price. On Windows and Longshot 4.3.1, a community tester
played the three shuffled 50-rupee purchases with Gifts and songs off, and Granny's normal first
sale with Gifts and songs on. The visits did not confirm the tracker display
([23 December play record](../plans/rounds/r32-expensive-merchants.md#played-results-23-december-2026)).
Only shuffled first purchases have their own save records. The tracker reads them automatically,
so you don't need to mark those checks. Declining leaves them open. Their later ordinary sales (Granny's Blue Potion refill, the carpet
seller's Bombchus, Medigoron's replacement Knife) are not checks.

**Vanilla pick-ups.** Some places your seed does not shuffle still hold an item the logic needs.
Ruto's Letter at the bottom of Lake Hylia is one: until you hold it, Jabu-Jabu's Belly stays out of
logic. So the tracker also lists these places in their area, tagged **vanilla**, with their usual item
shown even in spoiler-free mode (your settings decide it, not the seed). They get the same in-logic
styling, and the area heading counts them with the area's own checks. Usually a check counts as
collected once the save shows you hold its item (or ever had it, for used-up items as above;
Saria's Fairy Ocarina also counts once you hold the Ocarina of Time). For the eight bosses and
Rauru, the saved reward scene counts instead, even when the reward isn't shuffled. If the save
cannot tell, or a shuffled check could also give that item, it shows a square and you can mark it
done. A few rows always need marking, because the save cannot tell which source gave the item: the
Magic Bean salesman and Talon's bottle of milk when that gift is not shuffled.

Only items that come from that one place, and that your seed's logic uses, are listed. For example:
songs when they are not shuffled, the usual trade items, the ocarinas, Ruto's and Zelda's Letters, the Gerudo
card, the Great Fairies' spells, the Fire and Light Arrows, masks, and the stones and medallions the
logic asks for. Items found in many places, such as Gold Skulltula tokens, silver rupees and ordinary
Pieces of Heart, are not listed. Neither are items your seed's logic never counts, such as a fixed
Silver Scale, a wallet or a Great Fairy's magic meter: the logic counts only the upgrades your seed
shuffles, so those are a bonus. Unchecking **Vanilla pick-ups** turns the rows off; the choice is remembered
in this browser. They need in-logic, so they are hidden when in-logic is unavailable.

The OBS view shows none of this: no check names, no in-logic data, no vanilla pick-ups and no marks.

## Hookshot Play

Use Clawshot's **Play**, or the pack's Play launcher. These isolate saves under the seed's
`user` folder. Leave **Save folder** empty. Installing a mod manually in Hookshot instead uses
Hookshot's normal user folder: choose that folder explicitly and back up saves before New Game.
Do not choose the game dump or a generated `romfs` folder as a save folder.

## Longshot and emulators

Clawshot **Play** on Longshot 4 uses the seed's own `profile/saves` folder. Leave **Save folder** empty
to follow it automatically. On Longshot 3.x, Play still uses the seed's `user` folder. If you installed the
seed manually, choose the save folder for the run you made instead: on Longshot 4, the separate profile's
**Saves → Open save folder** in the launcher ([Longshot save guide](https://longshot.magicbean.dev/saves/));
on 3.x, the **user** folder that run uses.

When Play first moves a seed's earlier Longshot 3 saves from `user` into a new Longshot 4 profile, it also
copies that seed/account's manual marks and skips once. The two sets are independent afterwards; changing a
mark in the profile does not change the earlier `user` record. An already-open tracker follows the new saves
and their copied marks without restarting Clawshot.

Finished slots are `slot_00` through `slot_99` under `profile/saves/save/<uid>/` on Longshot 4 or
`user/save/<uid>/` on Longshot 3.x. Neither `save-work` nor `modstore` is a save slot; the tracker skips
both. On Longshot 4.0.0, a player saved and continued a new seed and the tracker followed the tested chests
(2026-12-06, a Clawshot test build, not the published 0.3.8 download). Moving Longshot 3 saves,
settings, manual marks and skips to the profile was tested by automated runs, not played by hand.
Linux Play and its profile-tracking workflow remain unplayed.
During development on Longshot 4.1.0, a player reported that pressing **Play** on a different seed
switched Tracker, Checks and the OBS preview to it. The player reported that both app checks
worked as expected. With reopening on, Clawshot restarted on Tracker with the chosen seed, save
folder and slot. The player confirmed that **Open checks** and **Hide finished areas** were both
still ticked after the restart. This was an app visit on 17 December with saves prepared for this check,
not a playthrough or a live stream. The earlier checks of Dampé’s shuffled dig prize,
Medigoron’s full-wallet purchase and the castle quest text after skipping the owl introduction
on 4.1.0 with game version 1.1.1 did not check tracking.
Separately, seven short checks on Windows, Longshot 4.3.1 and game 1.1.1 used prepared, edited saves
on 23 December. A whole seed on 4.3.1 has not been played, and Longshot 4.2 has not been tried.

For an emulator, choose this game's save folder (containing `slot_NN`), or its enclosing
user/save folder. Nested user-ID/title-ID folders are searched. Multiple profiles can contain
identically named slots: use the full listed slot path to distinguish them. Back up your normal
emulator saves before starting a randomizer; the tracker does not isolate or repair them.

A save does not reliably identify its seed. The tracker reports any mismatch it can establish,
but **cannot certify that a vanilla/older save belongs to this seed**. Confirm the game is loading
only the intended seed and select its matching save folder; a warning is not permission to ignore
this. Never use similar inventory or check counts as seed-identity proof.

## Spoilers

Default mode does not return an unvisited location's reward or shuffled entrance connection.
**Show locations and entrances (spoilers)** requires confirmation and then reveals the seed's
location list/rewards and, for a paired-entrance seed, its reciprocal front-mouth map on Checks.
Dungeon checks keep their real dungeon names; the map separately names their current mouths and
native blue-warp landings. It does not infer discovered routes from saves.
Turn it off to return to spoiler-free tracking. The spoiler log, play note and screenshots of revealed
locations/routes must not be shared with players avoiding spoilers. OBS never receives entrance
connections and is always location-spoiler-free, even while the app tab's spoiler mode is on.

A paired seed needs its actual seed number and complete versioned map to reconstruct in-logic.
Missing, incompatible or altered map metadata disables in-logic with a reason; inventory tracking
continues. [Experimental setting and play boundary](settings.md#dungeon-entrances-experimental).
Forest's native blue-warp landing is Kokiri Forest in paired and entrances-off logic; the game's warp
is unchanged, and the exact landing hasn't been checked in play.
Use a complete, unmodified supported game dump. Clawshot refuses a swap if it detects unsupported Forest or Fire doorway data,
but other changes can still leave an entrance broken even if the seed generates.

## OBS Browser Source

1. Set up the tracker, open **App settings → OBS** and keep Clawshot running.
2. Choose **OBS item labels**, **OBS columns** (Auto or 1–8), **OBS dungeon names**,
   **Transparent OBS background** and, under **OBS shows**, the sections to show, then **Copy URL**.
   These OBS-only controls do not change the in-app tracker layout.
3. In OBS add a **Browser Source** and use that URL. Sections stack vertically in a narrow block.
   The default view has no item labels: about 260 pixels wide and under 1000 tall with dungeon keys,
   the collection line, items, and stones and medallions, so it fits beside a 1080p game. With item
   labels it is about 340 wide and 1850 tall. Text fallbacks can increase height. The OBS view never
   shows warnings: check save/seed warnings in the app's Tracker tab.
   The surface has no controls and follows the same seed/save/slot as the app tracker.
4. Disable OBS's shutdown-when-not-visible option if you want continuous refresh while hidden.

The OBS link is private and read-only. Its port, token and appearance choices live in `obs.json`
beside Clawshot's folder preferences, outside the app, so restarting, updating or choosing another
seed does not replace it. Do not publish the link or paste it into a public chat.

By default, after a restart OBS says **Choose a seed in the app** until you use **Select and track**,
**Play** or **Track seed**.
Turn on **App settings → Startup → Reopen my last seed when Clawshot starts** to start on Tracker and have Tracker, Checks and OBS
follow the last seed you tracked, with the same save folder and slot choice. **Newest saved slot**
still follows the newest save. Spoilers stay off and Seed settings starts on **Recommended**.
If Clawshot can't reopen the seed, Tracker tells you once and OBS waits for you to choose a seed.
Clawshot keeps these choices in `tracker.json` beside your folder preferences. Turning the option
off forgets the seed and save selection for next time, not your Checks choices.

Clawshot binds only `127.0.0.1`. The OBS link can read the saved inventory view and its local icons,
not change settings, choose files, generate, open folders or play. The main app keeps its separate
per-run token. OBS makes no external requests and never starts the app's
[update check](ui.md#update-check). OBS must run on the same computer.

If the OBS port is busy, choose another **OBS port**, **Retry OBS link** after closing the app
using it, or **Use temporary link**. A temporary link lasts until you switch back to the stable
link or close Clawshot. Changing the saved port or choosing **Reset OBS link…** deliberately
changes the URL: copy it into OBS again. Other Clawshot windows cannot silently take over the
first window's stable link.

Keep Clawshot running. If OBS tried to open its page while Clawshot was closed, refresh that
Browser Source after opening Clawshot; keep the same URL.

The URL fragment defaults to
`labels=0&icons=1&transparent=0&names=short&sections=dungeons,collection,items,rewards`; `labels=1`
asks for labelled cells. `columns` accepts whole numbers 1–8; missing/invalid values (the app's
**Auto**) use six without labels and four with them. Copy the updated URL into OBS after changing
controls. Cells have a faint outline and no tile behind them. A held item is bright, a missing one is
dimmed; no caption says "held" or "not held". Captions appear only for tiers and counts (with labels)
and as badges without labels: top-left for upgrade tiers, bottom-right for counts (bottles, ammo,
rupees or magic capacity). Dashed cells and `?` mean the save could not show that field. Before the
first save every item is simply dimmed, under one short "No save yet" line. Names and the full state
remain available as tooltips and accessible labels. Without a usable item icon, text stays visible
even with labels off.

Compact quest cells use flat CSS, not game art: songs are `ZL`, `Ep`, `Sa`, `Su`, `SoT`, `SoS`,
`Min`, `Bol`, `Ser`, `Req`, `Noc`, `Pre`, `Scr`; stones are `Kok`, `Gor`, `Zor`.
Medallions are circles: forest green, fire red, water blue, shadow purple, spirit orange,
light yellow. Missing holdings use the same grey-out. Full names remain in tooltips and accessible
labels. Single-tier entries never display a tier number, in either the tab or OBS.

Without labels, OBS hides the heading, the section titles and warning paragraphs. Normal following
needs no status line; waiting/unavailable states show one short line, and a single missed update
changes nothing (after three in a row it says "Tracker connection lost"). The app keeps its status and
warnings on the Tracker tab and the check list on the Checks tab.

Each dungeon row shows only the items that dungeon has in this seed: no boss key at the Deku Tree,
no small-key cell where the seed holds none, no map or compass where there is none; an empty slot
keeps the columns lined up. `names` sets the dungeon names: `short` (the default: Deku, Dodongo,
Jabu, Forest, Fire, Water, Shadow, Spirit, Well, Ice, GTG, Ganon, Fortress), `full`, or `none` to
hide them; any other value is `short`, and the full name stays in the tooltip. The small-key badge
(bottom right) is **held**, available to spend, and shows only when it is not zero; the corner
number at the bottom left is **found / seed total**, including spent keys. Other icons are greyed
out when missing. Hover for the full description; unknown flags show `?`. With icons disabled or
unavailable, each indicator uses its name and saved value instead. Collection counts stay visible
with item labels off.

`sections` accepts comma-separated `dungeons`, `collection` (hearts, pieces, tokens and Skulltula
checks), `items`, `songs`, `rewards` (stones and medallions) and `areas` (**Checks by area**, a
spoiler-free count per area). `quest`, from older URLs, means collection, songs and rewards. Missing,
empty or any unknown section value shows the defaults (`dungeons,collection,items,rewards`); songs add
about 120 pixels without labels, and Checks by area is off unless asked for. The original order is
kept, not the order typed in the URL. Clearing the last section checkbox restores the defaults; the
app tab always keeps every group.

### Two browser sources for a 1080p stream

1. Leave **OBS item labels** off and **Local item icons** on.
2. Under **OBS shows** check only **Dungeon keys**, **Copy URL**, and use it for the first Browser
   Source (`sections=dungeons`).
3. Check only **Collection**, **Items**, **Songs** and **Stones & medallions**, copy that URL, and use it
   for the second source. Place the sources side by side; both follow the same seed/save.

Start each source at **290×1080**. Increase columns if text fallbacks make a part taller.
Changing checkboxes updates the copied URL, not URLs already configured in OBS; paste each new URL
into its corresponding source.


## Local icons and fallback

No game art or fonts are included. Icons are decoded at runtime from **your own** checked Game
dump (`UI/Tex/Icon/*.bntx.zs`), including `.nup` and `.nx` inputs and a separately chosen update
(its copy of an icon wins), using the optional UI texture decoder.
The optional `ui` extra includes [texture2ddecoder 1.0.6](https://pypi.org/project/texture2ddecoder/1.0.6/)
([MIT licence](https://github.com/K0lb3/texture2ddecoder/blob/master/LICENSE)); compatible wheels exist
for Windows, Linux and macOS. Use `uv run --extra ui python -m clawshot.ui` from source.
Windows's starter installs the extra; the current Linux/macOS starter omits it and uses text fallback
unless you install the extra yourself. Dependency installation may need internet; the tracker and icon
extraction make no network requests (the app's only one is its opt-in [update check](ui.md#update-check)).
Linux/macOS icon execution is not certified here.

Decoded PNGs are private game-derived data, never shipped in this repository or a seed pack.
Cache folders: Windows `%LOCALAPPDATA%/Clawshot/Cache/icons`; macOS
`~/Library/Caches/Clawshot/icons`; Linux `$XDG_CACHE_HOME/clawshot/icons` (default `~/.cache/clawshot/icons`).
Do not share them. Filenames include the source icon's hash; changing the dump or its update invalidates that icon.
Small keys, boss keys, maps and compasses use the game's `Item_Dungeon_*` icon files through
the same decoder/cache. Songs, stones and medallions have no file in `UI/Tex/Icon`: labelled views
use text, and compact OBS uses the CSS quest chips described above.
If a dump, decoder or texture is unavailable, the same view still works; uncheck **Local item icons**
to force text/CSS.
All fonts are installed system fonts.

## Safe headless operation

`uv run python -m clawshot.ui --no-open` prints a token URL without opening any window or dialog.
Paste paths to track saves; Browse/Open/Play remain disabled. The standalone OBS view is also
available in this mode. The tracker never starts a game, writes a save, or changes seed contents;
it writes only its manual-marks file and its tracker preferences file in the preferences folder.

The automated evidence uses synthetic saves, read-only copies of real saves and headless browser
captures. Those checks do not prove in-game pickup/update behavior; the maintainers' in-game
Longshot checklist is in `plans/rounds/r14-tracker.md`.
