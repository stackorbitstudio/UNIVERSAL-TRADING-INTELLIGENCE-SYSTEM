
from dataclasses import dataclass
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    TechnicalIndicator,
    require_candles,
)


@dataclass(frozen=True)
class SwingPointsConfig:
    left_bars: int = 3
    right_bars: int = 3

    def __post_init__(self) -> None:
        if self.left_bars < 1:
            raise ValueError("left_bars must be positive.")

        if self.right_bars < 1:
            raise ValueError("right_bars must be positive.")


class SwingPointsIndicator(TechnicalIndicator):
    """
    Detects confirmed swing highs and swing lows.

    A swing high must be higher than all surrounding highs
    within the configured left and right windows.

    A swing low must be lower than all surrounding lows.

    A pivot is only reported after its right-side candles
    have completed, avoiding premature confirmation.

    Outputs:
    - swing_high
    - swing_low
    - swing_type

    swing_type:
        1  = swing high
       -1  = swing low
        0  = no confirmed swing
    """

    def __init__(
        self,
        left_bars: int = 3,
        right_bars: int = 3,
    ) -> None:
        self.config = SwingPointsConfig(
            left_bars=left_bars,
            right_bars=right_bars,
        )

    @property
    def name(self) -> str:
        return (
            f"swing_points_"
            f"{self.config.left_bars}_"
            f"{self.config.right_bars}"
        )

    def calculate(
        self,
        data: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        required = (
            self.config.left_bars
            + self.config.right_bars
            + 1
        )

        require_candles(data, required)

        results: list[IndicatorValue] = []

        parameters = (
            ("left_bars", str(self.config.left_bars)),
            ("right_bars", str(self.config.right_bars)),
        )

        for index in range(len(data)):
            pivot_index = index - self.config.right_bars

            swing_high = Decimal("0")
            swing_low = Decimal("0")
            swing_type = Decimal("0")

            if pivot_index >= self.config.left_bars:
                start = pivot_index - self.config.left_bars
                end = pivot_index + self.config.right_bars + 1

                window = data[start:end]
                pivot = data[pivot_index]

                left = data[start:pivot_index]
                right = data[pivot_index + 1:end]

                is_swing_high = all(
                    pivot.high > candle.high
                    for candle in (*left, *right)
                )

                is_swing_low = all(
                    pivot.low < candle.low
                    for candle in (*left, *right)
                )

                if is_swing_high:
                    swing_high = pivot.high
                    swing_type = Decimal("1")

                if is_swing_low:
                    swing_low = pivot.low
                    swing_type = Decimal("-1")

            timestamp = data[index].timestamp

            values = (
                ("swing_high", swing_high),
                ("swing_low", swing_low),
                ("swing_type", swing_type),
            )

            for name, value in values:
                results.append(
                    IndicatorValue(
                        name=name,
                        value=value,
                        timestamp=timestamp,
                        parameters=parameters,
                    )
                )

        return results
                             
