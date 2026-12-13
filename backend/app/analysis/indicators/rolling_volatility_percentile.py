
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
class RollingVolatilityPercentileConfig(IndicatorConfig):
    period: int = 20
    lookback: int = 100

    def __post_init__(self) -> None:
        if self.period < 2:
            raise ValueError("Period must be at least 2.")
        if self.lookback < 10:
            raise ValueError("Lookback must be at least 10.")


class RollingVolatilityPercentileIndicator(TechnicalIndicator):
    """Ranks current volatility against historical volatility observations."""

    name = "rolling_volatility_percentile"

    def __init__(
        self,
        config: RollingVolatilityPercentileConfig | None = None,
    ) -> None:
        self.config = config or RollingVolatilityPercentileConfig()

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
        lookback = self.config.lookback
        results: list[IndicatorValue] = []

        returns: list[Decimal] = []

        for index in range(1, len(candles)):
            previous = candles[index - 1].close
            current = candles[index].close

            if previous <= 0:
                returns.append(Decimal("0"))
            else:
                returns.append(
                    (current - previous) / previous
                )

        volatilities: list[Decimal] = []

        for end in range(period, len(returns) + 1):
            window = returns[end - period:end]
            volatility = self._standard_deviation(window)

            if volatility is None:
                volatilities.append(Decimal("0"))
            else:
                volatilities.append(volatility)

        for index in range(lookback, len(volatilities)):
            historical = volatilities[index - lookback:index]
            current = volatilities[index]

            less_count = sum(
                value < current for value in historical
            )

            equal_count = sum(
                value == current for value in historical
            )

            percentile = (
                Decimal(less_count)
                + Decimal("0.5") * Decimal(equal_count)
            ) / Decimal(lookback) * Decimal("100")

            candle_index = index + period

            results.append(
                IndicatorValue(
                    name=self.name,
                    timestamp=candles[candle_index].timestamp,
                    value=percentile,
                )
            )

        return results
  
