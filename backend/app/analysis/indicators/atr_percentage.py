
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    IndicatorConfig,
    TechnicalIndicator,
    require_candles,
)


class ATRPercentageIndicator(TechnicalIndicator):
    """Calculates Average True Range as a percentage of closing price."""

    name = "atr_percentage"

    def __init__(self, config: IndicatorConfig | None = None):
        self.config = config or IndicatorConfig(period=14)

        if self.config.period < 2:
            raise ValueError("ATR period must be at least 2.")

    def calculate(
        self,
        candles: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        period = self.config.period
        require_candles(candles, period + 1)

        true_ranges: list[Decimal] = []

        for index in range(1, len(candles)):
            current = candles[index]
            previous = candles[index - 1]

            true_range = max(
                current.high - current.low,
                abs(current.high - previous.close),
                abs(current.low - previous.close),
            )

            true_ranges.append(true_range)

        atr = (
            sum(true_ranges[-period:], Decimal("0"))
            / Decimal(period)
        )

        latest_close = candles[-1].close

        if latest_close <= 0:
            raise ValueError("Closing price must be positive.")

        atr_percentage = (
            atr / latest_close
        ) * Decimal("100")

        return [
            IndicatorValue(
                name="atr_percentage",
                value=atr_percentage,
                timestamp=candles[-1].timestamp,
                metadata={
                    "period": period,
                    "atr": str(atr),
                    "closing_price": str(latest_close),
                    "unit": "percentage",
                },
            )
      ]
          
