
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    TechnicalIndicator,
    require_candles,
)


class RollingReturnPersistenceIndicator(TechnicalIndicator):
    name = "rolling_return_persistence"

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

            positive_count = sum(
                1 for value in returns if value > 0
            )

            negative_count = sum(
                1 for value in returns if value < 0
            )

            persistence = (
                Decimal(positive_count - negative_count)
                / Decimal(period)
            )

            results.append(
                IndicatorValue(
                    name=self.name,
                    value=persistence,
                    timestamp=candles[index].timestamp,
                )
            )

        return results
          
