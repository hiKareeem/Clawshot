"""Age-stable paired dungeon mouths, compiled before any placement or tracker search."""

import random
import tomllib
from collections.abc import Mapping
from dataclasses import dataclass, replace
from functools import cache
from pathlib import Path
from typing import TYPE_CHECKING, Any

from clawshot.world.model import World

if TYPE_CHECKING:
    from clawshot.generate.fill import Settings

DATA = Path(__file__).resolve().parents[1] / "data" / "dungeon_entrances.toml"
VERSION = 1


@dataclass(frozen=True)
class ActorRef:
    file: str
    hash: int


@dataclass(frozen=True)
class Mouth:
    id: str
    name: str
    group: str
    entry_ages: tuple[str, ...]
    clear_ages: tuple[str, ...]
    outer_region: str
    lobby: str
    return_region: str
    banc: str
    blue_warp: str
    blue_warp_target: str
    source: str
    outer: tuple[ActorRef, ...]
    inner: ActorRef
    return_families: tuple[str, ...] = ()
    fixed_reason: str = ""
    entry_start: str = ""
    entry_event: str = ""
    entry_intro: str = ""
    return_start: str = ""
    return_event: str = ""


@cache
def mouths() -> tuple[Mouth, ...]:
    data = tomllib.loads(DATA.read_text(encoding="utf-8"))
    if data["version"] != VERSION:
        raise ValueError("unsupported dungeon entrance definition version")
    result = tuple(
        Mouth(
            **{
                **row,
                "entry_ages": tuple(row["entry_ages"]),
                "clear_ages": tuple(row["clear_ages"]),
                "outer": tuple(ActorRef(**actor) for actor in row["outer"]),
                "inner": ActorRef(**row["inner"]),
                "return_families": tuple(row.get("return_families", ())),
            }
        )
        for row in data["mouth"]
    )
    if len({mouth.id for mouth in result}) != len(result):
        raise ValueError("duplicate dungeon entrance ID")
    groups: dict[str, tuple[tuple[str, ...], tuple[str, ...]]] = {}
    for mouth in result:
        signature = mouth.entry_ages, mouth.clear_ages
        if groups.setdefault(mouth.group, signature) != signature:
            raise ValueError(f"dungeon entrance group {mouth.group!r} mixes entry/clear ages")
    return result


def connections(seed: int) -> tuple[tuple[str, str], ...]:
    if type(seed) is not int:
        raise ValueError("paired dungeon entrances need an integer seed number")
    rng = random.Random(f"clawshot.dungeon-entrances.v1:{seed}")
    selected = {}
    definitions = mouths()
    for group in dict.fromkeys(mouth.group for mouth in definitions):
        sources = [mouth.id for mouth in definitions if mouth.group == group]
        targets = sources.copy()
        if len(targets) > 1:
            rng.shuffle(targets)
        selected.update(zip(sources, targets, strict=True))
    return tuple((mouth.id, selected[mouth.id]) for mouth in definitions)


def validate(pairs: tuple[tuple[str, str], ...]) -> None:
    definitions = {mouth.id: mouth for mouth in mouths()}
    if tuple(source for source, _ in pairs) != tuple(definitions):
        raise ValueError("dungeon entrance map must name every outer mouth once in canonical order")
    if {target for _, target in pairs} != set(definitions):
        raise ValueError("dungeon entrance map must be a complete destination bijection")
    for source, target in pairs:
        if definitions[source].group != definitions[target].group:
            raise ValueError(f"incompatible dungeon entrance ages: {source} -> {target}")


def prepare_spec(
    spec: Mapping[str, Any], settings: "Settings", seed: int
) -> tuple[Mapping[str, Any], tuple[tuple[str, str], ...]]:
    """Copy only changed graph tables; neither callers' specs nor native/off graphs are mutated."""
    if settings.dungeon_entrances == "off":
        return spec, ()
    from clawshot.generate.fill import FillError

    if settings.areas:
        raise FillError("paired dungeon entrances require the complete world")
    if "ensure_tod_access" in settings.logic:
        raise FillError("paired dungeon entrances derive ensure_tod_access; remove its logic override")
    for flag in ("entrance_shuffle", "shuffle_dungeon_entrances"):
        if settings.logic.get(flag):
            raise FillError(f"paired dungeon entrances retain native approach rules; remove {flag}")
    pairs = connections(seed)
    validate(pairs)
    definitions = {mouth.id: mouth for mouth in mouths()}
    regions = {row["name"]: {**row, "exits": dict(row.get("exits", {}))} for row in spec["regions"]}
    required = {
        name
        for mouth in definitions.values()
        for name in (mouth.outer_region, mouth.lobby, mouth.return_region, mouth.blue_warp, mouth.blue_warp_target)
    }
    if missing := sorted(required - regions.keys()):
        raise FillError(f"paired dungeon entrances need supported complete world regions: {missing}")
    for mouth in definitions.values():
        for parent, target in ((mouth.outer_region, mouth.lobby), (mouth.lobby, mouth.return_region)):
            if target not in regions[parent]["exits"]:
                raise FillError(f"missing native dungeon boundary {parent!r} -> {target!r}")
    # Read all original edges first: rewriting one pair must not change the next pair's donor.
    outgoing = {mouth.id: regions[mouth.outer_region]["exits"].pop(mouth.lobby) for mouth in definitions.values()}
    returning = {mouth.id: regions[mouth.lobby]["exits"].pop(mouth.return_region) for mouth in definitions.values()}
    for source, target in pairs:
        outer, inner = definitions[source], definitions[target]
        regions[outer.outer_region]["exits"][inner.lobby] = outgoing[source]
        regions[inner.lobby]["exits"][outer.return_region] = returning[target]
    for mouth in definitions.values():
        warp = regions[mouth.blue_warp]
        live = [
            (target, rule)
            for target, rule in warp["exits"].items()
            if (rule.get("rule") if isinstance(rule, Mapping) else rule) != "False"
        ]
        if len(live) != 1 or live[0][0] != mouth.blue_warp_target:
            raise FillError(f"unsupported native blue-warp graph for {mouth.name}: {live}")
        # Keep the native landing and its rule/clock metadata; never substitute the front inverse.
        warp["exits"] = dict(live)
    flags = dict(spec.get("flags", {}))
    if "ensure_tod_access" not in flags:
        raise FillError("paired dungeon entrances require the native time-of-day access model")
    flags["ensure_tod_access"] = True
    return {**spec, "flags": flags, "regions": list(regions.values())}, pairs


def attach(world: World, pairs: tuple[tuple[str, str], ...]) -> World:
    if not pairs:
        return world
    validate(pairs)
    definitions = {mouth.id: mouth for mouth in mouths()}
    families = list(world.settings.get("age_return_fill_families", ()))
    for source, target in pairs:
        if source != target and target == "forest":
            families.extend(definitions[source].return_families)
    # Arrival/front-return certificates, not a claim to have audited every native room.
    regions = list(world.settings.get("softlock_verified_regions", ()))
    for mouth in definitions.values():
        if not mouth.fixed_reason:
            regions.extend((mouth.outer_region, mouth.lobby, mouth.return_region, mouth.blue_warp_target))
    return replace(
        world,
        entrances=pairs,
        settings={
            **world.settings,
            "age_return_fill_families": list(dict.fromkeys(families)),
            "softlock_verified_regions": list(dict.fromkeys(regions)),
        },
    )


def metadata(world: World) -> dict[str, Any] | None:
    if not world.entrances:
        return None
    validate(world.entrances)
    definitions = {mouth.id: mouth for mouth in mouths()}
    rows = []
    for source, target in world.entrances:
        outer, inner = definitions[source], definitions[target]
        rows.append(
            {
                "outer_id": source,
                "dungeon_id": target,
                "outer": outer.name,
                "dungeon": inner.name,
                "entry_ages": list(inner.entry_ages),
                "clear_ages": list(inner.clear_ages),
                "native_blue_warp": inner.blue_warp_target,
                "fixed_reason": outer.fixed_reason,
            }
        )
    return {"version": VERSION, "connections": rows}
