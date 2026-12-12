
from dataclasses import dataclass
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    TechnicalIndicator,
    require_candles,
)


@dataclass(frozen=True)
class AwesomeOscillatorConfig:
    fast_period: int = 5
    slow_period: int = 34

    def __post_init__(self) -> None:
        if self.fast_period < 1:
            raise ValueError("Fast period must be positive.")
        if self.slow_period <= self.fast_period:
            raise ValueError("Slow period must be greater than fast period.")


class AwesomeOscillatorIndicator(TechnicalIndicator):
    """
    Calculates the Awesome Oscillator (AO).

    Formula:
        Median Price = (High + Low) / 2

        AO = SMA(Median Price, Fast Period)
             - SMA(Median Price, Slow Period)

    Output:
        awesome_oscillator
    """

    def __init__(
        self,
        fast_period: int = 5,
        slow_period: int = 34,
    ) -> None:
        self.config = AwesomeOscillatorConfig(
            fast_period=fast_period,
            slow_period=slow_period,
        )

    @property
    def name(self) -> str:
        return (
            f"awesome_oscillator_"
            f"{self.config.fast_period}_"
            f"{self.config.slow_period}"
        )

    def calculate(
        self,
        data: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        config = self.config
        require_candles(data, config.slow_period)

        median_prices = [
            (candle.high + candle.low) / Decimal("2")
            for candle in data
        ]

        results: list[IndicatorValue] = []

        parameters = (
            ("fast_period", str(config.fast_period)),
            ("slow_period", str(config.slow_period)),
            ("method", "simple_moving_average_difference"),
        )

        for index in range(config.slow_period - 1, len(data)):
            fast_start = index - config.fast_period + 1
            slow_start = index - config.slow_period + 1

            fast_window = median_prices[fast_start:index + 1]
            slow_window = median_prices[slow_start:index + 1]

            fast_sma = sum(
                fast_window,
                Decimal("0"),
            ) / Decimal(config.fast_period)

            slow_sma = sum(
                slow_window,
                Decimal("0"),
            ) / Decimal(config.slow_period)

            ao = fast_sma - slow_sma

            results.append(
                IndicatorValue(
                    name="awesome_oscillator",
                    value=ao,
                    timestamp=data[index].timestamp,
                    parameters=parameters,
                )
            )

        return results
      
