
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
class RollingVolatilityTrendDirectionConfig(IndicatorConfig):
    period: int = 10

    def __post_init__(self) -> None:
        if self.period < 2:
            raise ValueError("Period must be at least 2.")


class RollingVolatilityTrendDirectionIndicator(TechnicalIndicator):
    """Identifies the direction of the rolling volatility trend."""

    name = "rolling_volatility_trend_direction"

    def __init__(
        self,
        config: RollingVolatilityTrendDirectionConfig | None = None,
    ) -> None:
        self.config = config or RollingVolatilityTrendDirectionConfig()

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

        volatilities: list[Decimal] = []

        for end in range(period, len(returns) + 1):
            volatilities.append(
                self._volatility(returns[end - period:end])
            )

        results: list[IndicatorValue] = []

        for index in range(1, len(volatilities)):
            current = volatilities[index]
            previous = volatilities[index - 1]

            if current > previous:
                direction = Decimal("1")
            elif current < previous:
                direction = Decimal("-1")
            else:
                direction = Decimal("0")

            results.append(
                IndicatorValue(
                    name=self.name,
                    timestamp=candles[index + period + 1].timestamp,
                    value=direction,
                )
            )

        return results
  
