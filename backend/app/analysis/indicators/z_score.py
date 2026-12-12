
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    IndicatorConfig,
    TechnicalIndicator,
    require_candles,
)


class ZScoreConfig(IndicatorConfig):
    period: int = 20


class ZScoreIndicator(TechnicalIndicator):
    name = "Z_SCORE"

    def __init__(self, config: ZScoreConfig | None = None):
        self.config = config or ZScoreConfig()

        if self.config.period < 2:
            raise ValueError("Z-Score period must be at least 2.")

    def calculate(
        self,
        candles: Sequence[OHLCV],
    ) -> list[IndicatorValue]:

        period = self.config.period
        require_candles(candles, period)

        results: list[IndicatorValue] = []

        for index in range(period - 1, len(candles)):
            window = candles[index - period + 1:index + 1]

            closes = [candle.close for candle in window]

            mean = sum(closes, Decimal("0")) / Decimal(period)

            variance = sum(
                (price - mean) ** 2 for price in closes
            ) / Decimal(period)

            standard_deviation = variance.sqrt()

            if standard_deviation == 0:
                z_score = Decimal("0")
            else:
                z_score = (
                    closes[-1] - mean
                ) / standard_deviation

            results.append(
                IndicatorValue(
                    name=self.name,
                    value=z_score,
                    timestamp=window[-1].timestamp,
                )
            )

        return results
      
