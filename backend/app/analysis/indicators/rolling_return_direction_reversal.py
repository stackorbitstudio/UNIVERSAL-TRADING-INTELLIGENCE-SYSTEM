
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
class RollingReturnDirectionReversalConfig(IndicatorConfig):
    period: int = 20

    def __post_init__(self) -> None:
        if self.period < 3:
            raise ValueError("Period must be at least 3.")


class RollingReturnDirectionReversalIndicator(TechnicalIndicator):
    """Measures direction reversals between consecutive returns."""

    name = "rolling_return_direction_reversal"

    def __init__(
        self,
        config: RollingReturnDirectionReversalConfig | None = None,
    ) -> None:
        self.config = config or RollingReturnDirectionReversalConfig()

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

            reversals = sum(
                1
                for index in range(1, len(directions))
                if directions[index] != directions[index - 1]
            )

            possible_transitions = len(directions) - 1

            reversal_rate = (
                Decimal(reversals)
                / Decimal(possible_transitions)
                * hundred
            )

            results.append(
                IndicatorValue(
                    name="rolling_return_direction_reversal",
                    timestamp=window[-1].timestamp,
                    value=reversal_rate,
                )
            )

        return results
      
