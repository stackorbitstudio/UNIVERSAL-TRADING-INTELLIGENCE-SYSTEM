
"""Fetch historical candles in provider-safe request windows."""

from dataclasses import dataclass
from datetime import datetime

from app.market_data.candle_planner import CandleRequestPlanner
from app.market_data.providers.base import MarketDataProvider
from app.market_data.schemas import MarketCandleCreate, Timeframe


@dataclass(frozen=True)
class HistoricalCandleResult:
    """Result of a historical candle collection."""

    provider: str
    instrument_id: str
    timeframe: Timeframe
    requested_start: datetime
    requested_end: datetime
    candles: list[MarketCandleCreate]
    request_count: int

    @property
    def candle_count(self) -> int:
        return len(self.candles)


class HistoricalCandleFetcher:
    """Fetch and combine historical candles from one provider."""

    def __init__(
        self,
        planner: CandleRequestPlanner | None = None,
    ) -> None:
        self.planner = planner or CandleRequestPlanner()

    async def fetch(
        self,
        provider: MarketDataProvider,
        instrument_id: str,
        symbol: str,
        timeframe: Timeframe,
        start_time: datetime,
        end_time: datetime,
        max_candles_per_request: int,
    ) -> HistoricalCandleResult:
        """Fetch historical candles across planned time windows."""

        if not instrument_id.strip():
            raise ValueError("Instrument ID cannot be empty.")

        if not symbol.strip():
            raise ValueError("Symbol cannot be empty.")

        windows = self.planner.plan(
            timeframe=timeframe,
            start_time=start_time,
            end_time=end_time,
            max_candles_per_request=max_candles_per_request,
        )

        collected: dict[datetime, MarketCandleCreate] = {}

        for window in windows:
            candles = await provider.fetch_candles(
                instrument_id=instrument_id,
                symbol=symbol,
                timeframe=timeframe,
                start_time=window.start_time,
                end_time=window.end_time,
                limit=window.limit,
            )

            for candle in candles:
                if candle.instrument_id != instrument_id:
                    continue

                if candle.timeframe != timeframe:
                    continue

                if not (
                    window.start_time
                    <= candle.open_time
                    < window.end_time
                ):
                    continue

                collected[candle.open_time] = candle

        ordered_candles = [
            collected[timestamp]
            for timestamp in sorted(collected)
        ]

        return HistoricalCandleResult(
            provider=provider.provider_name,
            instrument_id=instrument_id,
            timeframe=timeframe,
            requested_start=start_time,
            requested_end=end_time,
            candles=ordered_candles,
            request_count=len(windows),
  )
      
