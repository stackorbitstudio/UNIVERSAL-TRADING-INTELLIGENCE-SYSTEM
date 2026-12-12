
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    IndicatorConfig,
    TechnicalIndicator,
    require_candles,
)


class ElderRayIndicator(TechnicalIndicator):
    """Calculates Elder Ray Bull Power and Bear Power."""

    name = "elder_ray"

    def __init__(self, config: IndicatorConfig | None = None):
        self.config = config or IndicatorConfig(period=13)

        if self.config.period < 2:
            raise ValueError("Elder Ray period must be at least 2.")

    @staticmethod
    def _ema(values: Sequence[Decimal], period: int) -> Decimal:
        if len(values) < period:
            raise ValueError("Insufficient candles for EMA.")

        current = sum(values[:period], Decimal("0")) / Decimal(period)
        multiplier = Decimal("2") / Decimal(period + 1)

        for value in values[period:]:
            current = (
                value * multiplier
                + current * (Decimal("1") - multiplier)
            )

        return current

    def calculate(
        self,
        candles: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        period = self.config.period
        require_candles(candles, period)

        closes = [candle.close for candle in candles]
        ema_value = self._ema(closes, period)
        latest = candles[-1]

        bull_power = latest.high - ema_value
        bear_power = latest.low - ema_value

        return [
            IndicatorValue(
                name="elder_ray_bull_power",
                value=bull_power,
                timestamp=latest.timestamp,
                metadata={"period": period},
            ),
            IndicatorValue(
                name="elder_ray_bear_power",
                value=bear_power,
                timestamp=latest.timestamp,
                metadata={"period": period},
            ),
  ]
          
