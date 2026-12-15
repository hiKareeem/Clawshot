"""Default-off trade family policy shared by the generator, native setup and tracker."""

import tomllib
from collections.abc import Collection, Mapping
from dataclasses import replace
from functools import cache
from pathlib import Path
from typing import Any

from clawshot.generate.fill import FillError, Settings
from clawshot.world.model import World


@cache
def policy() -> dict:
    with (Path(__file__).resolve().parents[1] / "data" / "trade.toml").open("rb") as stream:
        return tomllib.load(stream)


def families(mode: str) -> tuple[str, ...]:
    if mode == "off":
        return ()
    if mode in ("child", "adult"):
        return (mode,)
    if mode == "both":
        return ("child", "adult")
    raise FillError(f"unknown trade item mode: {mode!r}")


def sources(mode: str) -> dict[str, str]:
    return {name: item for family in families(mode) for name, item in policy()[family]["sources"].items()}


def checks(mode: str) -> frozenset[str]:
    selected = set(sources(mode))
    if "adult" in families(mode):
        selected.add("DMT Biggoron")
    return frozenset(selected)


def effective_families(mode: str, shuffled: Collection[str]) -> tuple[str, ...]:
    """Only requested families with an actually shuffled source participate."""
    return tuple(family for family in families(mode) if any(name in shuffled for name in checks(family)))


def location_names(mode: str, shuffled: Collection[str]) -> dict[str, str]:
    """Labels of effectively shuffled sources, without changing their stable world keys."""
    return {
        name: label
        for family in families(mode)
        for name, label in policy()[family].get("check_names", {}).items()
        if name in shuffled
    }


def prepare_spec(spec: Mapping[str, Any], settings: Settings) -> Mapping[str, Any]:
    selected = families(settings.shuffle_trade_items)
    if not selected:
        return spec
    adult = "adult" in selected
    if "adult_trade_shuffle" in settings.logic and settings.logic["adult_trade_shuffle"] is not adult:
        raise FillError("adult_trade_shuffle logic must agree with shuffle_trade_items")
    locations = dict(spec.get("locations", {}))
    location_rules, event_rules, exit_rules = {}, {}, {}
    for family in selected:
        data = policy()[family]
        location_rules.update(data["locations"])
        event_rules.update(data.get("events", {}))
        exit_rules.update(data.get("exits", {}))
        for name, item in data["sources"].items():
            if name not in locations:
                raise FillError(f"Trade items anywhere needs the native source {name!r}")
            info = dict(locations[name])
            info.pop("keep_vanilla", None)
            info["source"] = data["source"]
            info["vanilla"] = item
            locations[name] = info
    regions = []
    for region in spec["regions"]:
        changes = {}
        for table, rules in (("locations", location_rules), ("events", event_rules), ("exits", exit_rules)):
            entries = region.get(table, {})
            replacements = {name: rules[name] for name in entries.keys() & rules.keys()}
            if replacements:
                changes[table] = {**entries, **replacements}
        regions.append({**region, **changes} if changes else region)
    return {
        **spec,
        "settings": {**spec.get("settings", {}), "adult_trade_shuffle": True} if adult else spec.get("settings", {}),
        "locations": locations,
        "regions": regions,
    }


def restrict_settings(world: World, settings: Settings) -> Settings:
    selected = sources(settings.shuffle_trade_items)
    if not selected:
        return settings
    allowed = tuple(policy()["destinations"])
    held = dict(settings.item_location_types)
    for item in selected.values():
        if item not in world.items:
            raise FillError(f"Trade items anywhere needs the native item {item!r}")
        given = held.get(item)
        kinds = tuple(kind for kind in allowed if given is None or kind in given)
        if not kinds:
            raise FillError(f"{item} needs a supported shuffled chest or gift destination")
        held[item] = kinds
    return replace(settings, item_location_types=held)
