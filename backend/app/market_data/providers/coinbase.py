
"""Coinbase public market-data provider."""

from datetime import datetime, timedelta, timezone
from decimal import Decimal
from typing import Any
from urllib.parse import quote

from pydantic import ValidationError

from app.market_data.providers.base import MarketDataProvider
from app.market_data.providers.coinbase_config import CoinbaseConfig
from app.market_data.providers.errors import ProviderInvalidResponseError
from app.market_data.providers.http_client import create_http_client
from app.market_data.providers.http_request import get_json
from app.market_data.schemas import (
    MarketCandleCreate,
    MarketTickerData,
    Timeframe,
    VolumeType,
)


class CoinbaseProvider(MarketDataProvider):
    """Read-only market-data integration with Coinbase Exchange."""

    GRANULARITIES = {
        Timeframe.M1: 60,
        Timeframe.M5: 300,
        Timeframe.M15: 900,
        Timeframe.H1: 3600,
        Timeframe.H4: 21600,
        Timeframe.D1: 86400,
    }

    def __init__(
        self,
        config: CoinbaseConfig | None = None,
        client: Any | None = None,
    ) -> None:
        self.config = config or CoinbaseConfig()
        self._owns_client = client is None
        self.client = client or create_http_client(
            timeout=self.config.request_timeout_seconds,
            user_agent=self.config.user_agent,
        )

    @property
    def provider_name(self) -> str:
        return "coinbase"

    def _product_url(self, symbol: str) -> str:
        product = quote(symbol.upper(), safe="-")
        return f"{self.config.base_url}/products/{product}"

    async def fetch_ticker(
        self,
        instrument_id: int,
        symbol: str,
    ) -> MarketTickerData:
        """Fetch the latest Coinbase product ticker."""

        data = await get_json(
            client=self.client,
            url=f"{self._product_url(symbol)}/ticker",
            provider_name=self.provider_name,
        )

        if not isinstance(data, dict):
            raise ProviderInvalidResponseError(
                self.provider_name,
                "Ticker response must be an object.",
            )

        try:
            return MarketTickerData(
                instrument_id=instrument_id,
                provider=self.provider_name,
                observed_at=datetime.now(timezone.utc),
                last_price=Decimal(str(data["price"])),
                bid_price=Decimal(str(data["bid"])),
                ask_price=Decimal(str(data["ask"])),
                volume=Decimal(str(data["volume"])),
                volume_type=VolumeType.BASE_VOLUME,
            )
        except (KeyError, TypeError, ValueError, ValidationError) as exc:
            raise ProviderInvalidResponseError(
                self.provider_name,
                "Ticker response contains invalid fields.",
            ) from exc

    async def fetch_candles(
        self,
        instrument_id: int,
        symbol: str,
        timeframe: Timeframe,
        start_time: datetime,
        end_time: datetime,
        limit: int = 300,
    ) -> list[MarketCandleCreate]:
        """Fetch historical OHLCV candles."""

        if start_time.tzinfo is None or end_time.tzinfo is None:
            raise ValueError("Candle timestamps must be timezone-aware.")

        if start_time >= end_time:
            raise ValueError("Start time must be before end time.")

        if not 1 <= limit <= self.config.max_candles_per_request:
            raise ValueError("Invalid candle request limit.")

        granularity = self.GRANULARITIES.get(timeframe)

        if granularity is None:
            raise ValueError(
                "Coinbase does not support this timeframe."
            )

        data = await get_json(
            client=self.client,
            url=f"{self._product_url(symbol)}/candles",
            provider_name=self.provider_name,
            params={
                "start": start_time.astimezone(timezone.utc).isoformat(),
                "end": end_time.astimezone(timezone.utc).isoformat(),
                "granularity": granularity,
            },
        )

        if not isinstance(data, list):
            raise ProviderInvalidResponseError(
                self.provider_name,
                "Candle response must be a list.",
            )

        if len(data) > limit:
            raise ProviderInvalidResponseError(
                self.provider_name,
                "Provider returned more candles than requested.",
            )

        candles: list[MarketCandleCreate] = []
        candle_duration = timedelta(seconds=granularity)

        for item in data:
            if not isinstance(item, list) or len(item) < 6:
                raise ProviderInvalidResponseError(
                    self.provider_name,
                    "Candle response contains an invalid row.",
                )

            try:
                open_time = datetime.fromtimestamp(
                    int(item[0]),
                    tz=timezone.utc,
                )

                candles.append(
                    MarketCandleCreate(
                        instrument_id=instrument_id,
                        timeframe=timeframe,
                        open_time=open_time,
                        close_time=open_time + candle_duration,
                        low_price=Decimal(str(item[1])),
                        high_price=Decimal(str(item[2])),
                        open_price=Decimal(str(item[3])),
                        close_price=Decimal(str(item[4])),
                        volume=Decimal(str(item[5])),
                        volume_type=VolumeType.BASE_VOLUME,
                        provider=self.provider_name,
                    )
                )

            except (
                TypeError,
                ValueError,
                IndexError,
                ValidationError,
            ) as exc:
                raise ProviderInvalidResponseError(
                    self.provider_name,
                    "Candle row contains invalid values.",
                ) from exc

        candles.sort(key=lambda candle: candle.open_time)

        return candles

    async def close(self) -> None:
        """Close the HTTP client when owned by this provider."""

        if self._owns_client:
            await self.client.aclose()
