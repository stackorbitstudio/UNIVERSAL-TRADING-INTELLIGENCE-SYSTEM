
from dataclasses import dataclass
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    TechnicalIndicator,
    require_candles,
)


@dataclass(frozen=True)
class TSIConfig:
    long_period: int = 25
    short_period: int = 13
    signal_period: int = 7

    def __post_init__(self) -> None:
        if self.long_period < 1:
            raise ValueError("Long period must be positive.")
        if self.short_period < 1:
            raise ValueError("Short period must be positive.")
        if self.signal_period < 1:
            raise ValueError("Signal period must be positive.")


class TSIIndicator(TechnicalIndicator):
    """
    Calculates the True Strength Index (TSI).

    Formula:
        Momentum = Close - Previous Close

        TSI = 100 * Double EMA(Momentum)
                    / Double EMA(Absolute Momentum)

    Also calculates an EMA signal line.

    Outputs:
        tsi
        tsi_signal
    """

    def __init__(
        self,
        long_period: int = 25,
        short_period: int = 13,
        signal_period: int = 7,
    ) -> None:
        self.config = TSIConfig(
            long_period=long_period,
            short_period=short_period,
            signal_period=signal_period,
        )

    @property
    def name(self) -> str:
        return f"tsi_{self.config.long_period}_{self.config.short_period}"

    @staticmethod
    def _ema(
        values: Sequence[Decimal | None],
        period: int,
    ) -> list[Decimal | None]:
        results: list[Decimal | None] = [None] * len(values)

        start = 0
        while start < len(values) and values[start] is None:
            start += 1

        if len(values) - start < period:
            return results

        seed = values[start:start + period]

        if any(value is None for value in seed):
            return results

        initial = sum(
            (value for value in seed if value is not None),
            Decimal("0"),
        ) / Decimal(period)

        seed_index = start + period - 1
        results[seed_index] = initial

        previous = initial
        multiplier = Decimal("2") / Decimal(period + 1)

        for index in range(seed_index + 1, len(values)):
            value = values[index]

            if value is None:
                continue

            current = (
                (value - previous) * multiplier + previous
            )

            results[index] = current
            previous = current

        return results

    def calculate(
        self,
        data: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        config = self.config

        warmup = (
            1
            + 2 * (config.long_period - 1)
            + 2 * (config.short_period - 1)
            + config.signal_period - 1
        )

        require_candles(data, warmup + 1)

        momentum: list[Decimal | None] = [None]
        absolute_momentum: list[Decimal | None] = [None]

        for index in range(1, len(data)):
            change = data[index].close - data[index - 1].close

            momentum.append(change)
            absolute_momentum.append(abs(change))

        first_momentum_ema = self._ema(
            momentum,
            config.long_period,
        )

        second_momentum_ema = self._ema(
            first_momentum_ema,
            config.short_period,
        )

        first_absolute_ema = self._ema(
            absolute_momentum,
            config.long_period,
        )

        second_absolute_ema = self._ema(
            first_absolute_ema,
            config.short_period,
        )

        tsi_values: list[Decimal | None] = [
            None
        ] * len(data)

        for index in range(len(data)):
            numerator = second_momentum_ema[index]
            denominator = second_absolute_ema[index]

            if numerator is None or denominator is None:
                continue

            if denominator == 0:
                tsi_values[index] = Decimal("0")
            else:
                tsi_values[index] = (
                    numerator / denominator * Decimal("100")
                )

        signal_values = self._ema(
            tsi_values,
            config.signal_period,
        )

        results: list[IndicatorValue] = []

        parameters = (
            ("long_period", str(config.long_period)),
            ("short_period", str(config.short_period)),
            ("signal_period", str(config.signal_period)),
            ("method", "true_strength_index"),
        )

        for index in range(len(data)):
            tsi = tsi_values[index]

            if tsi is None:
                continue

            results.append(
                IndicatorValue(
                    name="tsi",
                    value=tsi,
                    timestamp=data[index].timestamp,
                    parameters=parameters,
                )
            )

            signal = signal_values[index]

            if signal is not None:
                results.append(
                    IndicatorValue(
                        name="tsi_signal",
                        value=signal,
                        timestamp=data[index].timestamp,
                        parameters=parameters,
                    )
                )

        return results
          
