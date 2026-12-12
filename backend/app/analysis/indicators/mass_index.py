
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    IndicatorConfig,
    TechnicalIndicator,
    require_candles,
)


class MassIndexIndicator(TechnicalIndicator):
    """Calculates the Mass Index using double-smoothed high-low ranges."""

    name = "mass_index"

    def __init__(
        self,
        config: IndicatorConfig | None = None,
        ema_period: int = 9,
        sum_period: int = 25,
    ):
        self.config = config or IndicatorConfig(period=sum_period)
        self.ema_period = ema_period
        self.sum_period = sum_period

        if ema_period < 2 or sum_period < 1:
            raise ValueError("Mass Index periods must be positive.")

    @staticmethod
    def _ema(
        values: Sequence[Decimal],
        period: int,
    ) -> list[Decimal | None]:
        result: list[Decimal | None] = [None] * len(values)

        if len(values) < period:
            return result

        current = sum(
            values[:period],
            Decimal("0"),
        ) / Decimal(period)

        alpha = Decimal("2") / Decimal(period + 1)
        result[period - 1] = current

        for index in range(period, len(values)):
            current = (
                values[index] * alpha
                + current * (Decimal("1") - alpha)
            )
            result[index] = current

        return result

    def calculate(
        self,
        candles: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        required = self.ema_period * 2 + self.sum_period - 2
        require_candles(candles, required)

        ranges = [
            candle.high - candle.low
            for candle in candles
        ]

        first_ema = self._ema(ranges, self.ema_period)

        valid_first = [
            value for value in first_ema if value is not None
        ]

        second_ema = self._ema(
            valid_first,
            self.ema_period,
        )

        ratios: list[Decimal] = []

        for first, second in zip(valid_first, second_ema):
            if second is None or second == 0:
                ratios.append(Decimal("0"))
            else:
                ratios.append(first / second)

        if len(ratios) < self.sum_period:
            raise ValueError("Insufficient data for Mass Index.")

        mass_index = sum(
            ratios[-self.sum_period:],
            Decimal("0"),
        )

        return [
            IndicatorValue(
                name="mass_index",
                value=mass_index,
                timestamp=candles[-1].timestamp,
                metadata={
                    "ema_period": self.ema_period,
                    "sum_period": self.sum_period,
                },
            )
                                                ]
      
