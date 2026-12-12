
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    IndicatorConfig,
    TechnicalIndicator,
    require_candles,
)


class RollingMedianConfig(IndicatorConfig):
    period: int = 20


class RollingMedianIndicator(TechnicalIndicator):
    name = "ROLLING_MEDIAN"

    def __init__(
        self,
        config: RollingMedianConfig | None = None,
    ):
        self.config = config or RollingMedianConfig()

        if self.config.period < 1:
            raise ValueError("Rolling median period must be positive.")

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

            results.append(
                IndicatorValue(
                    name=self.name,
                    value=median,
                    timestamp=window[-1].timestamp,
                )
            )

        return results
  
