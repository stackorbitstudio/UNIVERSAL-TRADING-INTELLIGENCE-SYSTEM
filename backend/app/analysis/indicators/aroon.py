
from dataclasses import dataclass
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    TechnicalIndicator,
    require_candles,
)


@dataclass(frozen=True)
class AroonConfig:
    period: int = 25

    def __post_init__(self) -> None:
        if self.period < 1:
            raise ValueError("Period must be positive.")


class AroonIndicator(TechnicalIndicator):
    """
    Calculates Aroon Up and Aroon Down.

    Aroon Up measures how recently the highest high occurred.
    Aroon Down measures how recently the lowest low occurred.

    Output:
        aroon_up
        aroon_down
        aroon_oscillator
    """

    def __init__(self, period: int = 25) -> None:
        self.config = AroonConfig(period=period)

    @property
    def name(self) -> str:
        return f"aroon_{self.config.period}"

    def calculate(
        self,
        data: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        period = self.config.period
        window_size = period + 1

        require_candles(data, window_size)

        results: list[IndicatorValue] = []

        parameters = (
            ("period", str(period)),
            ("method", "aroon"),
        )

        for index in range(period, len(data)):
            start = index - period
            window = data[start:index + 1]

            highest_index = max(
                range(window_size),
                key=lambda i: window[i].high,
            )

            lowest_index = min(
                range(window_size),
                key=lambda i: window[i].low,
            )

            periods_since_high = period - highest_index
            periods_since_low = period - lowest_index

            aroon_up = (
                Decimal(period - periods_since_high)
                / Decimal(period)
                * Decimal("100")
            )

            aroon_down = (
                Decimal(period - periods_since_low)
                / Decimal(period)
                * Decimal("100")
            )

            oscillator = aroon_up - aroon_down
            timestamp = data[index].timestamp

            results.extend([
                IndicatorValue(
                    name="aroon_up",
                    value=aroon_up,
                    timestamp=timestamp,
                    parameters=parameters,
                ),
                IndicatorValue(
                    name="aroon_down",
                    value=aroon_down,
                    timestamp=timestamp,
                    parameters=parameters,
                ),
                IndicatorValue(
                    name="aroon_oscillator",
                    value=oscillator,
                    timestamp=timestamp,
                    parameters=parameters,
                ),
            ])

        return results
  
