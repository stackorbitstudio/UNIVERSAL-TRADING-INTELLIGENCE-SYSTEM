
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
class RollingReturnStreakStrengthConfig(IndicatorConfig):
    period: int = 20

    def __post_init__(self) -> None:
        if self.period < 2:
            raise ValueError("Period must be at least 2.")


class RollingReturnStreakStrengthIndicator(TechnicalIndicator):
    """Measures directional streak strength using movement and streak length."""

    name = "rolling_return_streak_strength"

    def __init__(
        self,
        config: RollingReturnStreakStrengthConfig | None = None,
    ) -> None:
        self.config = config or RollingReturnStreakStrengthConfig()

    def calculate(
        self,
        candles: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        require_candles(candles)

        period = self.config.period
        results: list[IndicatorValue] = []

        if len(candles) < period + 1:
            return results

        hundred = Decimal("100")

        for end in range(period, len(candles)):
            window = candles[end - period:end + 1]

            winning_strengths: list[Decimal] = []
            losing_strengths: list[Decimal] = []

            current_direction = 0
            streak_length = 0
            streak_movement = Decimal("0")

            def save_streak() -> None:
                if streak_length == 0:
                    return

                strength = (
                    streak_movement / Decimal(streak_length)
                )

                if current_direction == 1:
                    winning_strengths.append(strength)
                elif current_direction == -1:
                    losing_strengths.append(strength)

            for index in range(1, len(window)):
                previous = window[index - 1].close
                current = window[index].close

                direction = 0
                movement = Decimal("0")

                if previous > Decimal("0"):
                    change = current - previous

                    if change > Decimal("0"):
                        direction = 1
                    elif change < Decimal("0"):
                        direction = -1

                    movement = abs(change / previous) * hundred

                if direction != current_direction:
                    save_streak()

                    current_direction = direction
                    streak_length = 0
                    streak_movement = Decimal("0")

                if direction != 0:
                    streak_length += 1
                    streak_movement += movement

            save_streak()

            average_win_strength = (
                sum(winning_strengths, Decimal("0"))
                / Decimal(len(winning_strengths))
                if winning_strengths
                else Decimal("0")
            )

            average_loss_strength = (
                sum(losing_strengths, Decimal("0"))
                / Decimal(len(losing_strengths))
                if losing_strengths
                else Decimal("0")
            )

            timestamp = window[-1].timestamp

            results.append(
                IndicatorValue(
                    name="average_winning_streak_strength",
                    timestamp=timestamp,
                    value=average_win_strength,
                )
            )

            results.append(
                IndicatorValue(
                    name="average_losing_streak_strength",
                    timestamp=timestamp,
                    value=average_loss_strength,
                )
            )

        return results
  
