"""Synthetic tour semantics: fees/refusal, exactly one award, safe scene soils and honest appearance."""

import copy
import struct

import pytest
from synthetic_effects import HEART_ACTION_USERS, ActionTable, build_table

from clawshot.census.gifts import FLOW_VERSIONS, reachable
from clawshot.formats import byml, elink, evfl, msbt, sarc, zsdic
from clawshot.patch import actor_packs, custom_items, digging, getitem, placed_models, songs, text
from clawshot.patch.items import ItemActors
from clawshot.patch.plan import PatchError


def tour():
    npc = evfl.Actor(digging.FLOW, queries=[digging.LOTTERY, digging.SPOT_QUERY])
    data = evfl.Actor("GameDataActor", queries=["EventQueryIsGameDataBool"], actions=["SetClaimed"])
    pouch = evfl.Actor("PouchSystemActor", queries=["HasMoney"], actions=["Pay", "Rupee", "Give"])
    system = evfl.Actor("EventSystemActor", actions=["EventWait", "Error"], queries=["Accept"])
    events = [
        evfl.ActionEvent("Event93", 3, 0, "Event219", {"Frames": 60}),
        evfl.SwitchEvent(
            "Event219", 0, 0, [(v, "Event119" if v == 6 else "Event132" if v == 7 else "Rupee") for v in range(10)]
        ),
        evfl.SwitchEvent("Event119", 1, 0, [(0, "Rupee"), (1, "ExtraFunds")], {"GameDataName": digging.FLAG}),
        evfl.SwitchEvent("Event132", 1, 0, [(0, "Rupee"), (1, "ExtraFunds")], {"GameDataName": digging.FLAG}),
        evfl.SwitchEvent("Event433", 0, 1, [(v, f"Prepare{v}") for v in range(11)]),
        evfl.SwitchEvent(
            "Event155", 0, 0, [(v, "ExtraFunds" if v == 6 else "Rock" if v == 7 else "Error") for v in range(10)]
        ),
        evfl.SwitchEvent("RetryGuard", 1, 0, [(0, "Rupee"), (1, "Event155")], {"GameDataName": digging.FLAG}),
        evfl.ActionEvent("Rock", 2, 2, params={"ActorName": "Rock"}),
        evfl.SwitchEvent("Funds", 2, 0, [(0, "Pay"), (1, evfl.NONE)], {"Value": 10}),
        evfl.ActionEvent("Pay", 2, 0, "Event93", {"Value": -10}),
        evfl.SwitchEvent("ExtraFunds", 2, 0, [(0, "Accept"), (1, evfl.NONE)], {"Value": 5}),
        evfl.SwitchEvent("Accept", 3, 0, [(0, "ExtraPay"), (1, evfl.NONE)]),
        evfl.ActionEvent("ExtraPay", 2, 0, "Give", {"Value": -5}),
        evfl.ActionEvent("Give", 2, 2, "Claimed", {"ActorName": "Item_SyntheticPrize"}),
        evfl.ActionEvent("Claimed", 1, 0),
        evfl.ActionEvent("Rupee", 2, 1, params={"Value": 5}),
        evfl.ActionEvent("Error", 3, 1),
        *[
            evfl.SubFlowEvent(
                f"Prepare{v}",
                "",
                "Preparation",
                params={"SoilInstanceName": f"Soil_{chr(65 + v)}" if v < 8 else digging.SCENE_SOILS[v - 8]},
            )
            for v in range(11)
        ],
    ]
    names = {event.name: i for i, event in enumerate(events)}
    for event in events:
        if isinstance(getattr(event, "next", None), str):
            event.next = names[event.next]
        if isinstance(event, evfl.SwitchEvent):
            event.cases = [
                (value, names[target] if isinstance(target, str) else target) for value, target in event.cases
            ]
    return evfl.EventFlowFile(
        digging.FLOW,
        flowchart=evfl.Flowchart(
            digging.FLOW,
            [npc, data, pouch, system],
            events,
            [
                evfl.EntryPoint("Talk", names["Funds"]),
                evfl.EntryPoint("Preparation", names["Rupee"]),
                evfl.EntryPoint("Retry", names["RetryGuard"]),
            ],
        ),
    )


def play(
    document, *, soil=9, roll=0, rupees=100, claimed=False, accept=True, retry=False, extra_fee=5, stop_before=None
):
    chart = document.flowchart
    at = chart.entry_point("Retry" if retry else "Talk").main_event
    awarded = []
    for _ in range(30):
        if at == evfl.NONE:
            return rupees, claimed, awarded
        event = chart.events[at]
        if event.name == stop_before:
            return rupees, claimed, awarded
        actor = chart.actors[event.actor]
        if isinstance(event, evfl.SwitchEvent):
            query = actor.queries[event.query]
            value = {
                digging.LOTTERY: roll,
                digging.SPOT_QUERY: soil,
                "EventQueryIsGameDataBool": 0 if claimed else 1,
                "HasMoney": 0
                if rupees >= (extra_fee if event.name == "ExtraFunds" else (event.params or {}).get("Value", 0))
                else 1,
                "Accept": 0 if accept else 1,
            }[query]
            at = dict(event.cases)[value]
        else:
            action = actor.actions[event.action]
            if action in ("Pay", "Rupee"):
                rupees += -extra_fee if event.name == "ExtraPay" else event.params["Value"]
            elif action == "Give":
                awarded.append(event.params["ActorName"])
            elif action == "SetClaimed":
                claimed = True
            elif action == "Error":
                raise AssertionError(f"Native retry error reached for soil {soil}, roll {roll}")
            at = event.next
    raise AssertionError("Synthetic tour did not finish")


def changed():
    return evfl.read(digging.prize_spot(evfl.write(tour())))


@pytest.mark.parametrize("call_type", [evfl.SubFlowEvent, evfl.SubFlowSwitchEvent])
def test_retry_registers_newly_reachable_native_calls_without_repairing_unrelated_debt(call_type):
    document = tour()
    chart = document.flowchart
    indices = {event.name: index for index, event in enumerate(chart.events)}
    ordinary = len(chart.events)
    chart.events.append(call_type("OrdinaryGet", "SyntheticGet", "Main"))
    chart.events[indices["Rupee"]].next = ordinary
    chart.entry_points.append(evfl.EntryPoint("BigHitChance_ShortCut1", indices["Event155"]))
    calls = (evfl.SubFlowEvent, evfl.SubFlowSwitchEvent)
    for entry in chart.entry_points:
        entry.sub_flow_events = [
            index for index in sorted(reachable(chart, entry.main_event)) if isinstance(chart.events[index], calls)
        ]
    assert chart.entry_point("BigHitChance_ShortCut1").sub_flow_events == []
    legacy = len(chart.events)
    chart.events.append(evfl.SubFlowEvent("LegacyMissing", "SyntheticLegacy", "Main"))
    chart.entry_points.append(evfl.EntryPoint("UnrelatedNativeDebt", legacy))
    # A native, declared but currently unreachable dependency must not be pruned either.
    chart.entry_point("Talk").sub_flow_events.append(legacy)
    before = copy.deepcopy(chart)
    after = evfl.read(digging.prize_spot(evfl.write(document))).flowchart
    assert after.entry_point("BigHitChance_ShortCut1").sub_flow_events == [ordinary]
    assert after.entry_point("UnrelatedNativeDebt").sub_flow_events == []
    for original, written in zip(before.entry_points, after.entry_points, strict=True):
        previous = reachable(before, original.main_event)
        added = [
            index
            for index in sorted(reachable(after, written.main_event) - previous)
            if isinstance(after.events[index], calls) and index not in original.sub_flow_events
        ]
        expected = copy.deepcopy(original)
        expected.sub_flow_events.extend(added)
        assert written == expected, (original.name, written, expected)


def test_first_completed_b_dig_wins_independently_of_roll_and_repeat_only_gives_rupees():
    document = changed()
    for roll in range(10):
        cash, claimed, prize = play(document, roll=roll)
        assert (cash, claimed, prize) == (85, True, ["Item_SyntheticPrize"])
        assert play(document, roll=roll, rupees=cash, claimed=claimed) == (80, True, [])


def test_all_other_soils_stay_ordinary_even_for_both_native_prize_candidate_results():
    document = changed()
    for soil in range(11):
        if soil != 9:
            for roll in range(10):
                assert play(document, soil=soil, roll=roll) == (95, False, [])


@pytest.mark.parametrize("cash,accept,expected", [(9, True, 9), (14, True, 4), (100, False, 90)])
def test_low_funds_and_extra_payment_decline_never_award(cash, accept, expected):
    assert play(changed(), rupees=cash, accept=accept) == (expected, False, [])


def test_declined_b_dig_retries_as_the_prize_even_when_native_shortcut_rolls_a_rock():
    document = changed()
    cash, claimed, prize = play(document, accept=False)
    assert (cash, claimed, prize) == (90, False, [])
    assert play(document, retry=True, roll=7, rupees=cash) == (85, True, ["Item_SyntheticPrize"])
    assert play(document, retry=True, roll=6, rupees=4) == (4, False, [])
    assert play(document, retry=True, roll=7, rupees=cash, accept=False) == (cash, False, [])
    assert play(document, retry=True, roll=7, claimed=True)[2] == []


def test_other_soils_never_award_the_prize_through_the_learned_response_shortcut():
    document = changed()
    for soil in range(11):
        if soil != 9:
            for roll in (6, 7):
                assert play(document, soil=soil, retry=True, roll=roll)[1:] == (False, [])


@pytest.mark.parametrize("mutation", ["soil", "flag", "wait", "already"])
def test_unrecognized_or_already_changed_tour_refuses(mutation):
    document = tour()
    events = {event.name: event for event in document.flowchart.events}
    if mutation == "soil":
        events["Prepare9"].params["SoilInstanceName"] = "Other"
    elif mutation == "flag":
        events["Event119"].params["GameDataName"] = "Other"
    elif mutation == "wait":
        events["Event93"].params["Frames"] = 3
    else:
        document = changed()
    with pytest.raises(PatchError, match="Graveyard Dampe"):
        digging.prize_spot(evfl.write(document))


@pytest.mark.parametrize("selected", [(8,), (9,), (10,), (8, 9, 10)])
def test_scene_routes_cover_every_soil_roll_and_paid_once_fallback(selected):
    soils = tuple(digging.SCENE_SOILS[code - 8] for code in selected)
    document = evfl.read(digging.prize_spot(evfl.write(tour()), soils=soils))
    for soil in range(11):
        for roll in range(10):
            expected = (85, True, ["Item_SyntheticPrize"]) if soil in selected else (95, False, [])
            assert play(document, soil=soil, roll=roll) == expected
            assert play(document, soil=soil, roll=roll, claimed=True) == (95, True, [])
            for retry_roll in (6, 7):
                expected = (95, True, ["Item_SyntheticPrize"]) if soil in selected else (105, False, [])
                assert play(document, soil=soil, roll=retry_roll, retry=True) == expected
                assert play(document, soil=soil, roll=retry_roll, retry=True, claimed=True) == (105, True, [])


@pytest.mark.parametrize("selected", [(8,), (9,), (10,), (8, 9, 10)])
@pytest.mark.parametrize("fee", [5, 10, 20])
def test_decline_low_funds_interruption_and_new_tour_keep_unclaimed_prize(selected, fee):
    soils = tuple(digging.SCENE_SOILS[code - 8] for code in selected)
    document = evfl.read(digging.prize_spot(evfl.write(tour()), soils=soils))
    for soil in selected:
        assert play(document, soil=soil, rupees=9, extra_fee=fee) == (9, False, [])
        assert play(document, soil=soil, rupees=fee + 9, extra_fee=fee) == (fee - 1, False, [])
        cash, claimed, prize = play(document, soil=soil, accept=False, extra_fee=fee)
        assert (cash, claimed, prize) == (90, False, [])
        assert play(document, soil=soil, retry=True, roll=7, rupees=fee - 1, extra_fee=fee) == (fee - 1, False, [])
        assert play(document, soil=soil, retry=True, roll=7, rupees=cash, accept=False, extra_fee=fee) == (
            cash,
            False,
            [],
        )
        # Stop before the award, then begin another tour with the returned ownership state.
        cash, claimed, prize = play(document, soil=soil, stop_before="Give", extra_fee=fee)
        assert (cash, claimed, prize) == (90 - fee, False, [])
        for next_soil in selected:
            assert play(document, soil=next_soil, rupees=cash, claimed=claimed, extra_fee=fee) == (
                cash - 10 - fee,
                True,
                ["Item_SyntheticPrize"],
            )
        assert play(document, soil=soil, retry=True, roll=7, rupees=90, extra_fee=fee) == (
            90 - fee,
            True,
            ["Item_SyntheticPrize"],
        )


@pytest.mark.parametrize("missing", ["Soil_BigHit_A", "Soil_BigHit_C"])
def test_three_scene_mode_refuses_missing_or_duplicate_scene_soil(missing):
    document = tour()
    prep = next(
        event
        for event in document.flowchart.events
        if (getattr(event, "params", None) or {}).get("SoilInstanceName") == missing
    )
    prep.params["SoilInstanceName"] = digging.SOIL
    with pytest.raises(PatchError, match="preparation case"):
        digging.prize_spot(evfl.write(document), soils=digging.SCENE_SOILS)


@pytest.mark.parametrize("soil", [f"Soil_{letter}" for letter in "ABCDEFGH"])
def test_ordinary_soils_cannot_be_routed_to_the_crashing_prize_scene(soil):
    with pytest.raises(PatchError, match="only native big-hit soils"):
        digging.prize_spot(evfl.write(tour()), soils=(soil,))


def appearance():
    parent = "Actor/SyntheticHeart.engine__actor__ActorParam.bgyml"
    old_info = "Component/ModelInfo/SyntheticHeart.engine__component__ModelInfo.bgyml"
    old_animation = "Component/AnimationParam/SyntheticHeart.engine__component__AnimationParam.bgyml"
    pack = {
        actor_packs.actor_member(digging.CARRIER): byml.write(
            {"$parent": actor_packs.work_path(parent), "Components": {"ASInfoRef": "?NativeRiseInfo"}}
        ),
        parent: byml.write(
            {
                "Components": {
                    "ModelInfoRef": "?" + old_info,
                    "AnimationRef": "?" + old_animation,
                    "AIInfoRef": "?NativeAI",
                }
            }
        ),
        old_info: byml.write({"FmdbName": "Heart", "ModelProjectName": "Heart"}),
        old_animation: byml.write({"AnimationResources": [{"ModelProjectName": "HeartMotion"}], "Untouched": True}),
        "NativeAI": b"synthetic AI",
        "NativeRiseInfo": b"synthetic Act_Dig",
    }
    model = "Item_SyntheticTool"
    new_info = "Component/ModelInfo/Tool.engine__component__ModelInfo.bgyml"
    new_animation = "Component/AnimationParam/Tool.engine__component__AnimationParam.bgyml"
    source = {
        actor_packs.actor_member(model): byml.write(
            {"Components": {"ModelInfoRef": "?" + new_info, "AnimationRef": "?" + new_animation}}
        ),
        new_info: byml.write(
            {"FmdbName": "Tool", "ModelProjectName": "Tool", "ModelVariationAnims": [{"Fmab": "ToolPose"}]}
        ),
        new_animation: byml.write({"AnimationResources": [{"ModelProjectName": "ToolMotion"}]}),
    }
    return pack, source, model


def test_only_private_carrier_references_change_and_native_rise_and_model_pose_libraries_survive():
    before, source, model = appearance()
    after = sarc.read(digging.carrier_transform(source, model)(sarc.write(before)))
    param = actor_packs.actor_member(digging.CARRIER)
    for name, data in before.items():
        if name != param:
            assert after[name] == data
    components = byml.read(after[param])["Components"]
    assert components["ASInfoRef"] == "?NativeRiseInfo"
    assert components["ModelInfoRef"] == "?" + placed_models.member_name(digging.CARRIER)
    assert components["AnimationRef"] == "?" + digging.ANIMATION
    info = byml.read(after[placed_models.member_name(digging.CARRIER)])
    assert info["FmdbName"] == "Tool" and info["ModelVariationAnims"] == [{"Fmab": "ToolPose"}]
    animation = byml.read(after[digging.ANIMATION])
    assert animation == {
        "AnimationResources": [{"ModelProjectName": "HeartMotion"}, {"ModelProjectName": "ToolMotion"}],
        "Untouched": True,
    }
    assert source == appearance()[1]


def test_carrier_rows_keep_identity_lifecycle_and_both_libraries_but_show_the_tool():
    model = "Item_SyntheticTool"
    rows = [
        {
            "__RowId": digging.CARRIER,
            "ActorName": "Heart",
            "IsRespawn": True,
            "FmdbName": "Heart",
            "AnimationResources": [{"ModelProjectName": "Rise"}],
        },
        {
            "__RowId": model,
            "FmdbName": "Tool",
            "AnimationResources": [{"ModelProjectName": "ToolMotion"}],
            "ModelVariationAnims": [{"Fmab": "ToolPose"}],
        },
        {"__RowId": "Other", "FmdbName": "Heart"},
    ]
    out = byml.read(digging.actor_info_transform(model)(byml.write(rows)))
    assert out[0]["ActorName"] == "Heart" and out[0]["IsRespawn"]
    assert out[0]["FmdbName"] == "Tool"
    assert out[0]["AnimationResources"] == [{"ModelProjectName": "Rise"}, {"ModelProjectName": "ToolMotion"}]
    assert out[1:] == rows[1:]
    game = byml.read(digging.game_actor_info_transform(model)(byml.write(rows)))
    assert game[0]["ModelVariationAnims"] == rows[1]["ModelVariationAnims"]
    assert game[1:] == rows[1:]


def start_tour():
    document = tour()
    chart = document.flowchart
    starter = len(chart.actors)
    chart.actors.append(evfl.Actor("Npc_EventStarter", actions=["EventTalk", "EventFadeOut"]))
    fade = len(chart.events) + 1
    chart.events.extend(
        [
            evfl.ActionEvent(
                "Event144",
                starter,
                0,
                fade,
                {"MessageId": f"EventFlowMsg/{digging.FLOW}:Talk_33", "ChoiceNumber": 0, "IsWaitEnd": True},
            ),
            evfl.ActionEvent("Event387", starter, 1),
        ]
    )
    chart.entry_points.append(evfl.EntryPoint("StartTour", fade - 1))
    return document


def test_tour_start_says_native_line_then_directions_then_fades_without_losing_any_native_node():
    before = evfl.read(evfl.write(start_tour()))
    after = evfl.read(digging.instruction_flow(evfl.write(before)))
    chart = after.flowchart
    at = chart.entry_point("StartTour").main_event
    shown = []
    while at != evfl.NONE:
        event = chart.events[at]
        shown.append((chart.actors[event.actor].actions[event.action], (event.params or {}).get("MessageId")))
        at = event.next
    assert shown == [
        ("EventTalk", f"EventFlowMsg/{digging.FLOW}:Talk_33"),
        ("EventTalk", f"EventFlowMsg/{digging.FLOW}:{digging.INSTRUCTION_LABEL}"),
        ("EventFadeOut", None),
    ]
    next(event for event in chart.events if event.name == "Event144").next = before.flowchart.events[-2].next
    chart.events.pop()
    assert after == before


def test_directions_are_bounded_english_in_all_languages_and_every_original_message_survives(tmp_path):
    languages = [
        "CNzh",
        "EUde",
        "EUen",
        "EUes",
        "EUfr",
        "EUit",
        "EUnl",
        "EUpl",
        "EUru",
        "JPja",
        "KRko",
        "TWzh",
        "USen",
        "USes",
        "USfr",
        "USpt",
    ]
    (tmp_path / "Mals").mkdir()
    for language in languages:
        (tmp_path / text.archive_path(language)).write_bytes(b"")
    voice = msbt.Tag(3, 0, b"\x0f\x00\x00")
    original = msbt.Msbt({"Talk_33": [voice, "Native tour promise."], "Talk_26": ["Native reward line."]}, 7)
    native = {digging.MESSAGES: msbt.write(original), "Unrelated.bin": b"untouched"}
    raw = sarc.write(native)
    changes = digging.instruction_changes(tmp_path)
    assert set(changes) == {text.archive_path(language) for language in languages}
    for path, transform in changes.items():
        archive = sarc.read(transform(raw))
        document = msbt.read(archive[digging.MESSAGES])
        parts = document.messages.pop(digging.INSTRUCTION_LABEL)
        shown = " ".join(" ".join(part.replace("\n", " ") for part in parts if isinstance(part, str)).split())
        assert shown == digging.INSTRUCTION, path
        assert parts[0] == voice
        pages = [""]
        for part in parts:
            if part == text.PAGE_BREAK:
                pages.append("")
            elif isinstance(part, str):
                pages[-1] += part
        assert all(1 <= len(page.split("\n")) <= 2 for page in pages), (path, pages)
        assert all(text._columns(row) <= 40 for page in pages for row in page.split("\n")), (path, pages)
        assert msbt.write(document) == native[digging.MESSAGES]
        archive[digging.MESSAGES] = native[digging.MESSAGES]
        assert sarc.write(archive) == raw


@pytest.mark.parametrize("song", getitem.SONG_MODELS)
def test_song_rise_uses_the_correct_effect_outside_ui_and_keeps_existing_users(song):
    effects = songs.load_effects()
    raw = songs.patch_elink(build_table(HEART_ACTION_USERS), effects=effects)
    before = elink.decode(raw)
    after = elink.decode(digging.song_effect_transform(song, effects)(raw))
    for user in before.user_names():
        assert after.user_data(user) == before.user_data(user)
    user = digging.song_user(song)
    calls = after.calls(user)
    wait_index = next(i for i, call in enumerate(calls) if call.key == "Wait")
    slots, actions, triggers = after._action_table(user, after.user_data(user))
    lower = next(slot for slot in slots if after.name_at(slot[0]) == "AS[Lower]")
    action = next(row for row in actions[lower[1] : lower[2] + 1] if after.name_at(row[0]) == "Act_Dig")
    assert len(triggers[action[1] : action[2] + 1]) == 1
    assert struct.unpack_from("<Q", triggers[action[1]], 8)[0] // elink.CALL.size == wait_index
    effect = effects.songs[song]
    if isinstance(effect, songs.WarpEffect):
        children = [(i, call) for i, call in enumerate(calls) if call.parent == wait_index]
        expected = songs.warp_children(effect, effect.floor)
        assert len(children) == len(expected) == 9
        for (index, call), wanted in zip(children, expected, strict=True):
            assert call.condition == effects.floor_condition != effects.get_pose_condition
            params = after.call_params(user, index)
            assert params["Bone"] == "Skl_Root"
            for key, value in wanted.items():
                assert params[key] == (pytest.approx(value) if isinstance(value, float) else value)
    else:
        params = after.call_params(user, "Wait")
        assert params["RuntimeAssetName"] == effect.effect
        assert params["Scale"] == pytest.approx(effect.scale)
        assert params["Bone"] == "Skl_Root"


def piece_effects():
    calls = [
        ("Wait", {"RuntimeAssetName": "SyntheticWait", "Bone": "Root"}, 0x10),
        ("Digging_Hit", {"RuntimeAssetName": "SyntheticHit", "Bone": "Skl_Root"}, 0x20),
        ("GetDemo", {"RuntimeAssetName": "SyntheticGet"}, 0x18),
    ]
    triggers = ActionTable((("AS[Lower]", (("Act_Dig", (0,)),)), ("Skl[Lower]", (("Act_Dig", (1,)),))))
    return build_table({**HEART_ACTION_USERS, "Obj_Heart_Piece": (calls, triggers)})


def test_nonheart_rise_blanks_only_private_wait_and_hit_and_keeps_native_effects():
    original = piece_effects()
    before = elink.decode(original)
    written = digging.neutral_effect_transform(original)
    after = elink.decode(written)
    assert after.encode() == written == digging.neutral_effect_transform(original)
    assert set(after.user_names()) == {*before.user_names(), digging.NEUTRAL_USER}
    for user in before.user_names():
        assert after.user_data(user) == before.user_data(user), user
    source = "Obj_Heart_Piece"
    assert after.action_triggers(digging.NEUTRAL_USER) == before.action_triggers(source)
    for index, call in enumerate(before.calls(source)):
        expected = before.call_params(source, index)
        if call.key in ("Wait", "Digging_Hit"):
            expected = {**expected, "RuntimeAssetName": "@Blank"}
        assert after.call_params(digging.NEUTRAL_USER, index) == expected


@pytest.mark.parametrize("missing", ["Wait", "Digging_Hit"])
def test_neutral_effect_refuses_a_missing_heart_call(missing):
    calls = [(key, {"RuntimeAssetName": "Synthetic"}, 0x10) for key in ("Wait", "Digging_Hit") if key != missing]
    original = build_table({"Obj_Heart_Piece": (calls, b"")})
    with pytest.raises(PatchError, match=missing):
        digging.neutral_effect_transform(original)


@pytest.mark.parametrize(
    "reward,actor",
    [
        ("Piece of Heart", "Obj_Heart_Piece"),
        ("Rupees (5)", "Obj_Rupee_Green"),
        ("Arrows (5)", "TBox_ArrowBundle_Medium"),
        ("Nothing", custom_items.NOTHING),
        ("Archipelago Item", custom_items.FOREIGN.format(index=7)),
        ("Fairy Ocarina", getitem.FAIRY),
        ("Song of Time", "Item_Melody_TimeSong"),
    ],
)
def test_vanilla_excluded_filler_and_custom_rewards_show_their_donor_without_changing_the_grant(
    tmp_path, zsdic_pack, reward, actor
):
    model = getitem.model_actor(actor)
    source = {
        actor_packs.actor_member(model): byml.write({"Components": {"ModelInfoRef": "?Model.bgyml"}}),
        "Model.bgyml": byml.write({"FmdbName": f"Visible_{model}", "ModelProjectName": "Synthetic"}),
    }
    carrier = appearance()[0]
    param = actor_packs.actor_member(digging.CARRIER)
    own = byml.read(carrier[param])
    own["Components"]["ASRef"] = "?AS/Obj_Heart_Piece.root.asb"
    carrier[param] = byml.write(own)
    carrier["NativeRiseInfo"] = byml.write({"AutoPlayASName": "Act_Dig"})
    dictionaries = zsdic.Dictionaries.from_pack(zsdic_pack)
    document = start_tour()
    next(event for event in document.flowchart.events if event.name == "Give").params["ActorName"] = actor
    flow_path = f"Event/EventFlow/{digging.FLOW}.bfevfl.zs"
    files = {
        "Pack/ZsDic.pack.zs": zsdic_pack,
        getitem.pack_path(model): dictionaries.compress(getitem.pack_path(model), sarc.write(source)),
        FLOW_VERSIONS: dictionaries.compress(FLOW_VERSIONS, byml.write({"Versions": {}})),
        flow_path: dictionaries.compress(flow_path, evfl.write(document)),
        text.archive_path("USen"): b"",
    }
    for name, data in files.items():
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    table = ItemActors({reward: "UnavailableCustomActor" if reward == "Archipelago Item" else actor}, {})
    custom = {digging.CHECK: actor} if reward == "Archipelago Item" else None
    changes = digging.changes(tmp_path, {digging.CHECK: reward}, table, actors=custom)
    shown = sarc.read(changes[getitem.pack_path(digging.CARRIER)](sarc.write(carrier)))
    assert byml.read(shown[placed_models.member_name(digging.CARRIER)])["FmdbName"] == f"Visible_{model}"
    changed_flow = evfl.read(changes[flow_path](evfl.write(document)))
    assert play(changed_flow) == (85, True, [actor])
    assert play(changed_flow, claimed=True) == (95, True, [])
    if model in getitem.OCARINAS:
        libraries = byml.read(shown[digging.ANIMATION])["AnimationResources"]
        assert all(row in libraries for row in byml.read(getitem.animation_param(model))["AnimationResources"])
    if actor in getitem.SONG_MODELS:
        assert byml.read(shown[digging.ELINK_MEMBER])["UserName"] == digging.song_user(actor)
        assert changes[songs.ELINK](build_table(HEART_ACTION_USERS)) == digging.song_effect_transform(
            actor, songs.load_effects()
        )(build_table(HEART_ACTION_USERS))
    elif actor == "Obj_Heart_Piece":
        assert songs.ELINK not in changes
        assert digging.ELINK_MEMBER not in shown
        assert sarc.write(shown) == digging.carrier_transform(source, model)(sarc.write(carrier))
    else:
        assert byml.read(shown[digging.ELINK_MEMBER])["UserName"] == digging.NEUTRAL_USER
        effects = elink.decode(changes[songs.ELINK](piece_effects()))
        assert effects.call_params(digging.NEUTRAL_USER, "Wait")["RuntimeAssetName"] == "@Blank"
        assert effects.call_params(digging.NEUTRAL_USER, "Digging_Hit")["RuntimeAssetName"] == "@Blank"
    rows = [
        {"__RowId": digging.CARRIER, "ELinkUserName": "NativeHeart"},
        {"__RowId": model, "FmdbName": "Donor"},
    ]
    changed_rows = byml.read(changes[placed_models.ACTOR_INFO](byml.write(rows)))
    expected_user = (
        digging.song_user(actor)
        if actor in getitem.SONG_MODELS
        else "NativeHeart"
        if actor == "Obj_Heart_Piece"
        else digging.NEUTRAL_USER
    )
    assert changed_rows[0]["ELinkUserName"] == expected_user
    assert changed_rows[1] == rows[1]


def test_carrier_registry_copies_color_frame_and_song_user_without_altering_identity():
    model = getitem.FAIRY
    native = [
        {"__RowId": digging.CARRIER, "ActorName": digging.CARRIER, "ELinkUserName": "NativeHeart"},
        {"__RowId": model, "ModelVariationFmabName": "Color", "ModelVariationFmabFrame": byml.F32(3.0)},
    ]
    original = copy.deepcopy(native)
    out = byml.read(digging.actor_info_transform(model, elink_user="UniqueSong")(byml.write(native)))
    assert out[0]["ActorName"] == digging.CARRIER
    assert out[0]["ELinkUserName"] == "UniqueSong"
    assert out[0]["ModelVariationFmabName"] == "Color"
    assert out[0]["ModelVariationFmabFrame"] == byml.F32(3.0)
    assert out[1:] == original[1:]
