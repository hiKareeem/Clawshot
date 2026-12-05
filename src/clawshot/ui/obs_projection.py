"""Explicit public inventory fields for the long-lived, read-only OBS credential.

Project the existing spoiler-free snapshot, rather than changing the app tracker's model.
Never copy a whole nested object: future tracker fields must opt into this view deliberately.
"""

import math

STATUSES = frozenset({"idle", "unconfigured", "ok", "ready", "waiting", "stale", "no_save_folder", "error"})
CELL_FIELDS = ("id", "label", "name", "group", "icon", "held", "max_tier", "tier", "count", "basis")
DUNGEON_FIELDS = ("id", "name", "has_boss_key", "has_map", "has_compass", "boss_key", "map", "compass")
_SCALAR_TYPES = (str, int, bool, type(None))


def _fields(data, names):
    return {
        key: value
        for key in names
        if key in data
        and (type(value := data[key]) in _SCALAR_TYPES or (type(value) is float and math.isfinite(value)))
    }


def _cell(cell):
    result = _fields(cell, CELL_FIELDS)
    if cell.get("contents"):
        result["contents"] = [_fields(bottle, ("content",)) for bottle in cell["contents"]]
    return result


def project_obs(data):
    """A fresh, scalar-checked tree containing only values used by the OBS renderer."""
    result = {
        "status": data["status"] if data.get("status") in STATUSES else "error",
        "show_locations": False,
        "warnings": [],
        "state": None,
    }
    if type(data.get("revision")) is int:
        result["revision"] = data["revision"]
    state = data.get("state")
    if state is None:
        return result
    projected = {"show_locations": False, "warnings": []}
    # A seed number is already displayed in the view. Other metadata (including settings) is not.
    projected["seed"] = {
        key: value for key in ("seed", "number") if type(value := state.get("seed", {}).get(key)) is int
    }
    projected["dungeons"] = [
        _fields(dungeon, DUNGEON_FIELDS)
        | {"small_keys": _fields(dungeon.get("small_keys", {}), ("held", "found", "total"))}
        for dungeon in state.get("dungeons", [])
    ]
    projected["dungeon_icons"] = _fields(state.get("dungeon_icons", {}), ("small_key", "boss_key", "map", "compass"))
    for group in ("items", "songs", "rewards"):
        projected[group] = [_cell(cell) for cell in state.get(group, [])]
    projected["hearts"] = _fields(state.get("hearts", {}), ("containers", "capacity", "pieces"))
    projected["skulltula_checks"] = _fields(state.get("skulltula_checks", {}), ("collected", "total", "unknown"))
    projected |= _fields(state, ("tokens",))
    projected["areas"] = [_fields(area, ("name", "collected", "total")) for area in state.get("areas", [])]
    result["state"] = projected
    return result
