
"""Fetch missing historical candles to repair data gaps."""

from dataclasses import dataclass

from app.market_data.gap_repair import HistoricalGapRepairPlanner
from app.market_data.providers.base import MarketDataProvider
from app.market_data.schemas import MarketCandleCreate, Timeframe


@dataclass(frozen=True)
class GapRepairResult:
    """Result of a historical gap repair operation."""

    provider: str
    instrument_id: str
    requested_windows: int
    repaired_candles: list[MarketCandleCreate]

    @property
    def repaired_count(self) -> int:
        return len(self.repaired_candles)


class HistoricalGapRepairService:
    """Repair missing historical candle intervals."""

    def __init__(
        self,
        planner: HistoricalGapRepairPlanner | None = None,
    ) -> None:
        self.planner = planner or HistoricalGapRepairPlanner()

    async def repair(
        self,
        provider: MarketDataProvider,
        instrument_id: str,
        symbol: str,
        timeframe: Timeframe,
        missing_open_times,
        max_candles_per_request: int = 500,
    ) -> GapRepairResult:
        """Fetch candles for identified missing intervals."""

        if not instrument_id.strip():
            raise ValueError("Instrument ID cannot be empty.")

        if not symbol.strip():
            raise ValueError("Symbol cannot be empty.")

        if max_candles_per_request < 1:
            raise ValueError("Request limit must be positive.")

        windows = self.planner.plan(
            missing_open_times=missing_open_times,
            timeframe=timeframe,
        )

        repaired: dict = {}

        for window in windows:
            cursor = window.start_time

            while cursor < window.end_time:
                remaining_seconds = (
                    window.end_time - cursor
                ).total_seconds()

                interval_seconds = (
                    self.planner.TIMEFRAME_SECONDS[timeframe]
                )

                request_count = min(
                    max_candles_per_request,
                    max(
                        1,
                        int(
                            remaining_seconds
                            // interval_seconds
                        ),
                    ),
                )

                request_end = min(
                    window.end_time,
                    cursor + (
                        __import__("datetime").timedelta(
                            seconds=(
                                interval_seconds * request_count
                            )
                        )
                    ),
                )

                candles = await provider.fetch_candles(
                    instrument_id=instrument_id,
                    symbol=symbol,
                    timeframe=timeframe,
                    start_time=cursor,
                    end_time=request_end,
                    limit=request_count,
                )

                for candle in candles:
                    if candle.instrument_id != instrument_id:
                        continue

                    if candle.timeframe != timeframe:
                        continue

                    if cursor <= candle.open_time < request_end:
                        repaired[candle.open_time] = candle

                cursor = request_end

        ordered = [
            repaired[timestamp]
            for timestamp in sorted(repaired)
        ]

        return GapRepairResult(
            provider=provider.provider_name,
            instrument_id=instrument_id,
            requested_windows=len(windows),
            repaired_candles=ordered,
)
      
