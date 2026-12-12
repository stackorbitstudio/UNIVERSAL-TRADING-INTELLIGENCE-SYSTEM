
from dataclasses import dataclass
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    TechnicalIndicator,
    require_candles,
)


@dataclass(frozen=True)
class MarketStructureConfig:
    left_bars: int = 3
    right_bars: int = 3

    def __post_init__(self) -> None:
        if self.left_bars < 1:
            raise ValueError("left_bars must be positive.")

        if self.right_bars < 1:
            raise ValueError("right_bars must be positive.")


class MarketStructureIndicator(TechnicalIndicator):
    """
    Detects Break of Structure (BOS) and
    Change of Character (CHOCH).

    Event direction:
        1  = bullish event
       -1  = bearish event
        0  = no event

    Event type:
        1  = BOS
       -1  = CHOCH
        0  = no event

    A bullish break occurs when candle close moves above
    the latest confirmed swing high.

    A bearish break occurs when candle close moves below
    the latest confirmed swing low.

    The first break establishes the initial direction.
    """

    def __init__(
        self,
        left_bars: int = 3,
        right_bars: int = 3,
    ) -> None:
        self.config = MarketStructureConfig(
            left_bars=left_bars,
            right_bars=right_bars,
        )

    @property
    def name(self) -> str:
        return (
            f"market_structure_"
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

        last_broken_high: Decimal | None = None
        last_broken_low: Decimal | None = None

        market_direction = 0

        parameters = (
            ("left_bars", str(self.config.left_bars)),
            ("right_bars", str(self.config.right_bars)),
            ("confirmation", "candle_close"),
        )

        for index, candle in enumerate(data):
            event_direction = Decimal("0")
            event_type = Decimal("0")
            broken_level = Decimal("0")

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

            bullish_break = (
                latest_swing_high is not None
                and candle.close > latest_swing_high
                and (
                    last_broken_high is None
                    or latest_swing_high != last_broken_high
                )
            )

            bearish_break = (
                latest_swing_low is not None
                and candle.close < latest_swing_low
                and (
                    last_broken_low is None
                    or latest_swing_low != last_broken_low
                )
            )

            if bullish_break and not bearish_break:
                broken_level = latest_swing_high
                last_broken_high = latest_swing_high

                event_direction = Decimal("1")

                if market_direction == -1:
                    event_type = Decimal("-1")
                else:
                    event_type = Decimal("1")

                market_direction = 1

            elif bearish_break and not bullish_break:
                broken_level = latest_swing_low
                last_broken_low = latest_swing_low

                event_direction = Decimal("-1")

                if market_direction == 1:
                    event_type = Decimal("-1")
                else:
                    event_type = Decimal("1")

                market_direction = -1

            values = (
                ("bos_choch_direction", event_direction),
                ("bos_choch_type", event_type),
                ("broken_structure_level", broken_level),
                (
                    "market_structure_trend",
                    Decimal(market_direction),
                ),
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
          
