
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Sequence

from app.analysis.indicators.base import (
    TechnicalIndicator,
    decimal_value,
    require_candles,
)
from app.analysis.models import IndicatorValue, OHLCV


@dataclass(frozen=True)
class ParabolicSARConfig:
    step: Decimal = Decimal("0.02")
    maximum_step: Decimal = Decimal("0.20")

    def __post_init__(self) -> None:
        step = decimal_value(self.step)
        maximum_step = decimal_value(self.maximum_step)

        if step <= 0:
            raise ValueError("step must be greater than zero")

        if maximum_step < step:
            raise ValueError(
                "maximum_step must be greater than or equal to step"
            )

        object.__setattr__(self, "step", step)
        object.__setattr__(self, "maximum_step", maximum_step)


class ParabolicSARIndicator(TechnicalIndicator):
    """
    Parabolic Stop and Reverse (SAR).

    Identifies potential trend direction and reversal points.

    Outputs:
        parabolic_sar
        parabolic_sar_direction

    Direction:
        1  = Bullish
        -1 = Bearish
    """

    def __init__(
        self,
        step: Decimal = Decimal("0.02"),
        maximum_step: Decimal = Decimal("0.20"),
    ) -> None:
        self.config = ParabolicSARConfig(
            step=step,
            maximum_step=maximum_step,
        )

    @property
    def name(self) -> str:
        return "parabolic_sar"

    def calculate(
        self,
        data: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        candles = require_candles(data)

        if len(candles) < 2:
            raise ValueError(
                "Parabolic SAR requires at least 2 candles"
            )

        step = self.config.step
        maximum_step = self.config.maximum_step

        # Determine initial trend.
        bullish = candles[1].close >= candles[0].close
        direction = 1 if bullish else -1

        if bullish:
            sar = min(candles[0].low, candles[1].low)
            extreme_point = max(
                candles[0].high,
                candles[1].high,
            )
        else:
            sar = max(candles[0].high, candles[1].high)
            extreme_point = min(
                candles[0].low,
                candles[1].low,
            )

        acceleration_factor = step

        parameters = (
            ("step", str(step)),
            ("maximum_step", str(maximum_step)),
        )

        results: list[IndicatorValue] = []

        for index in range(2, len(candles)):
            current = candles[index]
            previous = candles[index - 1]
            previous_two = candles[index - 2]

            previous_sar = sar

            sar = (
                previous_sar
                + acceleration_factor
                * (extreme_point - previous_sar)
            )

            if bullish:
                sar = min(
                    sar,
                    previous.low,
                    previous_two.low,
                )

                if current.low < sar:
                    bullish = False
                    direction = -1

                    sar = extreme_point
                    extreme_point = current.low
                    acceleration_factor = step
                else:
                    if current.high > extreme_point:
                        extreme_point = current.high
                        acceleration_factor = min(
                            acceleration_factor + step,
                            maximum_step,
                        )

            else:
                sar = max(
                    sar,
                    previous.high,
                    previous_two.high,
                )

                if current.high > sar:
                    bullish = True
                    direction = 1

                    sar = extreme_point
                    extreme_point = current.high
                    acceleration_factor = step
                else:
                    if current.low < extreme_point:
                        extreme_point = current.low
                        acceleration_factor = min(
                            acceleration_factor + step,
                            maximum_step,
                        )

            direction = 1 if bullish else -1

            results.extend([
                IndicatorValue(
                    name="parabolic_sar",
                    value=sar,
                    timestamp=current.timestamp,
                    parameters=parameters,
                ),
                IndicatorValue(
                    name="parabolic_sar_direction",
                    value=Decimal(direction),
                    timestamp=current.timestamp,
                    parameters=parameters,
                ),
            ])

        return results
      
