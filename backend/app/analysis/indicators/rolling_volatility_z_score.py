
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
class RollingVolatilityZScoreConfig(IndicatorConfig):
    period: int = 10

    def __post_init__(self) -> None:
        if self.period < 3:
            raise ValueError("Period must be at least 3.")


class RollingVolatilityZScoreIndicator(TechnicalIndicator):
    """Calculates a Z-score for rolling return volatility."""

    name = "rolling_volatility_z_score"

    def __init__(
        self,
        config: RollingVolatilityZScoreConfig | None = None,
    ) -> None:
        self.config = config or RollingVolatilityZScoreConfig()

    @staticmethod
    def _volatility(values: list[Decimal]) -> Decimal:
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
            window = returns[end - period:end]
            volatility_values.append(self._volatility(window))

        results: list[IndicatorValue] = []

        for index in range(period, len(volatility_values)):
            historical = volatility_values[index - period:index]
            mean = sum(historical, Decimal("0")) / Decimal(period)

            variance = sum(
                (value - mean) ** 2 for value in historical
            ) / Decimal(period)

            standard_deviation = variance.sqrt()

            if standard_deviation == 0:
                continue

            z_score = (
                volatility_values[index] - mean
            ) / standard_deviation

            candle_index = index + period + 1

            results.append(
                IndicatorValue(
                    name=self.name,
                    timestamp=candles[candle_index].timestamp,
                    value=z_score,
                )
            )

        return results
      
