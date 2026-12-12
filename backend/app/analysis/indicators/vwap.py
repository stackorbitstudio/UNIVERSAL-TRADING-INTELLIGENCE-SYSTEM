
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
class VWAPConfig(IndicatorConfig):
    period: int = 0

    def __post_init__(self) -> None:
        if self.period < 0:
            raise ValueError("period cannot be negative")


class VWAPIndicator(TechnicalIndicator):
    """
    Volume Weighted Average Price.

    Uses typical price:
        (High + Low + Close) / 3

    VWAP:
        Sum(Typical Price * Volume) / Sum(Volume)

    period = 0:
        Cumulative VWAP from the first supplied candle.

    period > 0:
        Rolling VWAP over the selected number of candles.

    Output:
        vwap
    """

    def __init__(self, period: int = 0) -> None:
        self.config = VWAPConfig(period=period)

    @property
    def name(self) -> str:
        if self.config.period == 0:
            return "vwap_cumulative"

        return f"vwap_{self.config.period}"

    def calculate(
        self,
        data: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        candles = require_candles(data)
        period = self.config.period

        if period > 0 and len(candles) < period:
            raise ValueError(
                f"VWAP requires at least {period} candles"
            )

        weighted_prices: list[Decimal] = []
        volumes: list[Decimal] = []

        for candle in candles:
            typical_price = (
                candle.high + candle.low + candle.close
            ) / Decimal("3")

            volume = candle.volume

            if volume < 0:
                raise ValueError("Volume cannot be negative")

            weighted_prices.append(typical_price * volume)
            volumes.append(volume)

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
                start_index = max(0, index - period + 1)

            total_weighted_price = sum(
                weighted_prices[start_index:index + 1],
                Decimal("0"),
            )

            total_volume = sum(
                volumes[start_index:index + 1],
                Decimal("0"),
            )

            if total_volume == 0:
                continue

            vwap_value = total_weighted_price / total_volume

            results.append(
                IndicatorValue(
                    name="vwap",
                    value=vwap_value,
                    timestamp=candle.timestamp,
                    parameters=parameters,
                )
            )

        return results
          
