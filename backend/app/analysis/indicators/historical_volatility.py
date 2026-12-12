
from decimal import Decimal
from typing import Sequence
import math

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    IndicatorConfig,
    TechnicalIndicator,
    require_candles,
)


class HistoricalVolatilityIndicator(TechnicalIndicator):
    """Calculates annualized historical volatility from log returns."""

    name = "historical_volatility"

    def __init__(
        self,
        config: IndicatorConfig | None = None,
        annualization_periods: int = 365,
    ):
        self.config = config or IndicatorConfig(period=20)
        self.annualization_periods = annualization_periods

        if self.config.period < 2:
            raise ValueError("Volatility period must be at least 2.")

        if annualization_periods < 1:
            raise ValueError("Annualization periods must be positive.")

    def calculate(
        self,
        candles: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        period = self.config.period
        require_candles(candles, period + 1)

        closes = [
            candle.close
            for candle in candles[-(period + 1):]
        ]

        if any(close <= 0 for close in closes):
            raise ValueError(
                "Historical volatility requires positive closing prices."
            )

        returns: list[float] = []

        for index in range(1, len(closes)):
            returns.append(
                math.log(
                    float(closes[index] / closes[index - 1])
                )
            )

        mean_return = sum(returns) / len(returns)

        variance = sum(
            (value - mean_return) ** 2
            for value in returns
        ) / (len(returns) - 1)

        annualized_volatility = (
            math.sqrt(variance)
            * math.sqrt(self.annualization_periods)
            * 100
        )

        return [
            IndicatorValue(
                name="historical_volatility",
                value=Decimal(str(annualized_volatility)),
                timestamp=candles[-1].timestamp,
                metadata={
                    "period": period,
                    "annualization_periods": self.annualization_periods,
                    "unit": "percentage",
                },
            )
          ]
      
