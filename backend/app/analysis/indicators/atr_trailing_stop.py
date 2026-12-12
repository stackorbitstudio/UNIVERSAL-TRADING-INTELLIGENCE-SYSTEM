
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    IndicatorConfig,
    TechnicalIndicator,
    require_candles,
)


class ATRTrailingStopIndicator(TechnicalIndicator):
    """Calculates an ATR-based trailing stop."""

    name = "atr_trailing_stop"

    def __init__(
        self,
        config: IndicatorConfig | None = None,
        multiplier: Decimal = Decimal("3"),
    ):
        self.config = config or IndicatorConfig(period=14)
        self.multiplier = multiplier

        if self.config.period < 2:
            raise ValueError("ATR period must be at least 2.")

        if multiplier <= 0:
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

        latest = candles[-1]
        recent_high = max(c.high for c in candles[-period:])
        recent_low = min(c.low for c in candles[-period:])

        long_stop = recent_high - (atr * self.multiplier)
        short_stop = recent_low + (atr * self.multiplier)

        if latest.close >= short_stop:
            direction = "LONG"
            trailing_stop = long_stop
        else:
            direction = "SHORT"
            trailing_stop = short_stop

        return [
            IndicatorValue(
                name="atr_trailing_stop",
                value=trailing_stop,
                timestamp=latest.timestamp,
                metadata={
                    "direction": direction,
                    "atr": str(atr),
                    "multiplier": str(self.multiplier),
                    "long_stop": str(long_stop),
                    "short_stop": str(short_stop),
                },
            )
                             ]
                           
