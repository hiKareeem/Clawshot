"""Private dormant trade inputs, never a player settings decoder."""

from clawshot.generate import Settings


class HeldTradeSettings(Settings):
    """Exercise held writers while retaining every unrelated constructor check."""

    def __post_init__(self):
        mode = self.shuffle_trade_items
        assert mode in ("child", "adult", "both")
        object.__setattr__(self, "shuffle_trade_items", "off")
        super().__post_init__()
        object.__setattr__(self, "shuffle_trade_items", mode)
