
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    IndicatorConfig,
    TechnicalIndicator,
    require_candles,
)


class StandardDeviationIndicator(TechnicalIndicator):
    """Calculates rolling standard deviation of closing prices."""

    name = "standard_deviation"

    def __init__(self, config: IndicatorConfig | None = None):
        self.config = config or IndicatorConfig(period=20)

        if self.config.period < 2:
            raise ValueError("Standard deviation period must be at least 2.")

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

        mean = sum(closes, Decimal("0")) / Decimal(period)

        squared_deviations = [
            (value - mean) ** 2
            for value in closes
        ]

        variance = (
            sum(squared_deviations, Decimal("0"))
            / Decimal(period)
        )

        standard_deviation = variance.sqrt()

        return [
            IndicatorValue(
                name="standard_deviation",
                value=standard_deviation,
                timestamp=candles[-1].timestamp,
                metadata={
                    "period": period,
                    "mean": str(mean),
                    "variance": str(variance),
                    "method": "population",
                },
            )
      ]
      
