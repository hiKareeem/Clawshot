"""Explicit application-only reuse of settings, never cross-version seed reproduction."""

import base64
import binascii
import json
import zlib
from copy import deepcopy
from dataclasses import asdict, dataclass
from functools import cache
from importlib.metadata import version
from pathlib import Path

from clawshot.app.preset_words import text
from clawshot.app.schema import _rows, form_payload, validate, validate_value
from clawshot.app.sharing import import_settings, player_settings, unwrap_settings
from clawshot.app.updates import is_newer, parse_version
from clawshot.generate import Settings
from clawshot.generate.fill import require_trade_mode
from clawshot.patch import gifts
from clawshot.settings import validate_logic_overrides
from clawshot.world.load import build_world, load_spec

MAX_TEXT = 32768
MAX_DECODED = 256 * 1024
INTERNAL_FIELDS = frozenset(
    ("logic", "areas", "goal", "item_location_types", "exclusive_location_types", "location_type_items")
)
RELEASES_PATH = Path(__file__).with_name("settings_releases.json")


@dataclass(frozen=True)
class Rename:
    """One source-version-scoped key/value migration; dotted paths may address logic keys."""

    old: str
    new: str
    since: str
    through: str
    values: tuple[tuple[object, object], ...] = ()


# No released setting rename has been identified. Add verified migrations here, with tagged fixtures.
RENAMES: tuple[Rename, ...] = ()


def _json(value) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, allow_nan=False)


def check_renames(rules: tuple[Rename, ...]) -> None:
    sources = set()
    targets = set()
    for rule in rules:
        first, last = parse_version(rule.since), parse_version(rule.through)
        if not first or not last or first > last or not rule.old or not rule.new:
            raise ValueError("invalid settings migration range/path")
        if rule.old in sources or rule.new in targets or rule.old == rule.new:
            raise ValueError("ambiguous settings migration")
        sources.add(rule.old)
        targets.add(rule.new)
        if len({_json(old) for old, _ in rule.values}) != len(rule.values):
            raise ValueError("ambiguous settings value migration")
    if sources & targets:
        raise ValueError("chained or cyclic settings migrations are not allowed")


def _parent(values: dict, path: str):
    parts = path.split(".")
    node = values
    for part in parts[:-1]:
        child = node.get(part)
        if not isinstance(child, dict):
            return None, parts[-1]
        node[part] = node = dict(child)  # copy only ancestors a migration may modify
    return node, parts[-1]


def _migrate(values: dict, source_version: str, report: dict, rules: tuple[Rename, ...], known: dict) -> dict:
    check_renames(rules)
    result = dict(values)
    source = parse_version(source_version)
    for rule in rules:
        if source is None or not parse_version(rule.since) <= source <= parse_version(rule.through):
            continue
        parent, key = _parent(result, rule.old)
        if parent is None or key not in parent:
            continue
        old_value = parent.pop(key)
        target, target_key = _parent(result, rule.new)
        if target is None:
            # Only a top-level setting or a logic override is a migration destination.
            if rule.new.startswith("logic.") and isinstance(result.get("logic", {}), dict):
                target = result.setdefault("logic", {})
            else:
                raise ValueError("invalid settings migration destination")
        if target_key in target:
            report["lost"].append(text("collision", old_setting=rule.old, new_setting=rule.new))
            continue
        value = old_value
        for old, new in rule.values:
            if _json(old_value) == _json(old):
                value = deepcopy(new)
                report["renamed"].append(
                    text(
                        "translated",
                        setting=rule.new,
                        old_value=_display(known.get(rule.new, {}), old, known),
                        new_value=_display(known.get(rule.new, {}), new, known),
                    )
                )
                break
        target[target_key] = value
        report["renamed"].append(
            text(
                "renamed",
                old_setting=rule.old,
                new_setting=rule.new,
                value=_display(known.get(rule.new, {}), value, known),
            )
        )
    return result


@cache
def release_snapshots() -> dict:
    """Bundled release defaults, collected with each tag's own Settings implementation."""
    return json.loads(RELEASES_PATH.read_text(encoding="utf-8"))


def _read_string(value: str) -> tuple[str, dict]:
    if not isinstance(value, str):
        raise ValueError(text("bad_string"))
    if len(value) > MAX_TEXT:
        raise ValueError(text("too_large"))
    prefix, separator, canonical = unwrap_settings(value).partition(":")
    source = prefix.removeprefix("Clawshot-")
    if not separator or not prefix.startswith("Clawshot-") or parse_version(source) is None:
        raise ValueError(text("bad_string"))
    if canonical == "CS1":
        return source, {}
    if not canonical.startswith("CS1."):
        raise ValueError(text("bad_string"))
    try:
        encoded = canonical[4:]
        compressed = base64.b64decode(encoded + "=" * (-len(encoded) % 4), altchars=b"-_", validate=True)
        decoder = zlib.decompressobj()
        raw = decoder.decompress(compressed, MAX_DECODED + 1)
        if len(raw) > MAX_DECODED or decoder.unconsumed_tail:
            raise ValueError(text("too_large"))
        if not decoder.eof or decoder.unused_data:
            raise ValueError(text("bad_string"))
        decoded = json.loads(raw)
        if not isinstance(decoded, dict):
            raise ValueError(text("bad_string"))
        _json(decoded)  # reject NaN/Infinity, including nested values
    except (binascii.Error, zlib.error, UnicodeError, ValueError, TypeError, RecursionError) as error:
        if str(error) == text("too_large"):
            raise
        raise ValueError(text("bad_string")) from error
    return source, decoded


def _plain_label(info: dict) -> str:
    return info["label"].removesuffix(" (JSON object)").removesuffix(" (JSON array)")


def _display(info: dict, value, known: dict | None = None) -> str:
    """Use the control's labels, never serialized JSON, in player-facing reports."""
    if type(value) is bool:
        return text("on" if value else "off")
    if value is None or (isinstance(value, (str, tuple, list, dict)) and not value):
        return text("none")
    if isinstance(value, dict):
        metadata = known or {}
        return "; ".join(
            f"{_plain_label(metadata[key]) if key in metadata else key}: "
            f"{_display(metadata.get(key, {}), member, known)}"
            for key, member in value.items()
        )
    labels = {str(option["value"]): option["label"] for option in info.get("options", ())}
    if isinstance(value, (tuple, list)):
        return ", ".join(labels.get(str(part)) or _display({}, part, known) for part in value)
    return labels.get(str(value), str(value))


def _structural(key: str, value) -> bool:
    """Advanced JSON controls have no choice metadata; retain structurally usable siblings."""
    if key in ("areas", "exclusive_location_types"):
        return isinstance(value, (tuple, list)) and all(isinstance(part, str) for part in value)
    if key in ("item_location_types", "location_type_items", "logic"):
        return isinstance(value, dict)
    if key == "goal":
        return value is None or isinstance(value, str)
    return True


def carry_values(
    values: dict,
    *,
    source_version: str,
    known_options: list[str] | None,
    logic_defaults: dict | None = None,
    spec: dict | None = None,
    rules: tuple[Rename, ...] | None = None,
) -> dict:
    """Filter leaves first; preserve mutually conflicting supported choices for manual correction."""
    # Unlike retired preferences, a requested shuffle must not silently disappear in the hidden-field filter.
    require_trade_mode(values.get("shuffle_trade_items", "off"))
    rows = _rows()
    known = {row["key"]: row for row in rows}
    defaults = asdict(Settings())
    merged = deepcopy(defaults)
    report = {"lost": [], "renamed": [], "added": [], "missing": [], "notice": "", "details": []}
    selected_spec = load_spec() if spec is None else spec
    migrated = _migrate(values, source_version, report, RENAMES if rules is None else rules, known)
    raw_logic = migrated.get("logic")
    raw_logic = raw_logic if isinstance(raw_logic, dict) else {}
    implicit_logic = {}
    for info in rows:
        override = info.get("logic_override")
        if override and override in (logic_defaults or {}) and override not in raw_logic:
            old_default = logic_defaults[override]
            if type(old_default) is bool and old_default != info["default"]:
                implicit_logic[override] = old_default
    merged["logic"].update(implicit_logic)
    shuffle = migrated.get("shuffle")
    if (
        isinstance(shuffle, (tuple, list))
        and all(isinstance(part, str) for part in shuffle)
        and set(gifts.GIFT_TYPES).issubset(shuffle)
    ):
        migrated["shuffle"] = [kind for kind in shuffle if kind not in gifts.GIFT_TYPES] + [gifts.SHUFFLE]
    for key, value in migrated.items():
        info = known.get(key)
        if info is None:
            report["lost"].append(text("removed", setting=key))
            continue
        if info.get("hidden"):
            if value != defaults.get(key):
                report["lost"].append(
                    text("retired", setting=_plain_label(info), default=_display(info, defaults[key], known))
                )
            continue
        if "logic_override" in info:
            # Saved canonical entries never contain projections; tolerate old presentation records too.
            try:
                validate_value(info, value)
            except ValueError:
                report["lost"].append(
                    text(
                        "invalid",
                        setting=_plain_label(info),
                        old_value=_display(info, value, known),
                        default=_display(info, info["default"], known),
                    )
                )
                continue
            if info["logic_override"] not in raw_logic and (
                value != info["default"] or info["logic_override"] in implicit_logic
            ):
                merged["logic"][info["logic_override"]] = value
            continue
        array = key in ("areas", "exclusive_location_types")
        if (info["kind"] == "multi" or array) and isinstance(value, (tuple, list)):
            allowed = None
            if info.get("display") == "locations":
                allowed = set(build_world(selected_spec).locations)
            accepted = []
            for member in value:
                try:
                    if array:
                        if not isinstance(member, str):
                            raise ValueError("removed name")
                    else:
                        validate_value(info, [member])
                    if allowed is not None and member not in allowed:
                        raise ValueError("removed location")
                except (ValueError, TypeError):
                    report["lost"].append(
                        text("invalid_member", setting=_plain_label(info), old_value=_display(info, member, known))
                    )
                else:
                    accepted.append(member)
            merged[key] = accepted
            continue
        try:
            validate_value(info, value)
            if not _structural(key, value):
                raise ValueError("incompatible setting structure")
        except (ValueError, TypeError):
            report["lost"].append(
                text(
                    "invalid",
                    setting=_plain_label(info),
                    old_value=_display(info, value, known),
                    default=_display(info, defaults[key], known),
                )
            )
            continue
        if key == "logic":
            for override, chosen in value.items():
                try:
                    validate_logic_overrides(selected_spec, {override: chosen})
                except (ValueError, TypeError):
                    report["lost"].append(
                        text(
                            "invalid_logic",
                            setting=f"logic.{override}",
                            old_value=_display(known.get(override, {}), chosen, known),
                        )
                    )
                else:
                    merged[key][override] = deepcopy(chosen)
        elif key in ("item_location_types", "location_type_items"):
            accepted = {}
            for name, members in value.items():
                if not isinstance(name, str) or not isinstance(members, (tuple, list)):
                    report["lost"].append(
                        text(
                            "invalid_member",
                            setting=_plain_label(info),
                            old_value=_display(info, {name: members}, known),
                        )
                    )
                    continue
                accepted[name] = [member for member in members if isinstance(member, str)]
                for member in members:
                    if not isinstance(member, str):
                        report["lost"].append(
                            text(
                                "invalid_member",
                                setting=f"{_plain_label(info)}.{name}",
                                old_value=_display(info, member, known),
                            )
                        )
            merged[key] = accepted
        else:
            merged[key] = deepcopy(value)
    source_keys = set(known_options if known_options is not None else migrated)
    source_keys.update(info["key"] for info in rows if info.get("logic_override") in raw_logic)
    for rule in RENAMES if rules is None else rules:
        if (
            rule.old in source_keys
            and rule.new in known
            and parse_version(source_version) is not None
            and parse_version(rule.since) <= parse_version(source_version) <= parse_version(rule.through)
        ):
            source_keys.add(rule.new)
    if known_options is None:
        report["notice"] = text("unknown_defaults", version=source_version)
    try:
        settings = validate(merged, spec=selected_spec)
    except ValueError as error:
        payload = form_payload(merged) | {
            "settings_string": "",
            "share_string": "",
            "valid": False,
            "error": str(error),
        }
    else:
        payload = player_settings(settings) | {"valid": True, "error": ""}
    for info in rows:
        key = info["key"]
        if info.get("hidden"):
            continue
        value = payload["values"][key]
        default = defaults.get(key, info["default"])
        if key in INTERNAL_FIELDS:
            if key == "logic" and value:
                # The form already shows these switches. Filter only the report, not the saved choices.
                switches = {row["logic_override"] for row in rows if "logic_override" in row and not row.get("hidden")}
                value = {name: choice for name, choice in value.items() if name not in switches}
            if _json(value) != _json(default):
                report["details"].append(text("detail", setting=_plain_label(info), value=_display(info, value, known)))
        elif key not in source_keys:
            # Unknown sources cannot distinguish omitted defaults from newly introduced controls.
            section = "added" if known_options is not None else "missing"
            if _json(value) == _json(info["default"]):
                row = text("added", setting=_plain_label(info), default=_display(info, value, known))
            else:
                row = text("detail", setting=_plain_label(info), value=_display(info, value, known))
            report[section].append(row)
    if payload["valid"] and not (report["lost"] or report["renamed"] or report["added"]):
        if report["details"] and source_version == version("clawshot"):
            # Advanced choices alone aren't a migration when reloading a current preset.
            report["details"].clear()
        elif payload["values"]["logic"] and not any(report.values()) and is_newer(version("clawshot"), source_version):
            # An older preset whose only details were switches still gets a report.
            report["notice"] = text("clean")
    return payload | {"source_version": source_version, "report": report}


def carry_string(value: str, *, spec: dict | None = None) -> dict:
    source, overrides = _read_string(value)
    current = version("clawshot")
    if not is_newer(current, source):
        # Same-version callers still use strict validation; newer versions retain the existing refusal.
        settings = import_settings(value, spec=spec)
        payload = player_settings(settings) | {"valid": True, "error": ""}
        return payload | {
            "source_version": source,
            "report": {"lost": [], "renamed": [], "added": [], "missing": [], "notice": "", "details": []},
        }
    releases = release_snapshots()
    release = releases["versions"].get(source)
    if release is None:
        values, options = overrides, None
        logic_defaults = None
    else:
        snapshot = releases["snapshots"][release["snapshot"]]
        values, options = snapshot["values"] | overrides, snapshot["known_options"]
        logic_defaults = snapshot.get("logic_defaults")
    return carry_values(values, source_version=source, known_options=options, logic_defaults=logic_defaults, spec=spec)


def preset_record(values: dict, *, spec: dict | None = None) -> dict:
    """Capture choices, including default-valued fields, never an effective seed or projected switch."""
    rows = _rows()
    return {
        "generator_version": version("clawshot"),
        "values": asdict(validate(values, spec=spec)),
        "known_options": [info["key"] for info in rows if not info.get("hidden")],
        "logic_defaults": {info["logic_override"]: info["default"] for info in rows if "logic_override" in info},
    }
