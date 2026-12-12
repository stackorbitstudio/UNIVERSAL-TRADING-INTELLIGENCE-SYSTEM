
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    IndicatorConfig,
    TechnicalIndicator,
    require_candles,
)


class CandleBodyPercentageIndicator(TechnicalIndicator):
    name = "CANDLE_BODY_PERCENTAGE"

    def __init__(self, config: IndicatorConfig | None = None):
        self.config = config or IndicatorConfig()

    def calculate(
        self,
        candles: Sequence[OHLCV],
    ) -> list[IndicatorValue]:

        require_candles(candles, 1)

        results: list[IndicatorValue] = []

        for candle in candles:
            candle_range = candle.high - candle.low

            if candle_range == 0:
                percentage = Decimal("0")
            else:
                body = abs(candle.close - candle.open)
                percentage = (
                    body / candle_range
                ) * Decimal("100")

            results.append(
                IndicatorValue(
                    name=self.name,
                    value=percentage,
                    timestamp=candle.timestamp,
                )
            )

        return results
      
