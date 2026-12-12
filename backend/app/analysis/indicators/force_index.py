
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
class ForceIndexConfig(IndicatorConfig):
    period: int = 13

    def __post_init__(self) -> None:
        super().__post_init__()


class ForceIndexIndicator(TechnicalIndicator):
    """
    Force Index measures the strength behind price movements.

    Raw Force Index:
        (Current Close - Previous Close) * Current Volume

    Smoothed Force Index:
        EMA of Raw Force Index.

    Output:
        force_index
    """

    def __init__(self, period: int = 13) -> None:
        self.config = ForceIndexConfig(period=period)

    @property
    def name(self) -> str:
        return f"force_index_{self.config.period}"

    def calculate(
        self,
        data: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        candles = require_candles(data)
        period = self.config.period

        if len(candles) < period + 1:
            raise ValueError(
                f"Force Index requires at least {period + 1} candles"
            )

        raw_values: list[Decimal] = []

        for index in range(1, len(candles)):
            candle = candles[index]

            if candle.volume < 0:
                raise ValueError(
                    f"Negative volume at candle index {index}"
                )

            force = (
                candle.close - candles[index - 1].close
            ) * candle.volume

            raw_values.append(force)

        if len(raw_values) < period:
            raise ValueError(
                "Insufficient values to calculate Force Index"
            )

        smoothed = sum(
            raw_values[:period],
            Decimal("0"),
        ) / Decimal(period)

        multiplier = Decimal("2") / Decimal(period + 1)

        parameters = (
            ("period", str(period)),
            ("smoothing", "EMA"),
        )

        results: list[IndicatorValue] = []

        first_candle_index = period

        results.append(
            IndicatorValue(
                name="force_index",
                value=smoothed,
                timestamp=candles[first_candle_index].timestamp,
                parameters=parameters,
            )
        )

        for index in range(period, len(raw_values)):
            smoothed = (
                (raw_values[index] - smoothed) * multiplier
            ) + smoothed

            candle_index = index + 1

            results.append(
                IndicatorValue(
                    name="force_index",
                    value=smoothed,
                    timestamp=candles[candle_index].timestamp,
                    parameters=parameters,
                )
            )

        return results
  
