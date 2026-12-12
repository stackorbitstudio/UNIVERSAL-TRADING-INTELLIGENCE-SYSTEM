
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    TechnicalIndicator,
    require_candles,
)


class RollingReturnAverageGainLossRatioIndicator(TechnicalIndicator):
    name = "rolling_return_average_gain_loss_ratio"

    def calculate(
        self,
        candles: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        period = self.config.period
        require_candles(candles, period + 1)

        results: list[IndicatorValue] = []

        for index in range(period, len(candles)):
            gains: list[Decimal] = []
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

                if percentage_return > 0:
                    gains.append(percentage_return)
                elif percentage_return < 0:
                    losses.append(abs(percentage_return))

            if not valid:
                continue

            if not gains or not losses:
                continue

            average_gain = (
                sum(gains, Decimal("0"))
                / Decimal(len(gains))
            )

            average_loss = (
                sum(losses, Decimal("0"))
                / Decimal(len(losses))
            )

            if average_loss == 0:
                continue

            ratio = average_gain / average_loss

            results.append(
                IndicatorValue(
                    name=self.name,
                    value=ratio,
                    timestamp=candles[index].timestamp,
                )
            )

        return results
          
