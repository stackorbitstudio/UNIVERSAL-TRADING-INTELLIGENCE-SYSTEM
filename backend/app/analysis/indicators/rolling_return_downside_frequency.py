
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    TechnicalIndicator,
    require_candles,
)


class RollingReturnDownsideFrequencyIndicator(TechnicalIndicator):
    name = "rolling_return_downside_frequency"

    def calculate(
        self,
        candles: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        period = self.config.period
        require_candles(candles, period + 1)

        results: list[IndicatorValue] = []

        for index in range(period, len(candles)):
            negative_count = 0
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

                if percentage_return < 0:
                    negative_count += 1

            if not valid:
                continue

            downside_frequency = (
                Decimal(negative_count)
                / Decimal(period)
            ) * Decimal("100")

            results.append(
                IndicatorValue(
                    name=self.name,
                    value=downside_frequency,
                    timestamp=candles[index].timestamp,
                )
            )

        return results
              
