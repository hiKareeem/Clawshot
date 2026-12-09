"""Great Fairy fee policy shared by generation, tracking and the RomFS writer."""

import tomllib
from collections.abc import Mapping
from functools import cache
from pathlib import Path
from typing import Any

DATA = Path(__file__).resolve().parents[1] / "data" / "fairy_prices.toml"


@cache
def catalog() -> dict[str, Any]:
    with DATA.open("rb") as stream:
        data = tomllib.load(stream)
    with DATA.with_name("shops.toml").open("rb") as stream:
        data["wallet"] = tomllib.load(stream)["wallet"]
    return data


def prices(policy: str, fixed: int) -> dict[str, int]:
    """All six fountains, independently of whether their gifts are shuffled."""
    if policy not in ("vanilla", "fixed") or type(fixed) is not int or not 0 <= fixed <= 1000:
        raise ValueError("fairy prices require vanilla/fixed and an integer fee from 0 to 1000")
    return {name: fixed if policy == "fixed" else site["price"] for name, site in catalog()["fountain"].items()}


def with_fairy_prices(spec: Mapping[str, Any], policy: str, fixed: int) -> Mapping[str, Any]:
    """Replace only the fee clause; native mode returns the original spec without copying."""
    if policy == "vanilla":
        return spec
    effective = prices(policy, fixed)
    sites = catalog()["fountain"]
    wallet = catalog()["wallet"]
    regions = []
    for region in spec["regions"]:
        rules = region.get("locations", {})
        selected = rules.keys() & sites.keys()
        if not selected:
            regions.append(region)
            continue
        rules = dict(rules)
        for name in sorted(selected):
            old = rules[name]
            native = old if isinstance(old, str) else old["rule"]
            site = sites[name]
            tier = next(entry["rule"] for entry in wallet if effective[name] <= entry["capacity"])
            rule = f"({site['base_rule']}) and ({tier})"
            # prepare() can be applied to an already prepared private spec; never stack wallet clauses.
            if native not in (site["vanilla_rule"], rule):
                raise ValueError(f"{name}: fairy fee rule changed: {native!r}")
            rules[name] = {
                **({} if isinstance(old, str) else old),
                "rule": rule,
                "source": f"fairy_prices.toml: fixed {effective[name]} rupees; {site['source']}",
            }
        regions.append({**region, "locations": rules})
    return {**spec, "regions": regions, "settings": {**spec.get("settings", {}), "fairy_sale_prices": effective}}


def describe(name: str, where: str, price: int) -> str:
    """Update the native fee in directions, retaining every traversal detail."""
    native = f"{catalog()['fountain'][name]['price']} Rupees"
    if where.count(native) != 1:
        raise ValueError(f"{name}: expected one native fee in directions: {where!r}")
    return where.replace(native, f"{price} Rupees", 1)
