
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Sequence

from app.analysis.indicators.base import (
    IndicatorConfig,
    TechnicalIndicator,
    require_candles,
)
from app.analysis.models import IndicatorValue, OHLCV


@dataclass(frozen=True)
class EaseOfMovementConfig(IndicatorConfig):
    period: int = 14

    def __post_init__(self) -> None:
        super().__post_init__()


class EaseOfMovementIndicator(TechnicalIndicator):
    """
    Ease of Movement (EMV).

    Measures how easily price moves relative to volume.

    Midpoint Move:
        Current Midpoint - Previous Midpoint

    Box Ratio:
        Volume / (High - Low)

    Raw EMV:
        Midpoint Move / Box Ratio

    Smoothed EMV:
        Simple moving average of Raw EMV.

    Outputs:
        emv
        emv_sma
    """

    def __init__(self, period: int = 14) -> None:
        self.config = EaseOfMovementConfig(period=period)

    @property
    def name(self) -> str:
        return f"ease_of_movement_{self.config.period}"

    def calculate(
        self,
        data: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        candles = require_candles(data)
        period = self.config.period

        if len(candles) < period + 1:
            raise ValueError(
                f"Ease of Movement requires at least {period + 1} candles"
            )

        raw_values: list[Decimal] = []

        for index in range(1, len(candles)):
            current = candles[index]
            previous = candles[index - 1]

            if current.volume < 0:
                raise ValueError(
                    f"Negative volume at candle index {index}"
                )

            current_midpoint = (
                current.high + current.low
            ) / Decimal("2")

            previous_midpoint = (
                previous.high + previous.low
            ) / Decimal("2")

            midpoint_move = current_midpoint - previous_midpoint

            price_range = current.high - current.low

            if price_range <= 0 or current.volume == 0:
                raw_emv = Decimal("0")
            else:
                box_ratio = current.volume / price_range

                if box_ratio == 0:
                    raw_emv = Decimal("0")
                else:
                    raw_emv = midpoint_move / box_ratio

            raw_values.append(raw_emv)

        results: list[IndicatorValue] = []

        parameters = (
            ("period", str(period)),
            ("smoothing", "SMA"),
        )

        # Raw EMV values
        for index, value in enumerate(raw_values):
            candle_index = index + 1

            results.append(
                IndicatorValue(
                    name="emv",
                    value=value,
                    timestamp=candles[candle_index].timestamp,
                    parameters=parameters,
                )
            )

        # Smoothed EMV values
        for index in range(period - 1, len(raw_values)):
            window = raw_values[index - period + 1:index + 1]

            smoothed_value = sum(
                window,
                Decimal("0"),
            ) / Decimal(period)

            candle_index = index + 1

            results.append(
                IndicatorValue(
                    name="emv_sma",
                    value=smoothed_value,
                    timestamp=candles[candle_index].timestamp,
                    parameters=parameters,
                )
            )

        results.sort(
            key=lambda item: (item.timestamp, item.name)
        )

        return results
