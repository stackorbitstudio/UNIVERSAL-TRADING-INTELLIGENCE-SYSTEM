
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    IndicatorConfig,
    TechnicalIndicator,
    require_candles,
)


class VolatilityBreakoutIndicator(TechnicalIndicator):
    """Detects breakouts beyond a previous volatility-adjusted range."""

    name = "volatility_breakout"

    def __init__(
        self,
        config: IndicatorConfig | None = None,
        atr_multiplier: Decimal = Decimal("1.5"),
    ):
        self.config = config or IndicatorConfig(period=14)
        self.atr_multiplier = atr_multiplier

        if self.config.period < 2:
            raise ValueError("Period must be at least 2.")

        if atr_multiplier <= 0:
            raise ValueError("ATR multiplier must be positive.")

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

            true_ranges.append(
                max(
                    current.high - current.low,
                    abs(current.high - previous.close),
                    abs(current.low - previous.close),
                )
            )

        atr = (
            sum(true_ranges[-period:], Decimal("0"))
            / Decimal(period)
        )

        previous_window = candles[-(period + 1):-1]

        upper_range = max(
            candle.high for candle in previous_window
        )

        lower_range = min(
            candle.low for candle in previous_window
        )

        upper_threshold = upper_range + (
            atr * self.atr_multiplier
        )

        lower_threshold = lower_range - (
            atr * self.atr_multiplier
        )

        latest_close = candles[-1].close

        if latest_close > upper_threshold:
            direction = "BULLISH"
            breakout_strength = latest_close - upper_threshold
        elif latest_close < lower_threshold:
            direction = "BEARISH"
            breakout_strength = lower_threshold - latest_close
        else:
            direction = "NONE"
            breakout_strength = Decimal("0")

        return [
            IndicatorValue(
                name="volatility_breakout",
                value=breakout_strength,
                timestamp=candles[-1].timestamp,
                metadata={
                    "direction": direction,
                    "atr": str(atr),
                    "upper_threshold": str(upper_threshold),
                    "lower_threshold": str(lower_threshold),
                    "atr_multiplier": str(self.atr_multiplier),
                    "period": period,
                },
            )
  ]
  
