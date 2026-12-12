
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    TechnicalIndicator,
    require_candles,
)


class RollingOmegaRatioIndicator(TechnicalIndicator):
    name = "rolling_omega_ratio"

    def calculate(
        self,
        candles: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        period = self.config.period
        require_candles(candles, period + 1)

        results: list[IndicatorValue] = []

        for index in range(period, len(candles)):
            gains = Decimal("0")
            losses = Decimal("0")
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
                    gains += percentage_return
                elif percentage_return < 0:
                    losses += abs(percentage_return)

            if not valid or losses == 0:
                continue

            omega_ratio = gains / losses

            results.append(
                IndicatorValue(
                    name=self.name,
                    value=omega_ratio,
                    timestamp=candles[index].timestamp,
                )
            )

        return results
      
