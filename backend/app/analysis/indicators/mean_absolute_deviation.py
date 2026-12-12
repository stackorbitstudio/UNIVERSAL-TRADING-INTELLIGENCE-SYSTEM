
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    IndicatorConfig,
    TechnicalIndicator,
    require_candles,
)


class MeanAbsoluteDeviationIndicator(TechnicalIndicator):
    """Calculates rolling mean absolute deviation of closing prices."""

    name = "mean_absolute_deviation"

    def __init__(self, config: IndicatorConfig | None = None):
        self.config = config or IndicatorConfig(period=20)

        if self.config.period < 2:
            raise ValueError("MAD period must be at least 2.")

    def calculate(
        self,
        candles: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        period = self.config.period
        require_candles(candles, period)

        closes = [
            candle.close
            for candle in candles[-period:]
        ]

        mean = (
            sum(closes, Decimal("0"))
            / Decimal(period)
        )

        absolute_deviations = [
            abs(value - mean)
            for value in closes
        ]

        mad = (
            sum(absolute_deviations, Decimal("0"))
            / Decimal(period)
        )

        return [
            IndicatorValue(
                name="mean_absolute_deviation",
                value=mad,
                timestamp=candles[-1].timestamp,
                metadata={
                    "period": period,
                    "mean": str(mean),
                    "method": "mean_absolute_deviation",
                },
            )
      ]
      
