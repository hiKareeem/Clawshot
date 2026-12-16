"""Real gift setup cannot retain ownership-dependent or phantom minigame rewards."""

from copy import deepcopy
from dataclasses import replace

import pytest

from clawshot.census.hints import flow_path
from clawshot.formats import evfl, zsdic
from clawshot.generate import Settings, prepare
from clawshot.generate.fill import shuffled_locations
from clawshot.patch import gifts
from clawshot.progressive import TIERED_GIFTS
from clawshot.world.load import load_spec


def _expected_bowling_delta(before, after, payouts):
    expected = deepcopy(before)
    index = {event.name: i for i, event in enumerate(expected.events)}
    for name, item in payouts.items():
        expected.events[index[name]].params["ReveiveItem"] = item
    for name, yes, no in (
        ("Event73", "Event72", "Event76"),
        ("Event72", "Event81", "Event143"),
        ("Event4", "Event30", "Event5"),
        ("Event210", "Event214", "Event211"),
        ("Event300", "Event256", "Event305"),
    ):
        expected.events[index[name]].cases = [(0, index[yes]), (1, index[no])]
    expected.events[index["Event250"]].next = index["Event371"]
    for name, label in (
        ("Event342", "06"),
        ("Event371", "05"),
        ("Event213", "31"),
        ("Event212", "30"),
        ("Event311", "74"),
        ("Event310", "72"),
    ):
        expected.events[index[name]].params["MessageId"] = f"EventFlowMsg/Npc_Hylia_067_Shop_Child:Talk_{label}"

    # The pre-existing Second Prize patch sets the native heart marker before the original count routine.
    (added,) = after.events[len(before.events) :]
    actor_index = next(
        i for i, actor in enumerate(before.actors) if actor.name == "GameDataActor" and not actor.secondary_name
    )
    action = before.actors[actor_index].actions.index("EventTriggerSetGameDataBool")
    heart = expected.events[index["Event143"]]
    expected.events.append(
        evfl.ActionEvent(
            added.name,
            actor_index,
            action,
            heart.next,
            {"GameDataName": "MiniGame_BombchuBowling_ClearThirdTime", "Index": -1, "Value": True},
        )
    )
    expected.events[index["Event143"]] = replace(heart, next=len(before.events))
    return expected


@pytest.mark.dump
def test_gift_setup_normalizes_both_bowling_prizes_and_both_normal_galleries(romfs):
    spec, settings, step = gifts.seed_setup(romfs, load_spec(), Settings(shuffle=("Chest", "Gift")))
    _, world = prepare(spec, settings)
    selected = shuffled_locations(world, settings)
    assert set(gifts.BOWLING_CHECKS) | set(TIERED_GIFTS) <= set(selected)
    for name in ("Market Bombchu Bowling Bombchus", "Market Bombchu Bowling Bomb"):
        assert world.locations[name].n64_only
    placements = {name: loc.vanilla for name, loc in world.locations.items()}
    transforms = step(placements)
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    for flow, expected in (
        (
            gifts.BOWLING_FLOW,
            {"Event304": "Item_BombBag_Medium", "Event306": "Item_BombBag_Medium", "Event143": "Obj_Heart_Piece"},
        ),
        (
            "MiniGame_HitTarget",
            {
                "Event241": "Item_BulletBag_Medium",
                "Event378": "Item_BulletBag_Medium",
                "Event242": "Item_Quiver_Medium",
                "Event381": "Item_Quiver_Medium",
            },
        ),
    ):
        path = flow_path(romfs, flow)
        data = dictionaries.decompress(path, (romfs / path).read_bytes())
        before = evfl.read(data).flowchart
        after = evfl.read(transforms[path](data)).flowchart
        if flow == gifts.BOWLING_FLOW:
            assert after == _expected_bowling_delta(before, after, expected)
            continue
        for name, actor in expected.items():
            event = next(e for e in after.events if e.name == name)
            assert event.params["ReveiveItem"] == actor
        restored = deepcopy(after)
        restored.events = restored.events[: len(before.events)]
        allowed = set(expected)
        for index, event in enumerate(before.events):
            if event.name in allowed:
                restored.events[index] = deepcopy(event)
        assert restored == before
