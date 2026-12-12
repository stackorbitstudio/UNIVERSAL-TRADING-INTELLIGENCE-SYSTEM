
from dataclasses import dataclass
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    TechnicalIndicator,
    require_candles,
)


@dataclass(frozen=True)
class VWMAConfig:
    period: int = 20

    def __post_init__(self) -> None:
        if self.period < 1:
            raise ValueError("Period must be positive.")


class VWMAIndicator(TechnicalIndicator):
    """
    Calculates Volume Weighted Moving Average (VWMA).

    Formula:
        VWMA = Sum(Close * Volume) / Sum(Volume)

    Unlike a simple moving average, VWMA gives greater
    weight to candles with higher trading volume.

    Output:
        vwma
    """

    def __init__(self, period: int = 20) -> None:
        self.config = VWMAConfig(period=period)

    @property
    def name(self) -> str:
        return f"vwma_{self.config.period}"

    def calculate(
        self,
        data: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        require_candles(data, self.config.period)

        results: list[IndicatorValue] = []

        parameters = (
            ("period", str(self.config.period)),
            ("method", "volume_weighted_close"),
        )

        for index in range(self.config.period - 1, len(data)):
            start = index - self.config.period + 1
            window = data[start:index + 1]

            weighted_sum = sum(
                (
                    candle.close * candle.volume
                    for candle in window
                ),
                Decimal("0"),
            )

            total_volume = sum(
                (candle.volume for candle in window),
                Decimal("0"),
            )

            if total_volume > 0:
                vwma = weighted_sum / total_volume
            else:
                vwma = Decimal("0")

            results.append(
                IndicatorValue(
                    name="vwma",
                    value=vwma,
                    timestamp=data[index].timestamp,
                    parameters=parameters,
                )
            )

        return results
      
