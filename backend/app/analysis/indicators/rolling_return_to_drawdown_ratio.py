
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    TechnicalIndicator,
    require_candles,
)


class RollingReturnToDrawdownRatioIndicator(TechnicalIndicator):
    name = "rolling_return_to_drawdown_ratio"

    def calculate(
        self,
        candles: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        period = self.config.period
        require_candles(candles, period)

        results: list[IndicatorValue] = []

        for index in range(period - 1, len(candles)):
            window = candles[index - period + 1:index + 1]

            first_close = window[0].close
            final_close = window[-1].close

            if first_close <= 0:
                continue

            total_return = (
                (final_close - first_close)
                / first_close
            ) * Decimal("100")

            peak_close = window[0].close
            maximum_drawdown = Decimal("0")

            for candle in window:
                if candle.close > peak_close:
                    peak_close = candle.close

                if peak_close <= 0:
                    continue

                drawdown = (
                    (peak_close - candle.close)
                    / peak_close
                ) * Decimal("100")

                if drawdown > maximum_drawdown:
                    maximum_drawdown = drawdown

            if maximum_drawdown == 0:
                continue

            ratio = total_return / maximum_drawdown

            results.append(
                IndicatorValue(
                    name=self.name,
                    value=ratio,
                    timestamp=candles[index].timestamp,
                )
            )

        return results
          
