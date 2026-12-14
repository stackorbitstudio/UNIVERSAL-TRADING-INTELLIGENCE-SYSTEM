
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
class RollingVolatilityShockSeverityConfig(IndicatorConfig):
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


class RollingVolatilityShockSeverityIndicator(TechnicalIndicator):
    """Measures average excess volatility during shock events."""

    name = "rolling_volatility_shock_severity"

    def __init__(
        self,
        config: RollingVolatilityShockSeverityConfig | None = None,
    ) -> None:
        self.config = config or RollingVolatilityShockSeverityConfig()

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

        shock_severities: list[Decimal] = []

        for index in range(baseline_period, len(volatilities)):
            historical = volatilities[
                index - baseline_period:index
            ]

            baseline = (
                sum(historical, Decimal("0"))
                / Decimal(baseline_period)
            )

            current = volatilities[index]

            if baseline <= 0:
                shock_severities.append(Decimal("0"))
                continue

            ratio = current / baseline

            if ratio >= threshold:
                shock_severities.append(
                    (ratio - threshold) * Decimal("100")
                )
            else:
                shock_severities.append(Decimal("0"))

        results: list[IndicatorValue] = []

        for end in range(period, len(shock_severities) + 1):
            window = shock_severities[end - period:end]

            severity = (
                sum(window, Decimal("0"))
                / Decimal(period)
            )

            candle_index = end + baseline_period + period - 1

            results.append(
                IndicatorValue(
                    name=self.name,
                    timestamp=candles[candle_index].timestamp,
                    value=severity,
                )
            )

        return results
          
