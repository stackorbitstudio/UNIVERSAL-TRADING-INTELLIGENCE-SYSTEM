
"""Kraken public market-data provider."""

from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
from typing import Any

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

        if not isinstance(errors, list):
            raise ProviderInvalidResponseError(
                self.provider_name,
                "API error field must be a list.",
            )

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
    def _get_pair_key(
        result: dict[str, Any],
    ) -> str:
        """Find the market-pair key in a Kraken result."""

        pair_keys = [
            key for key in result
            if key != "last"
        ]

        if len(pair_keys) != 1:
            raise ProviderInvalidResponseError(
                "kraken",
                "Expected exactly one market pair in response.",
            )

        return pair_keys[0]

    @staticmethod
    def _decimal(
        value: Any,
        field_name: str,
    ) -> Decimal:
        """Convert an API value into a finite Decimal."""

        try:
            number = Decimal(str(value))

            if not number.is_finite():
                raise ValueError("Value must be finite.")

            return number

        except (
            InvalidOperation,
            TypeError,
            ValueError,
        ) as exc:
            raise ProviderInvalidResponseError(
                "kraken",
                f"Invalid numeric value for {field_name}.",
            ) from exc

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

        pair_key = self._get_pair_key(result)
        data = result[pair_key]

        if not isinstance(data, dict):
            raise ProviderInvalidResponseError(
                self.provider_name,
                "Ticker response must be an object.",
            )

        try:
            last = data["c"]
            bid = data["b"]
            ask = data["a"]
            volume = data["v"]

            if not all(
                isinstance(value, list) and len(value) >= 1
                for value in (last, bid, ask, volume)
            ):
                raise ValueError("Ticker fields must be non-empty lists.")

            if len(volume) < 2:
                raise ValueError("Ticker volume field is incomplete.")

            last_price = self._decimal(last[0], "last price")
            bid_price = self._decimal(bid[0], "bid price")
            ask_price = self._decimal(ask[0], "ask price")
            base_volume = self._decimal(volume[1], "volume")

            if (
                last_price <= 0
                or bid_price <= 0
                or ask_price <= 0
                or base_volume < 0
            ):
                raise ValueError("Ticker values are outside valid ranges.")

            if bid_price > ask_price:
                raise ValueError("Bid price cannot exceed ask price.")

            return MarketTickerData(
                instrument_id=instrument_id,
                provider=self.provider_name,
                observed_at=datetime.now(timezone.utc),
                last_price=last_price,
                bid_price=bid_price,
                ask_price=ask_price,
                volume=base_volume,
                volume_type=VolumeType.BASE_VOLUME,
            )

        except (
            KeyError,
            IndexError,
            TypeError,
            ValueError,
            ValidationError,
            ProviderInvalidResponseError,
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
        """Fetch completed historical Kraken OHLC candles."""

        if (
            start_time.tzinfo is None
            or start_time.utcoffset() is None
            or end_time.tzinfo is None
            or end_time.utcoffset() is None
        ):
            raise ValueError(
                "Candle timestamps must be timezone-aware."
            )

        if start_time >= end_time:
            raise ValueError(
                "Start time must be before end time."
            )

        if (
            not isinstance(limit, int)
            or isinstance(limit, bool)
            or not 1 <= limit <= self.config.max_candles_per_request
        ):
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

        pair_key = self._get_pair_key(result)
        rows = result[pair_key]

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
        now = datetime.now(timezone.utc)

        candles: list[MarketCandleCreate] = []
        seen_open_times: set[datetime] = set()

        for item in rows:
            if not isinstance(item, list) or len(item) < 7:
                raise ProviderInvalidResponseError(
                    self.provider_name,
                    "Candle response contains an invalid row.",
                )

            try:
                timestamp = self._decimal(
                    item[0],
                    "candle timestamp",
                )

                if timestamp != timestamp.to_integral_value():
                    raise ValueError(
                        "Candle timestamp must be an integer."
                    )

                open_time = datetime.fromtimestamp(
                    int(timestamp),
                    tz=timezone.utc,
                )

                close_time = open_time + duration

                # Exclude candles outside the requested interval.
                if open_time < start_utc or open_time >= end_utc:
                    continue

                # Kraken's final OHLC row represents the current
                # candle and may still be incomplete.
                if close_time > now:
                    continue

                if open_time in seen_open_times:
                    raise ValueError(
                        "Duplicate candle opening timestamp."
                    )

                open_price = self._decimal(
                    item[1],
                    "open price",
                )
                high_price = self._decimal(
                    item[2],
                    "high price",
                )
                low_price = self._decimal(
                    item[3],
                    "low price",
                )
                close_price = self._decimal(
                    item[4],
                    "close price",
                )
                volume = self._decimal(
                    item[6],
                    "volume",
                )

                if min(
                    open_price,
                    high_price,
                    low_price,
                    close_price,
                ) <= 0:
                    raise ValueError(
                        "Candle prices must be positive."
                    )

                if volume < 0:
                    raise ValueError(
                        "Candle volume cannot be negative."
                    )

                if high_price < max(open_price, close_price, low_price):
                    raise ValueError(
                        "Candle high price is inconsistent."
                    )

                if low_price > min(open_price, close_price, high_price):
                    raise ValueError(
                        "Candle low price is inconsistent."
                    )

                candle = MarketCandleCreate(
                    instrument_id=instrument_id,
                    timeframe=timeframe,
                    open_time=open_time,
                    close_time=close_time,
                    open_price=open_price,
                    high_price=high_price,
                    low_price=low_price,
                    close_price=close_price,
                    volume=volume,
                    volume_type=VolumeType.BASE_VOLUME,
                    provider=self.provider_name,
                )

                candles.append(candle)
                seen_open_times.add(open_time)

            except (
                TypeError,
                ValueError,
                IndexError,
                OverflowError,
                ValidationError,
                ProviderInvalidResponseError,
            ) as exc:
                raise ProviderInvalidResponseError(
                    self.provider_name,
                    "Candle row contains invalid values.",
                ) from exc

        candles.sort(
            key=lambda candle: candle.open_time
        )

        return candles[-limit:]

    async def close(self) -> None:
        """Close the HTTP client when owned by this provider."""

        if self._owns_client:
            await self.client.aclose()
            
