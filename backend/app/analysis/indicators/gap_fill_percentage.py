
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    IndicatorConfig,
    TechnicalIndicator,
    require_candles,
)


class GapFillPercentageIndicator(TechnicalIndicator):
    name = "GAP_FILL_PERCENTAGE"

    def __init__(self, config: IndicatorConfig | None = None):
        self.config = config or IndicatorConfig()

    def calculate(
        self,
        candles: Sequence[OHLCV],
    ) -> list[IndicatorValue]:

        require_candles(candles, 2)

        results: list[IndicatorValue] = []

        for index in range(1, len(candles)):
            previous_close = candles[index - 1].close
            current = candles[index]

            gap = current.open - previous_close
            gap_size = abs(gap)

            if gap_size == 0:
                percentage = Decimal("0")

            elif gap > 0:
                filled_amount = min(
                    max(current.open - current.low, Decimal("0")),
                    gap_size,
                )
                percentage = (
                    filled_amount / gap_size
                ) * Decimal("100")

            else:
                filled_amount = min(
                    max(current.high - current.open, Decimal("0")),
                    gap_size,
                )
                percentage = (
                    filled_amount / gap_size
                ) * Decimal("100")

            results.append(
                IndicatorValue(
                    name=self.name,
                    value=percentage,
                    timestamp=current.timestamp,
                )
            )

        return results
          
