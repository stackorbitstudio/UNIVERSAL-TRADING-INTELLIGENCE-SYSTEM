
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    IndicatorConfig,
    TechnicalIndicator,
    require_candles,
)


class RollingProfitFactorConfig(IndicatorConfig):
    period: int = 20


class RollingProfitFactorIndicator(TechnicalIndicator):
    name = "ROLLING_PROFIT_FACTOR"

    def __init__(
        self,
        config: RollingProfitFactorConfig | None = None,
    ):
        self.config = config or RollingProfitFactorConfig()

        if self.config.period < 1:
            raise ValueError(
                "Profit factor period must be positive."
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

            change = current_close - previous_close

            returns.append(
                (change, candles[index].timestamp)
            )

        results: list[IndicatorValue] = []

        for index in range(period - 1, len(returns)):
            window = returns[index - period + 1:index + 1]

            gross_profit = sum(
                (value for value, _ in window if value > 0),
                Decimal("0"),
            )

            gross_loss = sum(
                (abs(value) for value, _ in window if value < 0),
                Decimal("0"),
            )

            if gross_loss == 0:
                if gross_profit == 0:
                    profit_factor = Decimal("0")
                else:
                    # Infinity ko finite Decimal se represent nahi karte.
                    continue
            else:
                profit_factor = gross_profit / gross_loss

            results.append(
                IndicatorValue(
                    name=self.name,
                    value=profit_factor,
                    timestamp=window[-1][1],
                )
            )

        return results
          
