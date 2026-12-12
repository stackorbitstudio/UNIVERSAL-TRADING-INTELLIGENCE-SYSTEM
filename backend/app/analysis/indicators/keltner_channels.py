
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Sequence

from app.analysis.indicators.base import (
    IndicatorConfig,
    TechnicalIndicator,
    decimal_value,
    require_candles,
)
from app.analysis.models import IndicatorValue, OHLCV


@dataclass(frozen=True)
class KeltnerChannelsConfig(IndicatorConfig):
    period: int = 20
    atr_period: int = 10
    multiplier: Decimal = Decimal("2")

    def __post_init__(self) -> None:
        super().__post_init__()

        if self.atr_period <= 0:
            raise ValueError("atr_period must be greater than zero")

        multiplier = decimal_value(self.multiplier)

        if multiplier <= 0:
            raise ValueError("multiplier must be greater than zero")

        object.__setattr__(self, "multiplier", multiplier)


class KeltnerChannelsIndicator(TechnicalIndicator):
    """
    Keltner Channels indicator.

    Middle Band:
        EMA of closing prices.

    Upper Band:
        EMA + (ATR * multiplier).

    Lower Band:
        EMA - (ATR * multiplier).

    Outputs:
        keltner_middle
        keltner_upper
        keltner_lower
    """

    def __init__(
        self,
        period: int = 20,
        atr_period: int = 10,
        multiplier: Decimal = Decimal("2"),
    ) -> None:
        self.config = KeltnerChannelsConfig(
            period=period,
            atr_period=atr_period,
            multiplier=multiplier,
        )

    @property
    def name(self) -> str:
        return f"keltner_channels_{self.config.period}"

    def calculate(
        self,
        data: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        candles = require_candles(data)

        period = self.config.period
        atr_period = self.config.atr_period
        multiplier = self.config.multiplier

        minimum_candles = max(period, atr_period) + 1

        if len(candles) < minimum_candles:
            raise ValueError(
                f"Keltner Channels requires at least "
                f"{minimum_candles} candles"
            )

        # Calculate EMA of closing prices.
        closes = [candle.close for candle in candles]

        ema_values: list[Decimal] = []

        ema = sum(
            closes[:period],
            Decimal("0"),
        ) / Decimal(period)

        smoothing = Decimal("2") / Decimal(period + 1)

        for index in range(period - 1, len(candles)):
            if index == period - 1:
                ema_values.append(ema)
                continue

            ema = (
                (closes[index] - ema) * smoothing
            ) + ema

            ema_values.append(ema)

        # Calculate True Range.
        true_ranges: list[Decimal] = []

        for index in range(1, len(candles)):
            current = candles[index]
            previous = candles[index - 1]

            true_range = max(
                current.high - current.low,
                abs(current.high - previous.close),
                abs(current.low - previous.close),
            )

            true_ranges.append(true_range)

        # Calculate Wilder ATR.
        atr = sum(
            true_ranges[:atr_period],
            Decimal("0"),
        ) / Decimal(atr_period)

        atr_values: dict[int, Decimal] = {
            atr_period: atr
        }

        for index in range(atr_period + 1, len(candles)):
            true_range = true_ranges[index - 1]

            atr = (
                atr * Decimal(atr_period - 1)
                + true_range
            ) / Decimal(atr_period)

            atr_values[index] = atr

        parameters = (
            ("period", str(period)),
            ("atr_period", str(atr_period)),
            ("multiplier", str(multiplier)),
        )

        results: list[IndicatorValue] = []

        for index in range(
            max(period - 1, atr_period),
            len(candles),
        ):
            middle = ema_values[index - (period - 1)]
            current_atr = atr_values[index]

            upper = middle + (current_atr * multiplier)
            lower = middle - (current_atr * multiplier)

            timestamp = candles[index].timestamp

            results.extend([
                IndicatorValue(
                    name="keltner_middle",
                    value=middle,
                    timestamp=timestamp,
                    parameters=parameters,
                ),
                IndicatorValue(
                    name="keltner_upper",
                    value=upper,
                    timestamp=timestamp,
                    parameters=parameters,
                ),
                IndicatorValue(
                    name="keltner_lower",
                    value=lower,
                    timestamp=timestamp,
                    parameters=parameters,
                ),
            ])

        return results
  
