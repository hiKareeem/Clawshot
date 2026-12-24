# Local UI

Download the **Clawshot-\<version\>.zip** attached to a UI test release (not the generic source zip).
Unzip the whole Clawshot folder, then double-click **Clawshot.bat** on Windows.
Linux uses executable **clawshot.sh**. **macOS is untested:** the first time, right-click
**Clawshot.command** and choose **Open** because the download is unsigned; later, double-click it.
The wrapper runs clawshot.sh from the extracted app folder.
Keep its terminal open while playing with the menu. Nothing requires administrator access.

The starter first uses uv already on your PATH or in the app's `.tools` folder. If missing, it
announces a one-time download of pinned uv 0.13.7 from its official GitHub release, checks the
embedded SHA-256 before extracting/executing, and keeps it inside `.tools`. It changes no PATH,
profile or system install. If Windows briefly blocks the move into place, Clawshot tries again
without downloading a second copy. No internet or a blocked download gives the manual release link.
Dependencies come from `uv.lock` with `--frozen --no-dev`; Windows also selects the optional UI extra.
The first start may also fetch Python and these dependencies; it never fetches a game. These starter
downloads are separate from the app's opt-in [update check](#update-check), which installs nothing.

Optional terminal commands for a source checkout:

```sh
uv run python -m clawshot.ui                  # browser, when the optional UI extra is absent
uv run --extra ui python -m clawshot.ui       # pywebview app window
uv run python -m clawshot.ui --no-open        # print a local URL; no window, browser or native dialogs
```

Python 3.12+, no JavaScript build step. The optional `ui` extra includes pywebview (BSD-3-Clause)
and texture2ddecoder (MIT) for [local tracker icons](tracker.md#local-icons-and-fallback).
The page, scripts and styles are local; no external site is contacted just to show them.
The always-visible **GitHub** and **Discord** links in the header open in your browser only when
clicked, on the main screens and Tracker, never the OBS view. The opt-in [update check](#update-check)
contacts GitHub only after you say Yes. A pywebview window needs its platform web engine
(WebView2 on Windows; native WebKit on macOS; an appropriate system GTK/WebKit installation on Linux).
The browser route needs no pywebview dependency.
The browser's click-only Browse dialogs use standard-library tkinter, opened over the browser
window, on Windows and Linux, and the system chooser through `osascript` on macOS; if neither is
available, paste a path instead. No Qt/PySide dependency is added by Clawshot.

Keep the terminal running. Ctrl+C stops the server and cancels generation. Closing a browser tab
alone does not stop the server; closing the pywebview window does. A game already launched is not
terminated by UI shutdown. `--no-open` **disables Browse, Open seed folder, emulator copying and Play**,
including their HTTP endpoints. Normal sessions enable them; Play also requires Windows or Linux.

## Using it

On a fresh page, Recommended and a random seed are already selected, with a new output under
Documents. First time: after the update question, choose **App settings → Game files**, check the dump and
open **Seed settings**. Next time Clawshot opens there, or on **Tracker** if you asked to reopen a seed and
it opened. Click the status light to return to Game files. **Game verified** means the dump passed, not that
Play is set up. Choose **Generate seed** at the top of Seed settings when ready; no settings changes or Hookshot/Longshot installation are required. Checked input paths are remembered in your user configuration.
Saved folders live in `%APPDATA%/Clawshot/paths.json` on Windows, `~/Library/Application Support/Clawshot/paths.json`
on macOS, and `$XDG_CONFIG_HOME/clawshot/paths.json` (or `~/.config/clawshot/paths.json`) on Linux.
The game folder is saved as `game`; a folder an older Clawshot saved as `hookshot` is read as the game folder.

- **App settings → Game files:** your own romfs folder, `.nup` or `.nx` is the only required input. A Hookshot or Longshot folder
  is optional and needed only for Play; emulator players can skip it. Choose one of:
  - for **Longshot 4 (Launcher 2)**, the launcher's program folder or its data folder: by default
    `%LOCALAPPDATA%\Longshot\data` on Windows, `Longshot/data` beside the portable launcher, or
    `~/.local/share/longshot` on Linux ([Longshot folder guide](https://longshot.magicbean.dev/saves/#where-the-files-go)).
    On Linux you can also choose the `launcher` folder containing `library.json`. With no custom data folder,
    Clawshot looks beside `launcher` for `versions` and `profiles`. If neither folder is there, it
    looks inside `launcher` instead. Don't choose a folder inside `versions`.
    Clawshot plays the Longshot 4 version your current launcher profile uses, or the launcher's default version when the profile names none. If that version is not built, Clawshot says so and does not switch to another one.
    If Clawshot asks for a plain game copy:
    In the Longshot Launcher, make a profile with no mods, choose this Longshot version for it, press Play once, close the game, keep that profile selected, then check again.
    A seed never uses your launcher profile's extra mods, including the speedrun timer.
    Each Play follows that choice even for a seed already started on another 4.x version; keep your current launcher profile on 4.0.0 to stay there.
    A player used **Play** to start, save and continue on Longshot 4.0.0. During development on
    Longshot 4.1.0, a player reported that pressing **Play** on a different seed switched Tracker,
    Checks and the OBS preview to it. Separate gameplay checks on 4.1.0 with game version 1.1.1
    covered Dampé, Medigoron and the castle quest after skipping the owl introduction.
    Separately, seven short checks on Windows, Longshot 4.3.1 and game 1.1.1 used prepared,
    edited saves on 23 December, not a whole seed. A whole seed on 4.3.1 has not been played,
    and Longshot 4.2 has not been tried.
  - a Hookshot or Longshot 3.x game folder holding `bin` (`bin/hookshot.exe` or `bin/longshot.exe` on
    Windows, `bin/hookshot` or `bin/longshot` on Linux). Selecting a 3.x game folder directly still uses 3.x;
  - a Longshot 3.x launcher folder: the portable program folder or its `LongshotLauncher-data`, the installed
    `%LOCALAPPDATA%\LongshotLauncher` (or its program folder `%LOCALAPPDATA%\Programs\LongshotLauncher`),
    `~/.local/share/longshot/launcher` on Linux, a portable AppImage's `<AppImage>.home`, or a folder of
    builds such as `~/Games/Longshot`. Play prefers an available build marked `default: true` in
    the launcher's `builds.json` (its README, *What it does* / *Design decisions*).
    Without one it uses numeric version order: a release ranks above the same version's RCs;
    unversioned nightlies rank below recognized releases. Picking a build folder pins that build.

  **Detect** shows the runtime's name and version, plus **Longshot 4 profile saves** or, for Hookshot and
  Longshot 3.x, whether the game can load mods. It can fill an empty dump field from a legacy game folder's
  romfs or an adjacent NUP; it does not replace a dump you already chose. Detection only reads files.
  The supported game check is the pack's `check_version`. Read-only input links/junctions resolve to their
  real paths; output folders still refuse links. Paths are displayed in the host OS's form.
  The status line names the version found (Version 1.0.0 is the cart, Version 1.1.1 the supported
  cart + update), also when the files are refused. Tick **Update is a separate folder, .nup or .nx** when
  the update is kept apart from the game: its romfs folder, `.nup` or `.nx` is laid over the dump, both for
  the check and for Generate, and is protected like the dump. Leave it off for an applied romfs, a
  dump folder with `base/` and `updates/`, or a `.nup` or `.nx` that includes the update.
  While a check runs, a "Checking your game files" dialog blocks the page; Cancel (or Esc) drops
  the check's answer, and nothing from it is remembered.

  **Before cleaning up an old Longshot 3 build:** if **Game dump** points inside that build's folder,
  choose another copy of your dump and press **Check** first. In the Longshot Launcher,
  **Versions → Previous launcher files → Clean up** removes old builds and caches, including that dump.
  See [Longshot's migration guide](https://longshot.magicbean.dev/saves/#moving-from-launcher-1x).

- **Seed settings:** Defaults restores generator defaults. Recommended selects Chest, Shop, Gift,
  Scrub and BossHeart, with the remaining generator defaults. Every control and choice comes
  from the app schema. Cards explain what each choice shuffles. See the settings guide for what has been tried in play. Unavailable
  choices remain visible with a reason. **Excluded locations**, **Starting inventory** and **Advanced**
  start closed. Their headings summarize your choices. Click a heading or press Enter to open it.
  Closing a group never clears its values. A refused edit opens the group to show what needs fixing. **Free time travel** under World, off by
  default, is the command line's `--logic free_time_travel=true` with the same settings string
  ([settings](settings.md#door-of-time-and-returning-to-child)). Ineffective dependent settings are
  dimmed, retaining their values for later reactivation. Changes update the versioned share string;
  paste under **Share settings** at the top and press **Apply** to do the reverse. If the string is
  refused, the reason appears beside it and the text stays there for correction. Copy copies it, or selects it with keyboard-copy instructions if
  permission is denied. **Check for new versions at startup** under **App settings → Startup** is an app preference:
  settings strings never include it ([update check](#update-check)).
  **Copy for Discord** (here and under Seed created) copies the same string inside single backticks.
  Discord reads text between two `_` as italics and drops them, which breaks a pasted string; inside
  backticks it stays exact. If you copy the plain string, wrap it in single backticks yourself.
  Paste the whole string into **Apply**, **Use these settings in this version** or **Enter a shared
  seed**. You can leave single backticks, a triple-backtick code block (with or without a language
  name) or matching single or double quotes around it. The same version rules still apply.
- **Generate seed** at the top of **Seed settings**: choose a seed, or Random, and a **new** output folder. The suggestion is
  `Documents/Clawshot/seed-<number>` (including redirected Windows/XDG Documents). Only that
  suggested parent may be created automatically, and only when generation starts. Browse for
  output chooses an existing parent and adds the seed name. Custom parents must already exist.
  Existing seeds are never rewritten. Progress reflects real stage boundaries, not estimated
  percentages within the fill. Cancellation removes only this job's private staging/cache.
  Watch the stages here or change tabs while it runs. The result appears on Seed settings without changing tabs.
- **Result:** Play in a detected mod-capable Hookshot or Longshot, Open seed folder, explicitly open
  **Play note (spoilers)**, or confirm revealing the raw spoiler JSON. Neither opens automatically.
  The read-only **Launches** line beside Play names the selected Longshot launcher profile and version;
  it follows the launcher's current selection, not a profile assumed to be named Clawshot. Change
  the selection in the Longshot Launcher, then return to Clawshot to refresh it.
  Play uses `output/profile/saves` on Longshot 4 or `output/user` on Longshot 3.x and Hookshot, never your
  normal saves. The result shows the save folder and the log path. Changed seed files or a changed Longshot 4
  profile copy are refused without rewriting them; generate into a fresh folder and keep the old saves.
  The log should name the files read from the seed (`mods: <file> <- <path in this seed>`); check the matching
  in-game reward too, since loading files alone does not prove gameplay.
- **My seeds:** your seeds remain available after restarting Clawshot. The default output
  folder and folders opened with Find seeds are remembered in your user configuration folder.
  On the **My seeds** tab, each entry offers **Select and track**, Play, Open folder and **Play note (spoilers)**, with a short hash. Only folders with
  seed information or an older seed/romfs or romfs layout appear; unrelated folders are ignored.
  Older seeds get a calm regeneration message. Newest information files appear first.
  Listing reads only the small information file; Select and track and Play check the seed’s files.
  Both actions switch Tracker, Checks and OBS. Making a new seed leaves all three alone.
  Changed files are refused then, without repairing them. Your seeds do not need the old dump path.
- **Tracker:** saved inventory, tiers and keys held/found per dungeon, with automatic save refresh
  and a compact, control-free OBS view. Default mode hides unvisited location rewards.
  By default, choose a seed again after a restart. To pick up where you left off, turn on
  **Reopen my last seed when Clawshot starts** under **App settings → Startup**. Tracker, Checks and
  OBS follow the last seed you tracked with the same save folder and slot choice. This does not
  start the game or load the seed's settings: **Seed settings** still starts on **Recommended**.
  Checks remembers the age, which checks to show, whether to hide finished areas and which areas
  you folded, even with reopening off. These app preferences aren't part of a settings string.
  [Tracker guide](tracker.md): Play saves, Longshot/emulator save folders, local icons and OBS.

The new output layout is `output/seed/romfs` with the note and spoiler beside romfs. Play shares
the pack's checked launch code. For **Hookshot and Longshot 3.x**, it starts the game in `bin`, never
the folder-root launcher, with `HOS_MODS=output`, `--user output/user`, no `HOS_FS_OVERLAY`, and the game's
update check off. For **Longshot 4**, Play starts the built version's `Longshot.exe`
(Linux: `Longshot` or `Longshot.x86_64`)
with the seed's own profile ([Longshot advanced setup](https://longshot.magicbean.dev/settings/advanced/)).
It checks the build is up to date immediately before starting. If refused:
In the Longshot Launcher, make a profile with no mods, choose this Longshot version for it, press Play once, close the game, keep that profile selected, then check again.
A seed never uses your launcher profile's extra mods, including the speedrun timer.
A version change between the check and start, or a game-requested restart, can still open Longshot's
normal build window; see the [seed-pack guide](seed-pack.md#longshot-4-play).
Clawshot does not start an emulator.

**After a Longshot or graphics driver update:** Play may ask for the plain game to be prepared again.
In the Longshot Launcher, make a profile with no mods, choose this Longshot version for it, press Play once, close the game, keep that profile selected, then check again.
An already-built plain game may only need preparation after an update, not a full rebuild.
Clawshot does not run that preparation for you.

Each new output includes `clawshot-seed.json` with its seed number, settings, file digest,
Clawshot version and supported game build. Play checks this record and the seed contents, not
the old dump path. Saves and logs are outside the hashed seed folder.

On Hookshot and Longshot 3.x, Play copies `option.sav` and `account.sav` only when it creates a seed's `user`
folder. It reads them from the newest `save/<id>/` folder (by modification time) of the user folder your
normal game uses. It also copies `longshot_options.ini` (menu choices and controls) for Longshot 3.x,
which reads it from `--user`. A file already in the seed's folder is never overwritten. A 3.x launcher
uses the same folder for every build: a
portable launcher's `LongshotLauncher-data/user`, an installed one's `%APPDATA%\Longshot`, on Linux
`$XDG_DATA_HOME/longshot` (`~/.local/share/longshot`). A Hookshot game folder: its `user` folder; Hookshot's
`hookshot_options.ini` stays in its game folder and needs no copy. A Longshot game folder chosen directly: `user` in it
on Windows, `~/.local/share/longshot` on Linux, with `longshot_options.ini` from beside the game. Camera speed, Invert
Jump, ocarina controls and Longshot's menu settings therefore carry over if those files exist. Existing seed
users/options are kept unchanged; `slot_NN` progress is never copied. Missing source files are skipped and named in
Play's result.

**Longshot 4:** the first Play copies the verified RomFS into `output/profile/mods/seed/romfs` and
explicitly enables only this seed as a local mod. Play checks that copy each time; it does not repair it.
On first Play, settings are copied from your current Longshot profile. If this seed already has earlier
progress in `output/user/save`, Play copies those seed saves once and leaves the originals alone. Their manual
tracker marks and skips are copied at the same time, then kept separate from the earlier records. For a new
seed, it copies only `option.sav` and `account.sav` when present, never ordinary progress. Later Plays refresh
only the keys needed to select the build, keeping the seed's saves, game settings, appearance and mod list.
Once the seed has moved to Longshot 4, Play on 3.x or Hookshot refuses. Going back deliberately means
backing up and deleting this seed's `profile` folder yourself, including the Longshot 4 saves; its earlier
`user` folder is unchanged.

**Copy to my emulator** asks for your emulator's mod folder for this game once and remembers it.
Back up your normal emulator saves before confirming. The copy is real files in
`Clawshot-seed-<number>/romfs`; an existing copy is never overwritten, even for different settings
with the same number. Enable only this seed in your emulator. Clawshot never starts the emulator.
If the tested Eden/Lichii game folder exists, it is offered as an explicit choice, not assumed.
Other emulators use only the folder picker. Copying is disabled in `--no-open`.

Before Play, quit any running game and wait for any Longshot start or build to finish. Clawshot checks
for running games and the Longshot 4 frontend before preparing saves or starting another process. The
Longshot Launcher window itself can stay open.

The pack's Make path was verified on Linux (WSL) with both a romfs folder and a `.nup`, producing
the same digest as Windows (maintainer verification). The UI shares that generator path,
so generation is expected to work on Linux and macOS; macOS itself is untested. **Legacy Play** needs
`bin/hookshot.exe` or `bin/longshot.exe` on Windows and `bin/hookshot` or `bin/longshot` on Linux.
A legacy Linux source build without `bin` is refused, as is a build for the other operating system.
Neither Hookshot nor Longshot has a macOS build (Longshot README,
*What you need*: Windows 10/11 or Linux), so Play stays off there. Linux Play is **built, not accepted by
the maintainers in game**; Linux Make verification does not certify the Linux UI.
Windows app Play on **Longshot v3.0.0-rc.2** passed the 2026-11-13 app check:
isolated saves, game options including Ocarina controls, shuffled rewards, Xbox prompts and reload.
Later gameplay checks passed on **Longshot 3.0.0** and **3.2.0**, including story-scene rewards on
2026-11-25 ([played results](../plans/rounds/r22-scenes.md#v2-played-acceptance-and-withdrawn-equipment-intervention)).
Not every item or route has been played.
On **Longshot 4.0.0**, a player made a new seed, started it through **Play**, saved and continued it, and
the tracker followed the tested chests (2026-12-06, a Clawshot test build, not the published 0.3.8 download). Moving an existing Longshot 3 seed,
including its manual marks and skips, was tested by automated runs, not played by hand. Linux Play remains
unplayed; this does not certify every item, slot or manual-loading workflow.
During development on Longshot 4.1.0, a player reported that pressing **Play** on a different seed
switched Tracker, Checks and the OBS preview to it. The player reported that both app checks
worked as expected. With reopening on, Clawshot restarted on Tracker with the chosen seed, save
folder and slot. The player confirmed that **Open checks** and **Hide finished areas** were both
still ticked after the restart. This was an app visit on 17 December with saves prepared for this check,
not a playthrough or a live stream. Separate gameplay checks on 4.1.0 with game version 1.1.1
covered Dampé, Medigoron and the castle quest after skipping the owl introduction.
Separately, seven short checks on Windows, Longshot 4.3.1 and game 1.1.1 used prepared, edited saves
on 23 December, not a whole seed. A whole seed on 4.3.1 has not been played, and Longshot 4.2
has not been tried.

## Update check

Clawshot can tell you when a newer version is out. It is a check and a notice, not an updater: it never
downloads, installs or runs a new version. Get the new release zip yourself, as on first install.

The app's first start asks **May Clawshot check for new versions when it starts?** with **No** and **Yes**:

> One request to GitHub for the latest Clawshot release. No player, game or seed data is sent. Nothing is
> downloaded or installed.
>
> GitHub sees standard connection information, such as your IP address.

Until you answer, nothing is checked. Either answer is remembered and takes effect at once; change it any
time under **App settings → Startup → Check for new versions at startup**. This is an app
preference, saved in your user configuration (`paths.json`, beside your remembered folders), not a seed
setting: it is not in settings strings and changes no seed.

With **Yes**, starting the app asks GitHub for the latest Clawshot release
(`https://api.github.com/repos/hiKareeem/Clawshot/releases/latest`), at most once in 24 hours. The time
of every attempt is saved, whether it worked or not, so reloading the page, restarting Clawshot or
turning the setting off and on does not ask again within that day; Clawshot uses the saved answer instead.
Answering Yes checks straight away unless a check already ran in the last 24 hours.
The app also keeps a small `.release-check.lock` timestamp beside `paths.json`, so opening two app
processes cannot make two checks in the same day. It contains no player, game or seed information.
If the timestamp cannot be safely saved, no request is made.

- Clawshot's own Python code makes the request with the standard library, not the page. It
  identifies itself only as `Clawshot/<version>`, sends no cookies, account, game, seed, save or folder
  information, and follows no redirects. The reply is a small description of the latest release; release
  files are never fetched. Like any connection, your network, operating system and GitHub can see that
  your computer (its IP address) connected; Clawshot cannot hide that.
- Only the latest full release counts; drafts and pre-releases are ignored.
- A newer version shows a notice with its version number and a **View release** link to its release page.
  Finish a seed you are playing on the Clawshot version that made it: shared settings strings and the
  tracker's in-logic highlights need that same version ([sharing](#sharing)). **Dismiss this version**
  hides the notice for that version only; a later release shows again.
- A failed check (offline, timeout, a GitHub error or an unexpected reply) shows nothing in the app and
  prints one line, `Update check skipped: <reason>.`, in the terminal running Clawshot, never to a file.
  The last successful answer is kept.

With **No**, or no answer yet, Clawshot makes no request and shows no notice. Choosing No hides a notice at
once, and the answer of a check already under way is discarded.

Set the environment variable `CLAWSHOT_NO_UPDATE_CHECK` to any non-empty value to force the check off,
whatever the setting says (for example `set CLAWSHOT_NO_UPDATE_CHECK=1` in a Command Prompt before running
`Clawshot.bat`, or `CLAWSHOT_NO_UPDATE_CHECK=1 sh clawshot.sh`). Your saved answer is kept unchanged and
applies again once the variable is gone.

Only the full app page can begin a check: the window or browser tab the starter opens, or the printed page
of a `--no-open` session once you open it in a browser. A `--no-open` server alone never checks; it serves
the page and waits. The standalone OBS tracker page, the generator command line (`python -m clawshot`) and
seed packs' Make/Play never check. The starters' one-time downloads of uv, Python and dependencies are not
part of this check, and neither the setting nor the variable changes them.

## Keyboard and layout

Q/E changes tabs outside text editors. Up/Down moves focus; Left/Right changes a chooser, switch
or card; Enter activates the focused action or toggles a card/switch. Text fields retain normal
text/caret input; Esc leaves an editor, and closes a dialog. The first-launch update question instead
requires Yes or No; Esc does not answer it. The hint bar lists only actions that work for the current
control. Disabled cards/rows remain focusable so their reasons can be read.
On Seed settings, focus a control to read its help below the menu. **Read more** or **F1** opens the
full text, including help for the choices. The setting and its current value stay at the top while
you scroll with Up/Down. **Esc** returns to the control.
Unavailable settings explain why on their row. If a value is refused, the correction stays beside it.

The menu uses flat tan/brown colors, a label/value layout and system typography, based only on
owner-supplied reference pictures. No game art, menu source, button icons, ornaments or font files
are included. On a desktop, the list scrolls between the controls and the help below. Narrow
windows stack the controls and help.
The Generate action stays in view at 1280×720.

## Where to change things

| Responsibility | File |
|---|---|
| Settings metadata, per-choice labels/help/availability/dependencies | `src/clawshot/app/settings.toml` |
| Application input and stage descriptions | `src/clawshot/app/inputs.toml` |
| Defaults/Recommended preset definitions | `src/clawshot/app/presets.toml` |
| Canonical settings validation and metadata checks | `src/clawshot/app/schema.py` |
| Source detection, native paths, protected output boundaries | `src/clawshot/app/paths.py` |
| One-worker generation lifecycle, cancellation and publication | `src/clawshot/app/jobs.py` |
| Read-only verified Play plan and one running seed | `src/clawshot/app/play.py` |
| Durable manifest and known-folder seed catalog | `src/clawshot/app/library.py` |
| Atomic user-config path and update-check preferences | `src/clawshot/app/preferences.py` |
| Opt-in release check: 24-hour limit, consent and notice state | `src/clawshot/app/updates.py` |
| Exclusive real-folder emulator export | `src/clawshot/app/emulator.py` |
| Generator-version-bound player share strings | `src/clawshot/app/sharing.py` |
| Game-free source-release allowlist and archive command | `src/clawshot/ui/release.py` |
| Read-only Hookshot/Longshot game and Longshot Launcher folder detection | `src/clawshot/pack/hookshot.py` |
| Shared mod/save/environment plan and process start | `src/clawshot/pack/runtime.py` |
| Loopback transport and fixed asset allowlist | `src/clawshot/ui/server.py` |
| Normal/headless startup and click-only native dialogs | `src/clawshot/ui/__main__.py`, `dialogs.py` |
| Tabs, rows, cards, key handling and contextual descriptions | `src/clawshot/ui/static/app.js`, `index.html` |
| All palette/type tokens and layout rules | `src/clawshot/ui/static/style.css` |

### Add a setting

1. Add its real generator behavior/default/CS1 handling in the generator's conventions first.
2. Add a matching table in app `settings.toml`: `label`, `kind`, `group`, `help`; choices need
   both `labels` and `choice_help` entries. Bounds belong on integer fields. Schema generation
   refuses missing/stale fields, labels or choice help; never add a second JS setting list.
3. Use `unavailable` for a choice that is not yet available, with a plain-language reason. It is also refused
   by validation. Use `enabled_when` for a setting that currently has no effect: a list of
   `{key, contains|equals|greater_than, reason}` conditions, all required. Inactive values are
   preserved; they are not silently reset or removed from CS1.
4. Group/display options are presentation metadata. Multi-choice cards can supply `status_labels`;
   fast start uses Skipped/Plays. `clears` identifies derived override keys to clear when a control
   changes, rather than hard-coding a field dependency in JavaScript.
   A table with `logic_override` presents one supported boolean logic override (a `false`/`true`
   entry of `[logic_overrides]` in `data/settings.toml`) as a switch without a new Settings field.
   Payload values include a derived switch key and retain the explicit override in `logic` for exact
   replay. Explicit logic takes precedence; the switch's `clears` metadata removes the old override
   when edited, and validation supplies a nondefault switch value only without an explicit override.
   Check totals belong to the generator's actual result, not schema prose or a second UI eligibility
   algorithm: new Gift checks must not require editing a copied count or an unavailable-check list here.
5. Run the synthetic app/HTTP tests, then exercise the actual UI and any changed generator path.
   Keep seeds/game files outside the repository. Follow the project's full gates and in-game
   evidence rules for changes to gameplay.

### Restyle or change fonts

All colors live in the `:root` block of `style.css`. The two font variables are `--serif`
(titles/tabs/section headings/panel titles) and `--sans` (rows/values/body/hints). Change those
stacks there; do not put font families on individual controls. Check row heights, long paths,
disabled controls, keyboard focus, and 1280×860 idle/running/finished captures afterwards.
The approved stacks prefer Palatino and Candara with platform fallbacks.
A future bundled font is a **licence decision for the maintainers**, not an automatic OFL addition:
rule 7's accepted dependency licences do not currently list OFL. No font file is bundled today.

## Verification and limits

`tests/test_app.py`, `test_app_schema.py`, `test_app_play.py` and `test_ui.py` use invented
worlds/resources. The HTTP suite exercises real generation/writing, worker responsiveness,
cancellation, original fill errors, publication races, security and spoiler consent. Play tests
compare read-only plans, digest refusal, one-mod discovery, private saves, and input/output links;
they never launch a game. Detection tests use synthetic Hookshot, Longshot and Longshot Launcher
folders; Windows app Play has the separate played result above. Dialog adapter smoke uses a synthetic picker, not an OS dialog.
The adapter prefers [pywebview FileDialog enums](https://pywebview.flowrl.com/api/) with the requested
legacy-constant fallback. Headless screenshots use `--no-open` and a fresh browser profile; no
OS dialog/window may be triggered. Keep screenshots outside the repository.

In testing, a real pywebview window was responsive and Browse opened a normal folder picker
on 2026-11-10. This does not confirm its NUP file picker or browser/Tk picker.

Update-check tests replace the GitHub request with invented replies; they never contact GitHub. A live
check against GitHub has not been verified by the maintainers.
The project lead approved screenshots of the update prompt and notice, but the first-launch question in a real
app window is still unverified. Screenshot approval does not establish a live check or opened release link
([update-check evidence](../plans/rounds/r26-update-check.md)).

Not implemented in the current checkout:
- gamepad/Steam Deck controller navigation (keyboard/mouse only);
- a bundled executable/installer or bundled fonts;
- automatic updating: the [update check](#update-check) only shows a notice;
- Linux/macOS UI runtime certification.

Seed packs still use Make/Play; the UI is available in the public release zip, from a source checkout or an
installed Python package containing its static assets. Architecture and the local HTTP contract:
[UI plan](../plans/05-ui.md).

## Sharing

Copy the result's number, settings and short hash. Enter a shared seed on Seed settings applies its
number and settings together; another Clawshot version is refused before generating anything.
Player strings begin `Clawshot-<version>:`; the existing CS1 codec remains the internal app/CLI format.
The short hash comes from the finished files, not the number alone. Same version, number, settings
and supported game files are required to reproduce it; timestamps and output paths are not hashed.
On Discord, share the settings string with **Copy for Discord**, or paste it inside single backticks
(`` `Clawshot-…` ``). Plain text loses the `_` characters Discord takes for italics, and the
string then fails to apply; the string itself is unchanged, with no Discord-only format.

## Play note and spoilers

**Play note (spoilers)** is a full spoiler: its wrong-age table, opening route and All shuffled
rewards table list items by place. Generate and Select and track never open or preview it automatically.
Choose the labeled action in the result or My seeds to open its equally labeled viewer.
There is no spoiler-free note yet; that requires a later generator change. Raw spoiler JSON
stays behind explicit confirmation. Note contents are rendered as text nodes, never executed
as HTML or remote content.

## Remake item names

Menus and play notes use the remake's names, such as Echo Gem, Fairy Bow and Lon Lon Milk.
`data/item_names.toml` is display-only: logic/actor/placement identities do not change. Spoiler
JSON keeps those logical names and includes the corresponding display-name map. Runtime game
text normally takes precedence for hints, with dungeon owners retained. Fortress keys and key rings
explicitly use Gerudo Fortress wording; their older logical names stay unchanged for compatibility.
Items without an actor use a display-catalog alias when available; unknown items keep their existing name.

## Build a UI release

```sh
uv run python -m clawshot.ui.release --out E:/Clawshot-releases
```

This builds `Clawshot-<project version>.zip` without reading a dump or generating a seed. It
contains source, local UI assets, the starters/PowerShell helper, lock file, licences/notices and
a five-line READ ME. The positive source allowlist excludes tools, caches, tests and game/output
files. Both shell entry points are executable in the zip; an existing release is never replaced.

## Troubleshooting

### Why does the page say it cannot refresh game and seed status?

One missed status request is retried silently. After three consecutive misses, the main page
shows a warning and keeps retrying, with pauses growing to 15 seconds. The next successful
request clears that warning automatically; generation and the game are not restarted.
Keep Clawshot's terminal open. If it closed, start Clawshot again and use the new page.
The tracker polls independently, so it can keep working while main-page status reconnects.

### Where do I get the game, and which version do I need?

Clawshot provides and downloads no game files. Dump your own Nintendo Switch 2 copy of *Ocarina
of Time*, including **Version 1.1.1 (update v131072)**, build **e0f3ccfa**; the base game alone is not enough.
Choose its updated `romfs`, full `.nup` or `.nx`, or dump folder with `base/romfs` and `updates/131072/romfs`.
**Check** in Game files compares four game files' contents with the supported build's fingerprints, not
the folder name. It never starts or changes the game. A different update or incomplete dump is
refused: check your own dump and update, rather than renaming files or bypassing the check.
If Check says **Not found: …**, that path no longer exists (including a stale remembered dump).
Choose your romfs folder, `.nup` or `.nx` again. **Update not found: …** means the same for a separate
update: choose the update's romfs folder, `.nup` or `.nx` again. An existing file of the wrong kind still
gets the input-type advice.

### Which Hookshot or Longshot version do I need?

Use a built Longshot 4 version or a Hookshot or Longshot 3.x build with mod loading. For legacy builds,
Clawshot looks for the `HOS_MODS` marker in the game program. On Hookshot, **2.0.14** has been played and
seeds also start on **2.1.0**. Longshot **v3.0.0-rc.2** passed the Windows app Play check on
2026-11-13, including isolated saves/options, a shuffled chest and reload persistence. Later checks
were played on Longshot **3.0.0** and **3.2.0**, including story-scene rewards on 2026-11-25
([played results](../plans/rounds/r22-scenes.md#v2-played-acceptance-and-withdrawn-equipment-intervention)).
Not every item or route has been played.

- **Hookshot:** in Game files, choose the Hookshot Builder game folder containing `bin/hookshot.exe` on Windows
  or `bin/hookshot` on Linux, then press **Detect**. Update or repair Hookshot if refused. A Linux
  source-build folder without `bin/hookshot` is not enough. Hookshot's GitHub repository has been offline
  since 2026-11-13.
- **Longshot 4:** get the Longshot Launcher from <https://longshot.magicbean.dev/download>.
  Clawshot plays the Longshot 4 version your current launcher profile uses, or the launcher's default version when the profile names none. If that version is not built, Clawshot says so and does not switch to another one.
  In Game files, choose the launcher folder or its data folder and press **Detect**. If building or preparation is needed:
  In the Longshot Launcher, make a profile with no mods, choose this Longshot version for it, press Play once, close the game, keep that profile selected, then check again.
  A seed never uses your launcher profile's extra mods, including the speedrun timer.
  The seed's save and settings files are kept. Its Longshot version, language, upscaler and game copy follow your current launcher profile each time you press Play.
  A player used **Play** to start, save and continue on Longshot 4.0.0. During development on
  Longshot 4.1.0, a player reported that pressing **Play** on a different seed switched Tracker,
  Checks and the OBS preview to it. Separate gameplay checks on 4.1.0 with game version 1.1.1
  covered Dampé, Medigoron and the castle quest after skipping the owl introduction.
  Separately, seven short checks on Windows, Longshot 4.3.1 and game 1.1.1 used prepared,
  edited saves on 23 December, not a whole seed. A whole seed on 4.3.1 has not been played,
  and Longshot 4.2 has not been tried.
- **Longshot 3.x:** choose the game folder containing `bin/longshot.exe` on Windows or `bin/longshot`
  on Linux, or the 3.x launcher folder (see **Game files** above), then press **Detect**.

Neither is needed for generating a seed or copying it to an emulator.

### Why is Play missing or greyed out?

Use **Play** after making a seed or directly on **My seeds**. You don’t need to choose **Select and track**
first. Play needs a chosen Hookshot or Longshot folder, Windows or Linux, a successful **Detect**,
and finished, unchanged seed files.
It is disabled while generating or while a seed launched by this UI runs. Quit the running game and
wait for any Longshot start or build to finish before pressing Play. Sessions with desktop actions
turned off also disable Play. Read the message beneath the buttons. Generate old or changed seeds into a
new folder; keep the old folder and its saves. macOS has no Hookshot or Longshot Play support; use the
emulator steps instead.

### What is the hash, and what if mine differs?

**Hash** under Seed created on Seed settings, also beside entries in My seeds, is a short fingerprint
of the finished files, not the seed number. Share the number, whole settings string and hash.
If yours differs, check the Clawshot version, number, whole settings string and supported game
files match the shared recipe. Report both hashes and the recipe if it still differs; never edit
files or bypass a failed check. For changed seed files, generate into a new folder and keep old saves.

### Why does a settings string from Discord fail to apply?

Discord reads text between two `_` characters as italics and removes them, so a string pasted as
plain text can lose characters. Ask for it again inside single backticks (`` `Clawshot-…` ``), or have
the sender use **Copy for Discord**. Do not guess the missing characters.

### Does it work on Linux or macOS?

On Linux, use `clawshot.sh`; Play supports a Linux Hookshot Builder game folder with `bin/hookshot`
and a Longshot 3.x game folder with `bin/longshot`, or a built Longshot 4 version through Launcher 2.
For a standard Linux installation, choose the Longshot 4 data folder or its `launcher` folder.
On Linux, detection worked with sample folders matching both the usual layout and a reported
layout with `versions` and `profiles` inside `launcher`. This did not test starting the game.
Linux's seed-pack Make was checked in WSL with matching Windows output; Linux Play has not yet
been accepted in game by the maintainers. **macOS is untested; a contributor is testing it.**
Use `Clawshot.command` there; macOS has no Play, but can generate and copy to an emulator.
Gamepad and Steam Deck controller navigation are not available yet.

### Can I use an emulator?

Yes, without Hookshot or Longshot. Use **Copy to my emulator**, choose this game's mod folder and confirm.
Back up your emulator saves first, then enable only this seed in its mod menu. Clawshot does not
start the emulator or replace an existing copy. Lichii has play results; other layouts are untested.
See [manual emulator steps](seed-pack.md#emulator--console-loading).

### Can I load a seed in Longshot without Play?

Yes. On [Longshot 4](seed-pack.md#longshot-4-manual-mods-route), create a separate profile and explicitly
enable the seed as a local mod in that profile's **Mods** page. Do not use the old game-folder `mods` path.
On [Longshot 3.x](seed-pack.md#longshot-manual-mods-route), manually installing a mod uses your normal
saves; back up the user folder that run uses before starting a New Game.

### Where are the saves made by Play?

**Open seed folder** opens the inner `seed` folder. Go up one level to your chosen output folder
(usually `Documents/Clawshot/seed-<number>`). Longshot 4 stores finished slots in
`profile/saves/save/<uid>/slot_NN`; Hookshot and Longshot 3.x use `user/save/<uid>/slot_NN`.
Keep the whole output folder when moving or backing up a playthrough.

Hookshot and Longshot 3.x put the log alongside `user`. Longshot 4 instead uses the built version's log:
select the version under **Versions → Open folder**, then find
`builds/default/diagnostics/logs/longshot_log.txt`. Five logs are kept, shared across profiles. Find the one
for this run before playing again ([Longshot folder guide](https://longshot.magicbean.dev/saves/#where-the-files-go)).

### How do I report a crash or a Clawshot error?

Use [In-game bug or crash](https://github.com/hiKareeem/Clawshot/issues/new?template=bug_report.yml)
for problems while playing. Give the Clawshot version (zip folder name or `Clawshot-<version>:`
settings-string start), seed, whole settings string, hash, game and version (Hookshot: the log's first
line; Longshot: the `longshot v…` line near the top of its log, or the version **Detect** shows), OS,
area, Link's age and what Link was doing. Attach **only the whole log** for that run. On Longshot 4 use
the [shared build log](#where-are-the-saves-made-by-play). On Hookshot or Longshot 3.x use
`hookshot_log.txt` or `longshot_log.txt` beside `seed` (or in the game folder when loading manually).
The log contains paths, including your user name, but no game data; those paths will be public.
Emulator players attach their emulator's log instead.
Never attach game files, seed folders, saves, keys, caches or spoilers. On Discord, paste the settings
string inside single backticks or with **Copy for Discord**.

For UI, Generate or game-check problems, use [Clawshot itself](https://github.com/hiKareeem/Clawshot/issues/new?template=clawshot.yml):
give the version, OS and whole UI error text (terminal error if it never opens). Attach nothing.
[Discord](https://discord.gg/7R5ZXPcJqn) is also available for help.

### Known issues

- **Seeds made with Clawshot 0.1.1 or earlier (including community seed 11) can be impossible to
  finish:** keys placed on Spirit Temple's outdoor hand chests are lost. To check an old seed,
  open its `seed/spoiler.json` (this reveals rewards) and find `Spirit Temple Silver Gauntlets Chest`
  and `Spirit Temple Mirror Shield Chest` under `placements`. These are the Desert Colossus statue
  hand chests at the child and adult exits. If either reward is a Small Key or Boss Key, generate
  a fresh seed with a newer Clawshot and start a new game; keep the old folder and saves.
  Newer versions never put keys there while dungeon items stay home; with **Small keys
  anywhere** a hand chest can hold a small key named to its own dungeon, so it is not lost.
- **Bombchu Bowling:** In new seeds with **Gifts and songs**, the first two offers name the two
  shuffled prizes in order. After both wins the next offer is a Red Rupee. Don't rely on the separate
  prize display; it may still show the original prize. Older seeds keep their original text.
- **Saves started with older builds:** Save and Continue after an age-unusable pickup before using other
  items; changing areas does not clear the old item-bar jam. New games initialize an empty nut slot (0/20);
  child Bow first followed by Boomerang use without a reload passed the 2026-11-12 check.
- On **Hookshot 2.1.0**, ordinary text shows Switch button icons while a seed is loaded.
  **Longshot v3.0.0-rc.2 showed Xbox prompts correctly** in the 2026-11-13
  app check. Longshot merges button-prompt sizes into the mod's size table (Longshot README, *Mods*).
  The ocarina note interface is drawn separately.
- Earlier seeds can also lose boss keys, maps and compasses moved to small chests inside their
  own dungeon; pickup text or an icon is not saved ownership. Repaired map/compass saves
  and menus, boss-key credit, pickup indicator and normal boss-door opening passed in-game.
  Rebuilding cannot re-award opened chests.
- Dungeon items stay in their own dungeon by default. **Small keys anywhere** moves dungeon chest keys
  and the Well floor key to supported shuffled chests. **All dungeon items anywhere (experimental)** also
  moves maps, compasses and boss keys, including Ganon's Castle's boss key. Pickup messages name the
  item's dungeon; the game's key counters still show only the dungeon you are in.
  [Dungeon-item settings](settings.md).
- Both `play-note.md` and `spoiler.json` reveal item locations. Do not open them if you want surprises.
