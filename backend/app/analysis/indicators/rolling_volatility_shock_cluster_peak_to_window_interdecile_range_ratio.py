
from dataclasses import dataclass
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    IndicatorConfig,
    TechnicalIndicator,
    require_candles,
)


@dataclass(frozen=True)
class RollingVolatilityShockClusterPeakToWindowInterdecileRangeRatioConfig(
    IndicatorConfig
):
    period: int = 50
    volatility_period: int = 14
    shock_threshold: Decimal = Decimal("2.0")

    def __post_init__(self) -> None:
        if self.period < 2:
            raise ValueError("period must be at least 2")
        if self.volatility_period < 2:
            raise ValueError("volatility_period must be at least 2")
        if self.shock_threshold <= 0:
            raise ValueError("shock_threshold must be positive")


class RollingVolatilityShockClusterPeakToWindowInterdecileRangeRatioIndicator(
    TechnicalIndicator
):
    name = (
        "rolling_volatility_shock_cluster_peak_to_window_"
        "interdecile_range_ratio"
    )

    def __init__(
        self,
        config: RollingVolatilityShockClusterPeakToWindowInterdecileRangeRatioConfig
        | None = None,
    ) -> None:
        self.config = (
            config
            or RollingVolatilityShockClusterPeakToWindowInterdecileRangeRatioConfig()
        )

    @staticmethod
    def _percentile(
        values: list[Decimal],
        percentile: Decimal,
    ) -> Decimal:
        ordered = sorted(values)
        position = percentile * Decimal(len(ordered) - 1)
        lower_index = int(position)
        upper_index = min(lower_index + 1, len(ordered) - 1)
        fraction = position - Decimal(lower_index)

        return (
            ordered[lower_index] * (Decimal("1") - fraction)
            + ordered[upper_index] * fraction
        )

    def calculate(self, candles: Sequence[OHLCV]) -> list[IndicatorValue]:
        minimum = self.config.period + self.config.volatility_period + 1
        require_candles(candles, minimum)

        returns: list[Decimal] = []

        for index in range(1, len(candles)):
            previous = candles[index - 1].close
            current = candles[index].close

            if previous <= 0:
                returns.append(Decimal("0"))
            else:
                returns.append(abs((current - previous) / previous))

        volatilities: list[Decimal | None] = [None] * len(returns)

        for index in range(self.config.volatility_period - 1, len(returns)):
            window = returns[
                index - self.config.volatility_period + 1:index + 1
            ]
            mean = sum(window) / Decimal(len(window))
            variance = sum(
                (value - mean) ** 2 for value in window
            ) / Decimal(len(window))
            volatilities[index] = variance.sqrt()

        results: list[IndicatorValue] = []

        for index in range(self.config.period - 1, len(returns)):
            start = index - self.config.period + 1
            window = volatilities[start:index + 1]

            valid = [
                value for value in window
                if value is not None and value > 0
            ]

            if len(valid) < 2:
                continue

            baseline = sum(valid) / Decimal(len(valid))

            if baseline <= 0:
                continue

            events: list[tuple[int, Decimal]] = []

            for offset, volatility in enumerate(window):
                if volatility is None:
                    continue

                intensity = volatility / baseline

                if intensity >= self.config.shock_threshold:
                    events.append((start + offset, intensity))

            if not events:
                continue

            clusters: list[list[tuple[int, Decimal]]] = []
            current_cluster: list[tuple[int, Decimal]] = []

            for event in events:
                if (
                    not current_cluster
                    or event[0] == current_cluster[-1][0] + 1
                ):
                    current_cluster.append(event)
                else:
                    clusters.append(current_cluster)
                    current_cluster = [event]

            if current_cluster:
                clusters.append(current_cluster)

            strongest_cluster = max(
                clusters,
                key=lambda cluster: max(value for _, value in cluster),
            )

            peak_intensity = max(
                value for _, value in strongest_cluster
            )
            peak_volatility = peak_intensity * baseline

            p10 = self._percentile(valid, Decimal("0.10"))
            p90 = self._percentile(valid, Decimal("0.90"))
            interdecile_range = p90 - p10

            if interdecile_range <= 0:
                continue

            ratio = peak_volatility / interdecile_range

            results.append(
                IndicatorValue(
                    name=self.name,
                    timestamp=candles[index + 1].timestamp,
                    value=ratio,
                )
            )

        return results
  
