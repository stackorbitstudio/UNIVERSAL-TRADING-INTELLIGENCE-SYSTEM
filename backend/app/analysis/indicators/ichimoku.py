
from dataclasses import dataclass
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    TechnicalIndicator,
    decimal_value,
    require_candles,
)


@dataclass(frozen=True)
class IchimokuConfig:
    conversion_period: int = 9
    base_period: int = 26
    leading_span_b_period: int = 52
    displacement: int = 26

    def __post_init__(self) -> None:
        if self.conversion_period <= 0:
            raise ValueError("Conversion period must be positive.")
        if self.base_period <= 0:
            raise ValueError("Base period must be positive.")
        if self.leading_span_b_period <= 0:
            raise ValueError("Leading Span B period must be positive.")
        if self.displacement < 0:
            raise ValueError("Displacement cannot be negative.")


class IchimokuIndicator(TechnicalIndicator):
    """
    Ichimoku Cloud indicator.

    Calculates:
    - Conversion Line (Tenkan-sen)
    - Base Line (Kijun-sen)
    - Leading Span A (Senkou Span A)
    - Leading Span B (Senkou Span B)
    - Lagging Span (Chikou Span)

    Values are aligned to the current candle timestamp.
    Cloud displacement is included in parameters but values
    are not shifted into future timestamps.
    """

    def __init__(
        self,
        conversion_period: int = 9,
        base_period: int = 26,
        leading_span_b_period: int = 52,
        displacement: int = 26,
    ) -> None:
        self.config = IchimokuConfig(
            conversion_period=conversion_period,
            base_period=base_period,
            leading_span_b_period=leading_span_b_period,
            displacement=displacement,
        )

    @property
    def name(self) -> str:
        return (
            f"ichimoku_"
            f"{self.config.conversion_period}_"
            f"{self.config.base_period}_"
            f"{self.config.leading_span_b_period}"
        )

    @staticmethod
    def _midpoint(
        candles: Sequence[OHLCV],
        period: int,
        index: int,
    ) -> Decimal:
        window = candles[index - period + 1:index + 1]

        highest_high = max(candle.high for candle in window)
        lowest_low = min(candle.low for candle in window)

        return (highest_high + lowest_low) / Decimal("2")

    def calculate(
        self,
        data: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        required = max(
            self.config.conversion_period,
            self.config.base_period,
            self.config.leading_span_b_period,
        )

        require_candles(data, required)

        results: list[IndicatorValue] = []

        for index in range(required - 1, len(data)):
            conversion_line = self._midpoint(
                data,
                self.config.conversion_period,
                index,
            )

            base_line = self._midpoint(
                data,
                self.config.base_period,
                index,
            )

            leading_span_a = (
                conversion_line + base_line
            ) / Decimal("2")

            leading_span_b = self._midpoint(
                data,
                self.config.leading_span_b_period,
                index,
            )

            lagging_span = data[index].close

            timestamp = data[index].timestamp

            parameters = (
                ("conversion_period", str(self.config.conversion_period)),
                ("base_period", str(self.config.base_period)),
                (
                    "leading_span_b_period",
                    str(self.config.leading_span_b_period),
                ),
                ("displacement", str(self.config.displacement)),
            )

            values = (
                ("ichimoku_conversion_line", conversion_line),
                ("ichimoku_base_line", base_line),
                ("ichimoku_leading_span_a", leading_span_a),
                ("ichimoku_leading_span_b", leading_span_b),
                ("ichimoku_lagging_span", lagging_span),
            )

            for name, value in values:
                results.append(
                    IndicatorValue(
                        name=name,
                        value=value,
                        timestamp=timestamp,
                        parameters=parameters,
                    )
                )

        return results
  
