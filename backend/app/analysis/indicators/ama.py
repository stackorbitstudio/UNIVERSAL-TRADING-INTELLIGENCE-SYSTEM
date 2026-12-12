
from dataclasses import dataclass
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    TechnicalIndicator,
    require_candles,
)


@dataclass(frozen=True)
class AMAConfig:
    period: int = 10
    fast_period: int = 2
    slow_period: int = 30

    def __post_init__(self) -> None:
        if self.period < 1:
            raise ValueError("Period must be positive.")
        if self.fast_period < 1:
            raise ValueError("Fast period must be positive.")
        if self.slow_period < self.fast_period:
            raise ValueError("Slow period must be >= fast period.")


class AMAIndicator(TechnicalIndicator):
    """
    Calculates an Efficiency-Ratio Adaptive Moving Average.

    The smoothing constant adapts to price efficiency:
    - Higher efficiency produces a faster average.
    - Lower efficiency produces a slower average.

    Output:
        ama
    """

    def __init__(
        self,
        period: int = 10,
        fast_period: int = 2,
        slow_period: int = 30,
    ) -> None:
        self.config = AMAConfig(
            period=period,
            fast_period=fast_period,
            slow_period=slow_period,
        )

    @property
    def name(self) -> str:
        return f"ama_{self.config.period}"

    def calculate(
        self,
        data: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        config = self.config
        period = config.period

        require_candles(data, period + 1)

        fast_sc = Decimal("2") / Decimal(config.fast_period + 1)
        slow_sc = Decimal("2") / Decimal(config.slow_period + 1)

        initial_values = [
            candle.close for candle in data[:period]
        ]

        previous_ama = sum(
            initial_values,
            Decimal("0"),
        ) / Decimal(period)

        results: list[IndicatorValue] = []

        parameters = (
            ("period", str(period)),
            ("fast_period", str(config.fast_period)),
            ("slow_period", str(config.slow_period)),
            ("method", "efficiency_ratio_adaptive"),
        )

        for index in range(period, len(data)):
            current_close = data[index].close
            old_close = data[index - period].close

            direction = abs(current_close - old_close)

            volatility = sum(
                (
                    abs(data[position].close - data[position - 1].close)
                    for position in range(index - period + 1, index + 1)
                ),
                Decimal("0"),
            )

            efficiency_ratio = (
                direction / volatility
                if volatility > 0
                else Decimal("0")
            )

            smoothing_constant = (
                efficiency_ratio * (fast_sc - slow_sc) + slow_sc
            ) ** 2

            current_ama = (
                previous_ama
                + smoothing_constant * (current_close - previous_ama)
            )

            results.append(
                IndicatorValue(
                    name="ama",
                    value=current_ama,
                    timestamp=data[index].timestamp,
                    parameters=parameters,
                )
            )

            previous_ama = current_ama

        return results
          
