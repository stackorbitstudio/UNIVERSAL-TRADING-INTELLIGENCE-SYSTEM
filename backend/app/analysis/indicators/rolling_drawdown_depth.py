
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    TechnicalIndicator,
    require_candles,
)


class RollingDrawdownDepthIndicator(TechnicalIndicator):
    name = "rolling_drawdown_depth"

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
            maximum_depth = Decimal("0")

            for candle in window:
                if candle.close > peak_close:
                    peak_close = candle.close

                if peak_close <= 0:
                    continue

                depth = (
                    (peak_close - candle.close)
                    / peak_close
                ) * Decimal("100")

                if depth > maximum_depth:
                    maximum_depth = depth

            results.append(
                IndicatorValue(
                    name=self.name,
                    value=maximum_depth,
                    timestamp=candles[index].timestamp,
                )
            )

        return results
					
