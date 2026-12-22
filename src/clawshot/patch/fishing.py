"""Any-size first fishing prizes; original grants, once flags, repeats and records stay native."""

from clawshot.formats import evfl
from clawshot.patch.plan import PatchError
from clawshot.patch.write import FileChanges

FLOW = "Event/EventFlow/MiniGame_Fishing.bfevfl.zs"
MESSAGES = "EventFlowMsg/MiniGame_Fishing.msbt"
CHILD_PRIZE = "MiniGame_Fishing_GetHeartPiece"
ADULT_PRIZE = "MiniGame_Fishing_GetGoldScale"
SINKING_LURE = "MiniGame_Fishing_UseSinkingLure"
PREFIX = "ClawshotFishingAnySize_"

# Native English fingerprints and the start of the independently marked reward name.
# event_lines validates the native line, names its prize, then changes only this prefix.
KEEPER_LINES = {
    "Talk_153": (
        "c234c09d1b543862",
        73,
        "Bring me any fish caught with the normal lure,\nand I'll give ya a beautiful ",
    ),
    "Talk_154": (
        "dbeca729597f8d0d",
        74,
        "Bring me any fish caught with the normal lure,\nand I'll give ya a fantastic ",
    ),
}

# Approved introduction edits: native fingerprint, text span start/length, replacement.
# Fees, page breaks and other controls are retained by the common mark editor.
INTRO_LINES = {
    "Talk_01": (
        "65bdd4e8bff974d2",
        82,
        59,
        "! Keep any fish caught with the normal lure\nfor your first prize!",
    ),
    "Talk_01_2": (
        "5972022b9094c5e5",
        82,
        59,
        "! Keep any fish caught with the normal lure\nfor your first prize!",
    ),
    "Talk_51": (
        "09e4033cf309af52",
        94,
        52,
        "Keep any fish caught with the normal lure\nfor your first prize.",
    ),
    "Talk_129": (
        "74a17200afdc5a15",
        99,
        53,
        "Keep any fish caught with the normal lure\nfor your first prize!",
    ),
    "Talk_129_2": (
        "dfff819229c5bbb2",
        99,
        53,
        "Keep any fish caught with the normal lure\nfor your first prize!",
    ),
}


def patch(data: bytes) -> bytes:
    """Redirect only the ordinary-fish edge, never a grant, collection flag or record action."""
    document = evfl.read(data)
    chart = document.flowchart
    if chart is None or chart.name != "MiniGame_Fishing":
        raise PatchError("Fishing prizes: missing native MiniGame_Fishing flowchart")
    indices = {event.name: index for index, event in enumerate(chart.events)}
    if len(indices) != len(chart.events) or any(name.startswith(PREFIX) for name in indices):
        raise PatchError("Fishing prizes: duplicate event name or an already installed selector")

    def switch(name, actor, query, params, cases):
        index = indices.get(name)
        if index is None:
            raise PatchError(f"Fishing prizes: missing native {name}")
        event = chart.events[index]
        if not isinstance(event, evfl.SwitchEvent):
            raise PatchError(f"Fishing prizes: {name} is not its native query: {event}")
        operation = chart.actors[event.actor]
        expected = [(case, indices.get(target)) for case, target in cases]
        if (
            operation.name != actor
            or operation.queries[event.query] != query
            or event.params != params
            or event.cases != expected
            or any(target is None for _, target in expected)
        ):
            raise PatchError(f"Fishing prizes: {name} native boundary differs: {event}")
        return event

    boolean = "EventQueryIsGameDataBool"
    integer = "EventQueryIsGameDataInt"
    gate = switch(
        "Event226",
        "GameDataActor",
        boolean,
        {"GameDataName": "MiniGame_Fishing_KeepLoach", "Index": -1},
        [(0, "Event346"), (1, "Event581")],
    )
    age = switch(
        "Event112",
        "Player_Event",
        "EventQueryPlayerIsChild",
        None,
        [(0, "Event134"), (1, "Event208")],
    )
    for name, size, targets in (
        ("Event581", 40, ("Event415", "Event489", "Event489")),
        ("Event489", 50, ("Event131", "Event112", "Event112")),
        ("Event585", 60, ("Event385", "Event580", "Event580")),
    ):
        switch(
            name,
            "GameDataActor",
            integer,
            {"GameDataName": "MiniGame_Fishing_KeepFishSize", "Index": -1, "Value": size},
            list(enumerate(targets)),
        )
    for name, flag, repeat, grant, tail in (
        ("Event575", CHILD_PRIZE, "Event384", "Event573", "Event572"),
        ("Event580", ADULT_PRIZE, "Event385", "Event579", "Event578"),
    ):
        switch(name, "GameDataActor", boolean, {"GameDataName": flag, "Index": -1}, [(0, repeat), (1, grant)])
        setter_index = indices.get(tail)
        setter = chart.events[setter_index] if setter_index is not None else None
        if (
            not isinstance(setter, evfl.ActionEvent)
            or chart.actors[setter.actor].name != "GameDataActor"
            or chart.actors[setter.actor].actions[setter.action] != "EventTriggerSetGameDataBool"
            or setter.params != {"GameDataName": flag, "Index": -1, "Value": True}
        ):
            raise PatchError(f"Fishing prizes: {grant} native collection tail differs: {setter}")

    first = len(chart.events)
    native = indices["Event581"]
    chart.events.extend(
        (
            evfl.SwitchEvent(
                PREFIX + "Lure",
                gate.actor,
                gate.query,
                [(0, native), (1, first + 1)],
                {"GameDataName": SINKING_LURE, "Index": -1},
            ),
            evfl.SwitchEvent(PREFIX + "Age", age.actor, age.query, [(0, first + 2), (1, first + 3)]),
            evfl.SwitchEvent(
                PREFIX + "Child",
                gate.actor,
                gate.query,
                [(0, native), (1, indices["Event573"])],
                {"GameDataName": CHILD_PRIZE, "Index": -1},
            ),
            evfl.SwitchEvent(
                PREFIX + "Adult",
                gate.actor,
                gate.query,
                [(0, native), (1, indices["Event579"])],
                {"GameDataName": ADULT_PRIZE, "Index": -1},
            ),
        )
    )
    gate.cases = [(0, indices["Event346"]), (1, first)]
    output = evfl.write(document)
    if evfl.read(output) != document:
        raise PatchError("Fishing prizes: written selector read-back differs")
    return output


def changes(*, enabled: bool = False) -> FileChanges:
    """Off adds no transform or native dependency; the normal-lure loach path is never changed."""
    return {FLOW: patch} if enabled else {}
