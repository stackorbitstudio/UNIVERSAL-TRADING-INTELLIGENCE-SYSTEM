"""Kraken public market-data provider."""

from datetime import datetime, timedelta, timezone
from decimal import Decimal
from typing import Any
from urllib.parse import urlencode

from pydantic import ValidationError

from app.market_data.providers.base import MarketDataProvider
from app.market_data.providers.kraken_config import KrakenConfig
from app.market_data.providers.errors import ProviderInvalidResponseError
from app.market_data.providers.http_client import create_http_client
from app.market_data.providers.http_request import get_json
from app.market_data.schemas import (
    MarketCandleCreate,
    MarketTickerData,
    Timeframe,
    VolumeType,
)


class KrakenProvider(MarketDataProvider):
    """Read-only market-data integration with Kraken."""

    INTERVALS = {
        Timeframe.M1: 1,
        Timeframe.M5: 5,
        Timeframe.M15: 15,
        Timeframe.M30: 30,
        Timeframe.H1: 60,
        Timeframe.H4: 240,
        Timeframe.D1: 1440,
        Timeframe.W1: 10080,
    }

    def __init__(
        self,
        config: KrakenConfig | None = None,
        client: Any | None = None,
    ) -> None:
        self.config = config or KrakenConfig()
        self._owns_client = client is None
        self.client = client or create_http_client(
            timeout=self.config.request_timeout_seconds,
            user_agent=self.config.user_agent,
        )

    @property
    def provider_name(self) -> str:
        return "kraken"

    async def _request(
        self,
        endpoint: str,
        params: dict[str, Any],
    ) -> dict[str, Any]:
        """Request and validate a Kraken API response."""

        data = await get_json(
            client=self.client,
            url=f"{self.config.base_url}/0/public/{endpoint}",
            provider_name=self.provider_name,
            params=params,
        )

        if not isinstance(data, dict):
            raise ProviderInvalidResponseError(
                self.provider_name,
                "API response must be an object.",
            )

        errors = data.get("error", [])

        if errors:
            raise ProviderInvalidResponseError(
                self.provider_name,
                f"Kraken API returned an error: {errors}",
            )

        result = data.get("result")

        if not isinstance(result, dict):
            raise ProviderInvalidResponseError(
                self.provider_name,
                "API response has no valid result object.",
            )

        return result

    @staticmethod
    def _get_pair_data(
        result: dict[str, Any],
    ) -> dict[str, Any]:
        """Extract the first market pair from a Kraken response."""

        pair_keys = [
            key for key in result
            if key != "last"
        ]

        if not pair_keys:
            raise ProviderInvalidResponseError(
                "kraken",
                "No market pair was returned.",
            )

        pair_data = result[pair_keys[0]]

        if not isinstance(pair_data, dict):
            raise ProviderInvalidResponseError(
                "kraken",
                "Market pair response is invalid.",
            )

        return pair_data

    async def fetch_ticker(
        self,
        instrument_id: int,
        symbol: str,
    ) -> MarketTickerData:
        """Fetch the latest Kraken ticker."""

        result = await self._request(
            "Ticker",
            {"pair": symbol.upper()},
        )

        data = self._get_pair_data(result)

        try:
            return MarketTickerData(
                instrument_id=instrument_id,
                provider=self.provider_name,
                observed_at=datetime.now(timezone.utc),
                last_price=Decimal(str(data["c"][0])),
                bid_price=Decimal(str(data["b"][0])),
                ask_price=Decimal(str(data["a"][0])),
                volume=Decimal(str(data["v"][1])),
                volume_type=VolumeType.BASE_VOLUME,
            )

        except (
            KeyError,
            IndexError,
            TypeError,
            ValueError,
            ValidationError,
        ) as exc:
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
        limit: int = 720,
    ) -> list[MarketCandleCreate]:
        """Fetch historical Kraken OHLC candles."""

        if start_time.tzinfo is None or end_time.tzinfo is None:
            raise ValueError(
                "Candle timestamps must be timezone-aware."
            )

        if start_time >= end_time:
            raise ValueError(
                "Start time must be before end time."
            )

        if not 1 <= limit <= self.config.max_candles_per_request:
            raise ValueError(
                "Invalid candle request limit."
            )

        interval = self.INTERVALS.get(timeframe)

        if interval is None:
            raise ValueError(
                "Kraken does not support this timeframe."
            )

        start_utc = start_time.astimezone(timezone.utc)
        end_utc = end_time.astimezone(timezone.utc)

        result = await self._request(
            "OHLC",
            {
                "pair": symbol.upper(),
                "interval": interval,
                "since": int(start_utc.timestamp()),
            },
        )

        pair_keys = [
            key for key in result
            if key != "last"
        ]

        if not pair_keys:
            raise ProviderInvalidResponseError(
                self.provider_name,
                "No candle pair was returned.",
            )

        rows = result[pair_keys[0]]

        if not isinstance(rows, list):
            raise ProviderInvalidResponseError(
                self.provider_name,
                "Candle response must be a list.",
            )

        if len(rows) > self.config.max_candles_per_request:
            raise ProviderInvalidResponseError(
                self.provider_name,
                "Kraken returned too many candles.",
            )

        duration = timedelta(minutes=interval)
        candles: list[MarketCandleCreate] = []

        for item in rows:
            if not isinstance(item, list) or len(item) < 7:
                raise ProviderInvalidResponseError(
                    self.provider_name,
                    "Candle response contains an invalid row.",
                )

            try:
                open_time = datetime.fromtimestamp(
                    int(item[0]),
                    tz=timezone.utc,
                )

                close_time = open_time + duration

                if open_time < start_utc or open_time >= end_utc:
                    continue

                candles.append(
                    MarketCandleCreate(
                        instrument_id=instrument_id,
                        timeframe=timeframe,
                        open_time=open_time,
                        close_time=close_time,
                        open_price=Decimal(str(item[1])),
                        high_price=Decimal(str(item[2])),
                        low_price=Decimal(str(item[3])),
                        close_price=Decimal(str(item[4])),
                        volume=Decimal(str(item[6])),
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

        return candles[-limit:]

    async def close(self) -> None:
        """Close the HTTP client when owned by this provider."""

        if self._owns_client:
            await self.client.aclose()
