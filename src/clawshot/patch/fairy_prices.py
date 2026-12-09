"""Synchronize localized offering variables, wallet comparisons and actual fairy payments.

Native messages interpolate unsaved GreatFairy_Price1..6 Ints in all 16 languages.
Keep those number/grammar controls intact, including retry and shortfall wording.
"""

from collections.abc import Mapping
from functools import partial
from typing import Any

from clawshot.formats import byml, evfl
from clawshot.generate import Settings
from clawshot.patch.gamedata import GAME_DATA_LIST
from clawshot.patch.plan import PatchError
from clawshot.patch.write import FileChanges
from clawshot.save import murmur3_32
from clawshot.world.fairy_prices import catalog, prices

DIN = "Dm_FairyFountain_Din"


def patch_flowchart(fc: evfl.Flowchart, site: Mapping[str, Any], price: int) -> None:
    """Keep choice, shortfall, refusal and every success continuation exactly native."""
    if type(price) is not int or not 0 <= price <= 1000:
        raise PatchError(f"invalid fairy fee: {price!r}")
    names = (site["choice"], site["check"], site["pay"], site["pay_next"])
    if fc.name != site["flow"] or any(sum(e.name == n for e in fc.events) != 1 for n in names):
        raise PatchError(f"{site['flow']}: missing or duplicate fairy fee anchors")
    index = {event.name: i for i, event in enumerate(fc.events)}
    choice, check, pay = (fc.events[index[n]] for n in names[:3])

    def query(event, actor, operation):
        return (
            isinstance(event, evfl.SwitchEvent)
            and fc.actors[event.actor].name == actor
            and fc.actors[event.actor].queries[event.query] == operation
            and sorted(case for case, _ in event.cases) == [0, 1]
        )

    def refusal(event, case, entry):
        target = dict(event.cases)[case]
        if target == evfl.NONE:
            return False
        call = fc.events[target]
        return isinstance(call, evfl.SubFlowEvent) and (call.flowchart or fc.name, call.entry_point) == (DIN, entry)

    if not (
        query(choice, "GameSystemActor", "EventQueryTalkChoice2")
        and not choice.params
        and dict(choice.cases)[0] == index[site["check"]]
        and refusal(choice, 1, "DontPay1")
        and query(check, "PouchSystemActor", "EventQueryHasRuppe")
        and check.params == {"Value": site["price"]}
        and dict(check.cases)[0] == index[site["pay"]]
        and refusal(check, 1, "DontPay2")
        and isinstance(pay, evfl.SubFlowEvent)
        and (pay.flowchart, pay.entry_point) == ("" if fc.name == DIN else DIN, "Pay")
        and pay.params == {"Value": -site["price"]}
        and pay.next == index[site["pay_next"]]
    ):
        raise PatchError(f"{fc.name}: stale fairy payment: {choice!r}, {check!r}, {pay!r}")
    check.params["Value"] = price
    pay.params["Value"] = -price


def _flow(data: bytes, *, site: Mapping[str, Any], price: int) -> bytes:
    document = evfl.read(data)
    if document.flowchart is None:
        raise PatchError(f"{site['flow']}: no fairy flowchart")
    patch_flowchart(document.flowchart, site, price)
    written = evfl.write(document)
    if evfl.read(written) != document:
        raise PatchError(f"{site['flow']}: fairy fee flow failed read-back")
    return written


def _defaults(data: bytes, *, effective: Mapping[str, int]) -> bytes:
    document = byml.load(data)
    rows = document.root["Data"]["Int"]
    edits = []
    for name, site in catalog()["fountain"].items():
        key = murmur3_32(site["variable"].encode())
        found = [row for row in rows if int(row["Hash"]) == key]
        if len(found) != 1 or found[0] != {
            "Hash": byml.U32(key),
            "DefaultValue": byml.I32(site["price"]),
            "ResetTypeValue": byml.I32(8),
            "SaveFileIndex": byml.I32(-1),
        }:
            raise PatchError(f"{site['variable']}: stale unsaved fairy price: {found!r}")
        edits.append((found[0], effective[name]))
    for row, price in edits:
        row["DefaultValue"] = byml.I32(price)
    written = byml.dump(document)
    if difference := byml.difference(document.root, byml.read(written)):
        raise PatchError(f"fairy fee defaults failed read-back: {difference}")
    return written


def changes(settings: Settings) -> FileChanges:
    """No transforms or dump reads in vanilla mode; all six fountains otherwise."""
    if settings.fairy_prices == "vanilla":
        return {}
    effective = prices(settings.fairy_prices, settings.fairy_price)
    return {
        **{
            f"Event/EventFlow/{site['flow']}.bfevfl.zs": partial(_flow, site=site, price=effective[name])
            for name, site in catalog()["fountain"].items()
        },
        GAME_DATA_LIST: partial(_defaults, effective=effective),
    }
