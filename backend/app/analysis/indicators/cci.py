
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
class CCIConfig(IndicatorConfig):
    period: int = 20
    constant: Decimal = Decimal("0.015")

    def __post_init__(self) -> None:
        super().__post_init__()

        if self.constant <= 0:
            raise ValueError("constant must be greater than zero")


class CCIIndicator(TechnicalIndicator):
    """
    Commodity Channel Index.

    Typical Price:
        (High + Low + Close) / 3

    Mean Deviation:
        Average absolute difference from the typical-price SMA.

    CCI:
        (Typical Price - SMA) / (0.015 * Mean Deviation)

    Output:
        cci
    """

    def __init__(
        self,
        period: int = 20,
        constant: Decimal = Decimal("0.015"),
    ) -> None:
        self.config = CCIConfig(
            period=period,
            constant=constant,
        )

    @property
    def name(self) -> str:
        return f"cci_{self.config.period}"

    def calculate(
        self,
        data: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        candles = require_candles(data)
        period = self.config.period
        constant = self.config.constant

        if len(candles) < period:
            raise ValueError(
                f"CCI requires at least {period} candles"
            )

        typical_prices = [
            (
                candle.high + candle.low + candle.close
            ) / Decimal("3")
            for candle in candles
        ]

        results: list[IndicatorValue] = []

        parameters = (
            ("period", str(period)),
            ("constant", str(constant)),
        )

        for index in range(period - 1, len(candles)):
            window = typical_prices[index - period + 1:index + 1]

            average = sum(
                window,
                Decimal("0"),
            ) / Decimal(period)

            mean_deviation = sum(
                (abs(value - average) for value in window),
                Decimal("0"),
            ) / Decimal(period)

            denominator = constant * mean_deviation

            if denominator == 0:
                cci_value = Decimal("0")
            else:
                cci_value = (
                    typical_prices[index] - average
                ) / denominator

            results.append(
                IndicatorValue(
                    name="cci",
                    value=cci_value,
                    timestamp=candles[index].timestamp,
                    parameters=parameters,
                )
            )

        return results
        
