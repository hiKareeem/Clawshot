"""Private dormant trade inputs, never a player settings decoder."""

from clawshot.generate import Settings


class HeldTradeSettings(Settings):
    """Bypass only public admission; preserve the selected mode during validation."""

    def _validate_trade_admission(self) -> None:
        if self.shuffle_trade_items not in ("off", "child", "adult", "both"):
            raise ValueError("shuffle_trade_items must be off, child, adult or both")
