# Clawshot

An unofficial item randomizer for *The Legend of Zelda: Ocarina of Time* on Nintendo Switch 2,
inspired by OoT Randomizer and Ship of Harkinian's randomizer.

Choose what to shuffle, generate a seed from your own game dump, and find a new route through
the adventure. The app includes a save-based item and dungeon-key tracker.

**[Player guide](https://clawshot.link/) · [Download](https://github.com/hiKareeem/Clawshot/releases/latest) · [Discord](https://discord.gg/7R5ZXPcJqn)**

The player guide covers [getting started](https://clawshot.link/start.html),
[features and settings](https://clawshot.link/shuffle.html), the
[tracker](https://clawshot.link/tracker.html), and [help and known issues](https://clawshot.link/help.html).
Download the **Clawshot-&lt;version&gt;.zip** release attachment, not GitHub's Source code files.

**Public test builds, not a finished randomizer.** Every seed must pass Clawshot's logic search
before it is written; this proves the model, not that every route has been played in the remake.
**Leave Fortress jail keys off for new seeds unless you accept the risk:** a missing guard reward
could lose a key. The latest release repairs one cause, but the original report has not been
reproduced, so nobody can say it is gone.
Read the [latest release notes](https://github.com/hiKareeem/Clawshot/releases/latest) before playing.

**Bring your own game.** Clawshot supports Version 1.1.1 (update v131072), build `e0f3ccfa`.
It includes no game files or keys. Generate locally from your own dump and never share the output.
Clawshot is not affiliated with Nintendo, Longshot or Hookshot.

**Great Fairy prices:** keep **Vanilla prices** (the default), or choose **Fixed fee** and set
**Fixed Great Fairy fee** from 0 to 1000 rupees; it starts at 10. The chosen fee applies to all six
fountains, even with **Gifts and songs** off. Zero still asks for an offering. Wallet requirements
follow the fee ([prices and play limits](docs/settings.md#shops-and-scrub-prices)).

For detailed references: [settings](docs/settings.md), [local UI](docs/ui.md),
[tracker](docs/tracker.md) and [seed packs and runtime setup](docs/seed-pack.md).
The former status, test record and known issues are preserved in the
[player status and play record](plans/player-status.md), including each observation's limits.

## Run from source

Use Python 3.12+ and uv. From a checkout, generate into a **new folder outside the repository and
game dump**; never overwrite a seed that might be in use:

```sh
uv sync --frozen
uv run python -m clawshot --help
uv run python -m clawshot --romfs C:/Games/OoT/romfs --seed 7 --out C:/Clawshot/seed-7
```

`--romfs` takes an extracted RomFS folder with the supported update applied, a `.nup`, an `.nx`, or a dump
folder that keeps the base game and its updates apart (`base/romfs` and `updates/<version>/romfs`,
the layout NUP packs from; an update may hold only its changed files). From a dump folder the newest
update is laid over the base, so it must be the supported one: today that is v131072 (Version 1.1.1). A later
game update is a different build, and Clawshot refuses it until it supports that build. For a `.nup`, an `.nx`
or a dump folder the generator first copies the files it reads to a temporary folder. The base game's
RomFS alone (Version 1.0.0) is refused; the UI accepts `base/romfs` picked inside a dump folder and uses the dump folder.
A default seed shuffles chests. To print settings without opening the dump, then replay them:

```sh
uv run python -m clawshot --shuffle Chest Shop Gift --print-settings
uv run python -m clawshot --romfs C:/Games/OoT/romfs --seed 7 --settings CS1 --out C:/Clawshot/seed-7-defaults
```

`CS1` alone means defaults; replace it with the **complete string printed by the first command**
to replay that command's choices. Explicit options override the string. Reproduction needs the
same seed, settings, generator source and world data, not just the same version label.

The output has `romfs/`, `play-note.md` (directions, warnings and item-location spoilers) and `spoiler.json` (all placements).
Load it using the [seed-pack guide's runtime instructions](docs/seed-pack.md); generation does not
start the game or check for new Clawshot versions. More options: [settings](https://github.com/hiKareeem/Clawshot/blob/main/docs/settings.md).
For logic ports and trackers: [logic reference](https://github.com/hiKareeem/Clawshot/blob/main/docs/logic.md).

## Development and contributions

Kareem directs AI coding agents that implement Clawshot. Automated tests check formats, logic and
output; Kareem performs the in-game checks. A behavior change is not called working in game until
he has observed it; built and untested work is labelled in the [play record](plans/player-status.md).
Contributions from people are welcome. Kareem and his co-owner decide scope and merge changes.

Read [CONTRIBUTING.md](https://github.com/hiKareeem/Clawshot/blob/main/CONTRIBUTING.md)
for licensing, source restrictions, checks and evidence to
include. Start with a small, single-topic change, or discuss it on Discord. Do not submit game files
or anything generated from them, including in issues and attachments.

Maintainer plans and evidence are indexed in the [roadmap](plans/00-roadmap.md);
its linked planning records describe each change's scope and observations.

## Credits and licence

Clawshot's original code is [MIT licensed](LICENSE); the Lake Hylia Longshot-vine and freestanding-rupee
adaptations from [Goggles of Truth by AbyssDragonModding](https://github.com/AbyssDragonModding/Goggles-of-Truth)
are Apache-2.0, with the [full licence](src/clawshot/patch/_goggles/LICENSE.txt) and
[attribution note](src/clawshot/patch/_goggles/THIRD_PARTY.md) included in distributions.
[NOTICE](NOTICE) lists the pinned sources and licences: OoT Randomizer's world, rule language, search and fill;
Archipelago's safe fill swap; a55uka's NUP reader; and fab918's NX format specification, from which the NX reader
was written. Their work is credited without implying endorsement. Nintendo owns the game and its
trademarks; no part of it is included here.
