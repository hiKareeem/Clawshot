"""Keep the first Forest exit and first Prelude lesson from undoing Light Arrows readiness.

The adult Temple walk-in requires AllSage at exactly Step02, written after the Shadow and Spirit awakenings.
Only the two early writers are guarded; their continuations, gifts, scene histories and the Step02 writer remain
native. See plans/rounds/r19-lacs.md for the event chain. No save repair or setting is involved.
"""

from functools import partial
from pathlib import Path

from clawshot.formats import byml, evfl
from clawshot.patch.gamedata import GAME_DATA_LIST
from clawshot.patch.plan import PatchError
from clawshot.patch.write import FileChanges
from clawshot.save import key

_QUEST = "Step_AllSage"
_STEPS = (
    "NotReady",
    "Ready",
    "Step01",
    "Step01_00",
    "Step01_00_01",
    "Step01_00_02",
    "Step01_00_03",
    "Step01_01",
    "Step01_02",
    "Step02",
    "Complete",
)
_QUERY = "EventQueryIsGameDataBoolExp"
# Flow, writer, native continuation, operation suffix, parameter name, target step, quiet/ignore-completed.
_WRITERS = (
    ("Dm_SY_BancChange_EscapeDungeon", "Event208", "Event174", "Progress", "StepName", "Step01_00", True),
    ("AllSage", "Event34", "Event75", "Rollback", "ChallengeStep", "Step01_01", False),
)


def _expression(step: str) -> str:
    return f"Clawshot.AllSage.After.{step}"


def _game_data(data: bytes) -> bytes:
    doc = byml.load(data)
    rows = doc.root["Data"]
    order = [row for row in rows.get("Enum", ()) if row["Hash"] == key(_QUEST)]
    if len(order) != 1 or tuple(order[0]["RawValues"]) != _STEPS or order[0]["Values"] != [key(s) for s in _STEPS]:
        raise PatchError(f"LACS guard: changed native {_QUEST} enum: {order!r}")
    additions = {key(_expression(step)): step for _, _, _, _, _, step, _ in _WRITERS}
    if taken := [row["Hash"] for group in rows.values() for row in group if row.get("Hash") in additions]:
        raise PatchError(f"LACS guard: expression hash already taken: {taken!r}")
    for digest, step in additions.items():
        rows["BoolExp"].append(
            {
                "Hash": byml.U32(digest),
                "ResetTypeValue": byml.I32(0),
                "SaveFileIndex": byml.I32(-1),
                # Native postfix enum comparison: 12 means strictly after, 2 supplies the target literal.
                "Values": [[byml.U64(12), byml.U64(key(_QUEST))], [byml.U64(2), byml.U64(key(step))]],
            }
        )
    result = byml.dump(doc)
    if (difference := byml.difference(doc.root, byml.read(result))) is not None:
        raise PatchError(f"LACS guard: written GameDataList differs: {difference}")
    return result


def _guard(spec: tuple[str, str, str, str, str, str, bool], data: bytes) -> bytes:
    flow, name, continuation, op, field, step, quiet = spec
    doc = evfl.read(data)
    chart = doc.flowchart
    if chart is None or chart.name != flow:
        raise PatchError(f"LACS guard: expected {flow} flowchart")
    index = {event.name: i for i, event in enumerate(chart.events)}
    moved = f"ClawshotAllSage{name}Write"
    if name not in index or continuation not in index or moved in index:
        raise PatchError(f"LACS guard: {flow} missing {name}/{continuation} or already patched")
    at = index[name]
    writer = chart.events[at]
    expected = {
        "ChallengeName": "AllSage",
        field: step,
        "IsWaitEnd": True,
        "IsIgnoreCompletedChallenge": quiet,
        "IsIgnoreChallengeProgressUI": quiet,
    }
    if not isinstance(writer, evfl.ActionEvent) or writer.params != expected or writer.next != index[continuation]:
        raise PatchError(f"LACS guard: changed native {flow}/{name}: {writer!r}")
    actor = chart.actors[writer.actor]
    if (actor.name, actor.secondary_name, actor.actions[writer.action]) != (
        "ChallengeSystemActor",
        "",
        f"EventExecute{op}ChallengeStep",
    ):
        raise PatchError(f"LACS guard: changed native {flow}/{name} action: {actor!r}, {writer!r}")
    readers = [
        i
        for i, actor in enumerate(chart.actors)
        if actor.name == "GameDataActor" and not actor.secondary_name and _QUERY in actor.queries
    ]
    if len(readers) != 1:
        raise PatchError(f"LACS guard: {flow} expected one plain {_QUERY} reader, got {readers!r}")
    reader = readers[0]
    # Keep all inbound indices. True skips only the stale write; false runs the exact original action.
    chart.events[at] = evfl.SwitchEvent(
        name,
        reader,
        chart.actors[reader].queries.index(_QUERY),
        [(0, writer.next), (1, len(chart.events))],
        {"GameDataName": _expression(step)},
    )
    writer.name = moved
    chart.events.append(writer)
    result = evfl.write(doc)
    if evfl.read(result) != doc:
        raise PatchError(f"LACS guard: {flow} does not round-trip")
    return result


def changes(romfs: str | Path) -> FileChanges:
    """Guard the native story as a unit; small synthetic worlds omit both flows."""
    root = Path(romfs)
    paths = [f"Event/EventFlow/{spec[0]}.bfevfl.zs" for spec in _WRITERS]
    missing = [path for path in paths if not (root / path).is_file()]
    if len(missing) == len(paths):
        return {}
    if missing:
        raise PatchError(f"LACS guard: incomplete native story; missing {', '.join(missing)}")
    return {
        GAME_DATA_LIST: _game_data,
        **{path: partial(_guard, spec) for path, spec in zip(paths, _WRITERS, strict=True)},
    }
