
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
class RollingReturnDirectionEntropyConfig(IndicatorConfig):
    period: int = 20

    def __post_init__(self) -> None:
        if self.period < 2:
            raise ValueError("Period must be at least 2.")


class RollingReturnDirectionEntropyIndicator(TechnicalIndicator):
    """Measures entropy in bullish, bearish and unchanged returns."""

    name = "rolling_return_direction_entropy"

    def __init__(
        self,
        config: RollingReturnDirectionEntropyConfig | None = None,
    ) -> None:
        self.config = config or RollingReturnDirectionEntropyConfig()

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

            counts = {
                1: 0,
                -1: 0,
                0: 0,
            }

            for index in range(1, len(window)):
                previous = window[index - 1].close
                current = window[index].close

                if previous <= Decimal("0"):
                    direction = 0
                elif current > previous:
                    direction = 1
                elif current < previous:
                    direction = -1
                else:
                    direction = 0

                counts[direction] += 1

            total = Decimal(period)
            entropy = 0.0

            for count in counts.values():
                if count == 0:
                    continue

                probability = float(Decimal(count) / total)
                entropy -= probability * log2(probability)

            results.append(
                IndicatorValue(
                    name="rolling_return_direction_entropy",
                    timestamp=window[-1].timestamp,
                    value=Decimal(str(entropy)),
                )
            )

        return results
  
