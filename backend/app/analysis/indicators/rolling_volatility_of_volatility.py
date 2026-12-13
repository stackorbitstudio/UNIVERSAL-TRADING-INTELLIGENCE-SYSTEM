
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
class RollingVolatilityOfVolatilityConfig(IndicatorConfig):
    period: int = 30
    volatility_period: int = 10

    def __post_init__(self) -> None:
        if self.period < 10:
            raise ValueError("Period must be at least 10.")
        if self.volatility_period < 2:
            raise ValueError("Volatility period must be at least 2.")
        if self.volatility_period >= self.period:
            raise ValueError(
                "Volatility period must be smaller than period."
            )


class RollingVolatilityOfVolatilityIndicator(TechnicalIndicator):
    """Calculates rolling standard deviation of rolling return volatility."""

    name = "rolling_volatility_of_volatility"

    def __init__(
        self,
        config: RollingVolatilityOfVolatilityConfig | None = None,
    ) -> None:
        self.config = config or RollingVolatilityOfVolatilityConfig()

    @staticmethod
    def _standard_deviation(
        values: list[Decimal],
    ) -> Decimal | None:
        if len(values) < 2:
            return None

        mean = sum(values, Decimal("0")) / Decimal(len(values))

        variance = sum(
            (value - mean) ** 2 for value in values
        ) / Decimal(len(values))

        return variance.sqrt()

    def calculate(
        self,
        candles: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        require_candles(candles)

        period = self.config.period
        volatility_period = self.config.volatility_period
        results: list[IndicatorValue] = []

        required = period + volatility_period

        if len(candles) < required:
            return results

        returns: list[Decimal] = []

        for index in range(1, len(candles)):
            previous = candles[index - 1].close
            current = candles[index].close

            if previous <= 0:
                returns.append(Decimal("0"))
                continue

            returns.append(
                (current - previous) / previous
            )

        rolling_volatilities: list[Decimal | None] = []

        for end in range(volatility_period, len(returns) + 1):
            window = returns[end - volatility_period:end]

            volatility = self._standard_deviation(window)
            rolling_volatilities.append(volatility)

        for end in range(period, len(rolling_volatilities) + 1):
            window = rolling_volatilities[end - period:end]

            if any(value is None for value in window):
                continue

            valid_values = [
                value for value in window if value is not None
            ]

            result = self._standard_deviation(valid_values)

            if result is None:
                continue

            candle_index = end + volatility_period - 1

            if candle_index >= len(candles):
                continue

            results.append(
                IndicatorValue(
                    name=self.name,
                    timestamp=candles[candle_index].timestamp,
                    value=result,
                )
            )

        return results
  
