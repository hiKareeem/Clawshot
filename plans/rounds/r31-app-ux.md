# Round 31: put the seed before setup

**Approved in stages.** Kareem asked to stop opening on one-time setup, separate app preferences from seed choices,
and let one selection in My seeds drive Tracker and OBS. The player instructions are
in [Using the app](../../docs/ui.md) and [Tracker](../../docs/tracker.md).

## What a player would see

Keep five tabs, in this order:

1. **Seed settings.** Start here once the game files are set up. Start with Recommended, a random number and
   a new output folder. Put Share settings first, with Apply, the copy actions and any error beside the string.
   Keep the separate action for an older version. Enter a shared seed still sets both the number and the choices.
   Below presets, keep the shuffle cards, rows and help. Close Excluded locations, Starting inventory and
   Advanced by default. Show what changed on each closed heading and open the right one on an error.
2. **My seeds.** Select a seed you’ve made once to follow it in Tracker, Checks and OBS. Stay on the list and show
   which run is being followed. Moving focus, opening a folder or reading a note must not switch runs. If the
   files no longer match, explain why and leave the previous run alone. Never launch a game just by selecting.
3. **Tracker.** Show the save slot, any warning and the keys table first. Keep direct links to Tracker & saves
   and OBS. Say whether a player needs to select a seed, save for the first time or wait for a complete save.
4. **Checks.** Keep the area columns, filters, supplies, marks, skips and side details. With no seed, offer
   My seeds, another folder or a new seed instead of an empty set of filters. Remembered choices stay here.
5. **App settings.** Game files holds the dump, separate update and optional Play setup. Tracker & saves holds
   the manual folders, icons and spoiler choice. OBS holds appearance, the private link and connection controls.
   Startup holds update checks and the off-by-default choice to reopen the last tracked seed.

On first start, keep the update question, then show Game files. Check the dump and offer **Go to seed settings**,
not a shortcut past the choices. A small labelled light in the tab band opens Game files. Green means the game
files passed the check, not that Play is available. Only Play needs Hookshot or Longshot. Never block an existing
seed just because its original dump moved.

**Put Generate across the top of Seed settings.** Keep the number, Random, folder, Browse and Generate
above the focused help. Keep keyboard access short. Show stages and Cancel while working, then the new seed
and its Play target before Make another seed. Don't change tabs when a background run finishes. Keep Q/E outside
editors, and don't let a parked pointer change the help while the player moves with the keyboard.

A newly selected seed starts with its own saves, newest slot and spoilers off. Keep manual folder tracking and a
way back to the selected seed. Do not put the seed name, warnings or location details on stream. The private OBS
link stays the same when switching runs.

## Kareem’s decisions, 15 December

**Making a seed does not change what Tracker, Checks and OBS follow. Select and track and Play do.**
**When reopening is on and succeeds, start on Tracker.** Kareem chose the reading strip for help
and dungeon keys beside inventory on Tracker.

Kareem found “finished” sounded like a completed playthrough. Proposed wording, **provisional until reviewed**:

| Previous | Proposed |
|---|---|
| Select a finished seed to follow it in Tracker, Checks and OBS. | Select a seed you’ve made to follow it in Tracker, Checks and OBS. |
| finished seeds / finished runs | your seeds |
| view a finished seed | view a seed you’ve made |
| Move the finished seed into your new output folder. | Move the new seed into your output folder. |
| Seed ready / Seed [number] is ready | Seed created / Created seed [number] |
| No completed seed is available | Choose a seed in My seeds first. |
| Ready to play. Your current settings are unchanged. | Seed files verified. Your current settings are unchanged. |
| View seed | Select and track |

## What the pictures show

At 1280 × 720 the keys table began 894 pixels from the top, below the entire first screen. In the static example
it began at 184 pixels. The current app already brings a failed import alert into view, but leaves the string
several screens away. The example shows the field and the error together. These are layout measurements, not
player timings or proof of a working switch between runs.

The separate review packet contains the full index in `shots/index.html`. Examples inspected include
`shots/1280x720/first-consent.png`, `shots/1280x720/game-empty.png`, `shots/1280x720/chooser-native.png`,
`shots/1280x720/string-error.png`, `shots/1280x720/string-return.png`, `shots/1280x720/job-succeeded.png`,
`shots/1200x2000/library.png`, `shots/1280x720/tracker.png` and `shots/1920x1080/checks.png`.
The comparisons are `mock/compare-1200x2000.html`, `mock/compare-1280x720.html` and `mock/compare-1920x1080.html`.
They use headless Chromium, temporary profiles and invented examples. Progress, save contents and game detection
were supplied to the screens, not obtained by generating or playing a seed.

## App changes

These were automated layout comparisons before the [17 December app check](#played-results).
They used invented examples in headless Chromium at 1200 × 2000, 1280 × 720 and 1920 × 1080.
The player reviewed the layouts, not a live run of the app. These comparisons did not cover
a game, native file dialogs or clipboard actions.

1. **Share settings** comes first. Apply and older-version refusals keep the text and reason together;
   a preset conflict appears with its report. Compare `slice-1/index.html` (one minute).

2. **Excluded locations, Starting inventory and Advanced** show counts when closed. A refused edit opens
   its group. Long choices get a full row. Compare `slice-2/index.html` (one minute).

**Paste wording** (requested after the first comparison): unreadable text asks the player to paste the whole
string again. Older versions name the version and the separate action for reusing only the settings.

**My seeds** has its own tab. Play and the launch target come before sharing and spoilers. Viewing a seed
leaves the next draft alone. Compare `slice-3/index.html` (one minute).

**Tracker** opens on saved progress. Keep Slot beside it. The folder and spoiler choices, OBS setup and
startup preferences are in **App settings**. Empty Checks no longer offers mark removal. Compare
`slice-5/index.html` (one minute).

**Game files** lives in App settings. The labelled light reports the dump check, not whether Play is set up.
A first start leads to setup, a configured start to Seed settings and a successful requested reopen to Tracker.
Number errors now ask for a whole number. Compare `slice-4/index.html` (two minutes).

The supplied Checks browser test initially could not collect after its remembered age moved. With the
updated fixture, the browser and supply-word checks cover the same filter again.

**If the game files moved**, Generate explains the failed check and leads straight to Game files. My seeds
explains that only making another seed needs the dump. Play can still use a detected runtime. Tab after
App settings reaches the light; Enter opens Game files. Compare `slice-4b/index.html` (one minute).

**Select and track** and **Play** switch Tracker, Checks and OBS together. Making a seed alone leaves them
alone. A refused Play leaves the previous seed in place. A focused row now describes both actions for that
seed instead of explaining Find seeds. Compare `slice-6/index.html` (two minutes).

### Changes outside the page

- `app/play.py` points launcher errors to **Game files**, now inside App settings; launch rules are unchanged.
- `app/schema.py` gives paste recovery and whole-number wording only. No setting value, default, order or share-string byte changes.
- `app/preset_words.py` names the version that made an older string and explains **Use these settings in this version**.
- `app/jobs.py` explains the seed number limit without referring to JavaScript.
- `ui/release.py` directs new players to **App settings → Game files** in the unpacking instructions.
- `ui/server.py` gives whole-number guidance and joins explicit selection or successful Play to tracking, not generation.
- `ui/tracker.py` lets that action reject unreadable or mismatched seed files before a save is read or tracking changes.

The first **Tracker** example used invented check names absent from the world list. It now uses four supported
names for invented rewards. The warning still applies to unrecognized locations; it was not hidden or restyled.

The compatibility test exported **Defaults** and **Recommended** on main (`fd03e78b`) and used the app
to read and write each on `dd496c8b`: all 19 and 95 bytes respectively matched. The ordered setting
schema, preset order and default settings matched as well. This checks settings, not a seed build.

### Help layout — reading strip chosen

**Kareem chose A, a reading strip.** Put the seed number, output folder and Generate across the top.
Keep a short explanation below the list. Read more or F1 opens the full explanation; Esc returns to the row.
Tracker can put inventory beside keys at 1280 × 720. Check details still open at the side. The cost is one
extra action to read long text and less list height while reading it.

**B, a narrower panel**, keeps Generate above the full explanation until the player hides the panel. More
rows fit vertically but less fits across, and short explanations still leave empty space. Both keep cautions,
unavailable reasons and refusals at the point of choice. Compare `help-layout/index.html` (three minutes).
The examples are static. Kareem chose the reading strip and two columns on Tracker and Checks.

**7a. Seed settings** now keeps the number, output and Generate above the list, with stages, cancellation
and the created seed on the same tab. Read more or F1 opens help; Esc returns to the row. Compare
`slice-7a/index.html` (two minutes), including `focus.png`, `long.png`, `reason.png`, `refusal.png`,
`running.png` and `succeeded.png`. The simultaneous caution and reason use an invented caution. Headless
only; no player check of the build, real generation or game run.

**7b. Tracker** shows keys beside inventory from 1100 pixels wide. Below that, keys come first in a
single column. Warnings can wrap across the top. Compare `slice-7b/index.html` (one minute), especially
`progress.png`, `warning.png` and `waiting.png`. The extra `stacked.png` example shows 1099 pixels.
The warning was invented for the earlier comparisons. The [17 December app check](#played-results)
did not cover each layout separately, a live OBS Studio session or in-game tracking.

**7c. Checks — decision, 16 December.** Kareem chose two columns of whole areas: “Two columns I think looks better.”
Players can compare checks across areas and fold any area without losing the filters or counts.
The two columns stay at 1920 pixels and stack when space is tight. Point or move to a check for directions.
**Check details** or **F1** opens details beside the list at 1100 pixels or wider, below it otherwise.
**Esc** returns to the check. Compare the three window sizes at `slice-7c/index.html`.

**Rejected alternative: area picker.** Choosing an area on the left would show only that area’s checks
on the right. This was a static mock with invented data, not a second mode in the app.

![Rejected Checks mock: area names and counts on the left, only the selected area’s checks on the right](r31-app-ux-rejected-picker.png)

**7d. Full help** keeps the setting name and the value on the row in view when scrolling, including
a draft that needs fixing. Long free-form values are shortened in the heading, not in the editor.
Compare `slice-7d/index.html`, especially `long.png` and `changed.png` (one minute). Headless only;
no player or game check of the pinned heading.

### Review corrections and hand check

While reading a check, moving the mouse over another row or opening the side panel under a parked
pointer must not change which check **Esc** returns to or **Enter** marks. Moving focus to another
check with the keyboard changes both the open details and the **Esc** destination to that check.
See `review/reading-keyboard.png` for the headless example. **F1** from a filter or tab returns there.
Folding or filtering away a check clears its directions and details. The long-help
example in the browser test uses invented text, independent of the length of the shipped instructions.
Headless pictures: `review/reading-parked.png`, `review/reading-hover.png`, `review/hidden-fold.png`,
`review/hidden-filter.png` and `review/synthetic-long-help.png`.

The following was the plan before the [app check on 17 December](#played-results).

**Unproven: a real Play launch and switch.** This is more than a layout change. Play sends the launcher,
seed folder and expected seed identity (`game`, `output`, `expected`). Before launching, the app checks
the seed for tracking and verifies its manifest. A successful Play or Select and track switches Tracker,
Checks and OBS to that seed. Generating alone does not. A stand-in launcher and a local OBS request
are not a real launch or a live OBS client.

**Kareem’s hand check — two minutes, existing seeds only.**

1. Start the app. In **My seeds**, use **Select and track** on one seed. Choose another with a different
   number and an existing save. Check the Play target, then press **Play** on that second row, without
   selecting it first.
2. Confirm the game opens. Return to the app: **Tracker** must show the second seed’s number and saved
   inventory, and **Checks** must show that same number and its progress. Neither should require another
   selection. Stop and report a refusal, the wrong run, or either tab still following the first seed.

## Played results

**Play switches the tracked seed · 17 December 2026 · Longshot 4.1.0 · `891446a9` (after `f3dee6a3`).**
The player pressed Play on another sample seed without selecting it first. The game opened.
The player reported that the switch to that seed in Tracker, Checks and the OBS preview
worked as expected. The report covered this and the [restart check](r31-app-remember.md#played-results)
together: “App: everything worked as expected, no issues, much more intuitive.”

The player closed the game without loading a save. This was not a playthrough, a live stream
or a separate confirmation of every screen size and keyboard action.
