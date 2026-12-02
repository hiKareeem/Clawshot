"""Start native Pocket Egg hatching on a real ownership transition, not a check grant.

The native challenge scalar remains hatch compatibility state, never check completion.
Control-flow branches capture pre-grant ownership without a shared mutable scratch flag.
Compose after source and bag compilation, so their resolved commits and capacity effects survive.
These transforms are not public option integration.
"""

from collections.abc import Callable
from dataclasses import replace
from pathlib import Path

from clawshot.census.gifts import FLOW_VERSIONS, flow_files
from clawshot.formats import byml, evfl, zsdic
from clawshot.patch import trade_handins
from clawshot.patch.plan import PatchError
from clawshot.patch.write import FileChanges

EGG = "Item_PocketEgg"
NATIVE_STARTED = "SubEvent_GetSwordBigGoron_IsAfter_Ready_Exp"
COMMITS = {
    "GetPouchContent": ("Event0",),
    "Dm_SY_GetInEvent": ("Event124", "Event442", "Event430"),
}


def receipt_transform(flow: str, commits: tuple[str, ...]) -> Callable[[bytes], bytes]:
    def transform(data: bytes) -> bytes:
        document = evfl.read(data)
        chart = document.flowchart
        if chart is None or chart.name != flow:
            raise PatchError(f"{flow}: unexpected hatch receipt flowchart")
        sites = []
        canonical = set(commits)
        seen = set()
        for index, event in enumerate(chart.events):
            if event.name.startswith("ClawshotHatch"):
                raise PatchError(f"{flow}: hatch receipt adapter already applied")
            if not isinstance(event, evfl.ActionEvent):
                continue
            actor = chart.actors[event.actor]
            if actor.name != "PouchSystemActor" or actor.actions[event.action] != "EventTriggerAddOrRemovePouchContent":
                continue
            params = event.params or {}
            if event.name in canonical:
                if params.get("Num") != 1 or params.get("Actor") != evfl.Argument("ActorName"):
                    raise PatchError(f"{flow}/{event.name}: unsupported native pouch commit: {event}")
                seen.add(event.name)
            elif not event.name.startswith("Clawshot"):
                raise PatchError(f"{flow}/{event.name}: unexpected native pouch commit: {event}")
            content, amount = params.get("Actor"), params.get("Num")
            if content != EGG and not isinstance(content, evfl.Argument):
                continue
            if isinstance(amount, int) and amount <= 0:
                continue
            if not isinstance(amount, (int, evfl.Argument)):
                raise PatchError(f"{flow}/{event.name}: unsupported compiled grant quantity: {amount!r}")
            sites.append((index, event))
        if seen != canonical:
            raise PatchError(f"{flow}: native hatch commit sites differ: {sorted(seen)}")
        for name in ("GameDataActor", "ChallengeSystemActor"):
            if not any(actor.name == name and not actor.secondary_name for actor in chart.actors):
                chart.actors.append(evfl.Actor(name))
        challenge = trade_handins._actor(chart, "ChallengeSystemActor")
        start_action = trade_handins._slot(chart.actors[challenge].actions, "EventExecuteProgressChallengeStep")
        for index, event in sites:
            before = len(chart.events)
            start = len(chart.events)
            chart.events.append(
                evfl.ActionEvent(
                    f"ClawshotHatch{start}",
                    challenge,
                    start_action,
                    event.next,
                    {
                        "ChallengeName": trade_handins.QUEST,
                        "StepName": "StartSubEvent",
                        "IsIgnoreCompletedChallenge": True,
                        "IsWaitEnd": True,
                        "IsIgnoreChallengeProgressUI": True,
                    },
                )
            )
            initialize = trade_handins._query(
                chart,
                "GameDataActor",
                "EventQueryIsGameDataBoolExp",
                {"GameDataName": NATIVE_STARTED},
                [(0, event.next), (1, start)],
            )
            acquired = trade_handins._stock(chart, EGG, initialize, event.next)
            clone = len(chart.events)
            chart.events.append(replace(event, name=f"ClawshotHatch{clone}", next=acquired))
            capture = trade_handins._stock(chart, EGG, index, clone)
            # Include earlier insertions: a previous commit's continuation may reach this site.
            # Exclude the new capture's true edge, which must still reach the original commit.
            trade_handins._redirect(chart, index, capture, limit=before)
        encoded = evfl.write(document)
        if evfl.read(encoded) != document:
            raise PatchError(f"{flow}: hatch receipt flow does not round-trip")
        return encoded

    return transform


def build_receipts(romfs: str | Path) -> FileChanges:
    root = Path(romfs)
    dictionaries = zsdic.Dictionaries.from_romfs(root)
    versions = byml.read(dictionaries.decompress(FLOW_VERSIONS, (root / FLOW_VERSIONS).read_bytes()))["Versions"]
    paths = flow_files(root, versions)
    return {paths[flow]: receipt_transform(flow, commits) for flow, commits in COMMITS.items()}
