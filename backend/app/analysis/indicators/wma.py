
from dataclasses import dataclass
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    TechnicalIndicator,
    require_candles,
)


@dataclass(frozen=True)
class WMAConfig:
    period: int = 20

    def __post_init__(self) -> None:
        if self.period < 1:
            raise ValueError("Period must be positive.")


class WMAIndicator(TechnicalIndicator):
    """
    Calculates Weighted Moving Average (WMA).

    Recent candles receive greater weight than older candles.

    Formula:
        WMA = Sum(Close * Weight) / Sum(Weights)

    Output:
        wma
    """

    def __init__(self, period: int = 20) -> None:
        self.config = WMAConfig(period=period)

    @property
    def name(self) -> str:
        return f"wma_{self.config.period}"

    def calculate(
        self,
        data: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        require_candles(data, self.config.period)

        results: list[IndicatorValue] = []

        period = self.config.period
        total_weight = Decimal(period * (period + 1)) / Decimal("2")

        parameters = (
            ("period", str(period)),
            ("method", "linear_weighted"),
        )

        for index in range(period - 1, len(data)):
            start = index - period + 1
            window = data[start:index + 1]

            weighted_sum = sum(
                (
                    candle.close * Decimal(weight)
                    for weight, candle in enumerate(window, start=1)
                ),
                Decimal("0"),
            )

            wma = weighted_sum / total_weight

            results.append(
                IndicatorValue(
                    name="wma",
                    value=wma,
                    timestamp=data[index].timestamp,
                    parameters=parameters,
                )
            )

        return results
  
