
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    IndicatorConfig,
    TechnicalIndicator,
    require_candles,
)


class AverageCandleRangeConfig(IndicatorConfig):
    period: int = 14


class AverageCandleRangeIndicator(TechnicalIndicator):
    name = "AVERAGE_CANDLE_RANGE"

    def __init__(
        self,
        config: AverageCandleRangeConfig | None = None,
    ):
        self.config = config or AverageCandleRangeConfig()

        if self.config.period < 1:
            raise ValueError(
                "Average candle range period must be positive."
            )

    def calculate(
        self,
        candles: Sequence[OHLCV],
    ) -> list[IndicatorValue]:

        period = self.config.period
        require_candles(candles, period)

        results: list[IndicatorValue] = []

        for index in range(period - 1, len(candles)):
            window = candles[index - period + 1:index + 1]

            total_range = sum(
                (
                    candle.high - candle.low
                    for candle in window
                ),
                Decimal("0"),
            )

            average_range = total_range / Decimal(period)

            results.append(
                IndicatorValue(
                    name=self.name,
                    value=average_range,
                    timestamp=window[-1].timestamp,
                )
            )

        return results
      
