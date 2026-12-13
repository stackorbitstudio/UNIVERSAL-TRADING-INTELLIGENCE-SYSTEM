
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
class RollingVolatilityShockClusterPeakRecencyConfig(IndicatorConfig):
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


class RollingVolatilityShockClusterPeakRecencyIndicator(TechnicalIndicator):
    name = "rolling_volatility_shock_cluster_peak_recency"

    def __init__(
        self,
        config: RollingVolatilityShockClusterPeakRecencyConfig | None = None,
    ) -> None:
        self.config = config or RollingVolatilityShockClusterPeakRecencyConfig()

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
                returns.append(
                    abs((current - previous) / previous)
                )

        volatilities: list[Decimal | None] = [None] * len(returns)

        for index in range(self.config.volatility_period - 1, len(returns)):
            window = returns[
                index - self.config.volatility_period + 1:
                index + 1
            ]
            mean = sum(window) / Decimal(len(window))
            variance = sum(
                (value - mean) ** 2 for value in window
            ) / Decimal(len(window))

            volatilities[index] = variance.sqrt()

        results: list[IndicatorValue] = []

        for index in range(len(returns)):
            if index < self.config.period - 1:
                continue

            start = index - self.config.period + 1
            window = volatilities[start:index + 1]

            valid = [
                value for value in window
                if value is not None and value > 0
            ]

            if len(valid) < 2:
                continue

            average_volatility = sum(valid) / Decimal(len(valid))

            if average_volatility <= 0:
                continue

            shock_events: list[tuple[int, Decimal]] = []

            for offset, volatility in enumerate(window):
                if volatility is None:
                    continue

                intensity = volatility / average_volatility

                if intensity >= self.config.shock_threshold:
                    candle_index = start + offset
                    shock_events.append((candle_index, intensity))

            if not shock_events:
                continue

            clusters: list[list[tuple[int, Decimal]]] = []
            current_cluster: list[tuple[int, Decimal]] = []

            for event in shock_events:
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

            peak_cluster = max(
                clusters,
                key=lambda cluster: max(item[1] for item in cluster),
            )

            peak_index = max(
                peak_cluster,
                key=lambda item: item[1],
            )[0]

            recency = index - peak_index

            candle = candles[index + 1]

            results.append(
                IndicatorValue(
                    name=self.name,
                    timestamp=candle.timestamp,
                    value=Decimal(recency),
                )
            )

        return results
