"""Saved timed-item receipt state, separate from the tick/expiry controller and public integration."""

from collections.abc import Callable
from dataclasses import dataclass
from functools import partial
from pathlib import Path

from clawshot.census.gifts import FLOW_VERSIONS, flow_files
from clawshot.formats import byml, evfl, zsdic
from clawshot.patch import gifts, trade_handins, trade_hatch, trade_receipts
from clawshot.patch.gamedata import GAME_DATA_LIST
from clawshot.patch.plan import PatchError
from clawshot.patch.write import FileChanges


@dataclass(frozen=True)
class TimedItem:
    name: str
    actor: str
    frames: int

    def field(self, state: str) -> str:
        return f"Clawshot.Trade.{self.name}.{state}"


# Native SubEvent_GetSwordBigGoron/Event24, Event30, Event38; 60Hz frame units.
# Order is also the provisionally approved HUD tie order, not an acquisition queue.
TIMED_ITEMS = (
    TimedItem("Mushroom", "Item_OddMushroom", 14400),
    TimedItem("Frog", "Item_EyeballFrog", 9000),
    TimedItem("Eyedrops", "Item_EyeDrop", 12600),
)
_BOOL_STATES = ("Licensed", "Active", "Expired")
_PREFIX = "ClawshotClock"


def state_transform(data: bytes) -> bytes:
    document = byml.load(data)
    gifts.add_flags(document.root, [item.field(state) for item in TIMED_ITEMS for state in _BOOL_STATES])
    gifts._add_saved_scalars(document.root, [item.field("Remaining") for item in TIMED_ITEMS], "Float")
    encoded = byml.dump(document)
    if (difference := byml.difference(document.root, byml.read(encoded))) is not None:
        raise PatchError(f"trade timing: saved state does not round-trip: {difference}")
    return encoded


def _initialize(chart: evfl.Flowchart, item: TimedItem, continuation: int) -> int:
    actor = trade_handins._actor(chart, "GameDataActor")
    target = continuation
    # Active is published last, after the whole new deadline is initialized.
    actions = (
        ("EventTriggerSetGameDataFloat", item.field("Remaining"), float(item.frames)),
        ("EventTriggerSetGameDataBool", item.field("Licensed"), True),
        ("EventTriggerSetGameDataBool", item.field("Expired"), False),
        ("EventTriggerSetGameDataBool", item.field("Active"), True),
    )
    for command, field, value in reversed(actions):
        index = len(chart.events)
        chart.events.append(
            evfl.ActionEvent(
                f"{_PREFIX}{item.name}{index}",
                actor,
                trade_handins._slot(chart.actors[actor].actions, command),
                target,
                {"GameDataName": field, "Index": -1, "Value": value},
            )
        )
        target = index
    return target


def receipt_transform(flow: str, commits: tuple[str, ...]) -> Callable[[bytes], bytes]:
    """Compose after source/bag/hatch compilation; preserve their exact grant continuations."""

    def transform(data: bytes) -> bytes:
        document = evfl.read(data)
        chart = document.flowchart
        if chart is None or chart.name != flow:
            raise PatchError(f"{flow}: unexpected timed receipt flowchart")
        if any(event.name.startswith(_PREFIX) for event in chart.events):
            raise PatchError(f"{flow}: timed receipt adapter already applied")
        if not any(actor.name == "GameDataActor" and not actor.secondary_name for actor in chart.actors):
            chart.actors.append(evfl.Actor("GameDataActor"))
        for item in TIMED_ITEMS:
            initialize = partial(_initialize, chart, item)
            for index in trade_receipts.grant_sites(chart, commits, item.actor):
                trade_receipts.capture(chart, index, item.actor, initialize, prefix=f"{_PREFIX}{item.name}")
        encoded = evfl.write(document)
        if evfl.read(encoded) != document:
            raise PatchError(f"{flow}: timed receipt flow does not round-trip")
        return encoded

    return transform


def build_receipts(romfs: str | Path) -> FileChanges:
    root = Path(romfs)
    dictionaries = zsdic.Dictionaries.from_romfs(root)
    versions = byml.read(dictionaries.decompress(FLOW_VERSIONS, (root / FLOW_VERSIONS).read_bytes()))["Versions"]
    paths = flow_files(root, versions)
    return {
        GAME_DATA_LIST: state_transform,
        **{paths[flow]: receipt_transform(flow, commits) for flow, commits in trade_hatch.COMMITS.items()},
    }
