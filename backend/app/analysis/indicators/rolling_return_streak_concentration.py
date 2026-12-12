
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
class RollingReturnStreakConcentrationConfig(IndicatorConfig):
    period: int = 20

    def __post_init__(self) -> None:
        if self.period < 2:
            raise ValueError("Period must be at least 2.")


class RollingReturnStreakConcentrationIndicator(TechnicalIndicator):
    """Measures how concentrated directional returns are in the longest streak."""

    name = "rolling_return_streak_concentration"

    def __init__(
        self,
        config: RollingReturnStreakConcentrationConfig | None = None,
    ) -> None:
        self.config = config or RollingReturnStreakConcentrationConfig()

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

            total_wins = directions.count(1)
            total_losses = directions.count(-1)

            longest_win = 0
            longest_loss = 0
            current_win = 0
            current_loss = 0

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

                longest_win = max(longest_win, current_win)
                longest_loss = max(longest_loss, current_loss)

            win_concentration = (
                Decimal(longest_win)
                / Decimal(total_wins)
                * Decimal("100")
                if total_wins
                else Decimal("0")
            )

            loss_concentration = (
                Decimal(longest_loss)
                / Decimal(total_losses)
                * Decimal("100")
                if total_losses
                else Decimal("0")
            )

            timestamp = window[-1].timestamp

            results.append(
                IndicatorValue(
                    name="winning_streak_concentration",
                    timestamp=timestamp,
                    value=win_concentration,
                )
            )

            results.append(
                IndicatorValue(
                    name="losing_streak_concentration",
                    timestamp=timestamp,
                    value=loss_concentration,
                )
            )

        return results
      
