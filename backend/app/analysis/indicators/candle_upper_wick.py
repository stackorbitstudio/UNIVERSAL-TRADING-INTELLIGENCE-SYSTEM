
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    IndicatorConfig,
    TechnicalIndicator,
    require_candles,
)


class CandleUpperWickIndicator(TechnicalIndicator):
    name = "CANDLE_UPPER_WICK"

    def __init__(self, config: IndicatorConfig | None = None):
        self.config = config or IndicatorConfig()

    def calculate(
        self,
        candles: Sequence[OHLCV],
    ) -> list[IndicatorValue]:

        require_candles(candles, 1)

        results: list[IndicatorValue] = []

        for candle in candles:
            body_top = max(candle.open, candle.close)
            upper_wick = candle.high - body_top

            results.append(
                IndicatorValue(
                    name=self.name,
                    value=upper_wick,
                    timestamp=candle.timestamp,
                )
            )

        return results
      
