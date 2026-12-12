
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
class RollingReturnStreaksConfig(IndicatorConfig):
    period: int = 20

    def __post_init__(self) -> None:
        if self.period < 2:
            raise ValueError("Period must be at least 2.")


class RollingReturnStreaksIndicator(TechnicalIndicator):
    """Calculates winning and losing return streak statistics."""

    name = "rolling_return_streaks"

    def __init__(
        self,
        config: RollingReturnStreaksConfig | None = None,
    ) -> None:
        self.config = config or RollingReturnStreaksConfig()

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

            returns: list[int] = []

            for index in range(1, len(window)):
                previous_close = window[index - 1].close
                current_close = window[index].close

                if previous_close <= Decimal("0"):
                    returns.append(0)
                    continue

                if current_close > previous_close:
                    returns.append(1)
                elif current_close < previous_close:
                    returns.append(-1)
                else:
                    returns.append(0)

            current_win = 0
            current_loss = 0
            maximum_win = 0
            maximum_loss = 0

            for direction in returns:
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

            values = {
                "current_win_streak": Decimal(current_win),
                "current_loss_streak": Decimal(current_loss),
                "maximum_win_streak": Decimal(maximum_win),
                "maximum_loss_streak": Decimal(maximum_loss),
            }

            for metric_name, value in values.items():
                results.append(
                    IndicatorValue(
                        name=metric_name,
                        timestamp=window[-1].timestamp,
                        value=value,
                    )
                )

        return results
      
