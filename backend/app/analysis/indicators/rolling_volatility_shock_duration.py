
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
class RollingVolatilityShockDurationConfig(IndicatorConfig):
    period: int = 10
    baseline_period: int = 20
    shock_threshold: Decimal = Decimal("2")

    def __post_init__(self) -> None:
        if self.period < 2:
            raise ValueError("Period must be at least 2.")
        if self.baseline_period < 3:
            raise ValueError("Baseline period must be at least 3.")
        if self.shock_threshold <= 0:
            raise ValueError("Shock threshold must be positive.")


class RollingVolatilityShockDurationIndicator(TechnicalIndicator):
    """Measures the longest consecutive volatility shock duration."""

    name = "rolling_volatility_shock_duration"

    def __init__(
        self,
        config: RollingVolatilityShockDurationConfig | None = None,
    ) -> None:
        self.config = config or RollingVolatilityShockDurationConfig()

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

        shock_flags: list[int] = []

        for index in range(baseline_period, len(volatilities)):
            historical = volatilities[
                index - baseline_period:index
            ]

            baseline = (
                sum(historical, Decimal("0"))
                / Decimal(baseline_period)
            )

            current = volatilities[index]

            shock = (
                baseline > 0
                and current >= baseline * threshold
            )

            shock_flags.append(1 if shock else 0)

        results: list[IndicatorValue] = []

        for end in range(period, len(shock_flags) + 1):
            window = shock_flags[end - period:end]

            longest = 0
            current_streak = 0

            for flag in window:
                if flag == 1:
                    current_streak += 1
                    longest = max(longest, current_streak)
                else:
                    current_streak = 0

            candle_index = end + baseline_period + period - 1

            results.append(
                IndicatorValue(
                    name=self.name,
                    timestamp=candles[candle_index].timestamp,
                    value=Decimal(longest),
                )
            )

        return results
