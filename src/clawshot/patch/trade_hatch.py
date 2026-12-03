"""Start native Pocket Egg hatching on a real ownership transition, not a check grant.

The native challenge scalar remains hatch compatibility state, never check completion.
Control-flow branches capture pre-grant ownership without a shared mutable scratch flag.
Compose after source and bag compilation, so their resolved commits and capacity effects survive.
These transforms are not public option integration.
"""

from collections.abc import Callable
from pathlib import Path

from clawshot.census.gifts import FLOW_VERSIONS, flow_files
from clawshot.formats import byml, evfl, zsdic
from clawshot.patch import trade_handins, trade_receipts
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
        if any(event.name.startswith("ClawshotHatch") for event in chart.events):
            raise PatchError(f"{flow}: hatch receipt adapter already applied")
        sites = trade_receipts.grant_sites(chart, commits, EGG)
        for name in ("GameDataActor", "ChallengeSystemActor"):
            if not any(actor.name == name and not actor.secondary_name for actor in chart.actors):
                chart.actors.append(evfl.Actor(name))
        challenge = trade_handins._actor(chart, "ChallengeSystemActor")
        start_action = trade_handins._slot(chart.actors[challenge].actions, "EventExecuteProgressChallengeStep")

        def initialize(continuation: int) -> int:
            start = len(chart.events)
            chart.events.append(
                evfl.ActionEvent(
                    f"ClawshotHatch{start}",
                    challenge,
                    start_action,
                    continuation,
                    {
                        "ChallengeName": trade_handins.QUEST,
                        "StepName": "StartSubEvent",
                        "IsIgnoreCompletedChallenge": True,
                        "IsWaitEnd": True,
                        "IsIgnoreChallengeProgressUI": True,
                    },
                )
            )
            return trade_handins._query(
                chart,
                "GameDataActor",
                "EventQueryIsGameDataBoolExp",
                {"GameDataName": NATIVE_STARTED},
                [(0, continuation), (1, start)],
            )

        for index in sites:
            trade_receipts.capture(chart, index, EGG, initialize, prefix="ClawshotHatch")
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
