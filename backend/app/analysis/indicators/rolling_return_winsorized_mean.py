
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    TechnicalIndicator,
    require_candles,
)


class RollingReturnWinsorizedMeanIndicator(TechnicalIndicator):
    name = "rolling_return_winsorized_mean"

    @staticmethod
    def _percentile(
        values: list[Decimal],
        percentile: Decimal,
    ) -> Decimal:
        ordered = sorted(values)
        count = len(ordered)

        if count == 1:
            return ordered[0]

        position = Decimal(count - 1) * percentile
        lower_index = int(position)
        upper_index = min(lower_index + 1, count - 1)
        fraction = position - Decimal(lower_index)

        return (
            ordered[lower_index]
            + (
                ordered[upper_index] - ordered[lower_index]
            ) * fraction
        )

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

            lower_limit = self._percentile(
                returns,
                Decimal("0.10"),
            )

            upper_limit = self._percentile(
                returns,
                Decimal("0.90"),
            )

            winsorized_returns = [
                max(
                    lower_limit,
                    min(value, upper_limit),
                )
                for value in returns
            ]

            winsorized_mean = (
                sum(winsorized_returns, Decimal("0"))
                / Decimal(period)
            )

            results.append(
                IndicatorValue(
                    name=self.name,
                    value=winsorized_mean,
                    timestamp=candles[index].timestamp,
                )
            )

        return results
      
