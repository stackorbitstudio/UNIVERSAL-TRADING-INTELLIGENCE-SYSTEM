
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    IndicatorConfig,
    TechnicalIndicator,
    require_candles,
)


class DonchianBreakoutIndicator(TechnicalIndicator):
    """Detects breakouts above or below the previous Donchian channel."""

    name = "donchian_breakout"

    def __init__(
        self,
        config: IndicatorConfig | None = None,
    ):
        self.config = config or IndicatorConfig(period=20)

        if self.config.period < 2:
            raise ValueError("Donchian period must be at least 2.")

    def calculate(
        self,
        candles: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        period = self.config.period
        require_candles(candles, period + 1)

        previous_window = candles[-(period + 1):-1]

        upper_band = max(
            candle.high for candle in previous_window
        )

        lower_band = min(
            candle.low for candle in previous_window
        )

        latest = candles[-1]

        if latest.close > upper_band:
            direction = "BULLISH"
            breakout_distance = latest.close - upper_band
        elif latest.close < lower_band:
            direction = "BEARISH"
            breakout_distance = lower_band - latest.close
        else:
            direction = "NONE"
            breakout_distance = Decimal("0")

        return [
            IndicatorValue(
                name="donchian_breakout",
                value=breakout_distance,
                timestamp=latest.timestamp,
                metadata={
                    "direction": direction,
                    "upper_band": str(upper_band),
                    "lower_band": str(lower_band),
                    "period": period,
                    "breakout_confirmed_by_close": direction != "NONE",
                },
            )
      ]
          
