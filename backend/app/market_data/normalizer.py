"""Normalize market data into consistent internal representations."""

from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation

from app.market_data.schemas import (
    MarketCandleCreate,
    MarketTickerData,
    Timeframe,
    VolumeType,
)


@dataclass(frozen=True)
class NormalizedTicker:
    """Exchange-independent ticker representation."""

    instrument_id: int
    symbol: str
    provider: str
    observed_at: datetime
    last_price: Decimal
    bid_price: Decimal
    ask_price: Decimal
    volume: Decimal
    volume_type: VolumeType


class MarketDataNormalizer:
    """Normalize symbols, timestamps, and numeric market values."""

    @staticmethod
    def normalize_symbol(symbol: str) -> str:
        """Convert a separated symbol to BASE/QUOTE format."""

        value = symbol.strip().upper()

        for separator in ("-", "_"):
            value = value.replace(separator, "/")

        parts = value.split("/")

        if len(parts) != 2 or not all(parts):
            raise ValueError(
                "Symbol must contain base and quote assets."
            )

        return f"{parts[0]}/{parts[1]}"

    @staticmethod
    def normalize_decimal(value: object) -> Decimal:
        """Convert a numeric value into a finite Decimal."""

        try:
            result = Decimal(str(value))
        except (InvalidOperation, ValueError, TypeError) as exc:
            raise ValueError(
                "Invalid market-data numeric value."
            ) from exc

        if not result.is_finite():
            raise ValueError(
                "Market-data numeric value must be finite."
            )

        return result

    @staticmethod
    def normalize_timestamp(value: datetime) -> datetime:
        """Convert an aware datetime to UTC."""

        if value.tzinfo is None:
            raise ValueError(
                "Timestamp must be timezone-aware."
            )

        return value.astimezone(timezone.utc)

    def normalize_ticker(
        self,
        ticker: MarketTickerData,
        symbol: str,
    ) -> NormalizedTicker:
        """Create a normalized ticker representation."""

        return NormalizedTicker(
            instrument_id=ticker.instrument_id,
            symbol=self.normalize_symbol(symbol),
            provider=ticker.provider.strip().lower(),
            observed_at=self.normalize_timestamp(
                ticker.observed_at
            ),
            last_price=self.normalize_decimal(
                ticker.last_price
            ),
            bid_price=self.normalize_decimal(
                ticker.bid_price
            ),
            ask_price=self.normalize_decimal(
                ticker.ask_price
            ),
            volume=self.normalize_decimal(
                ticker.volume
            ),
            volume_type=ticker.volume_type,
        )

    def normalize_candle(
        self,
        candle: MarketCandleCreate,
    ) -> MarketCandleCreate:
        """Return a candle with UTC timestamps and normalized values."""

        return candle.model_copy(
            update={
                "open_time": self.normalize_timestamp(
                    candle.open_time
                ),
                "close_time": self.normalize_timestamp(
                    candle.close_time
                ),
                "open_price": self.normalize_decimal(
                    candle.open_price
                ),
                "high_price": self.normalize_decimal(
                    candle.high_price
                ),
                "low_price": self.normalize_decimal(
                    candle.low_price
                ),
                "close_price": self.normalize_decimal(
                    candle.close_price
                ),
                "volume": self.normalize_decimal(
                    candle.volume
                ),
                "provider": candle.provider.strip().lower(),
            }
        )

    def normalize_candles(
        self,
        candles: list[MarketCandleCreate],
    ) -> list[MarketCandleCreate]:
        """Normalize and chronologically sort candle data."""

        normalized = [
            self.normalize_candle(candle)
            for candle in candles
        ]

        normalized.sort(
            key=lambda candle: (
                candle.instrument_id,
                candle.timeframe.value,
                candle.open_time,
            )
        )

        return normalized
