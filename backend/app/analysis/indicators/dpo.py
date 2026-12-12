
from dataclasses import dataclass
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    TechnicalIndicator,
    require_candles,
)


@dataclass(frozen=True)
class DPOConfig:
    period: int = 20

    def __post_init__(self) -> None:
        if self.period < 2:
            raise ValueError("DPO period must be at least 2.")


class DPOIndicator(TechnicalIndicator):
    """
    Calculates the Detrended Price Oscillator (DPO).

    DPO removes the longer-term trend component to help
    examine shorter-term price cycles.

    Formula:
        Shift = (period // 2) + 1
        DPO = Historical Close - Historical SMA

    Values are timestamped at the historical candle they
    represent, avoiding future-data leakage.

    Output:
        dpo
    """

    def __init__(self, period: int = 20) -> None:
        self.config = DPOConfig(period=period)

    @property
    def name(self) -> str:
        return f"dpo_{self.config.period}"

    def calculate(
        self,
        data: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        period = self.config.period
        shift = (period // 2) + 1

        require_candles(data, period + shift)

        results: list[IndicatorValue] = []

        parameters = (
            ("period", str(period)),
            ("shift", str(shift)),
            ("method", "detrended_price_oscillator"),
        )

        for index in range(period + shift - 1, len(data)):
            historical_index = index - shift

            start = historical_index - period + 1
            window = data[start:historical_index + 1]

            sma = sum(
                (candle.close for candle in window),
                Decimal("0"),
            ) / Decimal(period)

            dpo = data[historical_index].close - sma

            results.append(
                IndicatorValue(
                    name="dpo",
                    value=dpo,
                    timestamp=data[historical_index].timestamp,
                    parameters=parameters,
                )
            )

        return results
                 
