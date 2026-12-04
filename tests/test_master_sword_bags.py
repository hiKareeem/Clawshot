"""A literal pedestal reward must bring its missing bag without changing the silent receipt."""

import pytest
from test_bags import walk

from clawshot.formats import evfl
from clawshot.patch import master_sword


def pedestal():
    chart = evfl.Flowchart(
        "DoorOfTime",
        actors=[evfl.Actor("PouchSystemActor", actions=["EventTriggerAddOrRemovePouchContent"])],
        events=[
            evfl.SubFlowEvent("BeforeGrant", "SyntheticPrelude", "Start", next=1),
            evfl.ActionEvent(
                "Event115",
                0,
                0,
                2,
                {
                    "Num": 1,
                    "IsSetMessageTargetActorName": True,
                    "Actor": master_sword.MASTER,
                    "IsEquipDIrect": True,
                    "IsGetEvent": False,
                },
            ),
            evfl.SubFlowEvent("Equipment", "ReplaceEquipmentForEraChange", "ReplaceEquipmentForEraChange"),
        ],
        entry_points=[evfl.EntryPoint("FirstPull", 0, [0, 2])],
    )
    return evfl.write(evfl.EventFlowFile("DoorOfTime", flowchart=chart))


@pytest.mark.parametrize(
    "reward,tiers",
    [
        ("Item_DekuStickBundle_Small", ("Item_StickBag_Small", "Item_StickBag_Medium", "Item_StickBag_Large")),
        ("TBox_DekuNutBundle", ("Item_NutBag_Small", "Item_NutBag_Medium", "Item_NutBag_Large")),
        ("Item_Boomerang", ()),
    ],
)
def test_first_pedestal_ammo_gets_its_bag_before_the_silent_reward_and_never_downgrades(reward, tiers):
    chart = evfl.read(master_sword.pedestal_transform(reward)(pedestal())).flowchart
    for owned in (None, *tiers):
        held = {owned} if owned else set()
        trace = []
        added = walk(chart, None, held, entry="FirstPull", trace=trace)
        expected = [tiers[0], reward] if tiers and owned is None else [reward]
        assert added == expected, (reward, owned, added, trace)
        assert held == ({owned} if owned else set()) | set(expected)
        assert trace[-1] == (reward, 1, False, True, False), trace
        if len(expected) == 2:
            assert trace[0] == (tiers[0], 1, False, False, False), trace
