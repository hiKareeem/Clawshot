"""The Treasure Chest Game's first prize, not its room boxes or repeat payout.

The minigame shares the fixed pouch receipt and the kept-event progressive
binding. Targeted dungeon credits still need their own source proof.
"""

FIRST_PRIZE = "Market Treasure Chest Game Reward"
FIRST_HASH = 16881481538337649070
FILE = "Banc/Market/Market_Child_Static.bcett.byml.zs"
ACTOR = "Obj_HrlCity_Shop_TBox_A_02"
EVENT = "MiniGame_ChoiceTreasure_OpenClearTreasureBox"
COLLECTED = "MiniGame_ChoiceTreasure_IsClear"

# The kept opening does not provide named dungeon or jail credit.
HELD_TYPES = frozenset(
    {
        "SmallKey",
        "SmallKeyRing",
        "BossKey",
        "GanonBossKey",
        "Map",
        "Compass",
        "HideoutSmallKey",
        "HideoutSmallKeyRing",
        "TCGSmallKey",
        "TCGSmallKeyRing",
    }
)
