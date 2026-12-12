
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    IndicatorConfig,
    TechnicalIndicator,
    require_candles,
)


class GapDirectionIndicator(TechnicalIndicator):
    name = "GAP_DIRECTION"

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
            current_open = candles[index].open

            if current_open > previous_close:
                direction = Decimal("1")
            elif current_open < previous_close:
                direction = Decimal("-1")
            else:
                direction = Decimal("0")

            results.append(
                IndicatorValue(
                    name=self.name,
                    value=direction,
                    timestamp=candles[index].timestamp,
                )
            )

        return results
                        
