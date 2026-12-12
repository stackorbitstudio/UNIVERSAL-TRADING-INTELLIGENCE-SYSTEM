
"""Build structured historical candle datasets."""

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal

from app.market_data.schemas import MarketCandleCreate, Timeframe


@dataclass(frozen=True)
class HistoricalDataset:
    """Structured historical candle dataset."""

    instrument_id: str
    timeframe: Timeframe
    candles: tuple[MarketCandleCreate, ...]
    start_time: datetime | None
    end_time: datetime | None

    @property
    def count(self) -> int:
        return len(self.candles)

    @property
    def highest_price(self) -> Decimal | None:
        if not self.candles:
            return None

        return max(candle.high for candle in self.candles)

    @property
    def lowest_price(self) -> Decimal | None:
        if not self.candles:
            return None

        return min(candle.low for candle in self.candles)


class HistoricalDatasetBuilder:
    """Create clean, ordered datasets from historical candles."""

    def build(
        self,
        candles: list[MarketCandleCreate],
        instrument_id: str,
        timeframe: Timeframe,
    ) -> HistoricalDataset:
        """Filter, deduplicate, and sort historical candles."""

        if not instrument_id.strip():
            raise ValueError("Instrument ID cannot be empty.")

        selected: dict[datetime, MarketCandleCreate] = {}

        for candle in candles:
            if candle.instrument_id != instrument_id:
                continue

            if candle.timeframe != timeframe:
                continue

            selected[candle.open_time] = candle

        ordered = tuple(
            selected[timestamp]
            for timestamp in sorted(selected)
        )

        return HistoricalDataset(
            instrument_id=instrument_id,
            timeframe=timeframe,
            candles=ordered,
            start_time=(
                ordered[0].open_time if ordered else None
            ),
            end_time=(
                ordered[-1].close_time if ordered else None
            ),
      )
      
