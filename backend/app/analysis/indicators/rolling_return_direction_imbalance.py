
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
class RollingReturnDirectionImbalanceConfig(IndicatorConfig):
    period: int = 20

    def __post_init__(self) -> None:
        if self.period < 2:
            raise ValueError("Period must be at least 2.")


class RollingReturnDirectionImbalanceIndicator(TechnicalIndicator):
    """Measures the imbalance between bullish and bearish returns."""

    name = "rolling_return_direction_imbalance"

    def __init__(
        self,
        config: RollingReturnDirectionImbalanceConfig | None = None,
    ) -> None:
        self.config = config or RollingReturnDirectionImbalanceConfig()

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

            bullish = 0
            bearish = 0

            for index in range(1, len(window)):
                previous = window[index - 1].close
                current = window[index].close

                if previous <= Decimal("0"):
                    continue

                if current > previous:
                    bullish += 1
                elif current < previous:
                    bearish += 1

            directional_total = bullish + bearish

            if directional_total == 0:
                continue

            imbalance = (
                Decimal(bullish - bearish)
                / Decimal(directional_total)
                * hundred
            )

            results.append(
                IndicatorValue(
                    name="rolling_return_direction_imbalance",
                    timestamp=window[-1].timestamp,
                    value=imbalance,
                )
            )

        return results
      
