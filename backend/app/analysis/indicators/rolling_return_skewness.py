
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    TechnicalIndicator,
    require_candles,
)


class RollingReturnSkewnessIndicator(TechnicalIndicator):
    name = "rolling_return_skewness"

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

            mean = sum(returns, Decimal("0")) / Decimal(period)

            deviations = [value - mean for value in returns]

            second_moment = (
                sum(
                    (value ** 2 for value in deviations),
                    Decimal("0"),
                )
                / Decimal(period)
            )

            if second_moment == 0:
                continue

            third_moment = (
                sum(
                    (value ** 3 for value in deviations),
                    Decimal("0"),
                )
                / Decimal(period)
            )

            skewness = third_moment / (
                second_moment ** Decimal("1.5")
            )

            results.append(
                IndicatorValue(
                    name=self.name,
                    value=skewness,
                    timestamp=candles[index].timestamp,
                )
            )

        return results
      
