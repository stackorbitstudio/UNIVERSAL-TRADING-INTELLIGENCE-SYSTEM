
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    IndicatorConfig,
    TechnicalIndicator,
    require_candles,
)


class CandleLowerWickIndicator(TechnicalIndicator):
    name = "CANDLE_LOWER_WICK"

    def __init__(self, config: IndicatorConfig | None = None):
        self.config = config or IndicatorConfig()

    def calculate(
        self,
        candles: Sequence[OHLCV],
    ) -> list[IndicatorValue]:

        require_candles(candles, 1)

        results: list[IndicatorValue] = []

        for candle in candles:
            body_bottom = min(candle.open, candle.close)
            lower_wick = body_bottom - candle.low

            results.append(
                IndicatorValue(
                    name=self.name,
                    value=lower_wick,
                    timestamp=candle.timestamp,
                )
            )

        return results
          
