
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
class RollingVolatilityRatioConfig(IndicatorConfig):
    short_period: int = 10
    long_period: int = 30

    def __post_init__(self) -> None:
        if self.short_period < 2:
            raise ValueError("Short period must be at least 2.")
        if self.long_period <= self.short_period:
            raise ValueError(
                "Long period must be greater than short period."
            )


class RollingVolatilityRatioIndicator(TechnicalIndicator):
    """Compares short-term volatility with long-term volatility."""

    name = "rolling_volatility_ratio"

    def __init__(
        self,
        config: RollingVolatilityRatioConfig | None = None,
    ) -> None:
        self.config = config or RollingVolatilityRatioConfig()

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

        short_period = self.config.short_period
        long_period = self.config.long_period
        results: list[IndicatorValue] = []

        if len(candles) < long_period + 1:
            return results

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

        for end in range(long_period, len(returns) + 1):
            short_window = returns[end - short_period:end]
            long_window = returns[end - long_period:end]

            short_volatility = self._standard_deviation(short_window)
            long_volatility = self._standard_deviation(long_window)

            if short_volatility is None or long_volatility is None:
                continue

            if long_volatility == 0:
                continue

            ratio = short_volatility / long_volatility

            results.append(
                IndicatorValue(
                    name=self.name,
                    timestamp=candles[end].timestamp,
                    value=ratio,
                )
            )

        return results
  
