"""Synthetic tour semantics: fees/refusal, exactly one award, ordinary soils and private appearance."""

import pytest

from clawshot.formats import byml, evfl, sarc
from clawshot.patch import actor_packs, digging, placed_models
from clawshot.patch.plan import PatchError


def tour():
    npc = evfl.Actor(digging.FLOW, queries=[digging.LOTTERY, digging.SPOT_QUERY])
    data = evfl.Actor("GameDataActor", queries=["EventQueryIsGameDataBool"], actions=["SetClaimed"])
    pouch = evfl.Actor("PouchSystemActor", queries=["HasMoney"], actions=["Pay", "Rupee", "Give"])
    system = evfl.Actor("EventSystemActor", actions=["EventWait"], queries=["Accept"])
    events = [
        evfl.ActionEvent("Event93", 3, 0, "Event219", {"Frames": 60}),
        evfl.SwitchEvent(
            "Event219", 0, 0, [(v, "Event119" if v == 6 else "Event132" if v == 7 else "Rupee") for v in range(10)]
        ),
        evfl.SwitchEvent("Event119", 1, 0, [(0, "Rupee"), (1, "ExtraFunds")], {"GameDataName": digging.FLAG}),
        evfl.SwitchEvent("Event132", 1, 0, [(0, "Rupee"), (1, "ExtraFunds")], {"GameDataName": digging.FLAG}),
        evfl.SwitchEvent("Event433", 0, 1, [(v, f"Prepare{v}") for v in range(11)]),
        evfl.SwitchEvent("Event155", 0, 0, [(6, "ExtraFunds"), (7, "Rock")]),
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
        *[
            evfl.SubFlowEvent(
                f"Prepare{v}", "", "Preparation", params={"SoilInstanceName": digging.SOIL if v == 9 else f"Soil_{v}"}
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


def play(document, *, soil=9, roll=0, rupees=100, claimed=False, accept=True, retry=False):
    chart = document.flowchart
    at = chart.entry_point("Retry" if retry else "Talk").main_event
    awarded = []
    for _ in range(30):
        if at == evfl.NONE:
            return rupees, claimed, awarded
        event = chart.events[at]
        actor = chart.actors[event.actor]
        if isinstance(event, evfl.SwitchEvent):
            query = actor.queries[event.query]
            value = {
                digging.LOTTERY: roll,
                digging.SPOT_QUERY: soil,
                "EventQueryIsGameDataBool": 0 if claimed else 1,
                "HasMoney": 0 if rupees >= (event.params or {}).get("Value", 0) else 1,
                "Accept": 0 if accept else 1,
            }[query]
            at = dict(event.cases)[value]
        else:
            action = actor.actions[event.action]
            if action in ("Pay", "Rupee"):
                rupees += event.params["Value"]
            elif action == "Give":
                awarded.append(event.params["ActorName"])
            elif action == "SetClaimed":
                claimed = True
            at = event.next
    raise AssertionError("Synthetic tour did not finish")


def changed():
    return evfl.read(digging.prize_spot(evfl.write(tour())))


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


def test_an_unmodeled_song_names_the_item_and_source_instead_of_showing_a_heart(tmp_path):
    from clawshot.patch.items import ItemActors

    actor = next(iter(digging.getitem.SONG_MODELS))
    with pytest.raises(PatchError, match="Graveyard Dampe.*Synthetic Song"):
        digging.changes(tmp_path, {digging.CHECK: "Synthetic Song"}, ItemActors({"Synthetic Song": actor}, {}))
