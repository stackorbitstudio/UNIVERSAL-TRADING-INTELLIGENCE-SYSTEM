
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    IndicatorConfig,
    TechnicalIndicator,
    require_candles,
)


class CandleBodyIndicator(TechnicalIndicator):
    name = "CANDLE_BODY"

    def __init__(self, config: IndicatorConfig | None = None):
        self.config = config or IndicatorConfig()

    def calculate(
        self,
        candles: Sequence[OHLCV],
    ) -> list[IndicatorValue]:

        require_candles(candles, 1)

        results: list[IndicatorValue] = []

        for candle in candles:
            body_size = candle.close - candle.open

            results.append(
                IndicatorValue(
                    name=self.name,
                    value=body_size,
                    timestamp=candle.timestamp,
                )
            )

        return results
          
