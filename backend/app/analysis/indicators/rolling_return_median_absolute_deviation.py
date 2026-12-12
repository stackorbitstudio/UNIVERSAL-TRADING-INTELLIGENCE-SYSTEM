
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    TechnicalIndicator,
    require_candles,
)


class RollingReturnMedianAbsoluteDeviationIndicator(TechnicalIndicator):
    name = "rolling_return_median_absolute_deviation"

    @staticmethod
    def _median(values: list[Decimal]) -> Decimal:
        ordered = sorted(values)
        count = len(ordered)
        middle = count // 2

        if count % 2 == 1:
            return ordered[middle]

        return (
            ordered[middle - 1] + ordered[middle]
        ) / Decimal("2")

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

            median_return = self._median(returns)

            absolute_deviations = [
                abs(value - median_return)
                for value in returns
            ]

            mad = self._median(absolute_deviations)

            results.append(
                IndicatorValue(
                    name=self.name,
                    value=mad,
                    timestamp=candles[index].timestamp,
                )
            )

        return results
      
