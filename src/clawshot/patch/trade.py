"""Selected trade families, with source transactions before compiled receipt captures."""

from collections.abc import Mapping
from dataclasses import dataclass, replace
from pathlib import Path

from clawshot.census.hints import flow_path
from clawshot.generate.trade import families, policy
from clawshot.patch import items as item_actors
from clawshot.patch import (
    trade_availability,
    trade_child,
    trade_claim,
    trade_handins,
    trade_no_spoil,
    trade_presence,
    trade_receipts,
    trade_selector,
    trade_text,
)
from clawshot.patch.gamedata import BuiltFile
from clawshot.patch.write import FileChanges, NewFile


def actor_table(mode: str) -> item_actors.ItemActors:
    """Add canonical producer actors only for the selected trade families."""
    table = item_actors.load()
    selected = families(mode)
    if not selected:
        return table
    extra, sources = {}, {}
    for family in selected:
        data = policy()[family]
        extra.update(data["actors"])
        sources.update((name, data["source"]) for name in data["actors"])
    return replace(table, actors={**table.actors, **extra}, sources={**table.sources, **sources})


def flags(mode: str) -> dict[str, str]:
    selected = families(mode)
    out = {}
    if "child" in selected:
        out.update((check.name, check.flag) for check in trade_child.CHECKS)
    if "adult" in selected:
        checks, _ = trade_handins.load()
        out.update((name, check.flag) for name, check in checks.items())
    return out


@dataclass(frozen=True)
class Build:
    changes: tuple[FileChanges, ...]
    receipts: tuple[FileChanges, ...]
    files: tuple[BuiltFile, ...]
    new_files: dict[str, NewFile]


def build(romfs: str | Path, rewards: Mapping[str, str], *, mode: str = "off") -> Build:
    selected = families(mode)
    if not selected:
        return Build((), (), (), {})
    selector = trade_selector.build(romfs, enabled=True, mode=mode)
    changes = [selector.changes]
    receipts = []
    files = list(selector.files)
    new_files = {}
    actors = actor_table(mode)
    defaults = {name: actors.actor(item) for family in selected for name, item in policy()[family]["sources"].items()}
    changes.extend(trade_text.changes(family=family) for family in selected)
    if "child" in selected:
        child = trade_child.build(
            romfs, {check.name: rewards.get(check.name, defaults[check.name]) for check in trade_child.CHECKS}
        )
        changes.extend(child.changes)
        new_files.update(child.new_files)
    if "adult" in selected:
        checks, _ = trade_handins.load()
        changes.append(trade_no_spoil.build(romfs, enabled=True))
        changes.append(
            trade_handins.build_transactions(
                romfs, {name: rewards.get(name, defaults.get(name, check.vanilla)) for name, check in checks.items()}
            )
        )
        availability = trade_availability.build_routes(romfs)
        del availability[trade_availability.ANJU_SCHEDULE]
        changes.append(availability)
        files.append(trade_availability.build_schedule(romfs))
        claim = trade_claim.build(romfs, enabled=True)
        receipt_paths = {flow_path(romfs, flow) for flow in trade_receipts.COMMITS}
        changes.append({path: transform for path, transform in claim.items() if path not in receipt_paths})
        receipts.append({path: transform for path, transform in claim.items() if path in receipt_paths})
        presence, presence_files = trade_presence.build_presence(romfs, enabled=True)
        changes.append(presence)
        files.extend(presence_files)
    return Build(tuple(changes), tuple(receipts), tuple(files), new_files)
