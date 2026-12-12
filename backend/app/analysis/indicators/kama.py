
from dataclasses import dataclass
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    TechnicalIndicator,
    require_candles,
)


@dataclass(frozen=True)
class KAMAConfig:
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


class KAMAIndicator(TechnicalIndicator):
    """
    Calculates Kaufman Adaptive Moving Average (KAMA).

    The smoothing factor adapts to market efficiency:
    - Strong directional movement produces a faster average.
    - Choppy movement produces a slower average.

    Output:
        kama
    """

    def __init__(
        self,
        period: int = 10,
        fast_period: int = 2,
        slow_period: int = 30,
    ) -> None:
        self.config = KAMAConfig(
            period=period,
            fast_period=fast_period,
            slow_period=slow_period,
        )

    @property
    def name(self) -> str:
        return f"kama_{self.config.period}"

    def calculate(
        self,
        data: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        config = self.config
        period = config.period

        require_candles(data, period + 1)

        fast_constant = Decimal("2") / Decimal(
            config.fast_period + 1
        )
        slow_constant = Decimal("2") / Decimal(
            config.slow_period + 1
        )

        results: list[IndicatorValue] = []

        # Seed KAMA with the SMA of the first period closes.
        initial_values = [
            candle.close for candle in data[:period]
        ]

        previous_kama = sum(
            initial_values,
            Decimal("0"),
        ) / Decimal(period)

        parameters = (
            ("period", str(period)),
            ("fast_period", str(config.fast_period)),
            ("slow_period", str(config.slow_period)),
            ("method", "kaufman_adaptive"),
        )

        for index in range(period, len(data)):
            current_close = data[index].close
            previous_close = data[index - period].close

            direction = abs(current_close - previous_close)

            volatility = sum(
                (
                    abs(data[position].close - data[position - 1].close)
                    for position in range(index - period + 1, index + 1)
                ),
                Decimal("0"),
            )

            if volatility == 0:
                efficiency_ratio = Decimal("0")
            else:
                efficiency_ratio = direction / volatility

            smoothing_constant = (
                efficiency_ratio
                * (fast_constant - slow_constant)
                + slow_constant
            ) ** 2

            current_kama = (
                previous_kama
                + smoothing_constant * (current_close - previous_kama)
            )

            results.append(
                IndicatorValue(
                    name="kama",
                    value=current_kama,
                    timestamp=data[index].timestamp,
                    parameters=parameters,
                )
            )

            previous_kama = current_kama

        return results
  
