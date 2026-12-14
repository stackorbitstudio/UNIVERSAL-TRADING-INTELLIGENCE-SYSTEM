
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
class RollingVolatilityTrendStrengthConfig(IndicatorConfig):
    period: int = 10

    def __post_init__(self) -> None:
        if self.period < 3:
            raise ValueError("Period must be at least 3.")


class RollingVolatilityTrendStrengthIndicator(TechnicalIndicator):
    """Measures the strength of a rolling volatility trend."""

    name = "rolling_volatility_trend_strength"

    def __init__(
        self,
        config: RollingVolatilityTrendStrengthConfig | None = None,
    ) -> None:
        self.config = config or RollingVolatilityTrendStrengthConfig()

    @staticmethod
    def _volatility(values: list[Decimal]) -> Decimal:
        mean = sum(values, Decimal("0")) / Decimal(len(values))
        variance = sum(
            (value - mean) ** 2 for value in values
        ) / Decimal(len(values))
        return variance.sqrt()

    @staticmethod
    def _correlation(values: list[Decimal]) -> Decimal | None:
        count = len(values)

        if count < 3:
            return None

        x_values = [Decimal(i) for i in range(count)]
        y_mean = sum(values, Decimal("0")) / Decimal(count)
        x_mean = sum(x_values, Decimal("0")) / Decimal(count)

        covariance = sum(
            (x - x_mean) * (y - y_mean)
            for x, y in zip(x_values, values)
        )

        x_variance = sum(
            (x - x_mean) ** 2 for x in x_values
        )
        y_variance = sum(
            (y - y_mean) ** 2 for y in values
        )

        denominator = (x_variance * y_variance).sqrt()

        if denominator == 0:
            return None

        return covariance / denominator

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

        for end in range(period, len(volatilities) + 1):
            window = volatilities[end - period:end]
            strength = self._correlation(window)

            if strength is None:
                continue

            results.append(
                IndicatorValue(
                    name=self.name,
                    timestamp=candles[end + period - 1].timestamp,
                    value=strength,
                )
            )

        return results
      
