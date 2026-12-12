"""Binance public market-data provider."""

from datetime import datetime, timezone
from typing import Any

from app.market_data.providers.base import MarketDataProvider
from app.market_data.providers.binance_config import BinanceConfig
from app.market_data.providers.errors import ProviderInvalidResponseError
from app.market_data.providers.http_client import create_http_client
from app.market_data.providers.http_request import get_json
from app.market_data.schemas import (
    MarketCandleCreate,
    MarketTickerData,
    Timeframe,
    VolumeType,
)


class BinanceProvider(MarketDataProvider):
    """Read-only market-data integration with Binance."""

    provider_name = "binance"

    def __init__(
        self,
        config: BinanceConfig | None = None,
        client: Any | None = None,
    ) -> None:
        self.config = config or BinanceConfig()
        self._owns_client = client is None
        self.client = client or create_http_client(
            timeout=self.config.request_timeout_seconds,
            user_agent=self.config.user_agent,
        )

    async def fetch_ticker(self, symbol: str) -> MarketTickerData:
        """Fetch the latest 24-hour ticker statistics."""

        data = await get_json(
            client=self.client,
            url=f"{self.config.base_url}/api/v3/ticker/24hr",
            provider_name=self.provider_name,
            params={"symbol": symbol.upper()},
        )

        if not isinstance(data, dict):
            raise ProviderInvalidResponseError(
                self.provider_name,
                "Ticker response must be an object.",
            )

        try:
            return MarketTickerData(
                symbol=data["symbol"],
                price=float(data["lastPrice"]),
                bid=float(data["bidPrice"]),
                ask=float(data["askPrice"]),
                volume=float(data["volume"]),
                provider=self.provider_name,
                observed_at=datetime.now(timezone.utc),
            )
        except (KeyError, TypeError, ValueError) as exc:
            raise ProviderInvalidResponseError(
                self.provider_name,
                "Ticker response contains invalid fields.",
            ) from exc

    async def fetch_candles(
        self,
        symbol: str,
        timeframe: Timeframe,
        start_time: datetime,
        end_time: datetime,
        limit: int = 500,
    ) -> list[MarketCandleCreate]:
        """Fetch historical OHLCV candles."""

        if start_time.tzinfo is None or end_time.tzinfo is None:
            raise ValueError("Candle timestamps must be timezone-aware.")

        if start_time >= end_time:
            raise ValueError("Start time must be before end time.")

        if not 1 <= limit <= self.config.max_candles_per_request:
            raise ValueError("Invalid candle request limit.")

        interval = timeframe.value

        data = await get_json(
            client=self.client,
            url=f"{self.config.base_url}/api/v3/klines",
            provider_name=self.provider_name,
            params={
                "symbol": symbol.upper(),
                "interval": interval,
                "startTime": int(start_time.timestamp() * 1000),
                "endTime": int(end_time.timestamp() * 1000),
                "limit": limit,
            },
        )

        if not isinstance(data, list):
            raise ProviderInvalidResponseError(
                self.provider_name,
                "Candle response must be a list.",
            )

        candles: list[MarketCandleCreate] = []

        for item in data:
            if not isinstance(item, list) or len(item) < 7:
                raise ProviderInvalidResponseError(
                    self.provider_name,
                    "Candle response contains an invalid row.",
                )

            try:
                candles.append(
                    MarketCandleCreate(
                        symbol=symbol.upper(),
                        timeframe=timeframe,
                        open_time=datetime.fromtimestamp(
                            item[0] / 1000,
                            tz=timezone.utc,
                        ),
                        open=float(item[1]),
                        high=float(item[2]),
                        low=float(item[3]),
                        close=float(item[4]),
                        volume=float(item[5]),
                        volume_type=VolumeType.BASE_VOLUME,
                        provider=self.provider_name,
                    )
                )
            except (TypeError, ValueError, IndexError) as exc:
                raise ProviderInvalidResponseError(
                    self.provider_name,
                    "Candle row contains invalid values.",
                ) from exc

        return candles

    async def close(self) -> None:
        """Close the HTTP client when owned by this provider."""

        if self._owns_client:
            await self.client.aclose()
