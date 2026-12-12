
from decimal import Decimal
from math import log
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    IndicatorConfig,
    TechnicalIndicator,
    require_candles,
)


class LogReturnIndicator(TechnicalIndicator):
    name = "LOG_RETURN"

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

            if previous_close <= 0 or current_close <= 0:
                continue

            log_return = Decimal(
                str(log(float(current_close / previous_close)))
            )

            results.append(
                IndicatorValue(
                    name=self.name,
                    value=log_return,
                    timestamp=candles[index].timestamp,
                )
            )

        return results
  
