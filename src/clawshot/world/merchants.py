"""The three paid NPC checks. Their ordinary repeat sales are never shuffled or discounted."""

from collections.abc import Mapping
from typing import Any

GRANNY = "Kak Granny Buy Blue Potion"
FILLER = "Rupees (5)"
CARPET = "Wasteland Bombchu Salesman"
CARPET_PACK = "Bombchus (10)"
PRICES = {"GC Medigoron": 200, GRANNY: 100, CARPET: 90}
DISCOUNT = 50


def prepare_spec(spec: Mapping[str, Any], mode: str) -> Mapping[str, Any]:
    """Apply the resolved choice before gift admission. Preserve explicit holds and allow repeated preparation."""
    locations = spec.get("locations", {})
    if mode == "vanilla":
        changes = {
            name: {**locations[name], "keep_vanilla": "Normal merchant sales only"}
            for name in PRICES
            if name in locations and locations[name].get("keep_vanilla") is None
        }
    else:
        # A refill is not a bottle-container prize. It contributes one ordinary junk item instead.
        granny = locations.get(GRANNY)
        if not granny or granny.get("vanilla") != "Blue Potion" or granny.get("keep_vanilla") is not None:
            return spec
        changes = {GRANNY: {**granny, "vanilla": FILLER}}
    return {**spec, "locations": {**locations, **changes}} if changes else spec


def describe(name: str, where: str) -> str:
    """Only a shuffled purchase has a different price; leave directions and native stock intact."""
    normal = f"{PRICES[name]} Rupees"
    if where.count(normal) != 1:
        raise ValueError(f"{name}: expected one native price in directions: {where!r}")
    return where.replace(normal, f"{DISCOUNT} Rupees").replace("buy his blade", "buy the shuffled item")
