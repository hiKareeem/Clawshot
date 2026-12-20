"""Zelda's escape must cover the town landing and the blocked reload, without moving the Field approach."""

import pytest

from clawshot.formats import byml, zsdic
from clawshot.formats.byml import U64
from clawshot.patch import market_bridge as bridge
from clawshot.patch.plan import PatchError


def fixture():
    def span(key, model, down):
        presence = {"FlagName": "IsHyruleFieldBridgeClose", "IsCheckLazy": False, "IsNegation": down}
        return {"Hash": U64(key), "Gyaml": model, "Presence": presence}

    area = {
        "Gyaml": "Area",
        "Hash": U64(bridge.AREA),
        "Phive": {"Placement": {"ID": U64(bridge.AREA)}},
        **{name: list(vector) for name, vector in bridge.TRANSFORM.items()},
    }
    request = {
        "Gyaml": "EventRequestActor",
        "Hash": U64(bridge.REQUEST),
        "Dynamic": {"RequestEventName": "HyruleField_DoorOfTime_Escape"},
        "Links": [{"Gyaml": "Reference", "Dst": U64(key)} for key in (bridge.UP, bridge.DOWN)],
    }
    refs = [{"Id": name, "Reference": U64(key)} for name, key in bridge.BINDINGS.items()]
    return {
        "Actors": [
            {"Gyaml": "Area", "Hash": U64(42), "Scale": list(area["Scale"])},
            request,
            span(bridge.UP, "Land_HrlField_DrawBridge_A_02", False),
            area,
            span(bridge.DOWN, "Land_HrlField_DrawBridge_A_01", True),
            {"Gyaml": "SyntheticChest", "Hash": U64(99), "Dynamic": {"Drop": "MovedPrize"}},
        ],
        "AiGroups": [{"Logic": bridge.LOGIC, "References": refs}],
    }


def patch(data):
    return bridge.changes()[bridge.BANC](data)


def put_back_escape_area(before, after):
    """Check both faces of the emitted box before undoing just the two intended changes."""
    (old,) = (a for a in before["Actors"] if a["Hash"] == bridge.AREA)
    (new,) = (a for a in after["Actors"] if a["Hash"] == bridge.AREA)
    centre, half_depth = new["Translate"][2], new["Scale"][2]
    outside = old["Translate"][2] + old["Scale"][2]
    assert centre + half_depth == pytest.approx(outside, abs=0.000005)
    assert centre - half_depth == pytest.approx(31.5, abs=0.000005)
    assert centre - half_depth > 28.141 + 1.879
    for point in ((-0.045, 150.661, 32.164), (-0.045, 150.609, 32.815)):
        assert point[2] < old["Translate"][2] - old["Scale"][2]
        for pos, origin, half_size in zip(point, new["Translate"], new["Scale"], strict=True):
            assert abs(pos - origin) < half_size
    for field in ("Translate", "Scale"):
        assert isinstance(new[field][2], byml.F32)
        new[field][2] = old[field][2]


def check_change(data):
    before = byml.read(data)
    after = byml.read(patch(data))
    put_back_escape_area(before, after)
    assert byml.difference(before, after) is None


def test_only_the_town_face_moves_preserving_other_edits_and_the_real_bridge():
    check_change(byml.write(fixture()))


@pytest.mark.parametrize(
    "fault",
    ["missing", "duplicate", "owner", "shape", "turn", "depth", "group", "event", "link", "presence"],
)
def test_refuse_an_unrecognised_escape(fault):
    tree = fixture()
    actors = tree["Actors"]
    _, request, raised, area, _, _ = actors
    if fault == "missing":
        actors.remove(area)
    elif fault == "duplicate":
        actors.append(dict(area))
    elif fault == "owner":
        area["Phive"]["Placement"]["ID"] = U64(42)
    elif fault == "shape":
        area["Dynamic"] = {"RigidBodyShapeType": 3}
    elif fault == "turn":
        area["Rotate"][1] = 1.0
    elif fault == "depth":
        area["Scale"][2] += 1
    elif fault == "group":
        tree["AiGroups"][0]["References"][0]["Reference"] = U64(42)
    elif fault == "event":
        request["Dynamic"]["RequestEventName"] = "OtherScene"
    elif fault == "link":
        request["Links"].pop()
    else:
        raised["Presence"]["IsNegation"] = True
    with pytest.raises(PatchError, match="escape"):
        patch(byml.write(tree))


def test_refuse_reapplication():
    changed = patch(byml.write(fixture()))
    with pytest.raises(PatchError, match="escape area"):
        patch(changed)


@pytest.mark.dump
def test_real_child_field_keeps_everything_except_the_two_z_values(romfs):
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    check_change(dictionaries.decompress(bridge.BANC, (romfs / bridge.BANC).read_bytes()))
