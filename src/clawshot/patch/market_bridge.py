"""Let child Link trigger Zelda's escape from town without changing the story gate or Prelude's landing."""

from clawshot.formats import byml
from clawshot.patch.plan import PatchError
from clawshot.patch.write import FileChanges

BANC = "Banc/HyruleField/HyruleField_Child_Static.bcett.byml.zs"
LOGIC = "Logic/Module/HyruleField_Child_Prefab/HyruleField_Child_Prefab_0ce5.logic.module.ain"
AREA = 5374506228817442823
REQUEST = 7081083777168801859
DOWN = 10233645194156655880
UP = 13633262183050288401
BINDINGS = {
    "Area_054e": AREA,
    "EventRequestActor_fb1c": REQUEST,
    "Land_HrlField_DrawBridge_A_01_bde3": DOWN,
    "Land_HrlField_DrawBridge_A_02_6938": UP,
}
# Native 1.1.1 box. A rotation or shape override would invalidate the world-Z calculation below.
TRANSFORM = {
    "Rotate": [3.14159274, -8.74227766e-8, 3.14159274],
    "Translate": [-0.59695554, 149.44258118, 49.2908783],
    "Scale": [10.74895859, 2.75502014, 15.56723022],
}


def _patch(data: bytes) -> bytes:
    document = byml.load(data)
    root = document.root
    actors = {}
    for actor in root.get("Actors", []):
        key = actor.get("Hash")
        if key in BINDINGS.values():
            if key in actors:
                raise PatchError(f"{BANC}: duplicate escape actor {key}")
            actors[key] = actor
    if missing := set(BINDINGS.values()) - actors.keys():
        raise PatchError(f"{BANC}: missing escape actors {sorted(missing)}")

    groups = [group for group in root.get("AiGroups", []) if group.get("Logic") == LOGIC]
    if len(groups) != 1:
        raise PatchError(f"{BANC}: expected one escape group, found {len(groups)}")
    refs = [(r.get("Id"), r.get("Reference")) for r in groups[0].get("References", []) if r.get("Id") in BINDINGS]
    if len(refs) != len(BINDINGS) or dict(refs) != BINDINGS:
        raise PatchError(f"{BANC}: changed escape bindings {refs!r}")
    request = actors[REQUEST]
    if (
        request.get("Gyaml") != "EventRequestActor"
        or request.get("Dynamic", {}).get("RequestEventName") != "HyruleField_DoorOfTime_Escape"
    ):
        raise PatchError(f"{BANC}: changed escape request {request!r}")
    links = [link.get("Dst") for link in request.get("Links", []) if link.get("Gyaml") == "Reference"]
    for key, model in ((DOWN, "Land_HrlField_DrawBridge_A_01"), (UP, "Land_HrlField_DrawBridge_A_02")):
        bridge = actors[key]
        presence = {"FlagName": "IsHyruleFieldBridgeClose", "IsCheckLazy": False, "IsNegation": key == DOWN}
        if bridge.get("Gyaml") != model or bridge.get("Presence") != presence or links.count(key) != 1:
            raise PatchError(f"{BANC}: changed escape bridge {bridge!r}, references {links!r}")

    area = actors[AREA]
    if (
        area.get("Gyaml") != "Area"
        or area.get("Phive", {}).get("Placement", {}).get("ID") != AREA
        or "Dynamic" in area
        or "Presence" in area
        or not byml.same({k: area.get(k) for k in TRANSFORM}, TRANSFORM)
    ):
        raise PatchError(f"{BANC}: changed escape area {area!r}")
    # Valley road contact supports half-extents (r31-prelude-bridge.md). Keep the Field face fixed.
    # The return seam ends at Z 30.02; the town arrival and blocked save are at 32.16 and 32.81.
    town = 31.5
    x, y, z = area["Translate"]
    half_width, half_height, half_depth = area["Scale"]
    field = z + half_depth
    area["Translate"] = [x, y, byml.F32((town + field) / 2)]
    area["Scale"] = [half_width, half_height, byml.F32((field - town) / 2)]
    result = byml.dump(document)
    if difference := byml.difference(root, byml.read(result)):
        raise PatchError(f"{BANC}: escape area read-back differs: {difference}")
    return result


def changes() -> FileChanges:
    return {BANC: _patch}
