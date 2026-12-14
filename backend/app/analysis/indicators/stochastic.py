
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Sequence

from app.analysis.indicators.base import (
    IndicatorConfig,
    TechnicalIndicator,
    require_candles,
)
from app.analysis.models import IndicatorValue, OHLCV


@dataclass(frozen=True)
class StochasticConfig(IndicatorConfig):
    period: int = 14
    smooth_k: int = 3
    smooth_d: int = 3

    def __post_init__(self) -> None:
        super().__post_init__()

        if self.smooth_k <= 0:
            raise ValueError("smooth_k must be greater than zero")

        if self.smooth_d <= 0:
            raise ValueError("smooth_d must be greater than zero")


class StochasticIndicator(TechnicalIndicator):
    """
    Calculates the Stochastic Oscillator.

    Outputs:
        stochastic_k
        stochastic_d

    %K = Smoothed position of close within the recent high-low range.
    %D = Simple moving average of %K.
    """

    def __init__(
        self,
        period: int = 14,
        smooth_k: int = 3,
        smooth_d: int = 3,
    ) -> None:
        self.config = StochasticConfig(
            period=period,
            smooth_k=smooth_k,
            smooth_d=smooth_d,
        )

    @property
    def name(self) -> str:
        return f"stochastic_{self.config.period}"

    def calculate(
        self,
        data: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        candles = require_candles(data)

        period = self.config.period
        smooth_k = self.config.smooth_k
        smooth_d = self.config.smooth_d

        minimum_candles = period + smooth_k + smooth_d - 2

        if len(candles) < minimum_candles:
            raise ValueError(
                f"Stochastic requires at least {minimum_candles} candles"
            )

        raw_k_values: list[tuple[int, object]] = []

        for index in range(period - 1, len(candles)):
            window = candles[index - period + 1:index + 1]

            highest_high = max(candle.high for candle in window)
            lowest_low = min(candle.low for candle in window)

            price_range = highest_high - lowest_low

            if price_range == 0:
                raw_k = Decimal("50")
            else:
                raw_k = (
                    (candles[index].close - lowest_low)
                    / price_range
                ) * Decimal("100")

            raw_k_values.append((index, raw_k))

        smoothed_k: list[tuple[int, Decimal]] = []

        for index in range(smooth_k - 1, len(raw_k_values)):
            window = raw_k_values[index - smooth_k + 1:index + 1]

            average = sum(
                (value for _, value in window),
                Decimal("0"),
            ) / Decimal(smooth_k)

            smoothed_k.append((window[-1][0], average))

        results: list[IndicatorValue] = []

        parameters = (
            ("period", str(period)),
            ("smooth_k", str(smooth_k)),
            ("smooth_d", str(smooth_d)),
        )

        for index, k_value in smoothed_k:
            results.append(
                IndicatorValue(
                    name="stochastic_k",
                    value=k_value,
                    timestamp=candles[index].timestamp,
                    parameters=parameters,
                )
            )

        for index in range(smooth_d - 1, len(smoothed_k)):
            window = smoothed_k[index - smooth_d + 1:index + 1]

            d_value = sum(
                (value for _, value in window),
                Decimal("0"),
            ) / Decimal(smooth_d)

            candle_index = window[-1][0]

            results.append(
                IndicatorValue(
                    name="stochastic_d",
                    value=d_value,
                    timestamp=candles[candle_index].timestamp,
                    parameters=parameters,
                )
            )

        results.sort(key=lambda item: (item.timestamp, item.name))

        return results
  
