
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
class RollingVolatilityShockClusterPeakRatioConfig(IndicatorConfig):
    period: int = 20
    volatility_period: int = 10
    baseline_period: int = 20
    shock_threshold: Decimal = Decimal("2")

    def __post_init__(self) -> None:
        if self.period < 2:
            raise ValueError("Period must be at least 2.")
        if self.volatility_period < 2:
            raise ValueError("Volatility period must be at least 2.")
        if self.baseline_period < 3:
            raise ValueError("Baseline period must be at least 3.")
        if self.shock_threshold <= 1:
            raise ValueError("Shock threshold must be greater than 1.")


class RollingVolatilityShockClusterPeakRatioIndicator(TechnicalIndicator):
    """Compares peak shock magnitude with average shock magnitude."""

    name = "rolling_volatility_shock_cluster_peak_ratio"

    def __init__(
        self,
        config: RollingVolatilityShockClusterPeakRatioConfig | None = None,
    ) -> None:
        self.config = config or RollingVolatilityShockClusterPeakRatioConfig()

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

        returns: list[Decimal] = []

        for index in range(1, len(candles)):
            previous = candles[index - 1].close
            current = candles[index].close

            if previous <= 0:
                returns.append(Decimal("0"))
            else:
                returns.append((current - previous) / previous)

        vp = self.config.volatility_period
        bp = self.config.baseline_period
        period = self.config.period

        volatilities = [
            self._volatility(returns[end - vp:end])
            for end in range(vp, len(returns) + 1)
        ]

        shock_magnitudes: list[Decimal] = []

        for index in range(bp, len(volatilities)):
            baseline_values = volatilities[index - bp:index]
            baseline = (
                sum(baseline_values, Decimal("0")) / Decimal(bp)
            )
            current = volatilities[index]

            if baseline > 0 and current >= (
                baseline * self.config.shock_threshold
            ):
                magnitude = current / baseline - Decimal("1")
            else:
                magnitude = Decimal("0")

            shock_magnitudes.append(magnitude)

        results: list[IndicatorValue] = []

        for end in range(period, len(shock_magnitudes) + 1):
            window = shock_magnitudes[end - period:end]
            positive = [value for value in window if value > 0]

            if positive:
                average = sum(positive, Decimal("0")) / Decimal(len(positive))
                ratio = max(positive) / average
            else:
                ratio = Decimal("0")

            candle_index = vp + bp + end - 1

            results.append(
                IndicatorValue(
                    name=self.name,
                    timestamp=candles[candle_index].timestamp,
                    value=ratio,
                )
            )

        return results
      
