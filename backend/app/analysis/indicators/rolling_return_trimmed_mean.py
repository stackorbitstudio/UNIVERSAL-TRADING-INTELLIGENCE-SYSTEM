
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    TechnicalIndicator,
    require_candles,
)


class RollingReturnTrimmedMeanIndicator(TechnicalIndicator):
    name = "rolling_return_trimmed_mean"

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

            ordered_returns = sorted(returns)

            trim_count = period // 10

            if trim_count > 0:
                trimmed_returns = ordered_returns[
                    trim_count:-trim_count
                ]
            else:
                trimmed_returns = ordered_returns

            if not trimmed_returns:
                continue

            trimmed_mean = (
                sum(trimmed_returns, Decimal("0"))
                / Decimal(len(trimmed_returns))
            )

            results.append(
                IndicatorValue(
                    name=self.name,
                    value=trimmed_mean,
                    timestamp=candles[index].timestamp,
                )
            )

        return results
      
