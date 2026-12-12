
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
class WilliamsRConfig(IndicatorConfig):
    period: int = 14

    def __post_init__(self) -> None:
        super().__post_init__()


class WilliamsRIndicator(TechnicalIndicator):
    """
    Williams %R momentum indicator.

    Formula:
        %R = ((Highest High - Current Close)
              / (Highest High - Lowest Low)) * -100

    Values range from -100 to 0.

    Output:
        williams_r
    """

    def __init__(self, period: int = 14) -> None:
        self.config = WilliamsRConfig(period=period)

    @property
    def name(self) -> str:
        return f"williams_r_{self.config.period}"

    def calculate(
        self,
        data: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        candles = require_candles(data)
        period = self.config.period

        if len(candles) < period:
            raise ValueError(
                f"Williams %R requires at least {period} candles"
            )

        results: list[IndicatorValue] = []

        parameters = (
            ("period", str(period)),
        )

        for index in range(period - 1, len(candles)):
            window = candles[index - period + 1:index + 1]

            highest_high = max(
                candle.high for candle in window
            )

            lowest_low = min(
                candle.low for candle in window
            )

            current_close = candles[index].close

            price_range = highest_high - lowest_low

            if price_range == 0:
                williams_value = Decimal("-50")
            else:
                williams_value = (
                    (highest_high - current_close)
                    / price_range
                ) * Decimal("-100")

            results.append(
                IndicatorValue(
                    name="williams_r",
                    value=williams_value,
                    timestamp=candles[index].timestamp,
                    parameters=parameters,
                )
            )

        return results
                         
