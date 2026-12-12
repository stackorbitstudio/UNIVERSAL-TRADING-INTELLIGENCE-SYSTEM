
from dataclasses import dataclass
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    TechnicalIndicator,
    require_candles,
)


@dataclass(frozen=True)
class UltimateOscillatorConfig:
    short_period: int = 7
    medium_period: int = 14
    long_period: int = 28

    def __post_init__(self) -> None:
        if self.short_period < 1:
            raise ValueError("Short period must be positive.")
        if self.medium_period < self.short_period:
            raise ValueError("Medium period must be >= short period.")
        if self.long_period < self.medium_period:
            raise ValueError("Long period must be >= medium period.")


class UltimateOscillatorIndicator(TechnicalIndicator):
    """
    Calculates the Ultimate Oscillator.

    Uses buying pressure and true range over three time periods.

    Formula:
        UO = 100 * (
            4 * Short Average
            + 2 * Medium Average
            + Long Average
        ) / 7

    Output:
        ultimate_oscillator
    """

    def __init__(
        self,
        short_period: int = 7,
        medium_period: int = 14,
        long_period: int = 28,
    ) -> None:
        self.config = UltimateOscillatorConfig(
            short_period=short_period,
            medium_period=medium_period,
            long_period=long_period,
        )

    @property
    def name(self) -> str:
        return f"ultimate_oscillator_{self.config.long_period}"

    def calculate(
        self,
        data: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        config = self.config
        require_candles(data, config.long_period + 1)

        buying_pressure: list[Decimal] = []
        true_range: list[Decimal] = []

        for index in range(1, len(data)):
            candle = data[index]
            previous_close = data[index - 1].close

            low_reference = min(candle.low, previous_close)
            high_reference = max(candle.high, previous_close)

            buying_pressure.append(
                candle.close - low_reference
            )

            true_range.append(
                high_reference - low_reference
            )

        def average_ratio(period: int, index: int) -> Decimal:
            start = index - period + 1

            bp_sum = sum(
                buying_pressure[start:index + 1],
                Decimal("0"),
            )

            tr_sum = sum(
                true_range[start:index + 1],
                Decimal("0"),
            )

            if tr_sum == 0:
                return Decimal("0")

            return bp_sum / tr_sum

        results: list[IndicatorValue] = []

        parameters = (
            ("short_period", str(config.short_period)),
            ("medium_period", str(config.medium_period)),
            ("long_period", str(config.long_period)),
            ("method", "ultimate_oscillator"),
        )

        for index in range(config.long_period - 1, len(buying_pressure)):
            short_average = average_ratio(
                config.short_period,
                index,
            )

            medium_average = average_ratio(
                config.medium_period,
                index,
            )

            long_average = average_ratio(
                config.long_period,
                index,
            )

            value = (
                Decimal("4") * short_average
                + Decimal("2") * medium_average
                + long_average
            ) / Decimal("7") * Decimal("100")

            results.append(
                IndicatorValue(
                    name="ultimate_oscillator",
                    value=value,
                    timestamp=data[index + 1].timestamp,
                    parameters=parameters,
                )
            )

        return results
      
