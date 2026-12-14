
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
class RollingVolatilityShockClusterSeverityConfig(IndicatorConfig):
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


class RollingVolatilityShockClusterSeverityIndicator(TechnicalIndicator):
    """Measures average severity across separate volatility shock clusters."""

    name = "rolling_volatility_shock_cluster_severity"

    def __init__(
        self,
        config: RollingVolatilityShockClusterSeverityConfig | None = None,
    ) -> None:
        self.config = config or RollingVolatilityShockClusterSeverityConfig()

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
        threshold = self.config.shock_threshold

        volatilities = [
            self._volatility(returns[end - vp:end])
            for end in range(vp, len(returns) + 1)
        ]

        shock_severities: list[Decimal] = []

        for index in range(bp, len(volatilities)):
            baseline_values = volatilities[index - bp:index]
            baseline = (
                sum(baseline_values, Decimal("0")) / Decimal(bp)
            )
            current = volatilities[index]

            if baseline > 0 and current >= baseline * threshold:
                severity = (
                    current / baseline - Decimal("1")
                ) * Decimal("100")
            else:
                severity = Decimal("0")

            shock_severities.append(severity)

        results: list[IndicatorValue] = []

        for end in range(period, len(shock_severities) + 1):
            window = shock_severities[end - period:end]

            cluster_severities: list[Decimal] = []
            current_cluster: list[Decimal] = []

            for severity in window:
                if severity > 0:
                    current_cluster.append(severity)
                elif current_cluster:
                    cluster_severities.append(
                        max(current_cluster)
                    )
                    current_cluster = []

            if current_cluster:
                cluster_severities.append(max(current_cluster))

            average_severity = (
                sum(cluster_severities, Decimal("0"))
                / Decimal(len(cluster_severities))
                if cluster_severities else Decimal("0")
            )

            candle_index = vp + bp + end - 1

            results.append(
                IndicatorValue(
                    name=self.name,
                    timestamp=candles[candle_index].timestamp,
                    value=average_severity,
                )
            )

        return results
          
