
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    IndicatorConfig,
    TechnicalIndicator,
    require_candles,
)


class RollingWinRateConfig(IndicatorConfig):
    period: int = 20


class RollingWinRateIndicator(TechnicalIndicator):
    name = "ROLLING_WIN_RATE"

    def __init__(
        self,
        config: RollingWinRateConfig | None = None,
    ):
        self.config = config or RollingWinRateConfig()

        if self.config.period < 1:
            raise ValueError(
                "Rolling win rate period must be positive."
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

            winning_returns = sum(
                1 for value, _ in window if value > 0
            )

            win_rate = (
                Decimal(winning_returns)
                / Decimal(period)
            ) * Decimal("100")

            results.append(
                IndicatorValue(
                    name=self.name,
                    value=win_rate,
                    timestamp=window[-1][1],
                )
            )

        return results
      
