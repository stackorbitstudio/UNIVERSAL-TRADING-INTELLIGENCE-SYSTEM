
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
class ADLConfig(IndicatorConfig):
    period: int = 0

    def __post_init__(self) -> None:
        if self.period < 0:
            raise ValueError("period cannot be negative")


class ADLIndicator(TechnicalIndicator):
    """
    Accumulation/Distribution Line.

    Money Flow Multiplier:
        ((Close - Low) - (High - Close)) / (High - Low)

    Money Flow Volume:
        Money Flow Multiplier * Volume

    ADL:
        Cumulative sum of Money Flow Volume.

    period = 0:
        Cumulative ADL.

    period > 0:
        Rolling ADL over the selected number of candles.

    Output:
        adl
    """

    def __init__(self, period: int = 0) -> None:
        self.config = ADLConfig(period=period)

    @property
    def name(self) -> str:
        if self.config.period == 0:
            return "adl_cumulative"

        return f"adl_{self.config.period}"

    def calculate(
        self,
        data: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        candles = require_candles(data)
        period = self.config.period

        if period > 0 and len(candles) < period:
            raise ValueError(
                f"ADL requires at least {period} candles"
            )

        money_flow_volumes: list[Decimal] = []

        for index, candle in enumerate(candles):
            if candle.volume < 0:
                raise ValueError(
                    f"Negative volume at candle index {index}"
                )

            candle_range = candle.high - candle.low

            if candle_range == 0:
                multiplier = Decimal("0")
            else:
                multiplier = (
                    (candle.close - candle.low)
                    - (candle.high - candle.close)
                ) / candle_range

            money_flow_volume = multiplier * candle.volume
            money_flow_volumes.append(money_flow_volume)

        results: list[IndicatorValue] = []

        parameters = (
            ("period", str(period)),
            (
                "method",
                "cumulative" if period == 0 else "rolling",
            ),
        )

        for index, candle in enumerate(candles):
            start_index = (
                0 if period == 0
                else max(0, index - period + 1)
            )

            adl_value = sum(
                money_flow_volumes[start_index:index + 1],
                Decimal("0"),
            )

            results.append(
                IndicatorValue(
                    name="adl",
                    value=adl_value,
                    timestamp=candle.timestamp,
                    parameters=parameters,
                )
            )

        return results
  
