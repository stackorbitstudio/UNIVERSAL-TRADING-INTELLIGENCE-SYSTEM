
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    TechnicalIndicator,
    require_candles,
)


class RollingReturnAverageGainIndicator(TechnicalIndicator):
    name = "rolling_return_average_gain"

    def calculate(
        self,
        candles: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        period = self.config.period
        require_candles(candles, period + 1)

        results: list[IndicatorValue] = []

        for index in range(period, len(candles)):
            gains: list[Decimal] = []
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

                if percentage_return > 0:
                    gains.append(percentage_return)

            if not valid:
                continue

            if not gains:
                average_gain = Decimal("0")
            else:
                average_gain = (
                    sum(gains, Decimal("0"))
                    / Decimal(len(gains))
                )

            results.append(
                IndicatorValue(
                    name=self.name,
                    value=average_gain,
                    timestamp=candles[index].timestamp,
                )
            )

        return results
              
