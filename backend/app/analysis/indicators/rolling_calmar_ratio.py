
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    TechnicalIndicator,
    require_candles,
)


class RollingCalmarRatioIndicator(TechnicalIndicator):
    name = "rolling_calmar_ratio"

    def calculate(
        self,
        candles: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        period = self.config.period
        require_candles(candles, period + 1)

        results: list[IndicatorValue] = []

        for index in range(period, len(candles)):
            window = candles[index - period:index + 1]

            first_close = window[0].close
            final_close = window[-1].close

            if first_close <= 0 or final_close <= 0:
                continue

            total_return = (
                (final_close / first_close) - Decimal("1")
            )

            annualization_factor = Decimal("365")

            annualized_return = (
                (Decimal("1") + total_return)
                ** (annualization_factor / Decimal(period))
            ) - Decimal("1")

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
                )

                if drawdown > maximum_drawdown:
                    maximum_drawdown = drawdown

            if maximum_drawdown == 0:
                continue

            calmar_ratio = (
                annualized_return / maximum_drawdown
            )

            results.append(
                IndicatorValue(
                    name=self.name,
                    value=calmar_ratio,
                    timestamp=candles[index].timestamp,
                )
            )

        return results
          
