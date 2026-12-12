
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    IndicatorConfig,
    TechnicalIndicator,
    require_candles,
)


class TruePriceGapIndicator(TechnicalIndicator):
    name = "TRUE_PRICE_GAP"

    def __init__(self, config: IndicatorConfig | None = None):
        self.config = config or IndicatorConfig()

    def calculate(
        self,
        candles: Sequence[OHLCV],
    ) -> list[IndicatorValue]:

        require_candles(candles, 2)

        results: list[IndicatorValue] = []

        for index in range(1, len(candles)):
            previous = candles[index - 1]
            current = candles[index]

            if current.low > previous.high:
                gap = current.low - previous.high

            elif current.high < previous.low:
                gap = current.high - previous.low

            else:
                gap = Decimal("0")

            results.append(
                IndicatorValue(
                    name=self.name,
                    value=gap,
                    timestamp=current.timestamp,
                )
            )

        return results
      
