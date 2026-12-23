
"""Configuration for the Twelve Data Forex market-data provider."""

from dataclasses import dataclass
import os


@dataclass(frozen=True)
class TwelveDataConfig:
    """Secure configuration for the Twelve Data public market-data API."""

    api_key: str = ""
    base_url: str = "https://api.twelvedata.com"
    request_timeout_seconds: float = 20.0
    max_candles_per_request: int = 5000
    user_agent: str = "UTIS-MarketData/1.0"

    def __post_init__(self) -> None:
        api_key = (
            self.api_key
            or os.getenv("TWELVEDATA_API_KEY", "")
        ).strip()

        object.__setattr__(self, "api_key", api_key)

        if not self.base_url.startswith("https://"):
            raise ValueError(
                "Twelve Data API must use HTTPS."
            )

        if not self.api_key:
            raise ValueError(
                "TWELVEDATA_API_KEY is required to enable Twelve Data."
            )

        if self.request_timeout_seconds <= 0:
            raise ValueError(
                "Request timeout must be positive."
            )

        if not 1 <= self.max_candles_per_request <= 5000:
            raise ValueError(
                "Twelve Data candle limit must be between 1 and 5000."
            )

        if not self.user_agent.strip():
            raise ValueError(
                "User-Agent cannot be empty."
            )
