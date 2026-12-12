
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    TechnicalIndicator,
    require_candles,
)


class RollingReturnDirectionalBiasIndicator(TechnicalIndicator):
    name = "rolling_return_directional_bias"

    def calculate(
        self,
        candles: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        period = self.config.period
        require_candles(candles, period + 1)

        results: list[IndicatorValue] = []

        for index in range(period, len(candles)):
            positive_returns = Decimal("0")
            negative_returns = Decimal("0")
            valid = True

            for position in range(index - period + 1, index + 1):
                previous_close = candles[position - 1].close
                current_close = candles[position].close

                if previous_close <= 0:
                    valid = False
                    break

                change = (
                    (current_close - previous_close)
                    / previous_close
                ) * Decimal("100")

                if change > 0:
                    positive_returns += change
                elif change < 0:
                    negative_returns += abs(change)

            if not valid:
                continue

            total_movement = positive_returns + negative_returns

            if total_movement == 0:
                bias = Decimal("0")
            else:
                bias = (
                    (positive_returns - negative_returns)
                    / total_movement
                ) * Decimal("100")

            results.append(
                IndicatorValue(
                    name=self.name,
                    value=bias,
                    timestamp=candles[index].timestamp,
                )
            )

        return results
              
