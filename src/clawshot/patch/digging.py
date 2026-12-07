"""Private, default-off Dampé tour repair. No new checks or native grant/fee changes.

The selected-soil route and held-carrier approach were researched in Goggles of
Truth (Abyss), tag 0.8.8; this implementation uses Clawshot's own format/model APIs.
"""

import copy
from collections.abc import Mapping
from pathlib import Path

from clawshot.census.hints import flow_path
from clawshot.formats import byml, evfl, sarc, zsdic
from clawshot.patch import actor_packs, getitem, placed_models
from clawshot.patch.items import ItemActorError, ItemActors
from clawshot.patch.plan import PatchError
from clawshot.patch.shops import member_path
from clawshot.patch.write import FileChanges

CHECK = "Graveyard Dampe Gravedigging Tour"
FLOW = "Npc_Hylia_Dampe_001"
CARRIER = "Obj_Heart_Piece_Digging_Hole"
FLAG = "GraveYard_DiggingHoleTour_Drop_HeartPiece"
SOIL = "Soil_BigHit_B"
SCENE_SOILS = ("Soil_BigHit_A", SOIL, "Soil_BigHit_C")
EXPERIMENT_SOIL = "Soil_A"
SPOT_QUERY = "EventQueryMiniGameDiggingHoleFindNearPoint"
LOTTERY = "EventQueryMiniGameDiggingHoleLottery"
ADDED = "ClawshotDampePrizeSoil"
RETRY = "ClawshotDampeRetrySoil"
ANIMATION = f"Component/AnimationParam/{CARRIER}_Clawshot.engine__component__AnimationParam.bgyml"


def prize_spot(data: bytes, *, soils: tuple[str, ...] = (SOIL,), experimental_retry: bool = False) -> bytes:
    """Selected prepared soils enter the native prize check; the default remains exactly fixed B."""
    document = evfl.read(data)
    chart = document.flowchart
    if chart is None or chart.name != FLOW:
        raise PatchError(f"{CHECK}: no {FLOW} flowchart")
    events = {event.name: event for event in chart.events}
    if ADDED in events:
        raise PatchError(f"{CHECK}: the selected-soil route is already present")

    def query(name: str, actor: str, method: str) -> evfl.SwitchEvent:
        event = events.get(name)
        if not isinstance(event, evfl.SwitchEvent):
            raise PatchError(f"{CHECK}: {name} is not a switch: {event!r}")
        owner = chart.actors[event.actor]
        if (owner.name, owner.queries[event.query]) != (actor, method):
            raise PatchError(f"{CHECK}: {name} uses {owner.name}.{owner.queries[event.query]}")
        return event

    lottery = query("Event219", FLOW, LOTTERY)
    preparation = query("Event433", FLOW, SPOT_QUERY)
    spot = []
    for soil in soils:
        matches = [
            value
            for value, target in preparation.cases
            if isinstance(chart.events[target], evfl.SubFlowEvent)
            and (chart.events[target].params or {}).get("SoilInstanceName") == soil
        ]
        if len(matches) != 1:
            raise PatchError(f"{CHECK}: expected one {soil} preparation case, found {matches}")
        spot.append(matches[0])
    fallback = {}
    prize = None
    for result in (6, 7):
        targets = [target for value, target in lottery.cases if value == result]
        if len(targets) != 1:
            raise PatchError(f"{CHECK}: lottery result {result}: {targets}")
        check = query(chart.events[targets[0]].name, "GameDataActor", "EventQueryIsGameDataBool")
        if (check.params or {}).get("GameDataName") != FLAG or {v for v, _ in check.cases} != {0, 1}:
            raise PatchError(f"{CHECK}: unexpected completion check {check!r}")
        fallback[result] = dict(check.cases)[0]
        if result == 6:
            prize = targets[0]
    index = chart.events.index(lottery)
    before = [event for event in chart.events if getattr(event, "next", None) == index]
    wait = events.get("Event93")
    if len(before) != 1 or before[0] is not wait or not isinstance(wait, evfl.ActionEvent):
        raise PatchError(f"{CHECK}: lottery predecessors are {[event.name for event in before]}")
    owner = chart.actors[wait.actor]
    if owner.actions[wait.action] != "EventWait" or (wait.params or {}).get("Frames") != 60:
        raise PatchError(f"{CHECK}: unexpected preparation wait {wait!r}")
    wait.next = len(chart.events)
    chart.events.append(
        evfl.SwitchEvent(
            ADDED,
            preparation.actor,
            preparation.query,
            [(value, prize if value in spot else index) for value, _ in preparation.cases],
        )
    )
    lottery.cases = [(value, fallback.get(value, target)) for value, target in lottery.cases]
    # A declined dig learns its response point. Its separate lottery can otherwise return a rock on retry.
    shortcut = query("Event155", FLOW, LOTTERY)
    targets = dict(shortcut.cases)
    if 6 not in targets or 7 not in targets:
        raise PatchError(f"{CHECK}: unexpected retry lottery {shortcut.cases!r}")
    retry = len(chart.events)
    chart.events.append(
        evfl.SwitchEvent(
            RETRY,
            preparation.actor,
            preparation.query,
            [(value, targets[6] if value in spot else fallback[6]) for value, _ in preparation.cases],
        )
    )
    shortcut.cases = [(value, retry if value in (6, 7) else target) for value, target in shortcut.cases]
    if experimental_retry:
        # Ordinary soil may return non-big-hit results even after a forced response was declined.
        # Route those results only for the experimental soil; keep every other soil's native target.
        for i, (result, target) in enumerate(shortcut.cases):
            if result in (6, 7):
                continue
            selector = len(chart.events)
            chart.events.append(
                evfl.SwitchEvent(
                    f"{RETRY}{result}",
                    preparation.actor,
                    preparation.query,
                    [(value, targets[6] if value in spot else target) for value, _ in preparation.cases],
                )
            )
            shortcut.cases[i] = (result, selector)
    written = evfl.write(document)
    if evfl.read(written) != document:
        raise PatchError(f"{CHECK}: selected-soil flow failed read-back")
    return written


def prize_scenes(data: bytes) -> bytes:
    """First completed paid dig at any of the three native big-hit scene soils."""
    return prize_spot(data, soils=SCENE_SOILS)


def prize_experiment(data: bytes) -> bytes:
    """Private throwaway-row experiment: ordinary A enters the native nearest-demo scene."""
    return prize_spot(data, soils=(EXPERIMENT_SOIL,), experimental_retry=True)


def _resources(*rows: Mapping) -> list:
    result = []
    for row in rows:
        for resource in row.get("AnimationResources", []):
            if resource not in result:
                result.append(copy.deepcopy(resource))
    return result


def carrier_transform(model_pack: Mapping[str, bytes], model: str):
    """Keep the held actor's AI/AS/lifecycle; privately supply the model and both animation libraries."""
    source = actor_packs.resolve([model_pack], actor_packs.actor_member(model))[0].get("Components", {})
    if not source.get("ModelInfoRef"):
        raise PatchError(f"{model}: no model for the digging carrier")
    info = actor_packs.resolve_node([model_pack], member_path(source["ModelInfoRef"]))
    if not info.get("FmdbName") or not info.get("ModelProjectName"):
        raise PatchError(f"{model}: empty model for the digging carrier")
    animation = (
        actor_packs.resolve_node([model_pack], member_path(source["AnimationRef"]))
        if source.get("AnimationRef")
        else {}
    )

    def transform(data: bytes) -> bytes:
        pack = sarc.read(data)
        native = placed_models.effective_components(pack, CARRIER)
        document = byml.load(pack[actor_packs.actor_member(CARRIER)])
        own = document.root.setdefault("Components", {})
        model_member = placed_models.member_name(CARRIER)
        if model_member in pack or ANIMATION in pack:
            raise PatchError(f"{CHECK}: private appearance members already exist")
        if not native.get("AnimationRef"):
            raise PatchError(f"{CHECK}: carrier has no native rise animation library")
        rise = actor_packs.resolve_node([pack], member_path(native["AnimationRef"]))
        rise["AnimationResources"] = _resources(rise, animation)
        own["ModelInfoRef"] = "?" + model_member
        own["AnimationRef"] = "?" + ANIMATION
        pack[model_member] = byml.write(info)
        pack[ANIMATION] = byml.write(rise)
        pack[actor_packs.actor_member(CARRIER)] = byml.dump(document)
        written = sarc.write(pack)
        if sarc.read(written) != pack:
            raise PatchError(f"{CHECK}: carrier pack failed read-back")
        return written

    return transform


def actor_info_transform(model: str):
    def transform(data: bytes) -> bytes:
        document, rows = placed_models._rows(data, placed_models.ACTOR_INFO)
        if CARRIER not in rows or model not in rows:
            raise PatchError(f"{CHECK}: missing carrier/model ActorInfo row for {model}")
        carrier, source = rows[CARRIER], rows[model]
        carrier["AnimationResources"] = _resources(carrier, source)
        for field in (*getitem.MODEL_FIELDS, "ModelVariationFmabName"):
            if field in source:
                carrier[field] = copy.deepcopy(source[field])
            else:
                carrier.pop(field, None)
        for field in placed_models.LARGER_ROW_FIELDS:
            if field in carrier and field in source:
                # Both animation libraries stay resident; keep radii and budget both native heaps.
                value = (
                    carrier[field] + source[field]
                    if field in ("InstanceHeapSize", "PreActorRenderInfoHeapSize")
                    else max(carrier[field], source[field])
                )
                carrier[field] = type(carrier[field])(value)
        return placed_models._dump(document, placed_models.ACTOR_INFO)

    return transform


def game_actor_info_transform(model: str):
    def transform(data: bytes) -> bytes:
        document, rows = placed_models._rows(data, placed_models.GAME_ACTOR_INFO)
        if CARRIER not in rows or model not in rows:
            raise PatchError(f"{CHECK}: missing carrier/model GameActorInfo row for {model}")
        if placed_models.VARIATION in rows[model]:
            rows[CARRIER][placed_models.VARIATION] = copy.deepcopy(rows[model][placed_models.VARIATION])
        else:
            rows[CARRIER].pop(placed_models.VARIATION, None)
        return placed_models._dump(document, placed_models.GAME_ACTOR_INFO)

    return transform


def changes(
    romfs: str | Path, placements: Mapping[str, str], table: ItemActors, *, mode: str = "fixed"
) -> FileChanges:
    routes = {"fixed": prize_spot, "scenes": prize_scenes, "experiment": prize_experiment}
    if mode not in routes:
        raise PatchError(f"{CHECK}: unknown private digging mode {mode!r}")
    reward = placements.get(CHECK)
    if reward is None:
        raise PatchError(f"{CHECK}: private digging needs this reward in the seed")
    try:
        actor = table.actor(reward)
    except ItemActorError as error:
        raise PatchError(f"{CHECK}: cannot model {reward!r}: {error}") from None
    if actor in getitem.SONG_MODELS:
        raise PatchError(f"{CHECK}: cannot model {reward!r}: a song needs its own effect lifecycle")
    root = Path(romfs)
    dictionaries = zsdic.Dictionaries.from_romfs(root)
    path = getitem.pack_path(actor)
    if not (root / path).is_file():
        raise PatchError(f"{CHECK}: cannot model {reward!r}: no {path}")
    pack = sarc.read(dictionaries.decompress(path, (root / path).read_bytes()))
    try:
        carrier = carrier_transform(pack, actor)
    except PatchError as error:
        raise PatchError(f"{CHECK}: cannot model {reward!r}: {error}") from None
    path = flow_path(root, FLOW)
    return {
        path: routes[mode],
        getitem.pack_path(CARRIER): carrier,
        placed_models.ACTOR_INFO: actor_info_transform(actor),
        placed_models.GAME_ACTOR_INFO: game_actor_info_transform(actor),
    }
