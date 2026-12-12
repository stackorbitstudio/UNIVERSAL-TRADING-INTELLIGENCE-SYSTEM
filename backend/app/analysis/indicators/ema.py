
"""Exponential Moving Average technical indicator."""

from decimal import Decimal

from app.analysis.indicators.base import (
    IndicatorConfig,
    TechnicalIndicator,
)
from app.analysis.models import AnalysisInput, IndicatorValue


class EMAIndicator(TechnicalIndicator):
    """Calculate Exponential Moving Average."""

    def __init__(self, period: int = 20) -> None:
        self.config = IndicatorConfig(period=period)

    @property
    def name(self) -> str:
        return f"ema_{self.config.period}"

    def calculate(
        self,
        data: AnalysisInput,
    ) -> list[IndicatorValue]:
        """Calculate EMA values using an SMA initial seed."""

        period = self.config.period

        self.require_candles(data, period)

        multiplier = Decimal("2") / Decimal(period + 1)

        closing_prices = [
            candle.close for candle in data.candles
        ]

        initial_average = (
            sum(closing_prices[:period], Decimal("0"))
            / Decimal(period)
        )

        ema = initial_average

        results: list[IndicatorValue] = []

        first_timestamp = data.candles[period - 1].timestamp

        results.append(
            IndicatorValue(
                name=self.name,
                value=ema,
                timestamp=first_timestamp,
                parameters=(
                    ("period", str(period)),
                    ("method", "sma_seeded"),
                ),
            )
        )

        for index in range(period, len(closing_prices)):
            price = closing_prices[index]

            ema = (
                (price - ema) * multiplier
            ) + ema

            results.append(
                IndicatorValue(
                    name=self.name,
                    value=ema,
                    timestamp=data.candles[index].timestamp,
                    parameters=(
                        ("period", str(period)),
                        ("method", "sma_seeded"),
                    ),
                )
            )

        return results
  
