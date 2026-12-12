
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    IndicatorConfig,
    TechnicalIndicator,
    require_candles,
)


class BalanceOfPowerIndicator(TechnicalIndicator):
    """Calculates Balance of Power and its smoothed value."""

    name = "balance_of_power"

    def __init__(self, config: IndicatorConfig | None = None):
        self.config = config or IndicatorConfig(period=14)

        if self.config.period < 1:
            raise ValueError("BOP period must be positive.")

    def calculate(
        self,
        candles: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        period = self.config.period
        require_candles(candles, period)

        bop_values: list[Decimal] = []

        for candle in candles:
            candle_range = candle.high - candle.low

            if candle_range == 0:
                bop = Decimal("0")
            else:
                bop = (
                    candle.close - candle.open
                ) / candle_range

            bop_values.append(bop)

        recent = bop_values[-period:]

        average_bop = sum(
            recent,
            Decimal("0"),
        ) / Decimal(period)

        return [
            IndicatorValue(
                name="balance_of_power",
                value=bop_values[-1],
                timestamp=candles[-1].timestamp,
                metadata={"period": period},
            ),
            IndicatorValue(
                name="balance_of_power_average",
                value=average_bop,
                timestamp=candles[-1].timestamp,
                metadata={"period": period},
            ),
      ]
              
