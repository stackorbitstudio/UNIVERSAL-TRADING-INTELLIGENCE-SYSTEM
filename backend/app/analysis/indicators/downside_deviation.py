
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    IndicatorConfig,
    TechnicalIndicator,
    require_candles,
)


class DownsideDeviationConfig(IndicatorConfig):
    period: int = 20


class DownsideDeviationIndicator(TechnicalIndicator):
    name = "DOWNSIDE_DEVIATION"

    def __init__(
        self,
        config: DownsideDeviationConfig | None = None,
    ):
        self.config = config or DownsideDeviationConfig()

        if self.config.period < 2:
            raise ValueError(
                "Downside deviation period must be at least 2."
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

            negative_returns = [
                value
                for value, _ in window
                if value < 0
            ]

            if not negative_returns:
                deviation = Decimal("0")
            else:
                squared_losses = sum(
                    (value ** 2 for value in negative_returns),
                    Decimal("0"),
                )

                deviation = (
                    squared_losses / Decimal(period)
                ).sqrt()

            results.append(
                IndicatorValue(
                    name=self.name,
                    value=deviation,
                    timestamp=window[-1][1],
                )
            )

        return results
      
