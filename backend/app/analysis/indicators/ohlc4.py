
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    IndicatorConfig,
    TechnicalIndicator,
    require_candles,
)


class OHLC4Indicator(TechnicalIndicator):
    name = "OHLC4"

    def __init__(self, config: IndicatorConfig | None = None):
        self.config = config or IndicatorConfig()

    def calculate(
        self,
        candles: Sequence[OHLCV],
    ) -> list[IndicatorValue]:

        require_candles(candles, 1)

        results: list[IndicatorValue] = []

        for candle in candles:
            ohlc4 = (
                candle.open
                + candle.high
                + candle.low
                + candle.close
            ) / Decimal("4")

            results.append(
                IndicatorValue(
                    name=self.name,
                    value=ohlc4,
                    timestamp=candle.timestamp,
                )
            )

        return results
              
