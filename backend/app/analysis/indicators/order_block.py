
from dataclasses import dataclass
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    TechnicalIndicator,
    require_candles,
)


@dataclass(frozen=True)
class OrderBlockConfig:
    lookback: int = 20
    displacement_percent: Decimal = Decimal("0.5")
    minimum_body_percent: Decimal = Decimal("0")

    def __post_init__(self) -> None:
        if self.lookback < 2:
            raise ValueError("Lookback must be at least 2.")

        if self.displacement_percent < 0:
            raise ValueError(
                "Displacement percent cannot be negative."
            )

        if self.minimum_body_percent < 0:
            raise ValueError(
                "Minimum body percent cannot be negative."
            )


class OrderBlockIndicator(TechnicalIndicator):
    """
    Detects potential bullish and bearish order blocks.

    Bullish order block:
        The most recent bearish candle before a bullish
        displacement move that closes above the previous
        lookback high.

    Bearish order block:
        The most recent bullish candle before a bearish
        displacement move that closes below the previous
        lookback low.

    Outputs:
        order_block_direction:
            1  = bullish order block
           -1  = bearish order block
            0  = no new order block

        order_block_upper:
            Upper boundary of the detected candle.

        order_block_lower:
            Lower boundary of the detected candle.

        order_block_midpoint:
            Midpoint of the detected order block.

        order_block_candle_index:
            Index of the source candle in the supplied data.
    """

    def __init__(
        self,
        lookback: int = 20,
        displacement_percent: Decimal = Decimal("0.5"),
        minimum_body_percent: Decimal = Decimal("0"),
    ) -> None:
        self.config = OrderBlockConfig(
            lookback=lookback,
            displacement_percent=displacement_percent,
            minimum_body_percent=minimum_body_percent,
        )

    @property
    def name(self) -> str:
        return f"order_block_{self.config.lookback}"

    def calculate(
        self,
        data: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        require_candles(data, self.config.lookback + 2)

        results: list[IndicatorValue] = []

        parameters = (
            ("lookback", str(self.config.lookback)),
            (
                "displacement_percent",
                str(self.config.displacement_percent),
            ),
            (
                "minimum_body_percent",
                str(self.config.minimum_body_percent),
            ),
            ("method", "displacement_and_last_opposite_candle"),
        )

        for index in range(self.config.lookback, len(data)):
            current = data[index]

            direction = Decimal("0")
            upper = Decimal("0")
            lower = Decimal("0")
            midpoint = Decimal("0")
            source_index = Decimal("-1")

            previous_window = data[
                index - self.config.lookback:index
            ]

            previous_high = max(
                candle.high for candle in previous_window
            )

            previous_low = min(
                candle.low for candle in previous_window
            )

            reference_price = abs(data[index - 1].close)

            if reference_price == 0:
                continue

            bullish_displacement = (
                current.close > previous_high
                and current.close > current.open
                and (
                    (current.close - previous_high)
                    / reference_price
                    * Decimal("100")
                ) >= self.config.displacement_percent
            )

            bearish_displacement = (
                current.close < previous_low
                and current.close < current.open
                and (
                    (previous_low - current.close)
                    / reference_price
                    * Decimal("100")
                ) >= self.config.displacement_percent
            )

            if bullish_displacement:
                for candidate_index in range(index - 1, index - self.config.lookback - 1, -1):
                    candidate = data[candidate_index]

                    if candidate.close < candidate.open:
                        candidate_range = candidate.high - candidate.low

                        if candidate_range <= 0:
                            continue

                        body_percent = (
                            abs(candidate.close - candidate.open)
                            / candidate_range
                            * Decimal("100")
                        )

                        if body_percent < self.config.minimum_body_percent:
                            continue

                        direction = Decimal("1")
                        upper = candidate.high
                        lower = candidate.low
                        midpoint = (
                            candidate.high + candidate.low
                        ) / Decimal("2")
                        source_index = Decimal(candidate_index)
                        break

            elif bearish_displacement:
                for candidate_index in range(index - 1, index - self.config.lookback - 1, -1):
                    candidate = data[candidate_index]

                    if candidate.close > candidate.open:
                        candidate_range = candidate.high - candidate.low

                        if candidate_range <= 0:
                            continue

                        body_percent = (
                            abs(candidate.close - candidate.open)
                            / candidate_range
                            * Decimal("100")
                        )

                        if body_percent < self.config.minimum_body_percent:
                            continue

                        direction = Decimal("-1")
                        upper = candidate.high
                        lower = candidate.low
                        midpoint = (
                            candidate.high + candidate.low
                        ) / Decimal("2")
                        source_index = Decimal(candidate_index)
                        break

            values = (
                ("order_block_direction", direction),
                ("order_block_upper", upper),
                ("order_block_lower", lower),
                ("order_block_midpoint", midpoint),
                ("order_block_candle_index", source_index),
            )

            for name, value in values:
                results.append(
                    IndicatorValue(
                        name=name,
                        value=value,
                        timestamp=current.timestamp,
                        parameters=parameters,
                    )
                )

        return results
      
