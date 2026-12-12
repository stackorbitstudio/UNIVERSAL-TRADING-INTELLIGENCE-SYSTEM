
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
class BollingerBandsConfig(IndicatorConfig):
    period: int = 20
    standard_deviations: Decimal = Decimal("2")

    def __post_init__(self) -> None:
        super().__post_init__()

        deviations = decimal_value(self.standard_deviations)

        if deviations <= 0:
            raise ValueError("standard_deviations must be greater than zero")

        object.__setattr__(self, "standard_deviations", deviations)


class BollingerBandsIndicator(TechnicalIndicator):
    """
    Calculates Bollinger Bands using a simple moving average
    and population standard deviation.

    Outputs:
        bollinger_middle
        bollinger_upper
        bollinger_lower
        bollinger_bandwidth
        bollinger_percent_b
    """

    def __init__(
        self,
        period: int = 20,
        standard_deviations: Decimal = Decimal("2"),
    ) -> None:
        self.config = BollingerBandsConfig(
            period=period,
            standard_deviations=standard_deviations,
        )

    @property
    def name(self) -> str:
        return f"bollinger_bands_{self.config.period}"

    def calculate(
        self,
        data: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        candles = require_candles(data)
        period = self.config.period

        if len(candles) < period:
            raise ValueError(
                f"Bollinger Bands requires at least {period} candles"
            )

        results: list[IndicatorValue] = []
        deviations = self.config.standard_deviations

        for index in range(period - 1, len(candles)):
            window = candles[index - period + 1:index + 1]
            closes = [candle.close for candle in window]

            middle = sum(closes, Decimal("0")) / Decimal(period)

            variance = sum(
                ((value - middle) ** 2 for value in closes),
                Decimal("0"),
            ) / Decimal(period)

            standard_deviation = variance.sqrt()

            upper = middle + (deviations * standard_deviation)
            lower = middle - (deviations * standard_deviation)

            candle = candles[index]

            if middle == 0:
                bandwidth = Decimal("0")
            else:
                bandwidth = (
                    (upper - lower) / middle
                ) * Decimal("100")

            band_range = upper - lower

            if band_range == 0:
                percent_b = Decimal("0.5")
            else:
                percent_b = (
                    (candle.close - lower) / band_range
                )

            parameters = (
                ("period", str(period)),
                ("standard_deviations", str(deviations)),
            )

            results.extend([
                IndicatorValue(
                    name="bollinger_middle",
                    value=middle,
                    timestamp=candle.timestamp,
                    parameters=parameters,
                ),
                IndicatorValue(
                    name="bollinger_upper",
                    value=upper,
                    timestamp=candle.timestamp,
                    parameters=parameters,
                ),
                IndicatorValue(
                    name="bollinger_lower",
                    value=lower,
                    timestamp=candle.timestamp,
                    parameters=parameters,
                ),
                IndicatorValue(
                    name="bollinger_bandwidth",
                    value=bandwidth,
                    timestamp=candle.timestamp,
                    parameters=parameters,
                ),
                IndicatorValue(
                    name="bollinger_percent_b",
                    value=percent_b,
                    timestamp=candle.timestamp,
                    parameters=parameters,
                ),
            ])

        return results
      
