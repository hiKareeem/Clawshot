"""Dampé's first completed paid dig at the designated soil wins, without changing checks, grants or fees.

The selected-soil route and held-carrier approach were researched in Goggles of
Truth (Abyss), tag 0.8.8; this implementation uses Clawshot's own format/model APIs.
"""

import copy
from collections.abc import Mapping
from pathlib import Path

from clawshot.census.gifts import reachable
from clawshot.census.hints import flow_path
from clawshot.formats import byml, elink, evfl, msbt, sarc, zsdic
from clawshot.patch import actor_packs, getitem, placed_models, songs, text
from clawshot.patch.items import ItemActorError, ItemActors
from clawshot.patch.plan import PatchError
from clawshot.patch.shops import member_path
from clawshot.patch.write import FileChanges

CHECK = "Graveyard Dampe Gravedigging Tour"
FLOW = "Npc_Hylia_Dampe_001"
CARRIER = "Obj_Heart_Piece_Digging_Hole"
FLAG = "GraveYard_DiggingHoleTour_Drop_HeartPiece"
SOIL = "Soil_BigHit_B"
SCENE_SOILS = ("Soil_BigHit_A", "Soil_BigHit_B", "Soil_BigHit_C")
SPOT_QUERY = "EventQueryMiniGameDiggingHoleFindNearPoint"
LOTTERY = "EventQueryMiniGameDiggingHoleLottery"
ADDED = "ClawshotDampePrizeSoil"
RETRY = "ClawshotDampeRetrySoil"
ANIMATION = f"Component/AnimationParam/{CARRIER}_Clawshot.engine__component__AnimationParam.bgyml"
ELINK_MEMBER = f"Component/ELink/{CARRIER}_Clawshot.engine__component__ELinkParam.bgyml"
RISE_ACTION = "Act_Dig"
HEART_PIECE = "Obj_Heart_Piece"
NEUTRAL_USER = "Clawshot_Dampe_NoHeart"
INSTRUCTION_EVENT = "ClawshotDampeDirections"
INSTRUCTION_LABEL = "ClawshotDiggingDirections"
MESSAGES = f"EventFlowMsg/{FLOW}.msbt"
INSTRUCTION = "Go to the Royal Tomb, face out, and dig just past the middle grave in the first row of seven."


def prize_spot(data: bytes, *, soils: tuple[str, ...] = (SOIL,)) -> bytes:
    """Only native scene soils may enter the prize scene; production selects fixed B."""
    if not soils or any(soil not in SCENE_SOILS for soil in soils):
        raise PatchError(f"{CHECK}: only native big-hit soils can safely enter the prize scene: {soils!r}")
    document = evfl.read(data)
    chart = document.flowchart
    if chart is None or chart.name != FLOW:
        raise PatchError(f"{CHECK}: no {FLOW} flowchart")
    events = {event.name: event for event in chart.events}
    if ADDED in events:
        raise PatchError(f"{CHECK}: the selected-soil route is already present")
    calls = (evfl.SubFlowEvent, evfl.SubFlowSwitchEvent)
    prior_calls = [
        {index for index in reachable(chart, entry.main_event) if isinstance(chart.events[index], calls)}
        for entry in chart.entry_points
    ]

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
    # A retry's ordinary fallback can newly reach an existing call (native Event56).
    # Declare only the dependencies this splice adds; preserve inherited declarations and debt.
    for entry, prior in zip(chart.entry_points, prior_calls, strict=True):
        entry.sub_flow_events.extend(
            index
            for index in sorted(reachable(chart, entry.main_event) - prior)
            if isinstance(chart.events[index], calls) and index not in entry.sub_flow_events
        )
    written = evfl.write(document)
    if evfl.read(written) != document:
        raise PatchError(f"{CHECK}: selected-soil flow failed read-back")
    return written


def instruction_flow(data: bytes) -> bytes:
    """Append one no-choice line after Talk_33, before the existing tour-start fade."""
    document = evfl.read(data)
    chart = document.flowchart
    if chart is None or chart.name != FLOW:
        raise PatchError(f"{CHECK}: no {FLOW} flowchart for tour directions")
    events = {event.name: event for event in chart.events}
    talk = events.get("Event144")
    if INSTRUCTION_EVENT in events:
        raise PatchError(f"{CHECK}: tour directions already exist")
    if (
        not isinstance(talk, evfl.ActionEvent)
        or chart.actors[talk.actor].actions[talk.action] != "EventTalk"
        or (talk.params or {}).get("MessageId") != f"EventFlowMsg/{FLOW}:Talk_33"
        or talk.params.get("ChoiceNumber") != 0
        or talk.params.get("IsWaitEnd") is not True
        or talk.next == evfl.NONE
        or chart.events[talk.next].name != "Event387"
    ):
        raise PatchError(f"{CHECK}: unexpected tour-start talk {talk!r}")
    added = copy.deepcopy(talk)
    added.name = INSTRUCTION_EVENT
    added.params["MessageId"] = f"EventFlowMsg/{FLOW}:{INSTRUCTION_LABEL}"
    talk.next = len(chart.events)
    chart.events.append(added)
    written = evfl.write(document)
    if evfl.read(written) != document:
        raise PatchError(f"{CHECK}: tour directions failed flow read-back")
    return written


def instruction_changes(romfs: str | Path) -> FileChanges:
    """English in every archive follows the existing generated-hint convention."""

    def transform(data: bytes) -> bytes:
        archive = sarc.read(data)
        if MESSAGES not in archive:
            raise PatchError(f"{CHECK}: no {MESSAGES} for tour directions")
        messages = msbt.read(archive[MESSAGES]).messages
        if "Talk_33" not in messages:
            raise PatchError(f"{CHECK}: no Talk_33 donor for tour directions")
        parts = text._giver_line(messages["Talk_33"], INSTRUCTION)
        return text.add_messages({MESSAGES: {INSTRUCTION_LABEL: parts}})(data)

    return {text.archive_path(language): transform for language in text.languages(romfs)}


def song_user(song: str) -> str:
    return f"Clawshot_Dampe_{song}"


def song_effect_transform(song: str, effects: songs.SongEffects):
    """Start the existing song floor effect from the carrier's native AS[Lower]/Act_Dig -> Wait contract."""
    effect = effects.songs[song]
    user = song_user(song)

    def transform(data: bytes) -> bytes:
        try:
            table = elink.decode(data)
            table.add_user_copy(songs.EFFECT_DONOR, user)
            values = {"Bone": songs.EVENT_BONE, "PositionY": 0.0}
            if isinstance(effect, songs.WarpEffect):
                values["RuntimeAssetName"] = songs.CHARGE
            else:
                values.update(RuntimeAssetName=effect.effect, Scale=effect.scale)
            table.set_call_params(user, "Wait", values)
            if isinstance(effect, songs.WarpEffect):
                table.make_container(user, "Wait", songs.warp_children(effect, effect.floor), effects.floor_condition)
            table.add_action_triggers(user, songs.SCENE_SLOT, [RISE_ACTION], "Rotate_Obj")
            written = table.encode()
            if elink.decode(written).encode() != written:
                raise PatchError(f"{CHECK}: song effect failed read-back")
        except elink.ElinkError as error:
            raise PatchError(f"{CHECK}: {songs.ELINK}: {error}") from error
        return written

    return transform


def neutral_effect_transform(data: bytes) -> bytes:
    """Blank only the dedicated carrier's heart sparkle and digging-hit effect."""
    try:
        table = elink.decode(data)
        table.add_user_copy(HEART_PIECE, NEUTRAL_USER)
        for key in ("Wait", "Digging_Hit"):
            table.set_call_params(NEUTRAL_USER, key, {"RuntimeAssetName": "@Blank"})
        written = table.encode()
        if elink.decode(written).encode() != written:
            raise PatchError(f"{CHECK}: neutral effect failed read-back")
    except elink.ElinkError as error:
        raise PatchError(f"{CHECK}: {songs.ELINK}: {error}") from error
    return written


def _resources(*rows: Mapping) -> list:
    result = []
    for row in rows:
        for resource in row.get("AnimationResources", []):
            if resource not in result:
                result.append(copy.deepcopy(resource))
    return result


def carrier_transform(model_pack: Mapping[str, bytes], model: str, *, elink_user: str | None = None):
    """Keep the held actor's AI/AS/lifecycle; privately supply the model and both animation libraries."""
    source = actor_packs.resolve([model_pack], actor_packs.actor_member(model))[0].get("Components", {})
    if not source.get("ModelInfoRef"):
        raise PatchError(f"{model}: no model for the digging carrier")
    info = actor_packs.resolve_node([model_pack], member_path(source["ModelInfoRef"]))
    if not info.get("FmdbName") or not info.get("ModelProjectName"):
        raise PatchError(f"{model}: empty model for the digging carrier")
    if model in getitem.OCARINAS:
        animation = byml.read(getitem.animation_param(model))
    elif source.get("AnimationRef"):
        animation = actor_packs.resolve_node([model_pack], member_path(source["AnimationRef"]))
    else:
        animation = {}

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
        if elink_user is not None:
            if ELINK_MEMBER in pack:
                raise PatchError(f"{CHECK}: private effect member already exists")
            if (
                native.get("ASRef") != "?AS/Obj_Heart_Piece.root.asb"
                or byml.read(pack[member_path(native["ASInfoRef"])]).get("AutoPlayASName") != RISE_ACTION
            ):
                raise PatchError(f"{CHECK}: carrier no longer plays native {RISE_ACTION}")
            own["ELinkRef"] = "?" + ELINK_MEMBER
            own["XLinkRef"] = songs.XLINK
            pack[ELINK_MEMBER] = byml.write({"UserName": elink_user})
        pack[actor_packs.actor_member(CARRIER)] = byml.dump(document)
        written = sarc.write(pack)
        if sarc.read(written) != pack:
            raise PatchError(f"{CHECK}: carrier pack failed read-back")
        return written

    return transform


def actor_info_transform(model: str, *, elink_user: str | None = None):
    def transform(data: bytes) -> bytes:
        document, rows = placed_models._rows(data, placed_models.ACTOR_INFO)
        if CARRIER not in rows or model not in rows:
            raise PatchError(f"{CHECK}: missing carrier/model ActorInfo row for {model}")
        carrier, source = rows[CARRIER], rows[model]
        animation = byml.read(getitem.animation_param(model)) if model in getitem.OCARINAS else {}
        carrier["AnimationResources"] = _resources(carrier, source, animation)
        if elink_user is not None:
            carrier["ELinkUserName"] = elink_user
        for field in (*getitem.MODEL_FIELDS, "ModelVariationFmabName", "ModelVariationFmabFrame"):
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
    romfs: str | Path,
    placements: Mapping[str, str],
    table: ItemActors,
    *,
    actors: Mapping[str, str] | None = None,
) -> FileChanges:
    reward = placements.get(CHECK)
    if reward is None:
        raise PatchError(f"{CHECK}: digging needs this reward in the seed")
    try:
        actor = actors[CHECK] if actors and CHECK in actors else table.actor(reward)
    except ItemActorError as error:
        raise PatchError(f"{CHECK}: cannot model {reward!r}: {error}") from None
    model = getitem.model_actor(actor)
    effect_user = song_user(actor) if actor in getitem.SONG_MODELS else None
    if effect_user is None and actor != HEART_PIECE:
        effect_user = NEUTRAL_USER
    root = Path(romfs)
    dictionaries = zsdic.Dictionaries.from_romfs(root)
    path = getitem.pack_path(model)
    if not (root / path).is_file():
        raise PatchError(f"{CHECK}: cannot model {reward!r}: no {path}")
    pack = sarc.read(dictionaries.decompress(path, (root / path).read_bytes()))
    try:
        carrier = carrier_transform(pack, model, elink_user=effect_user)
    except PatchError as error:
        raise PatchError(f"{CHECK}: cannot model {reward!r}: {error}") from None
    path = flow_path(root, FLOW)

    def flow(data: bytes) -> bytes:
        return instruction_flow(prize_spot(data))

    result = {
        path: flow,
        getitem.pack_path(CARRIER): carrier,
        placed_models.ACTOR_INFO: actor_info_transform(model, elink_user=effect_user),
        placed_models.GAME_ACTOR_INFO: game_actor_info_transform(model),
        **instruction_changes(root),
    }
    if actor in getitem.SONG_MODELS:
        result[songs.ELINK] = song_effect_transform(actor, songs.load_effects())
    elif effect_user == NEUTRAL_USER:
        result[songs.ELINK] = neutral_effect_transform
    return result
