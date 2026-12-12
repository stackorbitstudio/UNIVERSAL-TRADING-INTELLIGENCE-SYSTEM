
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    IndicatorConfig,
    TechnicalIndicator,
    require_candles,
)


class PercentageReturnIndicator(TechnicalIndicator):
    name = "PERCENTAGE_RETURN"

    def __init__(self, config: IndicatorConfig | None = None):
        self.config = config or IndicatorConfig()

    def calculate(
        self,
        candles: Sequence[OHLCV],
    ) -> list[IndicatorValue]:

        require_candles(candles, 2)

        results: list[IndicatorValue] = []

        for index in range(1, len(candles)):
            previous_close = candles[index - 1].close
            current_close = candles[index].close

            if previous_close == 0:
                continue

            percentage_return = (
                (current_close - previous_close)
                / abs(previous_close)
            ) * Decimal("100")

            results.append(
                IndicatorValue(
                    name=self.name,
                    value=percentage_return,
                    timestamp=candles[index].timestamp,
                )
            )

        return results
      
