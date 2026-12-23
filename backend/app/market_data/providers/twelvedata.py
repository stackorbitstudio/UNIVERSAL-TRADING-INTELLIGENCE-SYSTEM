"""Twelve Data Forex market-data provider."""

from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
from typing import Any

from pydantic import ValidationError

from app.market_data.providers.base import MarketDataProvider
from app.market_data.providers.errors import (
    MarketDataProviderError,
    ProviderAuthenticationError,
    ProviderInvalidResponseError,
    ProviderRateLimitError,
)
from app.market_data.providers.http_client import create_http_client
from app.market_data.providers.http_request import get_json
from app.market_data.providers.twelvedata_config import TwelveDataConfig
from app.market_data.schemas import (
    MarketCandleCreate,
    MarketTickerData,
    Timeframe,
    VolumeType,
)


class TwelveDataProvider(MarketDataProvider):
    """Read-only Twelve Data integration for Forex market data."""

    INTERVALS = {
        Timeframe.M1: "1min",
        Timeframe.M5: "5min",
        Timeframe.M15: "15min",
        Timeframe.M30: "30min",
        Timeframe.H1: "1h",
        Timeframe.H4: "4h",
        Timeframe.D1: "1day",
        Timeframe.W1: "1week",
    }

    DURATIONS = {
        Timeframe.M1: timedelta(minutes=1),
        Timeframe.M5: timedelta(minutes=5),
        Timeframe.M15: timedelta(minutes=15),
        Timeframe.M30: timedelta(minutes=30),
        Timeframe.H1: timedelta(hours=1),
        Timeframe.H4: timedelta(hours=4),
        Timeframe.D1: timedelta(days=1),
        Timeframe.W1: timedelta(days=7),
    }

    def __init__(
        self,
        config: TwelveDataConfig | None = None,
        client: Any | None = None,
    ) -> None:
        self.config = config or TwelveDataConfig()
        self._owns_client = client is None

        self.client = client or create_http_client(
            timeout=self.config.request_timeout_seconds,
            user_agent=self.config.user_agent,
        )

    @property
    def provider_name(self) -> str:
        return "twelvedata"

    @staticmethod
    def _normalize_symbol(symbol: str) -> str:
        """Convert common UTIS Forex symbols to Twelve Data format."""

        normalized = symbol.strip().upper().replace("/", "")

        if (
            len(normalized) != 6
            or not normalized.isalpha()
        ):
            raise ValueError(
                "Twelve Data requires a valid six-letter Forex pair."
            )

        return f"{normalized[:3]}/{normalized[3:]}"

    @staticmethod
    def _decimal(
        value: Any,
        field_name: str,
        allow_zero: bool = False,
    ) -> Decimal:
        """Convert provider values into finite Decimal numbers."""

        try:
            number = Decimal(str(value))

            if not number.is_finite():
                raise ValueError("Value must be finite.")

            if allow_zero:
                if number < 0:
                    raise ValueError("Value cannot be negative.")
            elif number <= 0:
                raise ValueError("Value must be positive.")

            return number

        except (
            InvalidOperation,
            TypeError,
            ValueError,
        ) as exc:
            raise ProviderInvalidResponseError(
                "twelvedata",
                f"Invalid numeric value for {field_name}.",
            ) from exc

    @staticmethod
    def _parse_datetime(value: Any) -> datetime:
        """Parse Twelve Data timestamps into timezone-aware UTC."""

        try:
            if isinstance(value, (int, float)):
                parsed = datetime.fromtimestamp(
                    value,
                    tz=timezone.utc,
                )
            elif isinstance(value, str):
                normalized = value.strip().replace("Z", "+00:00")

                try:
                    parsed = datetime.fromisoformat(normalized)
                except ValueError:
                    parsed = datetime.strptime(
                        normalized,
                        "%Y-%m-%d %H:%M:%S",
                    )
            else:
                raise ValueError("Unsupported timestamp type.")

            if parsed.tzinfo is None or parsed.utcoffset() is None:
                parsed = parsed.replace(tzinfo=timezone.utc)

            return parsed.astimezone(timezone.utc)

        except (TypeError, ValueError, OverflowError) as exc:
            raise ProviderInvalidResponseError(
                "twelvedata",
                "Provider returned an invalid timestamp.",
            ) from exc

    def _validate_api_response(
        self,
        data: Any,
        expected_type: type,
    ) -> Any:
        """Validate Twelve Data application-level error responses."""

        if not isinstance(data, expected_type):
            raise ProviderInvalidResponseError(
                self.provider_name,
                "Provider returned an unexpected response structure.",
            )

        if isinstance(data, dict) and (
            data.get("status") == "error"
            or "code" in data and "message" in data
            and "values" not in data
            and "close" not in data
            and "price" not in data
        ):
            code = str(data.get("code", "")).strip()
            message = str(data.get("message", "")).strip().lower()

            if code in {"401", "403"} or any(
                term in message
                for term in ("invalid api key", "unauthorized", "api key")
            ):
                raise ProviderAuthenticationError(self.provider_name)

            if code == "429" or any(
                term in message
                for term in ("rate limit", "api credits", "credits")
            ):
                raise ProviderRateLimitError(self.provider_name)

            raise MarketDataProviderError(
                provider_name=self.provider_name,
                message="Twelve Data rejected the market-data request.",
            )

        return data

    async def _request(
        self,
        endpoint: str,
        params: dict[str, Any] | None = None,
    ) -> dict:
        """Perform an authenticated Twelve Data GET request."""

        request_params = dict(params or {})
        request_params["apikey"] = self.config.api_key

        data = await get_json(
            client=self.client,
            url=f"{self.config.base_url.rstrip('/')}/{endpoint}",
            provider_name=self.provider_name,
            params=request_params,
        )

        return self._validate_api_response(data, dict)

    async def fetch_ticker(
        self,
        instrument_id: int,
        symbol: str,
    ) -> MarketTickerData:
        """Fetch the latest Forex quote."""

        pair = self._normalize_symbol(symbol)

        data = await self._request(
            "quote",
            {
                "symbol": pair,
                "format": "JSON",
            },
        )

        try:
            raw_price = data.get("close") or data.get("price")

            if raw_price is None:
                raise ValueError("Quote has no usable latest price.")

            last_price = self._decimal(
                raw_price,
                "last price",
            )

            bid_price = None
            ask_price = None
            volume = None
            volume_type = VolumeType.UNKNOWN

            if data.get("bid") not in (None, "", "null"):
                bid_price = self._decimal(
                    data["bid"],
                    "bid price",
                )

            if data.get("ask") not in (None, "", "null"):
                ask_price = self._decimal(
                    data["ask"],
                    "ask price",
                )

            if data.get("volume") not in (None, "", "null"):
                volume = self._decimal(
                    data["volume"],
                    "volume",
                    allow_zero=True,
                )
                volume_type = VolumeType.TICK_VOLUME

            observed_at = datetime.now(timezone.utc)

            if data.get("datetime"):
                observed_at = self._parse_datetime(data["datetime"])
            elif data.get("timestamp") is not None:
                observed_at = self._parse_datetime(data["timestamp"])

            return MarketTickerData(
                instrument_id=instrument_id,
                provider=self.provider_name,
                observed_at=observed_at,
                last_price=last_price,
                bid_price=bid_price,
                ask_price=ask_price,
                volume=volume,
                volume_type=volume_type,
            )

        except (
            KeyError,
            TypeError,
            ValueError,
            ValidationError,
        ) as exc:
            raise ProviderInvalidResponseError(
                self.provider_name,
                "Quote response contains invalid fields.",
            ) from exc

    async def fetch_candles(
        self,
        instrument_id: int,
        symbol: str,
        timeframe: Timeframe,
        start_time: datetime,
        end_time: datetime,
        limit: int = 500,
    ) -> list[MarketCandleCreate]:
        """Fetch historical Forex OHLC candles."""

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
            raise ValueError("Invalid candle request limit.")

        interval = self.INTERVALS.get(timeframe)
        duration = self.DURATIONS.get(timeframe)

        if interval is None or duration is None:
            raise ValueError(
                "Twelve Data does not support this timeframe."
            )

        pair = self._normalize_symbol(symbol)

        start_utc = start_time.astimezone(timezone.utc)
        end_utc = end_time.astimezone(timezone.utc)

        data = await self._request(
            "time_series",
            {
                "symbol": pair,
                "interval": interval,
                "start_date": start_utc.strftime("%Y-%m-%d %H:%M:%S"),
                "end_date": end_utc.strftime("%Y-%m-%d %H:%M:%S"),
                "outputsize": limit,
                "order": "ASC",
                "format": "JSON",
            },
        )

        rows = data.get("values")

        if not isinstance(rows, list):
            raise ProviderInvalidResponseError(
                self.provider_name,
                "Historical response does not contain a values list.",
            )

        if len(rows) > limit:
            raise ProviderInvalidResponseError(
                self.provider_name,
                "Provider returned more candles than requested.",
            )

        candles: list[MarketCandleCreate] = []
        seen_open_times: set[datetime] = set()

        for item in rows:
            if not isinstance(item, dict):
                raise ProviderInvalidResponseError(
                    self.provider_name,
                    "Historical response contains an invalid candle row.",
                )

            try:
                open_time = self._parse_datetime(item["datetime"])

                if open_time < start_utc or open_time >= end_utc:
                    continue

                if open_time in seen_open_times:
                    raise ValueError("Duplicate candle timestamp.")

                seen_open_times.add(open_time)

                open_price = self._decimal(
                    item["open"],
                    "open price",
                )
                high_price = self._decimal(
                    item["high"],
                    "high price",
                )
                low_price = self._decimal(
                    item["low"],
                    "low price",
                )
                close_price = self._decimal(
                    item["close"],
                    "close price",
                )

                raw_volume = item.get("volume")

                if raw_volume in (None, "", "null"):
                    volume = Decimal("0")
                    volume_type = VolumeType.UNKNOWN
                else:
                    volume = self._decimal(
                        raw_volume,
                        "volume",
                        allow_zero=True,
                    )
                    volume_type = VolumeType.TICK_VOLUME

                candles.append(
                    MarketCandleCreate(
                        instrument_id=instrument_id,
                        timeframe=timeframe,
                        open_time=open_time,
                        close_time=open_time + duration,
                        open_price=open_price,
                        high_price=high_price,
                        low_price=low_price,
                        close_price=close_price,
                        volume=volume,
                        volume_type=volume_type,
                        provider=self.provider_name,
                    )
                )

            except (
                KeyError,
                TypeError,
                ValueError,
                ValidationError,
            ) as exc:
                raise ProviderInvalidResponseError(
                    self.provider_name,
                    "Historical candle contains invalid fields.",
                ) from exc

        candles.sort(key=lambda candle: candle.open_time)

        return candles

    async def close(self) -> None:
        """Close the HTTP client when owned by this provider."""

        if self._owns_client:
            await self.client.aclose()
