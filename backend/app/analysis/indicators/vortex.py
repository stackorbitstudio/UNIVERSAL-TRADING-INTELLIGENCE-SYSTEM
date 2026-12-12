
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    IndicatorConfig,
    TechnicalIndicator,
    require_candles,
)


class VortexIndicator(TechnicalIndicator):
    """Calculates the positive and negative Vortex indicators."""

    name = "vortex"

    def __init__(self, config: IndicatorConfig | None = None):
        self.config = config or IndicatorConfig(period=14)

        if self.config.period < 2:
            raise ValueError("Vortex period must be at least 2.")

    def calculate(
        self,
        candles: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        period = self.config.period
        require_candles(candles, period + 1)

        positive_moves: list[Decimal] = []
        negative_moves: list[Decimal] = []
        true_ranges: list[Decimal] = []

        for index in range(1, len(candles)):
            current = candles[index]
            previous = candles[index - 1]

            positive_moves.append(
                abs(current.high - previous.low)
            )

            negative_moves.append(
                abs(current.low - previous.high)
            )

            true_range = max(
                current.high - current.low,
                abs(current.high - previous.close),
                abs(current.low - previous.close),
            )

            true_ranges.append(true_range)

        positive_sum = sum(
            positive_moves[-period:],
            Decimal("0"),
        )

        negative_sum = sum(
            negative_moves[-period:],
            Decimal("0"),
        )

        true_range_sum = sum(
            true_ranges[-period:],
            Decimal("0"),
        )

        if true_range_sum == 0:
            vi_plus = Decimal("0")
            vi_minus = Decimal("0")
        else:
            vi_plus = positive_sum / true_range_sum
            vi_minus = negative_sum / true_range_sum

        timestamp = candles[-1].timestamp

        return [
            IndicatorValue(
                name="vortex_plus",
                value=vi_plus,
                timestamp=timestamp,
                metadata={"period": period},
            ),
            IndicatorValue(
                name="vortex_minus",
                value=vi_minus,
                timestamp=timestamp,
                metadata={"period": period},
            ),
      ]
      
