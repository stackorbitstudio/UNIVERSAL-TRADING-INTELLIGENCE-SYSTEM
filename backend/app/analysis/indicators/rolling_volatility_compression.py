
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
class RollingVolatilityCompressionConfig(IndicatorConfig):
    period: int = 10

    def __post_init__(self) -> None:
        if self.period < 2:
            raise ValueError("Period must be at least 2.")


class RollingVolatilityCompressionIndicator(TechnicalIndicator):
    """Measures percentage contraction in rolling return volatility."""

    name = "rolling_volatility_compression"

    def __init__(
        self,
        config: RollingVolatilityCompressionConfig | None = None,
    ) -> None:
        self.config = config or RollingVolatilityCompressionConfig()

    @staticmethod
    def _volatility(values: list[Decimal]) -> Decimal | None:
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
        returns: list[Decimal] = []

        for index in range(1, len(candles)):
            previous = candles[index - 1].close
            current = candles[index].close

            if previous <= 0:
                returns.append(Decimal("0"))
            else:
                returns.append((current - previous) / previous)

        results: list[IndicatorValue] = []

        for end in range(period + 1, len(returns) + 1):
            current = self._volatility(returns[end - period:end])
            previous = self._volatility(
                returns[end - period - 1:end - 1]
            )

            if current is None or previous is None:
                continue

            if previous == 0:
                continue

            compression = (
                (previous - current) / previous
            ) * Decimal("100")

            results.append(
                IndicatorValue(
                    name=self.name,
                    timestamp=candles[end].timestamp,
                    value=compression,
                )
            )

        return results
  
