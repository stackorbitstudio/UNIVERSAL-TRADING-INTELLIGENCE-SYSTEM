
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
class RollingVolatilityShockClusterMedianDurationConfig(IndicatorConfig):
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


class RollingVolatilityShockClusterMedianDurationIndicator(TechnicalIndicator):
    """Calculates the median duration of volatility shock clusters."""

    name = "rolling_volatility_shock_cluster_median_duration"

    def __init__(
        self,
        config: RollingVolatilityShockClusterMedianDurationConfig | None = None,
    ) -> None:
        self.config = (
            config or RollingVolatilityShockClusterMedianDurationConfig()
        )

    @staticmethod
    def _volatility(values: list[Decimal]) -> Decimal:
        mean = sum(values, Decimal("0")) / Decimal(len(values))
        variance = sum(
            (value - mean) ** 2 for value in values
        ) / Decimal(len(values))
        return variance.sqrt()

    @staticmethod
    def _median(values: list[int]) -> Decimal:
        ordered = sorted(values)
        middle = len(ordered) // 2

        if len(ordered) % 2:
            return Decimal(ordered[middle])

        return (
            Decimal(ordered[middle - 1])
            + Decimal(ordered[middle])
        ) / Decimal("2")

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

        shock_flags: list[int] = []

        for index in range(bp, len(volatilities)):
            baseline_values = volatilities[index - bp:index]
            baseline = (
                sum(baseline_values, Decimal("0")) / Decimal(bp)
            )

            is_shock = (
                baseline > 0
                and volatilities[index]
                >= baseline * self.config.shock_threshold
            )

            shock_flags.append(1 if is_shock else 0)

        results: list[IndicatorValue] = []

        for end in range(period, len(shock_flags) + 1):
            window = shock_flags[end - period:end]

            durations: list[int] = []
            current_duration = 0

            for flag in window:
                if flag == 1:
                    current_duration += 1
                elif current_duration > 0:
                    durations.append(current_duration)
                    current_duration = 0

            if current_duration > 0:
                durations.append(current_duration)

            median_duration = (
                self._median(durations)
                if durations
                else Decimal("0")
            )

            candle_index = vp + bp + end - 1

            results.append(
                IndicatorValue(
                    name=self.name,
                    timestamp=candles[candle_index].timestamp,
                    value=median_duration,
                )
            )

        return results
      
