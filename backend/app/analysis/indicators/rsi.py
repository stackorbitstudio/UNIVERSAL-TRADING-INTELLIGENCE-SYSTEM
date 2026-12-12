
"""Relative Strength Index technical indicator."""

from decimal import Decimal

from app.analysis.indicators.base import (
    IndicatorConfig,
    TechnicalIndicator,
)
from app.analysis.models import AnalysisInput, IndicatorValue


class RSIIndicator(TechnicalIndicator):
    """Calculate RSI using Wilder's smoothing method."""

    def __init__(self, period: int = 14) -> None:
        self.config = IndicatorConfig(period=period)

    @property
    def name(self) -> str:
        return f"rsi_{self.config.period}"

    def calculate(
        self,
        data: AnalysisInput,
    ) -> list[IndicatorValue]:
        """Calculate RSI values using Wilder smoothing."""

        period = self.config.period

        self.require_candles(data, period + 1)

        closes = [
            candle.close for candle in data.candles
        ]

        gains: list[Decimal] = []
        losses: list[Decimal] = []

        for previous, current in zip(closes, closes[1:]):
            change = current - previous

            gains.append(max(change, Decimal("0")))
            losses.append(max(-change, Decimal("0")))

        average_gain = (
            sum(gains[:period], Decimal("0"))
            / Decimal(period)
        )

        average_loss = (
            sum(losses[:period], Decimal("0"))
            / Decimal(period)
        )

        results: list[IndicatorValue] = []

        def calculate_rsi(
            gain: Decimal,
            loss: Decimal,
        ) -> Decimal:
            if loss == 0:
                if gain == 0:
                    return Decimal("50")
                return Decimal("100")

            relative_strength = gain / loss

            return (
                Decimal("100")
                - (
                    Decimal("100")
                    / (Decimal("1") + relative_strength)
                )
            )

        results.append(
            IndicatorValue(
                name=self.name,
                value=calculate_rsi(
                    average_gain,
                    average_loss,
                ),
                timestamp=data.candles[period].timestamp,
                parameters=(
                    ("period", str(period)),
                    ("method", "wilder"),
                ),
            )
        )

        for index in range(period, len(gains)):
            average_gain = (
                average_gain * Decimal(period - 1)
                + gains[index]
            ) / Decimal(period)

            average_loss = (
                average_loss * Decimal(period - 1)
                + losses[index]
            ) / Decimal(period)

            results.append(
                IndicatorValue(
                    name=self.name,
                    value=calculate_rsi(
                        average_gain,
                        average_loss,
                    ),
                    timestamp=data.candles[index + 1].timestamp,
                    parameters=(
                        ("period", str(period)),
                        ("method", "wilder"),
                    ),
                )
            )

        return results
      
