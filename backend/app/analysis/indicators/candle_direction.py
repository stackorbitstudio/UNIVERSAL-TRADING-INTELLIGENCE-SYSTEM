
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    IndicatorConfig,
    TechnicalIndicator,
    require_candles,
)


class CandleDirectionIndicator(TechnicalIndicator):
    name = "CANDLE_DIRECTION"

    def __init__(self, config: IndicatorConfig | None = None):
        self.config = config or IndicatorConfig()

    def calculate(
        self,
        candles: Sequence[OHLCV],
    ) -> list[IndicatorValue]:

        require_candles(candles, 1)

        results: list[IndicatorValue] = []

        for candle in candles:
            if candle.close > candle.open:
                direction = Decimal("1")
            elif candle.close < candle.open:
                direction = Decimal("-1")
            else:
                direction = Decimal("0")

            results.append(
                IndicatorValue(
                    name=self.name,
                    value=direction,
                    timestamp=candle.timestamp,
                )
            )

        return results
      
