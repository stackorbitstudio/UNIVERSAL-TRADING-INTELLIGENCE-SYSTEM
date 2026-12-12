
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    IndicatorConfig,
    TechnicalIndicator,
    require_candles,
)


class WeightedCloseIndicator(TechnicalIndicator):
    name = "WEIGHTED_CLOSE"

    def __init__(self, config: IndicatorConfig | None = None):
        self.config = config or IndicatorConfig()

    def calculate(
        self,
        candles: Sequence[OHLCV],
    ) -> list[IndicatorValue]:

        require_candles(candles, 1)

        results: list[IndicatorValue] = []

        for candle in candles:
            weighted_close = (
                candle.high
                + candle.low
                + (Decimal("2") * candle.close)
            ) / Decimal("4")

            results.append(
                IndicatorValue(
                    name=self.name,
                    value=weighted_close,
                    timestamp=candle.timestamp,
                )
            )

        return results
                 
