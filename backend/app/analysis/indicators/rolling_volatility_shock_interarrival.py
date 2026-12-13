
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
class RollingVolatilityShockInterarrivalConfig(IndicatorConfig):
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


class RollingVolatilityShockInterarrivalIndicator(TechnicalIndicator):
    """Measures average spacing between volatility shock events."""

    name = "rolling_volatility_shock_interarrival"

    def __init__(
        self,
        config: RollingVolatilityShockInterarrivalConfig | None = None,
    ) -> None:
        self.config = (
            config or RollingVolatilityShockInterarrivalConfig()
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
        volatility_period = self.config.volatility_period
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

        for end in range(volatility_period, len(returns) + 1):
            volatilities.append(
                self._volatility(
                    returns[end - volatility_period:end]
                )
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

            shock_positions = [
                index
                for index, flag in enumerate(window)
                if flag == 1
            ]

            if len(shock_positions) < 2:
                continue

            gaps = [
                shock_positions[index] - shock_positions[index - 1]
                for index in range(1, len(shock_positions))
            ]

            average_gap = (
                Decimal(sum(gaps)) / Decimal(len(gaps))
            )

            candle_index = (
                volatility_period
                + baseline_period
                + end - 1
            )

            results.append(
                IndicatorValue(
                    name=self.name,
                    timestamp=candles[candle_index].timestamp,
                    value=average_gap,
                )
            )

        return results
  
