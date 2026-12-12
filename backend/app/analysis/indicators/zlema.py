
from dataclasses import dataclass
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    TechnicalIndicator,
    require_candles,
)


@dataclass(frozen=True)
class ZLEMAConfig:
    period: int = 20

    def __post_init__(self) -> None:
        if self.period < 1:
            raise ValueError("Period must be positive.")


class ZLEMAIndicator(TechnicalIndicator):
    """
    Calculates Zero-Lag Exponential Moving Average (ZLEMA).

    Formula:
        Lag = (period - 1) // 2
        Adjusted Price = Close + (Close - Close[lag])
        ZLEMA = EMA(Adjusted Price)

    Output:
        zlema
    """

    def __init__(self, period: int = 20) -> None:
        self.config = ZLEMAConfig(period=period)

    @property
    def name(self) -> str:
        return f"zlema_{self.config.period}"

    def calculate(
        self,
        data: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        period = self.config.period
        lag = (period - 1) // 2

        require_candles(data, period + lag)

        adjusted_prices: list[Decimal] = []

        for index in range(lag, len(data)):
            current_close = data[index].close
            lagged_close = data[index - lag].close

            adjusted_price = (
                current_close + (current_close - lagged_close)
            )

            adjusted_prices.append(adjusted_price)

        multiplier = Decimal("2") / Decimal(period + 1)

        initial_sma = sum(
            adjusted_prices[:period],
            Decimal("0"),
        ) / Decimal(period)

        previous_ema = initial_sma

        results: list[IndicatorValue] = []

        parameters = (
            ("period", str(period)),
            ("lag", str(lag)),
            ("method", "zero_lag_exponential"),
        )

        for index in range(period - 1, len(adjusted_prices)):
            if index == period - 1:
                current_ema = initial_sma
            else:
                current_ema = (
                    (adjusted_prices[index] - previous_ema) * multiplier
                    + previous_ema
                )

            original_index = index + lag

            results.append(
                IndicatorValue(
                    name="zlema",
                    value=current_ema,
                    timestamp=data[original_index].timestamp,
                    parameters=parameters,
                )
            )

            previous_ema = current_ema

        return results
                                  
