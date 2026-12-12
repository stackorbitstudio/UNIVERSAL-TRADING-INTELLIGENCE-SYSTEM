
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    IndicatorConfig,
    TechnicalIndicator,
    require_candles,
)


class MedianPriceIndicator(TechnicalIndicator):
    name = "MEDIAN_PRICE"

    def __init__(self, config: IndicatorConfig | None = None):
        self.config = config or IndicatorConfig()

    def calculate(
        self,
        candles: Sequence[OHLCV],
    ) -> list[IndicatorValue]:

        require_candles(candles, 1)

        results: list[IndicatorValue] = []

        for candle in candles:
            median_price = (
                candle.high + candle.low
            ) / Decimal("2")

            results.append(
                IndicatorValue(
                    name=self.name,
                    value=median_price,
                    timestamp=candle.timestamp,
                )
            )

        return results
      
