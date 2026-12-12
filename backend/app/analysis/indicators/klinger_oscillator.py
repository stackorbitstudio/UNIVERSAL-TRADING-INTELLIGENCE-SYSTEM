
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    IndicatorConfig,
    TechnicalIndicator,
    require_candles,
)


class KlingerOscillator(TechnicalIndicator):
    """Calculates the Klinger Volume Oscillator."""

    name = "klinger_oscillator"

    def __init__(
        self,
        config: IndicatorConfig | None = None,
        fast_period: int = 34,
        slow_period: int = 55,
        signal_period: int = 13,
    ):
        self.config = config or IndicatorConfig(period=slow_period)
        self.fast_period = fast_period
        self.slow_period = slow_period
        self.signal_period = signal_period

        if min(fast_period, slow_period, signal_period) < 2:
            raise ValueError("All Klinger periods must be at least 2.")

        if fast_period >= slow_period:
            raise ValueError("Fast period must be smaller than slow period.")

    @staticmethod
    def _ema(
        values: Sequence[Decimal],
        period: int,
    ) -> list[Decimal | None]:
        result: list[Decimal | None] = [None] * len(values)

        if len(values) < period:
            return result

        alpha = Decimal("2") / Decimal(period + 1)
        current = sum(values[:period], Decimal("0")) / Decimal(period)

        result[period - 1] = current

        for index in range(period, len(values)):
            current = (
                values[index] * alpha
                + current * (Decimal("1") - alpha)
            )
            result[index] = current

        return result

    def calculate(
        self,
        candles: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        required = self.slow_period + self.signal_period
        require_candles(candles, required + 1)

        volume_force: list[Decimal] = []
        previous_trend: int | None = None
        cumulative_measure = Decimal("0")
        previous_measure: Decimal | None = None

        for index, candle in enumerate(candles):
            measure = candle.high + candle.low + candle.close

            if index == 0:
                volume_force.append(Decimal("0"))
                previous_measure = measure
                continue

            if previous_measure is None:
                raise ValueError("Invalid Klinger calculation state.")

            trend = 1 if measure > previous_measure else (
                -1 if measure < previous_measure else (
                    previous_trend or 1
                )
            )

            if previous_trend is None or trend != previous_trend:
                cumulative_measure = (
                    candle.high - candle.low
                )
            else:
                cumulative_measure += candle.high - candle.low

            denominator = cumulative_measure

            if denominator == 0:
                force = Decimal("0")
            else:
                force = (
                    Decimal(trend)
                    * candle.volume
                    * abs(Decimal("2") * (
                        (candle.high - candle.low) / denominator
                        - Decimal("1")
                    ))
                )

            volume_force.append(force)
            previous_trend = trend
            previous_measure = measure

        fast_ema = self._ema(volume_force, self.fast_period)
        slow_ema = self._ema(volume_force, self.slow_period)

        oscillator: list[Decimal | None] = [
            None
        ] * len(candles)

        for index in range(len(candles)):
            if fast_ema[index] is not None and slow_ema[index] is not None:
                oscillator[index] = (
                    fast_ema[index] - slow_ema[index]
                )

        valid_oscillator = [
            value if value is not None else Decimal("0")
            for value in oscillator
        ]

        signal_values = self._ema(
            valid_oscillator,
            self.signal_period,
        )

        current_kvo = oscillator[-1]
        current_signal = signal_values[-1]

        if current_kvo is None or current_signal is None:
            raise ValueError("Insufficient data for Klinger signal.")

        return [
            IndicatorValue(
                name="klinger_oscillator",
                value=current_kvo,
                timestamp=candles[-1].timestamp,
                metadata={
                    "fast_period": self.fast_period,
                    "slow_period": self.slow_period,
                },
            ),
            IndicatorValue(
                name="klinger_signal",
                value=current_signal,
                timestamp=candles[-1].timestamp,
                metadata={"signal_period": self.signal_period},
            ),
                                                ]
  
