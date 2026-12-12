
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
class ROCConfig(IndicatorConfig):
    period: int = 12

    def __post_init__(self) -> None:
        super().__post_init__()


class ROCIndicator(TechnicalIndicator):
    """
    Rate of Change momentum indicator.

    Measures the percentage change in closing price
    compared with the closing price N periods earlier.

    ROC = ((Current Close - Previous Close) / Previous Close) * 100
    """

    def __init__(self, period: int = 12) -> None:
        self.config = ROCConfig(period=period)

    @property
    def name(self) -> str:
        return f"roc_{self.config.period}"

    def calculate(
        self,
        data: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        candles = require_candles(data)
        period = self.config.period

        if len(candles) <= period:
            raise ValueError(
                f"ROC requires at least {period + 1} candles"
            )

        results: list[IndicatorValue] = []

        parameters = (
            ("period", str(period)),
        )

        for index in range(period, len(candles)):
            current_close = candles[index].close
            previous_close = candles[index - period].close

            if previous_close == 0:
                raise ValueError(
                    f"Cannot calculate ROC: previous close is zero "
                    f"at index {index}"
                )

            roc_value = (
                (current_close - previous_close)
                / previous_close
            ) * Decimal("100")

            results.append(
                IndicatorValue(
                    name="roc",
                    value=roc_value,
                    timestamp=candles[index].timestamp,
                    parameters=parameters,
                )
            )

        return results
