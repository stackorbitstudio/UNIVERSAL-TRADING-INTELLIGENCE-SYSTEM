
from dataclasses import dataclass
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    TechnicalIndicator,
    require_candles,
)


@dataclass(frozen=True)
class LiquiditySweepConfig:
    left_bars: int = 3
    right_bars: int = 3
    minimum_wick_percent: Decimal = Decimal("0")

    def __post_init__(self) -> None:
        if self.left_bars < 1:
            raise ValueError("left_bars must be positive.")

        if self.right_bars < 1:
            raise ValueError("right_bars must be positive.")

        if self.minimum_wick_percent < 0:
            raise ValueError(
                "minimum_wick_percent cannot be negative."
            )


class LiquiditySweepIndicator(TechnicalIndicator):
    """
    Detects potential liquidity sweeps around confirmed
    swing highs and swing lows.

    Bearish sweep:
        Price moves above a confirmed swing high,
        then closes below that level.

    Bullish sweep:
        Price moves below a confirmed swing low,
        then closes above that level.

    Outputs:
        liquidity_sweep_direction:
            1  = bullish sweep
           -1  = bearish sweep
            0  = no sweep

        liquidity_sweep_level:
            The swept swing level.

        liquidity_sweep_wick_percent:
            Wick size relative to candle range, in percent.
    """

    def __init__(
        self,
        left_bars: int = 3,
        right_bars: int = 3,
        minimum_wick_percent: Decimal = Decimal("0"),
    ) -> None:
        self.config = LiquiditySweepConfig(
            left_bars=left_bars,
            right_bars=right_bars,
            minimum_wick_percent=minimum_wick_percent,
        )

    @property
    def name(self) -> str:
        return (
            f"liquidity_sweep_"
            f"{self.config.left_bars}_"
            f"{self.config.right_bars}"
        )

    def calculate(
        self,
        data: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        required = (
            self.config.left_bars
            + self.config.right_bars
            + 2
        )

        require_candles(data, required)

        results: list[IndicatorValue] = []

        latest_swing_high: Decimal | None = None
        latest_swing_low: Decimal | None = None

        swept_highs: set[Decimal] = set()
        swept_lows: set[Decimal] = set()

        parameters = (
            ("left_bars", str(self.config.left_bars)),
            ("right_bars", str(self.config.right_bars)),
            (
                "minimum_wick_percent",
                str(self.config.minimum_wick_percent),
            ),
        )

        for index, candle in enumerate(data):
            direction = Decimal("0")
            swept_level = Decimal("0")
            wick_percent = Decimal("0")

            pivot_index = index - self.config.right_bars

            if pivot_index >= self.config.left_bars:
                start = pivot_index - self.config.left_bars
                end = pivot_index + self.config.right_bars + 1

                pivot = data[pivot_index]

                left = data[start:pivot_index]
                right = data[pivot_index + 1:end]

                is_swing_high = all(
                    pivot.high > item.high
                    for item in (*left, *right)
                )

                is_swing_low = all(
                    pivot.low < item.low
                    for item in (*left, *right)
                )

                if is_swing_high:
                    latest_swing_high = pivot.high

                if is_swing_low:
                    latest_swing_low = pivot.low

            candle_range = candle.high - candle.low

            if candle_range > 0:
                upper_wick = candle.high - max(
                    candle.open,
                    candle.close,
                )

                lower_wick = min(
                    candle.open,
                    candle.close,
                ) - candle.low

                bearish_wick_percent = (
                    upper_wick
                    / candle_range
                    * Decimal("100")
                )

                bullish_wick_percent = (
                    lower_wick
                    / candle_range
                    * Decimal("100")
                )

                bearish_sweep = (
                    latest_swing_high is not None
                    and candle.high > latest_swing_high
                    and candle.close < latest_swing_high
                    and latest_swing_high not in swept_highs
                    and bearish_wick_percent
                    >= self.config.minimum_wick_percent
                )

                bullish_sweep = (
                    latest_swing_low is not None
                    and candle.low < latest_swing_low
                    and candle.close > latest_swing_low
                    and latest_swing_low not in swept_lows
                    and bullish_wick_percent
                    >= self.config.minimum_wick_percent
                )

                if bearish_sweep and not bullish_sweep:
                    direction = Decimal("-1")
                    swept_level = latest_swing_high
                    wick_percent = bearish_wick_percent
                    swept_highs.add(latest_swing_high)

                elif bullish_sweep and not bearish_sweep:
                    direction = Decimal("1")
                    swept_level = latest_swing_low
                    wick_percent = bullish_wick_percent
                    swept_lows.add(latest_swing_low)

            values = (
                ("liquidity_sweep_direction", direction),
                ("liquidity_sweep_level", swept_level),
                ("liquidity_sweep_wick_percent", wick_percent),
            )

            for name, value in values:
                results.append(
                    IndicatorValue(
                        name=name,
                        value=value,
                        timestamp=candle.timestamp,
                        parameters=parameters,
                    )
                )

        return results
          
