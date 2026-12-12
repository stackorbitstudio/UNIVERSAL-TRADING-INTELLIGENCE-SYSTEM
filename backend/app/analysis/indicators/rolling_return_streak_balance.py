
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
class RollingReturnStreakBalanceConfig(IndicatorConfig):
    period: int = 20

    def __post_init__(self) -> None:
        if self.period < 2:
            raise ValueError("Period must be at least 2.")


class RollingReturnStreakBalanceIndicator(TechnicalIndicator):
    """Measures the balance between positive and negative returns."""

    name = "rolling_return_streak_balance"

    def __init__(
        self,
        config: RollingReturnStreakBalanceConfig | None = None,
    ) -> None:
        self.config = config or RollingReturnStreakBalanceConfig()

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

            winning = 0
            losing = 0
            unchanged = 0

            for index in range(1, len(window)):
                previous = window[index - 1].close
                current = window[index].close

                if previous <= Decimal("0"):
                    unchanged += 1
                elif current > previous:
                    winning += 1
                elif current < previous:
                    losing += 1
                else:
                    unchanged += 1

            total = Decimal(period)

            balance = (
                Decimal(winning - losing)
                / total
                * Decimal("100")
            )

            results.append(
                IndicatorValue(
                    name="winning_losing_streak_balance",
                    timestamp=window[-1].timestamp,
                    value=balance,
                )
            )

        return results
      
