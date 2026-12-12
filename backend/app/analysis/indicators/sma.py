
"""Simple Moving Average technical indicator."""

from decimal import Decimal

from app.analysis.indicators.base import (
    IndicatorConfig,
    TechnicalIndicator,
)
from app.analysis.models import AnalysisInput, IndicatorValue


class SMAIndicator(TechnicalIndicator):
    """Calculate Simple Moving Average."""

    def __init__(self, period: int = 20) -> None:
        self.config = IndicatorConfig(period=period)

    @property
    def name(self) -> str:
        return f"sma_{self.config.period}"

    def calculate(
        self,
        data: AnalysisInput,
    ) -> list[IndicatorValue]:
        """Calculate rolling SMA values from closing prices."""

        period = self.config.period

        self.require_candles(data, period)

        closing_prices = [
            candle.close for candle in data.candles
        ]

        results: list[IndicatorValue] = []
        rolling_sum = sum(
            closing_prices[:period],
            Decimal("0"),
        )

        for index in range(period - 1, len(closing_prices)):
            if index >= period:
                rolling_sum += closing_prices[index]
                rolling_sum -= closing_prices[index - period]

            average = rolling_sum / Decimal(period)

            results.append(
                IndicatorValue(
                    name=self.name,
                    value=average,
                    timestamp=data.candles[index].timestamp,
                    parameters=(
                        ("period", str(period)),
                        ("method", "simple_moving_average"),
                    ),
                )
            )

        return results
      
