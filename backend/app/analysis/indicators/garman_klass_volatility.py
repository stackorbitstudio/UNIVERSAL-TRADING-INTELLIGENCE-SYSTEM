
from decimal import Decimal
from typing import Sequence
import math

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    IndicatorConfig,
    TechnicalIndicator,
    require_candles,
)


class GarmanKlassVolatilityIndicator(TechnicalIndicator):
    """Calculates Garman-Klass volatility from OHLC prices."""

    name = "garman_klass_volatility"

    def __init__(
        self,
        config: IndicatorConfig | None = None,
        annualization_periods: int = 365,
    ):
        self.config = config or IndicatorConfig(period=20)
        self.annualization_periods = annualization_periods

        if self.config.period < 2:
            raise ValueError("Period must be at least 2.")

        if annualization_periods < 1:
            raise ValueError("Annualization periods must be positive.")

    def calculate(
        self,
        candles: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        period = self.config.period
        require_candles(candles, period)

        variance_values: list[float] = []

        for candle in candles[-period:]:
            if min(
                candle.open,
                candle.high,
                candle.low,
                candle.close,
            ) <= 0:
                raise ValueError(
                    "Garman-Klass requires positive OHLC prices."
                )

            if candle.high < candle.low:
                raise ValueError("High cannot be below low.")

            log_hl = math.log(float(candle.high / candle.low))
            log_co = math.log(float(candle.close / candle.open))

            variance = (
                0.5 * (log_hl ** 2)
                - (2 * math.log(2) - 1) * (log_co ** 2)
            )

            variance_values.append(variance)

        average_variance = (
            sum(variance_values) / period
        )

        volatility = (
            math.sqrt(max(average_variance, 0))
            * math.sqrt(self.annualization_periods)
            * 100
        )

        return [
            IndicatorValue(
                name="garman_klass_volatility",
                value=Decimal(str(volatility)),
                timestamp=candles[-1].timestamp,
                metadata={
                    "period": period,
                    "annualization_periods": self.annualization_periods,
                    "unit": "percentage",
                },
            )
  ]
      
