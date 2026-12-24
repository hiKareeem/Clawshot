# Adult Link's first visit to Goron City

**Played once on 23 December 2026, Windows, Longshot 4.3.1, game 1.1.1.** The first-visit scene is
recorded in the save; the tester also reported seeing the Goron rolling, without identifying the visit.
Stopping him, the reward and the child's later introduction remain untried.
Base `ae01d560dead9568befd1420af9fcf229ecf2361`.

## Release note

- In new seeds, if you first enter Goron City as an adult from Death Mountain Trail, the Rolling Goron's
  scene starts without a second trip. Child Link still gets the city introduction.

## Decision and scope

On 21 December 2026, Kareem chose an automatic fix for every new seed: “Yeah, it's a fix, so always on please”.
He accepted either playing both scenes or skipping the city introduction as an adult. The orchestrator chose
the latter. No switch, preset change, logic change, gift or automatic stop. Old seed folders are unchanged.
See [the player guide](../../docs/settings.md).

The report concerns the main entrance before child Link has seen the city. The player saw the introduction,
then had to leave and come back for the Rolling Goron scene. **Inference:** when both requests are due,
the game chooses the first-visit event ahead of the extra adult event. The dispatch priority is not proven
from the files. The repair works inside the former; it does not depend on forcing the engine's choice.

## File evidence (1.1.1)

- `MountainTrail_GoronCitySide` in both static Trail placements requests `GoronCity_InitDemo_Arrive` while
  `HavePlayedEvent.Dm_Goron_0000` is clear. The additional event is `SageOfFire_CityIn` when
  `GoronCity_Adult_InitDemo` holds. That expression means not childhood and not already seen the adult scene.
  Both histories are saved, initially false, reset type 8. They are not interchangeable.
- In `Dm_SY_BancChangeArrive`, the native first visit participates at Event12, plays the card at Event30 and
  calls `Get_StoneOfFire_ArriveCity` at Event34. The new start copies participation and the age and history
  tests of `GoronCity_Arrive` (Event33 and Event169). Child Link keeps Event30 → Event34 whether or not the
  adult has visited. With the card seen, the ordinary Trail request and adult extra request still apply.
- An adult who has not seen the scene takes the native Event32 transition. `SageOfFire_CityIn` itself writes
  its played history at Event329 and progresses `SageOfFire` to `StopDaruniaJr` at Event4. No substitute flag
  writes or quest step. If the card is still due on another adult visit, use the exact Trail camera call
  (Event110 of `Dm_SY_BancChangeArrive_GoronCity_01`), not the card, the child quest or a scene replay.
- Both `GoronCity` LocationArea actors (adult `16496267000312077599`, child `4879707948683269651`) require
  the card history positively, checked lazily. Leaving it false keeps this place-name trigger inactive until
  child Link sees the card. Whether any other UI shows the name is unplayed. Setting the history just to
  show a label would consume the child's visit and also affect `Npc_Goron_008_Child` Event102.
- Both Lost Woods routes already skip the card. Their separate adult request also requires the opened wall;
  their own arrival sets the Woods origin before using the same Event32. Neither that transition nor the
  before/after cameras are rewritten. The Crater road requests neither card nor scene; out of scope.

Only the first-visit entry gains a new start and the camera subflow reference. Its `GameAnalyzedEventInfo`
row keeps the card and child quest and gains the existing adult scene as a child event. The camera is local.
No new registrations, placements, save fields or resource formulas. The common writer handles allocation.

## Qualification, 22 December

At `132da05ed862cef44c90d9da0e79a015088fb21c` both focused Ruff checks passed. 19 synthetic tests
passed (arrival order, changed native inputs and the writer registry). Five native cases passed: the
two arrival tests and the three shared flow/table profiles. They covered the unmodified Woods requests
for both ages, child-first and child-after-adult, first and later adult paths, exact allocation, and
survival alongside King Zora, Master Sword, scene handoffs and Fortress. Door story has no direct file
overlap. No full suite, sweep, boot or gameplay was run for this qualification.

An isolated composition check with the private entrance code at `2a8c4a81` preserved the arrival graph
and analysis rows in both writer orders. Paired identity and swap kept eight shared-flow aliases each;
the swap exercised six overlapping entrance files. The walking roads kept twelve aliases and all eight
physical handoffs. This used source archives and native resources, not a staged packet.

### New-seed output

Generated seed number 7 with defaults from each pinned archive (0.3.16). Both passed the search with
25 spheres. Same inventory of 151 files, including 149 RomFS resources. Whole trees compared byte for
byte without normalization: **148 identical**, including `spoiler.json` and `play-note.md`. Only:

| File under `romfs/` | Base bytes | Fixed bytes |
|---|---:|---:|
| `Event/EventFlow/Dm_SY_BancChangeArrive.bfevfl.zs` | 27,033 | 27,147 |
| `RSDB/GameAnalyzedEventInfo.Product.111.rstbl.byml.zs` | 52,633 | 52,634 |
| `System/Resource/ResourceSizeTable.Product.111.Nin_Ounce_NVN2.rsizetable.zs` | 1,376,522 | 1,376,536 |

Separately compared the decoded graph by event name and the analysis table against the fix applied
to the base outputs. The entire decoded size table matched after just two increases: arrival
177,968 → 178,416 and analysis 262,248 → 262,280. No seed metadata differences.

## Fire Temple already completed

**File and native code evidence, not a played claim.** Bolero can bypass the city. With both histories
clear, adult Link can therefore reach this first visit with `Step_SageOfFire` already `Complete`. This
does not make the scene itself new: in the unmodified game a later Trail visit after the card still
qualifies for the extra scene, as do both Woods requests when the wall is open. Neither expression
tests the quest step. The first adult Trail visit now reaches the same scene without needing that
second visit. The Crater request is still separate.

In the supported 1.1.1 game, Event4 asks for a specific step, `StopDaruniaJr`, rather than advancing
to the next step. The challenge actor passes `IsIgnoreCompletedChallenge` to the action separately
from the option controlling progress notifications. Tracing the native action showed that when this
argument is true, as it is here, the action looks up the named quest and skips the request if its
current step is `Complete`. The normal step submission path also rejects a completed quest before
it can queue a change.

So Event4 cannot roll this completed quest back. This does not establish protection for an unfinished
late step, suppress the movie or its history, or settle the visible NPC state after completion.
The native test evaluates the actual completion and entry expressions and pins Event4's operation,
step and guard; it does not execute the engine. No product change or new packet for this case.

After review, all seven production event-registration recipes explicitly require the writer.
All seven passed, as did both native arrival cases with the completed-quest assertions and both
focused Ruff checks. The test and evidence changes leave the original code and play packet intact.

## Play boundary

The original three-minute plan was adult Link, both histories clear, walking in from Death Mountain Trail,
looking for the scene and a rolling Goron, and noting whether the place name appeared. Check the runtime
loads and saved histories separately. A boot or a changed flag alone does not show movement. The played
result below does not establish every repeat order, child order, other roads or stopping the Goron.

## Played results, 23 December 2026

A community tester used a prepared, edited save on Windows, Longshot 4.3.1 and game 1.1.1. The seed
was built from `d378f6814aa73bbea97bddd6c111665deaf3acfa`. The tester initially said **“good here too”**.
A later relayed answer confirms that the tester **saw the Goron rolling**, but does not establish whether
that sighting was on the first visit, the return or both.

Reading the saves separately shows that the adult scene had played and the quest had reached
`StopDaruniaJr` after the **first** walk into the city from Death Mountain Trail, before the tester
left and returned once. The child's city-introduction history was still clear. The scene-on-first-entry
evidence comes from these saves; it is not a claim that the tester watched him roll on that first entry
without leaving.

Stopping him, the reward, the child's later introduction and arrival after completing the Fire Temple
were not tried. The return once is not coverage of all repeat orders, other entrances or a whole seed.
Older seed folders keep their previous first-visit behaviour.
