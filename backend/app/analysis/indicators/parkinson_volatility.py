
from decimal import Decimal
from typing import Sequence
import math

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    IndicatorConfig,
    TechnicalIndicator,
    require_candles,
)


class ParkinsonVolatilityIndicator(TechnicalIndicator):
    """Calculates Parkinson volatility using high-low price ranges."""

    name = "parkinson_volatility"

    def __init__(
        self,
        config: IndicatorConfig | None = None,
        annualization_periods: int = 365,
    ):
        self.config = config or IndicatorConfig(period=20)
        self.annualization_periods = annualization_periods

        if self.config.period < 2:
            raise ValueError("Parkinson period must be at least 2.")

        if annualization_periods < 1:
            raise ValueError("Annualization periods must be positive.")

    def calculate(
        self,
        candles: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        period = self.config.period
        require_candles(candles, period)

        window = candles[-period:]
        log_range_squares: list[float] = []

        for candle in window:
            if candle.low <= 0 or candle.high <= 0:
                raise ValueError(
                    "Parkinson volatility requires positive prices."
                )

            if candle.high < candle.low:
                raise ValueError("Candle high cannot be below low.")

            log_range = math.log(
                float(candle.high / candle.low)
            )

            log_range_squares.append(log_range ** 2)

        mean_squared_range = (
            sum(log_range_squares) / period
        )

        variance = (
            mean_squared_range
            / (4 * math.log(2))
        )

        annualized_volatility = (
            math.sqrt(max(variance, 0))
            * math.sqrt(self.annualization_periods)
            * 100
        )

        return [
            IndicatorValue(
                name="parkinson_volatility",
                value=Decimal(str(annualized_volatility)),
                timestamp=window[-1].timestamp,
                metadata={
                    "period": period,
                    "annualization_periods": self.annualization_periods,
                    "unit": "percentage",
                },
            )
      ]
          
