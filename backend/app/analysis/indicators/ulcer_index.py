
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    IndicatorConfig,
    TechnicalIndicator,
    require_candles,
)


class UlcerIndexIndicator(TechnicalIndicator):
    """Calculates the Ulcer Index over a rolling period."""

    name = "ulcer_index"

    def __init__(self, config: IndicatorConfig | None = None):
        self.config = config or IndicatorConfig(period=14)

        if self.config.period < 2:
            raise ValueError("Ulcer Index period must be at least 2.")

    def calculate(
        self,
        candles: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        period = self.config.period
        require_candles(candles, period)

        window = candles[-period:]
        highest_close = window[0].close
        squared_drawdowns: list[Decimal] = []

        for candle in window:
            highest_close = max(highest_close, candle.close)

            if highest_close <= 0:
                raise ValueError(
                    "Ulcer Index requires positive closing prices."
                )

            drawdown = (
                (candle.close - highest_close)
                / highest_close
            ) * Decimal("100")

            squared_drawdowns.append(drawdown * drawdown)

        mean_squared_drawdown = (
            sum(squared_drawdowns, Decimal("0"))
            / Decimal(period)
        )

        ulcer_index = Decimal(str(float(mean_squared_drawdown) ** 0.5))

        return [
            IndicatorValue(
                name="ulcer_index",
                value=ulcer_index,
                timestamp=candles[-1].timestamp,
                metadata={"period": period},
            )
        ]
      
