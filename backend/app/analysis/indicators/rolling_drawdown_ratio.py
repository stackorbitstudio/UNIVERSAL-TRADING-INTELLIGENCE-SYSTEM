
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    TechnicalIndicator,
    require_candles,
)


class RollingDrawdownRatioIndicator(TechnicalIndicator):
    name = "rolling_drawdown_ratio"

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
            drawdowns: list[Decimal] = []

            for candle in window:
                if candle.close > peak_close:
                    peak_close = candle.close

                if peak_close <= 0:
                    drawdowns = []
                    break

                drawdown = (
                    (peak_close - candle.close)
                    / peak_close
                ) * Decimal("100")

                drawdowns.append(drawdown)

            if len(drawdowns) != period:
                continue

            maximum_drawdown = max(drawdowns)

            if maximum_drawdown == 0:
                continue

            average_drawdown = (
                sum(drawdowns, Decimal("0"))
                / Decimal(period)
            )

            ratio = average_drawdown / maximum_drawdown

            results.append(
                IndicatorValue(
                    name=self.name,
                    value=ratio,
                    timestamp=candles[index].timestamp,
                )
            )

        return results
                  
