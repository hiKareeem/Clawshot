"""Private inputs for trade writer/logic tests, never a player settings decoder."""

from clawshot.generate import Settings


class HeldTradeSettings(Settings):
    """Keep validation of every other field, including through dataclasses.replace."""

    def __post_init__(self):
        mode = self.shuffle_trade_items
        assert mode in ("child", "adult", "both")
        object.__setattr__(self, "shuffle_trade_items", "off")
        super().__post_init__()
        object.__setattr__(self, "shuffle_trade_items", mode)
