
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    IndicatorConfig,
    TechnicalIndicator,
    require_candles,
)


class CandleRangePercentageIndicator(TechnicalIndicator):
    name = "CANDLE_RANGE_PERCENTAGE"

    def __init__(self, config: IndicatorConfig | None = None):
        self.config = config or IndicatorConfig()

    def calculate(
        self,
        candles: Sequence[OHLCV],
    ) -> list[IndicatorValue]:

        require_candles(candles, 1)

        results: list[IndicatorValue] = []

        for candle in candles:
            if candle.close == 0:
                percentage = Decimal("0")
            else:
                percentage = (
                    (candle.high - candle.low)
                    / abs(candle.close)
                ) * Decimal("100")

            results.append(
                IndicatorValue(
                    name=self.name,
                    value=percentage,
                    timestamp=candle.timestamp,
                )
            )

        return results
  
