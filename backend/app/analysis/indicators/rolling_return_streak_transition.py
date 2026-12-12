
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
class RollingReturnStreakTransitionConfig(IndicatorConfig):
    period: int = 20

    def __post_init__(self) -> None:
        if self.period < 3:
            raise ValueError("Period must be at least 3.")


class RollingReturnStreakTransitionIndicator(TechnicalIndicator):
    """Calculates transition percentages between return directions."""

    name = "rolling_return_streak_transition"

    def __init__(
        self,
        config: RollingReturnStreakTransitionConfig | None = None,
    ) -> None:
        self.config = config or RollingReturnStreakTransitionConfig()

    def calculate(
        self,
        candles: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        require_candles(candles)

        period = self.config.period
        results: list[IndicatorValue] = []

        if len(candles) < period + 1:
            return results

        state_names = {
            1: "bullish",
            -1: "bearish",
            0: "flat",
        }

        for end in range(period, len(candles)):
            window = candles[end - period:end + 1]
            directions: list[int] = []

            for index in range(1, len(window)):
                previous = window[index - 1].close
                current = window[index].close

                if previous <= Decimal("0"):
                    direction = 0
                elif current > previous:
                    direction = 1
                elif current < previous:
                    direction = -1
                else:
                    direction = 0

                directions.append(direction)

            transitions = {
                (source, target): 0
                for source in (-1, 0, 1)
                for target in (-1, 0, 1)
            }

            source_totals = {
                state: 0 for state in (-1, 0, 1)
            }

            for index in range(1, len(directions)):
                source = directions[index - 1]
                target = directions[index]

                transitions[(source, target)] += 1
                source_totals[source] += 1

            timestamp = window[-1].timestamp

            for source in (-1, 0, 1):
                for target in (-1, 0, 1):
                    denominator = source_totals[source]

                    if denominator == 0:
                        continue

                    probability = (
                        Decimal(transitions[(source, target)])
                        / Decimal(denominator)
                        * Decimal("100")
                    )

                    metric_name = (
                        f"{state_names[source]}_to_"
                        f"{state_names[target]}_transition"
                    )

                    results.append(
                        IndicatorValue(
                            name=metric_name,
                            timestamp=timestamp,
                            value=probability,
                        )
                    )

        return results
      
