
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
class RollingReturnStreakIntensityConfig(IndicatorConfig):
    period: int = 20

    def __post_init__(self) -> None:
        if self.period < 2:
            raise ValueError("Period must be at least 2.")


class RollingReturnStreakIntensityIndicator(TechnicalIndicator):
    """Calculates average absolute percentage movement by direction."""

    name = "rolling_return_streak_intensity"

    def __init__(
        self,
        config: RollingReturnStreakIntensityConfig | None = None,
    ) -> None:
        self.config = config or RollingReturnStreakIntensityConfig()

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

            winning_moves: list[Decimal] = []
            losing_moves: list[Decimal] = []

            for index in range(1, len(window)):
                previous = window[index - 1].close
                current = window[index].close

                if previous <= Decimal("0"):
                    continue

                percentage = (
                    (current - previous) / previous
                ) * hundred

                if percentage > Decimal("0"):
                    winning_moves.append(percentage)
                elif percentage < Decimal("0"):
                    losing_moves.append(abs(percentage))

            average_win = (
                sum(winning_moves, Decimal("0"))
                / Decimal(len(winning_moves))
                if winning_moves
                else Decimal("0")
            )

            average_loss = (
                sum(losing_moves, Decimal("0"))
                / Decimal(len(losing_moves))
                if losing_moves
                else Decimal("0")
            )

            timestamp = window[-1].timestamp

            results.append(
                IndicatorValue(
                    name="average_winning_streak_intensity",
                    timestamp=timestamp,
                    value=average_win,
                )
            )

            results.append(
                IndicatorValue(
                    name="average_losing_streak_intensity",
                    timestamp=timestamp,
                    value=average_loss,
                )
            )

        return results
          
