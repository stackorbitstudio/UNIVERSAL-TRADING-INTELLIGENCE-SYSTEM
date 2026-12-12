
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    IndicatorConfig,
    TechnicalIndicator,
    require_candles,
)


class PercentileRankConfig(IndicatorConfig):
    period: int = 20


class PercentileRankIndicator(TechnicalIndicator):
    name = "PERCENTILE_RANK"

    def __init__(
        self,
        config: PercentileRankConfig | None = None,
    ):
        self.config = config or PercentileRankConfig()

        if self.config.period < 2:
            raise ValueError("Percentile rank period must be at least 2.")

    def calculate(
        self,
        candles: Sequence[OHLCV],
    ) -> list[IndicatorValue]:

        period = self.config.period
        require_candles(candles, period)

        results: list[IndicatorValue] = []

        for index in range(period - 1, len(candles)):
            window = candles[index - period + 1:index + 1]

            current_price = window[-1].close

            lower_count = sum(
                1 for candle in window
                if candle.close < current_price
            )

            equal_count = sum(
                1 for candle in window
                if candle.close == current_price
            )

            rank = (
                Decimal(lower_count)
                + Decimal(equal_count) / Decimal("2")
            )

            percentile = (
                rank / Decimal(period)
            ) * Decimal("100")

            results.append(
                IndicatorValue(
                    name=self.name,
                    value=percentile,
                    timestamp=window[-1].timestamp,
                )
            )

        return results
  
