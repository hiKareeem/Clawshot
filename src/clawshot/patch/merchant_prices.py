"""Change only the first sale, after gifts has cloned the original transaction for repeat visits."""

import re
from pathlib import Path

from clawshot.formats import evfl, msbt, sarc
from clawshot.patch import text
from clawshot.patch.plan import PatchError
from clawshot.patch.write import FileChanges
from clawshot.world.merchants import DISCOUNT, GRANNY, PRICES

_PRICE_SETTERS = {"GC Medigoron": "Event29", "Wasteland Bombchu Salesman": "Event5", GRANNY: "Event179"}
_GRANNY_FILE = "EventFlowMsg/Npc_Hylia_053_Adult"
_OFFER = "Talk_101"
_FIRST_OFFER = "ClawshotFirstSale"


def discount(fc: evfl.Flowchart, check: str, call: evfl.SubFlowEvent) -> None:
    """Keep the quoted amount, funds query and debit in agreement without editing shared SimpleShop code."""
    normal = PRICES[check]
    events = {event.name: event for event in fc.events}
    setter = events.get(_PRICE_SETTERS[check])
    if (
        not isinstance(setter, evfl.ActionEvent)
        or fc.actors[setter.actor].actions[setter.action] != "EventTriggerSetGameDataInt"
        or setter.params != {"GameDataName": "SimpleShop_Price", "Index": -1, "Value": normal}
    ):
        raise PatchError(f"{check}: unexpected price setter: {setter!r}")
    setter.params["Value"] = DISCOUNT
    if check != GRANNY:
        # Both merchants quote SimpleShop_Price directly. The buyer checks its own Price argument.
        if call.params.get("Price") != normal or call.params.get("MinusRupeeValue") != -normal:
            raise PatchError(f"{check}: unexpected shop price: {call.params!r}")
        call.params.update(Price=DISCOUNT, MinusRupeeValue=-DISCOUNT)
        return

    # Granny quotes a literal before she sets the price. Keep the original label on the repeat graph.
    funds, offer = events.get("Event11"), events.get("Event111")
    if (
        not isinstance(funds, evfl.SwitchEvent)
        or fc.actors[funds.actor].queries[funds.query] != "EventQueryHasRuppe"
        or funds.params != {"Value": normal}
        or call.params.get("PriceGameData") != "SimpleShop_Price"
        or fc.events[setter.next] is not call
        or not isinstance(offer, evfl.ActionEvent)
        or offer.params.get("MessageId") != f"{_GRANNY_FILE}:{_OFFER}"
    ):
        raise PatchError(f"{check}: unexpected purchase: {offer!r}, {funds!r}, {call!r}")
    funds.params["Value"] = DISCOUNT
    offer.params["MessageId"] = f"{_GRANNY_FILE}:{_FIRST_OFFER}"


def _granny_offer(data: bytes) -> bytes:
    path = _GRANNY_FILE + ".msbt"
    files = sarc.read(data)
    if path not in files:
        raise PatchError(f"Missing merchant messages: {path}")
    parts = msbt.read(files[path]).messages.get(_OFFER, [])
    numbers = [number for part in parts if isinstance(part, str) for number in re.findall(r"\d+", part)]
    if numbers not in (["100"], ["１００"]):
        raise PatchError(f"{path}:{_OFFER}: expected one native price of 100, found {numbers}")
    price = str(DISCOUNT)
    if numbers[0] == "１００":
        price = price.translate(str.maketrans("0123456789", "０１２３４５６７８９"))
    offer = [part.replace(numbers[0], price) if isinstance(part, str) else part for part in parts]
    return text.add_messages({path: {_FIRST_OFFER: offer}})(data)


def granny_changes(romfs: str | Path) -> FileChanges:
    return {text.archive_path(language): _granny_offer for language in text.languages(romfs)}
