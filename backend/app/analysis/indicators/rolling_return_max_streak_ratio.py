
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
class RollingReturnMaxStreakRatioConfig(IndicatorConfig):
    period: int = 20

    def __post_init__(self) -> None:
        if self.period < 2:
            raise ValueError("Period must be at least 2.")


class RollingReturnMaxStreakRatioIndicator(TechnicalIndicator):
    """Compares the longest winning and losing streaks."""

    name = "rolling_return_max_streak_ratio"

    def __init__(
        self,
        config: RollingReturnMaxStreakRatioConfig | None = None,
    ) -> None:
        self.config = config or RollingReturnMaxStreakRatioConfig()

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

            current_win = 0
            current_loss = 0
            maximum_win = 0
            maximum_loss = 0

            for direction in directions:
                if direction == 1:
                    current_win += 1
                    current_loss = 0
                elif direction == -1:
                    current_loss += 1
                    current_win = 0
                else:
                    current_win = 0
                    current_loss = 0

                maximum_win = max(maximum_win, current_win)
                maximum_loss = max(maximum_loss, current_loss)

            if maximum_loss == 0:
                continue

            ratio = (
                Decimal(maximum_win) / Decimal(maximum_loss)
            )

            results.append(
                IndicatorValue(
                    name="maximum_winning_losing_streak_ratio",
                    timestamp=window[-1].timestamp,
                    value=ratio,
                )
            )

        return results
               
