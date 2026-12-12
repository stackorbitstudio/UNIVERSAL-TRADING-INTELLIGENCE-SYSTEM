
from dataclasses import dataclass
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    TechnicalIndicator,
    require_candles,
)


@dataclass(frozen=True)
class FairValueGapConfig:
    minimum_gap_percent: Decimal = Decimal("0")

    def __post_init__(self) -> None:
        if self.minimum_gap_percent < 0:
            raise ValueError(
                "minimum_gap_percent cannot be negative."
            )


class FairValueGapIndicator(TechnicalIndicator):
    """
    Detects three-candle Fair Value Gaps (FVG).

    Bullish FVG:
        Current candle low is above the high
        of the candle two positions earlier.

    Bearish FVG:
        Current candle high is below the low
        of the candle two positions earlier.

    Outputs:
        fvg_direction:
            1  = bullish FVG
           -1  = bearish FVG
            0  = no FVG

        fvg_upper:
            Upper boundary of the gap.

        fvg_lower:
            Lower boundary of the gap.

        fvg_size:
            Absolute gap size.

        fvg_size_percent:
            Gap size as a percentage of the
            previous reference candle close.
    """

    def __init__(
        self,
        minimum_gap_percent: Decimal = Decimal("0"),
    ) -> None:
        self.config = FairValueGapConfig(
            minimum_gap_percent=minimum_gap_percent,
        )

    @property
    def name(self) -> str:
        return "fair_value_gap"

    def calculate(
        self,
        data: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        require_candles(data, 3)

        results: list[IndicatorValue] = []

        parameters = (
            ("minimum_gap_percent", str(
                self.config.minimum_gap_percent
            )),
            ("pattern", "three_candle_fvg"),
        )

        for index in range(2, len(data)):
            first = data[index - 2]
            current = data[index]

            direction = Decimal("0")
            upper = Decimal("0")
            lower = Decimal("0")
            gap_size = Decimal("0")
            gap_percent = Decimal("0")

            reference_price = abs(first.close)

            if current.low > first.high:
                direction = Decimal("1")
                upper = current.low
                lower = first.high

            elif current.high < first.low:
                direction = Decimal("-1")
                upper = first.low
                lower = current.high

            if direction != 0:
                gap_size = upper - lower

                if reference_price > 0:
                    gap_percent = (
                        gap_size
                        / reference_price
                        * Decimal("100")
                    )

                if (
                    gap_percent
                    < self.config.minimum_gap_percent
                ):
                    direction = Decimal("0")
                    upper = Decimal("0")
                    lower = Decimal("0")
                    gap_size = Decimal("0")
                    gap_percent = Decimal("0")

            values = (
                ("fvg_direction", direction),
                ("fvg_upper", upper),
                ("fvg_lower", lower),
                ("fvg_size", gap_size),
                ("fvg_size_percent", gap_percent),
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
  
