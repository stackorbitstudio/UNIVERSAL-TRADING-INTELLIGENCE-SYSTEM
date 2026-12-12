
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    TechnicalIndicator,
    require_candles,
)


class RollingDrawdownDurationIndicator(TechnicalIndicator):
    name = "rolling_drawdown_duration"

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
            duration = 0

            for candle in window:
                if candle.close >= peak_close:
                    peak_close = candle.close
                    duration = 0
                else:
                    duration += 1

            results.append(
                IndicatorValue(
                    name=self.name,
                    value=Decimal(duration),
                    timestamp=candles[index].timestamp,
                )
            )

        return results
          
