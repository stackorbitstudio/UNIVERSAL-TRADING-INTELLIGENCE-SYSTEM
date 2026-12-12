
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    IndicatorConfig,
    TechnicalIndicator,
    require_candles,
)


class RelativeVigorIndex(TechnicalIndicator):
    """Calculates the Relative Vigor Index and its signal line."""

    name = "relative_vigor_index"

    def __init__(self, config: IndicatorConfig | None = None):
        self.config = config or IndicatorConfig(period=10)

        if self.config.period < 1:
            raise ValueError("RVI period must be at least 1.")

    def calculate(
        self,
        candles: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        period = self.config.period
        require_candles(candles, period + 6)

        numerator: list[Decimal] = []
        denominator: list[Decimal] = []

        for candle in candles:
            numerator.append(candle.close - candle.open)
            denominator.append(candle.high - candle.low)

        weights = [
            Decimal("1"),
            Decimal("2"),
            Decimal("2"),
            Decimal("1"),
        ]

        smoothed_num: list[Decimal] = []
        smoothed_den: list[Decimal] = []

        for index in range(3, len(candles)):
            num = sum(
                (
                    numerator[index - offset] * weights[offset]
                    for offset in range(4)
                ),
                Decimal("0"),
            ) / Decimal("6")

            den = sum(
                (
                    denominator[index - offset] * weights[offset]
                    for offset in range(4)
                ),
                Decimal("0"),
            ) / Decimal("6")

            smoothed_num.append(num)
            smoothed_den.append(den)

        rvi_values: list[Decimal] = []

        for index in range(period - 1, len(smoothed_num)):
            numerator_sum = sum(
                smoothed_num[index - period + 1:index + 1],
                Decimal("0"),
            )
            denominator_sum = sum(
                smoothed_den[index - period + 1:index + 1],
                Decimal("0"),
            )

            if denominator_sum == 0:
                rvi_values.append(Decimal("0"))
            else:
                rvi_values.append(
                    numerator_sum / denominator_sum
                )

        if not rvi_values:
            raise ValueError("Insufficient data for RVI.")

        signal_weights = [
            Decimal("1"),
            Decimal("2"),
            Decimal("2"),
            Decimal("1"),
        ]

        if len(rvi_values) >= 4:
            recent = rvi_values[-4:]
            signal = sum(
                (
                    recent[index] * signal_weights[index]
                    for index in range(4)
                ),
                Decimal("0"),
            ) / Decimal("6")
        else:
            signal = rvi_values[-1]

        latest = candles[-1]

        return [
            IndicatorValue(
                name="relative_vigor_index",
                value=rvi_values[-1],
                timestamp=latest.timestamp,
                metadata={"period": period},
            ),
            IndicatorValue(
                name="rvi_signal",
                value=signal,
                timestamp=latest.timestamp,
                metadata={"signal_period": 4},
            ),
      ]
      
