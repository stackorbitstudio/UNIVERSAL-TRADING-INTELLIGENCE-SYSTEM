"""Configuration for the Kraken market-data provider."""

from dataclasses import dataclass


@dataclass(frozen=True)
class KrakenConfig:
    """Public Kraken API configuration."""

    base_url: str = "https://api.kraken.com"
    request_timeout_seconds: float = 20.0
    max_candles_per_request: int = 720
    user_agent: str = "UTIS-MarketData/1.0"

    def __post_init__(self) -> None:
        if not self.base_url.startswith("https://"):
            raise ValueError("Kraken API must use HTTPS.")

        if self.request_timeout_seconds <= 0:
            raise ValueError("Request timeout must be positive.")

        if not 1 <= self.max_candles_per_request <= 720:
            raise ValueError(
                "Kraken candle limit must be between 1 and 720."
            )

        if not self.user_agent.strip():
            raise ValueError("User-Agent cannot be empty.")
