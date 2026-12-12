
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    TechnicalIndicator,
    require_candles,
)


class RollingDrawdownRecoveryIndicator(TechnicalIndicator):
    name = "rolling_drawdown_recovery"

    def calculate(
        self,
        candles: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        period = self.config.period
        require_candles(candles, period)

        results: list[IndicatorValue] = []

        for index in range(period - 1, len(candles)):
            window = candles[index - period + 1:index + 1]

            peak_close = window[0].close
            peak_position = 0
            recovery_duration = 0

            for position, candle in enumerate(window):
                if candle.close > peak_close:
                    peak_close = candle.close
                    peak_position = position
                    recovery_duration = 0
                elif position > peak_position:
                    recovery_duration = position - peak_position

            results.append(
                IndicatorValue(
                    name=self.name,
                    value=Decimal(recovery_duration),
                    timestamp=candles[index].timestamp,
                )
            )

        return results
          
