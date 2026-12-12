
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    IndicatorConfig,
    TechnicalIndicator,
    require_candles,
)


class ChandelierExitIndicator(TechnicalIndicator):
    """Calculates Chandelier Exit long and short levels."""

    name = "chandelier_exit"

    def __init__(
        self,
        config: IndicatorConfig | None = None,
        multiplier: Decimal = Decimal("3"),
    ):
        self.config = config or IndicatorConfig(period=22)
        self.multiplier = multiplier

        if self.config.period < 2:
            raise ValueError("Period must be at least 2.")

        if multiplier <= 0:
            raise ValueError("Multiplier must be positive.")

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

        window = candles[-period:]
        highest_high = max(candle.high for candle in window)
        lowest_low = min(candle.low for candle in window)

        long_exit = highest_high - (atr * self.multiplier)
        short_exit = lowest_low + (atr * self.multiplier)

        latest_close = candles[-1].close

        direction = (
            "LONG"
            if latest_close >= (highest_high + lowest_low) / Decimal("2")
            else "SHORT"
        )

        return [
            IndicatorValue(
                name="chandelier_exit_long",
                value=long_exit,
                timestamp=candles[-1].timestamp,
                metadata={
                    "period": period,
                    "atr": str(atr),
                    "multiplier": str(self.multiplier),
                    "direction": direction,
                },
            ),
            IndicatorValue(
                name="chandelier_exit_short",
                value=short_exit,
                timestamp=candles[-1].timestamp,
                metadata={
                    "period": period,
                    "atr": str(atr),
                    "multiplier": str(self.multiplier),
                    "direction": direction,
                },
            ),
      ]
          
