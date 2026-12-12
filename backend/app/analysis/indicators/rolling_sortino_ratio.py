
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    TechnicalIndicator,
    require_candles,
)


class RollingSortinoRatioIndicator(TechnicalIndicator):
    name = "rolling_sortino_ratio"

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

            average_return = (
                sum(returns, Decimal("0"))
                / Decimal(period)
            )

            downside_squared = sum(
                (
                    min(value, Decimal("0")) ** 2
                    for value in returns
                ),
                Decimal("0"),
            )

            downside_deviation = (
                downside_squared / Decimal(period)
            ).sqrt()

            if downside_deviation == 0:
                continue

            sortino_ratio = (
                average_return / downside_deviation
            )

            results.append(
                IndicatorValue(
                    name=self.name,
                    value=sortino_ratio,
                    timestamp=candles[index].timestamp,
                )
            )

        return results
              
