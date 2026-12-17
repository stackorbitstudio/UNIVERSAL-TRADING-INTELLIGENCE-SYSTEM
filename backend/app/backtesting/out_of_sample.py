
"""Out-of-sample data splitting for UTIS backtesting.

Splits historical market data chronologically into development
and out-of-sample evaluation sections.

The out-of-sample section is kept separate from the development
section to reduce data leakage and help evaluate strategy
performance on unseen historical observations.

This module does not train strategies or execute live trades.
Out-of-sample results do not guarantee future performance.
"""

from dataclasses import dataclass
from decimal import Decimal
from typing import Literal

from app.analysis.models import AnalysisInput


ZERO = Decimal("0")
ONE = Decimal("1")


@dataclass(frozen=True)
class OutOfSampleSplit:
    """Chronological development and out-of-sample datasets."""

    development_data: AnalysisInput
    test_data: AnalysisInput

    development_start_index: int
    development_end_index: int
    test_start_index: int
    test_end_index: int

    gap_candles: int
    development_ratio: Decimal
    test_ratio: Decimal

    def __post_init__(self) -> None:
        if not self.development_data.candles:
            raise ValueError("Development dataset cannot be empty.")

        if not self.test_data.candles:
            raise ValueError("Out-of-sample dataset cannot be empty.")

        if self.development_end_index < self.development_start_index:
            raise ValueError("Development index range is invalid.")

        if self.test_end_index < self.test_start_index:
            raise ValueError("Test index range is invalid.")

        if self.test_start_index <= self.development_end_index:
            raise ValueError(
                "Out-of-sample data must occur after development data."
            )

        if self.gap_candles < 0:
            raise ValueError("Gap candles cannot be negative.")

        if self.development_ratio <= ZERO or self.test_ratio <= ZERO:
            raise ValueError("Dataset ratios must be positive.")

        if self.development_ratio + self.test_ratio != ONE:
            raise ValueError("Development and test ratios must total 1.")

        if (
            self.development_data.symbol != self.test_data.symbol
            or self.development_data.market != self.test_data.market
            or self.development_data.timeframe != self.test_data.timeframe
        ):
            raise ValueError(
                "Development and test datasets must describe "
                "the same instrument and timeframe."
            )


def _validate_split_inputs(
    data: AnalysisInput,
    development_ratio: Decimal,
    minimum_development_candles: int,
    minimum_test_candles: int,
    gap_candles: int,
) -> None:
    """Validate arguments before creating a chronological split."""

    if not isinstance(data, AnalysisInput):
        raise TypeError("Data must be an AnalysisInput instance.")

    if not isinstance(development_ratio, Decimal):
        raise TypeError("Development ratio must be a Decimal.")

    if not development_ratio.is_finite():
        raise ValueError("Development ratio must be finite.")

    if not ZERO < development_ratio < ONE:
        raise ValueError(
            "Development ratio must be greater than 0 and less than 1."
        )

    if minimum_development_candles < 1:
        raise ValueError(
            "Minimum development candles must be at least 1."
        )

    if minimum_test_candles < 1:
        raise ValueError(
            "Minimum test candles must be at least 1."
        )

    if gap_candles < 0:
        raise ValueError("Gap candles cannot be negative.")

    if not data.candles:
        raise ValueError("Historical dataset cannot be empty.")

    timestamps = [
        candle.timestamp
        for candle in data.candles
    ]

    if timestamps != sorted(timestamps):
        raise ValueError(
            "Historical candles must be chronologically ordered."
        )

    if len(timestamps) != len(set(timestamps)):
        raise ValueError(
            "Historical dataset contains duplicate timestamps."
        )


def split_out_of_sample(
    data: AnalysisInput,
    *,
    development_ratio: Decimal = Decimal("0.70"),
    minimum_development_candles: int = 100,
    minimum_test_candles: int = 30,
    gap_candles: int = 0,
) -> OutOfSampleSplit:
    """Split historical data into development and unseen test sections.

    Args:
        data:
            Complete chronological historical market data.

        development_ratio:
            Fraction assigned to the development section.
            For example, Decimal("0.70") assigns approximately
            70 percent to development and the remainder to testing.

        minimum_development_candles:
            Minimum number of candles required in development data.

        minimum_test_candles:
            Minimum number of candles required in test data.

        gap_candles:
            Number of candles excluded between development and test.
            This can reduce leakage from overlapping indicator or
            trade-holding windows.

    Returns:
        An OutOfSampleSplit containing separate AnalysisInput objects.

    Notes:
        The split is chronological, never randomly shuffled.
        The gap candles are excluded from both returned datasets.
        This function does not automatically select strategy parameters.
    """

    _validate_split_inputs(
        data,
        development_ratio,
        minimum_development_candles,
        minimum_test_candles,
        gap_candles,
    )

    total_candles = len(data.candles)

    development_end = int(
        Decimal(total_candles) * development_ratio
    ) - 1

    test_start = development_end + gap_candles + 1

    development_candles = data.candles[: development_end + 1]
    test_candles = data.candles[test_start:]

    if len(development_candles) < minimum_development_candles:
        raise ValueError(
            "Development section contains fewer candles than "
            "the configured minimum."
        )

    if len(test_candles) < minimum_test_candles:
        raise ValueError(
            "Out-of-sample section contains fewer candles than "
            "the configured minimum."
        )

    development_data = AnalysisInput(
        instrument_id=data.instrument_id,
        symbol=data.symbol,
        market=data.market,
        timeframe=data.timeframe,
        candles=tuple(development_candles),
    )

    test_data = AnalysisInput(
        instrument_id=data.instrument_id,
        symbol=data.symbol,
        market=data.market,
        timeframe=data.timeframe,
        candles=tuple(test_candles),
    )

    actual_development_ratio = (
        Decimal(len(development_candles))
        / Decimal(total_candles)
    )

    actual_test_ratio = (
        Decimal(len(test_candles))
        / Decimal(total_candles)
    )

    return OutOfSampleSplit(
        development_data=development_data,
        test_data=test_data,
        development_start_index=0,
        development_end_index=development_end,
        test_start_index=test_start,
        test_end_index=total_candles - 1,
        gap_candles=gap_candles,
        development_ratio=actual_development_ratio,
        test_ratio=actual_test_ratio,
    )


def validate_out_of_sample_order(
    split: OutOfSampleSplit,
) -> None:
    """Ensure the test section does not overlap development history."""

    if not isinstance(split, OutOfSampleSplit):
        raise TypeError("Split must be an OutOfSampleSplit instance.")

    development_last = split.development_data.candles[-1].timestamp
    test_first = split.test_data.candles[0].timestamp

    if test_first <= development_last:
        raise ValueError(
            "Out-of-sample data overlaps or precedes development data."
        )

    if split.test_start_index <= split.development_end_index:
        raise ValueError(
            "Out-of-sample index range overlaps development range."
        )


def get_split_summary(
    split: OutOfSampleSplit,
) -> dict[str, object]:
    """Return a compact summary of the chronological split."""

    validate_out_of_sample_order(split)

    return {
        "symbol": split.development_data.symbol,
        "market": split.development_data.market,
        "timeframe": split.development_data.timeframe,
        "development_candles": len(
            split.development_data.candles
        ),
        "test_candles": len(split.test_data.candles),
        "gap_candles": split.gap_candles,
        "development_start": (
            split.development_data.candles[0].timestamp
        ),
        "development_end": (
            split.development_data.candles[-1].timestamp
        ),
        "test_start": split.test_data.candles[0].timestamp,
        "test_end": split.test_data.candles[-1].timestamp,
        "development_ratio": split.development_ratio,
        "test_ratio": split.test_ratio,
}
      
