
"""Coordinate historical candle fetching and validation."""

from dataclasses import dataclass

from app.market_data.history import (
    HistoricalCandleFetcher,
    HistoricalCandleResult,
)
from app.market_data.history_validator import (
    HistoricalCandleValidator,
    HistoricalValidationResult,
)
from app.market_data.providers.base import MarketDataProvider
from app.market_data.schemas import Timeframe


@dataclass(frozen=True)
class HistoricalDataServiceResult:
    """Combined historical data and validation result."""

    data: HistoricalCandleResult
    validation: HistoricalValidationResult

    @property
    def is_usable(self) -> bool:
        """Return whether the historical dataset passed validation."""

        return self.validation.is_valid


class HistoricalDataService:
    """Fetch and validate historical market data."""

    def __init__(
        self,
        fetcher: HistoricalCandleFetcher | None = None,
        validator: HistoricalCandleValidator | None = None,
    ) -> None:
        self.fetcher = fetcher or HistoricalCandleFetcher()
        self.validator = validator or HistoricalCandleValidator()

    async def collect(
        self,
        provider: MarketDataProvider,
        instrument_id: str,
        symbol: str,
        timeframe: Timeframe,
        start_time,
        end_time,
        max_candles_per_request: int,
    ) -> HistoricalDataServiceResult:
        """Collect historical candles and validate the result."""

        data = await self.fetcher.fetch(
            provider=provider,
            instrument_id=instrument_id,
            symbol=symbol,
            timeframe=timeframe,
            start_time=start_time,
            end_time=end_time,
            max_candles_per_request=max_candles_per_request,
        )

        validation = self.validator.validate(
            candles=data.candles,
            timeframe=timeframe,
        )

        return HistoricalDataServiceResult(
            data=data,
            validation=validation,
  )
  
