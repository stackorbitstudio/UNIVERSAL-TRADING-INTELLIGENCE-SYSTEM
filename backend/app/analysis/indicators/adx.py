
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
class ADXConfig(IndicatorConfig):
    period: int = 14

    def __post_init__(self) -> None:
        super().__post_init__()


class ADXIndicator(TechnicalIndicator):
    """
    Average Directional Index using Wilder smoothing.

    Outputs:
        adx
        plus_di
        minus_di

    ADX measures trend strength, not trend direction.
    +DI and -DI provide directional information.
    """

    def __init__(self, period: int = 14) -> None:
        self.config = ADXConfig(period=period)

    @property
    def name(self) -> str:
        return f"adx_{self.config.period}"

    def calculate(
        self,
        data: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        candles = require_candles(data)
        period = self.config.period

        if len(candles) < (2 * period):
            raise ValueError(
                f"ADX requires at least {2 * period} candles"
            )

        true_ranges: list[Decimal] = []
        plus_movements: list[Decimal] = []
        minus_movements: list[Decimal] = []

        for index in range(1, len(candles)):
            current = candles[index]
            previous = candles[index - 1]

            upward_move = current.high - previous.high
            downward_move = previous.low - current.low

            plus_dm = (
                upward_move
                if upward_move > downward_move and upward_move > 0
                else Decimal("0")
            )

            minus_dm = (
                downward_move
                if downward_move > upward_move and downward_move > 0
                else Decimal("0")
            )

            true_range = max(
                current.high - current.low,
                abs(current.high - previous.close),
                abs(current.low - previous.close),
            )

            true_ranges.append(true_range)
            plus_movements.append(plus_dm)
            minus_movements.append(minus_dm)

        smoothed_tr = sum(
            true_ranges[:period],
            Decimal("0"),
        )
        smoothed_plus = sum(
            plus_movements[:period],
            Decimal("0"),
        )
        smoothed_minus = sum(
            minus_movements[:period],
            Decimal("0"),
        )

        dx_values: list[tuple[int, Decimal]] = []
        results: list[IndicatorValue] = []

        parameters = (
            ("period", str(period)),
            ("method", "wilder"),
        )

        for index in range(period, len(candles)):
            movement_index = index - 1

            if index > period:
                smoothed_tr = (
                    smoothed_tr
                    - (smoothed_tr / Decimal(period))
                    + true_ranges[movement_index]
                )

                smoothed_plus = (
                    smoothed_plus
                    - (smoothed_plus / Decimal(period))
                    + plus_movements[movement_index]
                )

                smoothed_minus = (
                    smoothed_minus
                    - (smoothed_minus / Decimal(period))
                    + minus_movements[movement_index]
                )

            if smoothed_tr == 0:
                plus_di = Decimal("0")
                minus_di = Decimal("0")
            else:
                plus_di = (
                    smoothed_plus / smoothed_tr
                ) * Decimal("100")

                minus_di = (
                    smoothed_minus / smoothed_tr
                ) * Decimal("100")

            di_sum = plus_di + minus_di

            if di_sum == 0:
                dx = Decimal("0")
            else:
                dx = (
                    abs(plus_di - minus_di)
                    / di_sum
                ) * Decimal("100")

            dx_values.append((index, dx))

            candle = candles[index]

            results.append(
                IndicatorValue(
                    name="plus_di",
                    value=plus_di,
                    timestamp=candle.timestamp,
                    parameters=parameters,
                )
            )

            results.append(
                IndicatorValue(
                    name="minus_di",
                    value=minus_di,
                    timestamp=candle.timestamp,
                    parameters=parameters,
                )
            )

        if len(dx_values) < period:
            raise ValueError(
                "Insufficient DX values to calculate ADX"
            )

        adx = sum(
            (value for _, value in dx_values[:period]),
            Decimal("0"),
        ) / Decimal(period)

        first_adx_index = dx_values[period - 1][0]

        results.append(
            IndicatorValue(
                name="adx",
                value=adx,
                timestamp=candles[first_adx_index].timestamp,
                parameters=parameters,
            )
        )

        for dx_index in range(period, len(dx_values)):
            candle_index, dx = dx_values[dx_index]

            adx = (
                (adx * Decimal(period - 1)) + dx
            ) / Decimal(period)

            results.append(
                IndicatorValue(
                    name="adx",
                    value=adx,
                    timestamp=candles[candle_index].timestamp,
                    parameters=parameters,
                )
            )

        results.sort(
            key=lambda item: (item.timestamp, item.name)
        )

        return results
        
