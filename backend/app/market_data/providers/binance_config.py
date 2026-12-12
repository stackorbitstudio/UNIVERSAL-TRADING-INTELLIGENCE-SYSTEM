
from dataclasses import dataclass


@dataclass(frozen=True)
class BinanceConfig:
    """Public market-data API configuration for Binance."""

    base_url: str = "https://api.binance.com"
    request_timeout_seconds: float = 20.0
    max_candles_per_request: int = 1000

    def __post_init__(self) -> None:
        if not self.base_url.startswith("https://"):
            raise ValueError("Binance API must use HTTPS.")

        if self.request_timeout_seconds <= 0:
            raise ValueError("Request timeout must be positive.")

        if not 1 <= self.max_candles_per_request <= 1000:
            raise ValueError(
                "Binance candle limit must be between 1 and 1000."
          )
          
