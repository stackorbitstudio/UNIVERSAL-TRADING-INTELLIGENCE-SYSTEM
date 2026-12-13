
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
class RollingVolatilityExpansionConfig(IndicatorConfig):
    period: int = 10

    def __post_init__(self) -> None:
        if self.period < 2:
            raise ValueError("Period must be at least 2.")


class RollingVolatilityExpansionIndicator(TechnicalIndicator):
    """Measures the change in rolling return volatility."""

    name = "rolling_volatility_expansion"

    def __init__(
        self,
        config: RollingVolatilityExpansionConfig | None = None,
    ) -> None:
        self.config = config or RollingVolatilityExpansionConfig()

    @staticmethod
    def _standard_deviation(
        values: list[Decimal],
    ) -> Decimal | None:
        if len(values) < 2:
            return None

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
        results: list[IndicatorValue] = []

        returns: list[Decimal] = []

        for index in range(1, len(candles)):
            previous = candles[index - 1].close
            current = candles[index].close

            if previous <= 0:
                returns.append(Decimal("0"))
                continue

            returns.append(
                (current - previous) / previous
            )

        for end in range(period + 1, len(returns) + 1):
            current_window = returns[end - period:end]
            previous_window = returns[end - period - 1:end - 1]

            current_volatility = self._standard_deviation(
                current_window
            )
            previous_volatility = self._standard_deviation(
                previous_window
            )

            if current_volatility is None or previous_volatility is None:
                continue

            if previous_volatility == 0:
                continue

            expansion = (
                (current_volatility - previous_volatility)
                / previous_volatility
            ) * Decimal("100")

            results.append(
                IndicatorValue(
                    name=self.name,
                    timestamp=candles[end].timestamp,
                    value=expansion,
                )
            )

        return results
  
