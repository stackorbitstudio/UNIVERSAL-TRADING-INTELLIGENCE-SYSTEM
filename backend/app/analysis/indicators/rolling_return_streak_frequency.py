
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
class RollingReturnStreakFrequencyConfig(IndicatorConfig):
    period: int = 20

    def __post_init__(self) -> None:
        if self.period < 2:
            raise ValueError("Period must be at least 2.")


class RollingReturnStreakFrequencyIndicator(TechnicalIndicator):
    """Calculates winning and losing streak frequency percentages."""

    name = "rolling_return_streak_frequency"

    def __init__(
        self,
        config: RollingReturnStreakFrequencyConfig | None = None,
    ) -> None:
        self.config = config or RollingReturnStreakFrequencyConfig()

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

            winning_streaks = 0
            losing_streaks = 0

            previous_direction = 0

            for direction in directions:
                if direction == 1 and previous_direction != 1:
                    winning_streaks += 1

                elif direction == -1 and previous_direction != -1:
                    losing_streaks += 1

                previous_direction = direction

            total = Decimal(period)

            winning_frequency = (
                Decimal(winning_streaks) / total * Decimal("100")
            )

            losing_frequency = (
                Decimal(losing_streaks) / total * Decimal("100")
            )

            timestamp = window[-1].timestamp

            results.append(
                IndicatorValue(
                    name="winning_streak_frequency",
                    timestamp=timestamp,
                    value=winning_frequency,
                )
            )

            results.append(
                IndicatorValue(
                    name="losing_streak_frequency",
                    timestamp=timestamp,
                    value=losing_frequency,
                )
            )

        return results
  
