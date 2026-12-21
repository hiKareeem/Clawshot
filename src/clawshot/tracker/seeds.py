"""A seed as the tracker sees it: where its files and saves are, and every shuffled check with how a save records it.

``load_seed(path)`` accepts the three layouts Clawshot writes:

- the UI's output root: ``<root>/seed/spoiler.json`` and ``<root>/clawshot-seed.json`` (``app.library.MANIFEST``);
  its save folder is :func:`save_folder`'s choice: ``<root>/profile/saves``, where a Longshot 4 Play keeps the seed's
  saves, or the ``<root>/user`` that Hookshot and Longshot 3.x get as ``--user`` (``pack.runtime``);
- a seed pack after Make seed: ``<root>/seed/spoiler.json``, ``<root>/pack.json`` and the same save folder choice;
- a raw generator output (``python -m clawshot --out <dir>``): ``<dir>/spoiler.json`` beside ``<dir>/romfs``, or the
  path of a ``spoiler.json`` itself. Such a folder has no save convention; ``<dir>/profile/saves`` or ``<dir>/user``
  is used only when one of them exists.

Everything comes from the seed's own spoiler (``generate.spoiler`` plus ``patch.SeedOutput.spoiler``'s ``patch``) and
the generator's own definitions (the world data, ``patch/gift_rules.toml``, ``patch.scrubs.SALES``, the census's
``data/locations.toml``); nothing is inferred from play.
"""

import hashlib
import json
import re
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from functools import cache
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
from typing import Any

from clawshot import treasure_game

MANIFEST = "clawshot-seed.json"  # app.library.MANIFEST, kept literal so the tracker needs no UI import
PACK_MANIFEST = "pack.json"  # pack.build's manifest beside the pack's seed folder
SPOILER = "spoiler.json"
MAX_SPOILER_BYTES = 64 << 20

# Bools in progress.sav for an unmodified GameDataList of build e0f3ccfa: "The save's Bool section holds exactly the
# GameDataList Bools with SaveFileIndex 0 (10212 in every slot read)" (plans/03-game-data.md section 19). Each saved
# Bool a patch adds (``patch.gifts.add_flags``) grows it by one.
NATIVE_SAVED_BOOLS = 10212

# Gold Skulltula sources (plans/rounds/r15-tokens-spec.md sections 2.1 and 3.4). The native token's death-reason-10
# callback, which runs only once its drop is collected, saves two permanent ``Bool64bitKey`` records keyed by the
# source enemy's Hash H: H and H xor 2 (XOR, not H+2: Lone Tree 2177746409373494991 has companion
# 2177746409373494989). They are collection records, not token stock. The Bool64bitKey list holds only the keys that
# are set (``clawshot.save``), so an uncollected source is both keys absent from a present list. That reading is
# certified only for the layout the core packet was played and checked on (``tools.token_packets.token_packet``;
# plans/rounds/r15-scrub-tokens.md, Phase 1 PLAYED PASS): the accepted checkpoint's progress.sav header version
# 0x2D80EB (spec section 1, S1) with Bool64bitKey type hash 0xA3DB7114 (``MetaData.SaveTypeHash``,
# plans/rounds/r2-census.md item 5), holding build e0f3ccfa's saved Bools.
SOURCE_COMPANION_XOR = 2
SOURCE_SAVE_VERSION = 0x2D80EB
SOURCE_SAVE_TYPE = 0xA3DB7114
# World location types of a Skulltula source: ``generate.tokens.SHUFFLE`` once Token shuffle is on, its native
# ``generate.tokens.SOURCE_TYPE`` otherwise (the tracker's own world index); literal, so the tracker imports no fill.
TOKEN_TYPES = ("Token", "GS Token")

# World dungeon name -> the ``DungeonInfo.<name>`` Struct holding its saved key/map/compass leaves, in game order.
# Names: sloperina-FINDINGS.md section 1 ("Dungeon names ... same as the map name") and plans/03-game-data.md
# section 44 (the native dungeon Structs; Fortress jail keys have their own family, not a logic dungeon).
DUNGEON_INFO = {
    "Deku Tree": "InsideTheDekuTree",
    "Dodongos Cavern": "DodongoCavern",
    "Jabu Jabus Belly": "InsideJabuJabuBelly",
    "Forest Temple": "ForestTemple",
    "Fire Temple": "FireTemple",
    "Water Temple": "WaterTemple",
    "Shadow Temple": "ShadowTemple",
    "Spirit Temple": "SpiritTemple",
    "Bottom of the Well": "BottomOfTheWell",
    "Ice Cavern": "IceCavern",
    "Gerudo Training Ground": "GerudoTrainingGround",
    "Ganons Castle": "InsideGanonCastle",
    "Thieves Hideout": "GerudoFortress",
}

# How a check's collection is read from a save (``Check.method``).
NAMED_BOOL = "named_bool"  # any of ``Check.flags`` true
PLACEMENT_HASH = "placement_hash"  # any of ``Check.hashes`` in the save's Bool64bitKey list
NO_RECORD = "none"  # no audited record: always unknown
SOURCE_PAIR = "source_pair"  # a ``Check.hashes`` source H and H xor 2 both in the save's Bool64bitKey list
TRACK = "track"  # any of ``Check.track``'s native once-flags (gift_rules.toml ``track``) true

OTHER_AREA = "Other"
_DUNGEON_ITEM = re.compile(r"^(Small Key|Boss Key|Map|Compass) \((.+)\)$")


class SeedError(ValueError):
    """The path holds no readable Clawshot seed."""


@dataclass(frozen=True)
class Place:
    """Where the world puts a location: ``area`` (the display name of the generator's hint area,
    ``generate.hints.hint_area``), ``dungeon`` (``Region.dungeon``), ``type`` (OoT Randomizer's location type) and,
    for unshuffled locations, ``vanilla`` (the item it keeps) unless ``n64_only`` (the check is not in the remake)."""

    area: str
    dungeon: str | None
    type: str | None
    vanilla: str | None = None
    n64_only: bool = False


@dataclass(frozen=True)
class Check:
    """One shuffled location of the seed.

    ``location`` is the world key (the spoiler's ``placements`` key); ``label`` and ``where`` the spoiler's readable
    name and directions; ``item`` the placed logic item (a spoiler: only shown when asked, or once collected).
    ``kind`` is chest, token, boss_heart, freestanding, scrub, gift, shop or other. ``method`` says how the save
    records it:

    - ``named_bool``: chests read ``IsTreasureBoxOpen.<decimal actor Hash>`` (plans/03-game-data.md section 44: the
      raw Hash is "not its open-state accessor"); gifts read the check's flag from ``patch/gift_rules.toml`` (an
      existing flag the game sets once the check is given and on no other path, or the patch's own saved
      ``Clawshot.Gift.<flow>.<event>``, section 19); one-time scrubs read their native success-only completion Bool
      (``patch.scrubs.SALES``; section 23). A gift's added flag is named after its first census step, so every step
      of the check is a candidate and the one the save holds is read.
      The Treasure Chest Game's first prize reads its native first-win Bool instead; its chest-open flag stays false.
    - ``placement_hash``: boss hearts and anchored floor Heart Pieces, the audited placement-Hash Bool64 families of
      section 44. Persistence of a replaced pickup is per-experiment there, so an unset Hash is reported unknown,
      never "not collected".
    - ``source_pair``: Gold Skulltula sources (``hashes``: the source enemy's Hash, shared by every age/Alternative
      copy, so a source is one check), from the spoiler's ``patch.tokens`` or else the census definitions. Collected
      when H and H xor 2 are both set, whatever the reward: the token stock is a separate count. Both unset is "not
      collected" only in the audited layout (:data:`SOURCE_SAVE_VERSION`); one without the other, or any other
      layout, is unknown.
    - ``track``: gifts whose rule lists native once-flags in ``gift_rules.toml`` ``track``, including dungeon reward
      handoff histories independent of their assigned item (spec tracker-auto-checks D1, D6): a saved Bool,
      ``HavePlayedEvent.<flow>``, or a quest's ``Step_<quest>`` enum equal to a named step.
      Any true is collected; all present and false is not collected; otherwise unknown (D11). Only for seeds this
      version made (D8). ``provisional`` is true while any entry is unplayed (``accepted = false``, D2, D4).
    - ``none``: no audited record (shops restock, section 17; swap-only gifts): always unknown, with ``reason``.
    """

    location: str
    label: str
    where: str
    area: str
    dungeon: str | None
    kind: str
    item: str | None
    item_label: str | None
    method: str
    flags: tuple[str, ...] = ()
    hashes: tuple[int, ...] = ()
    reason: str | None = None
    track: tuple[Any, ...] = ()  # patch.gifts.TrackEntry, for method TRACK only
    provisional: bool = False


@dataclass(frozen=True)
class Seed:
    """A loaded seed. ``root`` is the output root (``seed_dir``'s parent for UI and pack layouts); ``user_path`` the
    save folder :func:`save_folder` picks (``None`` for a raw output without one); ``metadata`` the spoiler-free
    facts (seed number, settings string, generator, manifest hash); ``checks`` every shuffled location in world order;
    ``small_keys``/``boss_keys``/``maps``/``compasses`` how many of each dungeon item the seed holds (shuffled
    placements plus unshuffled vanilla sources); ``added_flags`` the candidate names of every saved Bool the seed's
    patches add, one tuple per added Bool."""

    root: Path
    seed_dir: Path
    spoiler_path: Path
    user_path: Path | None
    layout: str
    metadata: Mapping[str, Any]
    checks: tuple[Check, ...]
    small_keys: Mapping[str, int] = field(default_factory=dict)
    boss_keys: Mapping[str, int] = field(default_factory=dict)
    maps: Mapping[str, int] = field(default_factory=dict)
    compasses: Mapping[str, int] = field(default_factory=dict)
    added_flags: tuple[tuple[str, ...], ...] = ()
    warnings: tuple[str, ...] = ()
    entrances: Any = None
    """Untrusted entrance spoiler metadata; never part of the spoiler-free identity."""
    spoiler_sha256: str | None = None  # The exact bytes parsed, absent on in-memory test seeds.
    optional_flags: tuple[tuple[str, ...], ...] = ()  # Each unrecorded option adds its entire group or none.

    @property
    def settings_string(self) -> str | None:
        """The spoiler's canonical settings string (the seed's effective settings), or None."""
        return self.metadata.get("settings_string")

    @property
    def generator(self) -> str | None:
        """The spoiler's ``generator`` (``clawshot <version>``), or None."""
        return self.metadata.get("generator")


def installed_version() -> str:
    try:
        return version("clawshot")
    except PackageNotFoundError:
        return "unknown"


@cache
def _default_location_index() -> dict[str, Place]:
    from clawshot.generate import Settings, hints, swords
    from clawshot.patch import gifts
    from clawshot.world import build_world, load_spec

    # Include settings-injected checks in the display index, not just raw-world locations. This prepares no seed:
    # the pedestal's own transform supplies its real region/type without changing any generator definitions.
    spec = gifts.shopkeeper_spec(load_spec())
    spec = swords.prepare_spec(spec, Settings(shuffle_master_sword=True, logic={"free_time_travel": True}))
    world = build_world(spec)
    names = hints.load()["areas"]
    areas: dict[str, str] = {}

    def display(region: str) -> str:
        if region not in areas:
            key = hints.hint_area(world, region)
            label = names.get(key, key) if key else world.regions[region].scene or region
            label = label[4:] if label.startswith("the ") else label
            areas[region] = label[:1].upper() + label[1:]
        return areas[region]

    return {
        name: Place(display(loc.region), world.regions[loc.region].dungeon, loc.type, loc.vanilla, bool(loc.n64_only))
        for name, loc in world.locations.items()
    }


def location_index() -> Mapping[str, Place]:
    """Every world location's :class:`Place`, from the generator's world data. Tests replace this function."""
    return _default_location_index()


@cache
def _gift_rules() -> dict:
    from clawshot.patch import gifts

    return gifts.load()


def _scrub_flags() -> dict[str, str]:
    from clawshot.patch import scrubs

    return {name: sale.flag for name, sale in scrubs.SALES.items()}


@cache
def location_catalog() -> dict:
    """The readable-location catalog the spoiler copies its ``ids`` from (``generate.names.load``)."""
    from clawshot.generate import names

    return names.load()


@cache
def _census_sources() -> dict[str, tuple[int, ...]]:
    """World location -> its Gold Skulltula source Hash from the census definitions (``data/locations.toml``), keyed
    as the world names it: ``oot_randomizer_name``, else the remake-only definition's own name. One Hash per source:
    its age/Alternative copies share it."""
    from clawshot.census.definitions import load
    from clawshot.census.scan import GOLD_SKULLTULA

    out: dict[str, set[int]] = {}
    for definition in load():
        if definition.kind == GOLD_SKULLTULA and isinstance(definition.id, int):
            out.setdefault(definition.oot_randomizer_name or definition.name, set()).add(definition.id)
    return {name: tuple(sorted(ids)) for name, ids in out.items()}


def _gift_record(name: str, ids: tuple[str, ...]) -> tuple[tuple[str, ...], bool]:
    """(candidate flag names, whether the patch adds the flag) for a gift check; ((), False) without a record.

    Mirrors ``patch.gifts.GiftChange.flag``/``new_flag``: the rule's own ``flag``, else ``Clawshot.Gift.`` plus the
    first census step when the check has reads, once gates, a purchase or is an expert gallery prize."""
    from clawshot.patch import gifts

    rule = _gift_rules().get(name)
    if rule is None or rule.cls == gifts.MORE:
        return (), False
    expert = name in gifts.GALLERY_EXPERT_CHECKS.values()
    if not (rule.given or rule.writes or rule.once or rule.purchase or expert):
        return (), False
    if rule.flag:
        return (rule.flag,), False
    steps = tuple(i for i in ids if "/" in i)
    return tuple(gifts.FLAG_PREFIX + step.replace("/", ".") for step in steps), True


def _carrier(placements: Mapping[str, str], patch: Any, generator: str | None) -> bool | None:
    """Whether a changed chest installed the shared carrier. A Bomb Bag alone doesn't identify its actor."""
    from clawshot.patch import progressive_carriers

    if isinstance(patch, Mapping) and "changes" in patch:
        inconclusive = False
        for change in patch["changes"]:
            drop = change.get("drop_actor")
            if isinstance(drop, list) and len(drop) == 2 and isinstance(drop[1], str):
                if drop[1] == progressive_carriers.CARRIER:
                    return True
            elif change.get("item", placements.get(change["location"])) == progressive_carriers.FAMILY:
                inconclusive = True
        if not inconclusive:
            return False
    elif progressive_carriers.FAMILY not in placements.values():
        return False

    # Before 0.3.13 even a changed Bomb Bag chest used a native drop.
    from clawshot.app.updates import is_newer

    if generator and generator.startswith("clawshot ") and is_newer("0.3.13", generator.removeprefix("clawshot ")):
        return False
    return None


def _item_flags(placements: Mapping[str, str], carrier: bool | None) -> list[str]:
    """Reconstruct the new actors from custom_step and the chest plan, not native item ownership."""
    from clawshot.patch import custom_items, progressive_carriers

    items = placements.values()
    actors = [custom_items.NOTHING] if custom_items.NOTHING_ITEM in items else []
    foreign_count = sum(item == custom_items.FOREIGN_ITEM for item in items)
    actors.extend(custom_items.FOREIGN.format(index=i) for i in range(foreign_count))
    if carrier:
        actors.append(progressive_carriers.CARRIER)
    return custom_items.actor_flags(actors)


def _optional_flags(
    placements: Mapping[str, str], settings: Mapping[str, Any], carrier: bool | None
) -> tuple[tuple[str, ...], ...]:
    """Possible additions outside the recorded placements. Never use their presence to certify a match."""
    from clawshot.patch import custom_items, gifts, progressive_carriers, receive_event

    # The API-only receive_event switch is in neither settings nor patch.steps.
    optional: list[tuple[str, ...]] = [(receive_event.FLAG,)]
    if carrier is None:
        optional.append(tuple(custom_items.actor_flags((progressive_carriers.CARRIER,))))
    # Gift setup can normalize even unshuffled purchases and expert prizes (e.g. Song-only shuffle).
    # Admission depends on the dump census; unshuffled rows aren't in the spoiler.
    shuffle = settings.get("shuffle")
    if isinstance(shuffle, list) and any(kind in shuffle for kind in (*gifts.GIFT_TYPES, gifts.SHUFFLE)):
        catalog = location_catalog()
        for name, rule in _gift_rules().items():
            if name in placements or name not in catalog:
                continue
            if rule.purchase or name in gifts.GALLERY_EXPERT_CHECKS.values():
                flags, added = _gift_record(name, catalog[name].ids)
                if added and flags:
                    optional.append(flags)
    return tuple(optional)


def _gift_track(name: str) -> tuple[Any, ...]:
    """The gift's ``track`` entries (``patch.gifts.TrackEntry``), or ()."""
    rule = _gift_rules().get(name)
    return rule.track if rule is not None else ()


def _hash_ids(ids: Any) -> tuple[int, ...]:
    if not isinstance(ids, list):
        return ()
    return tuple(int(i) for i in ids if isinstance(i, str) and i.isdigit())


def _chest_hashes(spoiler: Mapping[str, Any]) -> dict[str, tuple[int, ...]]:
    """Location -> its chest actor Hashes from the spoiler's patch plan (``patch.plan.Plan.as_dict``)."""
    patch = spoiler.get("patch")
    if not isinstance(patch, Mapping):
        return {}
    out: dict[str, list[int]] = {}
    for key in ("changes", "unchanged"):
        rows = patch.get(key, [])
        if not isinstance(rows, list):
            raise SeedError(f"spoiler patch.{key} is not a list")
        for row in rows:
            if not isinstance(row, Mapping) or not isinstance(row.get("location"), str):
                raise SeedError(f"spoiler patch.{key} has an entry without a location")
            raw = row.get("id")
            if not isinstance(raw, str) or not raw.isdigit():
                raise SeedError(f"spoiler patch.{key} entry {row['location']!r} has no decimal actor Hash")
            hashes = out.setdefault(row["location"], [])
            if int(raw) not in hashes:
                hashes.append(int(raw))
    return {name: tuple(sorted(hashes)) for name, hashes in out.items()}


def _source_hash(raw: Any) -> int | None:
    """A decimal source Hash whose two records can be saved: nonzero (the transferred Hash's default, which the
    callback skips), below 2**64, and not 2 (its companion would be 0, the Bool64bitKey list's terminator)."""
    if not isinstance(raw, str) or not (raw.isascii() and raw.isdigit()):
        return None
    value = int(raw)
    return value if value < 1 << 64 and value not in (0, SOURCE_COMPANION_XOR) else None


def _token_sources(spoiler: Mapping[str, Any]) -> dict[str, tuple[int, ...]]:
    """Location -> its Gold Skulltula source Hashes from the spoiler's patch plan: ``patch.tokens`` holds one row per
    shuffled Token location, native-kept or changed, whose ``id`` is the source enemy's Hash (every age/Alternative
    copy shares it, so repeated rows of one location are one source). Spoilers before Token shuffle have none."""
    patch = spoiler.get("patch")
    if not isinstance(patch, Mapping) or "tokens" not in patch:
        return {}
    rows = patch["tokens"]
    if not isinstance(rows, list):
        raise SeedError("spoiler patch.tokens is not a list")
    out: dict[str, set[int]] = {}
    for row in rows:
        if not isinstance(row, Mapping) or not isinstance(row.get("location"), str):
            raise SeedError("spoiler patch.tokens has an entry without a location")
        source = _source_hash(row.get("id"))
        if source is None:
            raise SeedError(f"spoiler patch.tokens entry {row['location']!r} has no valid decimal source Hash")
        out.setdefault(row["location"], set()).add(source)
    return {name: tuple(sorted(sources)) for name, sources in out.items()}


@cache
def _key_source_flags() -> Mapping[str, str]:
    """Scripted floor keys retire on native named Bools, never their absent actor-Hash save rows."""
    from clawshot.generate.key_families import HIDEOUT_SOURCES
    from clawshot.patch.floor_keys import SOURCES

    return {
        **{name: source.collected for name, source in SOURCES.items()},
        **{name: f"IsGet_SmallKey_GerudoFortress.SmallKey{actor[-2:]}" for name, actor in HIDEOUT_SOURCES.items()},
    }


def _classify(
    name: str,
    place: Place | None,
    ids: tuple[str, ...],
    chests: Mapping[str, tuple[int, ...]],
    tokens: Mapping[str, tuple[int, ...]],
    scrubs: Mapping[str, str],
    track: bool = True,
    trade_flags: Mapping[str, str] | None = None,
) -> tuple[str, str, tuple[str, ...], tuple[int, ...], str | None, bool]:
    """(kind, method, flags, hashes, reason, flag is added by the patch). ``track``: read gifts' native track flags
    (only for a seed this version made, spec tracker-auto-checks D8)."""
    location_type = place.type if place else None
    if name in _key_source_flags():
        return "freestanding", NAMED_BOOL, (_key_source_flags()[name],), (), None, False
    if name in tokens:
        if name in chests:
            raise SeedError(f"the spoiler's patch plan lists {name!r} as both a chest and a Gold Skulltula source")
        return "token", SOURCE_PAIR, (), tokens[name], None, False
    if name == treasure_game.FIRST_PRIZE:
        hashes = chests.get(name) or _hash_ids(list(ids))
        if hashes != (treasure_game.FIRST_HASH,):
            return "chest", NO_RECORD, (), hashes, "the first-prize actor Hash differs from the played source", False
        return "chest", NAMED_BOOL, (treasure_game.COLLECTED,), hashes, None, False
    if name in chests or location_type == "Chest":
        hashes = chests.get(name) or _hash_ids(list(ids))
        if not hashes:
            return "chest", NO_RECORD, (), (), "the spoiler names no actor Hash for this chest", False
        return "chest", NAMED_BOOL, tuple(f"IsTreasureBoxOpen.{h}" for h in hashes), hashes, None, False
    if location_type in TOKEN_TYPES:
        sources = tuple(sorted({h for h in map(_source_hash, ids) if h is not None})) or _census_sources().get(name, ())
        if not sources:
            return "token", NO_RECORD, (), (), "neither the spoiler nor the census names this Skulltula's Hash", False
        return "token", SOURCE_PAIR, (), sources, None, False
    if name in scrubs:
        return "scrub", NAMED_BOOL, (scrubs[name],), (), None, False
    if track and trade_flags and name in trade_flags:
        return "gift", NAMED_BOOL, (trade_flags[name],), (), None, True
    flags, added = _gift_record(name, ids)
    if flags:
        return "gift", NAMED_BOOL, flags, (), None, added
    if track and _gift_track(name):
        return "gift", TRACK, (), (), None, False
    if name in _gift_rules():
        return "gift", NO_RECORD, (), (), "this gift keeps no saved record of being given", False
    if location_type in ("BossHeart", "Collectable", "Freestanding", "Rupee"):
        kind = "boss_heart" if location_type == "BossHeart" else "freestanding"
        hashes = _hash_ids(list(ids))
        if not hashes:
            return kind, NO_RECORD, (), (), "the spoiler names no pickup Hash", False
        return kind, PLACEMENT_HASH, (), hashes, None, False
    if location_type in ("Shop", "MaskShop"):
        return "shop", NO_RECORD, (), (), "shop slots restock and keep no sold record", False
    return "other", NO_RECORD, (), (), "no audited save record for this kind of check", False


def _read_json(path: Path, what: str) -> tuple[Any, bytes]:
    try:
        if path.stat().st_size > MAX_SPOILER_BYTES:
            raise SeedError(f"{what} is too large to be a Clawshot file: {path}")
        raw = path.read_bytes()
        return json.loads(raw.decode("utf-8")), raw
    except json.JSONDecodeError as error:
        raise SeedError(f"{what} is not valid JSON ({error.msg}, line {error.lineno}): {path}") from None
    except UnicodeDecodeError:
        raise SeedError(f"{what} is not UTF-8 text: {path}") from None


def _locate(path: Path) -> tuple[Path, Path, Path, str]:
    """(root, seed_dir, spoiler_path, layout)."""
    if path.is_file():
        spoiler, seed_dir = path, path.parent
    elif (path / "seed" / SPOILER).is_file():
        spoiler, seed_dir = path / "seed" / SPOILER, path / "seed"
    elif (path / SPOILER).is_file():
        spoiler, seed_dir = path / SPOILER, path
    elif path.exists():
        raise SeedError(f"No seed here: neither {path / 'seed' / SPOILER} nor {path / SPOILER} exists.")
    else:
        raise SeedError(f"The seed folder does not exist: {path}")
    parent = seed_dir.parent
    # A nested seed keeps its manifest or per-seed saves beside it, including a manifestless tracker-only output.
    nested = seed_dir.name == "seed" and (
        any((parent / name).is_file() for name in (MANIFEST, PACK_MANIFEST))
        or (parent / "user").is_dir()
        or (parent / "profile/saves").is_dir()
    )
    root = parent if nested else seed_dir
    if (root / MANIFEST).is_file():
        layout = "ui"
    elif (root / PACK_MANIFEST).is_file():
        layout = "pack"
    else:
        layout = "raw"
    return root, seed_dir, spoiler, layout


def _manifest(root: Path, layout: str, warnings: list[str]) -> dict[str, Any]:
    name = {"ui": MANIFEST, "pack": PACK_MANIFEST}.get(layout)
    if name is None:
        return {}
    try:
        record, _ = _read_json(root / name, "The seed's information file")
    except (SeedError, OSError) as error:
        warnings.append(f"{name} could not be read: {error}")
        return {}
    if not isinstance(record, dict):
        warnings.append(f"{name} is not a JSON object")
        return {}
    return record


def _count(spoiler_items: Mapping[str, str], index: Mapping[str, Place]) -> dict[str, dict[str, int]]:
    """Per dungeon item family, per world dungeon: placements in the seed plus unshuffled vanilla sources that exist in
    the remake (plans/03-game-data.md section 18: the Shadow Temple and Bottom of the Well keep one freestanding
    vanilla key each). Items are named ``<family> (<Dungeon>)`` (plans/04-world-format.md, Items)."""
    counts: dict[str, dict[str, int]] = {"Small Key": {}, "Boss Key": {}, "Map": {}, "Compass": {}}

    def add(item: str | None) -> None:
        match = _DUNGEON_ITEM.match(item or "")
        if match and match.group(2) in DUNGEON_INFO:
            family = counts[match.group(1)]
            family[match.group(2)] = family.get(match.group(2), 0) + 1

    for item in spoiler_items.values():
        add(item)
    for name, place in index.items():
        if name not in spoiler_items and not place.n64_only:
            add(place.vanilla)
    return counts


def save_folder(root: Path, layout: str) -> tuple[Path | None, list[dict[str, Any]]]:
    """The save folder the tracker follows for a seed in ``root``, and its slots (``list_slots`` order, newest first);
    ``(None, [])`` when there is none to read.

    A Longshot 4 Play keeps the seed's saves in the seed's own profile, ``<root>/profile/saves``, which it creates
    before the first save; Hookshot and Longshot 3.x play with ``<root>/user``. The one holding the newest
    ``progress.sav`` is followed, the profile's on a tie; a save in only one of them picks that one. With no save
    anywhere: the profile's folder if it exists, else the ``user`` convention: for a UI or pack layout that folder,
    for a raw output only when it exists. Round 28: built, not played on Longshot 4."""
    from clawshot.tracker.saves import list_slots  # local: saves imports this module

    profile, user = root / "profile" / "saves", root / "user"
    in_profile, in_user = list_slots(profile), list_slots(user)
    if in_profile and (not in_user or in_profile[0]["mtime_ns"] >= in_user[0]["mtime_ns"]):
        return profile, in_profile
    if in_user:
        return user, in_user
    if profile.is_dir():
        return profile, []
    return (user if layout in ("ui", "pack") or user.is_dir() else None), []


def load_seed(
    path: str | Path, *, index: Callable[[], Mapping[str, Place]] | None = None, resolve_saves: bool = True
) -> Seed:
    """Read a seed's spoiler and manifest (never its romfs) into a :class:`Seed`.

    With ``resolve_saves=False``, leave ``user_path`` unset without scanning for slots.
    Raises :class:`SeedError` when the path holds no usable spoiler."""
    root, seed_dir, spoiler_path, layout = _locate(Path(path).expanduser())
    warnings: list[str] = []
    spoiler, raw = _read_json(spoiler_path, "The spoiler")
    spoiler_sha256 = hashlib.sha256(raw).hexdigest()
    del raw
    if not isinstance(spoiler, dict):
        raise SeedError(f"The spoiler is not a JSON object: {spoiler_path}")
    placements = spoiler.get("placements")
    if not isinstance(placements, dict) or not all(
        isinstance(k, str) and isinstance(v, str) for k, v in placements.items()
    ):
        raise SeedError(f"The spoiler has no placements table: {spoiler_path}")
    descriptions = spoiler.get("locations", {})
    if not isinstance(descriptions, dict):
        raise SeedError(f"The spoiler's locations are not a table: {spoiler_path}")
    item_names = spoiler.get("item_names", {})
    if not isinstance(item_names, dict):
        item_names = {}
    if type(spoiler.get("seed")) is not int:
        warnings.append("The spoiler has no seed number.")

    manifest = _manifest(root, layout, warnings)
    if "seed" in manifest and manifest["seed"] != spoiler.get("seed"):
        warnings.append(f"The manifest's seed {manifest['seed']!r} differs from the spoiler's {spoiler.get('seed')!r}.")
    if layout == "ui" and manifest.get("settings_string") not in (None, spoiler.get("settings_string")):
        warnings.append("The manifest's settings string differs from the spoiler's.")

    generator = spoiler.get("generator") if isinstance(spoiler.get("generator"), str) else None
    reading = installed_version()
    same_version = generator == f"clawshot {reading}"

    settings = spoiler.get("settings") if isinstance(spoiler.get("settings"), dict) else {}
    trade_mode = settings.get("shuffle_trade_items", "off")
    if trade_mode not in ("off", "child", "adult", "both"):
        raise SeedError(f"The spoiler has an unknown trade item mode: {trade_mode!r}")
    from clawshot.generate.trade import effective_families, families, location_names
    from clawshot.patch import trade, trade_claim

    # D8 gates automatic collection reads, not the layout of the saved table. The writer installs the
    # entire family's flags even for a single shuffled source. 0.3.13 installed every requested family.
    selected = families(trade_mode) if generator == "clawshot 0.3.13" else effective_families(trade_mode, placements)
    trade_flags = {name: flag for family in selected for name, flag in trade.flags(family).items()}
    added = [(flag,) for flag in trade_flags.values()]
    if "adult" in selected:
        added.append((trade_claim.STARTED,))
    places = (index or location_index)()
    chests = _chest_hashes(spoiler)
    carrier = _carrier(placements, spoiler.get("patch"), generator)
    added.extend((flag,) for flag in _item_flags(placements, carrier))
    tokens = _token_sources(spoiler)
    scrubs = _scrub_flags()
    catalog = location_catalog()
    trade_labels = location_names(trade_mode, placements)
    checks = []
    unplaced = 0
    untracked = False  # a gift with track entries that this seed's version gate keeps on today's read (D8)
    for name, item in placements.items():
        description = descriptions.get(name, {})
        if not isinstance(description, dict):
            description = {}
        raw_ids = description.get("ids", [])
        ids = tuple(i for i in raw_ids if isinstance(i, str)) if isinstance(raw_ids, list) else ()
        if not ids and name in catalog:
            ids = catalog[name].ids  # older spoilers lack some rows; a check's physical identity is stable (rule 5)
        place = places.get(name)
        if place is None:
            unplaced += 1
        kind, method, flags, hashes, reason, is_added = _classify(
            name, place, ids, chests, tokens, scrubs, track=same_version, trade_flags=trade_flags
        )
        if is_added and name not in trade_flags:
            # seed_step leaves an unmoved gift alone, except for mandatory gate/transaction rewrites.
            rule = _gift_rules()[name]
            if not rule.given or rule.once or rule.purchase or not place or item != place.vanilla:
                added.append(flags)
        track = _gift_track(name) if method == TRACK else ()
        if not same_version and kind == "gift" and _gift_track(name):
            untracked = True
        label = description.get("name") if isinstance(description.get("name"), str) else name
        label = trade_labels.get(name, label)
        where = description.get("where") if isinstance(description.get("where"), str) else ""
        # Old spoilers used the world key and region for unnamed Skulltulas. Keep authored labels and save IDs.
        if kind == "token" and label == name and name in catalog:
            label, where = catalog[name].name, catalog[name].where
        display = item_names.get(item) if isinstance(item_names.get(item), str) else item
        checks.append(
            Check(
                location=name,
                label=label,
                where=where,
                area=place.area if place else OTHER_AREA,
                dungeon=place.dungeon if place else None,
                kind=kind,
                item=item,
                item_label=display,
                method=method,
                flags=flags,
                hashes=hashes,
                reason=reason,
                track=track,
                provisional=any(not entry.accepted for entry in track),
            )
        )
    if unplaced or untracked or (generator and not same_version):
        if same_version:
            note = f"This seed and tracker are both from Clawshot {reading}."
        elif generator:
            made = generator.replace("clawshot ", "Clawshot ", 1)
            note = f"This seed was made with {made}. You're using Clawshot {reading}."
        else:
            note = f"This seed doesn't say which version made it. You're using Clawshot {reading}."
        if unplaced:
            count = "1 check" if unplaced == 1 else f"{unplaced} checks"
            note += f" The tracker doesn't recognize {count}. Look under {OTHER_AREA!r}."
        if untracked:
            # Keep the gift warning identifiable by tracker.audit.
            note += (
                " For some gifts, we need a seed made by this version to tell from your save if you got them."
                " Mark those gifts by hand if they still look open."
            )
        if same_version:
            note += " This is a tracker problem. Please report it."
        elif generator:
            if not unplaced and not untracked:
                note += " Checks that changed between versions may show the wrong status."
            note += " Track this seed with the version that made it"
            note += " to see those checks in their areas." if unplaced else "."
        warnings.append(note)
    counts = _count(placements, places)
    digest = manifest.get("output_sha256")
    metadata = {
        "seed": spoiler.get("seed") if type(spoiler.get("seed")) is int else None,
        "settings_string": spoiler.get("settings_string") if isinstance(spoiler.get("settings_string"), str) else None,
        "generator": generator,
        "tracker_version": reading,
        "layout": layout,
        "root": str(root),
        "seed_dir": str(seed_dir),
        "output_sha256": digest if isinstance(digest, str) else None,
        "short_hash": digest[:12].upper() if isinstance(digest, str) and len(digest) == 64 else None,
        "dungeon_items": settings.get("dungeon_items") if isinstance(settings.get("dungeon_items"), str) else None,
        "shuffle": [s for s in settings.get("shuffle", []) if isinstance(s, str)]
        if isinstance(settings.get("shuffle"), list)
        else [],
        "checks": len(checks),
    }
    user_path = save_folder(root, layout)[0] if resolve_saves else None
    return Seed(
        root=root,
        seed_dir=seed_dir,
        spoiler_path=spoiler_path,
        spoiler_sha256=spoiler_sha256,
        user_path=user_path,
        layout=layout,
        metadata=metadata,
        checks=tuple(checks),
        small_keys=counts["Small Key"],
        boss_keys=counts["Boss Key"],
        maps=counts["Map"],
        compasses=counts["Compass"],
        added_flags=tuple(added),
        optional_flags=_optional_flags(placements, settings, carrier),
        warnings=tuple(warnings),
        entrances=spoiler.get("entrances"),
    )
