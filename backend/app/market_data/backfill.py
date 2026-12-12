
"""Coordinate historical candle backfill and gap repair."""

from dataclasses import dataclass
from datetime import datetime

from app.market_data.history_service import HistoricalDataService
from app.market_data.repair_service import HistoricalGapRepairService
from app.market_data.schemas import MarketCandleCreate, Timeframe
from app.market_data.providers.base import MarketDataProvider


@dataclass(frozen=True)
class HistoricalBackfillResult:
    """Combined result of historical backfill."""

    initial_candles: int
    repaired_candles: int
    total_unique_candles: int
    repair_windows: int
    candles: list[MarketCandleCreate]


class HistoricalBackfillCoordinator:
    """Collect historical data and repair identified gaps."""

    def __init__(
        self,
        history_service: HistoricalDataService | None = None,
        repair_service: HistoricalGapRepairService | None = None,
    ) -> None:
        self.history_service = (
            history_service or HistoricalDataService()
        )
        self.repair_service = (
            repair_service or HistoricalGapRepairService()
        )

    async def backfill(
        self,
        provider: MarketDataProvider,
        instrument_id: str,
        symbol: str,
        timeframe: Timeframe,
        start_time: datetime,
        end_time: datetime,
        max_candles_per_request: int = 500,
    ) -> HistoricalBackfillResult:
        """Fetch historical candles and repair missing intervals."""

        initial = await self.history_service.collect(
            provider=provider,
            instrument_id=instrument_id,
            symbol=symbol,
            timeframe=timeframe,
            start_time=start_time,
            end_time=end_time,
            max_candles_per_request=max_candles_per_request,
        )

        candles_by_time = {
            candle.open_time: candle
            for candle in initial.data.candles
        }

        interval = (
            self.repair_service.planner
            .TIMEFRAME_SECONDS[timeframe]
        )

        start_timestamp = start_time.timestamp()
        end_timestamp = end_time.timestamp()

        expected_times = []
        cursor = start_timestamp

        while cursor < end_timestamp:
            expected_times.append(
                datetime.fromtimestamp(
                    cursor,
                    tz=start_time.tzinfo,
                )
            )
            cursor += interval

        missing_times = [
            timestamp
            for timestamp in expected_times
            if timestamp not in candles_by_time
        ]

        repaired_count = 0
        repair_windows = 0

        if missing_times:
            repair = await self.repair_service.repair(
                provider=provider,
                instrument_id=instrument_id,
                symbol=symbol,
                timeframe=timeframe,
                missing_open_times=missing_times,
                max_candles_per_request=max_candles_per_request,
            )

            repair_windows = repair.requested_windows

            for candle in repair.repaired_candles:
                if candle.open_time not in candles_by_time:
                    candles_by_time[candle.open_time] = candle
                    repaired_count += 1

        ordered = [
            candles_by_time[timestamp]
            for timestamp in sorted(candles_by_time)
        ]

        return HistoricalBackfillResult(
            initial_candles=len(initial.data.candles),
            repaired_candles=repaired_count,
            total_unique_candles=len(ordered),
            repair_windows=repair_windows,
            candles=ordered,
      )
      
