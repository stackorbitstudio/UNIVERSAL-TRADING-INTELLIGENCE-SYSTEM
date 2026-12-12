
from dataclasses import dataclass
from decimal import Decimal
from math import isqrt
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    TechnicalIndicator,
    require_candles,
)


@dataclass(frozen=True)
class HMAConfig:
    period: int = 20

    def __post_init__(self) -> None:
        if self.period < 2:
            raise ValueError("HMA period must be at least 2.")


class HMAIndicator(TechnicalIndicator):
    """
    Calculates Hull Moving Average (HMA).

    Formula:
        HMA = WMA(
            2 * WMA(Close, period / 2)
            - WMA(Close, period),
            sqrt(period)
        )

    HMA aims to reduce lag while maintaining smoothness.

    Output:
        hma
    """

    def __init__(self, period: int = 20) -> None:
        self.config = HMAConfig(period=period)

    @property
    def name(self) -> str:
        return f"hma_{self.config.period}"

    @staticmethod
    def _wma(
        values: Sequence[Decimal | None],
        period: int,
    ) -> list[Decimal | None]:
        results: list[Decimal | None] = [None] * len(values)

        total_weight = Decimal(period * (period + 1)) / Decimal("2")

        for index in range(period - 1, len(values)):
            start = index - period + 1
            window = values[start:index + 1]

            if any(value is None for value in window):
                continue

            weighted_sum = sum(
                (
                    value * Decimal(weight)
                    for weight, value in enumerate(window, start=1)
                    if value is not None
                ),
                Decimal("0"),
            )

            results[index] = weighted_sum / total_weight

        return results

    def calculate(
        self,
        data: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        period = self.config.period
        half_period = max(1, period // 2)
        smoothing_period = max(1, isqrt(period))

        required_candles = period + smoothing_period - 1
        require_candles(data, required_candles)

        close_values: list[Decimal | None] = [
            candle.close for candle in data
        ]

        half_wma = self._wma(
            close_values,
            half_period,
        )

        full_wma = self._wma(
            close_values,
            period,
        )

        difference: list[Decimal | None] = []

        for half_value, full_value in zip(half_wma, full_wma):
            if half_value is None or full_value is None:
                difference.append(None)
            else:
                difference.append(
                    (Decimal("2") * half_value) - full_value
                )

        hma_values = self._wma(
            difference,
            smoothing_period,
        )

        results: list[IndicatorValue] = []

        parameters = (
            ("period", str(period)),
            ("half_period", str(half_period)),
            ("smoothing_period", str(smoothing_period)),
            ("method", "hull_moving_average"),
        )

        for index, value in enumerate(hma_values):
            if value is None:
                continue

            results.append(
                IndicatorValue(
                    name="hma",
                    value=value,
                    timestamp=data[index].timestamp,
                    parameters=parameters,
                )
            )

        return results
  
