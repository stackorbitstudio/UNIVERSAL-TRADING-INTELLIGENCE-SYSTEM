"""Market-data provider settings."""

from dataclasses import dataclass


@dataclass(frozen=True)
class MarketDataSettings:
    """Configuration for enabled market-data providers."""

    enable_binance: bool = True
    enable_coinbase: bool = False
    enable_kraken: bool = False
    enable_twelvedata: bool = False

    def __post_init__(self) -> None:
        """Require at least one enabled market-data provider."""

        if not any(
            (
                self.enable_binance,
                self.enable_coinbase,
                self.enable_kraken,
                self.enable_twelvedata,
            )
        ):
            raise ValueError(
                "At least one market-data provider must be enabled."
            )
