
from dataclasses import dataclass
from decimal import Decimal
from typing import Sequence

from app.analysis.indicators.base import (
    IndicatorConfig,
    TechnicalIndicator,
    require_candles,
)
from app.analysis.models import OHLCV, IndicatorValue


@dataclass(frozen=True)
class RollingReturnAverageStreakLengthConfig(IndicatorConfig):
    period: int = 20

    def __post_init__(self) -> None:
        if self.period < 2:
            raise ValueError("Period must be at least 2.")


class RollingReturnAverageStreakLengthIndicator(TechnicalIndicator):
    """Calculates average winning and losing streak lengths."""

    name = "rolling_return_average_streak_length"

    def __init__(
        self,
        config: RollingReturnAverageStreakLengthConfig | None = None,
    ) -> None:
        self.config = config or RollingReturnAverageStreakLengthConfig()

    def calculate(
        self,
        candles: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        require_candles(candles)

        period = self.config.period
        results: list[IndicatorValue] = []

        if len(candles) < period + 1:
            return results

        for end in range(period, len(candles)):
            window = candles[end - period:end + 1]

            directions: list[int] = []

            for index in range(1, len(window)):
                previous = window[index - 1].close
                current = window[index].close

                if previous <= Decimal("0"):
                    directions.append(0)
                elif current > previous:
                    directions.append(1)
                elif current < previous:
                    directions.append(-1)
                else:
                    directions.append(0)

            winning_runs: list[int] = []
            losing_runs: list[int] = []

            current_direction = 0
            current_length = 0

            for direction in directions:
                if direction == current_direction and direction != 0:
                    current_length += 1
                else:
                    if current_direction == 1:
                        winning_runs.append(current_length)
                    elif current_direction == -1:
                        losing_runs.append(current_length)

                    current_direction = direction
                    current_length = 1 if direction != 0 else 0

            if current_direction == 1:
                winning_runs.append(current_length)
            elif current_direction == -1:
                losing_runs.append(current_length)

            average_winning = (
                Decimal(sum(winning_runs)) / Decimal(len(winning_runs))
                if winning_runs
                else Decimal("0")
            )

            average_losing = (
                Decimal(sum(losing_runs)) / Decimal(len(losing_runs))
                if losing_runs
                else Decimal("0")
            )

            timestamp = window[-1].timestamp

            results.append(
                IndicatorValue(
                    name="average_winning_streak_length",
                    timestamp=timestamp,
                    value=average_winning,
                )
            )

            results.append(
                IndicatorValue(
                    name="average_losing_streak_length",
                    timestamp=timestamp,
                    value=average_losing,
                )
            )

        return results
          
