
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    IndicatorConfig,
    TechnicalIndicator,
    require_candles,
)


class RollingReturnStdConfig(IndicatorConfig):
    period: int = 20


class RollingReturnStdIndicator(TechnicalIndicator):
    name = "ROLLING_RETURN_STD"

    def __init__(
        self,
        config: RollingReturnStdConfig | None = None,
    ):
        self.config = config or RollingReturnStdConfig()

        if self.config.period < 2:
            raise ValueError(
                "Rolling return standard deviation period "
                "must be at least 2."
            )

    def calculate(
        self,
        candles: Sequence[OHLCV],
    ) -> list[IndicatorValue]:

        period = self.config.period
        require_candles(candles, period + 1)

        returns: list[tuple[Decimal, object]] = []

        for index in range(1, len(candles)):
            previous_close = candles[index - 1].close
            current_close = candles[index].close

            if previous_close == 0:
                continue

            percentage_return = (
                (current_close - previous_close)
                / abs(previous_close)
            ) * Decimal("100")

            returns.append(
                (percentage_return, candles[index].timestamp)
            )

        results: list[IndicatorValue] = []

        for index in range(period - 1, len(returns)):
            window = returns[index - period + 1:index + 1]

            values = [item[0] for item in window]

            mean = sum(values, Decimal("0")) / Decimal(period)

            variance = sum(
                (value - mean) ** 2 for value in values
            ) / Decimal(period)

            standard_deviation = variance.sqrt()

            results.append(
                IndicatorValue(
                    name=self.name,
                    value=standard_deviation,
                    timestamp=window[-1][1],
                )
            )

        return results
      
