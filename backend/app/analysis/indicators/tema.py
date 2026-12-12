
from dataclasses import dataclass
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    TechnicalIndicator,
    require_candles,
)


@dataclass(frozen=True)
class TEMAConfig:
    period: int = 20

    def __post_init__(self) -> None:
        if self.period < 1:
            raise ValueError("Period must be positive.")


class TEMAIndicator(TechnicalIndicator):
    """
    Calculates Triple Exponential Moving Average (TEMA).

    Formula:
        TEMA = (3 * EMA1) - (3 * EMA2) + EMA3

        EMA1 = EMA(Close)
        EMA2 = EMA(EMA1)
        EMA3 = EMA(EMA2)

    Output:
        tema
    """

    def __init__(self, period: int = 20) -> None:
        self.config = TEMAConfig(period=period)

    @property
    def name(self) -> str:
        return f"tema_{self.config.period}"

    @staticmethod
    def _calculate_ema(
        values: Sequence[Decimal | None],
        period: int,
    ) -> list[Decimal | None]:
        results: list[Decimal | None] = [None] * len(values)

        valid_start = 0

        while (
            valid_start < len(values)
            and values[valid_start] is None
        ):
            valid_start += 1

        if len(values) - valid_start < period:
            return results

        seed_values = [
            value
            for value in values[valid_start:valid_start + period]
            if value is not None
        ]

        if len(seed_values) != period:
            return results

        initial_ema = sum(
            seed_values,
            Decimal("0"),
        ) / Decimal(period)

        seed_index = valid_start + period - 1
        results[seed_index] = initial_ema

        previous_ema = initial_ema
        multiplier = Decimal("2") / Decimal(period + 1)

        for index in range(seed_index + 1, len(values)):
            current_value = values[index]

            if current_value is None:
                continue

            current_ema = (
                (current_value - previous_ema) * multiplier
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

        require_candles(data, period * 3 - 2)

        close_values: list[Decimal | None] = [
            candle.close for candle in data
        ]

        ema1 = self._calculate_ema(
            close_values,
            period,
        )

        ema2 = self._calculate_ema(
            ema1,
            period,
        )

        ema3 = self._calculate_ema(
            ema2,
            period,
        )

        results: list[IndicatorValue] = []

        parameters = (
            ("period", str(period)),
            ("method", "triple_exponential"),
        )

        for index in range(len(data)):
            first = ema1[index]
            second = ema2[index]
            third = ema3[index]

            if first is None or second is None or third is None:
                continue

            tema = (
                Decimal("3") * first
                - Decimal("3") * second
                + third
            )

            results.append(
                IndicatorValue(
                    name="tema",
                    value=tema,
                    timestamp=data[index].timestamp,
                    parameters=parameters,
                )
            )

        return results
  
