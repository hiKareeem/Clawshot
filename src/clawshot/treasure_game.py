"""The Treasure Chest Game's first prize, not its room boxes or repeat payout.

The minigame and ordinary chests share the fixed pouch receipt. Source-bound
progressive selection and dungeon targeting still need their own source proof.
"""

from clawshot.progressive import CHAINS

FIRST_PRIZE = "Market Treasure Chest Game Reward"
FIRST_HASH = 16881481538337649070
FILE = "Banc/Market/Market_Child_Static.bcett.byml.zs"
ACTOR = "Obj_HrlCity_Shop_TBox_A_02"
EVENT = "MiniGame_ChoiceTreasure_OpenClearTreasureBox"
COLLECTED = "MiniGame_ChoiceTreasure_IsClear"

# Only the source-bound families need an additional minigame opening proof.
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
HELD_ITEMS = frozenset(CHAINS)
