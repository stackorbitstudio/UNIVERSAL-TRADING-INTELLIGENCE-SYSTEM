
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    TechnicalIndicator,
    require_candles,
)


class RollingReturnAverageLossIndicator(TechnicalIndicator):
    name = "rolling_return_average_loss"

    def calculate(
        self,
        candles: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        period = self.config.period
        require_candles(candles, period + 1)

        results: list[IndicatorValue] = []

        for index in range(period, len(candles)):
            losses: list[Decimal] = []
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
                    losses.append(abs(percentage_return))

            if not valid:
                continue

            if not losses:
                average_loss = Decimal("0")
            else:
                average_loss = (
                    sum(losses, Decimal("0"))
                    / Decimal(len(losses))
                )

            results.append(
                IndicatorValue(
                    name=self.name,
                    value=average_loss,
                    timestamp=candles[index].timestamp,
                )
            )

        return results
              
