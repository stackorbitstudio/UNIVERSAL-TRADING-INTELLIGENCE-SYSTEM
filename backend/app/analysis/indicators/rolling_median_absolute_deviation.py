
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    IndicatorConfig,
    TechnicalIndicator,
    require_candles,
)


class RollingMedianAbsoluteDeviationConfig(IndicatorConfig):
    period: int = 20


class RollingMedianAbsoluteDeviationIndicator(TechnicalIndicator):
    name = "ROLLING_MEDIAN_ABSOLUTE_DEVIATION"

    def __init__(
        self,
        config: RollingMedianAbsoluteDeviationConfig | None = None,
    ):
        self.config = (
            config or RollingMedianAbsoluteDeviationConfig()
        )

        if self.config.period < 2:
            raise ValueError(
                "Rolling MAD period must be at least 2."
            )

    def calculate(
        self,
        candles: Sequence[OHLCV],
    ) -> list[IndicatorValue]:

        period = self.config.period
        require_candles(candles, period)

        results: list[IndicatorValue] = []

        for index in range(period - 1, len(candles)):
            window = candles[index - period + 1:index + 1]

            prices = sorted(
                candle.close for candle in window
            )

            middle = period // 2

            if period % 2 == 1:
                median = prices[middle]
            else:
                median = (
                    prices[middle - 1] + prices[middle]
                ) / Decimal("2")

            deviations = sorted(
                abs(price - median) for price in prices
            )

            if period % 2 == 1:
                mad = deviations[middle]
            else:
                mad = (
                    deviations[middle - 1]
                    + deviations[middle]
                ) / Decimal("2")

            results.append(
                IndicatorValue(
                    name=self.name,
                    value=mad,
                    timestamp=window[-1].timestamp,
                )
            )

        return results
      
