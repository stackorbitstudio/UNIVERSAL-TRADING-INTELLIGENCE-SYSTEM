
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    IndicatorConfig,
    TechnicalIndicator,
    require_candles,
)


class AroonOscillator(TechnicalIndicator):
    """Calculates the Aroon Oscillator from Aroon Up and Down."""

    name = "aroon_oscillator"

    def __init__(self, config: IndicatorConfig | None = None):
        self.config = config or IndicatorConfig(period=25)

        if self.config.period < 2:
            raise ValueError("Aroon period must be at least 2.")

    def calculate(
        self,
        candles: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        period = self.config.period
        require_candles(candles, period + 1)

        window = candles[-(period + 1):]

        highest_index = max(
            range(len(window)),
            key=lambda index: window[index].high,
        )

        lowest_index = min(
            range(len(window)),
            key=lambda index: window[index].low,
        )

        periods_since_high = period - highest_index
        periods_since_low = period - lowest_index

        aroon_up = (
            Decimal(period - periods_since_high)
            / Decimal(period)
        ) * Decimal("100")

        aroon_down = (
            Decimal(period - periods_since_low)
            / Decimal(period)
        ) * Decimal("100")

        oscillator = aroon_up - aroon_down

        return [
            IndicatorValue(
                name="aroon_oscillator",
                value=oscillator,
                timestamp=candles[-1].timestamp,
                metadata={
                    "period": period,
                    "aroon_up": str(aroon_up),
                    "aroon_down": str(aroon_down),
                },
            )
      ]
      
