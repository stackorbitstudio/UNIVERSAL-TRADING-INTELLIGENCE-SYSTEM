
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    TechnicalIndicator,
    require_candles,
)


class RollingReturnRangeIndicator(TechnicalIndicator):
    name = "rolling_return_range"

    def calculate(
        self,
        candles: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        period = self.config.period
        require_candles(candles, period + 1)

        results: list[IndicatorValue] = []

        for index in range(period, len(candles)):
            window_returns: list[Decimal] = []

            for position in range(index - period + 1, index + 1):
                previous_close = candles[position - 1].close
                current_close = candles[position].close

                if previous_close <= 0:
                    window_returns = []
                    break

                percentage_return = (
                    (current_close - previous_close)
                    / previous_close
                ) * Decimal("100")

                window_returns.append(percentage_return)

            if len(window_returns) != period:
                continue

            return_range = max(window_returns) - min(window_returns)

            results.append(
                IndicatorValue(
                    name=self.name,
                    value=return_range,
                    timestamp=candles[index].timestamp,
                )
            )

        return results
      
