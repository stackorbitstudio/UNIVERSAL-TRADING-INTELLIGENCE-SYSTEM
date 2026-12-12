
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    IndicatorConfig,
    TechnicalIndicator,
    require_candles,
)


class CandleRangeIndicator(TechnicalIndicator):
    name = "CANDLE_RANGE"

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

            results.append(
                IndicatorValue(
                    name=self.name,
                    value=candle_range,
                    timestamp=candle.timestamp,
                )
            )

        return results
      
