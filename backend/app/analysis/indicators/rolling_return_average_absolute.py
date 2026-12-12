
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    TechnicalIndicator,
    require_candles,
)


class RollingReturnAverageAbsoluteIndicator(TechnicalIndicator):
    name = "rolling_return_average_absolute"

    def calculate(
        self,
        candles: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        period = self.config.period
        require_candles(candles, period + 1)

        results: list[IndicatorValue] = []

        for index in range(period, len(candles)):
            absolute_returns: list[Decimal] = []
            valid = True

            for position in range(index - period + 1, index + 1):
                previous_close = candles[position - 1].close
                current_close = candles[position].close

                if previous_close <= 0:
                    valid = False
                    break

                percentage_return = (
                    (current_close - previous_close)
                    / previous_close
                ) * Decimal("100")

                absolute_returns.append(abs(percentage_return))

            if not valid or len(absolute_returns) != period:
                continue

            average_absolute_return = (
                sum(absolute_returns, Decimal("0"))
                / Decimal(period)
            )

            results.append(
                IndicatorValue(
                    name=self.name,
                    value=average_absolute_return,
                    timestamp=candles[index].timestamp,
                )
            )

        return results
              
