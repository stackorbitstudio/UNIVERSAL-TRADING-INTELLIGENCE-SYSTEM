
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    TechnicalIndicator,
    require_candles,
)


class RollingReturnTailRatioIndicator(TechnicalIndicator):
    name = "rolling_return_tail_ratio"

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

            upper_tail = self._percentile(
                returns,
                Decimal("0.90"),
            )

            lower_tail = self._percentile(
                returns,
                Decimal("0.10"),
            )

            downside_magnitude = abs(lower_tail)

            if downside_magnitude == 0:
                continue

            tail_ratio = (
                upper_tail / downside_magnitude
            )

            results.append(
                IndicatorValue(
                    name=self.name,
                    value=tail_ratio,
                    timestamp=candles[index].timestamp,
                )
            )

        return results
      
