
from decimal import Decimal, InvalidOperation
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    TechnicalIndicator,
    require_candles,
)


class RollingReturnGeometricMeanIndicator(TechnicalIndicator):
    name = "rolling_return_geometric_mean"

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

                compounded_factor *= current_close / previous_close

            if not valid:
                continue

            try:
                if compounded_factor == 0:
                    geometric_mean = Decimal("-100")
                else:
                    average_factor = (
                        compounded_factor
                        ** (Decimal("1") / Decimal(period))
                    )

                    geometric_mean = (
                        average_factor - Decimal("1")
                    ) * Decimal("100")

            except (InvalidOperation, ArithmeticError):
                continue

            results.append(
                IndicatorValue(
                    name=self.name,
                    value=geometric_mean,
                    timestamp=candles[index].timestamp,
                )
            )

        return results
              
