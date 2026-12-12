
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    IndicatorConfig,
    TechnicalIndicator,
    require_candles,
)


class CloseLocationValueIndicator(TechnicalIndicator):
    name = "CLOSE_LOCATION_VALUE"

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
                clv = Decimal("0")
            else:
                clv = (
                    (candle.close - candle.low)
                    - (candle.high - candle.close)
                ) / candle_range

            results.append(
                IndicatorValue(
                    name=self.name,
                    value=clv,
                    timestamp=candle.timestamp,
                )
            )

        return results
              
