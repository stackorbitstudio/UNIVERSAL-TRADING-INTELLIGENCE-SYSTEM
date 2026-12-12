
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    IndicatorConfig,
    TechnicalIndicator,
    require_candles,
)


class CumulativeReturnConfig(IndicatorConfig):
    period: int = 20


class CumulativeReturnIndicator(TechnicalIndicator):
    name = "CUMULATIVE_RETURN"

    def __init__(
        self,
        config: CumulativeReturnConfig | None = None,
    ):
        self.config = config or CumulativeReturnConfig()

        if self.config.period < 1:
            raise ValueError(
                "Cumulative return period must be positive."
            )

    def calculate(
        self,
        candles: Sequence[OHLCV],
    ) -> list[IndicatorValue]:

        period = self.config.period
        require_candles(candles, period + 1)

        results: list[IndicatorValue] = []

        for index in range(period, len(candles)):
            start_price = candles[index - period].close
            end_price = candles[index].close

            if start_price == 0:
                continue

            cumulative_return = (
                (end_price - start_price)
                / abs(start_price)
            ) * Decimal("100")

            results.append(
                IndicatorValue(
                    name=self.name,
                    value=cumulative_return,
                    timestamp=candles[index].timestamp,
                )
            )

        return results
  
