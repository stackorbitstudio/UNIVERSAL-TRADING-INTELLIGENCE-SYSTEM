
"""Calculate metadata for historical candle datasets."""

from dataclasses import dataclass
from datetime import datetime

from app.market_data.history_dataset import HistoricalDataset


@dataclass(frozen=True)
class HistoricalDatasetMetadata:
    """Descriptive metadata for a historical dataset."""

    instrument_id: str
    timeframe: str
    candle_count: int
    start_time: datetime | None
    end_time: datetime | None
    duration_seconds: float
    average_interval_seconds: float | None
    is_chronological: bool
    has_duplicate_timestamps: bool


class HistoricalMetadataBuilder:
    """Build descriptive metadata without modifying the dataset."""

    def build(
        self,
        dataset: HistoricalDataset,
    ) -> HistoricalDatasetMetadata:
        """Calculate dataset duration and timestamp statistics."""

        candles = dataset.candles
        timestamps = [
            candle.open_time for candle in candles
        ]

        intervals = [
            (current - previous).total_seconds()
            for previous, current in zip(
                timestamps,
                timestamps[1:],
            )
        ]

        chronological = all(
            current > previous
            for previous, current in zip(
                timestamps,
                timestamps[1:],
            )
        )

        duplicate_timestamps = (
            len(timestamps) != len(set(timestamps))
        )

        duration = 0.0

        if dataset.start_time and dataset.end_time:
            duration = (
                dataset.end_time - dataset.start_time
            ).total_seconds()

        average_interval = (
            sum(intervals) / len(intervals)
            if intervals else None
        )

        return HistoricalDatasetMetadata(
            instrument_id=dataset.instrument_id,
            timeframe=dataset.timeframe.value,
            candle_count=len(candles),
            start_time=dataset.start_time,
            end_time=dataset.end_time,
            duration_seconds=duration,
            average_interval_seconds=average_interval,
            is_chronological=chronological,
            has_duplicate_timestamps=duplicate_timestamps,
      )
      
