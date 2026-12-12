
from decimal import Decimal
from typing import Sequence
import math

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    IndicatorConfig,
    TechnicalIndicator,
    require_candles,
)


class RogersSatchellVolatilityIndicator(TechnicalIndicator):
    """Calculates Rogers-Satchell volatility."""

    name = "rogers_satchell_volatility"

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
            prices = (
                candle.open,
                candle.high,
                candle.low,
                candle.close,
            )

            if any(price <= 0 for price in prices):
                raise ValueError(
                    "Rogers-Satchell requires positive OHLC prices."
                )

            if candle.high < max(candle.open, candle.close):
                raise ValueError("Invalid candle high.")

            if candle.low > min(candle.open, candle.close):
                raise ValueError("Invalid candle low.")

            log_high_close = math.log(
                float(candle.high / candle.close)
            )
            log_high_open = math.log(
                float(candle.high / candle.open)
            )
            log_low_close = math.log(
                float(candle.low / candle.close)
            )
            log_low_open = math.log(
                float(candle.low / candle.open)
            )

            variance = (
                log_high_close * log_high_open
                + log_low_close * log_low_open
            )

            variance_values.append(variance)

        average_variance = sum(variance_values) / period

        volatility = (
            math.sqrt(max(average_variance, 0))
            * math.sqrt(self.annualization_periods)
            * 100
        )

        return [
            IndicatorValue(
                name="rogers_satchell_volatility",
                value=Decimal(str(volatility)),
                timestamp=candles[-1].timestamp,
                metadata={
                    "period": period,
                    "annualization_periods": self.annualization_periods,
                    "unit": "percentage",
                },
            )
          ]
              
