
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
class RollingVolatilityDirectionPersistenceConfig(IndicatorConfig):
    period: int = 10

    def __post_init__(self) -> None:
        if self.period < 2:
            raise ValueError("Period must be at least 2.")


class RollingVolatilityDirectionPersistenceIndicator(TechnicalIndicator):
    """Measures persistence in the direction of rolling volatility."""

    name = "rolling_volatility_direction_persistence"

    def __init__(
        self,
        config: RollingVolatilityDirectionPersistenceConfig | None = None,
    ) -> None:
        self.config = (
            config or RollingVolatilityDirectionPersistenceConfig()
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

        directions: list[int] = []

        for index in range(1, len(volatilities)):
            current = volatilities[index]
            previous = volatilities[index - 1]

            if current > previous:
                directions.append(1)
            elif current < previous:
                directions.append(-1)
            else:
                directions.append(0)

        results: list[IndicatorValue] = []

        for end in range(period, len(directions) + 1):
            window = directions[end - period:end]
            transitions = [
                (window[i], window[i + 1])
                for i in range(len(window) - 1)
                if window[i] != 0 and window[i + 1] != 0
            ]

            if not transitions:
                continue

            persistent = sum(
                1 for first, second in transitions
                if first == second
            )

            persistence = (
                Decimal(persistent)
                / Decimal(len(transitions))
            ) * Decimal("100")

            candle_index = end + period + 1

            results.append(
                IndicatorValue(
                    name=self.name,
                    timestamp=candles[candle_index].timestamp,
                    value=persistence,
                )
            )

        return results
          
