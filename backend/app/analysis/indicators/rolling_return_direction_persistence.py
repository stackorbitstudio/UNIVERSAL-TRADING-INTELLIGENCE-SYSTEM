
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
class RollingReturnDirectionPersistenceConfig(IndicatorConfig):
    period: int = 20

    def __post_init__(self) -> None:
        if self.period < 3:
            raise ValueError("Period must be at least 3.")


class RollingReturnDirectionPersistenceIndicator(TechnicalIndicator):
    """Measures persistence of consecutive non-zero return directions."""

    name = "rolling_return_direction_persistence"

    def __init__(
        self,
        config: RollingReturnDirectionPersistenceConfig | None = None,
    ) -> None:
        self.config = config or RollingReturnDirectionPersistenceConfig()

    def calculate(
        self,
        candles: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        require_candles(candles)

        period = self.config.period
        results: list[IndicatorValue] = []

        if len(candles) < period + 1:
            return results

        hundred = Decimal("100")

        for end in range(period, len(candles)):
            window = candles[end - period:end + 1]

            directions: list[int] = []

            for index in range(1, len(window)):
                previous = window[index - 1].close
                current = window[index].close

                if previous <= Decimal("0"):
                    continue
                elif current > previous:
                    directions.append(1)
                elif current < previous:
                    directions.append(-1)

            if len(directions) < 2:
                continue

            same_direction = sum(
                1
                for index in range(1, len(directions))
                if directions[index] == directions[index - 1]
            )

            possible_transitions = len(directions) - 1

            persistence = (
                Decimal(same_direction)
                / Decimal(possible_transitions)
                * hundred
            )

            results.append(
                IndicatorValue(
                    name="rolling_return_direction_persistence",
                    timestamp=window[-1].timestamp,
                    value=persistence,
                )
            )

        return results
      
