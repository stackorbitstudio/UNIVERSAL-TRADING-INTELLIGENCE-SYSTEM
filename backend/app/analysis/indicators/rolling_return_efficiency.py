
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    TechnicalIndicator,
    require_candles,
)


class RollingReturnEfficiencyIndicator(TechnicalIndicator):
    name = "rolling_return_efficiency"

    def calculate(
        self,
        candles: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        period = self.config.period
        require_candles(candles, period + 1)

        results: list[IndicatorValue] = []

        for index in range(period, len(candles)):
            returns: list[Decimal] = []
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

                returns.append(percentage_return)

            if not valid or len(returns) != period:
                continue

            total_return = sum(returns, Decimal("0"))

            total_absolute_movement = sum(
                (abs(value) for value in returns),
                Decimal("0"),
            )

            if total_absolute_movement == 0:
                continue

            efficiency = (
                total_return / total_absolute_movement
            )

            results.append(
                IndicatorValue(
                    name=self.name,
                    value=efficiency,
                    timestamp=candles[index].timestamp,
                )
            )

        return results
          
