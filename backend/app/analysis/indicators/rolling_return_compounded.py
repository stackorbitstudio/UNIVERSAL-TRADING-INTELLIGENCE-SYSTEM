
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    TechnicalIndicator,
    require_candles,
)


class RollingReturnCompoundedIndicator(TechnicalIndicator):
    name = "rolling_return_compounded"

    def calculate(
        self,
        candles: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        period = self.config.period
        require_candles(candles, period + 1)

        results: list[IndicatorValue] = []

        for index in range(period, len(candles)):
            compounded_factor = Decimal("1")
            valid = True

            for position in range(index - period + 1, index + 1):
                previous_close = candles[position - 1].close
                current_close = candles[position].close

                if previous_close <= 0 or current_close < 0:
                    valid = False
                    break

                return_factor = current_close / previous_close
                compounded_factor *= return_factor

            if not valid:
                continue

            compounded_return = (
                compounded_factor - Decimal("1")
            ) * Decimal("100")

            results.append(
                IndicatorValue(
                    name=self.name,
                    value=compounded_return,
                    timestamp=candles[index].timestamp,
                )
            )

        return results
      
