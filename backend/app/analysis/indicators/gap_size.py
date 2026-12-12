
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    IndicatorConfig,
    TechnicalIndicator,
    require_candles,
)


class GapSizeIndicator(TechnicalIndicator):
    name = "GAP_SIZE"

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
            current_open = candles[index].open

            gap_size = abs(current_open - previous_close)

            results.append(
                IndicatorValue(
                    name=self.name,
                    value=gap_size,
                    timestamp=candles[index].timestamp,
                )
            )

        return results
      
