"""Settings as a seed uses them, and the world they build: the part of the generator other placers (an
Archipelago world) share, kept apart from the fill so it imports only the world and the placement rules."""

from collections.abc import Mapping
from dataclasses import replace
from typing import Any

from clawshot import treasure_game
from clawshot.generate import entrances, key_families, rewards, swords, tokens, trade, trials
from clawshot.generate import start as starting_inventory
from clawshot.generate.fill import SHOP_ONLY_PREFIX, FillError, Settings
from clawshot.generate.progressive import prepare_spec, restrict_settings
from clawshot.world import merchants
from clawshot.world.fairy_prices import with_fairy_prices
from clawshot.world.load import build_world
from clawshot.world.model import World
from clawshot.world.shops import with_shop_prices, with_shop_slots

PHYSICAL_LOGIC = ("gerudo_fortress", "big_poe_count")
"""World logic settings owned by the top-level setting of the same name (round 25): the world reads the seed's
physical value, never its translated default, and a raw logic override may only repeat it, like ``trials_count``."""


def world_spec(spec: Mapping[str, Any], settings: Settings) -> Mapping[str, Any]:
    """The spec cut down to ``settings.areas`` (the regions in those census areas and the area-less start regions,
    whose exits elsewhere then dangle) with ``settings.goal``; the spec unchanged when no areas are given."""
    if not settings.areas:
        return spec
    areas = set(settings.areas)
    regions = [r for r in spec["regions"] if r.get("area") is None or r.get("area") in areas]
    if not any(r.get("area") in areas for r in regions):
        raise FillError(f"no region of the world lies in the areas {sorted(areas)}")
    kept = {name for r in regions for name in r.get("locations", {})}
    locations = {name: info for name, info in spec.get("locations", {}).items() if name in kept}
    return {**spec, "regions": regions, "locations": locations, "goal": settings.goal or spec["goal"]}


def prepare(spec: Mapping[str, Any], settings: Settings, *, seed: int = 0) -> tuple[Settings, World]:
    """The settings as a seed uses them, and the world they build.

    With ``dungeon_items`` ``anywhere`` or ``all_anywhere`` the logic setting ``keysanity`` is set too, where the
    world has it.
    ``open_forest`` and the legacy ``skip_mido`` rule flag derive from the same forest mode the overlay patches.
    With ``Token`` shuffled, Gold Skulltulas become Token checks held to their admitted reward families.
    Native setup also uses this compilation before its pool overrides are known. The UI checks return-kit
    construction against the spec; :func:`generate` checks it against the effective native pool before filling.
    ``seed`` selects partial Ganon trials; zero is the UI/source-contract preview. Six ignores it.
    ``gerudo_fortress`` and ``big_poe_count`` replace the world's settings of the same names (:data:`PHYSICAL_LOGIC`).
    """
    spec = _physical_settings(spec, settings)
    spec = trade.prepare_spec(spec, settings)
    if settings.expensive_merchants != "follow_gifts":
        spec = merchants.prepare_spec(spec, settings.expensive_merchants)
    spec = rewards.prepare_spec(tokens.prepare_spec(prepare_spec(spec), settings), settings)
    spec = key_families.prepare_spec(spec, settings)
    spec = swords.prepare_spec(spec, settings)
    spec = trials.prepare_spec(spec, settings, seed)
    logic = dict(settings.logic)
    if "open_forest" in spec.get("settings", {}):
        if "open_forest" in logic and logic["open_forest"] != settings.forest:
            raise FillError("open_forest logic must agree with the seed's forest setting")
        logic["open_forest"] = settings.forest
    if "skip_mido" in spec.get("settings", {}):
        skipped = settings.forest == "open"
        if "skip_mido" in logic and logic["skip_mido"] != skipped:
            raise FillError("skip_mido logic must agree with the seed's forest setting")
        logic["skip_mido"] = skipped
    if "door_of_time" in spec.get("settings", {}):
        if "door_of_time" in logic and logic["door_of_time"] != settings.door_of_time:
            raise FillError("door_of_time logic must agree with the seed's door_of_time setting")
        logic["door_of_time"] = settings.door_of_time
        for source, target in (
            ("age_return_door_inventory", "age_return_fill_inventory"),
            ("age_return_door_families", "age_return_fill_families"),
        ):
            modes = spec["settings"].get(source, {})
            if source in spec["settings"]:
                logic[target] = modes.get(settings.door_of_time, spec["settings"][target])
    # Preserve released anywhere recipes. Native keysanity is an inert flag after remake overrides;
    # normalize that namespace only for the new mode, not existing small-key seed strings.
    tables = ("settings", "flags") if settings.dungeon_items == "all_anywhere" else ("settings",)
    has_keysanity = any("keysanity" in spec.get(table, {}) for table in tables)
    if settings.dungeon_items in ("anywhere", "all_anywhere") and has_keysanity:
        if logic.get("keysanity") is False:
            raise FillError(f"dungeon_items = {settings.dungeon_items!r} needs the logic setting keysanity = true")
        logic["keysanity"] = True
    settings = replace(settings, logic=logic)
    if "Shop" in settings.shuffle:
        spec = with_shop_slots(spec, settings.shop_slots)
    spec = with_shop_prices(spec, settings.shuffle, settings.shop_prices, settings.cheap_deku_shield)
    settings = _hold_shop_goods(spec, settings)
    spec = with_fairy_prices(spec, settings.fairy_prices, settings.fairy_price)
    spec, connections = entrances.prepare_spec(spec, settings, seed)
    world = entrances.attach(build_world(world_spec(spec, settings), settings.logic), connections)
    if "Chest" in settings.shuffle:
        world = _treasure_game(world)
    if settings.excluded_locations:
        world = _exclude_locations(world, settings)
    settings, world = starting_inventory.prepare(world, settings)
    if settings.shuffle_master_sword and swords.PEDESTAL not in world.locations:
        raise FillError("Master Sword shuffle needs the Temple of Time pedestal within the selected areas")
    settings = rewards.restrict_settings(world, tokens.restrict_settings(world, settings))
    settings = swords.restrict_settings(world, settings)
    settings = trade.restrict_settings(world, settings)
    settings = key_families.restrict_settings(world, restrict_settings(world, settings))
    return settings, world


def _physical_settings(spec: Mapping[str, Any], settings: Settings) -> Mapping[str, Any]:
    """The spec with :data:`PHYSICAL_LOGIC` taken from ``settings``; a differing raw override (value or JSON type,
    so ``True`` never stands for 1) is refused rather than compiled over the game the seed patches."""
    table = spec.get("settings", {})
    owned = {name: getattr(settings, name) for name in PHYSICAL_LOGIC if name in table}
    for name, value in owned.items():
        given = settings.logic.get(name, value)
        if type(given) is not type(value) or given != value:
            raise FillError(
                f"{name} logic must agree with the seed's {name} setting ({value!r}); remove that logic override"
            )
    return {**spec, "settings": {**table, **owned}} if owned else spec


def _treasure_game(world: World) -> World:
    """Compile the first prize's delivery ceiling into the shared placer policy."""
    location = world.locations.get(treasure_game.FIRST_PRIZE)
    if location is None:
        return world
    blocked = {name for name, item in world.items.items() if item.type in treasure_game.HELD_TYPES}
    return replace(
        world,
        locations={
            **world.locations,
            location.name: replace(location, excluded_items=tuple(sorted(blocked | set(location.excluded_items)))),
        },
    )


def _exclude_locations(world: World, settings: Settings) -> World:
    """Compile player exclusions into the same immutable destination constraints every placer reads."""
    unknown = sorted(set(settings.excluded_locations) - world.locations.keys())
    if unknown:
        raise FillError(f"Unknown excluded locations: {unknown}. Use exact world location names.")
    unavailable = [
        name
        for name in settings.excluded_locations
        if world.locations[name].n64_only is not None or world.locations[name].vanilla is None
    ]
    if unavailable:
        raise FillError(f"Excluded locations are not item checks in this world: {unavailable}")
    progression = tuple(name for name, item in world.items.items() if item.progression)
    locations = dict(world.locations)
    for name in settings.excluded_locations:
        loc = locations[name]
        locations[name] = replace(loc, excluded_items=tuple(dict.fromkeys((*loc.excluded_items, *progression))))
    return replace(world, locations=locations)


def _hold_shop_goods(spec: Mapping[str, Any], settings: Settings) -> Settings:
    """Keep bought goods on shop shelves; explicit item/type restrictions cannot move them elsewhere."""
    given = settings.item_location_types
    if unsafe := sorted(
        name for name, kinds in given.items() if name.startswith(SHOP_ONLY_PREFIX) and kinds != ("Shop",)
    ):
        raise FillError(f"item_location_types holds bought goods {unsafe} outside shops; they go only to shop shelves")
    if unsafe := sorted(
        kind
        for kind, items in settings.location_type_items.items()
        if kind != "Shop" and any(item.startswith(SHOP_ONLY_PREFIX) for item in items)
    ):
        raise FillError(f"location_type_items gives {unsafe} checks bought goods, which go only to shop shelves")
    if "Shop" not in settings.shuffle:
        return settings
    held = {name: ("Shop",) for name in spec.get("items", {}) if name.startswith(SHOP_ONLY_PREFIX)}
    return replace(settings, item_location_types={**given, **held})
