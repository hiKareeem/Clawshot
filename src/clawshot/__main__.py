"""Generate a seed as a mod folder.

    python -m clawshot --romfs <dump> --seed <n> --out <dir> [--shuffle Chest ...] [--dungeon-items own_dungeon]
        [--skip intro saria mido deku_tree kaepora] [--logic name=value ...] [--areas <Banc folder> ... --goal <rule>]

Reads the player's dump (read only), shuffles chests and optionally native shop contents,
checks beatability, and writes changed resources (including selected fast-start files and the size table when needed)
under ``<out>/romfs`` and the placements/spheres/patch plan to ``<out>/spoiler.json``.
The opening movie is removed by default (fast start ``intro``); ``--skip`` alone disables all fast start.
``--areas`` with ``--goal`` makes a slice: only those areas' regions, beaten when the goal holds (round 3's
playtest: ``--areas KokiriForest LostWood InsideTheDekuTree --goal "'Defeat Queen Gohma'"``). ``--shuffle Gift`` also
moves the event gifts that can be changed (``clawshot.patch.gifts``); the others keep their items.
``--shuffle Scrub`` adds the four saved one-time scrub families; fixed fees also cover the summoned scrub.
``--shuffle BossHeart`` adds the boss-heart pickups (off).
``--shuffle Freestanding`` adds the fourteen saved heart-piece floor checks (off).
``--shuffle Token`` (off) shuffles all 100 native Gold Skulltulas across explicitly played reward families
(``clawshot.generate.tokens``); tokens may also go to chests. Token without Chest is refused.
``--shuffle Rupee`` (experimental, off) shuffles admitted ordinary native floor rupees.
Each keeps its saved Hash on every age copy and takes only rewards already proven as floor pickups.
``--shuffle-master-sword`` (experimental, off) makes the Temple of Time pedestal's first pull a check and the Master
Sword a shuffled chest item; the pedestal still moves Link between ages. It needs Chest, and generation refuses it
without ``--logic free_time_travel=true``.
``--shuffle-100-token-reward`` (off; needs Gift) lets the first 100-token House reward hold progression.
``--gerudo-fortress fast`` (experimental) leaves one actual Fortress rescue; ``--big-poe-count`` (experimental, 1..9,
default 5) sets how many Big Poe sales the adult Poe Collector needs before the bottle.
"""

import argparse
import json
import sys
from dataclasses import replace
from pathlib import Path

from clawshot.generate import FillError, Settings
from clawshot.generate import hints as hint_choices
from clawshot.generate.fill import DUNGEON_ITEM_CHOICES, require_trade_mode
from clawshot.pack import PackError
from clawshot.pack.source import local_romfs
from clawshot.patch import PatchError, gamedata, gifts, make_seed, write_seed
from clawshot.patch.items import ItemActorError
from clawshot.patch.write import check_output_folder, check_romfs
from clawshot.settings import validate_logic_overrides
from clawshot.world.load import WorldError, load_spec


def _logic_value(text: str) -> object:
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return text


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m clawshot", description=__doc__.splitlines()[0])
    parser.add_argument(
        "--romfs",
        type=Path,
        help=(
            "the game's romfs folder, a dump folder holding base/ and updates/<version>/, a .nup or an .nx (read only)"
        ),
    )
    parser.add_argument("--seed", type=int)
    parser.add_argument("--out", type=Path, help="the mod folder to write (empty or absent)")
    parser.add_argument("--settings", help="a CS1 settings string; explicit options override it")
    parser.add_argument(
        "--print-settings", action="store_true", help="print the resolved string and exit; no dump needed"
    )
    parser.add_argument(
        "--shuffle",
        nargs="+",
        choices=("Chest", "Shop", gifts.SHUFFLE, "Scrub", "BossHeart", "Freestanding", "Token", "Rupee"),
        default=None,
        help=(
            "types; Shop: native displays; Gift: supported; Scrub: once sales; "
            "BossHeart/Freestanding: floor pickups; Token: Gold Skulltulas, with Chest; "
            "Rupee: experimental: admitted native floor rupees, proven floor rewards only"
        ),
    )
    parser.add_argument(
        "--exclude-locations",
        nargs="*",
        metavar="LOCATION",
        help="exact world check names that must never hold progression; no names clears a settings-string list",
    )
    parser.add_argument(
        "--dungeon-items",
        choices=DUNGEON_ITEM_CHOICES,
        help=(
            "own_dungeon (default); anywhere: small keys in shuffled chests anywhere, boss keys, maps and compasses "
            "stay in their own dungeon; all_anywhere (experimental, needs Chest): small keys, boss keys including "
            "Ganon's, maps and compasses in shuffled chests anywhere; remote boss-door and map/compass display "
            "checks have passed in game, not every pairing or a full playthrough"
        ),
    )
    parser.add_argument(
        "--shuffle-hideout-keys",
        action=argparse.BooleanOptionalAction,
        default=None,
        help="experimental, default off: four Fortress guard floor keys into shuffled chests; card scene stays vanilla",
    )
    parser.add_argument(
        "--shuffle-100-token-reward",
        action=argparse.BooleanOptionalAction,
        default=None,
        help="default off (junk only): first 100-token House reward may hold progression; needs Gift",
    )
    parser.add_argument(
        "--dungeon-rewards",
        action=argparse.BooleanOptionalAction,
        default=None,
        help="experimental: shuffle stones/medallions only among the nine rewards, including Rauru",
    )
    parser.add_argument(
        "--shuffle-master-sword",
        action=argparse.BooleanOptionalAction,
        default=None,
        help=(
            "experimental, default off: pedestal first pull gives a shuffled item and the Master Sword goes to "
            "shuffled chests only; the pedestal still changes age; needs Chest and, for generation, "
            "--logic free_time_travel=true; pulls and chest sword use passed on Longshot 3.0.0; "
            "later pedestal bag changes are unplayed"
        ),
    )
    parser.add_argument(
        "--shuffle-trade-items",
        choices=("off", "child", "adult", "both"),
        action="append",
        help="experimental, default off: shuffle child Cucco/Letter without hatching; adult/both are unavailable",
    )
    parser.add_argument("--bridge", choices=("vanilla", "stones", "medallions", "rewards", "tokens"))
    parser.add_argument(
        "--bridge-count",
        type=int,
        help="bridge threshold: stones 0..3, medals 0..6, rewards 0..9, token stock 0..100",
    )
    parser.add_argument("--trials-count", type=int, help="remaining Ganon trials 0..6; default 6, native")
    parser.add_argument(
        "--dungeon-entrances",
        choices=("off", "paired"),
        help=(
            "experimental, default off: only Forest/Fire front mouths can swap (adult routing/reload played); "
            "same map for both ages, reciprocal front returns; all other entrances and blue warps stay native"
        ),
    )
    parser.add_argument(
        "--forest",
        choices=("closed", "closed_deku", "open"),
        help="closed: vanilla; closed_deku: exit only; open: exit and Mido",
    )
    parser.add_argument(
        "--door-of-time",
        choices=("closed", "song_only", "open"),
        help=(
            "closed (default): after Impa's send-off, finish the stone quests and moat scene, "
            "then play the Song of Time on either ocarina; with shuffled dungeon rewards, "
            "own all three stones and the Ocarina of Time instead of completing the quests "
            "and moat scene, then play the song; "
            "song_only: after Zelda/Impa send-off, either ocarina and Time song; "
            "open: after Zelda/Impa send-off, no songs or stones"
        ),
    )
    parser.add_argument(
        "--gerudo-fortress",
        choices=("normal", "fast"),
        help=(
            "normal: rescue all four carpenters (default); fast (experimental): rescue only the yard-level cell's "
            "carpenter; the other three cells stay empty and locked, their jail keys leave the seed; "
            "one rescue, Card and Save/Continue passed on Longshot 3.2.0, not every arrival route"
        ),
    )
    parser.add_argument(
        "--big-poe-count",
        type=int,
        help=(
            "experimental: Big Poe sales before the adult Poe Collector's bottle, 1..9 (default 5, native); "
            "0 and 10 are refused; count 1 with the native bottle reward passed on Longshot 3.2.0; "
            "other counts and the later moved-reward writer are unplayed"
        ),
    )
    parser.add_argument(
        "--fishing-prize-any-size",
        action=argparse.BooleanOptionalAction,
        default=None,
        help=(
            "any kept normal-lure fish earns that age's first fishing prize; records and repeat prizes stay native; "
            "off in Defaults, on in Recommended; not yet played"
        ),
    )
    parser.add_argument(
        "--songs", choices=("song", "anywhere"), help="song locations only (default), or all songs anywhere"
    )
    parser.add_argument(
        "--shop-prices", choices=("vanilla", "affordable"), help="affordable: shuffled shop items cost 10"
    )
    parser.add_argument("--shop-slots", type=int, help="0..8 shuffled shelves per shop (first native indices)")
    parser.add_argument(
        "--scrub-prices",
        choices=("vanilla", "fixed"),
        help="with Scrub shuffle, price policy for one-time sales and the scrub summoned by a Scrub Business Seed",
    )
    parser.add_argument("--scrub-price", type=int, help="fixed scrub fee, 0..1000 rupees (default 10)")
    parser.add_argument(
        "--expensive-merchants",
        choices=("follow_gifts", "vanilla", "shuffle"),
        help="follow Gift, keep normal sales, or shuffle the first sale by Medigoron, Granny and the carpet seller",
    )
    parser.add_argument(
        "--merchant-prices", choices=("vanilla", "affordable"), help="affordable: 50 rupees per shuffled merchant sale"
    )
    parser.add_argument(
        "--fairy-prices",
        choices=("vanilla", "fixed"),
        help="fee policy for all six Great Fairies, even without Gift shuffle (unlike scrub prices)",
    )
    parser.add_argument("--fairy-price", type=int, help="fixed Great Fairy fee, 0..1000 rupees (default 10)")
    parser.add_argument(
        "--cheap-deku-shield",
        action=argparse.BooleanOptionalAction,
        default=None,
        help="Kokiri shop Deku Shield costs 10 (default on, including vanilla shops)",
    )
    parser.add_argument(
        "--hints",
        choices=hint_choices.MODES,
        help="Gossip Stones speak without the Mask of Truth (always, default) or only to child Link wearing it (mask)",
    )
    parser.add_argument(
        "--hint-distribution",
        choices=hint_choices.distributions(),
        help="Gossip Stone distribution (default: balanced)",
    )
    parser.add_argument("--logic", nargs="*", default=[], metavar="NAME=VALUE", help="logic setting overrides")
    parser.add_argument("--areas", nargs="+", metavar="AREA", help="census areas of a slice")
    parser.add_argument("--goal", help="the slice's goal (a rule); needs --areas")
    parser.add_argument(
        "--skip",
        nargs="*",
        choices=list(gamedata.load()),
        default=None,
        help="fast-start skips (default: intro); mido is a legacy alias for --forest open",
    )
    parser.add_argument(
        "--skippable-story",
        action=argparse.BooleanOptionalAction,
        default=None,
        help=argparse.SUPPRESS,
    )
    parser.add_argument(
        "--skip-saria-farewell",
        action=argparse.BooleanOptionalAction,
        default=None,
        help="experimental: replace Saria's bridge farewell and gift animation with a plain item get (default off)",
    )
    parser.add_argument(
        "--skip-deku-tree-story",
        action=argparse.BooleanOptionalAction,
        default=None,
        help="experimental: shorten the Great Deku Tree's story after Gohma; "
        "keep the reward and farewell (default off)",
    )
    parser.add_argument(
        "--skip-zelda-courtyard",
        action=argparse.BooleanOptionalAction,
        default=None,
        help=(
            "experimental, default off: shorten Zelda and Impa's courtyard sequence, keeping both rewards and "
            "the Hyrule Field send-off. Talon and guards remain. This skip is not used with Child trade items on. "
            "Played on Longshot 4.0.0 and 4.1.0."
        ),
    )
    parser.add_argument(
        "--skip-first-master-sword-pull",
        action=argparse.BooleanOptionalAction,
        default=None,
        help=(
            "experimental: shorten first pull, Rauru and first Sheik meeting; keep rewards and story (default off); "
            "played on Longshot 4.0.0 only with runtime Skip cinematics ON; OFF and swordless second pull unplayed"
        ),
    )
    parser.add_argument(
        "--event-item-models",
        action=argparse.BooleanOptionalAction,
        default=None,
        help="events show the shuffled item's model where they show the vanilla item (default on)",
    )
    parser.add_argument(
        "--starting-items",
        nargs="*",
        metavar="ITEM",
        help="experimental New Game inventory; concrete upgrade tiers include lower tiers; empty by default",
    )
    parser.add_argument("--starting-hearts", type=int, help="0..17 extra New Game hearts (default 0)")
    parser.add_argument(
        "--starting-full-wallet",
        action=argparse.BooleanOptionalAction,
        default=None,
        help="full selected wallet on New Game only (default off)",
    )
    args = parser.parse_args(argv)

    try:
        for mode in args.shuffle_trade_items or ():
            require_trade_mode(mode)
        settings = Settings.from_string(args.settings) if args.settings is not None else Settings()
        overrides = {}
        if args.shuffle_trade_items:
            overrides["shuffle_trade_items"] = args.shuffle_trade_items[-1]
        for option, field in (
            ("shuffle", "shuffle"),
            ("exclude_locations", "excluded_locations"),
            ("dungeon_items", "dungeon_items"),
            ("shuffle_hideout_keys", "shuffle_hideout_keys"),
            ("shuffle_100_token_reward", "shuffle_100_token_reward"),
            ("dungeon_rewards", "dungeon_rewards"),
            ("shuffle_master_sword", "shuffle_master_sword"),
            ("starting_items", "starting_items"),
            ("starting_hearts", "starting_hearts"),
            ("starting_full_wallet", "starting_full_wallet"),
            ("bridge", "bridge"),
            ("bridge_count", "bridge_count"),
            ("trials_count", "trials_count"),
            ("dungeon_entrances", "dungeon_entrances"),
            ("areas", "areas"),
            ("goal", "goal"),
            ("skip", "fast_start"),
            ("skippable_story", "skippable_story"),
            ("skip_saria_farewell", "skip_saria_farewell"),
            ("skip_deku_tree_story", "skip_deku_tree_story"),
            ("skip_zelda_courtyard", "skip_zelda_courtyard"),
            ("skip_first_master_sword_pull", "skip_first_master_sword_pull"),
            ("event_item_models", "event_item_models"),
            ("songs", "songs"),
            ("expensive_merchants", "expensive_merchants"),
            ("merchant_prices", "merchant_prices"),
            ("shop_prices", "shop_prices"),
            ("shop_slots", "shop_slots"),
            ("scrub_prices", "scrub_prices"),
            ("scrub_price", "scrub_price"),
            ("cheap_deku_shield", "cheap_deku_shield"),
            ("forest", "forest"),
            ("door_of_time", "door_of_time"),
            ("gerudo_fortress", "gerudo_fortress"),
            ("big_poe_count", "big_poe_count"),
            ("fishing_prize_any_size", "fishing_prize_any_size"),
            ("hints", "hints"),
            ("hint_distribution", "hint_distribution"),
            ("fairy_prices", "fairy_prices"),
            ("fairy_price", "fairy_price"),
        ):
            value = getattr(args, option)
            if value is not None:
                overrides[field] = tuple(value) if isinstance(value, list) else value
        logic = dict(settings.logic)
        for pair in args.logic:
            name, sep, value = pair.partition("=")
            if not name or not sep:
                parser.error(f"--logic expects NAME=VALUE, got {pair!r}")
            logic[name] = _logic_value(value)
        aliases = set(overrides.get("fast_start", ())) & {"mido", "forest_exit"}
        if aliases and args.forest is not None:
            wanted = "open" if "mido" in aliases else "closed_deku"
            if args.forest != wanted:
                parser.error("--forest conflicts with legacy --skip mido/forest_exit")
        if args.forest is not None or aliases:
            explicit_logic = {pair.partition("=")[0] for pair in args.logic}
            for name in ("open_forest", "skip_mido"):
                if name not in explicit_logic:
                    logic.pop(name, None)  # derived fields in an effective spoiler string must be rebuilt
        if args.door_of_time is not None:
            explicit_logic = {pair.partition("=")[0] for pair in args.logic}
            if "door_of_time" not in explicit_logic:
                logic.pop("door_of_time", None)
        settings = replace(settings, **overrides, logic=logic)
        validate_logic_overrides(load_spec(), settings.logic)
        if settings.areas and not settings.goal:
            parser.error("--areas needs --goal (the world's goal lies outside most slices)")
        if settings.excluded_locations:
            from clawshot.app.schema import validate

            validate(settings.as_dict(), seed=args.seed)
    except ValueError as e:
        parser.error(str(e))
    if args.print_settings:
        print(settings.to_string())
        return 0
    if args.romfs is None or args.seed is None or args.out is None:
        parser.error("generation needs --romfs, --seed and --out")
    __import__("clawshot.formats.byml", fromlist=("report_backend",)).report_backend()
    try:
        check_output_folder(args.romfs, args.out)
        if not args.romfs.exists():
            raise PatchError(f"romfs folder not found: {args.romfs}")
        # a romfs folder as is; a dump folder, .nup or .nx via a working set
        with local_romfs(args.romfs, None) as romfs:
            check_romfs(romfs)
            spec, steps = None, []
            if gifts.SHUFFLE in settings.shuffle or set(settings.shuffle).intersection(gifts.GIFT_TYPES):
                spec, settings, step = gifts.seed_setup(romfs, load_spec(), settings)
                steps.append(step)
            output = make_seed(romfs, args.seed, settings, spec, extra_steps=steps)
            written = write_seed(output, romfs, args.out)
    except (FillError, WorldError, PatchError, ItemActorError, PackError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    seed = output.seed
    print(f"seed {seed.seed}: {len(seed.shuffled)} locations shuffled, {len(seed.spheres)} spheres")
    for f in written:
        if f.entry is None:
            entry = ""
        elif f.new_entry == f.entry:
            entry = f", size-table entry {f.entry} kept"
        else:
            entry = f", size-table entry {f.entry} -> {f.new_entry}"
        print(
            f"  {f.path}: {f.size} -> {f.new_size} bytes ({f.new_size - f.size:+d}), "
            f"compressed {f.compressed_size} -> {f.new_compressed_size}{entry}"
        )
    print(f"wrote {len(written)} files under {args.out / 'romfs'} and {args.out / 'spoiler.json'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
