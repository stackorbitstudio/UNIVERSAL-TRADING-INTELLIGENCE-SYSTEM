
"""Split historical datasets chronologically."""

from dataclasses import dataclass

from app.market_data.history_dataset import HistoricalDataset


@dataclass(frozen=True)
class HistoricalDatasetSplit:
    """Chronological training, validation, and testing datasets."""

    training: HistoricalDataset
    validation: HistoricalDataset
    testing: HistoricalDataset


class HistoricalDatasetSplitter:
    """Split historical candles without random shuffling."""

    def split(
        self,
        dataset: HistoricalDataset,
        training_ratio: float = 0.70,
        validation_ratio: float = 0.15,
    ) -> HistoricalDatasetSplit:
        """Create chronological dataset partitions."""

        if not 0 < training_ratio < 1:
            raise ValueError(
                "Training ratio must be between zero and one."
            )

        if not 0 < validation_ratio < 1:
            raise ValueError(
                "Validation ratio must be between zero and one."
            )

        if training_ratio + validation_ratio >= 1:
            raise ValueError(
                "Training and validation ratios must total less than one."
            )

        candles = dataset.candles
        total = len(candles)

        if total < 3:
            raise ValueError(
                "At least three candles are required."
            )

        training_end = int(total * training_ratio)
        validation_end = int(
            total * (training_ratio + validation_ratio)
        )

        training_end = max(1, training_end)
        validation_end = max(
            training_end + 1,
            validation_end,
        )

        validation_end = min(validation_end, total - 1)

        def create_partition(items):
            return HistoricalDataset(
                instrument_id=dataset.instrument_id,
                timeframe=dataset.timeframe,
                candles=tuple(items),
                start_time=items[0].open_time if items else None,
                end_time=items[-1].close_time if items else None,
            )

        return HistoricalDatasetSplit(
            training=create_partition(candles[:training_end]),
            validation=create_partition(
                candles[training_end:validation_end]
            ),
            testing=create_partition(candles[validation_end:]),
      )
      
