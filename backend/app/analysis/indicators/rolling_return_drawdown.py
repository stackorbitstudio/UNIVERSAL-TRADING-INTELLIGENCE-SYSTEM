
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    TechnicalIndicator,
    require_candles,
)


class RollingReturnDrawdownIndicator(TechnicalIndicator):
    name = "rolling_return_drawdown"

    def calculate(
        self,
        candles: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        period = self.config.period
        require_candles(candles, period)

        results: list[IndicatorValue] = []

        for index in range(period - 1, len(candles)):
            window = candles[index - period + 1:index + 1]

            peak_close = max(
                candle.close for candle in window
            )
            current_close = candles[index].close

            if peak_close <= 0:
                continue

            drawdown = (
                (current_close - peak_close)
                / peak_close
            ) * Decimal("100")

            results.append(
                IndicatorValue(
                    name=self.name,
                    value=drawdown,
                    timestamp=candles[index].timestamp,
                )
            )

        return results
          
