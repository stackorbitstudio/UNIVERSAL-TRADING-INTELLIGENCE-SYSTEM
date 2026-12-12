
from dataclasses import dataclass
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    TechnicalIndicator,
    require_candles,
)


@dataclass(frozen=True)
class TRIXConfig:
    period: int = 15

    def __post_init__(self) -> None:
        if self.period < 1:
            raise ValueError("Period must be positive.")


class TRIXIndicator(TechnicalIndicator):
    """
    Calculates the Triple Exponential Average (TRIX).

    TRIX measures the percentage rate of change of a
    triple-smoothed exponential moving average.

    Formula:
        EMA1 = EMA(Close)
        EMA2 = EMA(EMA1)
        EMA3 = EMA(EMA2)
        TRIX = ((EMA3 - Previous EMA3) / Previous EMA3) * 100

    Output:
        trix
    """

    def __init__(self, period: int = 15) -> None:
        self.config = TRIXConfig(period=period)

    @property
    def name(self) -> str:
        return f"trix_{self.config.period}"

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

        initial_ema = sum(
            (value for value in seed if value is not None),
            Decimal("0"),
        ) / Decimal(period)

        seed_index = start + period - 1
        results[seed_index] = initial_ema

        previous_ema = initial_ema
        multiplier = Decimal("2") / Decimal(period + 1)

        for index in range(seed_index + 1, len(values)):
            value = values[index]

            if value is None:
                continue

            current_ema = (
                (value - previous_ema) * multiplier
                + previous_ema
            )

            results[index] = current_ema
            previous_ema = current_ema

        return results

    def calculate(
        self,
        data: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        period = self.config.period

        # One additional candle is required for the previous
        # triple EMA value used in the rate-of-change formula.
        require_candles(data, (period * 3) - 1)

        closes: list[Decimal | None] = [
            candle.close for candle in data
        ]

        ema1 = self._ema(closes, period)
        ema2 = self._ema(ema1, period)
        ema3 = self._ema(ema2, period)

        results: list[IndicatorValue] = []

        parameters = (
            ("period", str(period)),
            ("method", "triple_ema_rate_of_change"),
        )

        for index in range(1, len(data)):
            current = ema3[index]
            previous = ema3[index - 1]

            if current is None or previous is None:
                continue

            if previous == 0:
                continue

            trix = (
                (current - previous)
                / abs(previous)
                * Decimal("100")
            )

            results.append(
                IndicatorValue(
                    name="trix",
                    value=trix,
                    timestamp=data[index].timestamp,
                    parameters=parameters,
                )
            )

        return results
  
