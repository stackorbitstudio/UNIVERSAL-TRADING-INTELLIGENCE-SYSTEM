
from decimal import Decimal
from typing import Sequence
import math

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    IndicatorConfig,
    TechnicalIndicator,
    require_candles,
)


class ChoppinessIndex(TechnicalIndicator):
    """Calculates the Choppiness Index."""

    name = "choppiness_index"

    def __init__(self, config: IndicatorConfig | None = None):
        self.config = config or IndicatorConfig(period=14)

        if self.config.period < 2:
            raise ValueError("Choppiness period must be at least 2.")

    def calculate(
        self,
        candles: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        period = self.config.period
        require_candles(candles, period + 1)

        window = candles[-(period + 1):]

        true_ranges: list[Decimal] = []

        for index in range(1, len(window)):
            current = window[index]
            previous = window[index - 1]

            true_range = max(
                current.high - current.low,
                abs(current.high - previous.close),
                abs(current.low - previous.close),
            )

            true_ranges.append(true_range)

        total_true_range = sum(
            true_ranges,
            Decimal("0"),
        )

        highest_high = max(candle.high for candle in window)
        lowest_low = min(candle.low for candle in window)

        price_range = highest_high - lowest_low

        if price_range <= 0 or total_true_range <= 0:
            chop_value = Decimal("0")
        else:
            ratio = float(total_true_range / price_range)

            chop_value = Decimal(
                str(
                    100
                    * math.log10(ratio)
                    / math.log10(period)
                )
            )

        return [
            IndicatorValue(
                name="choppiness_index",
                value=chop_value,
                timestamp=candles[-1].timestamp,
                metadata={
                    "period": period,
                    "interpretation": (
                        "Higher values generally indicate "
                        "choppy conditions; lower values "
                        "generally indicate stronger trends."
                    ),
                },
            )
      ]
          
