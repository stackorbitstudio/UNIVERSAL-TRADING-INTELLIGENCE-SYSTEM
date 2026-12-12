
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    TechnicalIndicator,
    require_candles,
)


class RollingReturnAutocorrelationIndicator(TechnicalIndicator):
    name = "rolling_return_autocorrelation"

    def calculate(
        self,
        candles: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        period = self.config.period
        require_candles(candles, period + 2)

        results: list[IndicatorValue] = []

        for index in range(period + 1, len(candles)):
            returns: list[Decimal] = []
            valid = True

            for position in range(index - period, index + 1):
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

            if not valid or len(returns) != period + 1:
                continue

            previous_returns = returns[:-1]
            current_returns = returns[1:]

            previous_mean = (
                sum(previous_returns, Decimal("0"))
                / Decimal(period)
            )

            current_mean = (
                sum(current_returns, Decimal("0"))
                / Decimal(period)
            )

            covariance = sum(
                (
                    (x - previous_mean) * (y - current_mean)
                    for x, y in zip(
                        previous_returns,
                        current_returns,
                    )
                ),
                Decimal("0"),
            )

            previous_variance = sum(
                (
                    (x - previous_mean) ** 2
                    for x in previous_returns
                ),
                Decimal("0"),
            )

            current_variance = sum(
                (
                    (y - current_mean) ** 2
                    for y in current_returns
                ),
                Decimal("0"),
            )

            denominator_squared = (
                previous_variance * current_variance
            )

            if denominator_squared <= 0:
                continue

            correlation = (
                covariance / denominator_squared.sqrt()
            )

            results.append(
                IndicatorValue(
                    name=self.name,
                    value=correlation,
                    timestamp=candles[index].timestamp,
                )
            )

        return results
              
