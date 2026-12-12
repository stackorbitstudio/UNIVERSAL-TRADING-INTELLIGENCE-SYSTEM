
from dataclasses import dataclass
from decimal import Decimal
from math import log2
from typing import Sequence

from app.analysis.indicators.base import (
    IndicatorConfig,
    TechnicalIndicator,
    require_candles,
)
from app.analysis.models import OHLCV, IndicatorValue


@dataclass(frozen=True)
class RollingReturnDirectionEntropyChangeConfig(IndicatorConfig):
    period: int = 20

    def __post_init__(self) -> None:
        if self.period < 2:
            raise ValueError("Period must be at least 2.")


class RollingReturnDirectionEntropyChangeIndicator(TechnicalIndicator):
    """Measures the change in rolling return direction entropy."""

    name = "rolling_return_direction_entropy_change"

    def __init__(
        self,
        config: RollingReturnDirectionEntropyChangeConfig | None = None,
    ) -> None:
        self.config = config or RollingReturnDirectionEntropyChangeConfig()

    @staticmethod
    def _entropy(directions: list[int]) -> Decimal:
        total = len(directions)

        if total == 0:
            return Decimal("0")

        counts = {
            1: 0,
            -1: 0,
            0: 0,
        }

        for direction in directions:
            counts[direction] += 1

        entropy = 0.0

        for count in counts.values():
            if count == 0:
                continue

            probability = count / total
            entropy -= probability * log2(probability)

        return Decimal(str(entropy))

    def calculate(
        self,
        candles: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        require_candles(candles)

        period = self.config.period
        results: list[IndicatorValue] = []

        if len(candles) < period + 2:
            return results

        directions: list[int] = []

        for index in range(1, len(candles)):
            previous = candles[index - 1].close
            current = candles[index].close

            if previous <= Decimal("0"):
                direction = 0
            elif current > previous:
                direction = 1
            elif current < previous:
                direction = -1
            else:
                direction = 0

            directions.append(direction)

        for end in range(period, len(directions)):
            current_window = directions[end - period + 1:end + 1]
            previous_window = directions[end - period:end]

            current_entropy = self._entropy(current_window)
            previous_entropy = self._entropy(previous_window)

            change = current_entropy - previous_entropy

            results.append(
                IndicatorValue(
                    name="rolling_return_direction_entropy_change",
                    timestamp=candles[end + 1].timestamp,
                    value=change,
                )
            )

        return results
      
