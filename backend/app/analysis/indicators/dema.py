
from dataclasses import dataclass
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    TechnicalIndicator,
    require_candles,
)


@dataclass(frozen=True)
class DEMAConfig:
    period: int = 20

    def __post_init__(self) -> None:
        if self.period < 1:
            raise ValueError("Period must be positive.")


class DEMAIndicator(TechnicalIndicator):
    """
    Calculates Double Exponential Moving Average (DEMA).

    Formula:
        DEMA = (2 * EMA1) - EMA2

        EMA1 = EMA(Close)
        EMA2 = EMA(EMA1)

    DEMA is designed to reduce the lag of a traditional EMA.

    Output:
        dema
    """

    def __init__(self, period: int = 20) -> None:
        self.config = DEMAConfig(period=period)

    @property
    def name(self) -> str:
        return f"dema_{self.config.period}"

    @staticmethod
    def _calculate_ema(
        values: Sequence[Decimal],
        period: int,
    ) -> list[Decimal | None]:
        if len(values) < period:
            return [None] * len(values)

        multiplier = Decimal("2") / Decimal(period + 1)
        ema_values: list[Decimal | None] = [None] * len(values)

        initial_sma = sum(
            values[:period],
            Decimal("0"),
        ) / Decimal(period)

        ema_values[period - 1] = initial_sma
        previous_ema = initial_sma

        for index in range(period, len(values)):
            current_ema = (
                (values[index] - previous_ema) * multiplier
                + previous_ema
            )

            ema_values[index] = current_ema
            previous_ema = current_ema

        return ema_values

    def calculate(
        self,
        data: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        period = self.config.period

        require_candles(data, period * 2 - 1)

        close_values = [candle.close for candle in data]

        first_ema = self._calculate_ema(
            close_values,
            period,
        )

        valid_first_ema = [
            value if value is not None else Decimal("0")
            for value in first_ema
        ]

        second_ema = self._calculate_ema(
            valid_first_ema,
            period,
        )

        results: list[IndicatorValue] = []

        parameters = (
            ("period", str(period)),
            ("method", "double_exponential"),
        )

        for index in range(period * 2 - 2, len(data)):
            ema1 = first_ema[index]
            ema2 = second_ema[index]

            if ema1 is None or ema2 is None:
                continue

            dema = (Decimal("2") * ema1) - ema2

            results.append(
                IndicatorValue(
                    name="dema",
                    value=dema,
                    timestamp=data[index].timestamp,
                    parameters=parameters,
                )
            )

        return results
                 
