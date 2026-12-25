"""Tracker-only bean rules: one held bean or a permanent receipt for this soil, never global planted credit."""

from collections.abc import Mapping
from dataclasses import replace
from typing import Any

from clawshot.world.load import load_spec
from clawshot.world.model import World
from clawshot.world.rules import Compiler, ItemFacts, Rule


def seller_only(world: World) -> bool:
    """Is the seller the only possible source? Check the pool, never placements."""
    seller = world.locations.get("ZR Magic Bean Salesman")
    if not seller or seller.vanilla != "Buy Magic Bean" or world.settings.get("plant_beans"):
        return False
    sources = {"Magic Bean"}
    sources.update(name for name, item in world.items.items() if item.alias and item.alias[0] == "Magic Bean")
    return not (
        sources.intersection(world.start_items)
        or any(event.name in sources for event in world.events)
        or any(loc is not seller and not loc.n64_only and loc.vanilla in sources for loc in world.locations.values())
    )


def held_world(world: World, planted: frozenset[str], helpers: Mapping[str, Any] | None = None) -> World:
    """Copy only bean-reading rules, preserving the generator world and its existing here()/at() event identities.

    A previously planted spot can be used as adult without visiting it as child again. Other requirements beside
    can_plant_bean still apply; a receipt never grants strength, a song, a bottle or access to another soil.
    """
    rules = [event.rule for event in world.events]
    rules.extend(location.rule for location in world.locations.values())
    rules.extend(exit.rule for region in world.regions.values() for exit in region.exits)
    if not any(rule.reads and "Magic Bean" in rule.reads for rule in rules):
        return world
    raw = helpers if helpers is not None else load_spec()["helpers"]
    bodies = {name: value if isinstance(value, str) else value["rule"] for name, value in raw.items()}
    facts = ItemFacts(
        frozenset(world.items),
        tuple(name for name, item in world.items.items() if item.bottle),
        tuple(name for name, item in world.items.items() if item.medallion),
        tuple(name for name, item in world.items.items() if item.stone),
    )
    compilers: dict[str, Compiler] = {}

    def changed(rule: Rule, region: str) -> Rule:
        if not rule.reads or "Magic Bean" not in rule.reads:
            return rule
        if region not in compilers:
            compiler = Compiler(
                facts,
                {
                    **bodies,
                    "can_plant_bean": "True" if region in planted else "plant_beans or (is_child and Magic_Bean)",
                },
                world.settings,
            )
            # Prime the public compiler with the existing subrule bodies in their creation order. Compiling a
            # bean-reading leaf then refers to exactly the same here()/at() events, not colliding fresh names.
            for event in world.events:
                if event.source == "here()/at()":
                    compiler.compile(f"at({event.region!r}, {event.rule.text})", None, "tracker bean registry")
            compiler.take_subrules()
            compilers[region] = compiler
        return compilers[region].compile(rule.text, region, "tracker bean soil")

    events = [
        replace(event, rule=changed(event.rule, event.region))
        if event.rule.reads and "Magic Bean" in event.rule.reads
        else event
        for event in world.events
    ]
    by_event = {id(old): new for old, new in zip(world.events, events, strict=True)}
    locations = {
        name: replace(location, rule=changed(location.rule, location.region))
        if location.rule.reads and "Magic Bean" in location.rule.reads
        else location
        for name, location in world.locations.items()
    }
    regions = {
        name: replace(
            region,
            events=[by_event[id(event)] for event in region.events if id(event) in by_event],
            locations=[locations[location.name] for location in region.locations],
            exits=[
                replace(exit, rule=changed(exit.rule, name))
                if exit.rule.reads and "Magic Bean" in exit.rule.reads
                else exit
                for exit in region.exits
            ],
        )
        for name, region in world.regions.items()
    }
    return replace(world, regions=regions, locations=locations, events=events)
