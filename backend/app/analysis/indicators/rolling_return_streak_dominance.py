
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
class RollingReturnStreakDominanceConfig(IndicatorConfig):
    period: int = 20

    def __post_init__(self) -> None:
        if self.period < 2:
            raise ValueError("Period must be at least 2.")


class RollingReturnStreakDominanceIndicator(TechnicalIndicator):
    """Compares total winning streak duration with losing streak duration."""

    name = "rolling_return_streak_dominance"

    def __init__(
        self,
        config: RollingReturnStreakDominanceConfig | None = None,
    ) -> None:
        self.config = config or RollingReturnStreakDominanceConfig()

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

            winning_duration = 0
            losing_duration = 0

            for index in range(1, len(window)):
                previous = window[index - 1].close
                current = window[index].close

                if previous <= Decimal("0"):
                    continue

                if current > previous:
                    winning_duration += 1
                elif current < previous:
                    losing_duration += 1

            if losing_duration == 0:
                if winning_duration == 0:
                    continue

                dominance = Decimal("0")
            else:
                dominance = (
                    Decimal(winning_duration)
                    / Decimal(losing_duration)
                )

            results.append(
                IndicatorValue(
                    name="winning_losing_streak_dominance",
                    timestamp=window[-1].timestamp,
                    value=dominance,
                )
            )

        return results
      
