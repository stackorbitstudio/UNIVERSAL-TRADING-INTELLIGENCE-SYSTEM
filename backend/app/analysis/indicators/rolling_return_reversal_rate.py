
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    TechnicalIndicator,
    require_candles,
)


class RollingReturnReversalRateIndicator(TechnicalIndicator):
    name = "rolling_return_reversal_rate"

    def calculate(
        self,
        candles: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        period = self.config.period
        require_candles(candles, period + 1)

        results: list[IndicatorValue] = []

        for index in range(period, len(candles)):
            signs: list[int] = []
            valid = True

            for position in range(index - period + 1, index + 1):
                previous_close = candles[position - 1].close
                current_close = candles[position].close

                if previous_close <= 0:
                    valid = False
                    break

                change = current_close - previous_close

                if change > 0:
                    signs.append(1)
                elif change < 0:
                    signs.append(-1)

            if not valid:
                continue

            possible_reversals = max(len(signs) - 1, 0)

            reversals = sum(
                1
                for previous, current in zip(
                    signs,
                    signs[1:],
                )
                if previous != current
            )

            if possible_reversals == 0:
                rate = Decimal("0")
            else:
                rate = (
                    Decimal(reversals)
                    / Decimal(possible_reversals)
                ) * Decimal("100")

            results.append(
                IndicatorValue(
                    name=self.name,
                    value=rate,
                    timestamp=candles[index].timestamp,
                )
            )

        return results
                  
