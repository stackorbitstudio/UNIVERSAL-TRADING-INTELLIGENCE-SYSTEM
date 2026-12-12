
from decimal import Decimal, DivisionByZero, InvalidOperation
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    TechnicalIndicator,
    require_candles,
)


class RollingReturnHarmonicMeanIndicator(TechnicalIndicator):
    name = "rolling_return_harmonic_mean"

    def calculate(
        self,
        candles: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        period = self.config.period
        require_candles(candles, period + 1)

        results: list[IndicatorValue] = []

        for index in range(period, len(candles)):
            return_factors: list[Decimal] = []
            valid = True

            for position in range(index - period + 1, index + 1):
                previous_close = candles[position - 1].close
                current_close = candles[position].close

                if previous_close <= 0 or current_close <= 0:
                    valid = False
                    break

                return_factors.append(
                    current_close / previous_close
                )

            if not valid or len(return_factors) != period:
                continue

            try:
                reciprocal_sum = sum(
                    (
                        Decimal("1") / factor
                        for factor in return_factors
                    ),
                    Decimal("0"),
                )

                if reciprocal_sum <= 0:
                    continue

                harmonic_mean = (
                    Decimal(period) / reciprocal_sum
                )

                percentage_return = (
                    harmonic_mean - Decimal("1")
                ) * Decimal("100")

            except (DivisionByZero, InvalidOperation, ArithmeticError):
                continue

            results.append(
                IndicatorValue(
                    name=self.name,
                    value=percentage_return,
                    timestamp=candles[index].timestamp,
                )
            )

        return results
                  
