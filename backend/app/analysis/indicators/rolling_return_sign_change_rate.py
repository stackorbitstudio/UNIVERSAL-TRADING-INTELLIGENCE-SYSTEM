
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    TechnicalIndicator,
    require_candles,
)


class RollingReturnSignChangeRateIndicator(TechnicalIndicator):
    name = "rolling_return_sign_change_rate"

    def calculate(
        self,
        candles: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        period = self.config.period
        require_candles(candles, period + 1)

        results: list[IndicatorValue] = []

        for index in range(period, len(candles)):
            returns: list[Decimal] = []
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

                returns.append(percentage_return)

            if not valid or len(returns) != period:
                continue

            signs = [
                1 if value > 0 else -1
                for value in returns
                if value != 0
            ]

            possible_changes = max(len(signs) - 1, 0)

            sign_changes = sum(
                1
                for previous, current in zip(
                    signs,
                    signs[1:],
                )
                if previous != current
            )

            if possible_changes == 0:
                rate = Decimal("0")
            else:
                rate = (
                    Decimal(sign_changes)
                    / Decimal(possible_changes)
                ) * Decimal("100")

            results.append(
                IndicatorValue(
                    name=self.name,
                    value=rate,
                    timestamp=candles[index].timestamp,
                )
            )

        return results
              
