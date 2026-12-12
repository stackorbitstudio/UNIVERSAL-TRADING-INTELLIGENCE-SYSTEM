
from dataclasses import dataclass
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    TechnicalIndicator,
    require_candles,
)


@dataclass(frozen=True)
class ChaikinOscillatorConfig:
    fast_period: int = 3
    slow_period: int = 10

    def __post_init__(self) -> None:
        if self.fast_period < 1:
            raise ValueError("Fast period must be positive.")

        if self.slow_period < 1:
            raise ValueError("Slow period must be positive.")

        if self.fast_period >= self.slow_period:
            raise ValueError(
                "Fast period must be smaller than slow period."
            )


class ChaikinOscillatorIndicator(TechnicalIndicator):
    """
    Calculates the Chaikin Oscillator.

    The oscillator is the difference between the fast
    and slow EMAs of the Accumulation/Distribution Line.

    Money Flow Multiplier:
        ((Close - Low) - (High - Close)) / (High - Low)

    Money Flow Volume:
        Money Flow Multiplier * Volume

    Outputs:
        chaikin_oscillator
        chaikin_adl
    """

    def __init__(
        self,
        fast_period: int = 3,
        slow_period: int = 10,
    ) -> None:
        self.config = ChaikinOscillatorConfig(
            fast_period=fast_period,
            slow_period=slow_period,
        )

    @property
    def name(self) -> str:
        return (
            f"chaikin_oscillator_"
            f"{self.config.fast_period}_"
            f"{self.config.slow_period}"
        )

    @staticmethod
    def _ema(
        values: Sequence[Decimal],
        period: int,
    ) -> list[Decimal | None]:
        results: list[Decimal | None] = [
            None for _ in values
        ]

        if len(values) < period:
            return results

        seed = sum(
            values[:period],
            Decimal("0"),
        ) / Decimal(period)

        results[period - 1] = seed

        multiplier = Decimal("2") / (
            Decimal(period) + Decimal("1")
        )

        previous_ema = seed

        for index in range(period, len(values)):
            current_ema = (
                (values[index] - previous_ema) * multiplier
                + previous_ema
            )

            results[index] = current_ema
            previous_ema = current_ema

        return results

    def calculate(
        self,
        data: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        require_candles(data, self.config.slow_period)

        adl_values: list[Decimal] = []
        running_adl = Decimal("0")

        for candle in data:
            candle_range = candle.high - candle.low

            if candle_range == 0:
                money_flow_multiplier = Decimal("0")
            else:
                money_flow_multiplier = (
                    (candle.close - candle.low)
                    - (candle.high - candle.close)
                ) / candle_range

            money_flow_volume = (
                money_flow_multiplier * candle.volume
            )

            running_adl += money_flow_volume
            adl_values.append(running_adl)

        fast_ema = self._ema(
            adl_values,
            self.config.fast_period,
        )

        slow_ema = self._ema(
            adl_values,
            self.config.slow_period,
        )

        results: list[IndicatorValue] = []

        parameters = (
            ("fast_period", str(self.config.fast_period)),
            ("slow_period", str(self.config.slow_period)),
            ("method", "ema_of_accumulation_distribution_line"),
        )

        for index in range(len(data)):
            if fast_ema[index] is None or slow_ema[index] is None:
                continue

            oscillator = (
                fast_ema[index] - slow_ema[index]
            )

            values = (
                ("chaikin_oscillator", oscillator),
                ("chaikin_adl", adl_values[index]),
            )

            for name, value in values:
                results.append(
                    IndicatorValue(
                        name=name,
                        value=value,
                        timestamp=data[index].timestamp,
                        parameters=parameters,
                    )
                )

        return results
