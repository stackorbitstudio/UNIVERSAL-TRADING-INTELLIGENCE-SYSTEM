
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    IndicatorConfig,
    TechnicalIndicator,
    require_candles,
)


class RollingAverageGainLossConfig(IndicatorConfig):
    period: int = 20


class RollingAverageGainLossIndicator(TechnicalIndicator):
    name = "ROLLING_AVERAGE_GAIN_LOSS"

    def __init__(
        self,
        config: RollingAverageGainLossConfig | None = None,
    ):
        self.config = config or RollingAverageGainLossConfig()

        if self.config.period < 1:
            raise ValueError(
                "Period must be positive."
            )

    def calculate(
        self,
        candles: Sequence[OHLCV],
    ) -> list[IndicatorValue]:

        period = self.config.period
        require_candles(candles, period + 1)

        changes = []

        for index in range(1, len(candles)):
            change = (
                candles[index].close
                - candles[index - 1].close
            )
            changes.append((change, candles[index].timestamp))

        results: list[IndicatorValue] = []

        for index in range(period - 1, len(changes)):
            window = changes[index - period + 1:index + 1]

            gains = [
                value for value, _ in window if value > 0
            ]

            losses = [
                abs(value)
                for value, _ in window
                if value < 0
            ]

            average_gain = (
                sum(gains, Decimal("0")) / Decimal(period)
            )

            average_loss = (
                sum(losses, Decimal("0")) / Decimal(period)
            )

            results.append(
                IndicatorValue(
                    name=self.name,
                    value=average_gain - average_loss,
                    timestamp=window[-1][1],
                )
            )

        return results
  
