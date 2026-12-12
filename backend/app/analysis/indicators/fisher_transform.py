
from dataclasses import dataclass
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    TechnicalIndicator,
    require_candles,
)


@dataclass(frozen=True)
class FisherTransformConfig:
    period: int = 10

    def __post_init__(self) -> None:
        if self.period < 2:
            raise ValueError("Fisher Transform period must be at least 2.")


class FisherTransformIndicator(TechnicalIndicator):
    """
    Calculates the Fisher Transform oscillator.

    The calculation normalizes the midpoint price within its
    rolling high-low range and transforms it using a logarithm.

    Output:
        fisher
        fisher_signal
    """

    def __init__(self, period: int = 10) -> None:
        self.config = FisherTransformConfig(period=period)

    @property
    def name(self) -> str:
        return f"fisher_transform_{self.config.period}"

    def calculate(
        self,
        data: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        period = self.config.period
        require_candles(data, period)

        results: list[IndicatorValue] = []

        previous_value = Decimal("0")
        previous_fisher = Decimal("0")

        parameters = (
            ("period", str(period)),
            ("method", "fisher_transform"),
        )

        for index in range(period - 1, len(data)):
            start = index - period + 1
            window = data[start:index + 1]

            highest = max(candle.high for candle in window)
            lowest = min(candle.low for candle in window)

            midpoint = (
                data[index].high + data[index].low
            ) / Decimal("2")

            price_range = highest - lowest

            if price_range == 0:
                normalized = Decimal("0")
            else:
                normalized = (
                    Decimal("2")
                    * (midpoint - lowest)
                    / price_range
                    - Decimal("1")
                )

            value = (
                Decimal("0.33") * normalized
                + Decimal("0.67") * previous_value
            )

            # Keep the input within the valid logarithm domain.
            value = max(
                Decimal("-0.999"),
                min(Decimal("0.999"), value),
            )

            fisher = (
                Decimal("0.5")
                * Decimal(str(
                    __import__("math").log(
                        float((Decimal("1") + value)
                              / (Decimal("1") - value))
                    )
                ))
                + Decimal("0.5") * previous_fisher
            )

            results.append(
                IndicatorValue(
                    name="fisher",
                    value=fisher,
                    timestamp=data[index].timestamp,
                    parameters=parameters,
                )
            )

            results.append(
                IndicatorValue(
                    name="fisher_signal",
                    value=previous_fisher,
                    timestamp=data[index].timestamp,
                    parameters=parameters,
                )
            )

            previous_value = value
            previous_fisher = fisher

        return results
      
