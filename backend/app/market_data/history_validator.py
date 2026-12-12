
"""Validate historical candle collections."""

from dataclasses import dataclass
from datetime import datetime

from app.market_data.schemas import MarketCandleCreate, Timeframe


@dataclass(frozen=True)
class HistoricalValidationResult:
    """Validation summary for historical candles."""

    is_valid: bool
    total_candles: int
    duplicate_count: int
    invalid_candle_count: int
    missing_interval_count: int
    errors: tuple[str, ...]


class HistoricalCandleValidator:
    """Check historical candle ordering and data integrity."""

    TIMEFRAME_SECONDS = {
        Timeframe.M1: 60,
        Timeframe.M5: 300,
        Timeframe.M15: 900,
        Timeframe.M30: 1800,
        Timeframe.H1: 3600,
        Timeframe.H4: 14400,
        Timeframe.D1: 86400,
        Timeframe.W1: 604800,
    }

    def validate(
        self,
        candles: list[MarketCandleCreate],
        timeframe: Timeframe,
    ) -> HistoricalValidationResult:
        """Validate candle values, duplicates, and time gaps."""

        errors: list[str] = []
        seen: set[tuple[str, datetime]] = set()
        duplicate_count = 0
        invalid_count = 0

        interval = self.TIMEFRAME_SECONDS.get(timeframe)

        if interval is None:
            raise ValueError("Unsupported timeframe.")

        ordered = sorted(candles, key=lambda candle: candle.open_time)

        for candle in candles:
            identity = (candle.instrument_id, candle.open_time)

            if identity in seen:
                duplicate_count += 1
            else:
                seen.add(identity)

            if candle.timeframe != timeframe:
                invalid_count += 1
                errors.append(
                    f"Unexpected timeframe at {candle.open_time}."
                )

            if (
                candle.open_time.tzinfo is None
                or candle.close_time.tzinfo is None
            ):
                invalid_count += 1
                errors.append(
                    f"Naive timestamp at {candle.open_time}."
                )
                continue

            if candle.close_time <= candle.open_time:
                invalid_count += 1
                errors.append(
                    f"Invalid candle time range at {candle.open_time}."
                )

            if (
                candle.high < candle.low
                or candle.high < candle.open
                or candle.high < candle.close
                or candle.low > candle.open
                or candle.low > candle.close
                or candle.volume < 0
            ):
                invalid_count += 1
                errors.append(
                    f"Invalid OHLC or volume at {candle.open_time}."
                )

        if duplicate_count:
            errors.append(
                f"Found {duplicate_count} duplicate candle(s)."
            )

        missing_count = 0

        for previous, current in zip(ordered, ordered[1:]):
            elapsed = (
                current.open_time - previous.open_time
            ).total_seconds()

            if elapsed > interval:
                missing = max(
                    0,
                    int(elapsed // interval) - 1,
                )
                missing_count += missing

        if missing_count:
            errors.append(
                f"Found {missing_count} missing candle interval(s)."
            )

        return HistoricalValidationResult(
            is_valid=(
                invalid_count == 0
                and duplicate_count == 0
                and missing_count == 0
            ),
            total_candles=len(candles),
            duplicate_count=duplicate_count,
            invalid_candle_count=invalid_count,
            missing_interval_count=missing_count,
            errors=tuple(errors),
  )
      
