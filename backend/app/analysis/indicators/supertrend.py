
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Sequence

from app.analysis.indicators.base import (
    IndicatorConfig,
    TechnicalIndicator,
    decimal_value,
    require_candles,
)
from app.analysis.models import IndicatorValue, OHLCV


@dataclass(frozen=True)
class SupertrendConfig(IndicatorConfig):
    period: int = 10
    multiplier: Decimal = Decimal("3")

    def __post_init__(self) -> None:
        super().__post_init__()

        multiplier = decimal_value(self.multiplier)

        if multiplier <= 0:
            raise ValueError("multiplier must be greater than zero")

        object.__setattr__(self, "multiplier", multiplier)


class SupertrendIndicator(TechnicalIndicator):
    """
    ATR-based Supertrend trend indicator.

    Outputs:
        supertrend
        supertrend_direction
        supertrend_upper_band
        supertrend_lower_band

    Direction:
        1  = Bullish
        -1 = Bearish
    """

    def __init__(
        self,
        period: int = 10,
        multiplier: Decimal = Decimal("3"),
    ) -> None:
        self.config = SupertrendConfig(
            period=period,
            multiplier=multiplier,
        )

    @property
    def name(self) -> str:
        return f"supertrend_{self.config.period}"

    def calculate(
        self,
        data: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        candles = require_candles(data)
        period = self.config.period
        multiplier = self.config.multiplier

        if len(candles) < period + 1:
            raise ValueError(
                f"Supertrend requires at least {period + 1} candles"
            )

        true_ranges: list[Decimal] = []

        for index in range(1, len(candles)):
            current = candles[index]
            previous = candles[index - 1]

            true_range = max(
                current.high - current.low,
                abs(current.high - previous.close),
                abs(current.low - previous.close),
            )

            true_ranges.append(true_range)

        atr = sum(
            true_ranges[:period],
            Decimal("0"),
        ) / Decimal(period)

        parameters = (
            ("period", str(period)),
            ("multiplier", str(multiplier)),
        )

        first_index = period

        first_candle = candles[first_index]
        first_midpoint = (
            first_candle.high + first_candle.low
        ) / Decimal("2")

        basic_upper = first_midpoint + multiplier * atr
        basic_lower = first_midpoint - multiplier * atr

        final_upper = basic_upper
        final_lower = basic_lower

        direction = -1
        supertrend = final_upper

        results: list[IndicatorValue] = []

        def add_value(
            name: str,
            value: Decimal,
            timestamp: object,
        ) -> None:
            results.append(
                IndicatorValue(
                    name=name,
                    value=value,
                    timestamp=timestamp,
                    parameters=parameters,
                )
            )

        add_value(
            "supertrend",
            supertrend,
            first_candle.timestamp,
        )
        add_value(
            "supertrend_direction",
            Decimal(direction),
            first_candle.timestamp,
        )
        add_value(
            "supertrend_upper_band",
            final_upper,
            first_candle.timestamp,
        )
        add_value(
            "supertrend_lower_band",
            final_lower,
            first_candle.timestamp,
        )

        for index in range(period + 1, len(candles)):
            candle = candles[index]
            previous_candle = candles[index - 1]

            true_range = true_ranges[index - 1]

            atr = (
                atr * Decimal(period - 1) + true_range
            ) / Decimal(period)

            midpoint = (
                candle.high + candle.low
            ) / Decimal("2")

            basic_upper = midpoint + multiplier * atr
            basic_lower = midpoint - multiplier * atr

            previous_upper = final_upper
            previous_lower = final_lower
            previous_direction = direction

            if (
                basic_upper < previous_upper
                or previous_candle.close > previous_upper
            ):
                final_upper = basic_upper
            else:
                final_upper = previous_upper

            if (
                basic_lower > previous_lower
                or previous_candle.close < previous_lower
            ):
                final_lower = basic_lower
            else:
                final_lower = previous_lower

            if previous_direction == -1:
                if candle.close > final_upper:
                    direction = 1
                else:
                    direction = -1
            else:
                if candle.close < final_lower:
                    direction = -1
                else:
                    direction = 1

            if direction == 1:
                supertrend = final_lower
            else:
                supertrend = final_upper

            add_value(
                "supertrend",
                supertrend,
                candle.timestamp,
            )
            add_value(
                "supertrend_direction",
                Decimal(direction),
                candle.timestamp,
            )
            add_value(
                "supertrend_upper_band",
                final_upper,
                candle.timestamp,
            )
            add_value(
                "supertrend_lower_band",
                final_lower,
                candle.timestamp,
            )

        return results
      
