
"""Analyze historical candle coverage."""

from dataclasses import dataclass
from datetime import datetime

from app.market_data.schemas import MarketCandleCreate, Timeframe


@dataclass(frozen=True)
class CoverageResult:
    """Historical candle coverage statistics."""

    expected_candles: int
    received_candles: int
    missing_candles: int
    coverage_percentage: float
    start_time: datetime
    end_time: datetime


class HistoricalCoverageAnalyzer:
    """Measure historical candle coverage."""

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

    def analyze(
        self,
        candles: list[MarketCandleCreate],
        timeframe: Timeframe,
        start_time: datetime,
        end_time: datetime,
    ) -> CoverageResult:
        """Calculate expected and received candle coverage."""

        if start_time.tzinfo is None or end_time.tzinfo is None:
            raise ValueError("Timestamps must be timezone-aware.")

        if start_time >= end_time:
            raise ValueError("Start time must be before end time.")

        interval = self.TIMEFRAME_SECONDS.get(timeframe)

        if interval is None:
            raise ValueError("Unsupported timeframe.")

        start = start_time.timestamp()
        end = end_time.timestamp()

        expected = max(
            0,
            int((end - start) // interval),
        )

        unique_times = {
            candle.open_time
            for candle in candles
            if (
                candle.timeframe == timeframe
                and start_time <= candle.open_time < end_time
            )
        }

        received = len(unique_times)
        missing = max(0, expected - received)

        percentage = (
            (received / expected) * 100
            if expected > 0
            else 100.0
        )

        return CoverageResult(
            expected_candles=expected,
            received_candles=received,
            missing_candles=missing,
            coverage_percentage=round(percentage, 2),
            start_time=start_time,
            end_time=end_time,
  )
  
