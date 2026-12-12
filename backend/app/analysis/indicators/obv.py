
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
class OBVConfig(IndicatorConfig):
    period: int = 0

    def __post_init__(self) -> None:
        if self.period < 0:
            raise ValueError("period cannot be negative")


class OBVIndicator(TechnicalIndicator):
    """
    On-Balance Volume indicator.

    OBV rules:
        Close > Previous Close: Add current volume.
        Close < Previous Close: Subtract current volume.
        Close = Previous Close: Keep OBV unchanged.

    period = 0:
        Calculate cumulative OBV.

    period > 0:
        Calculate OBV using a rolling window of price changes.

    Output:
        obv
    """

    def __init__(self, period: int = 0) -> None:
        self.config = OBVConfig(period=period)

    @property
    def name(self) -> str:
        if self.config.period == 0:
            return "obv_cumulative"

        return f"obv_{self.config.period}"

    def calculate(
        self,
        data: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        candles = require_candles(data)
        period = self.config.period

        if period > 0 and len(candles) < period + 1:
            raise ValueError(
                f"Rolling OBV requires at least {period + 1} candles"
            )

        signed_volumes: list[Decimal] = []

        for index, candle in enumerate(candles):
            if candle.volume < 0:
                raise ValueError("Volume cannot be negative")

            if index == 0:
                signed_volumes.append(Decimal("0"))
                continue

            previous_close = candles[index - 1].close

            if candle.close > previous_close:
                signed_volume = candle.volume
            elif candle.close < previous_close:
                signed_volume = -candle.volume
            else:
                signed_volume = Decimal("0")

            signed_volumes.append(signed_volume)

        results: list[IndicatorValue] = []

        parameters = (
            ("period", str(period)),
            (
                "method",
                "cumulative" if period == 0 else "rolling",
            ),
        )

        for index, candle in enumerate(candles):
            if period == 0:
                start_index = 0
            else:
                start_index = max(1, index - period + 1)

            obv_value = sum(
                signed_volumes[start_index:index + 1],
                Decimal("0"),
            )

            results.append(
                IndicatorValue(
                    name="obv",
                    value=obv_value,
                    timestamp=candle.timestamp,
                    parameters=parameters,
                )
            )

        return results
  
