
"""Average True Range technical indicator."""

from decimal import Decimal

from app.analysis.indicators.base import (
    IndicatorConfig,
    TechnicalIndicator,
)
from app.analysis.models import AnalysisInput, IndicatorValue


class ATRIndicator(TechnicalIndicator):
    """Calculate Average True Range using Wilder smoothing."""

    def __init__(self, period: int = 14) -> None:
        self.config = IndicatorConfig(period=period)

    @property
    def name(self) -> str:
        return f"atr_{self.config.period}"

    def calculate(
        self,
        data: AnalysisInput,
    ) -> list[IndicatorValue]:
        """Calculate ATR values from OHLC candles."""

        period = self.config.period
        self.require_candles(data, period + 1)

        candles = data.candles
        true_ranges: list[Decimal] = []

        for index in range(1, len(candles)):
            current = candles[index]
            previous = candles[index - 1]

            high_low = current.high - current.low
            high_previous_close = abs(
                current.high - previous.close
            )
            low_previous_close = abs(
                current.low - previous.close
            )

            true_range = max(
                high_low,
                high_previous_close,
                low_previous_close,
            )

            true_ranges.append(true_range)

        initial_atr = (
            sum(true_ranges[:period], Decimal("0"))
            / Decimal(period)
        )

        results: list[IndicatorValue] = []

        results.append(
            IndicatorValue(
                name=self.name,
                value=initial_atr,
                timestamp=candles[period].timestamp,
                parameters=(
                    ("period", str(period)),
                    ("method", "wilder"),
                ),
            )
        )

        atr = initial_atr

        for index in range(period, len(true_ranges)):
            atr = (
                atr * Decimal(period - 1)
                + true_ranges[index]
            ) / Decimal(period)

            results.append(
                IndicatorValue(
                    name=self.name,
                    value=atr,
                    timestamp=candles[index + 1].timestamp,
                    parameters=(
                        ("period", str(period)),
                        ("method", "wilder"),
                    ),
                )
            )

        return results
      
