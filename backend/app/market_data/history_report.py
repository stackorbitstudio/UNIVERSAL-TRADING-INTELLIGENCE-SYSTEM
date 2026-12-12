
"""Build summary reports for historical market data."""

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal

from app.market_data.history_service import (
    HistoricalDataServiceResult,
)


@dataclass(frozen=True)
class HistoricalDataReport:
    """Summary of a historical market data collection."""

    provider: str
    instrument_id: str
    timeframe: str
    total_candles: int
    request_count: int
    first_candle_time: datetime | None
    last_candle_time: datetime | None
    highest_price: Decimal | None
    lowest_price: Decimal | None
    total_volume: Decimal
    validation_passed: bool
    duplicate_count: int
    invalid_candle_count: int
    missing_interval_count: int
    errors: tuple[str, ...]


class HistoricalDataReportBuilder:
    """Create reports from historical collection results."""

    def build(
        self,
        result: HistoricalDataServiceResult,
    ) -> HistoricalDataReport:
        """Build a report without modifying the collected candles."""

        data = result.data
        validation = result.validation
        candles = data.candles

        highest_price = (
            max(candle.high for candle in candles)
            if candles else None
        )

        lowest_price = (
            min(candle.low for candle in candles)
            if candles else None
        )

        total_volume = sum(
            (candle.volume for candle in candles),
            Decimal("0"),
        )

        return HistoricalDataReport(
            provider=data.provider,
            instrument_id=data.instrument_id,
            timeframe=data.timeframe.value,
            total_candles=len(candles),
            request_count=data.request_count,
            first_candle_time=(
                candles[0].open_time if candles else None
            ),
            last_candle_time=(
                candles[-1].open_time if candles else None
            ),
            highest_price=highest_price,
            lowest_price=lowest_price,
            total_volume=total_volume,
            validation_passed=validation.is_valid,
            duplicate_count=validation.duplicate_count,
            invalid_candle_count=validation.invalid_candle_count,
            missing_interval_count=validation.missing_interval_count,
            errors=validation.errors,
  )
  
