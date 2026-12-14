
from dataclasses import dataclass
from decimal import Decimal
from typing import Sequence

from app.analysis.indicators.base import (
    IndicatorConfig,
    TechnicalIndicator,
    require_candles,
)
from app.analysis.models import OHLCV, IndicatorValue


@dataclass(frozen=True)
class RollingVolatilityTrendConfig(IndicatorConfig):
    period: int = 10

    def __post_init__(self) -> None:
        if self.period < 2:
            raise ValueError("Period must be at least 2.")


class RollingVolatilityTrendIndicator(TechnicalIndicator):
    """Measures the linear trend in rolling return volatility."""

    name = "rolling_volatility_trend"

    def __init__(
        self,
        config: RollingVolatilityTrendConfig | None = None,
    ) -> None:
        self.config = config or RollingVolatilityTrendConfig()

    @staticmethod
    def _volatility(values: list[Decimal]) -> Decimal:
        mean = sum(values, Decimal("0")) / Decimal(len(values))
        variance = sum(
            (value - mean) ** 2 for value in values
        ) / Decimal(len(values))
        return variance.sqrt()

    @staticmethod
    def _slope(values: list[Decimal]) -> Decimal:
        count = Decimal(len(values))
        x_mean = (count - Decimal("1")) / Decimal("2")
        y_mean = sum(values, Decimal("0")) / count

        numerator = sum(
            (Decimal(index) - x_mean) * (value - y_mean)
            for index, value in enumerate(values)
        )

        denominator = sum(
            (Decimal(index) - x_mean) ** 2
            for index in range(len(values))
        )

        if denominator == 0:
            return Decimal("0")

        return numerator / denominator

    def calculate(
        self,
        candles: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        require_candles(candles)

        period = self.config.period
        returns: list[Decimal] = []

        for index in range(1, len(candles)):
            previous = candles[index - 1].close
            current = candles[index].close

            if previous <= 0:
                returns.append(Decimal("0"))
            else:
                returns.append((current - previous) / previous)

        volatility_values: list[Decimal] = []

        for end in range(period, len(returns) + 1):
            volatility_values.append(
                self._volatility(returns[end - period:end])
            )

        results: list[IndicatorValue] = []

        for end in range(period, len(volatility_values) + 1):
            window = volatility_values[end - period:end]

            results.append(
                IndicatorValue(
                    name=self.name,
                    timestamp=candles[end + period - 1].timestamp,
                    value=self._slope(window),
                )
            )

        return results
      
