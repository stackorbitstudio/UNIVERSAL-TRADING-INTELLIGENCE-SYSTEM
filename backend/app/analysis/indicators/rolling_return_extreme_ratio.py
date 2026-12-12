
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    TechnicalIndicator,
    require_candles,
)


class RollingReturnExtremeRatioIndicator(TechnicalIndicator):
    name = "rolling_return_extreme_ratio"

    def calculate(
        self,
        candles: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        period = self.config.period
        require_candles(candles, period + 1)

        results: list[IndicatorValue] = []

        for index in range(period, len(candles)):
            positive_returns: list[Decimal] = []
            negative_returns: list[Decimal] = []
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
                    positive_returns.append(percentage_return)
                elif percentage_return < 0:
                    negative_returns.append(abs(percentage_return))

            if not valid:
                continue

            largest_gain = max(
                positive_returns,
                default=Decimal("0"),
            )

            largest_loss = max(
                negative_returns,
                default=Decimal("0"),
            )

            if largest_loss == 0:
                ratio = (
                    Decimal("0")
                    if largest_gain == 0
                    else None
                )
            else:
                ratio = largest_gain / largest_loss

            if ratio is None:
                continue

            results.append(
                IndicatorValue(
                    name=self.name,
                    value=ratio,
                    timestamp=candles[index].timestamp,
                )
            )

        return results
          
