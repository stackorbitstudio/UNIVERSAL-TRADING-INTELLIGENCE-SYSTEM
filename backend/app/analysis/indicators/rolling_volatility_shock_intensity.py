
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
class RollingVolatilityShockIntensityConfig(IndicatorConfig):
    period: int = 10
    baseline_period: int = 20
    shock_threshold: Decimal = Decimal("2")

    def __post_init__(self) -> None:
        if self.period < 2:
            raise ValueError("Period must be at least 2.")
        if self.baseline_period < 3:
            raise ValueError("Baseline period must be at least 3.")
        if self.shock_threshold <= 1:
            raise ValueError("Shock threshold must be greater than 1.")


class RollingVolatilityShockIntensityIndicator(TechnicalIndicator):
    """Measures the intensity of volatility relative to its baseline."""

    name = "rolling_volatility_shock_intensity"

    def __init__(
        self,
        config: RollingVolatilityShockIntensityConfig | None = None,
    ) -> None:
        self.config = (
            config or RollingVolatilityShockIntensityConfig()
        )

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
        baseline_period = self.config.baseline_period
        threshold = self.config.shock_threshold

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

        for index in range(baseline_period, len(volatilities)):
            historical = volatilities[
                index - baseline_period:index
            ]

            baseline = (
                sum(historical, Decimal("0"))
                / Decimal(baseline_period)
            )

            current = volatilities[index]

            if baseline == 0:
                continue

            ratio = current / baseline

            if ratio < threshold:
                intensity = Decimal("0")
            else:
                intensity = (
                    (ratio - threshold + Decimal("1"))
                    * Decimal("100")
                )

            results.append(
                IndicatorValue(
                    name=self.name,
                    timestamp=candles[index + period + 1].timestamp,
                    value=intensity,
                )
            )

        return results
      
