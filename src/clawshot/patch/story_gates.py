"""Retail bombs and Bombchu Bowling require an owned Bomb Bag, not the Fire Stone quest.

DisplayShop Event327 controls purchase admission; Event372 controls the matching out-of-stock reaction.
The Bazaars also carry the old condition in their ShopParams. Other item, price, capacity and release rules stay.
Kareem approved these always-on bag requirements on 13 December 2026. Richard's dependencies are separate.
"""

from pathlib import Path

from clawshot.formats import byml, evfl, msbt, sarc
from clawshot.patch import text
from clawshot.patch.plan import PatchError
from clawshot.patch.write import FileChanges

SHOP_FLOW = "Event/EventFlow/DisplayShop.bfevfl.zs"
BAZAAR_PACKS = (
    "Pack/Actor/Npc_Hylia_018_Shop_Child.pack.zs",
    "Pack/Actor/Npc_Hylia_018_Shop_Adult.pack.zs",
)
FIRE_COMPLETE = "Get_StoneOfFire_IsCompleted_Exp"
BOMB_BAGS = ("Item_BombBag_Small", "Item_BombBag_Medium", "Item_BombBag_Large")
OWNED_QUERY = "EventQueryIsExistInPouch"
MESSAGE_FILE = "EventFlowMsg/Npc_Kokiri_001_Shop_Child.msbt"
REFUSAL_LABEL = "Clawshot_BombBagRequired"
REFUSAL_MESSAGE = f"{MESSAGE_FILE.removesuffix('.msbt')}:{REFUSAL_LABEL}"
REFUSAL_TEXT = "You need a Bomb Bag\nbefore you can buy bombs."
BOWLING_FLOW = "Event/EventFlow/MiniGame_BombchuBowling.bfevfl.zs"
BOWLING_LABEL = "Clawshot_BowlingBombBagRequired"
BOWLING_MESSAGE = f"{MESSAGE_FILE.removesuffix('.msbt')}:{BOWLING_LABEL}"
BOWLING_TEXT = "You need a Bomb Bag\nto play Bombchu Bowling."
STOCK_MESSAGE_FILES = (
    "EventFlowMsg/Npc_Hylia_018_Shop_Child.msbt",
    "EventFlowMsg/Npc_Hylia_018_Shop_Adult.msbt",
    "EventFlowMsg/Npc_Goron_011_Shop_Child.msbt",
    "EventFlowMsg/Npc_Goron_011_Shop_Adult.msbt",
)


def _bag_gate(chart: evfl.Flowchart, name: str, *, failure: int | None = None) -> None:
    gate = next((event for event in chart.events if event.name == name), None)
    if (
        not isinstance(gate, evfl.SwitchEvent)
        or chart.actors[gate.actor].name != "GameDataActor"
        or chart.actors[gate.actor].queries[gate.query] != "EventQueryIsGameDataBoolExp"
        or gate.params != {"GameDataName": FIRE_COMPLETE}
        or len(gate.cases) != 2
        or {case for case, _ in gate.cases} != {0, 1}
    ):
        raise PatchError(f"Bomb Bag access: changed native {name}: {gate!r}")
    yes, no = (dict(gate.cases)[case] for case in (0, 1))
    if failure is not None:
        no = failure
    pouch = next(i for i, actor in enumerate(chart.actors) if actor.name == "PouchSystemActor")
    query = chart.actors[pouch].queries.index(OWNED_QUERY)
    gate.actor = pouch
    gate.query = query
    gate.params = {"Actor": BOMB_BAGS[0], "Num": 1}
    gate.cases = [(0, yes), (1, len(chart.events))]
    for tier, actor in enumerate(BOMB_BAGS[1:], 1):
        following = no if tier == len(BOMB_BAGS) - 1 else len(chart.events) + 1
        chart.events.append(
            evfl.SwitchEvent(
                f"Clawshot_{name}_BombBag_{tier}", pouch, query, [(0, yes), (1, following)], {"Actor": actor, "Num": 1}
            )
        )


def shop_bombs(data: bytes) -> bytes:
    """Require a held bag and explain its absence without the old bomb-production story dialogue."""
    document = evfl.read(data)
    chart = document.flowchart
    if chart is None or chart.name != "DisplayShop":
        raise PatchError("Bomb sales: expected the DisplayShop flowchart")
    by_name = {event.name: event for event in chart.events}
    refusal = by_name.get("Event326")
    if (
        not isinstance(refusal, evfl.ActionEvent)
        or chart.actors[refusal.actor].actions[refusal.action] != "EventTalk"
        or refusal.params is None
    ):
        raise PatchError(f"Bomb sales: changed native bag refusal: {refusal!r}")
    refusal.params["MessageId"] = REFUSAL_MESSAGE
    refusal.params["ChangeMstxtForActor"] = False
    for name, flag in (("Event21", "Market_Shop_SelectBomb"), ("Event26", "GoronCity_Shop_SelectBomb")):
        call = by_name.get(name)
        if (
            not isinstance(call, evfl.SubFlowEvent)
            or call.flowchart != ""
            or call.entry_point != "OutOfStock_Talk"
            or call.params is None
            or call.params.get("GameDataName") != flag
        ):
            raise PatchError(f"Bomb sales: changed native stock talk: {call!r}")
        for field in ("MessageId_FirstTalk", "MessageId_SecondTalk"):
            member, _ = call.params[field].split(":")
            call.params[field] = f"{member}:{REFUSAL_LABEL}"
    # Keep both native continuations: stock talk sets SelectBomb, then restores emotion/animation and returns.
    for name in ("Event327", "Event372"):
        _bag_gate(chart, name)
    result = evfl.write(document)
    if evfl.read(result) != document:
        raise PatchError("Bomb sales: edited DisplayShop does not read back")
    return result


def bowling(data: bytes) -> bytes:
    """Keep the ten-rupee fee, loan and prizes; a missing bag replaces the old closed-for-deliveries reply."""
    document = evfl.read(data)
    chart = document.flowchart
    if chart is None or chart.name != "MiniGame_BombchuBowling":
        raise PatchError("Bowling: expected the MiniGame_BombchuBowling flowchart")
    refusal_index = next(i for i, event in enumerate(chart.events) if event.name == "Event182")
    refusal = chart.events[refusal_index]
    if (
        not isinstance(refusal, evfl.ActionEvent)
        or chart.actors[refusal.actor].actions[refusal.action] != "EventTalk"
        or refusal.params is None
    ):
        raise PatchError(f"Bowling: changed native closed reply: {refusal!r}")
    refusal.params["MessageId"] = BOWLING_MESSAGE
    refusal.params["ChangeMstxtForActor"] = False
    # Its old tail only speaks about unavailable Goron deliveries; it has no game, payment or quest operation.
    refusal.next = evfl.NONE
    _bag_gate(chart, "Event137", failure=refusal_index)
    result = evfl.write(document)
    if evfl.read(result) != document:
        raise PatchError("Bowling: edited admission does not read back")
    return result


def bazaar_release(data: bytes) -> bytes:
    """Remove only the Fire-completion stock condition, including inherited ShopParam members.

    The selected item's DisplayShop gate now supplies the bag requirement. Leaving a bag requirement on the
    physical shelf would incorrectly restrict a non-bomb item shuffled onto it.
    """
    pack = sarc.read(data)
    for path, content in pack.items():
        if not path.startswith("Component/ShopParam/"):
            continue
        document = byml.load(content)
        changed = False
        for goods in document.root.get("GoodsList", []):
            release = goods.get("Release", {})
            if release.get("SoldOutGameData") != FIRE_COMPLETE:
                continue
            del release["SoldOutGameData"]
            release.pop("IsCheckSoldOutGameData", None)
            if not release:
                del goods["Release"]
            changed = True
        if changed:
            pack[path] = byml.dump(document)
            if difference := byml.difference(document.root, byml.read(pack[path])):
                raise PatchError(f"Bomb sales: {path} failed read-back: {difference}")
    result = sarc.write(pack)
    if sarc.read(result) != pack:
        raise PatchError("Bomb sales: Bazaar pack failed read-back")
    return result


def refusal_text(data: bytes) -> bytes:
    """Add our English bag requirements without replacing a native seller's messages."""
    files = sarc.read(data)
    base = msbt.read(files[MESSAGE_FILE])
    template = base.messages["Shop_03"]
    for member in (MESSAGE_FILE, *STOCK_MESSAGE_FILES):
        document = base if member == MESSAGE_FILE else msbt.read(files[member])
        additions = [(REFUSAL_LABEL, REFUSAL_TEXT)]
        if member == MESSAGE_FILE:
            additions.append((BOWLING_LABEL, BOWLING_TEXT))
        for label, body in additions:
            if label in document.messages:
                raise PatchError(f"Bomb Bag access: {member} message {label} already exists")
            document.messages[label] = text.keep_style(template, [body])
        written = msbt.write(document)
        if msbt.read(written) != document:
            raise PatchError(f"Bomb sales: {member} requirement message failed read-back")
        files[member] = written
    result = sarc.write(files)
    if sarc.read(result) != files:
        raise PatchError("Bomb sales: message archive failed read-back")
    return result


def changes(romfs: str | Path) -> FileChanges:
    """Apply to every seed, including an unshuffled shop inventory."""
    return {
        SHOP_FLOW: shop_bombs,
        BOWLING_FLOW: bowling,
        **dict.fromkeys(BAZAAR_PACKS, bazaar_release),
        **{text.archive_path(language): refusal_text for language in text.languages(romfs)},
    }
